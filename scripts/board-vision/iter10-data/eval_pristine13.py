#!/usr/bin/env python3
"""First evaluation of iter10 pristine13 with frozen v9 only.
Labels and corners were frozen in build_additions.py before this
run. No tuning on these frames in this iteration. Totals DP,
decline 0.6, sign by positive_is_lighter (all true, verified).
Exact means all 24 points plus both bar counts. Mandatory
Board/Photo review retained. No em dashes."""
import importlib.util, json, os, sys
ROOT = os.path.expanduser("~/workspace/board-vision-sim-loop")
HERE = os.path.dirname(os.path.abspath(__file__))
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    spec.loader.exec_module(mod)
    return mod
ev = load("eval_v9", os.path.join(ROOT, "iter9-train", "eval_v9.py"))
harness = ev.harness
rows = [json.loads(l) for l in open(os.path.join(
    HERE, "labels-patch-proposed-iter10.jsonl"))]
rows = [r for r in rows if r["status"] == "labeled"
        and r.get("iteration") == 10
        and "sign_correction_iter10" not in r]
assert len(rows) == 13, len(rows)
manual = {ev.key(r): r["board_corners_px"] for r in rows}
detector = load("corner_detect_v4", os.path.join(
    ROOT, "iter4-corners", "corner_detect_v4.py"))
auto = {}
for r in rows:
    corners, score, info = detector.detect_corners(
        r["frame_path"], return_info=True)
    auto[ev.key(r)] = [list(c) for c in corners]
json.dump(auto, open(os.path.join(
    HERE, "auto-corners-pristine-iter10.json"), "w"), indent=1)
model = harness.StripModel(
    os.path.join(ROOT, "iter9-train", "sim-prototype-v9",
                 "inference_v9.py"),
    os.path.join(ROOT, "iter9-train", "model_v9.npz"))
results = {"note": "first evaluation, frozen v9, pristine13 "
                   "labels and corners frozen before run, no "
                   "tuning on these frames, decline 0.6 totals DP",
           "model": "iter9-train/model_v9.npz",
           "model_md5": "5a6da1a002f4b1731416889b7a582756",
           "cells": {}}
for corner, cmap in (("manual", manual), ("auto", auto)):
    recs = ev.collect(rows, model, cmap)
    m = ev.stats(recs)
    m.update(ev.macro_and_loso(recs))
    by_source = {}
    for sid in sorted({r["source_id"] for r in recs}):
        sub = [r for r in recs if r["source_id"] == sid]
        sm = ev.stats(sub)
        by_source[sid] = {k: sm[k] for k in (
            "n", "exact", "per_point", "mean_corrections",
            "decline_rate", "confident_wrong", "bar_nonzero")}
    m["by_source"] = by_source
    results["cells"][f"v9_{corner}"] = m
    print(corner, f"exact {m['exact']}",
          f"pp {100*m['per_point']:.1f}%",
          f"corr {m['mean_corrections']:.2f}",
          f"decline {100*m['decline_rate']:.0f}%",
          f"conf-wrong {m['confident_wrong']}",
          f"empty {100*m['empty_accuracy']:.1f}%",
          f"occ {100*m['occupied_accuracy']:.1f}%",
          f"bar-nz {m['bar_nonzero']}", flush=True)
    for sid, sm in by_source.items():
        print(" ", sid, sm["n"], "exact", sm["exact"],
              f"pp {100*sm['per_point']:.1f}%",
              f"corr {sm['mean_corrections']:.2f}",
              "bar-nz", sm["bar_nonzero"])
    with open(os.path.join(
            HERE, f"per-frame-v9-{corner}-pristine13.jsonl"),
            "w") as f:
        for r in recs:
            f.write(json.dumps({
                "source_id": r["source_id"], "frame": r["frame"],
                "pred": [int(v) for v in r["pred"]],
                "truth": [int(v) for v in r["truth"]]}) + "\n")
json.dump(results, open(os.path.join(
    HERE, "metrics-v9-pristine13.json"), "w"), indent=1)
print("wrote metrics-v9-pristine13.json")
