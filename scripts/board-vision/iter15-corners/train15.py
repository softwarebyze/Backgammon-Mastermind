#!/usr/bin/env python3
"""Train iter15 QuadNet on sim train split, select on dev split.

CPU only. Augmentation: horizontal flip, small affine (rotate,
scale, translate) applied to image and heatmap, per-sample color
jitter. Checkpoint selected by dev score: target-variant ungated
mean equivalent error plus 200 times harm presence false-positive
rate at 0.5. Held-out data is never read here. No em dashes.
"""
import argparse
import json
import math
import os
import time

import numpy as np
import torch
import torch.nn.functional as F

from model15 import QuadNet, extract_peaks, order_quad, corner_err
import sim15

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(3)


def load_split(split):
    imgs = np.load(os.path.join(HERE, f"data-{split}96-images.npy" if split == "train" else f"data-{split}-images.npy"),
                   mmap_mode="r")
    heats = np.load(os.path.join(HERE, f"data-{split}96-heat.npy" if split == "train" else f"data-{split}-heat.npy"),
                    mmap_mode="r")
    metas = [json.loads(l) for l in
             open(os.path.join(HERE, f"data-{split}-meta.jsonl"))]
    return imgs, heats, metas


def focal_loss(logits, target):
    # Weighted soft BCE on gaussian targets. A hard positive
    # threshold fails here because resized gaussian peaks are
    # below 1, which left zero positive cells in the first run.
    bce = F.binary_cross_entropy_with_logits(logits, target,
                                             reduction="none")
    w = 1.0 + 30.0 * target
    return (bce * w).sum(dim=(1, 2)).mean() / 24.0


@torch.no_grad()
def dev_score(model, imgs, heats, metas):
    model.eval()
    errs, harm_fp, harm_n = [], 0, 0
    for i in range(0, len(metas), 64):
        batch = np.asarray(imgs[i:i + 64]).astype(np.float32) / 255.0
        x = torch.from_numpy(batch).permute(0, 3, 1, 2)
        x = F.interpolate(x, size=96, mode="bilinear",
                          align_corners=False)
        heat, pres = model(x)
        heat = heat.numpy()
        pres = torch.sigmoid(pres).numpy()
        for j, m in enumerate(metas[i:i + 64]):
            if m["variant"] in sim15.TARGET:
                peaks = extract_peaks(heat[j])
                pred_lb = order_quad([(p[0], p[1]) for p in peaks])
                scale, (ox, oy) = m["scale"], m["offset"]
                pred = [[(px - ox) / scale, (py - oy) / scale]
                        for px, py in pred_lb]
                err = corner_err(pred, m["quad"]) * 704.0 / max(m["size"])
                errs.append(err)
            elif m["variant"] in sim15.HARM:
                harm_n += 1
                harm_fp += int(pres[j] >= 0.5)
    model.train()
    mean_err = float(np.mean(errs))
    cat = float(np.mean([e > 100 for e in errs]))
    fp_rate = harm_fp / max(harm_n, 1)
    return mean_err + 200 * fp_rate, mean_err, cat, fp_rate


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=16)
    ap.add_argument("--lr", type=float, default=2e-3)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--seed", type=int, default=15)
    args = ap.parse_args()
    torch.manual_seed(args.seed)
    rng = np.random.default_rng(args.seed)
    imgs, heats, metas = load_split("train")
    d_imgs, d_heats, d_metas = load_split("dev")
    presence = np.array([m["presence"] for m in metas], np.float32)
    n = len(metas)
    print("train", n, "dev", len(d_metas), flush=True)
    model = QuadNet()
    print("params", sum(p.numel() for p in model.parameters()), flush=True)
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr,
                            weight_decay=1e-4)
    steps_per_epoch = math.ceil(n / args.batch)
    sched = torch.optim.lr_scheduler.OneCycleLR(
        opt, max_lr=args.lr, total_steps=steps_per_epoch * args.epochs,
        pct_start=0.08)
    best = (1e18, None)
    log = []
    for epoch in range(args.epochs):
        t0 = time.time()
        perm = rng.permutation(n)
        tot = 0.0
        for i in range(0, n, args.batch):
            idx = perm[i:i + args.batch]
            x = torch.from_numpy(
                np.asarray(imgs[idx]).astype(np.float32) / 255.0
            ).permute(0, 3, 1, 2)
            y = torch.from_numpy(
                np.asarray(heats[idx]).astype(np.float32))
            pres_y = torch.from_numpy(presence[idx])
            # Color jitter per sample.
            bright = 1 + (torch.rand(len(idx), 1, 1, 1) - 0.5) * 0.35
            contrast = 1 + (torch.rand(len(idx), 1, 1, 1) - 0.5) * 0.35
            x = ((x - 0.5) * contrast + 0.5) * bright
            x = x.clamp(0, 1)
            # Horizontal flip half the batch.
            flip = torch.rand(len(idx)) < 0.5
            x[flip] = x[flip].flip(-1)
            y[flip] = y[flip].flip(-1)
            # Small affine: rotate, scale, translate.
            ang = (torch.rand(len(idx)) - 0.5) * 0.28
            scl = 1.0 / (0.9 + torch.rand(len(idx)) * 0.2)
            tx = (torch.rand(len(idx)) - 0.5) * 0.08
            ty = (torch.rand(len(idx)) - 0.5) * 0.08
            cos, sin = torch.cos(ang) * scl, torch.sin(ang) * scl
            theta = torch.zeros(len(idx), 2, 3)
            theta[:, 0, 0], theta[:, 0, 1], theta[:, 0, 2] = cos, -sin, tx
            theta[:, 1, 0], theta[:, 1, 1], theta[:, 1, 2] = sin, cos, ty
            grid = F.affine_grid(theta, x.shape, align_corners=False)
            x = F.grid_sample(x, grid, align_corners=False,
                              padding_mode="border")
            grid_y = F.affine_grid(theta, (len(idx), 1, 24, 24),
                                   align_corners=False)
            y = F.grid_sample(y.unsqueeze(1), grid_y, align_corners=False,
                              padding_mode="zeros").squeeze(1)
            heat, pres = model(x)
            loss = focal_loss(heat, y) + 0.7 * F.binary_cross_entropy_with_logits(
                pres, pres_y)
            opt.zero_grad()
            loss.backward()
            opt.step()
            sched.step()
            tot += float(loss) * len(idx)
        score, mean_err, cat, fp = dev_score(model, d_imgs, d_heats, d_metas)
        rec = dict(epoch=epoch, loss=round(tot / n, 4),
                   dev_score=round(score, 2),
                   dev_target_mean_err_eq=round(mean_err, 2),
                   dev_target_cat_rate=round(cat, 4),
                   dev_harm_fp_rate_at_05=round(fp, 4),
                   seconds=round(time.time() - t0, 1))
        print(rec, flush=True)
        log.append(rec)
        if score < best[0]:
            best = (score, epoch)
            torch.save(dict(state_dict=model.state_dict(), epoch=epoch,
                            dev=rec),
                       os.path.join(HERE, "model-iter15-best.pt"))
            print("  new best", best, flush=True)
    torch.save(dict(state_dict=model.state_dict(),
                    epoch=args.epochs - 1),
               os.path.join(HERE, "model-iter15-final.pt"))
    with open(os.path.join(HERE, "train-log-iter15.json"), "w") as f:
        json.dump(dict(args=vars(args), best_epoch=best[1],
                       best_dev_score=best[0], epochs=log), f, indent=1)
    print("best", best)


if __name__ == "__main__":
    main()
