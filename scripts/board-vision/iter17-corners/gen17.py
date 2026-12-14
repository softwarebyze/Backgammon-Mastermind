#!/usr/bin/env python3
"""Generate iter17 rectified verifier datasets.

Fresh seed bases: train 4300000, dev 4400000, heldout 4700000,
never used in iter15 or iter16. Scenes rendered native with
sim16, proposer quad from iter16 model, rectified 120x96.
Train positives also get one small-jitter label-1 crop and one
large-perturbation label-0 crop. Pool 2 workers, torch 2 threads.
No em dashes.
"""
import argparse
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sim16  # noqa: E402
from common17 import load_proposer, predict_native, rectify, geom_features  # noqa: E402
from model16 import corner_err  # noqa: E402

VARIANTS = list(sim16.TARGET + sim16.CONTROL + sim16.HARM)
SPECS = {
    "train": (4300000, "train",
              {v: 400 for v in sim16.TARGET}
              | {v: 150 for v in sim16.CONTROL}
              | {v: 300 for v in sim16.HARM}),
    "dev": (4400000, "train",
            {v: 120 for v in sim16.TARGET}
            | {v: 60 for v in sim16.CONTROL}
            | {v: 90 for v in sim16.HARM}),
    "heldout": (4700000, "heldout",
                {v: 200 for v in sim16.TARGET}
                | {v: 60 for v in sim16.CONTROL}
                | {v: 120 for v in sim16.HARM}),
}


def one(job):
    split, variant, idx, seed, render_split = job
    rng = np.random.default_rng(seed)
    arr, quad, presence, visible = sim16.render(
        rng, variant, split=render_split)
    return variant, idx, seed, arr, quad, int(presence)


def perturb(quad, W, H, rng, kind):
    q = np.array(quad, float)
    L = max(W, H)
    if kind == "jitter":
        return q + rng.normal(0, 0.015 * L, q.shape)
    mode = rng.integers(0, 3)
    mag = rng.uniform(0.08, 0.25) * L
    if mode == 0:
        ang = rng.uniform(0, 2 * np.pi)
        return q + mag * np.array([np.cos(ang), np.sin(ang)])
    if mode == 1:
        c = q.mean(axis=0)
        f = 1.0 + rng.choice([-1, 1]) * rng.uniform(0.15, 0.35)
        return c + (q - c) * f
    q2 = q.copy()
    i = int(rng.integers(0, 4))
    ang = rng.uniform(0, 2 * np.pi)
    q2[i] += mag * np.array([np.cos(ang), np.sin(ang)])
    return q2


def gen_split(model, split):
    base, render_split, counts = SPECS[split]
    jobs = []
    for vi, variant in enumerate(VARIANTS):
        for idx in range(counts[variant]):
            jobs.append((split, variant, idx,
                         base + vi * 10000 + idx, render_split))
    n_scenes = len(jobs)
    n_pos = sum(counts[v] for v in sim16.POSITIVE)
    n_ex = n_scenes + (2 * n_pos if split == "train" else 0)
    imgs = np.lib.format.open_memmap(
        os.path.join(HERE, f"rect-{split}-images.npy"), mode="w+",
        dtype=np.uint8, shape=(n_ex, 96, 120, 3))
    feats = np.lib.format.open_memmap(
        os.path.join(HERE, f"rect-{split}-feats.npy"), mode="w+",
        dtype=np.float32, shape=(n_ex, 6))
    metas = []
    ex = 0
    buffer = []

    def flush(buffer):
        nonlocal ex
        if not buffer:
            return
        preds = predict_native(model, [b[3] for b in buffer])
        for (variant, idx, seed, arr, quad, presence), pred in zip(
                buffer, preds):
            H, W = arr.shape[:2]
            err_eq = None
            if quad is not None:
                err = corner_err(pred["quad"], quad)
                err_eq = float(err * 704.0 / max(W, H))
            pred_meta = dict(pred)
            pred_meta["proposer_presence"] = pred_meta.pop("presence")
            base_meta = dict(
                split=split, variant=variant, idx=idx, seed=int(seed),
                presence=presence,
                quad_truth=[[float(x), float(y)] for x, y in quad]
                if quad is not None else None,
                err_eq=err_eq, **pred_meta)
            crops = [(pred["quad"], presence, "pred")]
            if split == "train" and presence == 1:
                rng = np.random.default_rng(seed + 777000)
                crops.append((perturb(pred["quad"], W, H, rng,
                                      "jitter").tolist(), 1, "jitter"))
                crops.append((perturb(pred["quad"], W, H, rng,
                                      "large").tolist(), 0, "perturbed"))
            for crop_quad, label, kind in crops:
                imgs[ex] = rectify(arr, crop_quad)
                feats[ex] = geom_features(crop_quad, W, H)
                metas.append(dict(base_meta, label=int(label),
                                  crop_kind=kind,
                                  crop_quad=[[float(x), float(y)]
                                             for x, y in crop_quad]))
                ex += 1

    with Pool(2) as pool:
        for i, item in enumerate(pool.imap(one, jobs, chunksize=8)):
            buffer.append(item)
            if len(buffer) >= 64:
                flush(buffer)
                buffer = []
            if (i + 1) % 2000 == 0:
                print(split, i + 1, "/", n_scenes, flush=True)
    flush(buffer)
    assert ex == n_ex, (ex, n_ex)
    imgs.flush()
    feats.flush()
    with open(os.path.join(HERE, f"rect-{split}-meta.jsonl"), "w") as f:
        for m in metas:
            f.write(json.dumps(m) + "\n")
    print("done", split, "scenes", n_scenes, "examples", n_ex,
          flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=None,
                    choices=["train", "dev", "heldout"])
    args = ap.parse_args()
    model = load_proposer()
    for split in ("train", "dev", "heldout"):
        if args.only and split != args.only:
            continue
        gen_split(model, split)


if __name__ == "__main__":
    main()
