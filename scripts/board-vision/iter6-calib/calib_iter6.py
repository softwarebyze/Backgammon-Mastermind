#!/usr/bin/env python3
"""Iteration 6 worker D: calibration and acceptance for v5.

Inputs (read only):
  labels   hidden_files/real-eval-labels.jsonl (93 labeled, 14 sources)
  model    sim-prototype-v5/inference_v5.py + model_v5.npz (T=1.12 shipped)
  corners  manual (row or per-source fallback) and iter5-combined
           auto-corners-93.json (iter4 auto detector, tuned on the 77)
  check    iter5-combined/per-frame-v5-{manual,auto}-93.jsonl
           (recomputed predictions must match these exactly)

The per-frame files carry only chosen_prob, so full strip distributions
are recomputed here with the iter3 harness and verified against them.
Raw (untempered) probs are recovered by inverting T=1.12.

Analyses:
  1. LOSO temperature refit on the expanded 93, manual and auto
     separately, plus a single pooled temperature and cross-mode
     application. Pooled held-out NLL/ECE before and after.
  2. Precision/coverage for acceptance rules beyond min-confidence.
     Safety-preserving conjunctions (min_conf >= 0.6 AND ...) are the
     only recommendable family. Standalone rules are diagnostic only
     because they would weaken the 0.6 decline bar. Thresholds for
     standalone rules are also selected LOSO (fit on other sources,
     apply to the held-out source) to avoid development-set overclaim.
  3. Strip-level flagging for the review UI, LOSO threshold selection.

Hard rules honored: decline threshold stays at least 0.6, confident-
wrong must stay 0, mandatory review retained, no pushing, checkpoint
untouched. Development-set aspects are flagged in the output json.
Light CPU: single process, small arrays.
"""
import importlib.util
import json
import os
import sys
from collections import Counter

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
LABELS = os.path.expanduser(
    "~/workspace/goals/backgammon-mastermind-board-scanner/"
    "hidden_files/real-eval-labels.jsonl")
NEW_SOURCES = {"7KmvYPa0kus", "spW1KHxS2lU", "5iOq4qCi-mM"}
DECLINE = 0.6
RNG = np.random.default_rng(20261212)


def load_mod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    spec.loader.exec_module(mod)
    return mod


# ------------------------------------------------------------ data

def collect():
    harness = load_mod("eval_real", os.path.join(ROOT, "iter3-eval",
                                                "eval_real.py"))
    rows = harness.load_labels(LABELS)
    auto = {tuple(k.split("|", 1)): [tuple(c) for c in v] for k, v in
            json.load(open(os.path.join(
                ROOT, "iter5-combined", "auto-corners-93.json"))).items()}
    model = harness.StripModel(
        os.path.join(ROOT, "sim-prototype-v5", "inference_v5.py"),
        os.path.join(ROOT, "sim-prototype-v5", "model_v5.npz"))
    shipped_t = float(model.module.TEMPERATURE)
    data = {}
    for mode in ("manual", "auto"):
        override = None
        if mode == "auto":
            override = lambda row, c: auto[(row["source_id"],
                               os.path.basename(row["frame_path"]))]
        recs = harness.collect_predictions(rows, model, decode="dp",
                                           corners_override=override)
        # Verify against iter5-combined per-frame files.
        ref = [json.loads(l) for l in open(os.path.join(
            ROOT, "iter5-combined", f"per-frame-v5-{mode}-93.jsonl"))]
        assert len(ref) == len(recs) == 93
        max_chosen_diff = 0.0
        for r, q in zip(recs, ref):
            assert r["source_id"] == q["source_id"] and r["frame"] == q["frame"]
            assert list(map(int, r["pred"])) == q["pred"], (mode, q["frame"])
            assert list(map(int, r["truth"])) == q["truth"]
            max_chosen_diff = max(
                max_chosen_diff,
                float(np.abs(r["chosen_prob"] - np.array(q["chosen_prob"])).max()))
        tempered = np.array([r["probs_label"] for r in recs])  # T=1.12
        raw = np.maximum(tempered, 1e-12) ** shipped_t
        raw = raw / raw.sum(axis=2, keepdims=True)
        data[mode] = {
            "source": np.array([r["source_id"] for r in recs]),
            "frame": np.array([r["frame"] for r in recs]),
            "corners_origin": [r["corners_origin"] for r in recs],
            "truth": np.array([r["truth"] for r in recs]),
            "pred": np.array([r["pred"] for r in recs]),
            "probs_shipped": tempered,
            "probs_raw": raw,
            "verify_max_chosen_diff_vs_iter5": max_chosen_diff,
        }
        print(mode, "verified vs iter5 per-frame, max chosen diff",
              f"{max_chosen_diff:.2e}")
    return data, shipped_t


# ------------------------------------------------------------ temperature

def temper_from_raw(raw, temp):
    q = np.maximum(raw, 1e-12) ** (1.0 / temp)
    return q / q.sum(axis=-1, keepdims=True)


def strip_nll_ece(raw26, truth26, temp):
    """raw26 (n,26,17), truth26 (n,26). NLL of truth class; ECE of
    argmax confidence vs argmax correctness, 10 equal bins."""
    q = temper_from_raw(raw26, temp)
    idx = np.clip(truth26 + 8, 0, 16)
    n, s = truth26.shape
    p_truth = q[np.arange(n)[:, None], np.arange(s)[None, :], idx]
    nll = float(-np.log(np.maximum(p_truth, 1e-12)).mean())
    conf = q.max(axis=2).ravel()
    corr = ((q.argmax(axis=2) - 8) == truth26).ravel().astype(float)
    return nll, ece(conf, corr)


def ece(conf, corr, bins=10):
    out = 0.0
    for b in range(bins):
        lo, hi = b / bins, (b + 1) / bins
        m = (conf >= lo) & (conf < hi if b < bins - 1 else conf <= hi)
        if m.any():
            out += m.mean() * abs(conf[m].mean() - corr[m].mean())
    return float(out)


def fit_temperature(raw26, truth26):
    """Grid plus local refine on strip NLL. Returns (T, NLL)."""
    logp = np.log(np.maximum(raw26.reshape(-1, 17), 1e-12))
    idx = np.clip(truth26.ravel() + 8, 0, 16)
    logp_truth = logp[np.arange(len(idx)), idx]

    def nll_of_t(t):
        beta = 1.0 / t
        z = beta * logp
        lse = z.max(axis=1) + np.log(np.exp(z - z.max(axis=1, keepdims=True)).sum(axis=1))
        return float((lse - beta * logp_truth).mean())

    grid = np.arange(0.40, 3.001, 0.02)
    vals = [nll_of_t(t) for t in grid]
    t0 = float(grid[int(np.argmin(vals))])
    fine = np.arange(max(0.30, t0 - 0.03), t0 + 0.0301, 0.001)
    vals = [nll_of_t(t) for t in fine]
    t_best = float(fine[int(np.argmin(vals))])
    return t_best, nll_of_t(t_best)


def pooled_nll_ece_at_temps(raw26, truth26, temps_per_frame):
    """Each frame tempered at its own T (LOSO). Pooled strip metrics."""
    nlls, confs, corrs = [], [], []
    for i in range(len(truth26)):
        q = temper_from_raw(raw26[i], float(temps_per_frame[i]))
        idx = np.clip(truth26[i] + 8, 0, 16)
        nlls.append(-np.log(np.maximum(q[np.arange(26), idx], 1e-12)))
        confs.append(q.max(axis=1))
        corrs.append(((q.argmax(axis=1) - 8) == truth26[i]).astype(float))
    conf = np.concatenate(confs)
    corr = np.concatenate(corrs)
    return float(np.concatenate(nlls).mean()), ece(conf, corr), conf, corr


def acceptance_at_temperature(d, temp):
    """Decode is unchanged by uniform temperature. Chosen probs at temp,
    min_conf >= 0.6 acceptance and confident-wrong counts."""
    q = temper_from_raw(d["probs_raw"][:, :26], temp)
    pred, truth = d["pred"], d["truth"]
    idx = np.clip(pred[:, :26] + 8, 0, 16)
    n = len(pred)
    chosen = q[np.arange(n)[:, None], np.arange(26)[None, :], idx]
    exact = ~(pred[:, :26] != truth[:, :26]).any(axis=1)
    conf_min = chosen.min(axis=1)
    conf_mean = chosen.mean(axis=1)
    acc = conf_min >= DECLINE
    confident = (conf_mean >= 0.90) & (conf_min >= 0.75)
    return {
        "temperature": temp,
        "max_min_conf": float(conf_min.max()),
        "accepted_min_conf_ge_0.6": int(acc.sum()),
        "wrong_accepted": int((acc & ~exact).sum()),
        "confident_wrong_mean90_min75": int((confident & ~exact).sum()),
    }


def temperature_analysis(data, shipped_t):
    out = {}
    sources = sorted(set(data["manual"]["source"]))
    loso_t = {}   # mode -> per-frame LOSO T (mode-specific fit)
    for mode in ("manual", "auto"):
        d = data[mode]
        raw26, truth26, src = d["probs_raw"][:, :26], d["truth"][:, :26], d["source"]
        per_fold = {}
        t_per_frame = np.zeros(len(src))
        for s in sources:
            train, test = src != s, src == s
            t_fit, _ = fit_temperature(raw26[train], truth26[train])
            per_fold[s] = {"fitted_T_on_others": t_fit,
                           "n_held_out": int(test.sum())}
            t_per_frame[test] = t_fit
        loso_t[mode] = t_per_frame
        loso_nll, loso_ece, conf, corr = pooled_nll_ece_at_temps(
            raw26, truth26, t_per_frame)
        global_t, global_nll = fit_temperature(raw26, truth26)
        fixed = {}
        for t in (1.0, shipped_t, 1.46, global_t):
            nll, e = strip_nll_ece(raw26, truth26, t)
            fixed[f"T={t:.3f}"] = {"nll": nll, "ece": e}
        fold_ts = [v["fitted_T_on_others"] for v in per_fold.values()]
        # Source-only optima (descriptive, noisy for small sources).
        source_only = {}
        for s in sources:
            m = src == s
            t_s, nll_s = fit_temperature(raw26[m], truth26[m])
            source_only[s] = {"n_frames": int(m.sum()), "optimal_T": t_s,
                              "nll_at_optimal": nll_s,
                              "nll_at_T1": strip_nll_ece(raw26[m], truth26[m], 1.0)[0],
                              "nll_at_shipped": strip_nll_ece(raw26[m], truth26[m], shipped_t)[0]}
        # New-source subset at fixed T and at LOSO T.
        new_m = np.array([s in NEW_SOURCES for s in src])
        new_nll_loso, new_ece_loso, _, _ = pooled_nll_ece_at_temps(
            raw26[new_m], truth26[new_m], t_per_frame[new_m])
        # Reliability bins, LOSO tempered argmax.
        bins = []
        for b in range(10):
            lo, hi = b / 10, (b + 1) / 10
            m = (conf >= lo) & (conf < hi if b < 9 else conf <= hi)
            if m.any():
                bins.append({"bin": [lo, hi], "n_strips": int(m.sum()),
                             "mean_conf": float(conf[m].mean()),
                             "argmax_accuracy": float(corr[m].mean())})
        out[mode] = {
            "loso_per_fold": per_fold,
            "loso_T_median": float(np.median(fold_ts)),
            "loso_T_mean": float(np.mean(fold_ts)),
            "loso_T_range": [float(min(fold_ts)), float(max(fold_ts))],
            "loso_T_iqr": [float(np.percentile(fold_ts, 25)),
                           float(np.percentile(fold_ts, 75))],
            "loso_pooled_nll": loso_nll,
            "loso_pooled_ece": loso_ece,
            "global_fit_T_all93_development_set": global_t,
            "global_fit_nll_development_set": global_nll,
            "fixed_T_pooled_all93": fixed,
            "source_only_optima_descriptive": source_only,
            "source_only_T_range": [float(min(v["optimal_T"] for v in source_only.values())),
                                    float(max(v["optimal_T"] for v in source_only.values()))],
            "newsources13": {
                "n_frames": int(new_m.sum()),
                "nll_T1": strip_nll_ece(raw26[new_m], truth26[new_m], 1.0)[0],
                "ece_T1": strip_nll_ece(raw26[new_m], truth26[new_m], 1.0)[1],
                "nll_shipped_T": strip_nll_ece(raw26[new_m], truth26[new_m], shipped_t)[0],
                "ece_shipped_T": strip_nll_ece(raw26[new_m], truth26[new_m], shipped_t)[1],
                "nll_loso_T": new_nll_loso, "ece_loso_T": new_ece_loso,
            },
            "reliability_bins_loso_argmax": bins,
            "acceptance_safety_by_T": [acceptance_at_temperature(d, t)
                                       for t in (0.5, 0.7, 0.85, 1.0,
                                                 shipped_t, 1.46)],
        }
    # Single pooled temperature: LOSO fit on other sources, both modes.
    single_t_per_frame = np.zeros(len(data["manual"]["source"]))
    src = data["manual"]["source"]
    for s in sources:
        train = src != s
        raw_both = np.concatenate([data["manual"]["probs_raw"][train, :26],
                                   data["auto"]["probs_raw"][train, :26]])
        truth_both = np.concatenate([data["manual"]["truth"][train, :26],
                                     data["auto"]["truth"][train, :26]])
        t_fit, _ = fit_temperature(raw_both, truth_both)
        single_t_per_frame[src == s] = t_fit
    out["single_pooled_T_loso"] = {
        "T_median": float(np.median([single_t_per_frame[src == s][0]
                                     for s in sources])),
        "T_range": [float(single_t_per_frame.min()),
                    float(single_t_per_frame.max())],
    }
    # Per-strip NLL deltas: mode-specific LOSO minus single-T LOSO,
    # and cross-mode (other mode T applied here).
    def per_strip_nll(raw26, truth26, temps):
        vals = np.zeros_like(truth26, dtype=float)
        for i in range(len(truth26)):
            q = temper_from_raw(raw26[i], float(temps[i]))
            idx = np.clip(truth26[i] + 8, 0, 16)
            vals[i] = -np.log(np.maximum(q[np.arange(26), idx], 1e-12))
        return vals

    deltas = {}
    for mode, other in (("manual", "auto"), ("auto", "manual")):
        d = data[mode]
        raw26, truth26 = d["probs_raw"][:, :26], d["truth"][:, :26]
        nll_mode = per_strip_nll(raw26, truth26, loso_t[mode])
        nll_single = per_strip_nll(raw26, truth26, single_t_per_frame)
        nll_cross = per_strip_nll(raw26, truth26, loso_t[other])
        nll_shipped = per_strip_nll(raw26, truth26,
                                    np.full(len(src), shipped_t))
        nll_raw = per_strip_nll(raw26, truth26, np.ones(len(src)))
        # Source-cluster bootstrap of mean delta (mode-specific - single).
        delta = nll_mode - nll_single
        per_source_delta = {s: delta[src == s] for s in sources}
        boot = []
        for _ in range(2000):
            pick = RNG.choice(sources, size=len(sources), replace=True)
            vals = np.concatenate([per_source_delta[s] for s in pick])
            boot.append(vals.mean())
        boot = np.array(boot)
        out["single_pooled_T_loso"][mode] = {
            "pooled_nll_single_T": float(nll_single.mean()),
            "pooled_nll_mode_specific_T": float(nll_mode.mean()),
            "pooled_nll_cross_mode_T": float(nll_cross.mean()),
            "pooled_nll_shipped_T": float(nll_shipped.mean()),
            "pooled_nll_T1": float(nll_raw.mean()),
            "delta_mode_specific_minus_single": float(delta.mean()),
            "delta_cluster_bootstrap_ci95": [float(np.percentile(boot, 2.5)),
                                             float(np.percentile(boot, 97.5))],
        }
        # ECE under single T and cross T.
        _, ece_single, _, _ = pooled_nll_ece_at_temps(raw26, truth26,
                                                      single_t_per_frame)
        _, ece_cross, _, _ = pooled_nll_ece_at_temps(raw26, truth26,
                                                     loso_t[other])
        out["single_pooled_T_loso"][mode]["ece_single_T"] = ece_single
        out["single_pooled_T_loso"][mode]["ece_cross_mode_T"] = ece_cross
        deltas[mode] = delta
    # Combined delta across both modes (same frames twice, correlated;
    # bootstrap by source keeping both modes together).
    boot = []
    for _ in range(2000):
        pick = RNG.choice(sources, size=len(sources), replace=True)
        vals = np.concatenate([np.concatenate([deltas["manual"][src == s].ravel(),
                                               deltas["auto"][src == s].ravel()])
                               for s in pick])
        boot.append(vals.mean())
    out["single_pooled_T_loso"]["combined_delta_mode_specific_minus_single"] = \
        float(np.concatenate([deltas["manual"].ravel(),
                              deltas["auto"].ravel()]).mean())
    out["single_pooled_T_loso"]["combined_delta_cluster_bootstrap_ci95"] = \
        [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))]
    return out, loso_t, single_t_per_frame


# ------------------------------------------------------------ DP features

ALLOWED = [list(range(-8, 9)) if s < 24 else
           (list(range(0, 9)) if s in (24, 26) else list(range(-8, 1)))
           for s in range(28)]


def shift_state(arr, dpos, dneg, fill):
    out = np.full_like(arr, fill)
    out[dpos:, dneg:] = arr[:16 - dpos, :16 - dneg]
    return out


def dp_forward_backward(logp26):
    """logp26 (26,17). Returns alpha_log, beta_log (27,16,16),
    alpha_max, beta_max, logZ. End states all allowed (borne slack)."""
    NEG = -1e18
    alpha_log = np.full((27, 16, 16), NEG)
    alpha_max = np.full((27, 16, 16), NEG)
    alpha_log[0, 0, 0] = 0.0
    alpha_max[0, 0, 0] = 0.0
    for s in range(26):
        cands_log, cands_max = [], []
        for c in ALLOWED[s]:
            dp_, dn_ = (c, 0) if c > 0 else (0, -c)
            cands_log.append(shift_state(alpha_log[s], dp_, dn_, NEG)
                             + logp26[s, c + 8])
            cands_max.append(shift_state(alpha_max[s], dp_, dn_, NEG)
                             + logp26[s, c + 8])
        stack = np.array(cands_log)
        mx = stack.max(axis=0)
        alpha_log[s + 1] = mx + np.log(np.exp(stack - mx).sum(axis=0))
        alpha_max[s + 1] = np.array(cands_max).max(axis=0)
    beta_log = np.zeros((27, 16, 16))   # beta[26] = 0, all ends allowed
    beta_max = np.zeros((27, 16, 16))
    for s in range(25, -1, -1):
        cands_log, cands_max = [], []
        for c in ALLOWED[s]:
            dp_, dn_ = (c, 0) if c > 0 else (0, -c)
            # value at prev state (p,n) uses beta[s+1][p+dp, n+dn]
            b_log = np.full((16, 16), NEG)
            b_log[:16 - dp_, :16 - dn_] = beta_log[s + 1][dp_:, dn_:]
            b_max = np.full((16, 16), NEG)
            b_max[:16 - dp_, :16 - dn_] = beta_max[s + 1][dp_:, dn_:]
            cands_log.append(b_log + logp26[s, c + 8])
            cands_max.append(b_max + logp26[s, c + 8])
        stack = np.array(cands_log)
        mx = stack.max(axis=0)
        beta_log[s] = mx + np.log(np.exp(stack - mx).sum(axis=0))
        beta_max[s] = np.array(cands_max).max(axis=0)
    z = alpha_log[26]
    log_z = float(z.max() + np.log(np.exp(z - z.max()).sum()))
    return alpha_log, beta_log, alpha_max, beta_max, log_z


def board_features(probs26, pred26):
    """probs26 (26,17) at a stated temperature, pred26 DP counts."""
    logp = np.log(np.maximum(probs26, 1e-12))
    alpha_log, beta_log, alpha_max, beta_max, log_z = \
        dp_forward_backward(logp)
    idx = np.clip(pred26 + 8, 0, 16)
    chosen = probs26[np.arange(26), idx]
    best_score = float(logp[np.arange(26), idx].sum())
    # Exact second-best distinct board via best deviation at one strip.
    second = -1e18
    for s in range(26):
        for c in ALLOWED[s]:
            if c == pred26[s]:
                continue
            dp_, dn_ = (c, 0) if c > 0 else (0, -c)
            # max over prev states of alpha_max[s][prev] + logp + beta
            b = np.full((16, 16), -1e18)
            b[:16 - dp_, :16 - dn_] = beta_max[s + 1][dp_:, dn_:]
            val = float((alpha_max[s] + b).max()) + logp[s, c + 8]
            second = max(second, val)
    margin = best_score - second
    # Posterior marginals under independent strips + totals constraint.
    marginal_chosen = np.zeros(26)
    for s in range(26):
        c = int(pred26[s])
        dp_, dn_ = (c, 0) if c > 0 else (0, -c)
        b = np.full((16, 16), -1e18)
        b[:16 - dp_, :16 - dn_] = beta_log[s + 1][dp_:, dn_:]
        terms = alpha_log[s] + b + logp[s, c + 8]
        marginal_chosen[s] = np.exp(
            terms.max() + np.log(np.exp(terms - terms.max()).sum()) - log_z)
    entropy = -(probs26 * np.log(np.maximum(probs26, 1e-12))).sum(axis=1)
    sorted_p = np.sort(probs26, axis=1)
    top1, top2 = sorted_p[:, -1], sorted_p[:, -2]
    pos_tot = int(np.where(pred26 > 0, pred26, 0).sum())
    neg_tot = int(np.where(pred26 < 0, -pred26, 0).sum())
    feats = {
        "min_conf26": float(chosen.min()),
        "min_conf24": float(chosen[:24].min()),
        "second_min_conf26": float(np.sort(chosen)[1]),
        "mean_conf26": float(chosen.mean()),
        "median_conf26": float(np.median(chosen)),
        "q10_conf26": float(np.percentile(chosen, 10)),
        "bar_min_conf": float(chosen[24:26].min()),
        "margin_top2_nats": float(margin),
        "top2_posterior_proxy": float(1.0 / (1.0 + np.exp(-margin))),
        "board_posterior_model": float(np.exp(best_score - log_z)),
        "log_board_posterior_model": float(best_score - log_z),
        "mean_entropy": float(entropy.mean()),
        "max_entropy": float(entropy.max()),
        "sum_entropy": float(entropy.sum()),
        "count_conf_lt_0.5": int((chosen < 0.5).sum()),
        "count_conf_lt_0.6": int((chosen < 0.6).sum()),
        "count_conf_lt_0.8": int((chosen < 0.8).sum()),
        "count_conf_lt_0.9": int((chosen < 0.9).sum()),
        "pred_corrections_chosen": float((1 - chosen).sum()),
        "pred_corrections_marginal": float((1 - marginal_chosen).sum()),
        "pred_wrong_points_marginal": float((1 - marginal_chosen[:24]).sum()),
        "pred_corrections_argmax": float((1 - top1).sum()),
        "dp_overrides": int((idx != probs26.argmax(axis=1)).sum()),
        "mean_top1_top2_gap": float((top1 - top2).mean()),
        "min_top1_top2_gap": float((top1 - top2).min()),
        "inferred_borne_off_total": int((15 - pos_tot) + (15 - neg_tot)),
    }
    return feats, chosen, marginal_chosen, entropy, top1, top1 - top2


_BOARD_CACHE = {}


def board_features_cached(mode, label, i, probs26, pred26):
    key = (mode, label, i)
    if key not in _BOARD_CACHE:
        _BOARD_CACHE[key] = board_features(probs26, pred26)
    return _BOARD_CACHE[key]


# Feature direction: +1 higher is safer, -1 lower is safer.
FEATURE_DIR = {
    "min_conf26": 1, "min_conf24": 1, "second_min_conf26": 1,
    "mean_conf26": 1, "median_conf26": 1, "q10_conf26": 1,
    "bar_min_conf": 1, "margin_top2_nats": 1, "top2_posterior_proxy": 1,
    "board_posterior_model": 1, "log_board_posterior_model": 1,
    "mean_entropy": -1, "max_entropy": -1, "sum_entropy": -1,
    "count_conf_lt_0.5": -1, "count_conf_lt_0.6": -1,
    "count_conf_lt_0.8": -1, "count_conf_lt_0.9": -1,
    "pred_corrections_chosen": -1, "pred_corrections_marginal": -1,
    "pred_wrong_points_marginal": -1, "pred_corrections_argmax": -1,
    "dp_overrides": -1, "mean_top1_top2_gap": 1, "min_top1_top2_gap": 1,
    "inferred_borne_off_total": -1,
}


def auc(scores, labels):
    """Mann-Whitney AUC, labels boolean positive."""
    pos, neg = scores[labels], scores[~labels]
    if len(pos) == 0 or len(neg) == 0:
        return None
    wins = 0.0
    for p in pos:
        wins += (p > neg).sum() + 0.5 * (p == neg).sum()
    return float(wins / (len(pos) * len(neg)))


def accept_mask(values, threshold, direction):
    return values >= threshold if direction > 0 else values <= threshold


def rule_metrics(mask, exact, per_point_board, corrections):
    n_acc = int(mask.sum())
    return {
        "accepted": n_acc,
        "coverage": float(mask.mean()),
        "exact_among_accepted": float(exact[mask].mean()) if n_acc else None,
        "per_point_among_accepted": (float(per_point_board[mask].mean())
                                     if n_acc else None),
        "wrong_accepted": int((mask & ~exact).sum()),
        "mean_corrections_accepted": (float(corrections[mask].mean())
                                      if n_acc else None),
    }


def select_threshold(values, exact, direction, protocol):
    """Threshold on train data. Protocols:
    zero_wrong: max coverage with zero wrong accepted.
    precision90: max coverage with exact precision at least 0.9.
    Returns threshold or None (accept nothing)."""
    cand = np.unique(values)
    order = np.argsort(values)
    sorted_values = values[order]
    cum_exact = np.concatenate([[0.0], np.cumsum(exact[order].astype(float))])
    n = len(values)
    if direction > 0:
        k0 = np.searchsorted(sorted_values, cand, side="left")
        n_acc_arr = n - k0
        exact_acc_arr = cum_exact[n] - cum_exact[k0]
    else:
        n_acc_arr = np.searchsorted(sorted_values, cand, side="right")
        exact_acc_arr = cum_exact[n_acc_arr]
    best = None  # (accepted, strictness, threshold)
    for i, t in enumerate(cand):
        n_acc = int(n_acc_arr[i])
        if n_acc == 0:
            continue
        wrong = n_acc - int(exact_acc_arr[i])
        if protocol == "zero_wrong" and wrong > 0:
            continue
        if protocol == "precision90" and exact_acc_arr[i] / n_acc < 0.9:
            continue
        strictness = t if direction > 0 else -t
        key = (n_acc, strictness)
        if best is None or key > best[0]:
            best = (key, float(t))
    return None if best is None else best[1]


def loso_rule(values, exact, per_point_board, corrections, src, direction,
              protocol):
    mask = np.zeros(len(values), dtype=bool)
    thresholds = {}
    for s in sorted(set(src)):
        train, test = src != s, src == s
        t = select_threshold(values[train], exact[train], direction, protocol)
        thresholds[s] = t
        if t is not None:
            mask[test] = accept_mask(values[test], t, direction)
    out = rule_metrics(mask, exact, per_point_board, corrections)
    out["thresholds_by_held_out_source"] = thresholds
    out["accepted_sources"] = sorted(set(src[mask])) if mask.any() else []
    return out


def acceptance_analysis(data, shipped_t, loso_t):
    out = {}
    board_rows = []
    for mode in ("manual", "auto"):
        d = data[mode]
        pred, truth, src = d["pred"], d["truth"], d["source"]
        exact = ~(pred[:, :26] != truth[:, :26]).any(axis=1)
        per_point_board = (pred[:, :24] == truth[:, :24]).mean(axis=1)
        corrections = (pred[:, :26] != truth[:, :26]).sum(axis=1)
        # Features at shipped T and at per-frame LOSO T.
        feat_sets = {}
        for label, temps in (("shipped_T", np.full(len(src), shipped_t)),
                             ("loso_T", loso_t[mode])):
            feats = []
            for i in range(len(src)):
                q = temper_from_raw(d["probs_raw"][i, :26], float(temps[i]))
                f, *_ = board_features_cached(mode, label, i, q,
                                              pred[i, :26])
                feats.append(f)
            feat_sets[label] = feats
        mode_out = {
            "n": int(len(src)), "exact_count": int(exact.sum()),
            "per_point": float(per_point_board.mean()),
            "mean_corrections": float(corrections.mean()),
            "features": {},
        }
        for label, feats in feat_sets.items():
            f_out = {}
            for name, direction in FEATURE_DIR.items():
                values = np.array([f[name] for f in feats], dtype=float)
                signed = values * direction
                # Full sweep over unique thresholds (development-set).
                sweep = []
                for t in np.unique(values):
                    m = accept_mask(values, t, direction)
                    sweep.append({"threshold": float(t),
                                  **rule_metrics(m, exact, per_point_board,
                                                 corrections)})
                # Best zero-wrong coverage on all 93 (development-set).
                t_zw = select_threshold(values, exact, direction, "zero_wrong")
                zw = (rule_metrics(accept_mask(values, t_zw, direction),
                                   exact, per_point_board, corrections)
                      if t_zw is not None else rule_metrics(
                          np.zeros(len(src), bool), exact, per_point_board,
                          corrections))
                order = np.argsort(-signed)
                f_out[name] = {
                    "direction": direction,
                    "auc_for_exact": auc(signed, exact),
                    "spearman_with_corrections": float(
                        np.corrcoef(np.argsort(np.argsort(values)),
                                    np.argsort(np.argsort(corrections)))[0, 1]),
                    "exact_board_values": [float(v) for v in values[exact]],
                    "median_wrong_board_value": float(np.median(values[~exact])),
                    "top5_exact": int(exact[order[:5]].sum()),
                    "top10_exact": int(exact[order[:10]].sum()),
                    "top5_wrong": int((~exact[order[:5]]).sum()),
                    "top10_wrong": int((~exact[order[:10]]).sum()),
                    "best_zero_wrong_on_all93_development_set": {
                        "threshold": t_zw, **zw},
                    "loso_zero_wrong_rule": loso_rule(
                        values, exact, per_point_board, corrections, src,
                        direction, "zero_wrong"),
                    "loso_precision90_rule": loso_rule(
                        values, exact, per_point_board, corrections, src,
                        direction, "precision90"),
                    "sweep_all93_development_set": sweep,
                }
            mode_out["features"][label] = f_out
        # Fixed round thresholds at shipped T (development-set).
        feats = feat_sets["shipped_T"]
        fixed_rules = [
            ("min_conf26 >= 0.6 (current decline bar)", "min_conf26", 0.6),
            ("min_conf26 >= 0.5", "min_conf26", 0.5),
            ("min_conf26 >= 0.4", "min_conf26", 0.4),
            ("mean_conf26 >= 0.90", "mean_conf26", 0.90),
            ("mean_conf26 >= 0.85", "mean_conf26", 0.85),
            ("mean_conf26 >= 0.80", "mean_conf26", 0.80),
            ("mean_conf26 >= 0.75", "mean_conf26", 0.75),
            ("count_conf_lt_0.6 <= 0", "count_conf_lt_0.6", 0),
            ("count_conf_lt_0.6 <= 1", "count_conf_lt_0.6", 1),
            ("count_conf_lt_0.6 <= 2", "count_conf_lt_0.6", 2),
            ("count_conf_lt_0.6 <= 3", "count_conf_lt_0.6", 3),
            ("count_conf_lt_0.6 <= 5", "count_conf_lt_0.6", 5),
            ("pred_corrections_marginal <= 1", "pred_corrections_marginal", 1),
            ("pred_corrections_marginal <= 2", "pred_corrections_marginal", 2),
            ("pred_corrections_marginal <= 3", "pred_corrections_marginal", 3),
            ("pred_corrections_marginal <= 4", "pred_corrections_marginal", 4),
            ("margin_top2_nats >= 1", "margin_top2_nats", 1),
            ("margin_top2_nats >= 2", "margin_top2_nats", 2),
            ("margin_top2_nats >= 3", "margin_top2_nats", 3),
            ("margin_top2_nats >= 5", "margin_top2_nats", 5),
            ("board_posterior_model >= 0.5", "board_posterior_model", 0.5),
            ("board_posterior_model >= 0.9", "board_posterior_model", 0.9),
            ("mean_entropy <= 0.5", "mean_entropy", 0.5),
            ("mean_entropy <= 0.7", "mean_entropy", 0.7),
        ]
        fixed = {}
        for label_r, name, t in fixed_rules:
            values = np.array([f[name] for f in feats], dtype=float)
            m = accept_mask(values, t, FEATURE_DIR[name])
            fixed[label_r] = rule_metrics(m, exact, per_point_board,
                                          corrections)
            # Safety-preserving conjunction with the decline bar.
            min_conf = np.array([f["min_conf26"] for f in feats])
            fixed[label_r + " AND min_conf26 >= 0.6"] = rule_metrics(
                m & (min_conf >= DECLINE), exact, per_point_board, corrections)
        # Predeclared exploratory combos (standalone, diagnostic only).
        def col(name):
            return np.array([f[name] for f in feats], dtype=float)
        combos = {
            "mean>=0.80 AND count_lt0.6<=2":
                (col("mean_conf26") >= 0.80) & (col("count_conf_lt_0.6") <= 2),
            "mean>=0.80 AND pred_corr_marginal<=3":
                (col("mean_conf26") >= 0.80)
                & (col("pred_corrections_marginal") <= 3),
            "mean>=0.85 AND count_lt0.6<=3":
                (col("mean_conf26") >= 0.85) & (col("count_conf_lt_0.6") <= 3),
            "margin>=3 AND mean>=0.80":
                (col("margin_top2_nats") >= 3) & (col("mean_conf26") >= 0.80),
            "board_posterior>=0.5 AND mean>=0.80":
                (col("board_posterior_model") >= 0.5)
                & (col("mean_conf26") >= 0.80),
            "min>=0.4 AND mean>=0.80":
                (col("min_conf26") >= 0.4) & (col("mean_conf26") >= 0.80),
            "pred_corr_marginal<=2 AND count_lt0.6<=2":
                (col("pred_corrections_marginal") <= 2)
                & (col("count_conf_lt_0.6") <= 2),
        }
        mode_out["fixed_rules_shipped_T_development_set"] = fixed
        mode_out["exploratory_combos_standalone_diagnostic_only"] = {
            k: rule_metrics(m, exact, per_point_board, corrections)
            for k, m in combos.items()}

        # Learned / combined scores, LOSO only. With 3 to 7 exact boards
        # these are expected to be unstable; that is the point of the test.
        combo_names = ["mean_conf26", "min_conf26", "margin_top2_nats",
                       "pred_corrections_marginal", "count_conf_lt_0.6",
                       "mean_entropy"]
        X = np.column_stack([col(n) * FEATURE_DIR[n] for n in combo_names])
        for combo_label, use_logistic in (("ridge_logistic_loso", True),
                                          ("mean_signed_zscore_loso", False)):
            scores = np.zeros(len(src))
            mask_zw = np.zeros(len(src), dtype=bool)
            mask_p90 = np.zeros(len(src), dtype=bool)
            for s_hold in sorted(set(src)):
                train, test = src != s_hold, src == s_hold
                mu, sd = X[train].mean(axis=0), X[train].std(axis=0) + 1e-9
                Xtr, Xte = (X[train] - mu) / sd, (X[test] - mu) / sd
                if use_logistic:
                    y = exact[train].astype(float)
                    w = np.zeros(X.shape[1] + 1)
                    Xtr_a = np.column_stack([np.ones(train.sum()), Xtr])
                    Xte_a = np.column_stack([np.ones(test.sum()), Xte])
                    for _ in range(50):
                        z = Xtr_a @ w
                        pr = 1.0 / (1.0 + np.exp(-z))
                        grad = Xtr_a.T @ (pr - y) + np.concatenate(
                            [[0.0], 1.0 * w[1:]])
                        hess = (Xtr_a.T * (pr * (1 - pr))) @ Xtr_a + np.diag(
                            np.concatenate([[1e-6], np.ones(X.shape[1])]))
                        step = np.linalg.solve(hess, grad)
                        w = w - step
                        if np.abs(step).max() < 1e-8:
                            break
                    score_tr, score_te = Xtr_a @ w, Xte_a @ w
                else:
                    score_tr, score_te = Xtr.mean(axis=1), Xte.mean(axis=1)
                scores[test] = score_te
                for protocol, mask in (("zero_wrong", mask_zw),
                                       ("precision90", mask_p90)):
                    t = select_threshold(score_tr, exact[train], 1, protocol)
                    if t is not None:
                        mask[test] = score_te >= t
            mode_out.setdefault("combined_scores_loso", {})[combo_label] = {
                "features": combo_names,
                "auc_for_exact_pooled_loso_scores": auc(scores, exact),
                "loso_zero_wrong_rule": rule_metrics(
                    mask_zw, exact, per_point_board, corrections),
                "loso_precision90_rule": rule_metrics(
                    mask_p90, exact, per_point_board, corrections),
            }
        # Predicted corrections quality (review triage, not acceptance).
        for name in ("pred_corrections_marginal", "pred_corrections_chosen",
                     "count_conf_lt_0.6"):
            values = col(name)
            mode_out.setdefault("predicted_corrections_quality", {})[name] = {
                "mean_predicted": float(values.mean()),
                "mean_actual_corrections26": float(corrections.mean()),
                "mae_vs_actual": float(np.abs(values - corrections).mean()),
                "pearson": float(np.corrcoef(values, corrections)[0, 1]),
            }
        # Top-ranked boards by mean confidence and by margin.
        for name in ("mean_conf26", "margin_top2_nats",
                     "pred_corrections_marginal", "min_conf26"):
            values = col(name) * FEATURE_DIR[name]
            order = np.argsort(-values)[:10]
            mode_out.setdefault("top10_boards", {})[name] = [
                {"source_id": str(src[i]), "frame": str(d["frame"][i]),
                 "value": float(col(name)[i]), "exact": bool(exact[i]),
                 "corrections26": int(corrections[i]),
                 "new_source": bool(src[i] in NEW_SOURCES)}
                for i in order]
        out[mode] = mode_out
        for i in range(len(src)):
            board_rows.append({
                "mode": mode, "source_id": str(src[i]),
                "frame": str(d["frame"][i]), "exact": bool(exact[i]),
                "corrections26": int(corrections[i]),
                "per_point": float(per_point_board[i]),
                "new_source": bool(src[i] in NEW_SOURCES),
                "features_shipped_T": feat_sets["shipped_T"][i],
                "features_loso_T": feat_sets["loso_T"][i],
            })
    return out, board_rows


# ------------------------------------------------------------ strip flagging

def flag_metrics(flag, wrong, board_id):
    tp = int((flag & wrong).sum())
    fp = int((flag & ~wrong).sum())
    fn = int((~flag & wrong).sum())
    tn = int((~flag & ~wrong).sum())
    prec = tp / (tp + fp) if tp + fp else None
    rec = tp / (tp + fn) if tp + fn else None
    f1 = (2 * prec * rec / (prec + rec)
          if prec is not None and rec is not None and prec + rec > 0 else None)
    flags_per_board = np.array([flag[board_id == b].sum()
                                for b in np.unique(board_id)], dtype=float)
    return {
        "tp_flagged_wrong": tp, "fp_flagged_correct": fp,
        "fn_unflagged_wrong": fn, "tn_unflagged_correct": tn,
        "precision": prec, "recall": rec, "f1": f1,
        "flags_per_board_mean": float(flags_per_board.mean()),
        "flags_per_board_median": float(np.median(flags_per_board)),
        "flags_per_board_p90": float(np.percentile(flags_per_board, 90)),
        "unflagged_accuracy": (tn / (tn + fn) if tn + fn else None),
        "flagged_accuracy": (fp / (tp + fp) if tp + fp else None),
    }


def select_flag_threshold(score, wrong, direction, protocol):
    """Flag if score is on the risky side of threshold. score is a
    confidence-like value; direction +1 means flag below threshold,
    -1 means flag above threshold (entropy-like). Sorted cumulative
    counts, O(n log n), candidate thresholds are unique score values."""
    order = np.argsort(score)
    sorted_score = score[order]
    sorted_wrong = wrong[order].astype(float)
    cand = np.unique(score)
    n = len(score)
    total_wrong = sorted_wrong.sum()
    if direction > 0:
        # flag score < t: flagged are the first k sorted entries
        k = np.searchsorted(sorted_score, cand, side="left")
        cum_wrong = np.concatenate([[0.0], np.cumsum(sorted_wrong)])
        tp = cum_wrong[k]
    else:
        # flag score > t: flagged are entries after the last <= t
        k_le = np.searchsorted(sorted_score, cand, side="right")
        cum_wrong = np.concatenate([[0.0], np.cumsum(sorted_wrong)])
        tp = total_wrong - cum_wrong[k_le]
        k = n - k_le
    fp = k - tp
    fn = total_wrong - tp
    tn = (n - k) - fn
    best = None
    for i, t in enumerate(cand):
        if k[i] == 0 or k[i] == n:
            continue
        prec = tp[i] / k[i] if k[i] else 0.0
        rec = tp[i] / total_wrong if total_wrong else 0.0
        if protocol == "f1":
            key = (2 * prec * rec / (prec + rec) if prec + rec else 0.0,
                   prec)
        elif protocol == "recall90":
            if rec < 0.90:
                continue
            key = (prec, rec)
        elif protocol == "recall95":
            if rec < 0.95:
                continue
            key = (prec, rec)
        elif protocol == "unflagged_acc95":
            if tn[i] + fn[i] == 0 or tn[i] / (tn[i] + fn[i]) < 0.95:
                continue
            key = (-k[i] / n, prec)  # fewest flags
        elif protocol == "unflagged_acc98":
            if tn[i] + fn[i] == 0 or tn[i] / (tn[i] + fn[i]) < 0.98:
                continue
            key = (-k[i] / n, prec)
        else:
            raise ValueError(protocol)
        if best is None or key > best[0]:
            best = (key, float(t))
    return None if best is None else best[1]


def flagging_analysis(data, shipped_t, loso_t):
    out = {}
    # Strip records per mode at shipped T and LOSO T.
    strip_data = {}
    for mode in ("manual", "auto"):
        d = data[mode]
        for label, temps in (("shipped_T", np.full(93, shipped_t)),
                             ("loso_T", loso_t[mode])):
            rows = []
            for i in range(93):
                q = temper_from_raw(d["probs_raw"][i, :26], float(temps[i]))
                _, chosen, marginal, entropy, top1, gap = \
                    board_features_cached(mode, label, i, q,
                                          d["pred"][i, :26])
                for s in range(26):
                    rows.append({
                        "board": i, "strip": s,
                        "source_id": str(d["source"][i]),
                        "wrong": bool(d["pred"][i, s] != d["truth"][i, s]),
                        "chosen_prob": float(chosen[s]),
                        "marginal_chosen": float(marginal[s]),
                        "entropy": float(entropy[s]),
                        "top1_prob": float(top1[s]),
                        "top1_top2_gap": float(gap[s]),
                        "exact_board": bool(
                            ~(d["pred"][i, :26] != d["truth"][i, :26]).any()),
                        "new_source": bool(d["source"][i] in NEW_SOURCES),
                    })
            strip_data[(mode, label)] = rows
    scores = {"chosen_prob": 1, "marginal_chosen": 1, "entropy": -1,
              "top1_prob": 1, "top1_top2_gap": 1}
    for mode in ("manual", "auto"):
        mode_out = {}
        for label in ("shipped_T", "loso_T"):
            rows = strip_data[(mode, label)]
            for strip_set, keep in (("points24", lambda r: r["strip"] < 24),
                                    ("strips26", lambda r: True)):
                sub = [r for r in rows if keep(r)]
                wrong = np.array([r["wrong"] for r in sub])
                board_id = np.array([r["board"] for r in sub])
                src = np.array([r["source_id"] for r in sub])
                entry = {"n_strips": int(len(sub)),
                         "wrong_rate": float(wrong.mean()), "scores": {}}
                for name, direction in scores.items():
                    score = np.array([r[name] for r in sub])
                    signed_risk = -score if direction > 0 else score
                    entry["scores"][name] = {
                        "auc_for_wrong": auc(signed_risk, wrong)}
                # Primary score: chosen_prob. Fixed sweep + LOSO protocols.
                score = np.array([r["chosen_prob"] for r in sub])
                sweep = {}
                for t in (0.5, 0.6, 0.7, 0.8, 0.85, 0.9, 0.92, 0.95, 0.97,
                          0.99):
                    sweep[f"flag_chosen_prob_lt_{t}"] = flag_metrics(
                        score < t, wrong, board_id)
                entry["chosen_prob_fixed_sweep_development_set"] = sweep
                loso = {}
                for protocol in ("f1", "recall90", "recall95",
                                 "unflagged_acc95", "unflagged_acc98"):
                    flag = np.zeros(len(sub), dtype=bool)
                    thresholds = {}
                    for s in sorted(set(src)):
                        train, test = src != s, src == s
                        t = select_flag_threshold(score[train], wrong[train],
                                                  1, protocol)
                        thresholds[s] = t
                        if t is not None:
                            flag[test] = score[test] < t
                    m = flag_metrics(flag, wrong, board_id)
                    m["thresholds_by_held_out_source"] = thresholds
                    m["threshold_median"] = float(np.median(
                        [t for t in thresholds.values() if t is not None]))
                    m["threshold_range"] = [
                        float(min(t for t in thresholds.values() if t is not None)),
                        float(max(t for t in thresholds.values() if t is not None))]
                    loso[protocol] = m
                entry["chosen_prob_loso_protocols"] = loso
                # LOSO F1 for alternative scores (points24 only to bound size).
                if strip_set == "points24":
                    alt = {}
                    for name, direction in scores.items():
                        sc = np.array([r[name] for r in sub])
                        flag = np.zeros(len(sub), dtype=bool)
                        thresholds = {}
                        for s in sorted(set(src)):
                            train, test = src != s, src == s
                            t = select_flag_threshold(sc[train], wrong[train],
                                                      direction, "f1")
                            thresholds[s] = t
                            if t is not None:
                                flag[test] = (sc[test] < t if direction > 0
                                              else sc[test] > t)
                        m = flag_metrics(flag, wrong, board_id)
                        m["threshold_median"] = float(np.median(
                            [t for t in thresholds.values() if t is not None]))
                        alt[name] = m
                    entry["loso_f1_by_score"] = alt
                    # Chosen-prob calibration bins (points).
                    bins = []
                    for b in range(10):
                        lo, hi = b / 10, (b + 1) / 10
                        m = (score >= lo) & (score < hi if b < 9
                                             else score <= hi)
                        if m.any():
                            bins.append({
                                "bin": [lo, hi], "n": int(m.sum()),
                                "mean_chosen_prob": float(score[m].mean()),
                                "chosen_correct_rate": float((~wrong[m]).mean())})
                    entry["chosen_prob_calibration_bins"] = bins
                    entry["chosen_prob_ece"] = ece(score, (~wrong).astype(float))
                    # Flags on exact boards and new sources at fixed 0.9/0.92.
                    for t in (0.9, 0.92):
                        exact_m = np.array([r["exact_board"] for r in sub])
                        new_m = np.array([r["new_source"] for r in sub])
                        entry[f"flags_at_{t}_subsets"] = {
                            "exact_boards_flags_per_board": float(
                                (score[exact_m] < t).sum()
                                / max(1, len(set(board_id[exact_m])))),
                            "new_source_precision": (
                                float(wrong[new_m & (score < t)].mean())
                                if (new_m & (score < t)).any() else None),
                            "new_source_recall": (
                                float((wrong & new_m & (score < t)).sum()
                                      / max(1, (wrong & new_m).sum()))),
                            "new_source_flags_per_board": float(
                                (score[new_m] < t).sum() / 13),
                        }
                mode_out[f"{label}_{strip_set}"] = entry
        out[mode] = mode_out
    # Single flag threshold pooled across modes, LOSO by source
    # (fit on other sources, both modes; apply to held-out source).
    pooled = {}
    for protocol in ("f1", "recall90", "unflagged_acc95"):
        results = {}
        thresholds = {}
        flags = {mode: np.zeros(93 * 24, dtype=bool) for mode in ("manual", "auto")}
        # Build point arrays aligned by board then strip.
        arrays = {}
        for mode in ("manual", "auto"):
            rows = [r for r in strip_data[(mode, "shipped_T")]
                    if r["strip"] < 24]
            arrays[mode] = {
                "score": np.array([r["chosen_prob"] for r in rows]),
                "wrong": np.array([r["wrong"] for r in rows]),
                "src": np.array([r["source_id"] for r in rows]),
                "board": np.array([r["board"] for r in rows]),
            }
        for s in sorted(set(arrays["manual"]["src"])):
            train_score = np.concatenate(
                [arrays[m]["score"][arrays[m]["src"] != s]
                 for m in ("manual", "auto")])
            train_wrong = np.concatenate(
                [arrays[m]["wrong"][arrays[m]["src"] != s]
                 for m in ("manual", "auto")])
            t = select_flag_threshold(train_score, train_wrong, 1, protocol)
            thresholds[s] = t
            if t is not None:
                for mode in ("manual", "auto"):
                    test = arrays[mode]["src"] == s
                    flags[mode][test] = arrays[mode]["score"][test] < t
        for mode in ("manual", "auto"):
            results[mode] = flag_metrics(flags[mode], arrays[mode]["wrong"],
                                         arrays[mode]["board"])
        pooled[protocol] = {"thresholds_by_held_out_source": thresholds,
                            "by_mode": results}
    out["single_threshold_pooled_modes_loso_points24_shipped_T"] = pooled
    return out


def main():
    data, shipped_t = collect()
    print("shipped temperature", shipped_t)
    temp_out, loso_t, single_t = temperature_analysis(data, shipped_t)
    for mode in ("manual", "auto"):
        o = temp_out[mode]
        print(mode, "LOSO T median", round(o["loso_T_median"], 3),
              "range", [round(v, 3) for v in o["loso_T_range"]],
              "pooled NLL", round(o["loso_pooled_nll"], 4),
              "ECE", round(o["loso_pooled_ece"], 4),
              "global T", o["global_fit_T_all93_development_set"])
    print("single T median", temp_out["single_pooled_T_loso"]["T_median"],
          "combined delta",
          temp_out["single_pooled_T_loso"]["combined_delta_mode_specific_minus_single"],
          temp_out["single_pooled_T_loso"]["combined_delta_cluster_bootstrap_ci95"])
    accept_out, board_rows = acceptance_analysis(data, shipped_t, loso_t)
    flag_out = flagging_analysis(data, shipped_t, loso_t)
    metrics = {
        "note": ("Iteration 6 calibration. Decline threshold 0.6 kept, "
                 "never weakened. Confident-wrong must stay 0. Mandatory "
                 "review retained. Development-set aspects: v5 phase C "
                 "selected on the original 77 frames; auto corner weights "
                 "tuned on the original 77; shipped T=1.12 fitted on 77 "
                 "manual frames; fixed-threshold sweeps on all 93 are "
                 "development-set. LOSO removes the held-out source only "
                 "for the fitted quantity named. New-source 13 frames "
                 "were not used in phase C or corner tuning."),
        "shipped_temperature": shipped_t,
        "n_frames": 93,
        "sources": sorted(set(data["manual"]["source"])),
        "source_counts": dict(Counter(data["manual"]["source"])),
        "verify_recompute_vs_iter5": {
            mode: data[mode]["verify_max_chosen_diff_vs_iter5"]
            for mode in ("manual", "auto")},
        "temperature": temp_out,
        "acceptance": accept_out,
        "strip_flagging": flag_out,
    }
    with open(os.path.join(HERE, "metrics-calib-iter6.json"), "w") as f:
        json.dump(metrics, f, indent=1)
    with open(os.path.join(HERE, "per-board-features-iter6.jsonl"), "w") as f:
        for r in board_rows:
            f.write(json.dumps(r) + "\n")
    np.savez_compressed(
        os.path.join(HERE, "probs-v5-93.npz"),
        source=data["manual"]["source"], frame=data["manual"]["frame"],
        truth=data["manual"]["truth"],
        pred_manual=data["manual"]["pred"], pred_auto=data["auto"]["pred"],
        probs_raw_manual=data["manual"]["probs_raw"],
        probs_raw_auto=data["auto"]["probs_raw"])
    # Compact console summary for the report writer.
    for mode in ("manual", "auto"):
        a = accept_out[mode]
        print(f"\n{mode}: exact {a['exact_count']}/93")
        feats = a["features"]["shipped_T"]
        ranked = sorted(feats.items(),
                        key=lambda kv: -(kv[1]["auc_for_exact"] or 0))
        for name, v in ranked[:8]:
            print(f"  {name}: AUC {v['auc_for_exact']:.3f} "
                  f"top5 exact {v['top5_exact']} top10 exact {v['top10_exact']} "
                  f"dev zero-wrong cov {v['best_zero_wrong_on_all93_development_set']['accepted']} "
                  f"LOSO zero-wrong acc {v['loso_zero_wrong_rule']['accepted']} "
                  f"wrong {v['loso_zero_wrong_rule']['wrong_accepted']} "
                  f"LOSO prec90 acc {v['loso_precision90_rule']['accepted']} "
                  f"wrong {v['loso_precision90_rule']['wrong_accepted']}")
        fl = flag_out[mode]["shipped_T_points24"]
        for protocol, m in fl["chosen_prob_loso_protocols"].items():
            print(f"  flag {protocol}: t median {m['threshold_median']:.3f} "
                  f"prec {m['precision']:.3f} rec {m['recall']:.3f} "
                  f"F1 {m['f1']:.3f} flags/board {m['flags_per_board_mean']:.2f} "
                  f"unflagged acc {m['unflagged_accuracy']:.3f}")
    print("\nwrote metrics-calib-iter6.json, per-board-features-iter6.jsonl,",
          "probs-v5-93.npz")


if __name__ == "__main__":
    main()
