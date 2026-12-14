#!/usr/bin/env python3
"""Iteration 5 combined real-frame evaluation, coordinator merge.

Labels: merged hidden_files/real-eval-labels.jsonl after iter5 label
recheck (1 fix) and iter5 data additions (16 rows: 3 quarantine
promotions, 13 frames from 3 new sources). Subsets:
  corrected77  the original 77 frames with corrected labels
  expanded93   all 93 labeled frames, 14 sources
  new16        the 16 iter5 additions
  newsources13 the 13 frames from 3 sources never seen in iterations 1-4
Models v4 (old geometry) and v5 final (symmetric geometry, phase C),
manual corners and iter4 auto corners, totals DP, decline 0.6.
Auto corner weights were tuned on the original 77 frames, so auto
metrics on corrected77/expanded93 are development-set; newsources13
auto corners are the closest thing to a pristine corner test.
Phase C was selected on the original 77, also development-set.
Frames local only, never committed. Mandatory review retained.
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
ADDITIONS = os.path.join(ROOT, "iter5-data", "additions.jsonl")
NEW_SOURCES = {"7KmvYPa0kus", "spW1KHxS2lU", "5iOq4qCi-mM"}


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    spec.loader.exec_module(mod)
    return mod


def main():
    harness = load("eval_real", os.path.join(ROOT, "iter3-eval", "eval_real.py"))
    rows = harness.load_labels(LABELS)
    add_keys = set()
    for line in open(ADDITIONS):
        r = json.loads(line)
        add_keys.add((r["source_id"], os.path.basename(r["frame_path"])))
    subsets = {
        "corrected77": [r for r in rows if (r["source_id"],
                        os.path.basename(r["frame_path"])) not in add_keys],
        "expanded93": rows,
        "new16": [r for r in rows if (r["source_id"],
                  os.path.basename(r["frame_path"])) in add_keys],
        "newsources13": [r for r in rows if r["source_id"] in NEW_SOURCES],
    }
    for k, v in subsets.items():
        print(k, len(v), len({r["source_id"] for r in v}), "sources")

    # Auto corners for all 93: reuse iter5 cache for the 77, detect rest.
    cache_path = os.path.join(ROOT, "sim-prototype-v5", "auto-corners-77.json")
    auto = {}
    if os.path.exists(cache_path):
        auto = {tuple(k.split("|", 1)): [tuple(c) for c in v]
                for k, v in json.load(open(cache_path)).items()}
    need = [r for r in rows if (r["source_id"],
            os.path.basename(r["frame_path"])) not in auto]
    if need:
        C = load("corner_detect_v4",
                 os.path.join(ROOT, "iter4-corners", "corner_detect_v4.py"))
        for r in need:
            corners, score, info = C.detect_corners(r["frame_path"],
                                                    return_info=True)
            auto[(r["source_id"], os.path.basename(r["frame_path"]))] = \
                [tuple(float(v) for v in c) for c in corners]
            print("auto corners", r["source_id"],
                  os.path.basename(r["frame_path"]), flush=True)
    with open(os.path.join(HERE, "auto-corners-93.json"), "w") as f:
        json.dump({"|".join(k): [list(c) for c in v]
                   for k, v in auto.items()}, f, indent=1)

    models = {
        "v4": harness.StripModel(
            os.path.join(ROOT, "sim-prototype-v4", "inference_v4.py"),
            os.path.join(ROOT, "sim-prototype-v4", "model_v4.npz")),
        "v5": harness.StripModel(
            os.path.join(ROOT, "sim-prototype-v5", "inference_v5.py"),
            os.path.join(ROOT, "sim-prototype-v5", "model_v5.npz")),
    }
    results = {"note": "development-set where noted in docstring; "
                       "decline 0.6; totals DP; mandatory review",
               "subsets": {}}
    for sname, srows in subsets.items():
        results["subsets"][sname] = {"n": len(srows), "models": {}}
        for mname, model in models.items():
            for corner in ("manual", "auto"):
                override = None
                if corner == "auto":
                    override = lambda row, c: auto[(row["source_id"],
                               os.path.basename(row["frame_path"]))]
                recs = harness.collect_predictions(
                    srows, model, decode="dp",
                    corners_override=override)
                m = harness.summarize(recs, 0.6)
                results["subsets"][sname]["models"][f"{mname}_{corner}"] = m
                print(sname, mname, corner,
                      f"exact {m['exact_count']}/{m['n']}",
                      f"per-point {m['per_point']:.3f}",
                      f"corr {m['mean_corrections']:.2f}",
                      f"decline {m['decline_rate']:.3f}",
                      f"conf-wrong {m['confident_wrong']}", flush=True)
                if sname == "expanded93":
                    with open(os.path.join(
                            HERE, f"per-frame-{mname}-{corner}-93.jsonl"),
                            "w") as f:
                        for r in recs:
                            f.write(json.dumps(
                                harness.record_to_jsonable(r)) + "\n")
    with open(os.path.join(HERE, "metrics-combined-iter5.json"), "w") as f:
        json.dump(results, f, indent=1)
    print("wrote metrics-combined-iter5.json")


if __name__ == "__main__":
    main()
