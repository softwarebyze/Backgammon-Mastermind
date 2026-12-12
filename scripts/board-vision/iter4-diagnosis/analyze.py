#!/usr/bin/env python3
"""Iteration 4 error diagnosis for v3+DP on 73 real frames.

Reads labels plus the per-frame v3 DP output rerun for 73 frames
(per-frame-v3-dp-73.jsonl, reproduced from iter3-eval/eval_real.py;
the iter3 per-frame file only had 61 rows). Recomputes strip
probabilities for sign-mass, rank, and registration-offset tests.
Frames are local evaluation data only. No training on real labels:
offset tests are diagnostics, and any offset chosen from them must
be revalidated on held-out sources before it is claimed.

Usage:
    python3 analyze.py              # breakdown + offset tests
    python3 analyze.py --synthetic  # plus renderer probes (slow)
Writes summary.json next to this script.
"""
import argparse
import collections
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "iter3-eval"))
sys.path.insert(0, os.path.join(ROOT, "sim-prototype-v3"))
import eval_real as E  # noqa: E402
import inference_v3 as I  # noqa: E402

MODEL = os.path.join(ROOT, "sim-prototype-v3", "model_v3.npz")
PER_FRAME = os.path.join(HERE, "per-frame-v3-dp-73.jsonl")


def etype(t, p):
    if t == p:
        return "correct"
    if t == 0:
        return "empty_to_occupied"
    if p == 0:
        return "occupied_to_empty"
    if np.sign(t) != np.sign(p):
        return "color_flip"
    return "same_sign_off_by_1" if abs(abs(p) - abs(t)) == 1 else "same_sign_off_by_2plus"


def slice_stats(recs):
    n = len(recs)
    wrong = sum(r["pred"] != r["truth"] for r in recs)
    occ = [r for r in recs if r["truth"] != 0]
    return {
        "n": n, "wrong": wrong,
        "acc": round(100 * (n - wrong) / n, 1) if n else None,
        "mae": round(float(np.mean([abs(r["pred"] - r["truth"]) for r in recs])), 2) if n else None,
        "occupied_n": len(occ),
        "occupied_acc": round(100 * np.mean([r["pred"] == r["truth"] for r in occ]), 1) if occ else None,
        "occupied_to_empty": sum(r["pred"] == 0 for r in occ),
        "error_types": dict(collections.Counter(etype(r["truth"], r["pred"]) for r in recs)),
    }


def grouped(recs, key):
    out = {}
    for k in sorted(set(key(r) for r in recs), key=str):
        out[str(k)] = slice_stats([r for r in recs if key(r) == k])
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true",
                    help="also run renderer theme/geometry probes")
    ap.add_argument("--synthetic-n", type=int, default=60)
    args = ap.parse_args()

    rows = E.load_labels(E.DEFAULT_LABELS)
    per = [json.loads(l) for l in open(PER_FRAME)]
    assert len(rows) == len(per) == 73, (len(rows), len(per))
    for r, p in zip(rows, per):
        assert r["source_id"] == p["source_id"]
        assert os.path.basename(r["frame_path"]) == p["frame"]

    rects = []
    for r in rows:
        corners, _ = E.resolve_corners(r)
        rects.append(E.warp_frame(r["frame_path"], corners))
    rects = np.array(rects)
    params = I.load_params(MODEL)

    def probs_with_offsets(off):
        feats = np.array([I.extract_features(rect, strip_offsets=off)
                          for rect in rects])
        pr = I.forward(params, feats.reshape(-1, 504)).reshape(73, 28, 17)
        return np.array([E.probs_to_label_space(pr[i], E.sign_for_row(rows[i]))
                         for i in range(73)])

    base_probs = probs_with_offsets(np.zeros((28, 2), int))
    T = np.array([p["truth"] for p in per])
    P = np.array([p["pred"] for p in per])

    recs = []
    for fi, (r, p) in enumerate(zip(rows, per)):
        _, origin = E.resolve_corners(r)
        for s in range(26):
            t, pr_ = int(T[fi, s]), int(P[fi, s])
            recs.append({
                "fi": fi, "source": r["source_id"], "frame": p["frame"],
                "strip": s, "col": s % 12 if s < 24 else None,
                "truth": t, "pred": pr_,
                "pair": r["positive_color"] + "/" + r["negative_color"],
                "true_color": (r["positive_color"] if t > 0 else
                               r["negative_color"] if t < 0 else "empty"),
                "corners_origin": origin,
                "prob": float(p["chosen_prob"][s]),
                "p_truth": float(base_probs[fi, s, t + 8]) if abs(t) <= 8 else 0.0,
                "rank": int((base_probs[fi, s] > base_probs[fi, s, t + 8]).sum()) + 1,
                "p_empty": float(base_probs[fi, s, 8]),
                "p_pos": float(base_probs[fi, s, 9:].sum()),
                "p_neg": float(base_probs[fi, s, :8].sum()),
            })
    pts = [r for r in recs if r["strip"] < 24]
    bar = [r for r in recs if r["strip"] >= 24]

    summary = {}
    summary["overall_points"] = slice_stats(pts)
    summary["overall_bar"] = slice_stats(bar)
    summary["by_source"] = grouped(pts, lambda r: r["source"])
    summary["by_height"] = grouped(pts, lambda r: abs(r["truth"]))
    summary["by_true_sign"] = grouped(pts, lambda r: int(np.sign(r["truth"])))
    summary["by_true_color"] = grouped(pts, lambda r: r["true_color"])
    summary["by_pair"] = grouped(pts, lambda r: r["pair"])
    summary["by_col"] = grouped(pts, lambda r: r["col"])
    summary["by_row"] = grouped(pts, lambda r: "top" if r["strip"] < 12 else "bottom")
    summary["by_half"] = grouped(
        pts, lambda r: "left_outer" if r["col"] < 6 else "right_home")
    summary["by_quadrant"] = grouped(pts, lambda r: (
        ("top" if r["strip"] < 12 else "bottom") + "_" +
        ("left_outer" if r["col"] < 6 else "right_home")))
    summary["by_position_class"] = grouped(pts, lambda r: (
        "edge_col0_11" if r["col"] in (0, 11) else
        "near_bar_col5_6" if r["col"] in (5, 6) else "mid"))
    summary["by_corners_origin"] = grouped(pts, lambda r: r["corners_origin"])
    summary["bar_by_strip"] = grouped(bar, lambda r: r["strip"])
    summary["bar_by_truth"] = grouped(
        bar, lambda r: "zero" if r["truth"] == 0 else "nonzero")

    wrong = [r for r in pts if r["pred"] != r["truth"]]
    summary["truth_rank_among_wrong"] = dict(collections.Counter(
        min(r["rank"], 6) for r in wrong))
    occ = [r for r in pts if r["truth"] != 0]
    summary["sign_mass"] = {
        "occupied_n": len(occ),
        "p_empty_over_half": sum(r["p_empty"] > 0.5 for r in occ),
        "correct_sign_mass_beats_empty": sum(
            (r["p_pos"] if r["truth"] > 0 else r["p_neg"]) > r["p_empty"]
            for r in occ),
        "mean_p_empty_pos_truth": round(float(np.mean(
            [r["p_empty"] for r in occ if r["truth"] > 0])), 3),
        "mean_p_empty_neg_truth": round(float(np.mean(
            [r["p_empty"] for r in occ if r["truth"] < 0])), 3),
        "mean_correct_sign_mass_pos": round(float(np.mean(
            [r["p_pos"] for r in occ if r["truth"] > 0])), 3),
        "mean_correct_sign_mass_neg": round(float(np.mean(
            [r["p_neg"] for r in occ if r["truth"] < 0])), 3),
    }

    # Registration offset diagnostics. Canonical centers are
    # 35..145 and 197..307 with bar 174 on a field warped to
    # x 24..312 (center 168): asymmetric. Symmetric centers are
    # 38..148 and 188..298 with bar 168 (left dx +3, right dx -9).
    def make_offsets(ldx, rdx, dy=0, bardx=-6):
        off = np.zeros((28, 2), int)
        for i in range(24):
            off[i] = [ldx if i % 12 < 6 else rdx, dy]
        off[24:26] = [bardx, dy]
        return off

    def offset_result(name, off):
        pr = probs_with_offsets(off)
        raw = pr[:, :24].argmax(2) - 8
        dp = np.array([E.decode_totals_dp(pr[i])[0] for i in range(73)])
        occm = T[:, :24] != 0
        return name, {
            "raw_point_acc": round(100 * float(np.mean(raw == T[:, :24])), 2),
            "dp_point_acc": round(100 * float(np.mean(dp[:, :24] == T[:, :24])), 2),
            "dp_occupied_acc": round(100 * float(
                np.mean(dp[:, :24][occm] == T[:, :24][occm])), 1),
            "dp_occupied_to_empty": int(np.sum((dp[:, :24] == 0) & occm)),
            "dp_empty_acc": round(100 * float(
                np.mean(dp[:, :24][~occm] == 0)), 1),
            "dp_bar_acc": round(100 * float(
                np.mean(dp[:, 24:26] == T[:, 24:26])), 1),
            "exact26": int(np.sum(np.all(dp[:, :26] == T[:, :26], axis=1))),
        }

    summary["offset_tests"] = dict([
        offset_result("base_canonical", np.zeros((28, 2), int)),
        offset_result("symmetric_left+3_right-9", make_offsets(3, -9)),
        offset_result("symmetric_dy+2", make_offsets(3, -9, dy=2)),
        offset_result("symmetric_dy+4", make_offsets(3, -9, dy=4)),
        offset_result("right_only_-6", make_offsets(0, -6, bardx=-3)),
        offset_result("global_dx+2", make_offsets(2, 2, bardx=2)),
        offset_result("global_dy+2", make_offsets(0, 0, dy=2, bardx=0)),
    ])

    if args.synthetic:
        summary["synthetic_probes"] = synthetic_probes(params, args.synthetic_n)

    with open(os.path.join(HERE, "summary.json"), "w") as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))


def synthetic_probes(params, n):
    """Renderer probes: which manipulation reproduces occupied_to_empty?"""
    import prototype_v3 as V
    from PIL import Image

    real_themes = [
        ((30, 40, 90), (240, 240, 240), (40, 100, 180), (20, 20, 30),
         (245, 245, 245), (40, 140, 200), (100, 90, 70)),
        ((90, 140, 130), (150, 180, 170), (110, 150, 140), (90, 60, 30),
         (245, 245, 245), (50, 60, 70), (100, 90, 70)),
        ((170, 180, 190), (240, 240, 240), (40, 110, 180), (30, 30, 30),
         (245, 245, 245), (25, 25, 25), (100, 90, 70)),
        ((190, 190, 180), (230, 60, 40), (20, 20, 20), (30, 30, 30),
         (230, 60, 40), (20, 20, 20), (100, 90, 70)),
        ((70, 80, 90), (230, 40, 60), (240, 220, 200), (30, 30, 40),
         (230, 40, 60), (30, 30, 35), (100, 90, 70)),
        ((150, 140, 210), (240, 200, 160), (210, 180, 230), (40, 40, 50),
         (245, 245, 245), (25, 25, 25), (100, 90, 70)),
        ((40, 110, 70), (240, 240, 230), (240, 90, 50), (90, 60, 30),
         (245, 245, 245), (30, 30, 30), (100, 90, 70)),
    ]

    def evalset(name, themes=None, mutate=None, post=None, seed=999):
        feats, labs = [], []
        for i in range(n):
            r = np.random.default_rng(np.random.SeedSequence([seed, i]))
            style = V.sample_style(r, "train")
            style.update(overlay_p=0.0, corner_px=0, rot_deg=0,
                         scale_jitter=0, trans_px=0, edge_stack_p=0)
            if mutate:
                mutate(style)
            arr, lab = V.render_board(r, themes or V.TRAIN_THEMES,
                                      "clean", style=style)
            if post:
                arr = post(arr)
            feats.append(I.extract_features(arr))
            labs.append(lab)
        feats, labs = np.array(feats), np.array(labs)
        pr = I.forward(params, feats.reshape(-1, 504)).reshape(n, 28, 17)
        pred, truth = pr[:, :24].argmax(2) - 8, labs[:, :24]
        occm = truth != 0
        return name, {
            "point_acc": round(100 * float(np.mean(pred == truth)), 1),
            "occupied_acc": round(100 * float(np.mean(pred[occm] == truth[occm])), 1),
            "occupied_to_empty": int(np.sum((pred == 0) & occm)),
            "occupied_n": int(occm.sum()),
            "empty_acc": round(100 * float(np.mean(pred[~occm] == 0)), 1),
        }

    def squash_y(f):
        def f2(arr):
            im = Image.fromarray(arr)
            h = int(270 * f)
            out = Image.new("RGB", (360, 270), (110, 96, 74))
            out.paste(im.resize((360, h)), (0, (270 - h) // 2))
            return np.asarray(out)
        return f2

    return dict([
        evalset("control_train_themes"),
        evalset("real_like_themes", themes=real_themes),
        evalset("separated_d21_spacing24",
                mutate=lambda s: s.update(diameter=21.0, spacing_scale=1.4)),
        evalset("point_scale_0.90", mutate=lambda s: s.update(point_scale=0.90)),
        evalset("point_scale_0.95", mutate=lambda s: s.update(point_scale=0.95)),
        evalset("shift_dx_-11", post=lambda a: np.roll(a, -11, axis=1)),
        evalset("shift_dx_+11", post=lambda a: np.roll(a, 11, axis=1)),
        evalset("vertical_squash_0.8", post=squash_y(0.8)),
    ])


if __name__ == "__main__":
    main()
