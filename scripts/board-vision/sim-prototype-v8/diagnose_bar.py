#!/usr/bin/env python3
"""Iteration 8 bar diagnosis, v6 phase A. No training, no tuning.

Expanded93 is development-set in part. Unseen31 (pristine15 plus
new16) is reported only, never used for selection or tuning here.
Mandatory review retained. Frames local only, never committed.
"""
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
LABELS = os.path.expanduser(
    "~/workspace/goals/backgammon-mastermind-board-scanner/"
    "hidden_files/real-eval-labels.jsonl")
PRISTINE = {"n4vUXc_UE6k", "QpmQhMLfMMA", "GmqfY2a1qjU", "bPJNa7LZCIc"}
NEW16 = {"Fk3RNL2RxSg", "xzKW7xLlExE", "VQWSsSpcGhs", "zndiQmd15B8"}


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    spec.loader.exec_module(mod)
    return mod


harness = load("eval_real", os.path.join(ROOT, "iter3-eval", "eval_real.py"))
inf6 = load("inference_v6", os.path.join(
    ROOT, "iter6-train", "sim-prototype-v6", "inference_v6.py"))
PARAMS = inf6.load_params(os.path.join(ROOT, "iter6-train", "model_v6.npz"))


def key(r):
    return r["source_id"] + "|" + os.path.basename(r["frame_path"])


def corrected_sign(row):
    # Cream is lighter than black. The harness whitelist
    # {white, red, green} misses cream, flipping every Danish sign.
    return 1 if row["positive_color"] in {"white", "red", "green",
                                           "cream"} else -1


def predict(arr, mask_bar=False):
    feats = inf6.extract_features(arr)
    if mask_bar:
        grid = feats.reshape(28, 28, 12, 3).copy()
        grid[24:26, :, [0, 1, 2, 9, 10, 11], :] = 128
        feats = grid.reshape(28, -1)
    return inf6.apply_temperature(inf6.forward(PARAMS, feats))


def collect(rows, corners_map, mask_bar=False, sign_fn=None):
    sign_fn = sign_fn or harness.sign_for_row
    recs = []
    for row in rows:
        corners = corners_map[key(row)] if corners_map else \
            harness.resolve_corners(row)[0]
        arr = harness.warp_frame(row["frame_path"], corners)
        probs = harness.probs_to_label_space(
            predict(arr, mask_bar), sign_fn(row))
        dp, chosen = harness.decode_totals_dp(probs)
        raw, raw_chosen = harness.decode_raw(probs)
        recs.append(dict(source_id=row["source_id"],
                         frame=os.path.basename(row["frame_path"]),
                         pos_color=row["positive_color"],
                         neg_color=row["negative_color"],
                         truth=harness.label_strips(row), pred=dp,
                         raw=raw, chosen=chosen, probs=probs,
                         corners=corners))
    return recs


def bar_stats(recs, field="pred"):
    pred = np.array([r[field] for r in recs])[:, 24:26]
    truth = np.array([r["truth"] for r in recs])[:, 24:26]
    nz = truth != 0
    return dict(
        n_frames=len(recs),
        bar_acc=float((pred == truth).mean()),
        nonzero_n=int(nz.sum()),
        nonzero_correct=int((nz & (pred == truth)).sum()),
        nonzero_to_empty=int((nz & (pred == 0)).sum()),
        nonzero_wrong_count=int((nz & (pred != 0)
                                 & (pred != truth)).sum()),
        empty_n=int((~nz).sum()),
        empty_correct=int(((~nz) & (pred == 0)).sum()),
        empty_to_occupied=int(((~nz) & (pred != 0)).sum()),
        truth_counts=collections.Counter(
            int(v) for v in truth[nz]).most_common(),
        pred_on_nonzero=collections.Counter(
            int(v) for v in pred[nz]).most_common(),
        pred_on_empty=collections.Counter(
            int(v) for v in pred[~nz]).most_common())


def board_stats(recs):
    pred = np.array([r["pred"] for r in recs])
    truth = np.array([r["truth"] for r in recs])
    chosen = np.array([r["chosen"] for r in recs])
    exact = ~(pred[:, :26] != truth[:, :26]).any(axis=1)
    occ = truth[:, :24] != 0
    return dict(
        n=len(recs), exact=int(exact.sum()),
        per_point=float((pred[:, :24] == truth[:, :24]).mean()),
        corrections=float((pred[:, :26] != truth[:, :26]).sum(1).mean()),
        empty_acc=float((pred[:, :24][~occ] == 0).mean()),
        occupied_acc=float((pred[:, :24][occ] == truth[:, :24][occ]).mean()),
        occupied_to_empty=int((occ & (pred[:, :24] == 0)).sum()),
        empty_to_occupied=int(((~occ) & (pred[:, :24] != 0)).sum()),
        sign_flips=int((occ & (pred[:, :24] != 0)
                        & ((pred[:, :24] > 0) != (truth[:, :24] > 0))).sum()),
        decline=float((chosen[:, :26].min(1) < 0.6).mean()),
        confident_wrong=int((((chosen[:, :26].mean(1) >= 0.90)
                              & (chosen[:, :26].min(1) >= 0.75))
                             & ~exact).sum()),
        bar=bar_stats(recs), bar_raw=bar_stats(recs, "raw"))


def neighbor_stats(recs):
    """Bar outcome split by adjacent point occupancy (top strips 5,6
    flank the top bar strip; bottom strips 17,18 flank the bottom)."""
    out = {}
    for label, want_nz in (("nonzero", True), ("empty", False)):
        for neigh in ("neighbor_occupied", "neighbors_empty",
                      "neighbor_same_sign", "neighbor_opp_sign"):
            tot = correct = to_empty = to_occ = 0
            for r in recs:
                for strip, adj in ((24, (5, 6)), (25, (17, 18))):
                    t = r["truth"][strip]
                    if (t != 0) != want_nz:
                        continue
                    adj_vals = [r["truth"][a] for a in adj]
                    if neigh == "neighbor_occupied" and not any(adj_vals):
                        continue
                    if neigh == "neighbors_empty" and any(adj_vals):
                        continue
                    sign = 1 if strip == 24 else -1
                    if neigh == "neighbor_same_sign" and not any(
                            v * sign > 0 for v in adj_vals):
                        continue
                    if neigh == "neighbor_opp_sign" and not any(
                            v * sign < 0 for v in adj_vals):
                        continue
                    tot += 1
                    p = r["pred"][strip]
                    correct += int(p == t)
                    to_empty += int(t != 0 and p == 0)
                    to_occ += int(t == 0 and p != 0)
            out[f"{label}_{neigh}"] = dict(n=tot, correct=correct,
                                           to_empty=to_empty,
                                           to_occupied=to_occ)
    return out


def bar_prob_stats(recs):
    rows = []
    for r in recs:
        for strip in (24, 25):
            t = int(r["truth"][strip])
            rows.append((t, float(r["probs"][strip, t + 8]),
                         float(r["probs"][strip, 8]),
                         float(r["probs"][strip].max()),
                         int(r["probs"][strip].argmax() - 8)))
    nz = [x for x in rows if x[0] != 0]
    em = [x for x in rows if x[0] == 0]
    return dict(
        nonzero_mean_p_true=float(np.mean([x[1] for x in nz])),
        nonzero_mean_p_empty=float(np.mean([x[2] for x in nz])),
        nonzero_raw_argmax_correct=int(sum(x[4] == x[0] for x in nz)),
        nonzero_raw_argmax_empty=int(sum(x[4] == 0 for x in nz)),
        empty_mean_p_empty=float(np.mean([x[2] for x in em])),
        empty_raw_argmax_empty=int(sum(x[4] == 0 for x in em)),
        empty_n=len(em), nonzero_n=len(nz))


def main():
    rows = harness.load_labels(LABELS)
    auto = {}
    for name in ("iter6-combined/auto-corners-108.json",
                 "iter7-data/auto-corners-pristine-iter7.json"):
        auto.update(json.load(open(os.path.join(ROOT, name))))
    assert len(auto) == 124, len(auto)
    subsets = {
        "expanded93": [r for r in rows if r["source_id"] not in PRISTINE
                       and r["source_id"] not in NEW16],
        "unseen31": [r for r in rows if r["source_id"] in PRISTINE
                     or r["source_id"] in NEW16],
        "pristine15": [r for r in rows if r["source_id"] in PRISTINE],
        "new16": [r for r in rows if r["source_id"] in NEW16],
        "all124": rows,
    }
    print({k: len(v) for k, v in subsets.items()})
    print("positive colors", collections.Counter(
        r["positive_color"] for r in rows))
    out = {"note": "v6 phase A; expanded93 development-set in part; "
                   "unseen31 report only, not selection or tuning; "
                   "mandatory review retained",
           "subsets": {}}
    cache = {}
    for sname, srows in subsets.items():
        out["subsets"][sname] = {}
        for corner in ("manual", "auto"):
            cmap = auto if corner == "auto" else None
            recs = collect(srows, cmap)
            cache[(sname, corner)] = recs
            stats = board_stats(recs)
            stats["neighbor"] = neighbor_stats(recs)
            stats["bar_probs"] = bar_prob_stats(recs)
            out["subsets"][sname][corner] = stats
            print(sname, corner, "exact", stats["exact"], "/", stats["n"],
                  "pp", round(stats["per_point"], 4),
                  "corr", round(stats["corrections"], 2),
                  "bar_nz", stats["bar"]["nonzero_correct"], "/",
                  stats["bar"]["nonzero_n"], "raw_bar_nz",
                  stats["bar_raw"]["nonzero_correct"], "/",
                  stats["bar_raw"]["nonzero_n"],
                  "bar_empty_fp", stats["bar"]["empty_to_occupied"],
                  "raw_fp", stats["bar_raw"]["empty_to_occupied"],
                  "flips", stats["sign_flips"], flush=True)
    # Mask-only ablation, v6 weights, bar neighbor columns masked.
    out["mask_only_v6_weights"] = {}
    for sname in ("expanded93", "unseen31"):
        for corner in ("manual", "auto"):
            cmap = auto if corner == "auto" else None
            recs = collect(subsets[sname], cmap, mask_bar=True)
            stats = board_stats(recs)
            out["mask_only_v6_weights"][f"{sname}_{corner}"] = stats
            print("mask-only", sname, corner, "exact", stats["exact"],
                  "pp", round(stats["per_point"], 4),
                  "bar_nz", stats["bar"]["nonzero_correct"], "/",
                  stats["bar"]["nonzero_n"], "raw_bar_nz",
                  stats["bar_raw"]["nonzero_correct"],
                  "bar_fp", stats["bar"]["empty_to_occupied"], flush=True)
    # Danish sign audit.
    danish = [r for r in rows if r["source_id"] == "n4vUXc_UE6k"]
    out["danish"] = {}
    for corner in ("manual", "auto"):
        cmap = auto if corner == "auto" else None
        for sname, fn in (("harness_sign", harness.sign_for_row),
                          ("corrected_sign", corrected_sign)):
            recs = collect(danish, cmap, sign_fn=fn)
            stats = board_stats(recs)
            out["danish"][f"{corner}_{sname}"] = stats
            print("danish", corner, sname, "exact", stats["exact"],
                  "pp", round(stats["per_point"], 4), "corr",
                  round(stats["corrections"], 2), "flips",
                  stats["sign_flips"], "bar_nz",
                  stats["bar"]["nonzero_correct"], "/",
                  stats["bar"]["nonzero_n"], flush=True)
    # Corrected-sign unseen31 for the record (report only).
    out["unseen31_corrected_sign"] = {}
    for corner in ("manual", "auto"):
        cmap = auto if corner == "auto" else None
        recs = collect(subsets["unseen31"], cmap, sign_fn=corrected_sign)
        stats = board_stats(recs)
        out["unseen31_corrected_sign"][corner] = stats
        print("unseen31 corrected", corner, "exact", stats["exact"],
              "pp", round(stats["per_point"], 4), "corr",
              round(stats["corrections"], 2), "bar_nz",
              stats["bar"]["nonzero_correct"], "/",
              stats["bar"]["nonzero_n"], flush=True)
    # Ow registration interaction.
    ow = [r for r in rows if r["source_id"] == "Ow_-WNcpLKo"]
    out["ow"] = {}
    dists = []
    for r in ow:
        man = np.array(harness.resolve_corners(r)[0], dtype=float)
        aut = np.array(auto[key(r)], dtype=float)
        dists.append(float(np.linalg.norm(man - aut, axis=1).mean()))
    out["ow"]["mean_corner_distance_px"] = float(np.mean(dists))
    out["ow"]["per_frame_corner_distance_px"] = [
        round(d, 1) for d in dists]
    # All-source corner distances for context.
    by_src = collections.defaultdict(list)
    for r in rows:
        man = np.array(harness.resolve_corners(r)[0], dtype=float)
        aut = np.array(auto[key(r)], dtype=float)
        by_src[r["source_id"]].append(
            float(np.linalg.norm(man - aut, axis=1).mean()))
    out["corner_distance_by_source"] = {
        s: round(float(np.mean(v)), 1) for s, v in sorted(by_src.items())}
    for corner in ("manual", "auto"):
        cmap = auto if corner == "auto" else None
        recs = collect(ow, cmap)
        stats = board_stats(recs)
        out["ow"][corner] = stats
        print("ow", corner, "exact", stats["exact"], "pp",
              round(stats["per_point"], 4), "empty_acc",
              round(stats["empty_acc"], 4), "empty_to_occ",
              stats["empty_to_occupied"], "occ_acc",
              round(stats["occupied_acc"], 4), flush=True)
    print("ow corner dist", out["ow"]["mean_corner_distance_px"],
          out["corner_distance_by_source"])
    # Per-source bar, expanded93 auto and manual.
    out["bar_by_source_expanded93"] = {}
    for corner in ("manual", "auto"):
        recs = cache[("expanded93", corner)]
        by = collections.defaultdict(list)
        for r in recs:
            by[r["source_id"]].append(r)
        out["bar_by_source_expanded93"][corner] = {
            s: bar_stats(v) for s, v in sorted(by.items())}
    with open(os.path.join(HERE, "diagnosis-bar-v6.json"), "w") as f:
        json.dump(out, f, indent=1, default=str)
    print("wrote diagnosis-bar-v6.json")


if __name__ == "__main__":
    main()
