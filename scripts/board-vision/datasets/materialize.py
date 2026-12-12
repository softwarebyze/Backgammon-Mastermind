#!/usr/bin/env python3
"""Materialize the board-vision datasets from committed specs.

Everything bulky lives under data/board-vision (gitignored). The committed
specs are the source of truth:

  datasets/pristine22.jsonl  broadcast frame labels + YouTube ids/timestamps
  datasets/synth-v1.json     synthetic renderer config (seed, counts, size)

Usage:
  python datasets/materialize.py synth
  python datasets/materialize.py synth --count train=2000 --force
  python datasets/materialize.py pristine --jobs 2
  python datasets/materialize.py all

The synthetic set is deterministic given the renderer file + config + seeds, so
a fresh checkout can regenerate it without any download. Renderer and config
SHA-256s are recorded in the resulting dataset.json.
"""
import argparse
import datetime as dt
import hashlib
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
DEFAULT_DATA = os.path.join(REPO, "data", "board-vision")
RENDERER = os.path.join(REPO, "scripts", "board-vision", "synth", "render.py")
FETCHER = os.path.join(REPO, "scripts", "board-vision", "loop", "fetch_sections.py")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def read_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def count_lines(path):
    if not os.path.exists(path):
        return 0
    with open(path) as f:
        return sum(1 for line in f if line.strip())


def run(cmd):
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def materialize_synth(args, data_root):
    cfg_path = args.config or os.path.join(HERE, "synth-v1.json")
    cfg = json.load(open(cfg_path))
    name = cfg["name"]
    out_root = os.path.join(data_root, "synth", name)
    img = cfg["image"]
    overrides = {}
    for item in args.count or []:
        split, _, n = item.partition("=")
        overrides[split] = int(n)

    for split, spec in cfg["splits"].items():
        count = overrides.get(split, spec["count"])
        split_dir = os.path.join(out_root, split)
        label_path = os.path.join(split_dir, f"labels-{split}-000.jsonl")
        have = count_lines(label_path)
        if have == count and not args.force:
            print(f"synth {split}: {have} rows already present, skipping")
            continue
        if have and have != count and not args.force:
            print(f"synth {split}: found {have}/{count} rows; re-rendering split")
            if os.path.isdir(split_dir):
                for f in os.listdir(split_dir):
                    if f.endswith(".jsonl"):
                        os.remove(os.path.join(split_dir, f))
        os.makedirs(split_dir, exist_ok=True)
        run([
            sys.executable, RENDERER,
            "--count", str(count), "--seed", str(spec["seed"]),
            "--split", split, "--out", split_dir,
            "--width", str(img["width"]), "--height", str(img["height"]),
            "--quality", str(img["quality"]), "--jobs", str(args.jobs),
        ])

    record = {
        "dataset": name,
        "schema_version": cfg.get("schema_version"),
        "kind": "synthetic",
        "config": os.path.relpath(cfg_path, REPO),
        "config_sha256": sha256_file(cfg_path),
        "renderer": os.path.relpath(RENDERER, REPO),
        "renderer_sha256": sha256_file(RENDERER),
        "image": img,
        "created_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "splits": {},
    }
    for split, spec in cfg["splits"].items():
        split_dir = os.path.join(out_root, split)
        label_path = os.path.join(split_dir, f"labels-{split}-000.jsonl")
        record["splits"][split] = {
            "seed": spec["seed"],
            "count": overrides.get(split, spec["count"]),
            "labels_sha256": sha256_file(label_path) if os.path.exists(label_path) else None,
        }
    with open(os.path.join(out_root, "dataset.json"), "w") as f:
        json.dump(record, f, indent=2, sort_keys=True)
        f.write("\n")
    print("synth dataset:", out_root)
    return out_root


def validate_manifest(rows):
    """Fail fast if a committed pristine manifest is internally inconsistent."""
    errs = []
    for row in rows:
        tag = f"{row.get('source_id')}@{row.get('timestamp_s')}"
        if row.get("status") == "labeled":
            pts = row.get("points") or []
            if len(pts) != 24:
                errs.append(f"{tag}: points must have 24 entries")
                continue
            pos = sum(v for v in pts if v > 0) + row["bar"]["positive"] + row["borne_off"]["positive"]
            neg = -sum(v for v in pts if v < 0) + row["bar"]["negative"] + row["borne_off"]["negative"]
            if pos != 15 or neg != 15:
                errs.append(f"{tag}: conservation {pos}/{neg} != 15/15")
            if len(row.get("corners") or []) != 4:
                errs.append(f"{tag}: need 4 corners")
        elif row.get("status") == "quarantined":
            if not row.get("reason"):
                errs.append(f"{tag}: quarantined row needs a reason")
        else:
            errs.append(f"{tag}: unknown status {row.get('status')!r}")
    if errs:
        raise SystemExit("bad pristine manifest:\n  " + "\n  ".join(errs))
    return rows


def materialize_pristine(args, data_root):
    manifest = args.manifest or os.path.join(HERE, "pristine22.jsonl")
    rows = validate_manifest(read_jsonl(manifest))
    run_rows = []
    for row in rows:
        fetch = row.get("fetch", {})
        sid = row["source_id"]
        t = row["timestamp_s"]
        out = os.path.join(data_root, "frames", sid, f"frame_{t:05d}s.jpg")
        run_rows.append({
            "source_id": sid,
            "timestamp_in_video_s": t,
            "out": out,
            "status": row["status"],
        })

    manifests = os.path.join(data_root, "manifests")
    os.makedirs(manifests, exist_ok=True)
    runtime = os.path.join(manifests, "pristine22.runtime.jsonl")
    with open(runtime, "w") as f:
        for row in run_rows:
            f.write(json.dumps(row) + "\n")

    run([
        sys.executable, FETCHER, runtime,
        "--jobs", str(args.jobs),
    ] + (["--force"] if args.force else []))

    record = {
        "dataset": "pristine22",
        "kind": "broadcast",
        "manifest": os.path.relpath(manifest, REPO),
        "manifest_sha256": sha256_file(manifest),
        "created_at": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds"),
        "frames": len(rows),
        "labeled": sum(1 for r in rows if r["status"] == "labeled"),
        "quarantined": sum(1 for r in rows if r["status"] != "labeled"),
        "frames_root": os.path.relpath(os.path.join(data_root, "frames"), REPO),
    }
    with open(os.path.join(data_root, "pristine22.dataset.json"), "w") as f:
        json.dump(record, f, indent=2, sort_keys=True)
        f.write("\n")
    print("pristine dataset: frames under", os.path.join(data_root, "frames"))
    return os.path.join(data_root, "frames")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dataset", choices=["synth", "pristine", "all"])
    ap.add_argument("--data-root", default=DEFAULT_DATA)
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--config", help="synthetic config (default datasets/synth-v1.json)")
    ap.add_argument("--manifest", help="pristine manifest (default datasets/pristine22.jsonl)")
    ap.add_argument("--count", action="append", metavar="SPLIT=N",
                    help="override a split's render count (repeatable)")
    ap.add_argument("--force", action="store_true", help="re-render / re-fetch")
    args = ap.parse_args()

    os.makedirs(args.data_root, exist_ok=True)
    if args.dataset in ("synth", "all"):
        materialize_synth(args, args.data_root)
    if args.dataset in ("pristine", "all"):
        materialize_pristine(args, args.data_root)


if __name__ == "__main__":
    main()
