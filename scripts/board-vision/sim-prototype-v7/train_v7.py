#!/usr/bin/env python3
"""Train v7 candidates (iteration 7, worker A).

Architecture unchanged from v6, so full warm start from v6 phase A
(iter6-train/model_v6.npz). One shared rendered dataset, two loss
balance candidates trained from the same warm start with the same
shuffle and dropout seed, so the only difference is loss weights:
  A mild rebalance:   empty 1.2, occupied 1.8, tall 2.5
  B strong empty:     empty 1.7, occupied 1.5, tall 2.2
Both: nonzero bar 7.0, empty bar 1.2 or 1.5, tray occupied 1.5,
focal-ish detached weighting and sqrt inverse-frequency class weights
as in v6. V6 was empty 0.8, occupied 2.2, tall 3.0, nonzero bar 5.0;
empty accuracy fell 94.9 to 90.4 percent on expanded93 auto while
occupied rose, and Ow_-WNcpLKo auto empty accuracy collapsed to
63.4 percent (diagnosis-v6.md). Hard color-pair themes raised 25 to
40 percent (red versus black occupied still 26.6 percent), bar
sampling weights doubled (nonzero bar 2/19), broad registration
slice raised 10 to 20 percent for auto-corner robustness. Selection
between A and B on orig77 only, development-set, flagged as such.
No real labels used in training. Frames local only, never committed.
Mandatory review retained, decline 0.6, temperature 1.12 unchanged.
"""
import argparse
import json
import os
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")

import numpy as np

import prototype_v7 as P

HERE = os.path.dirname(os.path.abspath(__file__))
V6_MODEL = os.path.join(HERE, "..", "..", "iter6-train", "model_v6.npz")

MIX = (("train", "mild", 0.40), ("clean", "mild", 0.15),
       ("tilt", "mild", 0.10), ("dim", "mild", 0.05),
       ("hand", "mild", 0.05), ("overlap", "mild", 0.05),
       ("clean", "registration", 0.20))

CANDIDATES = {
    "A": {"empty": 1.2, "occupied": 1.8, "tall": 2.5,
          "bar_nonzero": 7.0, "bar_empty": 1.2, "tray_occupied": 1.5},
    "B": {"empty": 1.7, "occupied": 1.5, "tall": 2.2,
          "bar_nonzero": 7.0, "bar_empty": 1.5, "tray_occupied": 1.5},
    # C added after A and B both overcorrected empty accuracy at the
    # cost of occupied accuracy on orig77 (development-set): gentler
    # loss closer to v6, run with 1 epoch at lr 0.0006.
    "C": {"empty": 1.0, "occupied": 2.0, "tall": 2.8,
          "bar_nonzero": 6.0, "bar_empty": 1.0, "tray_occupied": 1.5},
}


def warm_start(model, path):
    with np.load(path) as z:
        v6 = {k: z[k].astype(np.float32) for k in z.files}
    for k in P.PARAM_KEYS:
        assert model.p[k].shape == v6[k].shape, (k, model.p[k].shape)
        model.p[k] = v6[k].copy()
    return "full warm start from v6 phase A, architecture unchanged"


def save(model, name):
    path = os.path.join(HERE, name)
    np.savez_compressed(path, **{k: model.p[k] for k in P.PARAM_KEYS})
    print(f"saved {path} {os.path.getsize(path)} bytes", flush=True)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boards", type=int, default=3200)
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--lr", type=float, default=0.00085)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--seed", type=int, default=7170)
    ap.add_argument("--only", default="", help="candidate letters, e.g. C")
    args = ap.parse_args()
    wall0 = time.time()
    themes = P.mixed_train_themes_v7()
    t0 = time.time()
    feats, labels, counts = P.gen_mix(
        args.boards, MIX, seed0=221000, themes=themes,
        variants=("id", "reg_mild"), workers=args.workers,
        label="v7 shared")
    render_s = time.time() - t0
    weights = P.class_weights_for(labels)
    bar_lab = labels[:, 24:26].reshape(-1)
    info = {"init": "full warm start from v6 phase A",
            "mix": [list(m) for m in MIX],
            "variants": ["id", "reg_mild"], "workers": args.workers,
            "themes": "classic 10, aug 10, saturated 10, real 30, "
                      "hard 40 percent",
            "boards": args.boards, "epochs": args.epochs, "lr": args.lr,
            "render_seconds": render_s, "mix_counts": counts,
            "class_weights": [float(v) for v in weights],
            "bar_strip_nonzero_frac": float((bar_lab != 0).mean()),
            "candidates": {}}
    print(f"rendered {args.boards} boards x2 variants in "
          f"{render_s:.0f}s, bar nonzero frac "
          f"{info['bar_strip_nonzero_frac']:.3f}", flush=True)
    cands = {k: v for k, v in CANDIDATES.items()
             if not args.only or k in args.only}
    for name, lw in cands.items():
        rng = np.random.default_rng(args.seed)
        model = P.CNN(rng)
        print(warm_start(model, V6_MODEL), flush=True)
        train_rng = np.random.default_rng(args.seed + 1)
        t0 = time.time()
        model.train_epochs(feats, labels, args.epochs, train_rng,
                           lr0=args.lr, class_weights=weights,
                           loss_weights=lw)
        train_s = time.time() - t0
        save(model, f"model_v7_candidate{name}.npz")
        info["candidates"][name] = {"loss_weights": lw,
                                    "train_seconds": train_s}
        info["wall_seconds"] = time.time() - wall0
        info_name = ("train-v7-info.json" if not args.only else
                     f"train-v7-info-{args.only}.json")
        with open(os.path.join(HERE, info_name), "w") as f:
            json.dump(info, f, indent=1)
        print(f"candidate {name} done train {train_s:.0f}s wall "
              f"{info['wall_seconds']:.0f}s", flush=True)
    info["model_params"] = int(sum(v.size for v in model.p.values()))
    info["wall_seconds"] = time.time() - wall0
    info_name = ("train-v7-info.json" if not args.only else
                     f"train-v7-info-{args.only}.json")
    with open(os.path.join(HERE, info_name), "w") as f:
        json.dump(info, f, indent=1)
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
