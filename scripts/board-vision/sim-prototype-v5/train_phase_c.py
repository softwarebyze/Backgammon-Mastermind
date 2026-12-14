#!/usr/bin/env python3
"""Phase C mild-registration fine-tune for v5.

Broad phase A/B registration randomization (pitch, block offsets, dx,
anisotropy, plus reg_mix extraction offsets compounding) made the
synthetic distribution very hard and v5 manual-corner per-point
accuracy trailed the geometry-only diagnostic. Phase C is a short
curriculum fine-tune at moderate registration error (pitch
0.95..1.02, block plus/minus 3, dx plus/minus 4, dy plus/minus 3,
base inset 0..5, anisotropy 0.92..1.12, reg_mild extraction), warm
started from model_v5.npz (phase B final, saved as
model_v5_phaseB.npz by this script before overwriting anything).
Selection between phase B and phase C on the 77 real frames is a
development-set decision and is flagged as such in RESULTS-v5.md.
No real labels are used for training.
"""

import json
import os
import shutil
import time

import numpy as np

import prototype_v5 as P

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    wall0 = time.time()
    rng = np.random.default_rng(777)
    themes = P.mixed_train_themes()
    mix = (("train", "mild", 0.60), ("clean", "mild", 0.20),
           ("tilt", "mild", 0.10), ("clean", "registration", 0.10))
    feats, labels, counts = P.gen_mix(
        1800, mix, seed0=121000, themes=themes,
        variants=("id", "reg_mild"), workers=3, label="phase C")
    render_s = time.time() - wall0
    model = P.CNN(rng)
    init = os.path.join(HERE, "model_v5.npz")
    shutil.copyfile(init, os.path.join(HERE, "model_v5_phaseB.npz"))
    with np.load(init) as z:
        for k in P.PARAM_KEYS:
            model.p[k] = z[k].astype(np.float32).copy()
    weights = P.class_weights_for(labels)
    t0 = time.time()
    model.train_epochs(feats, labels, 2, rng, lr0=0.0012,
                       class_weights=weights)
    train_s = time.time() - t0
    out = os.path.join(HERE, "model_v5_phaseC.npz")
    np.savez_compressed(out, **{k: model.p[k] for k in P.PARAM_KEYS})
    info = {"phase_c_boards": 1800, "variants": ["id", "reg_mild"],
            "epochs": 2, "lr": 0.0012, "mix_counts": counts,
            "render_seconds": render_s, "train_seconds": train_s,
            "wall_seconds": time.time() - wall0,
            "init": "model_v5.npz (phase B final)"}
    with open(os.path.join(HERE, "phase-c.json"), "w") as f:
        json.dump(info, f, indent=2)
    print(json.dumps(info, indent=1))


if __name__ == "__main__":
    main()
