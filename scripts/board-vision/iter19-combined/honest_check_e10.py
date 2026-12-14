#!/usr/bin/env python3
"""Coordinator honest check iteration 19: E10 vs v14 on same all221.
E10 selected on synthetic plus expanded94 development-set only.
This all221 run is the pre-adoption honest check, run once.
Mandatory review, decline 0.6, tau 0.55. No em dashes.
"""
import importlib.util, json, os, sys
import numpy as np
ROOT = os.path.expanduser("~/workspace/board-vision-sim-loop")
sys.path.insert(0, os.path.join(ROOT, "iter19-train"))
sys.path.insert(0, os.path.join(ROOT, "iter19-train", "sim-prototype-v19"))
import eval_ensemble_v19 as V
E = V.E

# exact all221 frame set from iter14 per-frame file
keys221 = []
for line in open(os.path.join(ROOT, "iter14-combined/per-frame-v14-bardp-auto-221.jsonl")):
    r = json.loads(line)
    keys221.append(r["source_id"] + "|" + r["frame"])
assert len(keys221) == 221 and len(set(keys221)) == 221
keyset = set(keys221)
rows_all = E.harness.load_labels(E.LABELS)
bykey = {E.key(r): r for r in rows_all}
missing = [k for k in keys221 if k not in bykey]
assert not missing, missing[:5]
rows = [bykey[k] for k in keys221]

auto = json.load(open(os.path.join(ROOT, "iter11-combined/auto-corners-196.json")))
auto.update(json.load(open(os.path.join(ROOT, "iter12-data/auto-corners-pristine-iter12.json"))))
auto.update(json.load(open(os.path.join(ROOT, "iter13-data/auto-corners-pristine-iter13.json"))))
refit_raw = json.load(open(os.path.join(ROOT, "iter8-corners/corners-refit-iter8.json")))
refit = {k: v["board_corners_px_refit_iter8"] for k, v in refit_raw.items()
         if isinstance(v, dict) and "board_corners_px_refit_iter8" in v}
manual = {E.key(r): refit.get(E.key(r), r["board_corners_px"]) for r in rows}
assert all(E.key(r) in auto for r in rows)

members, bar_params, meta = V.load_members(False)
members = {k: members[k] for k in ("v14", "D4")}
pt_idx = list(range(24)) + [26, 27]
out = {"note": "E10 geo 0.60 v14 + 0.40 D4 vs v14, bar F2 frozen, DP, tau 0.55; all221 same frame set as iter14; honest check once; mandatory review",
       "members": {k: meta[k] for k in ("v14", "D4")}, "cells": {}}
for corner, cmap in (("auto", auto), ("manual", manual)):
    member_probs = {m: [] for m in members}
    bar_probs = []
    for row in rows:
        arr = E.harness.warp_frame(row["frame_path"], cmap[E.key(row)])
        feats = V.extract_features(arr)
        bar_probs.append(V.cnn_forward(bar_params, feats[24:26]).mean(axis=0))
        for m, point in members.items():
            probs = np.zeros((28, 17), dtype=np.float32)
            probs[pt_idx] = V.cnn_forward(point, feats[pt_idx])
            member_probs[m].append(probs)
    member_probs = {m: np.stack(v) for m, v in member_probs.items()}
    bar_probs = np.stack(bar_probs)
    for name, kind, weights in (("v14", "arith", {"v14": 1.0}),
                                ("E10", "geo", {"v14": 0.60, "D4": 0.40})):
        combined = V.combine(kind, weights, member_probs)
        combined[:, 24, :] = bar_probs
        combined[:, 25, :] = bar_probs
        recs = []
        for i, row in enumerate(rows):
            sign = 1 if row.get("positive_is_lighter", True) else -1
            probs = E.harness.probs_to_label_space(
                V.apply_temperature(combined[i]), sign)
            dp, chosen = E.bar.decode_totals_dp_bar(probs, E.bar.CANDIDATE_CONFIG)
            raw, _ = E.harness.decode_raw(probs)
            q = np.asarray(probs[24], dtype=float)
            top2 = np.partition(q, -2)[-2:]
            recs.append(dict(source_id=row["source_id"],
                             frame=os.path.basename(row["frame_path"]),
                             pos_color=row["positive_color"],
                             neg_color=row["negative_color"],
                             truth=E.harness.label_strips(row), pred=dp,
                             raw=raw, chosen=chosen,
                             bar_margin=float(top2.max() - top2.min())))
        m = E.stats(recs)
        m.update({k: v for k, v in E.macro_and_loso(recs).items() if k != "by_source"})
        pred = np.array([r["pred"] for r in recs]); truth = np.array([r["truth"] for r in recs])
        chosen = np.array([r["chosen"] for r in recs]); margin = np.array([r["bar_margin"] for r in recs])
        exact = ~(pred[:, :26] != truth[:, :26]).any(axis=1)
        decline_tau = (chosen[:, :26].min(1) < 0.6) | (margin < 0.55)
        m["decline_rate_tau"] = float(decline_tau.mean())
        m["confident_wrong_tau"] = int(((~decline_tau) & ~exact).sum())
        out["cells"][f"{name}_{corner}"] = m
        print(corner, name, "exact", m["exact"], "pp", round(100*m["per_point"],2),
              "corr", round(m["mean_corrections"],3), "occ", round(100*m["occupied_accuracy"],2),
              "empty", round(100*m["empty_accuracy"],2), "bar", m["bar_nonzero"],
              "FP", m["bar_empty_to_occupied"], "decline", m["decline_rate"],
              "decline_tau", m["decline_rate_tau"], "CW", m["confident_wrong"], m["confident_wrong_tau"],
              "macro_pp", round(100*m["macro_per_point"],2), flush=True)
        if name == "E10":
            with open(os.path.join(ROOT, "iter19-combined", f"per-frame-E10-{corner}-221.jsonl"), "w") as f:
                for r in recs:
                    f.write(json.dumps({"source_id": r["source_id"], "frame": r["frame"],
                                        "pred": [int(v) for v in r["pred"]],
                                        "truth": [int(v) for v in r["truth"]],
                                        "bar_margin": r["bar_margin"]}) + "\n")
# reproduction gate for v14
va = out["cells"]["v14_auto"]; vm = out["cells"]["v14_manual"]
assert va["exact"] == "21/221" and abs(va["per_point"] - 0.766) < 0.002, va
assert vm["exact"] == "21/221", vm
print("v14 reproduction gate PASS")
json.dump(out, open(os.path.join(ROOT, "iter19-combined/metrics-E10-all221-honest.json"), "w"), indent=1)
print("wrote metrics-E10-all221-honest.json")
