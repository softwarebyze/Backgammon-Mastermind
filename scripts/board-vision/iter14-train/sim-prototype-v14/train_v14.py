#!/usr/bin/env python3
"""Train v14 candidates (iteration 14, train worker).

Warm start point head from v13 B1e2a20, bar head frozen byte-equal
from F2e2a275 in every candidate, verified by hash and per-array
equality. Levers per PREREGISTRATION-v14.md written before training:
shadow and low-contrast themes plus cast-shadow style, occupied
height emphasis, board-level loss at geometric-mean scale with
lambda_geo 0 (S0 ablation), 12 (G12), 36 (G36), low lr as v13,
alpha 0.1/0.2/0.3 toward trained from v13, teacher-exact replay
with v13 teacher. Selection only on held-out synthetic fresh seeds
plus expanded94 macro/LOSO in eval_v14.py. Expanded94 partly
development-set. Pristine38, unseen, additions, tilted, all221,
and new iter14 sources never used. No real labels in training.
Mandatory review, decline 0.6, temperature 1.12, bar DP gamma 2.0,
bar margin tau 0.55 decline gate at evaluation. Synthetic is not
real accuracy. No em dashes.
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

import prototype_v14 as P
from inference_v14 import forward as cnn_forward, PARAM_KEYS

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
V13_MODEL = os.path.join(ROOT, "iter13-train",
                         "model_v13_candidateB1e2a20.npz")
BAR_MODEL = os.path.join(ROOT, "iter12-bar", "model_bar_F2e2a275.npz")
MIX = (("train", "mild", 0.35), ("clean", "mild", 0.15),
       ("tilt", "mild", 0.15), ("dim", "shadow", 0.10),
       ("clean", "shadow", 0.05), ("hand", "mild", 0.05),
       ("overlap", "mild", 0.05),
       ("clean", "registration", 0.05),
       ("tilt", "registration", 0.05))
POINT_TRAY = list(range(24)) + [26, 27]
ALPHAS = (0.1, 0.2, 0.3)
LRS = {1: 0.00012, 2: 0.00008}
ORIG_SAMPLE_POSITION = P.sample_position
HEIGHT_WEIGHTS = {"0": 1.0, "1": 2.6, "2": 3.6, "3": 3.8, "4": 4.4,
                  "5+": 4.4, "tray_occupied": 1.5}
SIGN_LAMBDA = 0.7
EMPTY_LAMBDA = 0.3
VARIANTS = {
    "S0": ("shadow plus height emphasis, no board loss", 0.0),
    "G12": ("geometric-mean board loss lambda_geo 12", 12.0),
    "G36": ("geometric-mean board loss lambda_geo 36", 36.0),
}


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


def sample_position_v14(rng):
    if rng.random() < 0.4:
        return ORIG_SAMPLE_POSITION(rng)
    return balanced_position(rng)


def mixed_train_themes_v14():
    aug = P.make_augmented_themes(P.TRAIN_THEMES, 12, seed=1418181)
    sat = P.make_saturated_themes(12, seed=1428282)
    classic = [P.TRAIN_THEMES[i % len(P.TRAIN_THEMES)] for i in range(18)]
    rng = np.random.default_rng(14100)
    real = [P.REAL_BOARD_THEMES[int(i)] for i in
            rng.integers(0, len(P.REAL_BOARD_THEMES), size=36)]
    hard = [P.HARD_PAIR_THEMES[int(i)] for i in
            rng.integers(0, len(P.HARD_PAIR_THEMES), size=18)]
    targeted = [P.MALTA_OSLO_THEMES[i % len(P.MALTA_OSLO_THEMES)]
                for i in range(9)]
    close_by_family = P.make_close_pair_themes(3, seed=141001)
    close = [t for fam in P.CLOSE_PAIR_FAMILIES
             for t in close_by_family[fam]]
    gibraltar = P.make_gibraltar_themes(9, seed=141002)
    london = P.make_london_themes(9, seed=141003)
    shadow = P.make_shadow_themes(39, seed=141004)
    return (classic + aug + sat + real + hard + targeted + close
            + gibraltar + london + shadow)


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
            "empty_to_occupied": int(((~occ) & (pred != 0)).sum()),
            "occupied_accuracy": float((pred[occ] == lab[occ]).mean()),
            "occupied_to_empty": int((occ & (pred == 0)).sum()),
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
                    strip_factor, lambda_geo):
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
    print(f"  epoch loss {total_loss / max(seen, 1):.4f} lr {lr} "
          f"mean geometric-mean G {mean_p_board:.4f}", flush=True)
    return total_loss / max(seen, 1), mean_p_board


def pooled_eval(params, sets, probs_by_set=None):
    feats = np.concatenate([f for f, _ in sets.values()])
    labels = np.concatenate([l for _, l in sets.values()])
    probs_all = None
    if probs_by_set is not None:
        probs_all = np.concatenate(
            [probs_by_set[k] for k in sets], axis=0)
    return synthetic_point_eval(params, feats, labels, probs_all)


def eval_all(params, test_feats, test_labels, close_sets, targeted_sets):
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
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boards", type=int, default=1100)
    ap.add_argument("--chunk-boards", type=int, default=150)
    ap.add_argument("--test-boards", type=int, default=400)
    ap.add_argument("--close-boards-per-family", type=int, default=40)
    ap.add_argument("--targeted-boards", type=int, default=80)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--seed", type=int, default=14190)
    args = ap.parse_args()
    wall0 = time.time()
    v13 = load_npz(V13_MODEL)
    v13_point = {k: v13["point_" + k] for k in PARAM_KEYS}
    bar_file = load_npz(BAR_MODEL)
    bar_params = {k: bar_file["bar_" + k] for k in PARAM_KEYS}
    frozen_bar_hash = bar_hash(bar_params)
    bar_equal = all(np.array_equal(v13["bar_" + k], bar_params[k])
                    for k in PARAM_KEYS)
    print("F2e2a275 bar head sha256 of arrays", frozen_bar_hash,
          "v13 candidate bar arrays byte-equal to F2e2a275:",
          bar_equal, flush=True)
    assert bar_equal

    # Held-out synthetic first, original sampler, fresh seeds.
    P.sample_position = ORIG_SAMPLE_POSITION
    test_themes = (P.TEST_THEMES * 10 + P.REAL_BOARD_THEMES
                   + P.HARD_PAIR_THEMES + P.MALTA_OSLO_THEMES)
    t0 = time.time()
    test_feats, test_labels, test_counts = P.gen_mix(
        args.test_boards, (("clean", "mild", 0.7), ("train", "mild", 0.3)),
        seed0=1410900, themes=test_themes, variants=("id", "auto_jitter"),
        workers=args.workers, label="v14 synthetic general selection")
    close_themes = P.make_close_pair_themes(9, seed=545003)
    close_sets = {}
    for i, fam in enumerate(P.CLOSE_PAIR_FAMILIES):
        f, l, _ = P.gen_mix(
            args.close_boards_per_family,
            (("clean", "mild", 0.7), ("train", "mild", 0.3)),
            seed0=1411900 + 1000 * i, themes=close_themes[fam],
            variants=("id", "auto_jitter"), workers=args.workers,
            label=f"v14 synthetic close {fam}")
        close_sets[fam] = (f, l)
    targeted_sets = {}
    sha_test_f, sha_test_l, _ = P.gen_mix(
        2 * args.targeted_boards, (("dim", "shadow", 0.5),
                                   ("train", "shadow", 0.3),
                                   ("clean", "shadow", 0.2)),
        seed0=1412900, themes=P.make_shadow_themes(32, seed=545102),
        variants=("id", "auto_jitter"), workers=args.workers,
        label="v14 synthetic shadow selection")
    targeted_sets["shadow"] = (sha_test_f, sha_test_l)
    gib_test_f, gib_test_l, _ = P.gen_mix(
        args.targeted_boards, (("clean", "mild", 0.6),
                               ("train", "mild", 0.4)),
        seed0=1413900, themes=P.make_gibraltar_themes(16, seed=545103),
        variants=("id", "auto_jitter"), workers=args.workers,
        label="v14 synthetic gibraltar selection")
    targeted_sets["gibraltar"] = (gib_test_f, gib_test_l)
    lon_test_f, lon_test_l, _ = P.gen_mix(
        args.targeted_boards, (("tilt", "mild", 0.7),
                               ("tilt", "registration", 0.3)),
        seed0=1414900, themes=P.make_london_themes(16, seed=545104),
        variants=("id", "auto_jitter"), workers=args.workers,
        label="v14 synthetic london selection")
    targeted_sets["london"] = (lon_test_f, lon_test_l)
    base_eval = eval_all(v13_point, test_feats, test_labels,
                         close_sets, targeted_sets)
    info = {"init": "point warm start v13 B1e2a20, bar head F2e2a275 frozen",
            "bar_head_sha256_arrays": frozen_bar_hash,
            "bar_model_file": "iter12-bar/model_bar_F2e2a275.npz",
            "bar_byte_equal_v13_candidate": bool(bar_equal),
            "mix": [list(m) for m in MIX],
            "themes": "classic18 aug12 sat12 real36 hard18 malta_oslo9 "
                      "close18 gibraltar9 london9 shadow39 of 180, close "
                      "seed 141001, gibraltar seed 141002, london seed "
                      "141003, shadow seed 141004",
            "positions": "40% original, 60% height-balanced; tall "
                         "chunk tall-stack sampler",
            "workers": args.workers, "boards": args.boards,
            "chunk_boards": args.chunk_boards,
            "test_boards": args.test_boards,
            "close_boards_per_family": args.close_boards_per_family,
            "targeted_boards": args.targeted_boards,
            "test_render_seconds": time.time() - t0,
            "test_mix_counts": test_counts,
            "test_height_hist": height_hist(test_labels[::2]),
            "synthetic_general": {"v13": base_eval["general"]},
            "synthetic_close_pooled": {"v13": base_eval["close_pooled"]},
            "synthetic_close_by_family": {
                "v13": base_eval["close_by_family"]},
            "synthetic_targeted_pooled": {
                "v13": base_eval["targeted_pooled"]},
            "synthetic_targeted_by_set": {
                "v13": base_eval["targeted_by_set"]},
            "candidates": {}}
    for kind in ("synthetic_general", "synthetic_close_pooled",
                 "synthetic_targeted_pooled"):
        sel = info[kind]["v13"]["auto_jitter"]
        print(f"{kind} v13 jitter pp {100*sel['per_point_raw']:.1f}% occ "
              f"{100*sel['occupied_accuracy']:.1f}% empty "
              f"{100*sel['empty_accuracy']:.1f}% flips "
              f"{sel['sign_flips']} exact "
              f"{sel['raw_board_exact_count']}/{sel['boards']} "
              f"conf-wrong {sel['confident_wrong']}", flush=True)

    # Training chunks: main id+jitter, then jitter-only chunks.
    main_themes = mixed_train_themes_v14()
    assert len(main_themes) == 180, len(main_themes)
    chunks = []
    t0 = time.time()
    P.sample_position = sample_position_v14
    f, l, counts = P.gen_mix(
        args.boards, MIX, seed0=891000, themes=main_themes,
        variants=("id", "auto_jitter"), workers=args.workers,
        label="v14 train main")
    chunks.append(("main", f, l,
                   ["id", "auto_jitter"] * (len(l) // 2), counts))
    f, l, counts = P.gen_mix(
        args.chunk_boards, (("dim", "shadow", 0.5),
                            ("train", "shadow", 0.3),
                            ("clean", "shadow", 0.2)),
        seed0=892000, themes=P.make_shadow_themes(48, seed=141104),
        variants=("auto_jitter",), workers=args.workers,
        label="v14 train shadow")
    chunks.append(("shadow", f, l, ["auto_jitter"] * len(l), counts))
    P.sample_position = tall_position
    f, l, counts = P.gen_mix(
        args.chunk_boards, (("train", "mild", 0.5),
                            ("clean", "mild", 0.3),
                            ("tilt", "mild", 0.2)),
        seed0=893000, themes=main_themes,
        variants=("auto_jitter",), workers=args.workers,
        label="v14 train tall")
    chunks.append(("tall", f, l, ["auto_jitter"] * len(l), counts))
    P.sample_position = sample_position_v14
    targeted_themes = (P.make_gibraltar_themes(24, seed=141102)
                       + P.make_london_themes(24, seed=141103))
    f, l, counts = P.gen_mix(
        args.chunk_boards, (("clean", "mild", 0.5),
                            ("tilt", "mild", 0.5)),
        seed0=894000, themes=targeted_themes,
        variants=("auto_jitter",), workers=args.workers,
        label="v14 train targeted")
    chunks.append(("targeted", f, l, ["auto_jitter"] * len(l), counts))
    P.sample_position = ORIG_SAMPLE_POSITION
    render_s = time.time() - t0
    feats = np.concatenate([c[1] for c in chunks])
    labels = np.concatenate([c[2] for c in chunks])
    variant_tag = np.array([t for c in chunks for t in c[3]])
    is_jitter = variant_tag == "auto_jitter"
    weights = P.class_weights_for(chunks[0][2])
    unique_labels = np.concatenate(
        [chunks[0][2][::2]] + [c[2] for c in chunks[1:]])
    info["train_render_seconds"] = render_s
    info["train_chunks"] = {c[0]: {"rows": int(len(c[2])),
                                   "mix_counts": c[4]} for c in chunks}
    info["train_rows"] = int(len(labels))
    info["train_jitter_rows"] = int(is_jitter.sum())
    info["train_height_hist_unique_boards"] = height_hist(unique_labels)
    info["class_weights"] = [float(v) for v in weights]
    print(f"train render {render_s:.0f}s rows {len(labels)} jitter "
          f"{int(is_jitter.sum())} hist "
          f"{json.dumps(info['train_height_hist_unique_boards'])}",
          flush=True)

    # Teacher-exact replay factors, v13 teacher, synthetic only.
    pt_feats = feats[:, POINT_TRAY]
    pt_labels = labels[:, POINT_TRAY].astype(int)
    n_correct = np.zeros(len(labels), dtype=int)
    for s0 in range(0, len(labels), 256):
        block = pt_feats[s0:s0 + 256][:, :24].reshape(-1, P.FEAT_DIM)
        probs = cnn_forward(v13_point, block)
        pred = (probs.argmax(axis=1) - P.LABEL_OFFSET).reshape(-1, 24)
        n_correct[s0:s0 + 256] = (
            pred == pt_labels[s0:s0 + 256][:, :24]).sum(axis=1)
    replay = np.ones(len(labels), dtype=np.float32)
    replay[is_jitter & (n_correct == 24)] = 6.0
    replay[is_jitter & (n_correct == 23)] = 2.5
    replay[~is_jitter & (n_correct == 24)] = 3.0
    replay[~is_jitter & (n_correct == 23)] = 1.5
    # Strip factor: height weights x replay x tall jitter boost.
    strip_factor = np.ones((len(labels), len(POINT_TRAY)),
                           dtype=np.float32)
    ah = np.abs(pt_labels)
    for h, w in HEIGHT_WEIGHTS.items():
        if h == "5+":
            m = np.zeros_like(ah, dtype=bool)
            m[:, :24] = ah[:, :24] >= 5
        elif h == "tray_occupied":
            m = np.zeros_like(ah, dtype=bool)
            m[:, 24:] = pt_labels[:, 24:] != 0
        else:
            m = np.zeros_like(ah, dtype=bool)
            m[:, :24] = ah[:, :24] == int(h)
        strip_factor[m] = w
    tall_boost = np.ones_like(strip_factor)
    tall_boost[:, :24] = np.where(ah[:, :24] >= 4, 2.0,
                                  np.where(ah[:, :24] == 3, 1.5, 1.0))
    tall_boost[~is_jitter] = 1.0
    strip_factor = strip_factor * replay[:, None] * tall_boost
    info["replay"] = {
        "teacher_exact_rows": int((n_correct == 24).sum()),
        "teacher_near_exact_rows": int((n_correct == 23).sum()),
        "teacher_exact_jitter": int(
            (is_jitter & (n_correct == 24)).sum()),
        "teacher_near_jitter": int(
            (is_jitter & (n_correct == 23)).sum()),
        "teacher_exact_id": int((~is_jitter & (n_correct == 24)).sum()),
        "teacher_near_id": int((~is_jitter & (n_correct == 23)).sum()),
        "rows_total": int(len(labels)),
        "replay_factors": {"jitter_exact": 6.0, "jitter_near": 2.5,
                           "id_exact": 3.0, "id_near": 1.5,
                           "other": 1.0},
        "tall_jitter_boost": {"h>=4": 2.0, "h3": 1.5},
    }
    print("replay", json.dumps(info["replay"]), flush=True)

    def dump_info():
        info["wall_seconds"] = time.time() - wall0
        with open(os.path.join(HERE, "..", "train-v14-info.json"),
                  "w") as fh:
            json.dump(info, fh, indent=1)

    dump_info()
    for name, (desc, lambda_geo) in VARIANTS.items():
        rng = np.random.default_rng(args.seed)
        model = P.CNN(rng)
        for k in PARAM_KEYS:
            model.p[k] = v13_point[k].copy()
        train_rng = np.random.default_rng(args.seed + 1)
        cand = {"description": desc, "lambda_geo": lambda_geo,
                "height_weights": HEIGHT_WEIGHTS,
                "sign_lambda": SIGN_LAMBDA,
                "empty_lambda": EMPTY_LAMBDA,
                "snapshots": {}}
        for epoch in (1, 2):
            lr = LRS[epoch]
            t0 = time.time()
            loss, mean_p = train_one_epoch(
                model, pt_feats, pt_labels, train_rng, lr, weights,
                strip_factor, lambda_geo)
            train_s = time.time() - t0
            for alpha in ALPHAS:
                snap = f"{name}e{epoch}a{int(round(alpha * 100))}"
                params = {k: (alpha * model.p[k]
                              + (1.0 - alpha) * v13_point[k]
                              ).astype(np.float32)
                          for k in PARAM_KEYS}
                path = save_candidate(
                    params, bar_params,
                    f"model_v14_candidate{snap}.npz")
                saved = load_npz(path)
                saved_bar = {k: saved["bar_" + k] for k in PARAM_KEYS}
                assert bar_hash(saved_bar) == frozen_bar_hash, snap
                assert all(np.array_equal(saved_bar[k], bar_params[k])
                           for k in PARAM_KEYS), snap
                ev = eval_all(params, test_feats, test_labels,
                              close_sets, targeted_sets)
                gen = ev["general"]
                close = ev["close_pooled"]
                targeted = ev["targeted_pooled"]
                info["synthetic_general"][snap] = gen
                info["synthetic_close_pooled"][snap] = close
                info["synthetic_close_by_family"][snap] = \
                    ev["close_by_family"]
                info["synthetic_targeted_pooled"][snap] = targeted
                info["synthetic_targeted_by_set"][snap] = \
                    ev["targeted_by_set"]
                cand["snapshots"][snap] = {
                    "epoch": epoch, "lr": lr,
                    "alpha_toward_trained": alpha,
                    "loss": loss, "mean_geometric_mean_g": mean_p,
                    "train_seconds_epoch": train_s,
                    "bar_head_sha256_arrays": bar_hash(saved_bar),
                    "bar_head_byte_equal_F2e2a275": True}
                g = gen["auto_jitter"]
                c = close["auto_jitter"]
                t = targeted["auto_jitter"]
                sh = info["synthetic_targeted_by_set"][snap]["shadow"]["auto_jitter"]
                print(f"{snap} gen jit pp {100*g['per_point_raw']:.1f}% "
                      f"occ {100*g['occupied_accuracy']:.1f}% empty "
                      f"{100*g['empty_accuracy']:.1f}% flips "
                      f"{g['sign_flips']} exact "
                      f"{g['raw_board_exact_count']}/{g['boards']} | "
                      f"close jit pp {100*c['per_point_raw']:.1f}% occ "
                      f"{100*c['occupied_accuracy']:.1f}% exact "
                      f"{c['raw_board_exact_count']}/{c['boards']} | "
                      f"targ jit pp {100*t['per_point_raw']:.1f}% occ "
                      f"{100*t['occupied_accuracy']:.1f}% exact "
                      f"{t['raw_board_exact_count']}/{t['boards']} | "
                      f"shadow jit pp {100*sh['per_point_raw']:.1f}% occ "
                      f"{100*sh['occupied_accuracy']:.1f}% exact "
                      f"{sh['raw_board_exact_count']}/{sh['boards']}",
                      flush=True)
            info["candidates"][name] = cand
            dump_info()
    dump_info()
    print(f"wall {info['wall_seconds']:.0f}s")


if __name__ == "__main__":
    main()
