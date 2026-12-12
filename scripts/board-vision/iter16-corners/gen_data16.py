#!/usr/bin/env python3
"""Generate iter16 sim datasets: train, dev, heldout.

Seed bases disjoint from iter15 and each other: train 2700000,
dev 2800000, heldout 2900000. Held-out harm is fresh, n=1320.
Train images letterboxed 96, dev and heldout letterboxed 160,
heatmap targets 24x24 from visible corners only, so partial,
cropped and occluded harm scenes teach the visible corners while
presence label 0 teaches incompleteness. No em dashes.
"""
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sim16  # noqa: E402

SPECS = {
    "train": (2700000,
              {v: 750 for v in sim16.TARGET}
              | {v: 220 for v in sim16.CONTROL}
              | {v: 480 for v in sim16.HARM}),
    "dev": (2800000,
            {v: 120 for v in sim16.TARGET}
            | {v: 60 for v in sim16.CONTROL}
            | {v: 90 for v in sim16.HARM}),
    "heldout": (2900000,
                {v: 200 for v in sim16.TARGET}
                | {v: 60 for v in sim16.CONTROL}
                | {v: 120 for v in sim16.HARM}),
}
VARIANTS = list(sim16.TARGET + sim16.CONTROL + sim16.HARM)


def one(job):
    split, variant, idx, seed = job
    rng = np.random.default_rng(seed)
    arr, quad, presence, visible = sim16.render(
        rng, variant, split="heldout" if split == "heldout" else "train")
    H, W = arr.shape[:2]
    lb160, scale, ox, oy = sim16.letterbox(arr, 160)
    lb = sim16.letterbox(arr, 96)[0] if split == "train" else lb160
    heat = np.zeros((24, 24), np.float32)
    if visible:
        yy, xx = np.mgrid[0:24, 0:24].astype(np.float32)
        cx160 = (xx + 0.5) * 160.0 / 24.0
        cy160 = (yy + 0.5) * 160.0 / 24.0
        for (x, y) in visible:
            px, py = x * scale + ox, y * scale + oy
            heat = np.maximum(heat, np.exp(
                -((cx160 - px) ** 2 + (cy160 - py) ** 2)
                / (2 * 4.4 ** 2)))
    meta = dict(split=split, variant=variant, idx=idx, seed=int(seed),
                presence=int(presence), size=[int(W), int(H)],
                quad=[[float(x), float(y)] for x, y in quad]
                if quad is not None else None,
                visible_n=len(visible) if visible else 0,
                scale=float(scale), offset=[int(ox), int(oy)])
    return lb, heat.astype(np.float16), meta


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=None)
    ap.add_argument("--heldout-base", type=int, default=None)
    args = ap.parse_args()
    specs = dict(SPECS)
    if args.heldout_base:
        specs["heldout"] = (args.heldout_base, specs["heldout"][1])
    for split, (base, counts) in specs.items():
        if args.only and split != args.only:
            continue
        jobs = []
        for vi, variant in enumerate(VARIANTS):
            for idx in range(counts[variant]):
                jobs.append((split, variant, idx,
                             base + vi * 10000 + idx))
        n = len(jobs)
        size = 96 if split == "train" else 160
        imgs = np.lib.format.open_memmap(
            os.path.join(HERE, f"data-{split}-images.npy"), mode="w+",
            dtype=np.uint8, shape=(n, size, size, 3))
        heats = np.lib.format.open_memmap(
            os.path.join(HERE, f"data-{split}-heat.npy"), mode="w+",
            dtype=np.float16, shape=(n, 24, 24))
        metas = []
        with Pool(4) as pool:
            for i, (lb, heat, meta) in enumerate(
                    pool.imap(one, jobs, chunksize=16)):
                imgs[i] = lb
                heats[i] = heat
                metas.append(meta)
                if (i + 1) % 2000 == 0:
                    print(split, i + 1, "/", n, flush=True)
        imgs.flush()
        heats.flush()
        with open(os.path.join(HERE, f"data-{split}-meta.jsonl"), "w") as f:
            for m in metas:
                f.write(json.dumps(m) + "\n")
        print("done", split, n, flush=True)


if __name__ == "__main__":
    main()
