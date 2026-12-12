#!/usr/bin/env python3
"""Train v10 occupied-accuracy candidates (iteration 10, worker 1).

Warm start point head from adopted v9 (Be1a50), bar head frozen
byte-equal from v9 in every candidate. One shared synthetic
training set so variants are comparable:

- Themes: moderate hard-theme increase, not the v7 jump. Of 180:
  classic 18, hue-augmented 18, saturated 18, real-board 45,
  hard pairs 54 (30 percent, v9 22.8, v7 40), Malta/Oslo 27
  (15 percent, v9 10). Positive is always the lighter set.
- Positions: 50 percent original sample_position, 50 percent
  height-balanced sampler. Renderer diagnosis: original sampler
  makes height 1 about 50 percent of occupied points and height
  2/3 only about 21/11 percent, while heights 2 and 3 are where
  exact-count errors concentrate. Balanced half targets more
  height 2/3 and keeps tall stacks, 15 checkers per side, and a
  similar occupied-points-per-board count so empty points do not
  vanish from training.
- Slices/variants: v9 mix exactly, variants (id, auto_jitter)
  with measured auto-corner affine jitter.
- Variants, same data, same order seed, lr 0.0004 epoch 1 and
  0.00025 epoch 2:
  A: v9 loss weights (empty 0.8, occupied 2.2, tall 3.0).
  B: height-aware loss with empty guardrail (empty 1.0, h1 2.2,
     h2 3.0, h3 3.0, h4+ 3.6, tray occupied 1.5).
  Snapshots each epoch at alpha 0.35/0.5/0.75/1.0 interpolated
  toward v9 point weights (alpha schedule search; v9 itself was
  alpha 0.5 toward v6, and full-alpha v9 candidates lost exact
  count, so interpolation is the occupied/empty guardrail).
- Architecture unchanged (strip-context change would break warm
  start and inference compatibility; not attempted).
- Selection: held-out synthetic (new seed, original position
  sampler, held-out classic plus real/hard/Malta-Oslo themes)
  plus expanded94 macro/LOSO in eval_v10.py. Expanded94 is
  partly development-set. Pristine14/unseen31/additions18 are
  never used. No real labels in training. Mandatory review,
  decline 0.6, temperature 1.12. No em dashes.
"""
import argparse
import json
import math
import os
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")

import numpy as np

import prototype_v10 as P
from inference_v10 import forward as cnn_forward, PARAM_KEYS

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
V9_MODEL = os.path.join(ROOT, "iter9-train", "model_v9.npz")
MIX = (("train", "mild", 0.45), ("clean", "mild", 0.25),
       ("tilt", "mild", 0.10), ("dim", "mild", 0.05),
       ("hand", "mild", 0.05), ("overlap", "mild", 0.05),
       ("clean", "registration", 0.05))
POINT_TRAY = list(range(24)) + [26, 27]
ALPHAS = (0.35, 0.5, 0.75, 1.0)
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


def sample_position_v10(rng):
    if rng.random() < 0.5:
        return ORIG_SAMPLE_POSITION(rng)
    return balanced_position(rng)


def mixed_train_themes_v10():
    aug = P.make_augmented_themes(P.TRAIN_THEMES, 18, seed=1018181)
    sat = P.make_saturated_themes(18, seed=1028282)
    classic = [P.TRAIN_THEMES[i % len(P.TRAIN_THEMES)] for i in range(18)]
    rng = np.random.default_rng(10100)
    real = [P.REAL_BOARD_THEMES[int(i)] for i in
            rng.integers(0, len(P.REAL_BOARD_THEMES), size=45)]
    hard = [P.HARD_PAIR_THEMES[int(i)] for i in
            rng.integers(0, len(P.HARD_PAIR_THEMES), size=54)]
    targeted = [P.MALTA_OSLO_THEMES[i % len(P.MALTA_OSLO_THEMES)]
                for i in range(27)]
    return classic + aug + sat + real + hard + targeted


def load_npz(path):
    with np.load(path) as z:
        return {k: z[k].astype(np.float32) for k in z.files}


def save_candidate(point_params, bar_params, name):
    path = os.path.join(HERE, name)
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
            "mean_p_true": float(
                probs[np.arange(len(lab)), lab + P.LABEL_OFFSET].mean()),
        }
    return out


def train_one_epoch(model, feats, labels, rng, lr, class_weights,
                    height_weights):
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


VARIANTS = {
    "A": ("v9 loss weights",
          {"0": 0.8, "1": 2.2, "2": 2.2, "3": 2.2, "4": 3.0,
           "5+": 3.0, "tray_occupied": 1.5}),
    "B": ("height-aware loss, empty guardrail 1.0",
          {"0": 1.0, "1": 2.2, "2": 3.0, "3": 3.0, "4": 3.6,
           "5+": 3.6, "tray_occupied": 1.5}),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boards", type=int, default=3000)
    ap.add_argument("--test-boards", type=int, default=700)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--seed", type=int, default=10190)
    args = ap.parse_args()
    wall0 = time.time()
    v9 = load_npz(V9_MODEL)
    v9_point = {k: v9["point_" + k] for k in PARAM_KEYS}
    bar_params = {k: v9["bar_" + k] for k in PARAM_KEYS}

    # Held-out synthetic first, original sampler, new seed.
    P.sample_position = ORIG_SAMPLE_POSITION
    test_themes = (P.TEST_THEMES * 10 + P.REAL_BOARD_THEMES
                   + P.HARD_PAIR_THEMES + P.MALTA_OSLO_THEMES)
    t0 = time.time()
    test_feats, test_labels, test_counts = P.gen_mix(
        args.test_boards, (("clean", "mild", 0.7), ("train", "mild", 0.3)),
        seed0=1010900, themes=test_themes, variants=("id", "auto_jitter"),
        workers=args.workers, label="v10 synthetic selection")
    info = {"init": "point warm start v9 Be1a50, bar head v9/v8 frozen",
            "mix": [list(m) for m in MIX],
            "themes": "classic18 aug18 sat18 real45 hard54 malta_oslo27 of 180",
            "positions": "50% original, 50% height-balanced",
            "variants_data": ["id", "auto_jitter"],
            "workers": args.workers, "boards": args.boards,
            "test_boards": args.test_boards,
            "test_render_seconds": time.time() - t0,
            "test_mix_counts": test_counts,
            "test_height_hist": height_hist(test_labels[::2]),
            "synthetic_selection": {
                "v9": synthetic_point_eval(v9_point, test_feats, test_labels)},
            "candidates": {}}
    print("synthetic v9", json.dumps(info["synthetic_selection"]["v9"]),
          flush=True)

    P.sample_position = sample_position_v10
    t0 = time.time()
    feats, labels, counts = P.gen_mix(
        args.boards, MIX, seed0=551000, themes=mixed_train_themes_v10(),
        variants=("id", "auto_jitter"), workers=args.workers,
        label="v10 train")
    P.sample_position = ORIG_SAMPLE_POSITION
    render_s = time.time() - t0
    weights = P.class_weights_for(labels)
    info["train_render_seconds"] = render_s
    info["train_mix_counts"] = counts
    info["train_height_hist"] = height_hist(labels[::2])
    info["class_weights"] = [float(v) for v in weights]
    print(f"train render {render_s:.0f}s hist "
          f"{json.dumps(info['train_height_hist'])}", flush=True)

    for name, (desc, hw) in VARIANTS.items():
        rng = np.random.default_rng(args.seed)
        model = P.CNN(rng)
        for k in PARAM_KEYS:
            model.p[k] = v9_point[k].copy()
        train_rng = np.random.default_rng(args.seed + 1)
        cand = {"description": desc, "height_weights": hw, "snapshots": {}}
        for epoch, lr in ((1, 0.0004), (2, 0.00025)):
            t0 = time.time()
            loss = train_one_epoch(
                model, feats[:, POINT_TRAY], labels[:, POINT_TRAY],
                train_rng, lr, weights, hw)
            train_s = time.time() - t0
            for alpha in ALPHAS:
                snap = f"{name}e{epoch}a{int(alpha * 100)}"
                params = {k: (alpha * model.p[k]
                              + (1.0 - alpha) * v9_point[k]).astype(np.float32)
                          for k in PARAM_KEYS}
                save_candidate(params, bar_params,
                               f"model_v10_candidate{snap}.npz")
                sel = synthetic_point_eval(params, test_feats, test_labels)
                info["synthetic_selection"][snap] = sel
                cand["snapshots"][snap] = {
                    "epoch": epoch, "lr": lr, "alpha_toward_trained": alpha,
                    "loss": loss, "train_seconds_epoch": train_s}
                print(f"{snap} synth id pp "
                      f"{100*sel['id']['per_point_raw']:.1f}% occ "
                      f"{100*sel['id']['occupied_accuracy']:.1f}% empty "
                      f"{100*sel['id']['empty_accuracy']:.1f}% | jitter pp "
                      f"{100*sel['auto_jitter']['per_point_raw']:.1f}% occ "
                      f"{100*sel['auto_jitter']['occupied_accuracy']:.1f}% "
                      f"empty {100*sel['auto_jitter']['empty_accuracy']:.1f}%",
                      flush=True)
            info["candidates"][name] = cand
            info["wall_seconds"] = time.time() - wall0
            with open(os.path.join(HERE, "train-v10-info.json"), "w") as f:
                json.dump(info, f, indent=1)
    info["wall_seconds"] = time.time() - wall0
    with open(os.path.join(HERE, "train-v10-info.json"), "w") as f:
        json.dump(info, f, indent=1)
    print(f"wall {info['wall_seconds']:.0f}s")


if __name__ == "__main__":
    main()
