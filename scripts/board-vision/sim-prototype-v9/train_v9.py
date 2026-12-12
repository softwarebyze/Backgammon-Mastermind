#!/usr/bin/env python3
"""Train v9 point candidates (iteration 9).

Warm start point head from v6 phase A, v8 bar head frozen byte
equal in every saved candidate. Two ablations on identical seeds,
mix, and board count:
  A jitter-only: v6 theme mix exactly.
  B jitter plus themes: v6 mix scaled to 90 percent plus Malta
    red-on-red and Oslo pale grey themes at 10 percent.
Both use variants (id, auto_jitter): the second copy of each board
is warped by a source-balanced empirical auto-corner affine
measured on expanded94 (diagnosis-corners-v9.json), with mild
style registration halved so total jitter matches the measured
distribution. This is deliberately not v7: no broad registration
slice increase (5 percent, below v6 10), hard themes at or below
v6 share, v6 loss weights unchanged (empty 0.8, occupied 2.2,
tall 3.0), bar strips excluded from point training, gentle
learning rate, and weight interpolation toward v6 (alpha 0.5)
snapshots as an occupied-accuracy guardrail. Snapshots after
epoch 1 (lr 0.0005) and epoch 2 (lr 0.0003). Selection is on
held-out synthetic plus expanded94 macro in eval_v9.py, never on
pristine, unseen31, or additions18. No real labels in training.
Frames local only. Mandatory review retained, decline 0.6,
temperature 1.12. No em dashes.
"""
import argparse
import json
import os
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")

import numpy as np

import prototype_v9 as P
from inference_v9 import forward as cnn_forward, PARAM_KEYS

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
V6_MODEL = os.path.join(ROOT, "iter6-train", "model_v6.npz")
V8_MODEL = os.path.join(ROOT, "iter8-train", "model_v8.npz")

MIX = (("train", "mild", 0.45), ("clean", "mild", 0.25),
       ("tilt", "mild", 0.10), ("dim", "mild", 0.05),
       ("hand", "mild", 0.05), ("overlap", "mild", 0.05),
       ("clean", "registration", 0.05))
POINT_TRAY = list(range(24)) + [26, 27]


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


def synthetic_point_eval(point_params, feats, labels):
    """Raw point-strip metrics, split id versus auto_jitter rows."""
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
        tall = np.abs(lab) >= 4
        out[variant] = {
            "boards": int(len(labels[rows])),
            "per_point_raw": float((pred == lab).mean()),
            "empty_accuracy": float((pred[~occ] == 0).mean()),
            "empty_to_occupied": int(((~occ) & (pred != 0)).sum()),
            "occupied_accuracy": float((pred[occ] == lab[occ]).mean()),
            "occupied_to_empty": int((occ & (pred == 0)).sum()),
            "tall_accuracy": float((pred[tall] == lab[tall]).mean()),
            "sign_flips": int((occ & (pred != 0)
                               & ((pred > 0) != (lab > 0))).sum()),
            "mean_p_true": float(
                probs[np.arange(len(lab)), lab + P.LABEL_OFFSET].mean()),
        }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boards", type=int, default=2600)
    ap.add_argument("--test-boards", type=int, default=700)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--seed", type=int, default=9190)
    ap.add_argument("--only", default="", help="A or B")
    args = ap.parse_args()
    wall0 = time.time()
    v6 = load_npz(V6_MODEL)
    v8 = load_npz(V8_MODEL)
    bar_params = {k: v8["bar_" + k] for k in PARAM_KEYS}
    # Guardrail check: v8 point weights are v6 byte-equal.
    for k in PARAM_KEYS:
        assert np.array_equal(v8["point_" + k], v6[k]), k
    print("v8 point weights byte-equal v6, bar head frozen", flush=True)

    # Held-out synthetic selection set first: different seeds,
    # held-out classic themes plus real, hard, Malta/Oslo themes,
    # id and auto_jitter variants. Never trained on.
    test_themes = (P.TEST_THEMES * 10 + P.REAL_BOARD_THEMES
                   + P.HARD_PAIR_THEMES + P.MALTA_OSLO_THEMES)
    t0 = time.time()
    test_feats, test_labels, test_counts = P.gen_mix(
        args.test_boards, (("clean", "mild", 0.7), ("train", "mild", 0.3)),
        seed0=991900, themes=test_themes, variants=("id", "auto_jitter"),
        workers=args.workers, label="v9 synthetic selection")
    test_render_s = time.time() - t0
    info = {"init": "point warm start v6 phase A, bar head v8 frozen",
            "mix": [list(m) for m in MIX],
            "variants": ["id", "auto_jitter"],
            "workers": args.workers, "boards": args.boards,
            "loss": "v6 unchanged empty 0.8 occupied 2.2 tall 3.0, "
                    "bar strips excluded, tray occupied 1.5",
            "test_boards": args.test_boards,
            "test_render_seconds": test_render_s,
            "test_mix_counts": test_counts,
            "synthetic_selection": {
                "v6_v8_point": synthetic_point_eval(
                    v6, test_feats, test_labels)},
            "candidates": {}}
    print("synthetic v6 point", info["synthetic_selection"]["v6_v8_point"],
          flush=True)

    theme_sets = {"A": ("jitter-only, v6 themes",
                        P.mixed_train_themes_v6()),
                  "B": ("jitter plus Malta/Oslo themes 10 percent",
                        P.mixed_train_themes_v9())}
    for name, (desc, themes) in theme_sets.items():
        if args.only and name not in args.only:
            continue
        t0 = time.time()
        feats, labels, counts = P.gen_mix(
            args.boards, MIX, seed0=441000, themes=themes,
            variants=("id", "auto_jitter"), workers=args.workers,
            label=f"v9 candidate {name}")
        render_s = time.time() - t0
        weights = P.class_weights_for(labels)
        print(f"candidate {name} ({desc}): {args.boards} boards x2, "
              f"render {render_s:.0f}s", flush=True)
        rng = np.random.default_rng(args.seed)
        model = P.CNN(rng)
        for k in PARAM_KEYS:
            model.p[k] = v6[k].copy()
        train_rng = np.random.default_rng(args.seed + 1)
        cand_info = {"description": desc, "render_seconds": render_s,
                     "mix_counts": counts,
                     "class_weights": [float(v) for v in weights],
                     "snapshots": {}}
        for epoch, lr in ((1, 0.0005), (2, 0.0003)):
            t0 = time.time()
            model.train_epochs(
                feats[:, POINT_TRAY], labels[:, POINT_TRAY], 1,
                train_rng, lr0=lr, class_weights=weights,
                strip_indices=POINT_TRAY)
            train_s = time.time() - t0
            for alpha in (1.0, 0.5):
                snap = f"{name}e{epoch}" + ("" if alpha == 1.0 else "a50")
                params = {k: (alpha * model.p[k]
                              + (1.0 - alpha) * v6[k]).astype(np.float32)
                          for k in PARAM_KEYS}
                save_candidate(params, bar_params,
                               f"model_v9_candidate{snap}.npz")
                sel = synthetic_point_eval(params, test_feats, test_labels)
                info["synthetic_selection"][snap] = sel
                cand_info["snapshots"][snap] = {
                    "epoch": epoch, "lr": lr, "alpha_toward_trained": alpha,
                    "train_seconds_cumulative_epoch": train_s}
                print(f"candidate {snap} synthetic id pp "
                      f"{100*sel['id']['per_point_raw']:.1f}% occ "
                      f"{100*sel['id']['occupied_accuracy']:.1f}% empty "
                      f"{100*sel['id']['empty_accuracy']:.1f}% | jitter pp "
                      f"{100*sel['auto_jitter']['per_point_raw']:.1f}% occ "
                      f"{100*sel['auto_jitter']['occupied_accuracy']:.1f}% "
                      f"empty {100*sel['auto_jitter']['empty_accuracy']:.1f}%",
                      flush=True)
            info["candidates"][name] = cand_info
            info["wall_seconds"] = time.time() - wall0
            with open(os.path.join(HERE, "train-v9-info.json"), "w") as f:
                json.dump(info, f, indent=1)
        del feats, labels
    info["wall_seconds"] = time.time() - wall0
    with open(os.path.join(HERE, "train-v9-info.json"), "w") as f:
        json.dump(info, f, indent=1)
    print(json.dumps(info["synthetic_selection"], indent=1))
    print(f"wall {info['wall_seconds']:.0f}s")


if __name__ == "__main__":
    main()
