#!/usr/bin/env python3
"""Reusable real-frame eval harness, iteration 8.

Evaluates a strip model on every labeled row in the shared labels
file, in three corner modes:
  manual_old    board_corners_px exactly as stored in labels
  manual_refit  iter8 refit corners where present in the refit file,
                labels corners otherwise (idempotent after the
                coordinator merges the refit into labels, in which
                case manual_old and manual_refit coincide on those
                rows)
  auto          stored auto corners from the auto corner files,
                with optional on-the-fly detection for rows missing
                from those files (new additions)

Subsets, split by source, never by frame within a source:
  expanded93   iter6 sources (development-set in part)
  pristine15   iter6 pristine sources, first evaluated iter6/7
  new16        iter7 new pristine sources, first evaluated iter7;
               iter8 corner refit is geometry only, see
               refit_corners_iter8.py, so new16 manual_refit is a
               corner-corrected re-evaluation, not a first eval
  unseen31     pristine15 plus new16
  additions    labeled rows from sources in none of the sets above
               (future additions, reported separate, included in all)
  all          every labeled row
  bar_nonzero  rows with a nonzero bar count, reported separate
               within each corner mode (subset of all)
Plus per-source metrics for every corner mode.

Definitions: exact means all 24 points and both bar counts correct,
totals DP decoding, decline means min chosen strip probability over
26 strips below 0.6. confident_wrong uses the iter7 combined
definition (not declined and board wrong). confident_wrong_strict
uses the iter3 eval_real definition (mean confidence at least 0.90
and min at least 0.75 and board wrong). Frames are local only,
never committed. Mandatory Board/Photo review retained. No em
dashes.

Usage:
  python3 eval_all_iter8.py --model path/to/model.npz \
      [--inference path/to/inference.py] [--labels labels.jsonl] \
      [--refit corners-refit-iter8.json] \
      [--auto-corners file1.json,file2.json] \
      [--no-detect-missing-auto] [--out metrics.json] \
      [--per-frame-prefix per-frame] [--check-iter7]

Defaults reproduce the iter8 v6 phase A evaluation. --check-iter7
compares expanded93, pristine15, new16, unseen31 auto, and all124
against checkpoint iter7 numbers and exits nonzero on mismatch
beyond rounding (exact and counts exact, per-point within 0.001,
corrections within 0.01). The check is only valid before the iter8
refit is merged into labels and with the v6 phase A model.
"""
import argparse
import collections
import importlib.util
import json
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
DEFAULT_LABELS = os.path.expanduser(
    "~/workspace/goals/backgammon-mastermind-board-scanner/"
    "hidden_files/real-eval-labels.jsonl")
DEFAULT_INFERENCE = os.path.join(
    ROOT, "iter6-train", "sim-prototype-v6", "inference_v6.py")
DEFAULT_MODEL = os.path.join(
    ROOT, "iter6-train", "sim-prototype-v6", "model_v6_phaseA.npz")
DEFAULT_REFIT = os.path.join(HERE, "corners-refit-iter8.json")
DEFAULT_AUTO = [os.path.join(ROOT, "iter6-combined",
                             "auto-corners-108.json"),
                os.path.join(ROOT, "iter7-data",
                             "auto-corners-pristine-iter7.json")]

PRISTINE15_SOURCES = {"n4vUXc_UE6k", "QpmQhMLfMMA", "GmqfY2a1qjU",
                      "bPJNa7LZCIc"}
NEW16_SOURCES = {"Fk3RNL2RxSg", "xzKW7xLlExE", "VQWSsSpcGhs",
                 "zndiQmd15B8"}
EXPANDED93_SOURCES = {
    "PPu38oxZNaE", "cKO7bBCb7II", "rACn3XKLOMM", "6KkgZf582ro",
    "a-NjHUOIo8w", "41aNoSehfZw", "Ow_-WNcpLKo", "d6rmNTK5zH8",
    "b8Ncyz-tht0", "DZvi938AG-k", "7KmvYPa0kus", "spW1KHxS2lU",
    "5iOq4qCi-mM", "wikimedia-commons"}
KNOWN_SOURCES = EXPANDED93_SOURCES | PRISTINE15_SOURCES | NEW16_SOURCES

# Checkpoint iter7 reference: subset, mode, exact, per_point, corr.
ITER7_REFERENCE = [
    ("expanded93", "manual_old", "9/93", 0.803, 5.03),
    ("expanded93", "auto", "9/93", 0.756, 6.11),
    ("pristine15", "manual_old", "0/15", 0.717, 7.40),
    ("pristine15", "auto", "0/15", 0.708, 7.53),
    ("new16", "manual_old", "0/16", 0.612, 9.62),
    ("new16", "auto", "1/16", 0.753, 6.38),
    ("unseen31", "auto", "1/31", 0.731, 6.94),
    ("all", "manual_old", "9/124", 0.768, 5.91),
    ("all", "auto", "10/124", 0.750, 6.31),
]


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    spec.loader.exec_module(mod)
    return mod


def key_of(row):
    return f"{row['source_id']}|{os.path.basename(row['frame_path'])}"


def load_corner_file(path):
    """Accept keyed dicts of corner lists or refit record dicts."""
    if not path or not os.path.exists(path):
        return {}
    data = json.load(open(path))
    out = {}
    if isinstance(data, dict) and "rows" in data:
        for r in data["rows"]:
            out[f"{r['source_id']}|{r['frame']}"] = r["new_corners"]
        return out
    for k, v in data.items():
        if isinstance(v, list):
            out[k] = v
        elif isinstance(v, dict):
            for field in ("board_corners_px_refit_iter8",
                          "board_corners_px_refit_iter7",
                          "new_corners", "board_corners_px"):
                if field in v:
                    out[k] = v[field]
                    break
    return {k: [tuple(float(x) for x in c) for c in v]
            for k, v in out.items()}


def subsets_of(rows):
    def pick(sources):
        return [r for r in rows if r["source_id"] in sources]
    return {
        "expanded93": pick(EXPANDED93_SOURCES),
        "pristine15": pick(PRISTINE15_SOURCES),
        "new16": pick(NEW16_SOURCES),
        "unseen31": pick(PRISTINE15_SOURCES | NEW16_SOURCES),
        "additions": [r for r in rows
                      if r["source_id"] not in KNOWN_SOURCES],
        "all": list(rows),
        "bar_nonzero": [r for r in rows
                        if r["bar"]["positive"] or r["bar"]["negative"]],
    }


def summarize(records, decline_threshold=0.6):
    if not records:
        return {"frames": 0}
    pred = np.array([r["pred"] for r in records])
    truth = np.array([r["truth"] for r in records])
    chosen = np.array([r["chosen_prob"] for r in records])
    wrong26 = pred[:, :26] != truth[:, :26]
    exact = ~wrong26.any(axis=1)
    conf_min = chosen[:, :26].min(axis=1)
    conf_mean = chosen[:, :26].mean(axis=1)
    decline = conf_min < decline_threshold
    pp, tt = pred[:, :24], truth[:, :24]
    occ = tt != 0
    bar_nz = truth[:, 24:26] != 0
    n = len(records)
    return {
        "frames": n,
        "sources": len({r["source_id"] for r in records}),
        "exact": f"{int(exact.sum())}/{n}",
        "exact_rate": round(float(exact.mean()), 4),
        "per_point": round(float((pp == tt).mean()), 4),
        "mean_corrections": round(float(wrong26.sum(axis=1).mean()), 2),
        "decline_rate": round(float(decline.mean()), 4),
        "accepted": int((~decline).sum()),
        "confident_wrong": int(((~decline) & ~exact).sum()),
        "confident_wrong_strict": int(
            (((conf_mean >= 0.90) & (conf_min >= 0.75)) & ~exact).sum()),
        "occupied_accuracy": round(float((pp[occ] == tt[occ]).mean()), 4)
        if occ.any() else None,
        "empty_accuracy": round(float((pp[~occ] == 0).mean()), 4)
        if (~occ).any() else None,
        "bar_nonzero_correct": int(
            (bar_nz & (pred[:, 24:26] == truth[:, 24:26])).sum()),
        "bar_nonzero_strips": int(bar_nz.sum()),
        "bar_accuracy": round(
            float((pred[:, 24:26] == truth[:, 24:26]).mean()), 4),
    }


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--model", default=DEFAULT_MODEL)
    ap.add_argument("--inference", default=DEFAULT_INFERENCE)
    ap.add_argument("--labels", default=DEFAULT_LABELS)
    ap.add_argument("--refit", default=DEFAULT_REFIT,
                    help="refit corners json, empty string to skip")
    ap.add_argument("--auto-corners", default=",".join(DEFAULT_AUTO),
                    help="comma separated auto corner json files")
    ap.add_argument("--no-detect-missing-auto", action="store_true",
                    help="fail instead of detecting auto corners for "
                         "rows missing from the auto corner files")
    ap.add_argument("--decline-threshold", type=float, default=0.6)
    ap.add_argument("--out", default=os.path.join(
        HERE, "metrics-eval-all-iter8.json"))
    ap.add_argument("--per-frame-prefix", default=os.path.join(
        HERE, "per-frame-iter8"))
    ap.add_argument("--check-iter7", action="store_true")
    args = ap.parse_args()

    harness = load_module("eval_real",
                          os.path.join(ROOT, "iter3-eval",
                                       "eval_real.py"))
    rows = harness.load_labels(args.labels)
    subsets = subsets_of(rows)
    refit = load_corner_file(args.refit) if args.refit else {}
    auto = {}
    for path in args.auto_corners.split(","):
        if path.strip():
            auto.update(load_corner_file(path.strip()))
    missing_auto = [r for r in rows if key_of(r) not in auto]
    detected = []
    if missing_auto:
        if args.no_detect_missing_auto:
            raise SystemExit(
                f"{len(missing_auto)} rows missing auto corners: "
                + ", ".join(key_of(r) for r in missing_auto[:10]))
        detector = load_module(
            "corner_detect_v4",
            os.path.join(ROOT, "iter4-corners", "corner_detect_v4.py"))
        for r in missing_auto:
            corners, score, info = detector.detect_corners(
                r["frame_path"], return_info=True)
            auto[key_of(r)] = [tuple(c) for c in corners]
            detected.append(key_of(r))
            print("detected auto corners for", key_of(r),
                  "score", round(float(score), 2), flush=True)

    model = harness.StripModel(args.inference, args.model)
    overrides = {
        "manual_old": None,
        "manual_refit": lambda row, c: refit.get(key_of(row), c),
        "auto": lambda row, c: auto[key_of(row)],
    }
    results = {
        "definition": "exact all 24 points plus both bar, totals DP, "
                      "decline min chosen prob below threshold, "
                      "confident_wrong is not declined and wrong, "
                      "confident_wrong_strict is mean conf at least "
                      "0.90 and min at least 0.75 and wrong",
        "caveats": "expanded93 development-set in part, pristine15 "
                   "and new16 unseen for training and selection, "
                   "new16 manual_refit is corner-corrected "
                   "re-evaluation with geometry-only refit, "
                   "additions reported separate, frames local only",
        "config": {"model": args.model, "inference": args.inference,
                   "labels": args.labels, "refit": args.refit,
                   "auto_corners": args.auto_corners,
                   "detected_missing_auto": detected,
                   "decline_threshold": args.decline_threshold,
                   "labeled_frames": len(rows),
                   "refit_rows_applied": sum(
                       1 for r in rows if key_of(r) in refit)},
        "subsets": {}, "per_source": {},
    }
    for mode, override in overrides.items():
        records = harness.collect_predictions(
            rows, model, decode="dp", corners_override=override)
        by_key = {f"{r['source_id']}|{r['frame']}": r for r in records}
        for sname, srows in subsets.items():
            srecs = [by_key[key_of(r)] for r in srows]
            m = summarize(srecs, args.decline_threshold)
            results["subsets"].setdefault(sname, {})[mode] = m
            if m["frames"]:
                print(sname, mode, "exact", m["exact"],
                      "per-point", f"{100*m['per_point']:.1f}%",
                      "corr", m["mean_corrections"],
                      "decline", m["decline_rate"],
                      "conf-wrong", m["confident_wrong"],
                      "bar-nz", f"{m['bar_nonzero_correct']}/"
                      f"{m['bar_nonzero_strips']}", flush=True)
        by_src = collections.defaultdict(list)
        for r in records:
            by_src[r["source_id"]].append(r)
        for src in sorted(by_src):
            results["per_source"].setdefault(src, {})[mode] = \
                summarize(by_src[src], args.decline_threshold)
        if args.per_frame_prefix:
            path = f"{args.per_frame_prefix}-{mode}.jsonl"
            with open(path, "w") as f:
                for r in records:
                    f.write(json.dumps(
                        harness.record_to_jsonable(r)) + "\n")
            print("wrote", path, flush=True)
    with open(args.out, "w") as f:
        json.dump(results, f, indent=1)
    print("wrote", args.out)

    if args.check_iter7:
        failures = []
        for sname, mode, exact, pp, corr in ITER7_REFERENCE:
            m = results["subsets"][sname][mode]
            ok = (m["exact"] == exact
                  and abs(m["per_point"] - pp) <= 0.001
                  and abs(m["mean_corrections"] - corr) <= 0.01)
            print("check-iter7", sname, mode, m["exact"],
                  m["per_point"], m["mean_corrections"],
                  "vs", exact, pp, corr, "OK" if ok else "MISMATCH")
            if not ok:
                failures.append((sname, mode))
        if failures:
            raise SystemExit(f"iter7 reproduction failed: {failures}")
        print("check-iter7 all OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
