#!/usr/bin/env python3
"""Build a resumable YouTube-frame manifest for real-data distillation.

The manifest contains only source ids and timestamps. Frames stay local and
never enter git or Hugging Face.
"""
import argparse
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST = os.path.join(HERE, "..", "datasets", "pristine22.jsonl")


def read_jsonl(path):
    with open(path) as f:
        return [json.loads(line) for line in f if line.strip()]


def build_rows(rows, out_root, interval=600, start=300, sources=None,
               exclude_existing=True):
    selected = set(sources or [])
    source_rows = {}
    for row in rows:
        sid = row["source_id"]
        if selected and sid not in selected:
            continue
        source_rows.setdefault(sid, {"duration": int(row["duration_s"]),
                                     "timestamps": set()})
        source_rows[sid]["timestamps"].add(int(row["timestamp_s"]))

    out = []
    for sid in sorted(source_rows):
        info = source_rows[sid]
        for t in range(start, info["duration"], interval):
            if exclude_existing and t in info["timestamps"]:
                continue
            out.append({
                "source_id": sid,
                "timestamp_in_video_s": t,
                "out": os.path.join(out_root, sid, f"frame_{t:05d}s.jpg"),
            })
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--manifest", default=MANIFEST)
    ap.add_argument("--out", default="data/board-vision/distill-manifest.jsonl")
    ap.add_argument("--out-root", default="data/board-vision/distill")
    ap.add_argument("--interval", type=int, default=600)
    ap.add_argument("--start", type=int, default=300)
    ap.add_argument("--source", action="append", default=[],
                    help="source id to include; repeat for multiple sources")
    ap.add_argument("--include-existing", action="store_true",
                    help="include timestamps already in the label manifest")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    if args.interval <= 0 or args.start < 0:
        ap.error("--interval must be positive and --start non-negative")

    rows = build_rows(read_jsonl(args.manifest), args.out_root, args.interval,
                      args.start, args.source, not args.include_existing)
    if args.limit:
        rows = rows[:args.limit]
    if args.dry_run:
        for row in rows:
            print(f"{row['source_id']}@{row['timestamp_in_video_s']}s")
        print(f"would write {len(rows)} rows")
        return

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w") as f:
        for row in rows:
            f.write(json.dumps(row) + "\n")
    print(f"wrote {len(rows)} rows to {args.out}")


if __name__ == "__main__":
    main()
