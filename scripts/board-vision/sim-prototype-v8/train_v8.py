#!/usr/bin/env python3
"""Train v8 dedicated bar head candidates (iteration 8, worker A).

Point and tray weights stay v6 phase A exactly. The bar head is a
copy of the same CNN, warm started from v6, trained only on
synthetic central bar crops with one signed label per crop
(positive count light set, negative count dark set, zero empty).
Boards with both sides on the bar are skipped for bar training
(no such labeled real frame; the signed label cannot represent
both). Each board contributes the crop and its vertical flip.
Renderer bar placement is centered near y 135 with jitter, spine
10..24 px, neighbor columns masked in the crop. Bar sampling
reverts to v6 weights; no v7 empty/occupied rebalance is applied
to points because points are frozen. Themes are the v6 mix scaled
to 90 percent plus 10 percent generic targeted themes. Selection
is on a held-out synthetic set plus expanded93 per-source macro
(development-set, LOSO style), never on pristine, new, or unseen
sources. No real labels used in training. Frames local only.
Mandatory review retained, decline 0.6, temperature 1.12.
"""
import argparse
import json
import os
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")

import numpy as np

import prototype_v8 as P

HERE = os.path.dirname(os.path.abspath(__file__))
V6_MODEL = os.path.join(HERE, "..", "..", "iter6-train", "model_v6.npz")

MIX = (("train", "mild", 0.45), ("clean", "mild", 0.20),
       ("tilt", "mild", 0.10), ("dim", "mild", 0.05),
       ("hand", "mild", 0.05), ("overlap", "mild", 0.05),
       ("clean", "registration", 0.10))

CANDIDATES = {
    # A gentle: 2 epochs, moderate nonzero weight.
    "A": {"epochs": 2, "lr": 0.0008,
          "loss": {"bar_nonzero": 2.0, "bar_empty": 1.0}},
    # B stronger nonzero push, 1 epoch at lower lr.
    "B": {"epochs": 1, "lr": 0.0006,
          "loss": {"bar_nonzero": 3.5, "bar_empty": 1.2}},
    # C longest, gentle loss, checks undertraining.
    "C": {"epochs": 4, "lr": 0.0008,
          "loss": {"bar_nonzero": 2.0, "bar_empty": 1.0}},
    # D and E added after synthetic selection improved monotonically
    # with epochs (A 2 epochs to C 4 epochs) on held-out synthetic.
    "D": {"epochs": 8, "lr": 0.0008,
          "loss": {"bar_nonzero": 2.0, "bar_empty": 1.0}},
    "E": {"epochs": 6, "lr": 0.0012,
          "loss": {"bar_nonzero": 2.0, "bar_empty": 1.0}},
    # F: same config as E, retrained after removing cream versus
    # black targeted themes. Danish is a sign bug, so no Danish
    # appearance theme belongs in training.
    "F": {"epochs": 6, "lr": 0.0012,
          "loss": {"bar_nonzero": 2.0, "bar_empty": 1.0}},
}


def bar_examples(feats, labels):
    """(N,28,F) board feats -> bar crop examples with signed labels.

    Skips boards with both sides on the bar. Returns feats
    (M,1,F), labels (M,1), and skip count.
    """
    pos = labels[:, 24].astype(int)
    neg = labels[:, 25].astype(int)
    keep = ~((pos > 0) & (neg < 0))
    signed = np.where(pos > 0, pos, neg)
    crops = np.concatenate([feats[keep, 24], feats[keep, 25]], axis=0)
    labs = np.concatenate([signed[keep], signed[keep]], axis=0)
    return (crops[:, None, :], labs[:, None].astype(np.int8),
            int((~keep).sum()))


def class_weights_signed(labels):
    flat = labels.reshape(-1).astype(np.int64) + P.LABEL_OFFSET
    freq = np.bincount(flat, minlength=P.N_CLASSES).astype(np.float64)
    weights = 1.0 / np.sqrt(np.maximum(freq, 1))
    weights = (weights / weights.mean()).astype(np.float32)
    return np.clip(weights, 0.3, 3.0), freq


def warm_start(model, path):
    with np.load(path) as z:
        v6 = {k: z[k].astype(np.float32) for k in z.files}
    for k in P.PARAM_KEYS:
        assert model.p[k].shape == v6[k].shape
        model.p[k] = v6[k].copy()
    return v6


def save_candidate(bar_model, point_params, name):
    path = os.path.join(HERE, name)
    out = {}
    for k in P.PARAM_KEYS:
        out["point_" + k] = point_params[k]
        out["bar_" + k] = bar_model.p[k]
    np.savez_compressed(path, **out)
    print(f"saved {path} {os.path.getsize(path)} bytes", flush=True)
    return path


def synthetic_bar_eval(bar_params, feats, labels):
    """Signed bar argmax accuracy on held-out synthetic boards.

    Averages crop and flip probabilities, as inference does.
    """
    keep = ~((labels[:, 24] > 0) & (labels[:, 25] < 0))
    feats, labels = feats[keep], labels[keep]
    signed = np.where(labels[:, 24] > 0, labels[:, 24],
                      labels[:, 25]).astype(int)
    from inference_v8 import forward, apply_temperature
    probs = np.zeros((len(feats), P.N_CLASSES), dtype=np.float64)
    for strip in (24, 25):
        x = feats[:, strip]
        for s in range(0, len(x), 1024):
            probs[s:s + 1024] += apply_temperature(
                forward(bar_params, x[s:s + 1024]))
    probs /= 2.0
    pred = probs.argmax(axis=1) - P.LABEL_OFFSET
    nz = signed != 0
    return {
        "boards": int(len(feats)),
        "signed_accuracy": float((pred == signed).mean()),
        "nonzero_n": int(nz.sum()),
        "nonzero_correct": int((nz & (pred == signed)).sum()),
        "nonzero_accuracy": float((pred[nz] == signed[nz]).mean()),
        "nonzero_to_empty": int((nz & (pred == 0)).sum()),
        "empty_n": int((~nz).sum()),
        "empty_accuracy": float((pred[~nz] == 0).mean()),
        "empty_to_occupied": int(((~nz) & (pred != 0)).sum()),
        "mean_p_true_nonzero": float(
            probs[nz, signed[nz] + P.LABEL_OFFSET].mean()),
        "mean_p_empty_on_empty": float(probs[~nz, P.LABEL_OFFSET].mean()),
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boards", type=int, default=3200)
    ap.add_argument("--test-boards", type=int, default=800)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--seed", type=int, default=8180)
    ap.add_argument("--only", default="")
    args = ap.parse_args()
    wall0 = time.time()
    themes = P.mixed_train_themes_v8()
    t0 = time.time()
    feats, labels, counts = P.gen_mix(
        args.boards, MIX, seed0=331000, themes=themes,
        variants=("id", "reg_mild"), workers=args.workers,
        label="v8 bar train")
    render_s = time.time() - t0
    bar_feats, bar_labels, skipped = bar_examples(feats, labels)
    weights, freq = class_weights_signed(bar_labels)
    signed = bar_labels.reshape(-1)
    print(f"rendered {args.boards} boards x2 in {render_s:.0f}s; "
          f"bar examples {len(bar_feats)} skipped both-bar {skipped} "
          f"nonzero frac {(signed != 0).mean():.3f}", flush=True)
    # Held-out synthetic selection set: different seeds, held-out
    # classic themes plus real and hard themes, clean/mild and
    # registration halves. Never used in training.
    test_themes = (P.TEST_THEMES * 10 + P.REAL_BOARD_THEMES
                   + P.HARD_PAIR_THEMES + P.TARGETED_THEMES)
    t0 = time.time()
    test_feats, test_labels, test_counts = P.gen_mix(
        args.test_boards,
        (("clean", "mild", 0.6), ("clean", "registration", 0.4)),
        seed0=991000, themes=test_themes, variants=("id",),
        workers=args.workers, label="v8 synthetic selection")
    test_render_s = time.time() - t0
    rng0 = np.random.default_rng(args.seed)
    probe = P.CNN(rng0)
    point_params = warm_start(probe, V6_MODEL)
    info = {"init": "bar head warm start v6 phase A, points frozen v6",
            "mix": [list(m) for m in MIX],
            "variants": ["id", "reg_mild"], "workers": args.workers,
            "themes": "v6 mix scaled 90 percent plus targeted 10",
            "boards": args.boards, "render_seconds": render_s,
            "mix_counts": counts,
            "bar_examples": int(len(bar_feats)),
            "skipped_both_bar_boards": skipped,
            "bar_nonzero_frac": float((signed != 0).mean()),
            "class_weights": [float(v) for v in weights],
            "signed_label_freq": [int(v) for v in freq],
            "test_boards": args.test_boards,
            "test_render_seconds": test_render_s,
            "test_mix_counts": test_counts,
            "synthetic_selection": {
                "mask_only_v6_weights": synthetic_bar_eval(
                    point_params, test_feats, test_labels)},
            "candidates": {}}
    print("synthetic mask-only", info["synthetic_selection"]
          ["mask_only_v6_weights"], flush=True)
    cands = {k: v for k, v in CANDIDATES.items()
             if not args.only or k in args.only}
    for name, cfg in cands.items():
        rng = np.random.default_rng(args.seed)
        model = P.CNN(rng)
        warm_start(model, V6_MODEL)
        train_rng = np.random.default_rng(args.seed + 1)
        t0 = time.time()
        model.train_epochs(bar_feats, bar_labels, cfg["epochs"],
                           train_rng, lr0=cfg["lr"],
                           class_weights=weights,
                           loss_weights=cfg["loss"],
                           strip_indices=[24])
        train_s = time.time() - t0
        save_candidate(model, point_params,
                       f"model_v8_candidate{name}.npz")
        sel = synthetic_bar_eval(model.p, test_feats, test_labels)
        info["synthetic_selection"][f"candidate{name}"] = sel
        info["candidates"][name] = {"config": cfg,
                                    "train_seconds": train_s}
        info["wall_seconds"] = time.time() - wall0
        with open(os.path.join(HERE, "train-v8-info.json" if not args.only else f"train-v8-info-{args.only}.json"), "w") as f:
            json.dump(info, f, indent=1)
        print(f"candidate {name} train {train_s:.0f}s synthetic {sel}",
              flush=True)
    info["wall_seconds"] = time.time() - wall0
    with open(os.path.join(HERE, "train-v8-info.json" if not args.only else f"train-v8-info-{args.only}.json"), "w") as f:
        json.dump(info, f, indent=1)
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
