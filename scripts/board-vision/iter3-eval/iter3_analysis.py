#!/usr/bin/env python3
"""Iteration 3 analyses on top of eval_real.py (v2 model, 61 real frames).

Sections:
  1. raw vs totals-DP (dp) vs dp28 ablation, overall and per source.
  2. Uncertainty calibration, leave-one-source-out (LOSO) only for any
     fitted quantity: temperature scaling fitted on 9 sources and
     evaluated on the held-out source; decline and strip-flag
     thresholds selected on 9 sources by a predeclared rule and
     applied to the held-out source. Reliability bins and the full
     threshold sweep on all 61 frames are descriptive reporting only,
     never used to pick a threshold. Any threshold named in the
     results is labeled LOSO-derived.
  3. Corner jitter sensitivity: independent Gaussian noise added to
     each manual corner, sigma in original image pixels, several
     seeds per sigma. Informs the renderer corner-jitter range.
  4. Automatic corner detection prototype (corner_detect.py) measured
     against manual corners, plus downstream per-point accuracy with
     auto corners versus manual corners. The detector was developed
     while looking at these same frames, so its numbers are a
     prototype measurement on the development set, not held-out
     generalization. That caveat is stated wherever the numbers go.

No training on real labels anywhere. Frames are local only.

Usage: python3 iter3_analysis.py [--skip-jitter] [--skip-corners]
Writes metrics-iter3-eval.json next to this file and prints a summary.
"""

import argparse
import json
import os
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eval_real as E

HERE = os.path.dirname(os.path.abspath(__file__))


# ------------------------------------------------------------ calibration

def strip_arrays(records):
    """(n, 26) confidence, correctness, true-class prob, source list."""
    conf = np.array([r["probs_label"][:26].max(axis=1) for r in records])
    pred = np.array([r["pred"][:26] for r in records])
    truth = np.array([r["truth"][:26] for r in records])
    true_prob = np.array([[r["probs_label"][i, r["truth"][i] + 8]
                           for i in range(26)] for r in records])
    sources = [r["source_id"] for r in records]
    return conf, pred == truth, true_prob, sources, pred, truth


BIN_EDGES = [0.0, 0.3, 0.5, 0.6, 0.7, 0.8, 0.9, 0.95, 1.0001]


def reliability_bins(conf, correct):
    bins = []
    for lo, hi in zip(BIN_EDGES[:-1], BIN_EDGES[1:]):
        m = (conf >= lo) & (conf < hi)
        bins.append({
            "lo": lo, "hi": min(hi, 1.0), "n": int(m.sum()),
            "mean_confidence": float(conf[m].mean()) if m.any() else None,
            "accuracy": float(correct[m].mean()) if m.any() else None,
        })
    return bins


def ece(conf, correct, n_bins=10):
    edges = np.linspace(0, 1, n_bins + 1)
    total = conf.size
    out = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (conf >= lo) & (conf < hi if hi < 1 else conf <= hi)
        if m.any():
            out += (m.sum() / total) * abs(conf[m].mean() - correct[m].mean())
    return float(out)


def apply_temperature(probs, temp):
    logits = np.log(np.maximum(probs, 1e-12)) / temp
    logits = logits - logits.max(axis=-1, keepdims=True)
    e = np.exp(logits)
    return e / e.sum(axis=-1, keepdims=True)


def fit_temperature(probs, truth_idx):
    """Fit scalar temperature by NLL grid + local refine. probs (..., 17)."""
    flat_p = probs.reshape(-1, 17)
    flat_t = truth_idx.reshape(-1)

    def nll(temp):
        cal = apply_temperature(flat_p, temp)
        return float(-np.log(np.maximum(
            cal[np.arange(len(flat_t)), flat_t], 1e-12)).mean())

    grid = np.exp(np.linspace(np.log(0.2), np.log(20.0), 80))
    vals = [nll(t) for t in grid]
    best = float(grid[int(np.argmin(vals))])
    for _ in range(3):
        grid = np.linspace(best * 0.85, best * 1.18, 40)
        vals = [nll(t) for t in grid]
        best = float(grid[int(np.argmin(vals))])
    return best


def calibration_loso(records):
    """LOSO temperature scaling + pooled held-out reliability."""
    probs = np.array([r["probs_label"][:26] for r in records])  # (n,26,17)
    truth = np.array([r["truth"][:26] for r in records])
    truth_idx = truth + 8
    sources = np.array([r["source_id"] for r in records])
    conf, correct, true_prob, _, _, _ = strip_arrays(records)

    folds = []
    cal_conf = np.zeros_like(conf)
    cal_true = np.zeros_like(true_prob)
    for src in sorted(set(sources)):
        test = sources == src
        train = ~test
        temp = fit_temperature(probs[train], truth_idx[train])
        cal = apply_temperature(probs[test], temp)
        cal_conf[test] = cal.max(axis=2)
        cal_true[test] = np.array(
            [[cal[i, j, truth_idx[test][i, j]] for j in range(26)]
             for i in range(test.sum())])
        folds.append({
            "held_out_source": src,
            "n_frames": int(test.sum()),
            "temperature_loso": temp,
            "held_out_nll_raw": float(-np.log(np.maximum(true_prob[test], 1e-12)).mean()),
            "held_out_nll_calibrated": float(-np.log(np.maximum(cal_true[test], 1e-12)).mean()),
            "held_out_ece_raw": ece(conf[test], correct[test]),
            "held_out_ece_calibrated": ece(cal_conf[test], correct[test]),
            "held_out_strip_accuracy": float(correct[test].mean()),
            "held_out_mean_confidence_raw": float(conf[test].mean()),
            "held_out_mean_confidence_calibrated": float(cal_conf[test].mean()),
        })
    pooled = {
        "method": "leave-one-source-out temperature scaling; temperature "
                  "fitted on the other 9 sources, evaluated on the held-out "
                  "source, pooled over all held-out strips",
        "temperature_loso_mean": float(np.mean([f["temperature_loso"] for f in folds])),
        "temperature_loso_range": [float(np.min([f["temperature_loso"] for f in folds])),
                                   float(np.max([f["temperature_loso"] for f in folds]))],
        "nll_raw": float(-np.log(np.maximum(true_prob, 1e-12)).mean()),
        "nll_calibrated_loso": float(-np.log(np.maximum(cal_true, 1e-12)).mean()),
        "ece_raw": ece(conf, correct),
        "ece_calibrated_loso": ece(cal_conf, correct),
        "mean_confidence_raw": float(conf.mean()),
        "mean_confidence_calibrated_loso": float(cal_conf.mean()),
        "strip_accuracy": float(correct.mean()),
        "reliability_bins_raw_descriptive": reliability_bins(conf, correct),
        "reliability_bins_calibrated_loso": reliability_bins(cal_conf, correct),
        "folds": folds,
    }
    return pooled


def decline_sweep_descriptive(records):
    """Full-set sweep. Descriptive only; do not pick a threshold from it."""
    conf, correct, _, _, pred, truth = strip_arrays(records)
    min_conf = conf.min(axis=1)
    exact = correct.all(axis=1)
    rows = []
    for t in [round(0.05 * i, 2) for i in range(0, 20)]:
        accepted = min_conf >= t
        rows.append({
            "threshold_min_strip_conf": t,
            "decline_rate": float((~accepted).mean()),
            "accepted": int(accepted.sum()),
            "exact_among_accepted": (float(exact[accepted].mean())
                                     if accepted.any() else None),
            "confident_wrong_among_accepted": int((accepted & ~exact).sum()),
        })
    return rows


def decline_threshold_loso(records):
    """Predeclared rule, LOSO: on the 9 training sources pick the
    smallest grid threshold whose accepted boards contain zero wrong
    boards (accepted confident-wrong = 0). If no grid threshold up to
    0.95 achieves that, pick 0.95 and say so. Apply to held-out source.
    """
    conf, correct, _, sources_list, _, _ = strip_arrays(records)
    sources = np.array(sources_list)
    min_conf = conf.min(axis=1)
    exact = correct.all(axis=1)
    grid = [round(0.01 * i, 2) for i in range(0, 96)]
    folds = []
    pooled_accepted = np.zeros(len(records), dtype=bool)
    for src in sorted(set(sources)):
        test = sources == src
        train = ~test
        chosen, rule_met = None, False
        for t in grid:
            acc = train & (min_conf >= t)
            if int((acc & ~exact).sum()) == 0:
                chosen, rule_met = t, True
                break
        if chosen is None:
            chosen = grid[-1]
        acc_test = test & (min_conf >= chosen)
        pooled_accepted |= acc_test
        folds.append({
            "held_out_source": src,
            "threshold_loso_derived": chosen,
            "rule_met_on_train_sources": rule_met,
            "train_accepted": int((train & (min_conf >= chosen)).sum()),
            "held_out_accepted": int(acc_test.sum()),
            "held_out_confident_wrong": int((acc_test & ~exact).sum()),
        })
    return {
        "rule": "smallest grid threshold (0 to 0.95 step 0.01) with zero "
                "wrong boards among accepted on the 9 training sources; "
                "LOSO-derived, applied to the held-out source",
        "folds": folds,
        "pooled_held_out_accepted": int(pooled_accepted.sum()),
        "pooled_held_out_decline_rate": float((~pooled_accepted).mean()),
        "pooled_held_out_confident_wrong": int((pooled_accepted & ~exact).sum()),
        "pooled_held_out_exact_among_accepted": (
            float(exact[pooled_accepted].mean()) if pooled_accepted.any() else None),
    }


def strip_flag_loso(records):
    """LOSO strip-level flagging for review: flag strips with conf < t.
    Rule A: t maximizes F1 for detecting wrong strips on train sources.
    Rule B: smallest t with accuracy among unflagged strips >= 0.90 on
    train sources (0.99 cap, flagged if unmet). Applied held-out.
    """
    conf, correct, _, sources_list, _, _ = strip_arrays(records)
    sources = np.array(sources_list)
    grid = [round(0.01 * i, 2) for i in range(5, 100)]
    out = {}
    for rule in ("f1", "unflagged_accuracy_0.90"):
        folds = []
        pooled_flag = np.zeros_like(correct)
        for src in sorted(set(sources)):
            test = sources == src
            train = ~test
            best_t, best_val, met = grid[-1], -1.0, False
            for t in grid:
                flag_tr = conf[train] < t
                if rule == "f1":
                    tp = int((flag_tr & ~correct[train]).sum())
                    fp = int((flag_tr & correct[train]).sum())
                    fn = int((~flag_tr & ~correct[train]).sum())
                    val = 2 * tp / max(2 * tp + fp + fn, 1)
                    if val > best_val:
                        best_t, best_val, met = t, val, True
                else:
                    unflagged = ~flag_tr
                    acc = correct[train][unflagged].mean() if unflagged.any() else 0.0
                    if acc >= 0.90:
                        best_t, best_val, met = t, float(acc), True
                        break
            flag_te = conf[test] < best_t
            pooled_flag[test] = flag_te
            folds.append({"held_out_source": src,
                          "threshold_loso_derived": best_t,
                          "rule_met_on_train_sources": met})
        tp = int((pooled_flag & ~correct).sum())
        fp = int((pooled_flag & correct).sum())
        fn = int((~pooled_flag & ~correct).sum())
        unflagged = ~pooled_flag
        out[rule] = {
            "folds": folds,
            "pooled_held_out_flag_rate": float(pooled_flag.mean()),
            "pooled_held_out_flag_precision_wrong": tp / max(tp + fp, 1),
            "pooled_held_out_flag_recall_wrong": tp / max(tp + fn, 1),
            "pooled_held_out_unflagged_strip_accuracy": (
                float(correct[unflagged].mean()) if unflagged.any() else None),
            "pooled_held_out_flagged_strip_accuracy": (
                float(correct[pooled_flag].mean()) if pooled_flag.any() else None),
        }
    return out


# ----------------------------------------------------------------- jitter

def corner_jitter(rows, model, sigmas=(0, 2, 5, 10, 15, 20, 30, 40),
                  reps=8, seed=20261212):
    """Independent Gaussian corner noise, sigma in original image px."""
    rng = np.random.default_rng(seed)
    base = []
    for row in rows:
        corners, _ = E.resolve_corners(row)
        base.append((row, np.array(corners, dtype=float)))
    # rectified px per original px, from field width 288 rectified px
    scales = [288.0 / (c[1, 0] - c[0, 0]) for _, c in base]
    results = []
    for sigma in sigmas:
        n_rep = 1 if sigma == 0 else reps
        per_point, mean_corr, exacts, declines = [], [], [], []
        for _ in range(n_rep):
            wrong_pts, wrong26, exact, decline = [], [], [], []
            for row, corners in base:
                noisy = corners + (rng.normal(0, sigma, corners.shape)
                                   if sigma > 0 else 0.0)
                arr = E.warp_frame(row["frame_path"],
                                   [tuple(c) for c in noisy])
                probs = E.probs_to_label_space(
                    model.predict_probs(arr), E.sign_for_row(row))
                counts, chosen = E.decode_raw(probs)
                truth = E.label_strips(row)
                wrong_pts.append(counts[:24] != truth[:24])
                wrong26.append(counts[:26] != truth[:26])
                exact.append(bool((counts[:26] == truth[:26]).all()))
                decline.append(bool(chosen[:26].min() < 0.6))
            per_point.append(1.0 - np.mean(wrong_pts))
            mean_corr.append(np.mean([w.sum() for w in wrong26]))
            exacts.append(np.mean(exact))
            declines.append(np.mean(decline))
        results.append({
            "sigma_original_px": sigma,
            "sigma_rectified_px_approx": float(sigma * np.mean(scales)),
            "reps": n_rep,
            "per_point_mean": float(np.mean(per_point)),
            "per_point_std_across_reps": float(np.std(per_point)),
            "mean_corrections_mean": float(np.mean(mean_corr)),
            "exact_mean": float(np.mean(exacts)),
            "decline_rate_mean": float(np.mean(declines)),
        })
        print(f"jitter sigma={sigma}px rectified~{sigma*np.mean(scales):.1f}px "
              f"per_point={np.mean(per_point):.4f} "
              f"mean_corr={np.mean(mean_corr):.2f}", flush=True)
    return {
        "method": "independent Gaussian noise per corner coordinate, "
                  "sigma in original image pixels, raw argmax decoding, "
                  f"{reps} seeds per nonzero sigma, seed {seed}",
        "mean_rectified_px_per_original_px": float(np.mean(scales)),
        "by_sigma": results,
    }


# ------------------------------------------------------------------ main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-jitter", action="store_true")
    ap.add_argument("--skip-corners", action="store_true")
    ap.add_argument("--jitter-reps", type=int, default=8)
    args = ap.parse_args()

    rows = E.load_labels(E.DEFAULT_LABELS)
    model = E.StripModel(E.DEFAULT_INFERENCE, E.DEFAULT_MODEL)
    print(f"labeled frames: {len(rows)}", flush=True)

    metrics = {
        "iteration": 3,
        "child": "B eval harness, totals DP, calibration, corner prototype",
        "model": "sim-prototype-v2/model_v2.npz via sim-prototype-v2/inference.py",
        "labels": E.DEFAULT_LABELS,
        "n_labeled_frames": len(rows),
        "n_sources": len({r['source_id'] for r in rows}),
        "corners": {
            "from_row_board_corners_px": sum(
                1 for r in rows if E.resolve_corners(r)[1] == "row"),
            "fallback_per_source_iter2": sum(
                1 for r in rows if E.resolve_corners(r)[1] == "fallback_per_source"),
        },
        "definitions": {
            "exact": "all 24 points and both bar counts correct; tray not "
                     "read in this warp, borne off via totals only",
            "decline": "min chosen-class probability over 26 strips < 0.6",
            "confident_wrong": "mean strip confidence >= 0.90 and min >= 0.75 "
                               "over 26 strips and board wrong (iteration 2 "
                               "real-eval definition); strict variant also "
                               "requires predicted points+bar totals 15/15",
        },
    }

    records_by_decode = {}
    for decode in ("raw", "dp", "dp28"):
        records = E.collect_predictions(rows, model, decode=decode)
        records_by_decode[decode] = records
        metrics[f"decode_{decode}"] = E.evaluate(records)
        o = metrics[f"decode_{decode}"]["overall"]
        print(f"{decode}: exact {o['exact_count']}/{o['n']} "
              f"per_point {o['per_point']:.4f} mean_corr {o['mean_corrections']:.2f} "
              f"decline {o['decline_rate']:.3f} conf_wrong {o['confident_wrong']}",
              flush=True)

    raw = records_by_decode["raw"]
    metrics["calibration_loso"] = calibration_loso(raw)
    metrics["decline_sweep_descriptive_only"] = decline_sweep_descriptive(raw)
    metrics["decline_threshold_loso"] = decline_threshold_loso(raw)
    metrics["strip_flag_loso"] = strip_flag_loso(raw)
    cal = metrics["calibration_loso"]
    print(f"calibration LOSO: T mean {cal['temperature_loso_mean']:.2f} "
          f"range {cal['temperature_loso_range']} "
          f"NLL {cal['nll_raw']:.3f} -> {cal['nll_calibrated_loso']:.3f} "
          f"ECE {cal['ece_raw']:.3f} -> {cal['ece_calibrated_loso']:.3f}",
          flush=True)
    print("decline LOSO:", json.dumps(
        {k: v for k, v in metrics["decline_threshold_loso"].items()
         if k != "folds"}), flush=True)

    if not args.skip_jitter:
        metrics["corner_jitter"] = corner_jitter(
            rows, model, reps=args.jitter_reps)

    if not args.skip_corners:
        import corner_detect
        metrics["auto_corners"] = corner_detect.evaluate_auto_corners(rows, model)
        ac = metrics["auto_corners"]
        print(f"auto corners: mean err {ac['mean_corner_error_px']:.1f}px "
              f"within10 {ac['frac_corners_within_10px']:.3f} "
              f"within20 {ac['frac_corners_within_20px']:.3f} "
              f"downstream per_point {ac['downstream_auto']['per_point']:.4f} "
              f"vs manual {ac['downstream_manual']['per_point']:.4f}",
              flush=True)

    out_path = os.path.join(HERE, "metrics-iter3-eval.json")
    with open(out_path, "w") as f:
        json.dump(metrics, f, indent=1)
    print("wrote", out_path)
    return 0


if __name__ == "__main__":
    sys.exit(main())
