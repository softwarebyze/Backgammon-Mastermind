#!/usr/bin/env python3
"""Generate iter15 sim datasets: train, dev, heldout.

Seeds disjoint by split. Heldout uses shifted geometry parameters
inside sim15.render. Images stored letterboxed 160x160 uint8 in
.npy memmaps, metadata in jsonl, heatmap targets float16.
No em dashes.
"""
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sim15  # noqa: E402

SPECS = {
    "train": (1700000, "train",
              {v: 1100 for v in sim15.TARGET}
              | {v: 400 for v in sim15.CONTROL}
              | {v: 360 for v in sim15.HARM}),
    "dev": (1800000, "dev",
            {v: 120 for v in sim15.TARGET}
            | {v: 60 for v in sim15.CONTROL}
            | {v: 80 for v in sim15.HARM}),
    "heldout": (1900000, "heldout",
                {v: 240 for v in sim15.TARGET}
                | {v: 80 for v in sim15.CONTROL}
                | {v: 120 for v in sim15.HARM}),
}
VARIANTS = list(sim15.TARGET + sim15.CONTROL + sim15.HARM)


def one(job):
    split, variant, idx, seed = job
    rng = np.random.default_rng(seed)
    arr, quad, presence = sim15.render(
        rng, variant, split="heldout" if split == "heldout" else "train")
    H, W = arr.shape[:2]
    lb, scale, ox, oy = sim15.letterbox(arr, 160)
    heat = np.zeros((40, 40), np.float32)
    corners_lb = None
    if quad is not None:
        corners_lb = [[float(x * scale + ox), float(y * scale + oy)]
                      for x, y in quad]
        yy, xx = np.mgrid[0:40, 0:40].astype(np.float32)
        for (x, y) in corners_lb:
            heat = np.maximum(heat, np.exp(
                -(((xx + 0.5) * 4 - x) ** 2 + ((yy + 0.5) * 4 - y) ** 2)
                / (2 * 4.4 ** 2)))
    meta = dict(split=split, variant=variant, idx=idx, seed=int(seed),
                presence=int(presence), size=[int(W), int(H)],
                quad=[[float(x), float(y)] for x, y in quad]
                if quad is not None else None,
                corners_lb=corners_lb, scale=float(scale),
                offset=[int(ox), int(oy)])
    return lb, heat.astype(np.float16), meta


def main():
    for split, (base, _s, counts) in SPECS.items():
        jobs = []
        for vi, variant in enumerate(VARIANTS):
            for idx in range(counts[variant]):
                jobs.append((split, variant, idx,
                             base + vi * 10000 + idx))
        n = len(jobs)
        imgs = np.lib.format.open_memmap(
            os.path.join(HERE, f"data-{split}-images.npy"), mode="w+",
            dtype=np.uint8, shape=(n, 160, 160, 3))
        heats = np.lib.format.open_memmap(
            os.path.join(HERE, f"data-{split}-heat.npy"), mode="w+",
            dtype=np.float16, shape=(n, 40, 40))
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
