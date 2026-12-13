#!/usr/bin/env python3
"""Train v23 candidates (iteration 23, train worker).

Warm start point head from v14 G36e1a10, bar head frozen byte-equal
from F2e2a275 in every candidate. One lever per
PREREGISTRATION-iter23-train.md: occupied-to-empty penalty
beta * p_empty on truly occupied point strips (beta 1.0 arm P1,
beta 3.0 arm P3), gradient beta * p_empty * (e_empty - p), added
before the same per-strip weight normalization as all other terms.
Training composition is the pre-midlum iter21 base (no midlum
family rows; midlum dose lever dead iter21/iter22, not retried).
Selection only on held-out synthetic fresh seeds plus expanded94
macro/LOSO in eval_expanded94_v23.py. Expanded94 is a
development-set. All221, pristine, and honest-check sets never
used for selection. Mandatory review, decline 0.6, temperature
1.12, bar DP gamma 2.0, bar margin tau 0.55. Synthetic is not real
accuracy. No em dashes.
"""
import argparse
import hashlib
import json
import os
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")

import numpy as np

import prototype_v23 as P
from inference_v23 import forward as cnn_forward, PARAM_KEYS

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
V14_MODEL = os.path.join(ROOT, "iter14-train",
                         "model_v14_candidateG36e1a10.npz")
BAR_MODEL = os.path.join(ROOT, "iter12-bar", "model_bar_F2e2a275.npz")
MIX = (("train", "mild", 0.40), ("clean", "mild", 0.15),
       ("tilt", "mild", 0.15), ("dim", "shadow_mild", 0.06),
       ("clean", "shadow_mild", 0.04), ("hand", "mild", 0.05),
       ("overlap", "mild", 0.05),
       ("clean", "registration", 0.05),
       ("tilt", "registration", 0.05))
POINT_TRAY = list(range(24)) + [26, 27]
ALPHAS = (0.05, 0.10, 0.20)
ARMS = (("P1", 1.0), ("P3", 3.0))
LRS = {1: 0.00008, 2: 0.00005}
ORIG_SAMPLE_POSITION = P.sample_position
HEIGHT_WEIGHTS = {"0": 1.0, "1": 3.4, "2": 4.0, "3": 4.2, "4": 4.4,
                  "5+": 4.4, "tray_occupied": 1.5}
SIGN_LAMBDA = 0.9
EMPTY_LAMBDA = 0.3
VARIANTS = {
    "H36": ("hard17 themes, occupied emphasis, lambda_geo 36, "
            "standard replay", 36.0, "std"),
    "H72": ("hard17 themes, occupied emphasis, lambda_geo 72, "
            "standard replay", 72.0, "std"),
    "X36": ("hard17 themes, occupied emphasis, lambda_geo 36, "
            "strong teacher-exact replay", 36.0, "strong"),
}
REPLAY = {"std": {"jitter_exact": 6.0, "jitter_near": 2.5,
                  "id_exact": 3.0, "id_near": 1.5, "other": 1.0},
          "strong": {"jitter_exact": 10.0, "jitter_near": 4.0,
                     "id_exact": 5.0, "id_near": 2.5, "other": 1.0}}


def balanced_position(rng):
    """15 per side, heights shifted from h1 toward h2/h3/tall."""
    labels = np.zeros(P.N_STRIPS, dtype=np.int64)
    occupied = set()
    for sign in ((1, -1) if rng.random() < 0.5 else (-1, 1)):
        bar = int(rng.choice([0, 1, 2], p=[0.72, 0.22, 0.06]))
        off = int(rng.choice([0, 1, 2, 3, 5],
                             p=[0.68, 0.14, 0.09, 0.06, 0.03]))
        need = 15 - bar - off
        k = int(np.clip(round(need / rng.uniform(1.9, 2.7)), 4, 8))
        heights = np.ones(k, dtype=int)
        remaining = need - k
        if rng.random() < 0.4 and remaining >= 4:
            extra = int(min(remaining, rng.choice([4, 4, 5, 6])))
            heights[0] += extra
            remaining -= extra
        inc_w = {1: 2.6, 2: 2.2, 3: 1.6, 4: 1.2, 5: 0.9, 6: 0.6}
        for _ in range(remaining):
            w = np.array([inc_w.get(int(h), 0.0) for h in heights])
            if w.sum() <= 0:
                break
            heights[int(rng.choice(k, p=w / w.sum()))] += 1
        free = [p for p in range(24) if p not in occupied]
        pts = rng.choice(free, size=k, replace=False)
        for p, h in zip(pts, heights):
            labels[int(p)] = sign * int(h)
            occupied.add(int(p))
        if sign > 0:
            labels[24] = bar
            labels[26] = off
        else:
            labels[25] = -bar
            labels[27] = -off
    return labels


def tall_position(rng):
    """Tall-stack sampler: fewer points, heights shifted to 3-7.

    About 70 percent of sides seed a stack of height 5 or more.
    Used only for the auto_jitter tall chunk, so tall-stack
    height reading is trained under measured auto-corner warp.
    """
    labels = np.zeros(P.N_STRIPS, dtype=np.int64)
    occupied = set()
    for sign in ((1, -1) if rng.random() < 0.5 else (-1, 1)):
        bar = int(rng.choice([0, 1, 2], p=[0.78, 0.17, 0.05]))
        off = int(rng.choice([0, 1, 2, 3], p=[0.74, 0.15, 0.07, 0.04]))
        need = 15 - bar - off
        k = int(np.clip(round(need / rng.uniform(2.6, 3.6)), 3, 6))
        heights = np.ones(k, dtype=int)
        remaining = need - k
        if rng.random() < 0.7 and remaining >= 4:
            extra = int(min(remaining, rng.choice([4, 5, 5, 6])))
            heights[0] += extra
            remaining -= extra
        inc_w = {1: 1.2, 2: 1.8, 3: 2.2, 4: 1.8, 5: 1.2, 6: 0.7}
        for _ in range(remaining):
            w = np.array([inc_w.get(int(h), 0.0) for h in heights])
            if w.sum() <= 0:
                break
            heights[int(rng.choice(k, p=w / w.sum()))] += 1
        free = [p for p in range(24) if p not in occupied]
        pts = rng.choice(free, size=k, replace=False)
        for p, h in zip(pts, heights):
            labels[int(p)] = sign * int(h)
            occupied.add(int(p))
        if sign > 0:
            labels[24] = bar
            labels[26] = off
        else:
            labels[25] = -bar
            labels[27] = -off
    return labels


def sample_position_v17(rng):
    if rng.random() < 0.4:
        return ORIG_SAMPLE_POSITION(rng)
    return balanced_position(rng)


def mixed_train_themes_v17():
    aug = P.make_augmented_themes(P.TRAIN_THEMES, 12, seed=2118181)
    sat = P.make_saturated_themes(12, seed=2128282)
    classic = [P.TRAIN_THEMES[i % len(P.TRAIN_THEMES)] for i in range(12)]
    rng = np.random.default_rng(21100)
    real = [P.REAL_BOARD_THEMES[int(i)] for i in
            rng.integers(0, len(P.REAL_BOARD_THEMES), size=36)]
    hard = [P.HARD_PAIR_THEMES[int(i)] for i in
            rng.integers(0, len(P.HARD_PAIR_THEMES), size=18)]
    targeted = [P.MALTA_OSLO_THEMES[i % len(P.MALTA_OSLO_THEMES)]
                for i in range(9)]
    close_by_family = P.make_close_pair_themes(3, seed=211001)
    close = [t for fam in P.CLOSE_PAIR_FAMILIES
             for t in close_by_family[fam]]
    gibraltar = P.make_gibraltar_themes(9, seed=211002)
    london = P.make_london_themes(12, seed=211003)
    shadow = P.make_shadow_themes(12, seed=211004)
    hard17 = P.make_hard17_themes(30, seed=211005)
    return (classic + aug + sat + real + hard + targeted + close
            + gibraltar + london + shadow + hard17)


def load_npz(path):
    with np.load(path) as z:
        return {k: z[k].astype(np.float32) for k in z.files}


def save_candidate(point_params, bar_params, name):
    path = os.path.join(HERE, "..", name)
    out = {}
    for k in PARAM_KEYS:
        out["point_" + k] = point_params[k]
        out["bar_" + k] = bar_params[k]
    np.savez_compressed(path, **out)
    print(f"saved {path} {os.path.getsize(path)} bytes", flush=True)
    return path


def bar_hash(bar_params):
    h = hashlib.sha256()
    for k in PARAM_KEYS:
        h.update(k.encode())
        h.update(np.ascontiguousarray(bar_params[k]).tobytes())
    return h.hexdigest()


def height_hist(labels):
    h = np.abs(labels[:, :24]).ravel()
    occ = h[h > 0]
    return {"occupied_per_board": float((h > 0).sum() / len(labels)),
            "empty_frac": float((h == 0).mean()),
            "height_counts": {str(k): int((h == k).sum())
                              for k in range(8)},
            "height_share_of_occupied": {
                str(k): float((occ == k).mean()) for k in range(1, 8)}}


def probs_for(point_params, feats):
    """Point-strip probs (rows, 24, classes), computed once per set."""
    f = feats[:, :24].reshape(-1, P.FEAT_DIM)
    probs = np.empty((len(f), P.N_CLASSES), dtype=np.float32)
    for s in range(0, len(f), 4096):
        probs[s:s + 4096] = cnn_forward(point_params, f[s:s + 4096])
    return probs.reshape(len(feats), 24, P.N_CLASSES)


def synthetic_point_eval(point_params, feats, labels, probs_all=None):
    """Raw point-head eval on id/auto_jitter row pairs.

    probs_all optionally carries probs_for output so pooled and
    per-set metrics reuse one forward pass; numbers are identical.
    """
    if probs_all is None:
        probs_all = probs_for(point_params, feats)
    out = {}
    for variant, rows in (("id", slice(0, None, 2)),
                          ("auto_jitter", slice(1, None, 2))):
        lab = labels[rows][:, :24].reshape(-1).astype(int)
        probs = probs_all[rows].reshape(-1, P.N_CLASSES)
        pred = probs.argmax(axis=1) - P.LABEL_OFFSET
        occ = lab != 0
        heights = {}
        for h in (0, 1, 2, 3, 4):
            m = np.abs(lab) == h
            heights[str(h)] = {"n": int(m.sum()),
                               "accuracy": float((pred[m] == lab[m]).mean())}
        m = np.abs(lab) >= 5
        heights["5+"] = {"n": int(m.sum()),
                         "accuracy": float((pred[m] == lab[m]).mean())}
        pred_b = pred.reshape(-1, 24)
        lab_b = lab.reshape(-1, 24)
        board_exact = (pred_b == lab_b).all(axis=1)
        # Synthetic confident-wrong: raw board not exact and the
        # minimum chosen point probability after temperature 1.12
        # is at least 0.6 (decline threshold), per pre-registration.
        q = np.maximum(probs.astype(np.float64), 1e-12) ** (1.0 / 1.12)
        q = q / q.sum(axis=1, keepdims=True)
        chosen = q.max(axis=1).reshape(-1, 24)
        confident_wrong = int(((chosen.min(axis=1) >= 0.6)
                               & ~board_exact).sum())
        out[variant] = {
            "boards": int(len(labels[rows])),
            "raw_board_exact_count": int(board_exact.sum()),
            "raw_board_exact_rate": float(board_exact.mean()),
            "raw_mean_point_corrections": float(
                (pred_b != lab_b).sum(1).mean()),
            "confident_wrong": confident_wrong,
            "decline_rate_raw": float((chosen.min(axis=1) < 0.6).mean()),
            "per_point_raw": float((pred == lab).mean()),
            "empty_accuracy": float((pred[~occ] == 0).mean()),
            "empty_n": int((~occ).sum()),
            "empty_to_occupied": int(((~occ) & (pred != 0)).sum()),
            "empty_to_occupied_rate": float(
                ((~occ) & (pred != 0)).sum() / max(int((~occ).sum()), 1)),
            "occupied_accuracy": float((pred[occ] == lab[occ]).mean()),
            "occupied_n": int(occ.sum()),
            "occupied_to_empty": int((occ & (pred == 0)).sum()),
            "occupied_to_empty_rate": float(
                (occ & (pred == 0)).sum() / max(int(occ.sum()), 1)),
            "mean_p_empty_occupied": float(
                probs[occ, P.LABEL_OFFSET].mean()),
            "mean_p_empty_empty": float(
                probs[~occ, P.LABEL_OFFSET].mean()),
            "positive_occupied_accuracy": float(
                (pred[lab > 0] == lab[lab > 0]).mean()),
            "negative_occupied_accuracy": float(
                (pred[lab < 0] == lab[lab < 0]).mean()),
            "heights": heights,
            "sign_flips": int((occ & (pred != 0)
                               & ((pred > 0) != (lab > 0))).sum()),
            "sign_flip_rate_occupied": float(
                (occ & (pred != 0) & ((pred > 0) != (lab > 0))).sum()
                / max(int(occ.sum()), 1)),
            "wrong_height_same_sign": int((occ & (pred != 0)
                               & ((pred > 0) == (lab > 0))
                               & (pred != lab)).sum()),
            "h1_2_accuracy": float((pred[(np.abs(lab) >= 1)
                               & (np.abs(lab) <= 2)]
                               == lab[(np.abs(lab) >= 1)
                               & (np.abs(lab) <= 2)]).mean()),
            "h4plus_accuracy": float((pred[np.abs(lab) >= 4]
                               == lab[np.abs(lab) >= 4]).mean()),
            "mean_p_true": float(
                probs[np.arange(len(lab)), lab + P.LABEL_OFFSET].mean()),
        }
    return out


def train_one_epoch(model, feats, labels, rng, lr, class_weights,
                    strip_factor, lambda_geo, beta_occ_empty=0.0):
    """One epoch, board-grouped batches of 20 rows x 26 strips.

    Base gradient as v13 (label smoothing, sign/empty group aux,
    focal and strip-factor weighting). Board-level term at
    geometric-mean scale: lambda_geo * (1 - G) with G the geometric
    mean of p_true over the 24 point strips of the row; gradient
    lambda_geo * G / 24 * (p - onehot_true) on point strips, added
    before the same per-strip weight normalization. Lambda in the
    tens makes this comparable to per-strip cross-entropy, unlike
    the v13 product form where mean soft-exact P was about 0.007.
    """
    n_rows, n_strips = labels.shape
    strip_idx = np.tile(np.asarray(POINT_TRAY), 1)
    order = rng.permutation(n_rows)
    total_loss, seen, p_board_sum, p_board_n = 0.0, 0, 0.0, 0
    p_empty_occ_sum, p_empty_occ_n = 0.0, 0
    for start in range(0, n_rows, 20):
        rows_idx = order[start:start + 20]
        b = len(rows_idx)
        x = feats[rows_idx].reshape(-1, P.FEAT_DIM)
        flat_lab = labels[rows_idx].reshape(-1).astype(np.int64)
        y = flat_lab + P.LABEL_OFFSET
        sidx = np.tile(strip_idx, b)
        factor = strip_factor[rows_idx].reshape(-1)
        drop = (rng.random((len(y), len(model.p["b4"])),
                           dtype=np.float32) > 0.10).astype(np.float32) / 0.9
        probs, cache = cnn_forward(model.p, x, return_cache=True,
                                   dropout_mask=drop)
        w = class_weights[y] * factor
        p_true = probs[np.arange(len(y)), y]
        w = w * np.power(1.0 - p_true, 0.5).astype(np.float32)
        total_loss += float(-np.log(p_true + 1e-9).mean())
        seen += 1
        grad = probs.copy()
        grad -= 0.02 / P.N_CLASSES
        grad[np.arange(len(y)), y] -= 0.98
        # Sign/empty group auxiliary, as iter11/iter12.
        aux = np.zeros_like(probs)
        pos_mass = probs[:, P.LABEL_OFFSET + 1:].sum(axis=1)
        neg_mass = probs[:, :P.LABEL_OFFSET].sum(axis=1)
        is_pos = flat_lab > 0
        is_neg = flat_lab < 0
        is_empty = flat_lab == 0
        if is_pos.any():
            a = probs[is_pos].copy()
            a[:, P.LABEL_OFFSET + 1:] -= (
                probs[is_pos][:, P.LABEL_OFFSET + 1:]
                / np.maximum(pos_mass[is_pos], 1e-6)[:, None])
            aux[is_pos] = SIGN_LAMBDA * a
        if is_neg.any():
            a = probs[is_neg].copy()
            a[:, :P.LABEL_OFFSET] -= (
                probs[is_neg][:, :P.LABEL_OFFSET]
                / np.maximum(neg_mass[is_neg], 1e-6)[:, None])
            aux[is_neg] = SIGN_LAMBDA * a
        if is_empty.any():
            a = probs[is_empty].copy()
            a[:, P.LABEL_OFFSET] -= 1.0
            aux[is_empty] = EMPTY_LAMBDA * a
        aux[sidx >= 26] = 0.0
        grad = grad + aux
        # Occupied-to-empty penalty (iter23 lever): beta * p_empty
        # on truly occupied point strips only (sidx < 24; tray
        # strips 26/27 excluded). Gradient beta * p_empty *
        # (e_empty - p), added before the same per-strip weight
        # normalization as every other term.
        occ_point = (flat_lab != 0) & (sidx < 24)
        if occ_point.any():
            p_empty_occ_sum += float(
                probs[occ_point, P.LABEL_OFFSET].sum())
            p_empty_occ_n += int(occ_point.sum())
            if beta_occ_empty > 0:
                p_empty = probs[occ_point, P.LABEL_OFFSET]
                pen = (-beta_occ_empty * p_empty[:, None]
                       * probs[occ_point])
                pen[:, P.LABEL_OFFSET] += beta_occ_empty * p_empty
                grad[occ_point] += pen.astype(np.float32)
        # Board-level geometric-mean term on the 24 point strips.
        probs_b = probs.reshape(b, n_strips, P.N_CLASSES)
        p_true_b = p_true.reshape(b, n_strips)
        g_board = np.exp(np.log(np.maximum(
            p_true_b[:, :24], 1e-9)).mean(axis=1))
        p_board_sum += float(g_board.sum())
        p_board_n += b
        if lambda_geo > 0:
            onehot = np.zeros((b, 24, P.N_CLASSES), dtype=np.float32)
            y_b = y.reshape(b, n_strips)[:, :24]
            np.put_along_axis(onehot, y_b[:, :, None], 1.0, axis=2)
            grad_b = grad.reshape(b, n_strips, P.N_CLASSES)
            grad_b[:, :24] += (lambda_geo * g_board[:, None, None] / 24.0
                               * (probs_b[:, :24] - onehot)
                               ).astype(np.float32)
            grad = grad_b.reshape(-1, P.N_CLASSES)
        grad *= (w / w.sum())[:, None].astype(np.float32)
        grads = model._backward(cache, grad, drop)
        model.step += 1
        for k, param in model.p.items():
            g = grads[k].astype(np.float32)
            model.m[k] = 0.9 * model.m[k] + 0.1 * g
            model.v[k] = 0.999 * model.v[k] + 0.001 * g * g
            m_hat = model.m[k] / (1 - 0.9 ** model.step)
            v_hat = model.v[k] / (1 - 0.999 ** model.step)
            param -= lr * m_hat / (np.sqrt(v_hat) + 1e-8)
    mean_p_board = p_board_sum / max(p_board_n, 1)
    mean_p_empty_occ = p_empty_occ_sum / max(p_empty_occ_n, 1)
    print(f"  epoch loss {total_loss / max(seen, 1):.4f} lr {lr} "
          f"mean geometric-mean G {mean_p_board:.4f} beta "
          f"{beta_occ_empty} mean p_empty on occupied point strips "
          f"{mean_p_empty_occ:.4f} (synthetic training diagnostic)",
          flush=True)
    return total_loss / max(seen, 1), mean_p_board, mean_p_empty_occ


def pooled_eval(params, sets, probs_by_set=None):
    feats = np.concatenate([f for f, _ in sets.values()])
    labels = np.concatenate([l for _, l in sets.values()])
    probs_all = None
    if probs_by_set is not None:
        probs_all = np.concatenate(
            [probs_by_set[k] for k in sets], axis=0)
    return synthetic_point_eval(params, feats, labels, probs_all)


def eval_all(params, test_feats, test_labels, close_sets, targeted_sets, hard_sets):
    """All synthetic selection metrics with one forward per set."""
    close_probs = {fam: probs_for(params, f)
                   for fam, (f, l) in close_sets.items()}
    targ_probs = {nm: probs_for(params, f)
                  for nm, (f, l) in targeted_sets.items()}
    return {
        "general": synthetic_point_eval(params, test_feats, test_labels),
        "close_pooled": pooled_eval(params, close_sets, close_probs),
        "close_by_family": {
            fam: synthetic_point_eval(params, f, l, close_probs[fam])
            for fam, (f, l) in close_sets.items()},
        "targeted_pooled": pooled_eval(params, targeted_sets, targ_probs),
        "targeted_by_set": {
            nm: synthetic_point_eval(params, f, l, targ_probs[nm])
            for nm, (f, l) in targeted_sets.items()},
        "hard17": synthetic_point_eval(
            params, hard_sets["hard17"][0], hard_sets["hard17"][1]),
    }



import sys
sys.path.insert(0, os.path.join(HERE, ".."))
import bar_dp  # noqa: E402

FAMILY_MIX = (("clean", "mild", 0.40), ("train", "mild", 0.40),
              ("broadcast", "mild", 0.20))
HARD_MIX = (("clean", "mild", 0.5), ("train", "mild", 0.3),
            ("dim", "shadow_mild", 0.2))


def borne_off_metric(point_params, bar_params, feats, labels):
    """Mean abs DP predicted borne-off where true borne-off is 0.

    Synthetic only. Rows are auto_jitter rows of general plus
    midlum selection sets. Temperature 1.12, frozen bar head
    averaged over the two bar strips as in inference, bar DP
    gamma 2.0.
    """
    n = len(labels)
    probs = np.empty((n, 28, P.N_CLASSES), dtype=np.float64)
    pt_idx = list(range(24)) + [26, 27]
    f = feats[:, pt_idx].reshape(-1, P.FEAT_DIM)
    out = np.empty((len(f), P.N_CLASSES), dtype=np.float32)
    for s in range(0, len(f), 4096):
        out[s:s + 4096] = cnn_forward(point_params, f[s:s + 4096])
    probs[:, pt_idx] = out.reshape(n, len(pt_idx), P.N_CLASSES)
    bf = feats[:, [24, 25]].reshape(-1, P.FEAT_DIM)
    bout = np.empty((len(bf), P.N_CLASSES), dtype=np.float32)
    for s in range(0, len(bf), 4096):
        bout[s:s + 4096] = cnn_forward(bar_params, bf[s:s + 4096])
    bar_probs = bout.reshape(n, 2, P.N_CLASSES).mean(axis=1)
    probs[:, 24] = bar_probs
    probs[:, 25] = bar_probs
    q = np.maximum(probs, 1e-12) ** (1.0 / 1.12)
    q = q / q.sum(axis=2, keepdims=True)
    counts = bar_dp.decode_batch(q, bar_dp.CANDIDATE_CONFIG)
    pred_tray = np.abs(counts[:, [26, 27]]).astype(float)
    true_tray = np.abs(labels[:, [26, 27]]).astype(int)
    mask = true_tray == 0
    return {
        "mean_predicted_borne_off_true_zero": float(
            pred_tray[mask].mean()),
        "n_sides_true_zero": int(mask.sum()),
        "boards": int(n),
        "mean_predicted_borne_off_all": float(pred_tray.mean()),
        "mean_true_borne_off": float(true_tray.mean()),
    }


def eval_all23(params, bar_params, sel):
    close_probs = {fam: probs_for(params, f)
                   for fam, (f, l) in sel["close"].items()}
    targ_probs = {nm: probs_for(params, f)
                  for nm, (f, l) in sel["targeted"].items()}
    hard_probs = {nm: probs_for(params, f)
                  for nm, (f, l) in sel["hard"].items()}
    mid_f = np.concatenate([sel["midlum_main"][0],
                            sel["midlum_sub"][0]])
    mid_l = np.concatenate([sel["midlum_main"][1],
                            sel["midlum_sub"][1]])
    borne_feats = np.concatenate([sel["general"][0][1::2],
                                  mid_f[1::2]])
    borne_labels = np.concatenate([sel["general"][1][1::2],
                                   mid_l[1::2]])
    return {
        "general": synthetic_point_eval(params, *sel["general"]),
        "close_pooled": pooled_eval(params, sel["close"], close_probs),
        "close_by_family": {
            fam: synthetic_point_eval(params, f, l, close_probs[fam])
            for fam, (f, l) in sel["close"].items()},
        "targeted_pooled": pooled_eval(params, sel["targeted"],
                                       targ_probs),
        "targeted_by_set": {
            nm: synthetic_point_eval(params, f, l, targ_probs[nm])
            for nm, (f, l) in sel["targeted"].items()},
        "hard17": synthetic_point_eval(params, *sel["hard"]["hard17"],
                                       hard_probs["hard17"]),
        "hard18": synthetic_point_eval(params, *sel["hard"]["hard18"],
                                       hard_probs["hard18"]),
        "hard_pooled": pooled_eval(params, sel["hard"], hard_probs),
        "midlum": synthetic_point_eval(params, mid_f, mid_l),
        "midlum_main": synthetic_point_eval(
            params, *sel["midlum_main"]),
        "midlum_subvariant": synthetic_point_eval(
            params, *sel["midlum_sub"]),
        "borne_off": borne_off_metric(params, bar_params,
                                      borne_feats, borne_labels),
    }


def sampler_histogram(pools):
    """Expected positive-Y row histogram over theme pools.

    pools: list of (themes, rows). Theme assignment per board is
    uniform random inside gen_mix, so expected row share is the
    pool theme fraction weighted by rows.
    """
    bins = [(0, 75), (75, 85), (85, 105), (105, 125), (125, 140),
            (140, 180), (180, 256)]
    hist = {f"{lo}-{hi}": 0.0 for lo, hi in bins}
    total = sum(rows for _, rows in pools)
    mid_dark = 0.0
    for themes, rows in pools:
        w = rows / total / max(len(themes), 1)
        for t in themes:
            py, ny = P.luminance(t[4]), P.luminance(t[5])
            for lo, hi in bins:
                if lo <= py < hi:
                    hist[f"{lo}-{hi}"] += w
                    break
            if py < 140 and ny <= 60:
                mid_dark += w
    return {"positive_y_histogram_expected_row_share": hist,
            "expected_share_positive_y_under_140_dark_negative":
                float(mid_dark),
            "total_rows": int(total)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boards", type=int, default=750)
    ap.add_argument("--chunk-boards", type=int, default=100)
    ap.add_argument("--test-boards", type=int, default=400)
    ap.add_argument("--close-boards-per-family", type=int, default=40)
    ap.add_argument("--targeted-boards", type=int, default=80)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--seed", type=int, default=23190)
    ap.add_argument("--out-suffix", default="")
    args = ap.parse_args()
    wall0 = time.time()
    v14 = load_npz(V14_MODEL)
    v14_point = {k: v14["point_" + k] for k in PARAM_KEYS}
    bar_file = load_npz(BAR_MODEL)
    bar_params = {k: bar_file["bar_" + k] for k in PARAM_KEYS}
    frozen_bar_hash = bar_hash(bar_params)
    bar_equal = all(np.array_equal(v14["bar_" + k], bar_params[k])
                    for k in PARAM_KEYS)
    print("F2e2a275 bar head sha256 of arrays", frozen_bar_hash,
          "v14 candidate bar arrays byte-equal to F2e2a275:",
          bar_equal, flush=True)
    assert bar_equal
    assert frozen_bar_hash.startswith("287be1e4"), frozen_bar_hash

    # Held-out synthetic selection, original sampler, fresh seeds.
    P.sample_position = ORIG_SAMPLE_POSITION
    sel = {}
    test_themes = (P.TEST_THEMES * 10 + P.REAL_BOARD_THEMES
                   + P.HARD_PAIR_THEMES + P.MALTA_OSLO_THEMES)
    t0 = time.time()
    f, l, counts = P.gen_mix(
        args.test_boards, (("clean", "mild", 0.7),
                           ("train", "mild", 0.3)),
        seed0=2310900, themes=test_themes,
        variants=("id", "auto_jitter"), workers=args.workers,
        label="v23 synthetic general selection")
    sel["general"] = (f, l)
    close_themes = P.make_close_pair_themes(9, seed=2320003)
    sel["close"] = {}
    for i, fam in enumerate(P.CLOSE_PAIR_FAMILIES):
        f, l, _ = P.gen_mix(
            args.close_boards_per_family,
            (("clean", "mild", 0.7), ("train", "mild", 0.3)),
            seed0=2311900 + 1000 * i, themes=close_themes[fam],
            variants=("id", "auto_jitter"), workers=args.workers,
            label=f"v23 synthetic close {fam}")
        sel["close"][fam] = (f, l)
    sel["targeted"] = {}
    f, l, _ = P.gen_mix(
        2 * args.targeted_boards, (("dim", "shadow_mild", 0.5),
                                   ("train", "shadow_mild", 0.3),
                                   ("clean", "shadow_mild", 0.2)),
        seed0=2312900, themes=P.make_shadow_themes(32, seed=2320102),
        variants=("id", "auto_jitter"), workers=args.workers,
        label="v23 synthetic shadow selection")
    sel["targeted"]["shadow"] = (f, l)
    f, l, _ = P.gen_mix(
        args.targeted_boards, (("clean", "mild", 0.6),
                               ("train", "mild", 0.4)),
        seed0=2313900, themes=P.make_gibraltar_themes(16, seed=2320103),
        variants=("id", "auto_jitter"), workers=args.workers,
        label="v23 synthetic gibraltar selection")
    sel["targeted"]["gibraltar"] = (f, l)
    f, l, _ = P.gen_mix(
        args.targeted_boards, (("tilt", "mild", 0.7),
                               ("tilt", "registration", 0.3)),
        seed0=2314900, themes=P.make_london_themes(16, seed=2320104),
        variants=("id", "auto_jitter"), workers=args.workers,
        label="v23 synthetic london selection")
    sel["targeted"]["london"] = (f, l)
    sel["hard"] = {}
    f, l, _ = P.gen_mix(
        2 * args.targeted_boards, HARD_MIX, seed0=2315900,
        themes=P.make_hard17_themes(32, seed=2320105),
        variants=("id", "auto_jitter"), workers=args.workers,
        label="v23 synthetic hard17 selection")
    sel["hard"]["hard17"] = (f, l)
    f, l, _ = P.gen_mix(
        2 * args.targeted_boards, HARD_MIX, seed0=2316900,
        themes=P.make_hard18_themes(32, seed=2320106),
        variants=("id", "auto_jitter"), workers=args.workers,
        label="v23 synthetic hard18 selection")
    sel["hard"]["hard18"] = (f, l)
    mid_themes = P.make_midlum_positive_dark_pair_themes(
        48, seed=2320107)
    mid_meta = list(P.LAST_MIDLUM_META)
    main_themes_sel = [t for t, m in zip(mid_themes, mid_meta)
                       if not m["subvariant"]]
    sub_themes_sel = [t for t, m in zip(mid_themes, mid_meta)
                      if m["subvariant"]]
    n_mid_main = int(round(3 * args.targeted_boards * 0.70))
    n_mid_sub = 3 * args.targeted_boards - n_mid_main
    f, l, _ = P.gen_mix(
        n_mid_main, FAMILY_MIX, seed0=2317900,
        themes=main_themes_sel, variants=("id", "auto_jitter"),
        workers=args.workers,
        label="v23 synthetic midlum main selection")
    sel["midlum_main"] = (f, l)
    f, l, _ = P.gen_mix(
        n_mid_sub, FAMILY_MIX, seed0=2318000,
        themes=sub_themes_sel, variants=("id", "auto_jitter"),
        workers=args.workers,
        label="v23 synthetic midlum subvariant selection")
    sel["midlum_sub"] = (f, l)
    base_eval = eval_all23(v14_point, bar_params, sel)
    info = {
        "init": "point warm start v14 G36e1a10, bar head F2e2a275 frozen",
        "preregistration": "PREREGISTRATION-iter23-train.md",
        "bar_head_sha256_arrays": frozen_bar_hash,
        "bar_model_file": "iter12-bar/model_bar_F2e2a275.npz",
        "bar_byte_equal_v14_candidate": bool(bar_equal),
        "mix": [list(m) for m in MIX],
        "family_mix": [list(m) for m in FAMILY_MIX],
        "selection_seeds": {
            "general": 2310900, "close": "2311900+1000*i",
            "shadow": 2312900, "gibraltar": 2313900,
            "london": 2314900, "hard17": 2315900,
            "hard18": 2316900, "midlum_main": 2317900,
            "midlum_subvariant": 2318000,
            "theme_seeds": {"close": 2320003, "shadow": 2320102,
                            "gibraltar": 2320103, "london": 2320104,
                            "hard17": 2320105, "hard18": 2320106,
                            "midlum": 2320107}},
        "midlum_selection_theme_meta": mid_meta,
        "workers": args.workers, "boards": args.boards,
        "chunk_boards": args.chunk_boards,
        "test_boards": args.test_boards,
        "close_boards_per_family": args.close_boards_per_family,
        "targeted_boards": args.targeted_boards,
        "test_render_seconds": time.time() - t0,
        "synthetic": {"v14": base_eval},
        "candidates": {}, "arms": {}}
    for kind in ("general", "close_pooled", "targeted_pooled",
                 "hard_pooled", "midlum"):
        s = base_eval[kind]["auto_jitter"]
        print(f"synthetic {kind} v14 jitter pp "
              f"{100*s['per_point_raw']:.1f}% occ "
              f"{100*s['occupied_accuracy']:.1f}% pos "
              f"{100*s['positive_occupied_accuracy']:.1f}% empty "
              f"{100*s['empty_accuracy']:.1f}% flips "
              f"{s['sign_flips']} exact "
              f"{s['raw_board_exact_count']}/{s['boards']} "
              f"conf-wrong {s['confident_wrong']}", flush=True)
    print("v14 borne-off metric", base_eval["borne_off"], flush=True)

    # Training data shared across arms.
    main_themes = mixed_train_themes_v17()
    assert len(main_themes) == 180, len(main_themes)
    t0 = time.time()
    P.sample_position = sample_position_v17
    main_f, main_l, main_counts = P.gen_mix(
        args.boards, MIX, seed0=1181000, themes=main_themes,
        variants=("id", "auto_jitter"), workers=args.workers,
        label="v23 train main control")
    pooled_themes = (P.make_hard17_themes(24, seed=211104)
                     + P.make_hard18_themes(24, seed=211106))
    hue_themes = P.make_hue_close_lum_themes21(24, seed=211107)
    low_themes = P.make_low_contrast_themes21(24, seed=211108)
    info["hard_chunk_theme_counts"] = {
        "pooled_hard17_hard18": len(pooled_themes),
        "hue_close_lum": len(hue_themes),
        "low_contrast_low_stacks": len(low_themes),
        "midlum_family_rows": 0}
    info["penalty"] = {
        "form": "beta * p_empty on truly occupied point strips, "
                "gradient beta * p_empty * (e_empty - p), tray "
                "strips excluded, before per-strip weight "
                "normalization",
        "arms": {arm: beta for arm, beta in ARMS}}
    shadow_themes = P.make_shadow_themes(48, seed=211105)
    f, l, counts = P.gen_mix(
        args.chunk_boards, (("dim", "shadow_mild", 0.5),
                            ("train", "shadow_mild", 0.3),
                            ("clean", "shadow_mild", 0.2)),
        seed0=1183000, themes=shadow_themes,
        variants=("auto_jitter",), workers=args.workers,
        label="v23 train shadow")
    shadow_chunk = ("shadow", f, l, ["auto_jitter"] * len(l), counts)
    P.sample_position = tall_position
    f, l, counts = P.gen_mix(
        args.chunk_boards, (("train", "mild", 0.5),
                            ("clean", "mild", 0.3),
                            ("tilt", "mild", 0.2)),
        seed0=1184000, themes=main_themes,
        variants=("auto_jitter",), workers=args.workers,
        label="v23 train tall")
    tall_chunk = ("tall", f, l, ["auto_jitter"] * len(l), counts)
    P.sample_position = sample_position_v17
    targeted_themes = (P.make_gibraltar_themes(24, seed=211102)
                       + P.make_london_themes(24, seed=211103))
    f, l, counts = P.gen_mix(
        args.chunk_boards, (("clean", "mild", 0.5),
                            ("tilt", "mild", 0.5)),
        seed0=1185000, themes=targeted_themes,
        variants=("auto_jitter",), workers=args.workers,
        label="v23 train targeted")
    targeted_chunk = ("targeted", f, l, ["auto_jitter"] * len(l),
                      counts)
    # Hard chunk, pre-midlum iter21 base composition, shared by
    # both beta arms. Full plan chunk_boards=100: pooled 120 rows,
    # hue_close_lum 40 rows, low_contrast_low_stacks 40 rows.
    pooled_rows = int(round(1.2 * args.chunk_boards))
    hue_rows = int(round(0.4 * args.chunk_boards))
    low_rows = int(round(0.4 * args.chunk_boards))
    f, l, counts = P.gen_mix(
        pooled_rows, HARD_MIX, seed0=1182000,
        themes=pooled_themes, variants=("auto_jitter",),
        workers=args.workers, label="v23 train pooled hard")
    pooled_chunk = ("hard_pooled", f, l,
                    ["auto_jitter"] * len(l), counts)
    f, l, counts = P.gen_mix(
        hue_rows, HARD_MIX, seed0=1182100,
        themes=hue_themes, variants=("auto_jitter",),
        workers=args.workers, label="v23 train hue_close_lum")
    hue_chunk = ("hue_close_lum", f, l,
                 ["auto_jitter"] * len(l), counts)
    f, l, counts = P.gen_mix(
        low_rows, HARD_MIX, seed0=1182200,
        themes=low_themes, variants=("auto_jitter",),
        workers=args.workers,
        label="v23 train low_contrast_low_stacks")
    low_chunk = ("low_contrast_low_stacks", f, l,
                 ["auto_jitter"] * len(l), counts)
    P.sample_position = ORIG_SAMPLE_POSITION
    info["train_render_seconds"] = time.time() - t0
    weights = P.class_weights_for(main_l)
    info["class_weights"] = [float(v) for v in weights]

    def prepare(labels, pt_feats, pt_labels, variant_tag):
        is_jitter = variant_tag == "auto_jitter"
        n_correct = np.zeros(len(labels), dtype=int)
        for s0 in range(0, len(labels), 256):
            block = pt_feats[s0:s0 + 256][:, :24].reshape(
                -1, P.FEAT_DIM)
            probs = cnn_forward(v14_point, block)
            pred = (probs.argmax(axis=1)
                    - P.LABEL_OFFSET).reshape(-1, 24)
            n_correct[s0:s0 + 256] = (
                pred == pt_labels[s0:s0 + 256][:, :24]).sum(axis=1)
        fac = REPLAY["std"]
        replay = np.ones(len(labels), dtype=np.float32)
        replay[is_jitter & (n_correct == 24)] = fac["jitter_exact"]
        replay[is_jitter & (n_correct == 23)] = fac["jitter_near"]
        replay[~is_jitter & (n_correct == 24)] = fac["id_exact"]
        replay[~is_jitter & (n_correct == 23)] = fac["id_near"]
        strip_factor = np.ones((len(labels), len(POINT_TRAY)),
                               dtype=np.float32)
        ah = np.abs(pt_labels)
        for h, w in HEIGHT_WEIGHTS.items():
            m = np.zeros_like(ah, dtype=bool)
            if h == "5+":
                m[:, :24] = ah[:, :24] >= 5
            elif h == "tray_occupied":
                m[:, 24:] = pt_labels[:, 24:] != 0
            else:
                m[:, :24] = ah[:, :24] == int(h)
            strip_factor[m] = w
        tall_boost = np.ones_like(strip_factor)
        tall_boost[:, :24] = np.where(
            ah[:, :24] >= 4, 2.0,
            np.where(ah[:, :24] == 3, 1.5, 1.0))
        tall_boost[~is_jitter] = 1.0
        strip_factor = strip_factor * tall_boost * replay[:, None]
        replay_info = {
            "teacher_exact_rows": int((n_correct == 24).sum()),
            "teacher_near_exact_rows": int((n_correct == 23).sum()),
            "rows_total": int(len(labels)),
            "replay_factors": fac}
        return strip_factor, replay_info

    def dump_info():
        info["wall_seconds"] = time.time() - wall0
        with open(os.path.join(
                HERE, "..", f"train-v23-info{args.out_suffix}.json"),
                "w") as fh:
            json.dump(info, fh, indent=1)

    dump_info()
    shared = {}
    for arm, beta in ARMS:
        chunks = [("main", main_f, main_l,
                   ["id", "auto_jitter"] * (len(main_l) // 2),
                   main_counts),
                  pooled_chunk, hue_chunk, low_chunk, shadow_chunk,
                  tall_chunk, targeted_chunk]
        feats = np.concatenate([c[1] for c in chunks])
        labels = np.concatenate([c[2] for c in chunks])
        variant_tag = np.array([t for c in chunks for t in c[3]])
        pt_feats = feats[:, POINT_TRAY]
        pt_labels = labels[:, POINT_TRAY].astype(int)
        pools = [(main_themes, len(main_l)),
                 (pooled_themes, pooled_rows),
                 (hue_themes, hue_rows),
                 (low_themes, low_rows),
                 (shadow_themes, len(shadow_chunk[2])),
                 (main_themes, len(tall_chunk[2])),
                 (targeted_themes, len(targeted_chunk[2]))]
        hist = sampler_histogram(pools)
        hist["midlum_family_rows"] = 0
        print(arm, "beta", beta, "sampler histogram",
              json.dumps(hist), flush=True)
        if "strip_factor" not in shared:
            shared["strip_factor"], shared["replay_info"] = prepare(
                labels, pt_feats, pt_labels, variant_tag)
        strip_factor = shared["strip_factor"]
        replay_info = shared["replay_info"]
        info["arms"][arm] = {
            "rows": int(len(labels)),
            "jitter_rows": int((variant_tag == "auto_jitter").sum()),
            "chunks": {c[0]: {"rows": int(len(c[2])),
                              "mix_counts": c[4]} for c in chunks},
            "sampler": hist, "replay": replay_info,
            "lambda_geo": 36.0, "beta_occ_empty": beta,
            "snapshots": {}}
        rng = np.random.default_rng(args.seed)
        model = P.CNN(rng)
        for k in PARAM_KEYS:
            model.p[k] = v14_point[k].copy()
        train_rng = np.random.default_rng(args.seed + 1)
        for epoch in (1, 2):
            lr = LRS[epoch]
            t0 = time.time()
            loss, mean_p, mean_p_empty_occ = train_one_epoch(
                model, pt_feats, pt_labels, train_rng, lr, weights,
                strip_factor, 36.0, beta_occ_empty=beta)
            train_s = time.time() - t0
            for alpha in ALPHAS:
                snap = f"{arm}e{epoch}a{int(round(alpha * 100)):02d}"
                params = {k: (alpha * model.p[k]
                              + (1.0 - alpha) * v14_point[k]
                              ).astype(np.float32)
                          for k in PARAM_KEYS}
                path = save_candidate(
                    params, bar_params,
                    f"model_v23_candidate{snap}{args.out_suffix}.npz")
                saved = load_npz(path)
                saved_bar = {k: saved["bar_" + k]
                             for k in PARAM_KEYS}
                assert bar_hash(saved_bar) == frozen_bar_hash, snap
                assert all(np.array_equal(saved_bar[k], bar_params[k])
                           for k in PARAM_KEYS), snap
                ev = eval_all23(params, bar_params, sel)
                info["synthetic"][snap] = ev
                info["arms"][arm]["snapshots"][snap] = {
                    "epoch": epoch, "lr": lr,
                    "alpha_toward_trained": alpha,
                    "loss": loss, "mean_geometric_mean_g": mean_p,
                    "beta_occ_empty": beta,
                    "mean_p_empty_occupied_train_synthetic":
                        mean_p_empty_occ,
                    "train_seconds_epoch": train_s,
                    "model_file": os.path.basename(path),
                    "bar_head_sha256_arrays": bar_hash(saved_bar),
                    "bar_head_byte_equal_F2e2a275": True}
                g = ev["general"]["auto_jitter"]
                c = ev["close_pooled"]["auto_jitter"]
                sh = ev["targeted_by_set"]["shadow"]["auto_jitter"]
                hp = ev["hard_pooled"]["auto_jitter"]
                mi = ev["midlum"]["auto_jitter"]
                print(f"{snap} gen jit pp {100*g['per_point_raw']:.1f}% "
                      f"occ {100*g['occupied_accuracy']:.1f}% exact "
                      f"{g['raw_board_exact_count']}/{g['boards']} | "
                      f"close occ {100*c['occupied_accuracy']:.1f}% "
                      f"exact {c['raw_board_exact_count']}/"
                      f"{c['boards']} | shadow occ "
                      f"{100*sh['occupied_accuracy']:.1f}% | hard "
                      f"pooled occ {100*hp['occupied_accuracy']:.1f}% "
                      f"| midlum occ {100*mi['occupied_accuracy']:.1f}% "
                      f"pos {100*mi['positive_occupied_accuracy']:.1f}% "
                      f"exact {mi['raw_board_exact_count']}/"
                      f"{mi['boards']} | borne-off "
                      f"{ev['borne_off']['mean_predicted_borne_off_true_zero']:.3f}",
                      flush=True)
            dump_info()
    dump_info()
    print(f"wall {info['wall_seconds']:.0f}s")


if __name__ == "__main__":
    main()
