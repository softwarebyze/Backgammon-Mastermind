#!/usr/bin/env python3
"""Train v6 (iteration 6, worker A).

Partial warm start from v5 model_v5.npz (phase C): cw1, cb1, cb2, cw3,
cb3, w4, b4, w5, b5 copy exactly; cw2 grows 120 to 240 rows for zoned
pooling, center-zone blocks copy v5 max/mean blocks, neighbor-zone
blocks start at zero. Mild registration only (phase C level: style
mode mild plus reg_mild extraction), with a 10 percent broad
registration slice retained from the phase C recipe. More boards and
epochs than v5: phase A 4200 boards x2 variants, 2 epochs; phase B
fresh 2400 boards x2 variants, 2 epochs (6600 boards and 26400
variant-epochs total, versus v5 5700 boards and 24000). Sized from measured
render and train throughput on the shared VM so the run fits the
45 to 60 minute box alongside parallel workers. V5 total was 5700 boards in
three 2-epoch phases. No real labeled frames are used for training.
Downloaded frames are local evaluation data only, never committed.
Mandatory review retained, decline threshold at least 0.6.
"""
import argparse
import json
import os
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")

import numpy as np

import prototype_v6 as P

HERE = os.path.dirname(os.path.abspath(__file__))
V5_MODEL = os.path.join(HERE, "..", "..", "sim-prototype-v5", "model_v5.npz")

MIX = (("train", "mild", 0.45), ("clean", "mild", 0.20),
       ("tilt", "mild", 0.10), ("dim", "mild", 0.05),
       ("hand", "mild", 0.05), ("overlap", "mild", 0.05),
       ("clean", "registration", 0.10))


def partial_warm_start(model, path):
    with np.load(path) as z:
        v5 = {k: z[k].astype(np.float32) for k in z.files}
    for k in ("cw1", "cb1", "cb2", "cw3", "cb3", "w4", "b4", "w5", "b5"):
        assert model.p[k].shape == v5[k].shape, (k, model.p[k].shape)
        model.p[k] = v5[k].copy()
    # cw2 layout: rows grouped by height offset k=0..2, then pooled
    # channels. V5 pooled channels: [max(20), mean(20)]. V6 pooled
    # channels: [max_left, max_center, mean_center, max_right], each
    # 20. Center blocks copy v5, neighbor blocks stay zero so the
    # initial function is the center-zone-only approximation of v5.
    cw2 = np.zeros((240, 28), dtype=np.float32)
    for k in range(3):
        cw2[k * 80 + 20:k * 80 + 40] = v5["cw2"][k * 40:k * 40 + 20]
        cw2[k * 80 + 40:k * 80 + 60] = v5["cw2"][k * 40 + 20:k * 40 + 40]
    model.p["cw2"] = cw2
    return "partial warm start from v5 phase C; cw2 center copy, neighbors zero"


def save(model, name):
    path = os.path.join(HERE, name)
    np.savez_compressed(path, **{k: model.p[k] for k in P.PARAM_KEYS})
    print(f"saved {path} {os.path.getsize(path)} bytes", flush=True)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boards-a", type=int, default=4200)
    ap.add_argument("--epochs-a", type=int, default=2)
    ap.add_argument("--lr-a", type=float, default=0.0016)
    ap.add_argument("--boards-b", type=int, default=2400)
    ap.add_argument("--epochs-b", type=int, default=2)
    ap.add_argument("--lr-b", type=float, default=0.0009)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--seed", type=int, default=6160)
    args = ap.parse_args()
    wall0 = time.time()
    rng = np.random.default_rng(args.seed)
    themes = P.mixed_train_themes_v6()
    model = P.CNN(rng)
    init_note = partial_warm_start(model, V5_MODEL)
    print(init_note, flush=True)
    info = {"init": init_note, "mix": [list(m) for m in MIX],
            "variants": ["id", "reg_mild"], "workers": args.workers,
            "themes": "classic 15, aug 15, saturated 15, real 30, hard 25 percent",
            "loss": "occupied x2.2, height>=4 x3.0, empty points x0.8, "
                    "bar nonzero x5.0, focal-ish (1-p_true)^0.5 detached, "
                    "class weights sqrt inverse freq clipped 0.3..5",
            "phases": {}}
    for phase, boards, epochs, lr, seed0 in (
            ("A", args.boards_a, args.epochs_a, args.lr_a, 201000),
            ("B", args.boards_b, args.epochs_b, args.lr_b, 211000)):
        t0 = time.time()
        feats, labels, counts = P.gen_mix(
            boards, MIX, seed0=seed0, themes=themes,
            variants=("id", "reg_mild"), workers=args.workers,
            label=f"v6 phase {phase}")
        render_s = time.time() - t0
        weights = P.class_weights_for(labels)
        print(f"phase {phase}: {boards} boards x2 variants, render "
              f"{render_s:.0f}s, training {epochs} epochs lr {lr}",
              flush=True)
        t0 = time.time()
        model.train_epochs(feats, labels, epochs, rng, lr0=lr,
                           class_weights=weights)
        train_s = time.time() - t0
        del feats, labels
        save(model, f"model_v6_phase{phase}.npz")
        info["phases"][phase] = {
            "boards": boards, "variants_per_board": 2, "epochs": epochs,
            "lr": lr, "mix_counts": counts, "render_seconds": render_s,
            "train_seconds": train_s,
            "class_weights": [float(v) for v in weights]}
        info["wall_seconds"] = time.time() - wall0
        with open(os.path.join(HERE, "train-v6-info.json"), "w") as f:
            json.dump(info, f, indent=1)
        print(f"phase {phase} done render {render_s:.0f}s train "
              f"{train_s:.0f}s wall {info['wall_seconds']:.0f}s", flush=True)
    save(model, "model_v6.npz")
    info["model_params"] = int(sum(v.size for v in model.p.values()))
    info["wall_seconds"] = time.time() - wall0
    with open(os.path.join(HERE, "train-v6-info.json"), "w") as f:
        json.dump(info, f, indent=1)
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
