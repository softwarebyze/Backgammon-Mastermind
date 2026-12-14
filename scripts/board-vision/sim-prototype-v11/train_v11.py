#!/usr/bin/env python3
"""Train v11 close color-pair sign-aware candidates (iteration 11).

Warm start point head from adopted v10 (Be2a35), bar head frozen
byte-equal from v10 in every candidate (verified by hash). One
shared synthetic training set, 2000 boards x2 variants (id,
auto_jitter), v10 slice mix and 50 percent original plus 50
percent height-balanced sampler retained. Themes of 180: classic
18, hue-augmented 18, saturated 18, real-board 36, hard pairs 27,
Malta/Oslo 9, close-pair 54 (grey/brown, red-on-red, pale grey,
green/orange both luminance orders with green positive in 65
percent, red/black, mint/grey; small luminance gaps, hue shortcut
broken). Variants on identical data, lr 0.0003 then 0.00018:
C control v10 height-aware loss with empty guardrail; S same plus
auxiliary sign-group loss lambda 0.7 on occupied strips and
empty-group loss lambda 0.3 on empty strips. Snapshots epoch1
alpha 0.35, epoch2 alpha 0.25/0.35/0.5 toward v10. Selection only
on held-out synthetic (general fresh seed plus close-pair families
with disjoint theme seed) plus expanded94 macro/LOSO in
eval_v11.py. Expanded94 partly development-set. Pristine13,
pristine14, unseen31, additions18 never used. No real labels in
training. Mandatory review, decline 0.6, temperature 1.12, single
observation bar DP at evaluation. See PREREGISTRATION-v11.md,
written before candidate training or evaluation. No em dashes.
"""
import argparse
import hashlib
import json
import math
import os
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")

import numpy as np

import prototype_v11 as P
from inference_v11 import forward as cnn_forward, PARAM_KEYS

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
V10_MODEL = os.path.join(ROOT, "iter10-train", "model_v10.npz")
MIX = (("train", "mild", 0.45), ("clean", "mild", 0.25),
       ("tilt", "mild", 0.10), ("dim", "mild", 0.05),
       ("hand", "mild", 0.05), ("overlap", "mild", 0.05),
       ("clean", "registration", 0.05))
POINT_TRAY = list(range(24)) + [26, 27]
SNAPSHOTS = {1: (0.35,), 2: (0.25, 0.35, 0.5)}
ORIG_SAMPLE_POSITION = P.sample_position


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
        # Seed a tall stack on about 40 percent of sides so height
        # 5+ does not vanish from the balanced half.
        if rng.random() < 0.4 and remaining >= 4:
            extra = int(min(remaining, rng.choice([4, 4, 5, 6])))
            heights[0] += extra
            remaining -= extra
        # Distribute increments favoring 1->2 and 2->3, then tall.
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


def sample_position_v11(rng):
    if rng.random() < 0.5:
        return ORIG_SAMPLE_POSITION(rng)
    return balanced_position(rng)


def mixed_train_themes_v11():
    aug = P.make_augmented_themes(P.TRAIN_THEMES, 18, seed=1118181)
    sat = P.make_saturated_themes(18, seed=1128282)
    classic = [P.TRAIN_THEMES[i % len(P.TRAIN_THEMES)] for i in range(18)]
    rng = np.random.default_rng(11100)
    real = [P.REAL_BOARD_THEMES[int(i)] for i in
            rng.integers(0, len(P.REAL_BOARD_THEMES), size=36)]
    hard = [P.HARD_PAIR_THEMES[int(i)] for i in
            rng.integers(0, len(P.HARD_PAIR_THEMES), size=27)]
    targeted = [P.MALTA_OSLO_THEMES[i % len(P.MALTA_OSLO_THEMES)]
                for i in range(9)]
    close_by_family = P.make_close_pair_themes(9, seed=111001)
    close = [t for fam in P.CLOSE_PAIR_FAMILIES
             for t in close_by_family[fam]]
    return classic + aug + sat + real + hard + targeted + close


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


def height_hist(labels):
    h = np.abs(labels[:, :24]).ravel()
    occ = h[h > 0]
    return {"occupied_per_board": float((h > 0).sum() / len(labels)),
            "empty_frac": float((h == 0).mean()),
            "height_counts": {str(k): int((h == k).sum())
                              for k in range(8)},
            "height_share_of_occupied": {
                str(k): float((occ == k).mean()) for k in range(1, 8)}}


def synthetic_point_eval(point_params, feats, labels):
    out = {}
    for variant, rows in (("id", slice(0, None, 2)),
                          ("auto_jitter", slice(1, None, 2))):
        f = feats[rows][:, :24].reshape(-1, P.FEAT_DIM)
        lab = labels[rows][:, :24].reshape(-1).astype(int)
        probs = np.empty((len(f), P.N_CLASSES), dtype=np.float32)
        for s in range(0, len(f), 2048):
            probs[s:s + 2048] = cnn_forward(point_params, f[s:s + 2048])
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
        out[variant] = {
            "boards": int(len(labels[rows])),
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
                    height_weights, sign_lambda=0.0, empty_lambda=0.0):
    """One epoch replicating CNN.train_epochs, height-aware factors."""
    x_all = feats.reshape(-1, P.FEAT_DIM)
    y_all = labels.reshape(-1).astype(np.int64) + P.LABEL_OFFSET
    strip_idx = np.tile(np.asarray(POINT_TRAY), len(labels))
    flat_lab = labels.reshape(-1)
    ah = np.abs(flat_lab)
    factor = np.ones(len(y_all), dtype=np.float32)
    for h, w in height_weights.items():
        if h == "5+":
            m = (strip_idx < 24) & (ah >= 5)
        elif h == "tray_occupied":
            m = (strip_idx >= 26) & (flat_lab != 0)
        else:
            m = (strip_idx < 24) & (ah == int(h))
        factor[m] = w
    order = rng.permutation(len(y_all))
    total_loss, seen = 0.0, 0
    for start in range(0, len(y_all), 512):
        idx = order[start:start + 512]
        y = y_all[idx]
        drop = (rng.random((len(idx), len(model.p["b4"])),
                           dtype=np.float32) > 0.10).astype(np.float32) / 0.9
        probs, cache = cnn_forward(model.p, x_all[idx], return_cache=True,
                                   dropout_mask=drop)
        w = class_weights[y] * factor[idx]
        p_true = probs[np.arange(len(y)), y]
        w = w * np.power(1.0 - p_true, 0.5).astype(np.float32)
        total_loss += float(-np.log(p_true + 1e-9).mean())
        seen += 1
        grad = probs.copy()
        grad -= 0.02 / P.N_CLASSES
        grad[np.arange(len(y)), y] -= 0.98
        if sign_lambda > 0 or empty_lambda > 0:
            # Auxiliary group loss. For an occupied strip, minus log
            # of total mass on the correct sign; gradient wrt logits
            # is p_j minus p_j / S for j in the correct sign group,
            # p_j otherwise, where S is correct-sign mass. This
            # penalizes opposite-sign mass directly. For an empty
            # strip, minus log p(0) as an empty-collapse guardrail.
            lab = flat_lab[idx]
            aux = np.zeros_like(probs)
            pos_mass = probs[:, P.LABEL_OFFSET + 1:].sum(axis=1)
            neg_mass = probs[:, :P.LABEL_OFFSET].sum(axis=1)
            is_pos = lab > 0
            is_neg = lab < 0
            is_empty = lab == 0
            if is_pos.any():
                a = probs[is_pos].copy()
                a[:, P.LABEL_OFFSET + 1:] -= (
                    probs[is_pos][:, P.LABEL_OFFSET + 1:]
                    / np.maximum(pos_mass[is_pos], 1e-6)[:, None])
                aux[is_pos] = sign_lambda * a
            if is_neg.any():
                a = probs[is_neg].copy()
                a[:, :P.LABEL_OFFSET] -= (
                    probs[is_neg][:, :P.LABEL_OFFSET]
                    / np.maximum(neg_mass[is_neg], 1e-6)[:, None])
                aux[is_neg] = sign_lambda * a
            if is_empty.any() and empty_lambda > 0:
                a = probs[is_empty].copy()
                a[:, P.LABEL_OFFSET] -= 1.0
                aux[is_empty] = empty_lambda * a
            # Tray strips keep the plain loss only.
            aux[strip_idx[idx] >= 26] = 0.0
            grad = grad + aux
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
    print(f"  epoch loss {total_loss / max(seen, 1):.4f} lr {lr}",
          flush=True)
    return total_loss / max(seen, 1)


HEIGHT_WEIGHTS = {"0": 1.0, "1": 2.2, "2": 3.0, "3": 3.0, "4": 3.6,
                  "5+": 3.6, "tray_occupied": 1.5}
VARIANTS = {
    "C": ("control, v10 height-aware loss, empty guardrail 1.0",
          HEIGHT_WEIGHTS, 0.0, 0.0),
    "S": ("sign-aware, aux sign lambda 0.7, empty lambda 0.3",
          HEIGHT_WEIGHTS, 0.7, 0.3),
}


def bar_hash(bar_params):
    h = hashlib.sha256()
    for k in PARAM_KEYS:
        h.update(k.encode())
        h.update(np.ascontiguousarray(bar_params[k]).tobytes())
    return h.hexdigest()


def pooled_close_eval(params, close_sets):
    """Pool per-family close-pair synthetic sets (equal boards each)."""
    feats = np.concatenate([f for f, _ in close_sets.values()])
    labels = np.concatenate([l for _, l in close_sets.values()])
    return synthetic_point_eval(params, feats, labels)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boards", type=int, default=2000)
    ap.add_argument("--test-boards", type=int, default=500)
    ap.add_argument("--close-boards-per-family", type=int, default=60)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--seed", type=int, default=11190)
    args = ap.parse_args()
    wall0 = time.time()
    v10 = load_npz(V10_MODEL)
    v10_point = {k: v10["point_" + k] for k in PARAM_KEYS}
    bar_params = {k: v10["bar_" + k] for k in PARAM_KEYS}
    frozen_bar_hash = bar_hash(bar_params)
    print("v10 bar head sha256 of arrays", frozen_bar_hash, flush=True)

    # Held-out synthetic first, original sampler, fresh seeds.
    P.sample_position = ORIG_SAMPLE_POSITION
    test_themes = (P.TEST_THEMES * 10 + P.REAL_BOARD_THEMES
                   + P.HARD_PAIR_THEMES + P.MALTA_OSLO_THEMES)
    t0 = time.time()
    test_feats, test_labels, test_counts = P.gen_mix(
        args.test_boards, (("clean", "mild", 0.7), ("train", "mild", 0.3)),
        seed0=1110900, themes=test_themes, variants=("id", "auto_jitter"),
        workers=args.workers, label="v11 synthetic general selection")
    close_themes = P.make_close_pair_themes(9, seed=222002)
    close_sets = {}
    for i, fam in enumerate(P.CLOSE_PAIR_FAMILIES):
        f, l, _ = P.gen_mix(
            args.close_boards_per_family,
            (("clean", "mild", 0.7), ("train", "mild", 0.3)),
            seed0=1111900 + 1000 * i, themes=close_themes[fam],
            variants=("id", "auto_jitter"), workers=args.workers,
            label=f"v11 synthetic close {fam}")
        close_sets[fam] = (f, l)
    info = {"init": "point warm start v10 Be2a35, bar head v10 frozen",
            "bar_head_sha256_arrays": frozen_bar_hash,
            "mix": [list(m) for m in MIX],
            "themes": "classic18 aug18 sat18 real36 hard27 malta_oslo9 "
                      "close54 of 180, close seed 111001",
            "positions": "50% original, 50% height-balanced",
            "variants_data": ["id", "auto_jitter"],
            "workers": args.workers, "boards": args.boards,
            "test_boards": args.test_boards,
            "close_boards_per_family": args.close_boards_per_family,
            "test_render_seconds": time.time() - t0,
            "test_mix_counts": test_counts,
            "test_height_hist": height_hist(test_labels[::2]),
            "synthetic_general": {
                "v10": synthetic_point_eval(v10_point, test_feats,
                                            test_labels)},
            "synthetic_close_pooled": {
                "v10": pooled_close_eval(v10_point, close_sets)},
            "synthetic_close_by_family": {
                "v10": {fam: synthetic_point_eval(v10_point, f, l)
                        for fam, (f, l) in close_sets.items()}},
            "candidates": {}}
    for kind in ("synthetic_general", "synthetic_close_pooled"):
        sel = info[kind]["v10"]["auto_jitter"]
        print(f"{kind} v10 jitter pp {100*sel['per_point_raw']:.1f}% occ "
              f"{100*sel['occupied_accuracy']:.1f}% empty "
              f"{100*sel['empty_accuracy']:.1f}% flips "
              f"{sel['sign_flips']} to-empty {sel['occupied_to_empty']}",
              flush=True)
    for fam in P.CLOSE_PAIR_FAMILIES:
        sel = info["synthetic_close_by_family"]["v10"][fam]["auto_jitter"]
        print(f"close {fam} v10 jitter occ "
              f"{100*sel['occupied_accuracy']:.1f}% empty "
              f"{100*sel['empty_accuracy']:.1f}% flips {sel['sign_flips']} "
              f"to-empty {sel['occupied_to_empty']} wrong-h "
              f"{sel['wrong_height_same_sign']}", flush=True)

    P.sample_position = sample_position_v11
    t0 = time.time()
    feats, labels, counts = P.gen_mix(
        args.boards, MIX, seed0=661000, themes=mixed_train_themes_v11(),
        variants=("id", "auto_jitter"), workers=args.workers,
        label="v11 train")
    P.sample_position = ORIG_SAMPLE_POSITION
    render_s = time.time() - t0
    weights = P.class_weights_for(labels)
    info["train_render_seconds"] = render_s
    info["train_mix_counts"] = counts
    info["train_height_hist"] = height_hist(labels[::2])
    info["class_weights"] = [float(v) for v in weights]
    print(f"train render {render_s:.0f}s hist "
          f"{json.dumps(info['train_height_hist'])}", flush=True)

    def dump_info():
        info["wall_seconds"] = time.time() - wall0
        with open(os.path.join(HERE, "..", "train-v11-info.json"), "w") as fh:
            json.dump(info, fh, indent=1)

    dump_info()
    for name, (desc, hw, sign_lambda, empty_lambda) in VARIANTS.items():
        rng = np.random.default_rng(args.seed)
        model = P.CNN(rng)
        for k in PARAM_KEYS:
            model.p[k] = v10_point[k].copy()
        train_rng = np.random.default_rng(args.seed + 1)
        cand = {"description": desc, "height_weights": hw,
                "sign_lambda": sign_lambda, "empty_lambda": empty_lambda,
                "snapshots": {}}
        for epoch, lr in ((1, 0.0003), (2, 0.00018)):
            t0 = time.time()
            loss = train_one_epoch(
                model, feats[:, POINT_TRAY], labels[:, POINT_TRAY],
                train_rng, lr, weights, hw,
                sign_lambda=sign_lambda, empty_lambda=empty_lambda)
            train_s = time.time() - t0
            for alpha in SNAPSHOTS[epoch]:
                snap = f"{name}e{epoch}a{int(alpha * 100)}"
                params = {k: (alpha * model.p[k]
                              + (1.0 - alpha) * v10_point[k]).astype(np.float32)
                          for k in PARAM_KEYS}
                path = save_candidate(
                    params, bar_params,
                    f"model_v11_candidate{snap}.npz")
                # Verify bar head byte-equal in the saved file.
                saved = load_npz(path)
                saved_bar = {k: saved["bar_" + k] for k in PARAM_KEYS}
                assert bar_hash(saved_bar) == frozen_bar_hash, snap
                assert all(np.array_equal(saved_bar[k], bar_params[k])
                           for k in PARAM_KEYS), snap
                gen = synthetic_point_eval(params, test_feats, test_labels)
                close = pooled_close_eval(params, close_sets)
                info["synthetic_general"][snap] = gen
                info["synthetic_close_pooled"][snap] = close
                info["synthetic_close_by_family"][snap] = {
                    fam: synthetic_point_eval(params, f, l)
                    for fam, (f, l) in close_sets.items()}
                cand["snapshots"][snap] = {
                    "epoch": epoch, "lr": lr, "alpha_toward_trained": alpha,
                    "loss": loss, "train_seconds_epoch": train_s,
                    "bar_head_sha256_arrays": bar_hash(saved_bar),
                    "bar_head_byte_equal_v10": True}
                g, c = gen["auto_jitter"], close["auto_jitter"]
                print(f"{snap} general jitter pp "
                      f"{100*g['per_point_raw']:.1f}% occ "
                      f"{100*g['occupied_accuracy']:.1f}% empty "
                      f"{100*g['empty_accuracy']:.1f}% flips "
                      f"{g['sign_flips']} | close jitter pp "
                      f"{100*c['per_point_raw']:.1f}% occ "
                      f"{100*c['occupied_accuracy']:.1f}% empty "
                      f"{100*c['empty_accuracy']:.1f}% flips "
                      f"{c['sign_flips']} to-empty "
                      f"{c['occupied_to_empty']}", flush=True)
            info["candidates"][name] = cand
            dump_info()
    dump_info()
    print(f"wall {info['wall_seconds']:.0f}s")


if __name__ == "__main__":
    main()
