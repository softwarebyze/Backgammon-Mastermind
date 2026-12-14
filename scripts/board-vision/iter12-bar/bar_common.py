#!/usr/bin/env python3
"""Shared code, iteration 12 worker 2 (bar head fixed mix).

Selection data only: fresh synthetic seed0 1210900 plus
expanded94 (partly development-set). Pristine, unseen, and
additions rows are filtered out by source before any metric.
Point weights frozen at v10. Mandatory review, decline 0.6,
temperature 1.12. No em dashes.
"""
import collections
import importlib.util
import json
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
PROTO_DIR = os.path.join(ROOT, "iter10-train", "sim-prototype-v10")
sys.path.insert(0, PROTO_DIR)
sys.path.insert(0, os.path.join(ROOT, "iter10-bar"))
import prototype_v10 as P  # noqa: E402
import inference_v10 as I  # noqa: E402
from bar_dp import decode_batch, point_dp, DEFAULT_CONFIG  # noqa: E402

V10_MODEL = os.path.join(ROOT, "iter10-train", "model_v10.npz")
LABELS = os.path.expanduser(
    "~/workspace/goals/backgammon-mastermind-board-scanner/"
    "hidden_files/real-eval-labels.jsonl")
EXPANDED_SOURCES = {
    "PPu38oxZNaE", "cKO7bBCb7II", "rACn3XKLOMM", "6KkgZf582ro",
    "a-NjHUOIo8w", "41aNoSehfZw", "Ow_-WNcpLKo", "d6rmNTK5zH8",
    "b8Ncyz-tht0", "DZvi938AG-k", "7KmvYPa0kus", "spW1KHxS2lU",
    "5iOq4qCi-mM", "wikimedia-commons"}
BASE_CONFIG = dict(DEFAULT_CONFIG, bar_single_obs=True,
                   bar_pair_gamma=2.0)
SYNTH_SEED0 = 1210900


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    spec.loader.exec_module(mod)
    return mod


def load_v10():
    with np.load(V10_MODEL) as z:
        raw = {k: z[k].copy() for k in z.files}
    point = {k: raw["point_" + k].astype(np.float32)
             for k in I.PARAM_KEYS}
    bar = {k: raw["bar_" + k].astype(np.float32)
           for k in I.PARAM_KEYS}
    return raw, point, bar


def forward_batched(params, feats):
    out = np.empty((len(feats), 17), dtype=np.float64)
    for s in range(0, len(feats), 4096):
        out[s:s + 4096] = I.forward(params, feats[s:s + 4096])
    return out


def shift_bar_feats(bar_feats, dcol, drow):
    """bar_feats (N,2,504) feature-grid shift, edge replication."""
    grid = bar_feats.reshape(-1, 28, 12, 3)
    if drow:
        grid = np.pad(grid, ((0, 0), (abs(drow), abs(drow)),
                             (0, 0), (0, 0)), mode="edge")
        start = abs(drow) + drow
        grid = grid[:, start:start + 28]
    if dcol:
        grid = np.pad(grid, ((0, 0), (0, 0),
                             (abs(dcol), abs(dcol)), (0, 0)),
                      mode="edge")
        start = abs(dcol) + dcol
        grid = grid[:, :, start:start + 12]
    return np.ascontiguousarray(
        grid.reshape(bar_feats.shape)).astype(np.uint8)


SHIFTS = {
    "none": [(0, 0)],
    "C_dx": [(-1, 0), (0, 0), (1, 0)],
    "C_dy": [(0, -2), (0, 0), (0, 2)],
    "C_cross": [(0, 0), (-1, 0), (1, 0), (0, -2), (0, 2)],
}


def bar_q(bar_params, bar_feats, shift_name="none"):
    """Raw signed q (N,17), averaged over both crops and shifts.

    bar_feats (N,2,504) model space, crop 25 is the vertical flip.
    """
    n = len(bar_feats)
    acc = np.zeros((n, 17), dtype=np.float64)
    for dcol, drow in SHIFTS[shift_name]:
        shifted = shift_bar_feats(bar_feats, dcol, drow)
        flat = shifted.reshape(-1, P.FEAT_DIM)
        probs = forward_batched(bar_params, flat)
        acc += probs.reshape(n, 2, 17).mean(axis=1)
    return acc / len(SHIFTS[shift_name])


def assemble_probs(point_probs24, q_raw, signs=None):
    """Tempered (N,28,17) label-space probs for DP.

    point_probs24: tempered label-space point probs (N,24,17).
    q_raw: raw model-space signed bar distribution (N,17).
    signs: +1 if label positive is lighter, else -1 (expanded);
    None means synthetic label space equals model space.
    Tray strips are filled uniform; DP infers borne off as slack
    and decline uses strips 0..25 only.
    """
    n = len(point_probs24)
    q = I.apply_temperature(q_raw).astype(np.float64)
    if signs is not None:
        flip = np.asarray(signs) < 0
        q[flip] = q[flip][:, ::-1]
    probs = np.full((n, 28, 17), 1.0 / 17.0, dtype=np.float64)
    probs[:, :24] = point_probs24
    probs[:, 24] = q
    probs[:, 25] = q
    return probs


def decode(probs, config=None, b1=0.0, cache=None):
    cfg = dict(BASE_CONFIG)
    if config:
        cfg.update(config)
    p = probs
    if b1:
        p = probs.copy()
        bonus = np.exp(b1 * (np.abs(np.arange(-8, 9)) == 1))
        for strip in (24, 25):
            q = p[:, strip] * bonus[None, :]
            p[:, strip] = q / q.sum(axis=1, keepdims=True)
    if cache is None:
        cache = point_dp(np.log(np.maximum(p, 1e-12)))
    return decode_batch(p, cfg, point_cache=cache), p


def metrics(pred, truth, probs=None, sources=None):
    pred, truth = np.asarray(pred), np.asarray(truth)
    n = len(truth)
    wrong26 = pred[:, :26] != truth[:, :26]
    exact = ~wrong26.any(axis=1)
    nz = truth[:, 24:26] != 0
    empty = ~nz
    fp = int((empty & (pred[:, 24:26] != 0)).sum())
    nz_correct = int((nz & (pred[:, 24:26] == truth[:, 24:26])).sum())
    out = {
        "n": int(n),
        "exact_count": int(exact.sum()),
        "exact": f"{int(exact.sum())}/{n}",
        "exact_rate": float(exact.mean()),
        "per_point": float((pred[:, :24] == truth[:, :24]).mean()),
        "mean_corrections": float(wrong26.sum(axis=1).mean()),
        "bar_nonzero_n": int(nz.sum()),
        "bar_nonzero_correct": nz_correct,
        "bar_nonzero": f"{nz_correct}/{int(nz.sum())}",
        "bar_nonzero_recall": float(nz_correct / max(nz.sum(), 1)),
        "bar_nonzero_to_empty": int(
            (nz & (pred[:, 24:26] == 0)).sum()),
        "bar_nonzero_wrong": int(
            (nz & (pred[:, 24:26] != 0)
             & (pred[:, 24:26] != truth[:, 24:26])).sum()),
        "bar_empty_n": int(empty.sum()),
        "bar_empty_fp": fp,
        "bar_empty_fp_rate": float(fp / max(empty.sum(), 1)),
        "bar_strip_accuracy": float(
            (pred[:, 24:26] == truth[:, 24:26]).mean()),
        "bar_signed_accuracy": float(
            ((pred[:, 24] + pred[:, 25])
             == (truth[:, 24] + truth[:, 25])).mean()),
        "bar_both_pred_frames": int(
            ((pred[:, 24] > 0) & (pred[:, 25] < 0)).sum()),
        "bar_both_truth_frames": int(
            ((truth[:, 24] > 0) & (truth[:, 25] < 0)).sum()),
    }
    # Raw signed argmax is reported separately by callers.
    if probs is not None:
        chosen = np.stack(
            [probs[i, np.arange(26), pred[i, :26] + 8]
             for i in range(n)])
        decline = chosen.min(axis=1) < 0.6
        out["decline_rate"] = float(decline.mean())
        out["confident_wrong"] = int(((~decline) & ~exact).sum())
    if sources is not None:
        by = collections.defaultdict(list)
        for i, s in enumerate(sources):
            by[s].append(i)
        per = {s: metrics(pred[idx], truth[idx])
               for s, idx in sorted(by.items())}
        out["macro_bar_strip_accuracy"] = float(np.mean(
            [v["bar_strip_accuracy"] for v in per.values()]))
        out["macro_corrections"] = float(np.mean(
            [v["mean_corrections"] for v in per.values()]))
        out["macro_per_point"] = float(np.mean(
            [v["per_point"] for v in per.values()]))
        out["macro_exact_rate"] = float(np.mean(
            [v["exact_rate"] for v in per.values()]))
        loso = []
        for s in per:
            idx = [i for i, src in enumerate(sources) if src != s]
            loso.append(metrics(pred[idx], truth[idx]))
        out["loso_bar_nonzero_recall_range"] = [
            float(min(v["bar_nonzero_recall"] for v in loso)),
            float(max(v["bar_nonzero_recall"] for v in loso))]
        out["loso_bar_empty_fp_range"] = [
            int(min(v["bar_empty_fp"] for v in loso)),
            int(max(v["bar_empty_fp"] for v in loso))]
        out["loso_corrections_range"] = [
            float(min(v["mean_corrections"] for v in loso)),
            float(max(v["mean_corrections"] for v in loso))]
        out["by_source"] = {
            s: {k: v[k] for k in (
                "n", "exact", "mean_corrections", "bar_nonzero",
                "bar_empty_fp", "bar_strip_accuracy")}
            for s, v in per.items()}
    return out


def raw_signed_metrics(q_tempered_label, truth):
    """Raw signed argmax vs signed truth, both-bar frames excluded."""
    both = (truth[:, 24] > 0) & (truth[:, 25] < 0)
    keep = ~both
    signed_truth = truth[keep, 24] + truth[keep, 25]
    pred = q_tempered_label[keep].argmax(axis=1) - 8
    nz = signed_truth != 0
    return {
        "frames": int(keep.sum()),
        "both_bar_truth_frames": int(both.sum()),
        "signed_accuracy": float((pred == signed_truth).mean()),
        "nonzero_n": int(nz.sum()),
        "nonzero_correct": int(((pred == signed_truth) & nz).sum()),
        "nonzero_recall": float(
            (pred[nz] == signed_truth[nz]).mean()) if nz.any() else None,
        "nonzero_to_empty": int((nz & (pred == 0)).sum()),
        "empty_n": int((~nz).sum()),
        "empty_fp": int(((pred != 0) & ~nz).sum()),
        "empty_accuracy": float((pred[~nz] == 0).mean()),
        "mean_p0_truth_empty": float(
            q_tempered_label[keep][~nz, 8].mean()),
        "mean_p0_truth_nonzero": float(
            q_tempered_label[keep][nz, 8].mean()) if nz.any() else None,
    }


def synthetic_selection(workers=2, seed0=SYNTH_SEED0,
                        cache_name="synthetic-selection-cache.npz"):
    """Fresh synthetic feats, cached as point probs plus bar feats."""
    cache = os.path.join(HERE, cache_name)
    if os.path.exists(cache):
        z = np.load(cache, allow_pickle=False)
        return (z["point_probs24"], z["bar_feats"], z["labels"],
                [str(v) for v in z["variant"]])
    themes = (P.TEST_THEMES * 10 + P.REAL_BOARD_THEMES
              + P.HARD_PAIR_THEMES + P.MALTA_OSLO_THEMES)
    feats, labels, counts = P.gen_mix(
        700, (("clean", "mild", 0.7), ("train", "mild", 0.3)),
        seed0=seed0, themes=themes,
        variants=("id", "auto_jitter"), workers=workers,
        label="iter12 bar synthetic selection")
    print("synthetic counts", counts, feats.shape, flush=True)
    _, point, _ = load_v10()
    n = len(feats)
    flat = feats[:, :24].reshape(-1, P.FEAT_DIM)
    pp = forward_batched(point, flat)
    point_probs24 = I.apply_temperature(pp).reshape(n, 24, 17)
    bar_feats = feats[:, 24:26].copy()
    variant = np.array(["id" if i % 2 == 0 else "auto_jitter"
                        for i in range(n)])
    np.savez_compressed(
        cache, point_probs24=point_probs24.astype(np.float32),
        bar_feats=bar_feats, labels=labels.astype(np.int64),
        variant=variant)
    return point_probs24, bar_feats, labels.astype(np.int64), list(variant)


def expanded94():
    """Expanded94 point probs (label space) plus bar feats, cached.

    Rows outside EXPANDED_SOURCES are filtered before any use.
    """
    cache = os.path.join(ROOT, "iter11-bar", "expanded94-cache.npz")  # read-only
    assert os.path.exists(cache), "iter11 expanded94 cache missing; refusing to rebuild"
    if os.path.exists(cache):
        z = np.load(cache, allow_pickle=False)
        return {corner: {
            "point_probs24": z[corner + "_point_probs24"],
            "bar_feats": z[corner + "_bar_feats"],
            "truth": z["truth"], "signs": z["signs"],
            "sources": [str(s) for s in z["sources"]]}
            for corner in ("auto", "manual")}
    harness = load_module(
        "eval_real", os.path.join(ROOT, "iter3-eval", "eval_real.py"))
    rows = [r for r in harness.load_labels(LABELS)
            if r["source_id"] in EXPANDED_SOURCES]
    assert len(rows) == 94, len(rows)

    def key(row):
        return row["source_id"] + "|" + os.path.basename(row["frame_path"])

    auto = {}
    for name in ("iter6-combined/auto-corners-108.json",
                 "iter7-data/auto-corners-pristine-iter7.json"):
        auto.update(json.load(open(os.path.join(ROOT, name))))
    refit_raw = json.load(open(os.path.join(
        ROOT, "iter8-corners", "corners-refit-iter8.json")))
    refit = {k: v["board_corners_px_refit_iter8"]
             for k, v in refit_raw.items()
             if isinstance(v, dict)
             and "board_corners_px_refit_iter8" in v}
    manual = {key(r): refit.get(key(r), r["board_corners_px"])
              for r in rows}
    missing = [r for r in rows if key(r) not in auto]
    if missing:
        detector = load_module(
            "corner_detect_v4",
            os.path.join(ROOT, "iter4-corners", "corner_detect_v4.py"))
        for r in missing:
            corners, score, info = detector.detect_corners(
                r["frame_path"], return_info=True)
            auto[key(r)] = [list(c) for c in corners]
            print("detected auto corners for", key(r), flush=True)
    _, point, _ = load_v10()
    truth = np.array([harness.label_strips(r) for r in rows])
    signs = np.array([1 if r.get("positive_is_lighter", True) else -1
                      for r in rows])
    sources = np.array([r["source_id"] for r in rows])
    store = {"truth": truth, "signs": signs, "sources": sources}
    result = {}
    for corner, cmap in (("auto", auto), ("manual", manual)):
        feats = []
        for row in rows:
            arr = harness.warp_frame(row["frame_path"], cmap[key(row)])
            feats.append(I.extract_features(arr))
        feats = np.array(feats)
        flat = feats[:, :24].reshape(-1, P.FEAT_DIM)
        pp = I.apply_temperature(
            forward_batched(point, flat)).reshape(len(rows), 24, 17)
        # Point probs to label space: flip class axis where needed.
        flip = signs < 0
        pp[flip] = pp[flip][:, :, ::-1]
        store[corner + "_point_probs24"] = pp.astype(np.float32)
        store[corner + "_bar_feats"] = feats[:, 24:26].copy()
        result[corner] = {
            "point_probs24": pp, "bar_feats": feats[:, 24:26],
            "truth": truth, "signs": signs,
            "sources": list(sources)}
    np.savez_compressed(cache, **store)
    return result


def evaluate_candidate(bar_params, synth, expanded, config=None,
                       b1=0.0, shift_name="none"):
    """Full selection metrics for one bar head plus decode config."""
    point_probs24, bar_feats, labels, variant = synth
    q = bar_q(bar_params, bar_feats, shift_name)
    probs = assemble_probs(point_probs24, q)
    cache = point_dp(np.log(np.maximum(probs, 1e-12)))
    pred, p_used = decode(probs, config, b1, cache)
    out = {"synthetic": {}, "expanded94": {}}
    variant = np.array(variant)
    for name, mask in (("id", variant == "id"),
                       ("auto_jitter", variant == "auto_jitter"),
                       ("pooled", np.ones(len(labels), dtype=bool))):
        m = metrics(pred[mask], labels[mask], p_used[mask])
        q_lab = p_used[mask, 24]
        m["raw_signed"] = raw_signed_metrics(q_lab, labels[mask])
        out["synthetic"][name] = m
    for corner in ("auto", "manual"):
        e = expanded[corner]
        qe = bar_q(bar_params, e["bar_feats"], shift_name)
        pe = assemble_probs(e["point_probs24"], qe, e["signs"])
        cache_e = point_dp(np.log(np.maximum(pe, 1e-12)))
        pred_e, p_e = decode(pe, config, b1, cache_e)
        m = metrics(pred_e, e["truth"], p_e, e["sources"])
        m["raw_signed"] = raw_signed_metrics(p_e[:, 24], e["truth"])
        m["note"] = "expanded94 partly development-set"
        out["expanded94"][corner] = m
    out["selection_score"] = selection_score(out)
    return out


def selection_score(result):
    synth = result["synthetic"]
    signed = np.mean([synth["id"]["bar_signed_accuracy"],
                      synth["auto_jitter"]["bar_signed_accuracy"]])
    return float(signed
                 + 0.5 * synth["pooled"]["bar_nonzero_recall"]
                 - synth["pooled"]["bar_empty_fp_rate"]
                 + 0.5 * result["expanded94"]["auto"]
                 ["macro_bar_strip_accuracy"])


def guardrails(candidate, baseline):
    """Iteration 12 pre-registered checks. Returns (ok, reasons)."""
    reasons = []
    cs, bs = candidate["synthetic"]["pooled"], baseline["synthetic"]["pooled"]
    if cs["bar_empty_fp"] > bs["bar_empty_fp"]:
        reasons.append("synthetic empty FP return (count above baseline)")
    if cs["bar_empty_fp_rate"] > bs["bar_empty_fp_rate"]:
        reasons.append("synthetic empty FP rate above baseline")
    if cs["bar_nonzero_recall"] < bs["bar_nonzero_recall"]:
        reasons.append("synthetic nonzero recall down")
    gain = (cs["bar_nonzero_recall"] - bs["bar_nonzero_recall"] >= 0.01
            or cs["bar_signed_accuracy"] - bs["bar_signed_accuracy"] >= 0.0075)
    if not gain:
        reasons.append("synthetic recall/signed gain below threshold")
    if bs["bar_signed_accuracy"] - cs["bar_signed_accuracy"] > 0.003:
        reasons.append("synthetic signed accuracy down over 0.3 points")
    if bs["exact_rate"] - cs["exact_rate"] > 0.005:
        reasons.append("synthetic exact down over 0.5 points")
    if cs["mean_corrections"] - bs["mean_corrections"] > 0.02:
        reasons.append("synthetic corrections worse over 0.02")
    for corner in ("auto", "manual"):
        c = candidate["expanded94"][corner]
        b = baseline["expanded94"][corner]
        if c["exact_count"] < 10:
            reasons.append(f"expanded94 {corner} exact below 10/94 (dev)")
        if c["macro_bar_strip_accuracy"] < b["macro_bar_strip_accuracy"]:
            reasons.append(f"expanded94 {corner} macro bar strip down (dev)")
        if (c["loso_bar_nonzero_recall_range"][0]
                < b["loso_bar_nonzero_recall_range"][0]):
            reasons.append(f"expanded94 {corner} LOSO nonzero recall "
                           "lower bound down (dev)")
        if (c["loso_corrections_range"][1]
                - b["loso_corrections_range"][1] > 0.05):
            reasons.append(f"expanded94 {corner} LOSO corrections "
                           "upper bound worse over 0.05 (dev)")
        if c["mean_corrections"] - b["mean_corrections"] > 0.05:
            reasons.append(f"expanded94 {corner} corrections worse "
                           "over 0.05 (dev)")
        if c["confident_wrong"] > b["confident_wrong"]:
            reasons.append(f"expanded94 {corner} confident-wrong up (dev)")
        if c["decline_rate"] < b["decline_rate"]:
            reasons.append(f"expanded94 {corner} decline down (dev)")
    ca, ba = candidate["expanded94"]["auto"], baseline["expanded94"]["auto"]
    cm, bm = candidate["expanded94"]["manual"], baseline["expanded94"]["manual"]
    if ca["bar_nonzero_correct"] < ba["bar_nonzero_correct"] + 1:
        reasons.append("expanded94 auto bar nonzero below baseline+1 (dev)")
    if cm["bar_nonzero_correct"] < bm["bar_nonzero_correct"]:
        reasons.append("expanded94 manual bar nonzero down (dev)")
    if ca["bar_empty_fp"] > ba["bar_empty_fp"]:
        reasons.append("expanded94 auto FP above baseline (dev)")
    if cm["bar_empty_fp"] > 1:
        reasons.append("expanded94 manual FP above 1 (dev)")
    return (not reasons), reasons


def confirmation_guardrails(candidate, baseline):
    """Fresh-seed confirmation checks, pooled synthetic only."""
    reasons = []
    cs, bs = candidate["synthetic"]["pooled"], baseline["synthetic"]["pooled"]
    if cs["bar_empty_fp"] > bs["bar_empty_fp"]:
        reasons.append("confirm empty FP return (count above baseline)")
    if cs["bar_nonzero_recall"] < bs["bar_nonzero_recall"]:
        reasons.append("confirm nonzero recall down")
    if bs["bar_signed_accuracy"] - cs["bar_signed_accuracy"] > 0.003:
        reasons.append("confirm signed accuracy down over 0.3 points")
    if bs["exact_count"] - cs["exact_count"] > 7:
        reasons.append("confirm exact down over 7 boards")
    if cs["mean_corrections"] - bs["mean_corrections"] > 0.02:
        reasons.append("confirm corrections worse over 0.02")
    return (not reasons), reasons


def brief(result):
    s = result["synthetic"]
    a = result["expanded94"]["auto"]
    m = result["expanded94"]["manual"]
    return (
        f"synth signed id {100*s['id']['bar_signed_accuracy']:.1f}% "
        f"jit {100*s['auto_jitter']['bar_signed_accuracy']:.1f}% "
        f"nz {s['pooled']['bar_nonzero']} "
        f"({100*s['pooled']['bar_nonzero_recall']:.1f}%) "
        f"FP {s['pooled']['bar_empty_fp']}/{s['pooled']['bar_empty_n']} "
        f"exact id {s['id']['exact']} jit {s['auto_jitter']['exact']} | "
        f"exp94-auto(dev) exact {a['exact']} nz {a['bar_nonzero']} "
        f"FP {a['bar_empty_fp']} corr {a['mean_corrections']:.3f} "
        f"macro-bar {100*a['macro_bar_strip_accuracy']:.1f}% | "
        f"exp94-man(dev) exact {m['exact']} nz {m['bar_nonzero']} "
        f"FP {m['bar_empty_fp']} corr {m['mean_corrections']:.3f} | "
        f"score {result['selection_score']:.4f}")
