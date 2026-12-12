#!/usr/bin/env python3
"""Iteration 6 combined real-frame evaluation, coordinator merge.

Labels: merged hidden_files/real-eval-labels.jsonl after iter6 merges:
corner refits applied to all 93 prior rows (board_corners_px now the
inner-field refit, old value kept in board_corners_px_old), plus 15 new
pristine labeled frames from 4 new sources and 26 quarantined.
Subsets:
  orig77      original 77 frames (development-set for phase selection
              and auto corner tuning)
  expanded93  prior 93 frames, 14 sources
  pristine15  iter6 new sources, never used for training or tuning;
              evaluated once here after models were fixed
  all108      everything labeled, 18 sources
Models v5 (phase C) and v6 (phase A, wider strips plus neighbor
context, phase selected on orig77, development-set). Corners: refit
manual and auto rect (weights tuned on orig77, development-set on
orig77/expanded93; pristine15 auto is a clean corner test). Totals DP,
decline 0.6, exact means all 24 points plus both bar counts. Frames
local only, never committed. Mandatory review retained.
"""
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
LABELS = os.path.expanduser(
    "~/workspace/goals/backgammon-mastermind-board-scanner/"
    "hidden_files/real-eval-labels.jsonl")
PRISTINE_SOURCES = {"n4vUXc_UE6k", "QpmQhMLfMMA", "GmqfY2a1qjU",
                    "bPJNa7LZCIc"}
ITER5_SOURCES = {"7KmvYPa0kus", "spW1KHxS2lU", "5iOq4qCi-mM"}


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    spec.loader.exec_module(mod)
    return mod


def key(r):
    return (r["source_id"], os.path.basename(r["frame_path"]))


def main():
    harness = load("eval_real", os.path.join(ROOT, "iter3-eval",
                                            "eval_real.py"))
    rows = harness.load_labels(LABELS)
    subsets = {
        "orig77": [r for r in rows
                   if r["source_id"] not in PRISTINE_SOURCES
                   and r["source_id"] not in ITER5_SOURCES
                   and r.get("iteration", 0) < 5],
        "expanded93": [r for r in rows
                       if r["source_id"] not in PRISTINE_SOURCES],
        "pristine15": [r for r in rows
                       if r["source_id"] in PRISTINE_SOURCES],
        "all108": rows,
    }
    # orig77 definition guard: fall back to first-93 minus iter5 additions
    if len(subsets["orig77"]) != 77:
        add5 = set()
        for line in open(os.path.join(ROOT, "iter5-data",
                                      "additions.jsonl")):
            r = json.loads(line)
            add5.add((r["source_id"],
                      os.path.basename(r["frame_path"])))
        subsets["orig77"] = [r for r in subsets["expanded93"]
                             if key(r) not in add5]
    for k, v in subsets.items():
        print(k, len(v), len({r["source_id"] for r in v}), "sources")

    auto = {tuple(k.split("|", 1)): [tuple(c) for c in v]
            for k, v in json.load(open(os.path.join(
                ROOT, "iter5-combined",
                "auto-corners-93.json"))).items()}
    need = [r for r in rows if key(r) not in auto]
    if need:
        C = load("corner_detect_v4",
                 os.path.join(ROOT, "iter4-corners",
                              "corner_detect_v4.py"))
        for r in need:
            corners, score, info = C.detect_corners(
                r["frame_path"], return_info=True)
            auto[key(r)] = [tuple(float(v) for v in c) for c in corners]
            print("auto corners", r["source_id"],
                  os.path.basename(r["frame_path"]), flush=True)
    with open(os.path.join(HERE, "auto-corners-108.json"), "w") as f:
        json.dump({"|".join(k): [list(c) for c in v]
                   for k, v in auto.items()}, f, indent=1)

    models = {
        "v5": harness.StripModel(
            os.path.join(ROOT, "sim-prototype-v5", "inference_v5.py"),
            os.path.join(ROOT, "sim-prototype-v5", "model_v5.npz")),
        "v6": harness.StripModel(
            os.path.join(ROOT, "iter6-train", "sim-prototype-v6",
                         "inference_v6.py"),
            os.path.join(ROOT, "iter6-train", "model_v6.npz")),
    }
    results = {"note": "development-set where noted in docstring; "
                       "decline 0.6; totals DP; mandatory review; "
                       "manual corners are iter6 inner-field refits",
               "subsets": {}}
    for sname, srows in subsets.items():
        results["subsets"][sname] = {"n": len(srows), "models": {}}
        for mname, model in models.items():
            for corner in ("manual_refit", "auto"):
                override = None
                if corner == "auto":
                    override = lambda row, c: auto[key(row)]
                recs = harness.collect_predictions(
                    srows, model, decode="dp",
                    corners_override=override)
                m = harness.summarize(recs, 0.6)
                results["subsets"][sname]["models"][
                    f"{mname}_{corner}"] = m
                print(sname, mname, corner,
                      f"exact {m['exact_count']}/{m['n']}",
                      f"per-point {m['per_point']:.3f}",
                      f"corr {m['mean_corrections']:.2f}",
                      f"decline {m['decline_rate']:.3f}",
                      f"conf-wrong {m['confident_wrong']}", flush=True)
                if sname == "all108":
                    with open(os.path.join(
                            HERE,
                            f"per-frame-{mname}-{corner}-108.jsonl"),
                            "w") as f:
                        for r in recs:
                            f.write(json.dumps(
                                harness.record_to_jsonable(r)) + "\n")
    with open(os.path.join(HERE, "metrics-combined-iter6.json"),
              "w") as f:
        json.dump(results, f, indent=1)
    print("wrote metrics-combined-iter6.json")


if __name__ == "__main__":
    main()
