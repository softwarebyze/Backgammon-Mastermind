#!/usr/bin/env python3
"""Iteration 10 worker 2: bar empty false positives, DP coupling.

Tuning data ONLY: fresh held-out synthetic boards (new seeds, v9
selection theme mix) and expanded94 (partly development-set, flagged
wherever reported) via per-source macro and nested leave-one-source
-out. Pristine, unseen, and additions rows in the per-frame files
are filtered out unread for metrics: this script never computes a
number on them. No checkpoint or label edits. No em dashes.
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
sys.path.insert(0, HERE)
from bar_dp import decode_batch, point_dp, DEFAULT_CONFIG

EXPANDED_SOURCES = {
    "PPu38oxZNaE", "cKO7bBCb7II", "rACn3XKLOMM", "6KkgZf582ro",
    "a-NjHUOIo8w", "41aNoSehfZw", "Ow_-WNcpLKo", "d6rmNTK5zH8",
    "b8Ncyz-tht0", "DZvi938AG-k", "7KmvYPa0kus", "spW1KHxS2lU",
    "5iOq4qCi-mM", "wikimedia-commons"}


def load_per_frame(path):
    """Expanded94 rows only; other subsets are not read for metrics."""
    rows = []
    with open(path) as f:
        for line in f:
            r = json.loads(line)
            if r["source_id"] in EXPANDED_SOURCES:
                rows.append(r)
    return rows


def arrays(rows):
    probs = np.array([r["probs_label"] for r in rows], dtype=np.float64)
    truth = np.array([r["truth"] for r in rows], dtype=int)
    pred_stored = np.array([r["pred"] for r in rows], dtype=int)
    sources = [r["source_id"] for r in rows]
    return probs, truth, pred_stored, sources


def metrics(pred, truth, probs=None, sources=None):
    pred, truth = np.asarray(pred), np.asarray(truth)
    n = len(truth)
    wrong26 = pred[:, :26] != truth[:, :26]
    exact = ~wrong26.any(axis=1)
    nz = truth[:, 24:26] != 0
    empty = ~nz
    fp = int((empty & (pred[:, 24:26] != 0)).sum())
    signed_pred = pred[:, 24] + pred[:, 25]
    signed_truth = truth[:, 24] + truth[:, 25]
    out = {
        "n": n,
        "exact_count": int(exact.sum()),
        "exact": f"{int(exact.sum())}/{n}",
        "per_point": float((pred[:, :24] == truth[:, :24]).mean()),
        "mean_corrections": float(wrong26.sum(axis=1).mean()),
        "bar_nonzero_n": int(nz.sum()),
        "bar_nonzero_correct": int((nz & (pred[:, 24:26] == truth[:, 24:26])).sum()),
        "bar_nonzero_recall": float((nz & (pred[:, 24:26] == truth[:, 24:26])).sum() / max(nz.sum(), 1)),
        "bar_nonzero_to_empty": int((nz & (pred[:, 24:26] == 0)).sum()),
        "bar_nonzero_wrong_count_or_sign": int((nz & (pred[:, 24:26] != 0) & (pred[:, 24:26] != truth[:, 24:26])).sum()),
        "bar_empty_n": int(empty.sum()),
        "bar_empty_fp": fp,
        "bar_empty_fp_rate": float(fp / max(empty.sum(), 1)),
        "bar_strip_accuracy": float((pred[:, 24:26] == truth[:, 24:26]).mean()),
        "bar_signed_accuracy": float((signed_pred == signed_truth).mean()),
        "bar_both_pred_frames": int(((pred[:, 24] > 0) & (pred[:, 25] < 0)).sum()),
        "bar_both_truth_frames": int(((truth[:, 24] > 0) & (truth[:, 25] < 0)).sum()),
        "bar_pred_nonzero_strips": int((pred[:, 24:26] != 0).sum()),
        "mean_slack_pos": float(pred[:, 26].mean()),
        "mean_slack_neg": float((-pred[:, 27]).mean()),
    }
    if probs is not None:
        chosen = np.stack([probs[i, np.arange(26), pred[i, :26] + 8]
                           for i in range(n)])
        decline = chosen.min(axis=1) < 0.6
        out["decline_rate"] = float(decline.mean())
        out["confident_wrong"] = int(((~decline) & ~exact).sum())
    if sources is not None:
        by = collections.defaultdict(list)
        for i, s in enumerate(sources):
            by[s].append(i)
        per = {s: metrics(pred[idx], truth[idx]) for s, idx in sorted(by.items())}
        out["macro_per_point"] = float(np.mean([v["per_point"] for v in per.values()]))
        out["macro_corrections"] = float(np.mean([v["mean_corrections"] for v in per.values()]))
        out["macro_exact_rate"] = float(np.mean([v["exact_count"] / v["n"] for v in per.values()]))
        out["macro_bar_strip_accuracy"] = float(np.mean([v["bar_strip_accuracy"] for v in per.values()]))
        out["by_source"] = per
    return out


def signed_bar_probs(probs):
    """Signed bar distribution per frame from strip 24 (label space).

    Strip 25 holds the mirror; verify in diagnosis. Returns (N,17)
    with index c+8 for signed count c.
    """
    return probs[:, 24, :]


def calibration(probs, truth):
    """Bar head calibration: P(signed nonzero)=1-p0 vs empirical."""
    sp = signed_bar_probs(probs)
    p0 = sp[:, 8]
    signed_truth = truth[:, 24] + truth[:, 25]
    # Frames with both sides on bar have no single signed truth;
    # they are counted separately and excluded from signed calib.
    both = (truth[:, 24] > 0) & (truth[:, 25] < 0)
    keep = ~both
    nz = signed_truth[keep] != 0
    p_nz = 1.0 - p0[keep]
    p_true = sp[keep][np.arange(keep.sum()),
                       np.clip(signed_truth[keep], -8, 8) + 8]
    bins = []
    edges = [0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.01]
    for lo, hi in zip(edges[:-1], edges[1:]):
        m = (p_nz >= lo) & (p_nz < hi)
        if m.sum():
            bins.append({"p_nonzero_bin": [lo, hi], "n": int(m.sum()),
                         "mean_p_nonzero": float(p_nz[m].mean()),
                         "empirical_nonzero_rate": float(nz[m].mean())})
    # Raw signed argmax (no DP).
    raw_signed = sp.argmax(axis=1) - 8
    return {
        "frames": int(keep.sum()), "both_bar_truth_frames": int(both.sum()),
        "signed_nonzero_frames": int(nz.sum()),
        "signed_nonzero_rate": float(nz.mean()),
        "mean_p0_truth_empty": float(p0[keep][~nz].mean()),
        "mean_p0_truth_nonzero": float(p0[keep][nz].mean()) if nz.any() else None,
        "mean_p_nonzero_pred": float(p_nz.mean()),
        "mean_p_true_signed": float(p_true.mean()),
        "mean_p_true_signed_nonzero": float(p_true[nz].mean()) if nz.any() else None,
        "mean_p_true_signed_empty": float(p_true[~nz].mean()),
        "raw_signed_accuracy": float((raw_signed[keep] == signed_truth[keep]).mean()),
        "raw_signed_nonzero_correct": int(((raw_signed[keep] == signed_truth[keep]) & nz).sum()),
        "raw_signed_empty_fp": int(((raw_signed[keep] != 0) & ~nz).sum()),
        "reliability_bins": bins,
    }


def get_synthetic():
    """Fresh held-out synthetic probs, cached. New seed0 1010900,
    same theme mix and slices as the v9 selection set (seed0
    991900), so these boards were used for neither training nor
    v9 selection. Variants id and auto_jitter, 700 boards each."""
    cache = os.path.join(HERE, "synthetic-probs-iter10.npz")
    if os.path.exists(cache):
        z = np.load(cache)
        return z["probs"], z["labels"], z["variant"]
    proto_dir = os.path.join(ROOT, "iter9-train", "sim-prototype-v9")
    sys.path.insert(0, proto_dir)
    import prototype_v9 as P
    import inference_v9 as I
    themes = (P.TEST_THEMES * 10 + P.REAL_BOARD_THEMES
              + P.HARD_PAIR_THEMES + P.MALTA_OSLO_THEMES)
    feats, labels, counts = P.gen_mix(
        700, (("clean", "mild", 0.7), ("train", "mild", 0.3)),
        seed0=1010900, themes=themes, variants=("id", "auto_jitter"),
        workers=2, label="iter10 bar synthetic")
    print("synthetic counts", counts, feats.shape, flush=True)
    # Sanity: bar neighbor columns masked neutral in extracted feats.
    grid = feats[:, 24:26].reshape(-1, 28, 12, 3)
    mask_vals = grid[:, :, [0, 1, 2, 9, 10, 11], :]
    print("bar mask unique values", np.unique(mask_vals)[:5], flush=True)
    params = I.load_params(os.path.join(ROOT, "iter9-train", "model_v9.npz"))
    n = len(feats)
    probs = np.empty((n, 28, 17), dtype=np.float64)
    flat = feats.reshape(-1, P.FEAT_DIM)
    pp = np.empty((len(flat), 17), dtype=np.float64)
    for s in range(0, len(flat), 4096):
        pp[s:s + 4096] = I.forward(params["point"], flat[s:s + 4096])
    probs[:] = pp.reshape(n, 28, 17)
    bar_flat = feats[:, 24:26].reshape(-1, P.FEAT_DIM)
    bp = np.empty((len(bar_flat), 17), dtype=np.float64)
    for s in range(0, len(bar_flat), 4096):
        bp[s:s + 4096] = I.forward(params["bar"], bar_flat[s:s + 4096])
    probs[:, 24:26] = bp.reshape(n, 2, 17).mean(axis=1, keepdims=True)
    probs = I.apply_temperature(probs.reshape(-1, 17)).reshape(n, 28, 17)
    variant = np.array(["id" if i % 2 == 0 else "auto_jitter"
                        for i in range(n)])
    np.savez_compressed(cache, probs=probs.astype(np.float32),
                        labels=labels.astype(np.int64), variant=variant)
    return probs, labels.astype(np.int64), variant


def train_prior():
    """Signed bar distribution implied by the renderer sampler."""
    proto_dir = os.path.join(ROOT, "iter9-train", "sim-prototype-v9")
    if proto_dir not in sys.path:
        sys.path.insert(0, proto_dir)
    import prototype_v9 as P
    rng = np.random.default_rng(1010)
    signed, both, strip_nz = [], 0, 0
    for _ in range(40000):
        lab = P.sample_position(rng)
        signed.append(lab[24] + lab[25])
        both += bool(lab[24] > 0 and lab[25] < 0)
        strip_nz += int(lab[24] != 0) + int(lab[25] != 0)
    signed = np.array(signed)
    return {
        "boards": 40000,
        "signed_nonzero_rate": float((signed != 0).mean()),
        "signed_pos_rate": float((signed > 0).mean()),
        "signed_neg_rate": float((signed < 0).mean()),
        "both_bar_rate": both / 40000,
        "strip_nonzero_rate": strip_nz / 80000,
        "count_abs_ge2_rate": float((np.abs(signed) >= 2).mean()),
    }


def sweep(datasets, families):
    """datasets: name -> (probs, truth, sources or None)."""
    caches = {}
    for name, (probs, truth, sources) in datasets.items():
        logp = np.log(np.maximum(probs, 1e-12))
        caches[name] = point_dp(logp)
    out = {}
    for fam, configs in families.items():
        out[fam] = []
        for cfg in configs:
            row = {"config": {k: cfg[k] for k in cfg if cfg[k] != DEFAULT_CONFIG[k]}}
            for name, (probs, truth, sources) in datasets.items():
                pred = decode_batch(probs, cfg, point_cache=caches[name])
                row[name] = metrics(pred, truth, probs, sources)
            out[fam].append(row)
    return out


def slim(m):
    keys = ["exact", "per_point", "mean_corrections", "bar_nonzero_correct",
            "bar_nonzero_n", "bar_nonzero_to_empty", "bar_empty_fp",
            "bar_empty_n", "bar_empty_fp_rate", "bar_strip_accuracy",
            "bar_signed_accuracy", "macro_per_point", "macro_corrections",
            "decline_rate", "confident_wrong"]
    return {k: m[k] for k in keys if k in m}


def main():
    data = {}
    rows_by = {}
    for mode in ("auto", "manual"):
        rows = load_per_frame(os.path.join(
            ROOT, "iter9-train", f"per-frame-v9-{mode}-143.jsonl"))
        rows_by[mode] = rows
        probs, truth, stored, sources = arrays(rows)
        data[f"expanded94_{mode}"] = (probs, truth, sources)
        pred0 = decode_batch(probs, {})
        agree = int((pred0[:, :26] == stored[:, :26]).all(axis=1).sum())
        print(mode, "expanded rows", len(rows), "base DP reproduces "
              "stored pred on", agree, "frames; strip agreement",
              float((pred0[:, :26] == stored[:, :26]).mean()), flush=True)
        print(mode, "base", slim(metrics(pred0, truth, probs, sources)), flush=True)

    # v8 comparison on the expanded93 intersection (v8 file predates
    # the wikimedia frame that made expanded94). Bar head frozen, so
    # bar probs should be identical; any bar pred change is coupling.
    coupling = {}
    for mode in ("auto", "manual"):
        v8rows = load_per_frame(os.path.join(
            ROOT, "iter8-train", f"per-frame-v8-{mode}-124.jsonl"))
        v9map = {(r["source_id"], r["frame"]): r for r in rows_by[mode]}
        pairs = [(r, v9map[(r["source_id"], r["frame"])]) for r in v8rows
                 if (r["source_id"], r["frame"]) in v9map]
        p8 = np.array([a["probs_label"] for a, _ in pairs])
        p9 = np.array([b["probs_label"] for _, b in pairs])
        t = np.array([a["truth"] for a, _ in pairs])
        pred8, pred9 = decode_batch(p8, {}), decode_batch(p9, {})
        coupling[mode] = {
            "frames": len(pairs),
            "bar_prob_max_abs_diff": float(np.abs(p8[:, 24:26] - p9[:, 24:26]).max()),
            "point_prob_mean_abs_diff": float(np.abs(p8[:, :24] - p9[:, :24]).mean()),
            "v8": slim(metrics(pred8, t, p8)),
            "v9": slim(metrics(pred9, t, p9)),
            "bar_pred_changed_frames": int((pred8[:, 24:26] != pred9[:, 24:26]).any(axis=1).sum()),
            "bar_changed_detail": [
                {"source_id": pairs[i][0]["source_id"], "frame": pairs[i][0]["frame"],
                 "truth_bar": [int(t[i, 24]), int(t[i, 25])],
                 "v8_bar": [int(pred8[i, 24]), int(pred8[i, 25])],
                 "v9_bar": [int(pred9[i, 24]), int(pred9[i, 25])],
                 "v8_slack": [int(pred8[i, 26]), int(-pred8[i, 27])],
                 "v9_slack": [int(pred9[i, 26]), int(-pred9[i, 27])]}
                for i in range(len(pairs))
                if (pred8[i, 24:26] != pred9[i, 24:26]).any()],
        }
        print("coupling", mode, json.dumps(coupling[mode], indent=1)[:2000], flush=True)

    # FP frame detail on expanded94 v9, both corner modes.
    fp_detail = {}
    for mode in ("auto", "manual"):
        probs, truth, sources = data[f"expanded94_{mode}"]
        pred = decode_batch(probs, {})
        pred_no_bar = decode_batch(probs, {"bar_cap": 0})
        sp = signed_bar_probs(probs)
        items = []
        for i, r in enumerate(rows_by[mode]):
            for strip in (24, 25):
                if truth[i, strip] == 0 and pred[i, strip] != 0:
                    k = pred[i, strip]
                    items.append({
                        "source_id": r["source_id"], "frame": r["frame"],
                        "strip": strip, "pred_count": int(k),
                        "log_margin_vs_empty": float(
                            np.log(max(probs[i, strip, k + 8], 1e-12))
                            - np.log(max(probs[i, strip, 8], 1e-12))),
                        "p_pred": float(probs[i, strip, k + 8]),
                        "p_empty": float(probs[i, strip, 8]),
                        "pred_slack": [int(pred[i, 26]), int(-pred[i, 27])],
                        "truth_borne_off": [int(truth[i, 26]), int(-truth[i, 27])],
                        "point_pred_changes_if_bar_forced_empty": int(
                            (pred[i, :24] != pred_no_bar[i, :24]).sum()),
                        "corrections": int((pred[i, :26] != truth[i, :26]).sum()),
                        "corrections_if_bar_forced_empty": int(
                            (pred_no_bar[i, :26] != truth[i, :26]).sum()),
                    })
        # True nonzero margins for separation comparison.
        nz_margins = []
        for i in range(len(truth)):
            for strip in (24, 25):
                if truth[i, strip] != 0:
                    k = truth[i, strip]
                    nz_margins.append(float(
                        np.log(max(probs[i, strip, k + 8], 1e-12))
                        - np.log(max(probs[i, strip, 8], 1e-12))))
        fp_detail[mode] = {"fp": items,
                           "true_nonzero_log_margins_sorted": sorted(nz_margins)}
        print("FP detail", mode, json.dumps(items, indent=1), flush=True)
        print(mode, "true nz margins", sorted(round(x, 2) for x in nz_margins), flush=True)

    synth_probs, synth_labels, variant = get_synthetic()
    for var in ("id", "auto_jitter"):
        m = variant == var
        data[f"synthetic_{var}"] = (synth_probs[m], synth_labels[m], None)
        pred0 = decode_batch(synth_probs[m], {})
        print("synthetic", var, slim(metrics(pred0, synth_labels[m], synth_probs[m])), flush=True)

    calib = {name: calibration(probs, truth)
             for name, (probs, truth, _) in data.items()}
    for name, c in calib.items():
        print("calib", name, {k: c[k] for k in c if k != "reliability_bins"}, flush=True)
        print(" bins", c["reliability_bins"], flush=True)

    prior = train_prior()
    print("renderer prior", prior, flush=True)
    for mode in ("auto",):
        probs, truth, _ = data[f"expanded94_{mode}"]
        signed = truth[:, 24] + truth[:, 25]
        print("expanded94 truth signed nonzero rate", float((signed != 0).mean()),
              "strip nz rate", float((truth[:, 24:26] != 0).mean()),
              "both", int(((truth[:, 24] > 0) & (truth[:, 25] < 0)).sum()),
              "borne off pos mean", float(truth[:, 26].mean()),
              "neg mean", float((-truth[:, 27]).mean()), flush=True)

    def cfg(**kw):
        c = dict(DEFAULT_CONFIG)
        c.update(kw)
        return c

    families = {
        "bar_flat": [cfg(bar_flat=v) for v in
                     [0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0]],
        "bar_per": [cfg(bar_per=v) for v in
                    [0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5]],
        "bar_temp": [cfg(bar_temp=v) for v in [1, 1.25, 1.5, 2, 2.5, 3, 4]],
        "bar_cap": [cfg(bar_cap=v) for v in [1, 2, 3, 4, 8]],
        "both_bar_gamma": [cfg(both_bar_gamma=v) for v in [0, 0.5, 1, 2, 4]],
        "slack_mu": [cfg(slack_mu=v) for v in
                     [-0.3, -0.2, -0.1, -0.05, 0, 0.05, 0.1, 0.2, 0.3]],
        "slack_quad": [cfg(slack_quad=v) for v in
                       [-0.05, -0.02, 0, 0.02, 0.05, 0.1]],
        "bar_off_gamma": [cfg(bar_off_gamma=v) for v in [0, 0.5, 1, 2, 4]],
        "flat_x_cap2": [cfg(bar_flat=v, bar_cap=2) for v in
                        [0, 0.5, 1.0, 1.5, 2.0]],
        "flat_x_baroff1": [cfg(bar_flat=v, bar_off_gamma=1.0) for v in
                           [0, 0.5, 1.0, 1.5, 2.0]],
        "flat_x_slackmu": [cfg(bar_flat=v, slack_mu=0.1) for v in
                           [0, 0.5, 1.0, 1.5, 2.0]],
    }
    sweeps = sweep(data, families)
    for fam, rows in sweeps.items():
        print(f"== {fam}")
        for row in rows:
            a, man = row["expanded94_auto"], row["expanded94_manual"]
            si, sj = row["synthetic_id"], row["synthetic_auto_jitter"]
            print(row["config"],
                  f"| expAuto exact {a['exact']} pp {a['per_point']:.3f} corr {a['mean_corrections']:.3f} macroCorr {a['macro_corrections']:.3f} barNZ {a['bar_nonzero_correct']}/{a['bar_nonzero_n']} FP {a['bar_empty_fp']}/{a['bar_empty_n']}",
                  f"| expMan exact {man['exact']} corr {man['mean_corrections']:.3f} barNZ {man['bar_nonzero_correct']}/{man['bar_nonzero_n']} FP {man['bar_empty_fp']}",
                  f"| synId exact {si['exact']} corr {si['mean_corrections']:.3f} barNZ {si['bar_nonzero_correct']}/{si['bar_nonzero_n']} FP {si['bar_empty_fp']}/{si['bar_empty_n']}",
                  f"| synJit exact {sj['exact']} corr {sj['mean_corrections']:.3f} barNZ {sj['bar_nonzero_correct']}/{sj['bar_nonzero_n']} FP {sj['bar_empty_fp']}/{sj['bar_empty_n']}",
                  flush=True)

    # Nested LOSO for the flat family on expanded94 auto (primary)
    # and manual: per held source, select flat minimizing pooled
    # corrections on the other sources, tie-break smaller flat.
    loso = {}
    flats = [0, 0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0]
    for mode in ("auto", "manual"):
        probs, truth, sources = data[f"expanded94_{mode}"]
        logp = np.log(np.maximum(probs, 1e-12))
        cache = point_dp(logp)
        preds = {v: decode_batch(probs, cfg(bar_flat=v), point_cache=cache)
                 for v in flats}
        uniq = sorted(set(sources))
        held_pred = np.zeros_like(truth)
        chosen = {}
        for s in uniq:
            train_idx = [i for i, x in enumerate(sources) if x != s]
            test_idx = [i for i, x in enumerate(sources) if x == s]
            best_v, best_key = None, None
            for v in flats:
                corr = (preds[v][train_idx, :26] != truth[train_idx, :26]).sum()
                key = (int(corr), v)
                if best_key is None or key < best_key:
                    best_key, best_v = key, v
            chosen[s] = best_v
            held_pred[test_idx] = preds[best_v][test_idx]
        loso[mode] = {
            "chosen_flat_by_held_source": chosen,
            "nested_loso_metrics": metrics(held_pred, truth, probs, sources),
            "base_metrics": metrics(preds[0], truth, probs, sources),
        }
        print("nested LOSO", mode, chosen, flush=True)
        print(" nested", slim(loso[mode]["nested_loso_metrics"]),
              "base", slim(loso[mode]["base_metrics"]), flush=True)

    out = {
        "note": "Tuning only on fresh synthetic (seed0 1010900) and "
                "expanded94 (partly development-set) macro/LOSO. "
                "Pristine/unseen/additions never evaluated here.",
        "coupling_v8_v9_expanded93": coupling,
        "fp_detail_expanded94": fp_detail,
        "calibration": calib,
        "renderer_prior": prior,
        "sweeps": {fam: [{"config": r["config"],
                          **{name: slim(r[name]) | (
                              {"by_source": {s: slim(v) for s, v in r[name]["by_source"].items()}}
                              if "by_source" in r[name] else {})
                             for name in r if name != "config"}}
                         for r in rows]
                   for fam, rows in sweeps.items()},
        "nested_loso_flat": {
            mode: {"chosen_flat_by_held_source": v["chosen_flat_by_held_source"],
                   "nested": slim(v["nested_loso_metrics"]),
                   "base": slim(v["base_metrics"])}
            for mode, v in loso.items()},
    }
    with open(os.path.join(HERE, "metrics-bar-iter10.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("wrote metrics-bar-iter10.json", flush=True)


if __name__ == "__main__":
    main()
