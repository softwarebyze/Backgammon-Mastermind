#!/usr/bin/env python3
"""Iteration 15 first evaluation, frozen before any tuning discussion.

Runs the current frozen candidate v14, point head G36e1a10 plus bar head
F2e2a275 plus bar DP plus bar margin tau 0.55, once on the 32 new
pristine labeled frames from 6 sources, manual and auto corners.
Labels and corners were frozen by build_additions.py before this run.
This is the first evaluation on these sources. They are thereafter
honest-check only, never training, tuning or selection. Pristine38 and pristine30 are
not evaluated here; the coordinator decides that. Decline threshold
0.6 plus tau 0.55. Exact means all 24 points plus both bar counts.
Mandatory Board/Photo human review is retained. No em dashes.
"""
import hashlib, importlib.util, json, os, sys
import numpy as np
ROOT = os.path.expanduser("~/workspace/board-vision-sim-loop")
HERE = os.path.join(ROOT, "iter15-data")
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path)); spec.loader.exec_module(mod)
    return mod
def md5(path):
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""): h.update(chunk)
    return h.hexdigest()
ev = load("eval_v9", os.path.join(ROOT, "iter9-train", "eval_v9.py"))
harness = ev.harness
bar = load("bar_dp", os.path.join(ROOT, "iter10-bar", "bar_dp.py"))
detector = load("corner_detect_v4", os.path.join(ROOT, "iter4-corners", "corner_detect_v4.py"))
LABELS = os.path.join(HERE, "labels-additions.jsonl")
rows = harness.load_labels(LABELS)
assert len(rows) == 32, len(rows)
assert len({r["source_id"] for r in rows}) == 6
MODEL = os.path.join(ROOT, "iter14-train", "model_v14_candidateG36e1a10.npz")
INFERENCE = os.path.join(ROOT, "iter14-train", "sim-prototype-v14", "inference_v14.py")
model = harness.StripModel(INFERENCE, MODEL)
auto = {}
for row in rows:
    corners, score, info = detector.detect_corners(row["frame_path"], return_info=True)
    auto[ev.key(row)] = [list(c) for c in corners]
json.dump(auto, open(os.path.join(HERE, "auto-corners-pristine-iter15.json"), "w"), indent=1)
manual = {ev.key(r): r["board_corners_px"] for r in rows}
def collect(rows_, corners_map):
    recs = []
    for row in rows_:
        arr = harness.warp_frame(row["frame_path"], corners_map[ev.key(row)])
        sign = 1 if row.get("positive_is_lighter", True) else -1
        probs = harness.probs_to_label_space(model.predict_probs(arr), sign)
        dp, chosen = bar.decode_totals_dp_bar(probs, bar.CANDIDATE_CONFIG)
        raw, _ = harness.decode_raw(probs)
        q = np.asarray(probs[24], dtype=float)
        top2 = np.partition(q, -2)[-2:]
        margin = float(top2.max() - top2.min())
        recs.append(dict(source_id=row["source_id"], frame=os.path.basename(row["frame_path"]),
                         pos_color=row["positive_color"], neg_color=row["negative_color"],
                         truth=harness.label_strips(row), pred=dp, raw=raw,
                         chosen=chosen, probs=probs, bar_margin=margin))
    return recs
def stats_tau(recs, tau=0.55):
    m = ev.stats(recs)
    pred = np.array([r["pred"] for r in recs]); truth = np.array([r["truth"] for r in recs])
    chosen = np.array([r["chosen"] for r in recs]); margin = np.array([r["bar_margin"] for r in recs])
    exact = ~(pred[:, :26] != truth[:, :26]).any(axis=1)
    decline = (chosen[:, :26].min(1) < 0.6) | (margin < tau)
    m["decline_rate_tau"] = float(decline.mean())
    m["confident_wrong_tau"] = int(((~decline) & ~exact).sum())
    m["accepted_exact_tau"] = int(((~decline) & exact).sum())
    m["bar_flag_rate_tau"] = float((margin < tau).mean())
    return m
results = {
    "note": "honest first evaluation iter15, labels and corners frozen before run, candidate v14 point G36e1a10 plus bar F2e2a275 plus bar DP plus tau 0.55, decline 0.6, exact all 24 points plus both bar, sources thereafter honest-check only, no training tuning or selection on these frames, pristine38 and pristine30 not evaluated here, mandatory review retained",
    "model": MODEL, "model_md5": md5(MODEL), "inference": INFERENCE,
    "labels_file": LABELS, "labels_md5": md5(LABELS),
    "bar_config": bar.CANDIDATE_CONFIG, "tau": 0.55,
    "n": len(rows), "sources": sorted({r["source_id"] for r in rows}),
    "cells": {},
}
for corner, cmap in (("manual", manual), ("auto", auto)):
    recs = collect(rows, cmap)
    m = stats_tau(recs); m.update(ev.macro_and_loso(recs))
    per_source = {}
    for sid in sorted({r["source_id"] for r in rows}):
        per_source[sid] = stats_tau([r for r in recs if r["source_id"] == sid])
    results["cells"]["v14_" + corner + "_bardp"] = {"overall": m, "per_source": per_source}
    print(corner, "exact", m["exact"], "pp %.1f%%" % (100*m["per_point"]),
          "corr %.2f" % m["mean_corrections"], "decline %.0f%%" % (100*m["decline_rate"]),
          "decline_tau %.0f%%" % (100*m["decline_rate_tau"]),
          "conf-wrong", m["confident_wrong"], "conf-wrong-tau", m["confident_wrong_tau"],
          "accepted-exact-tau", m["accepted_exact_tau"],
          "empty %.1f%%" % (100*m["empty_accuracy"]),
          "occ %.1f%%" % (100*m["occupied_accuracy"]), "bar-nz", m["bar_nonzero"],
          "bar-fp", m["bar_empty_to_occupied"], flush=True)
    for sid, s in per_source.items():
        print(" ", sid, "exact", s["exact"], "pp %.1f%%" % (100*s["per_point"]),
              "corr %.2f" % s["mean_corrections"], "occ %.1f%%" % (100*s["occupied_accuracy"]),
              "empty %.1f%%" % (100*s["empty_accuracy"]),
              "decline_tau %.0f%%" % (100*s["decline_rate_tau"]),
              "bar-nz", s["bar_nonzero"], "bar-fp", s["bar_empty_to_occupied"], flush=True)
    with open(os.path.join(HERE, "per-frame-v14-bardp-%s-pristine-iter15.jsonl" % corner), "w") as f:
        for r in recs:
            f.write(json.dumps({"source_id": r["source_id"], "frame": r["frame"],
                                "pred": [int(v) for v in r["pred"]],
                                "truth": [int(v) for v in r["truth"]],
                                "bar_margin": r["bar_margin"]}) + "\n")
json.dump(results, open(os.path.join(HERE, "metrics-pristine-iter15-first-eval.json"), "w"), indent=1)
print("wrote metrics-pristine-iter15-first-eval.json")
