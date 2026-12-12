#!/usr/bin/env python3
"""Iteration 11 first evaluation, frozen before any tuning discussion.

Runs current v10 plus candidate bar DP (single observation, gamma 2.0,
optional slack off) on the 25 new pristine labeled frames from 5 sources,
manual and auto corners. Labels and corners were frozen by
build_additions.py before this run. No training, tuning or selection on
these frames. Training workers must not use these sources. Expanded94 is
a development set in part and is not part of this first evaluation.
Decline threshold 0.6. Exact means all 24 points plus both bar counts.
Mandatory Board/Photo human review is retained.
"""
import hashlib
import importlib.util
import json
import os
import sys

ROOT = os.path.expanduser("~/workspace/board-vision-sim-loop")
HERE = os.path.join(ROOT, "iter12-data")


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    spec.loader.exec_module(mod)
    return mod


def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


ev = load("eval_v9", os.path.join(ROOT, "iter9-train", "eval_v9.py"))
harness = ev.harness
bar = load("bar_dp", os.path.join(ROOT, "iter10-bar", "bar_dp.py"))
detector = load("corner_detect_v4", os.path.join(ROOT, "iter4-corners", "corner_detect_v4.py"))

LABELS = os.path.join(HERE, "labels-additions-iter12.jsonl")
rows = harness.load_labels(LABELS)
assert len(rows) == 25, len(rows)
assert len({r["source_id"] for r in rows}) == 5

MODEL = os.path.join(ROOT, "iter10-train", "model_v10.npz")
INFERENCE = os.path.join(ROOT, "iter10-train", "sim-prototype-v10", "inference_v10.py")
model = harness.StripModel(INFERENCE, MODEL)

auto = {}
for row in rows:
    corners, score, info = detector.detect_corners(row["frame_path"], return_info=True)
    auto[ev.key(row)] = [list(c) for c in corners]
json.dump(auto, open(os.path.join(HERE, "auto-corners-pristine-iter12.json"), "w"), indent=1)
manual = {ev.key(r): r["board_corners_px"] for r in rows}


def collect(rows_, corners_map):
    recs = []
    for row in rows_:
        corners = corners_map[ev.key(row)]
        arr = harness.warp_frame(row["frame_path"], corners)
        sign = 1 if row.get("positive_is_lighter", True) else -1
        probs = harness.probs_to_label_space(model.predict_probs(arr), sign)
        dp, chosen = bar.decode_totals_dp_bar(probs, bar.CANDIDATE_CONFIG)
        raw, _ = harness.decode_raw(probs)
        recs.append(dict(source_id=row["source_id"], frame=os.path.basename(row["frame_path"]),
                         pos_color=row["positive_color"], neg_color=row["negative_color"],
                         truth=harness.label_strips(row), pred=dp, raw=raw,
                         chosen=chosen, probs=probs))
    return recs


results = {
    "note": "honest first evaluation iter12, labels and corners frozen before run, v10 plus candidate bar DP single observation gamma 2.0 slack off, decline 0.6, exact all 24 points plus both bar, no training tuning or selection on these frames, training workers must not use these sources, expanded94 is development set in part and excluded here, mandatory review retained",
    "model": MODEL, "model_md5": md5(MODEL), "inference": INFERENCE,
    "labels_file": LABELS, "labels_md5": md5(LABELS),
    "bar_config": bar.CANDIDATE_CONFIG,
    "n": len(rows), "sources": sorted({r["source_id"] for r in rows}),
    "cells": {},
}
for corner, cmap in (("manual", manual), ("auto", auto)):
    recs = collect(rows, cmap)
    m = ev.stats(recs)
    m.update(ev.macro_and_loso(recs))
    per_source = {}
    for sid in sorted({r["source_id"] for r in rows}):
        sub = [r for r in recs if r["source_id"] == sid]
        per_source[sid] = ev.stats(sub)
    results["cells"]["v10_" + corner + "_bardp"] = {"overall": m, "per_source": per_source}
    print(corner, "exact", m["exact"], "pp %.1f%%" % (100 * m["per_point"]),
          "corr %.2f" % m["mean_corrections"], "decline %.0f%%" % (100 * m["decline_rate"]),
          "conf-wrong", m["confident_wrong"], "empty %.1f%%" % (100 * m["empty_accuracy"]),
          "occ %.1f%%" % (100 * m["occupied_accuracy"]), "bar-nz", m["bar_nonzero"],
          "bar-fp", m["bar_empty_to_occupied"], flush=True)
    for sid, s in per_source.items():
        print(" ", sid, "exact", s["exact"], "pp %.1f%%" % (100 * s["per_point"]),
              "corr %.2f" % s["mean_corrections"], "occ %.1f%%" % (100 * s["occupied_accuracy"]),
              "bar-nz", s["bar_nonzero"], "bar-fp", s["bar_empty_to_occupied"], flush=True)
    with open(os.path.join(HERE, "per-frame-v10-bardp-%s-pristine25.jsonl" % corner), "w") as f:
        for r in recs:
            f.write(json.dumps({"source_id": r["source_id"], "frame": r["frame"],
                                "pred": [int(v) for v in r["pred"]],
                                "truth": [int(v) for v in r["truth"]]}) + "\n")

json.dump(results, open(os.path.join(HERE, "metrics-v10-pristine25-first-eval.json"), "w"), indent=1)
print("wrote metrics-v10-pristine25-first-eval.json")
