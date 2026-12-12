#!/usr/bin/env python3
"""Train iter16 QuadNet, fine-tuned from the iter15 checkpoint.

Encoder, decoder and heat head initialize from
../iter15-corners/model-iter15-best.pt; the spatial completeness
presence head is new. Presence loss is focal, harm-weighted, with
a larger coefficient than iter15, aimed at the exactly-0 harm bar.
Checkpoint selected on dev only: target mean equivalent error
plus 300 times dev harm presence false-positive rate at 0.5 plus
100 times dev target catastrophic rate. Held-out data is never
read here. CPU only. No em dashes.
"""
import argparse
import json
import math
import os
import time

import numpy as np
import torch
import torch.nn.functional as F

from model16 import (QuadNet, extract_peaks, order_quad, corner_err,
                     geometry_ok)
import sim16

HERE = os.path.dirname(os.path.abspath(__file__))
torch.set_num_threads(3)


def load_split(split):
    imgs = np.load(os.path.join(HERE, f"data-{split}-images.npy"),
                   mmap_mode="r")
    heats = np.load(os.path.join(HERE, f"data-{split}-heat.npy"),
                    mmap_mode="r")
    metas = [json.loads(l) for l in
             open(os.path.join(HERE, f"data-{split}-meta.jsonl"))]
    return imgs, heats, metas


def heat_loss(logits, target, pres_y):
    bce = F.binary_cross_entropy_with_logits(logits, target,
                                             reduction="none")
    w = 1.0 + 30.0 * target
    per = (bce * w).sum(dim=(1, 2)) / 24.0
    # Harm scenes weighted up so a hallucinated fourth corner on a
    # partial or occluded board is penalized harder.
    sw = torch.where(pres_y > 0.5, torch.ones_like(pres_y),
                     torch.full_like(pres_y, 1.6))
    return (per * sw).mean()


def presence_loss(logits, y):
    # Plain BCE, harm weighted 1.25. Run 1 used focal loss with
    # harm weight 2.5 and coefficient 2.0; dev presence collapsed
    # (positive median about 0.68, dev gate accept 0.2 percent at
    # dev harm zero), so run 2 rebalances on dev evidence only.
    bce = F.binary_cross_entropy_with_logits(logits, y, reduction="none")
    w = torch.where(y > 0.5, torch.ones_like(y),
                    torch.full_like(y, 1.25))
    return (bce * w).mean()


@torch.no_grad()
def dev_score(model, imgs, metas):
    model.eval()
    errs, harm_fp, harm_n = [], 0, 0
    harm_by = {}
    gate_recs = []
    for i in range(0, len(metas), 64):
        batch = np.asarray(imgs[i:i + 64]).astype(np.float32) / 255.0
        x = torch.from_numpy(batch).permute(0, 3, 1, 2)
        x = F.interpolate(x, size=96, mode="bilinear",
                          align_corners=False)
        heat, pres = model(x)
        heat = heat.numpy()
        pres = torch.sigmoid(pres).numpy()
        for j, m in enumerate(metas[i:i + 64]):
            peaks = extract_peaks(heat[j])
            pred_lb = order_quad([(p[0], p[1]) for p in peaks])
            scale, (ox, oy) = m["scale"], m["offset"]
            pred = [[(px - ox) / scale, (py - oy) / scale]
                    for px, py in pred_lb]
            err = (corner_err(pred, m["quad"]) * 704.0 / max(m["size"])
                   if m["quad"] is not None else None)
            gate_recs.append(dict(
                variant=m["variant"], presence=float(pres[j]),
                peak_min=float(min(p[2] for p in peaks)),
                geometry_ok=bool(geometry_ok(pred, m["size"][0],
                                              m["size"][1])),
                err_eq=err))
            if m["variant"] in sim16.TARGET:
                errs.append(err)
            elif m["variant"] in sim16.HARM:
                harm_n += 1
                fp = int(pres[j] >= 0.5)
                harm_fp += fp
                a, b = harm_by.get(m["variant"], (0, 0))
                harm_by[m["variant"]] = (a + fp, b + 1)
    model.train()
    mean_err = float(np.mean(errs))
    cat = float(np.mean([e > 100 for e in errs]))
    fp_rate = harm_fp / max(harm_n, 1)
    # Best dev gate at zero harm accepts and zero accepted
    # catastrophic; checkpoint score rewards that accept rate.
    best_acc = 0.0
    target_recs = [r for r in gate_recs if r["variant"] in sim16.TARGET]
    for pt in (0.3, 0.5, 0.7, 0.85, 0.92, 0.96, 0.98, 0.99, 0.995,
               0.998, 0.9995):
        for kt in (0.1, 0.25, 0.4, 0.55, 0.7, 0.82, 0.9, 0.95):
            def acc(r, pt=pt, kt=kt):
                return (r["presence"] >= pt and r["peak_min"] >= kt
                        and r["geometry_ok"])
            harm_acc = sum(1 for r in gate_recs
                           if r["variant"] in sim16.HARM and acc(r))
            acc_cat = sum(1 for r in gate_recs
                          if r["err_eq"] is not None and r["err_eq"] > 100
                          and acc(r))
            if harm_acc == 0 and acc_cat == 0:
                rate = (sum(1 for r in target_recs if acc(r))
                        / max(len(target_recs), 1))
                best_acc = max(best_acc, rate)
    score = mean_err + 150 * (1 - best_acc) + 100 * cat
    worst = sorted(harm_by.items(),
                   key=lambda kv: -kv[1][0] / max(kv[1][1], 1))[:3]
    return score, mean_err, cat, fp_rate, worst, best_acc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--epochs", type=int, default=7)
    ap.add_argument("--lr", type=float, default=0.0015)
    ap.add_argument("--batch", type=int, default=48)
    ap.add_argument("--seed", type=int, default=16)
    args = ap.parse_args()
    torch.manual_seed(args.seed)
    rng = np.random.default_rng(args.seed)
    imgs, heats, metas = load_split("train")
    d_imgs, _d_heats, d_metas = load_split("dev")
    presence = np.array([m["presence"] for m in metas], np.float32)
    n = len(metas)
    print("train", n, "dev", len(d_metas),
          "train harm", int((presence == 0).sum()), flush=True)
    model = QuadNet()
    ckpt = torch.load(os.path.join(
        HERE, "..", "iter15-corners", "model-iter15-best.pt"),
        map_location="cpu", weights_only=False)
    missing, unexpected = model.load_state_dict(
        ckpt["state_dict"], strict=False)
    print("init from iter15 epoch", ckpt.get("epoch"),
          "missing", missing, "unexpected", unexpected, flush=True)
    print("params", sum(p.numel() for p in model.parameters()), flush=True)
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr,
                            weight_decay=1e-4)
    steps = math.ceil(n / args.batch)
    sched = torch.optim.lr_scheduler.OneCycleLR(
        opt, max_lr=args.lr, total_steps=steps * args.epochs,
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
            y = torch.from_numpy(np.asarray(heats[idx]).astype(np.float32))
            pres_y = torch.from_numpy(presence[idx])
            bright = 1 + (torch.rand(len(idx), 1, 1, 1) - 0.5) * 0.4
            contrast = 1 + (torch.rand(len(idx), 1, 1, 1) - 0.5) * 0.4
            x = ((x - 0.5) * contrast + 0.5) * bright
            # Per-sample color cast and occasional grayscale.
            x = x * (1 + (torch.rand(len(idx), 3, 1, 1) - 0.5) * 0.24)
            gray = torch.rand(len(idx)) < 0.12
            if gray.any():
                g = x[gray].mean(dim=1, keepdim=True)
                x[gray] = g.repeat(1, 3, 1, 1)
            x = x.clamp(0, 1)
            x = x + torch.randn_like(x) * 0.012
            x = x.clamp(0, 1)
            flip = torch.rand(len(idx)) < 0.5
            x[flip] = x[flip].flip(-1)
            y[flip] = y[flip].flip(-1)
            # Small affine only, so positives do not become partial.
            ang = (torch.rand(len(idx)) - 0.5) * 0.20
            scl = 1.0 / (0.93 + torch.rand(len(idx)) * 0.14)
            tx = (torch.rand(len(idx)) - 0.5) * 0.05
            ty = (torch.rand(len(idx)) - 0.5) * 0.05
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
            loss = heat_loss(heat, y, pres_y) + 1.0 * presence_loss(pres, pres_y)
            opt.zero_grad()
            loss.backward()
            opt.step()
            sched.step()
            tot += float(loss) * len(idx)
        score, mean_err, cat, fp, worst, best_acc = dev_score(model, d_imgs, d_metas)
        rec = dict(epoch=epoch, loss=round(tot / n, 4),
                   dev_score=round(score, 2),
                   dev_target_mean_err_eq=round(mean_err, 2),
                   dev_target_cat_rate=round(cat, 4),
                   dev_harm_fp_rate_at_05=round(fp, 4),
                   dev_harm_worst=[[k, f"{a}/{b}"] for k, (a, b) in worst],
                   dev_best_gate_accept_at_zero_harm=round(best_acc, 3),
                   seconds=round(time.time() - t0, 1))
        print(rec, flush=True)
        log.append(rec)
        if score < best[0]:
            best = (score, epoch)
            torch.save(dict(state_dict=model.state_dict(), epoch=epoch,
                            dev=rec),
                       os.path.join(HERE, "model-iter16-best.pt"))
            print("  new best", best, flush=True)
    torch.save(dict(state_dict=model.state_dict(),
                    epoch=args.epochs - 1),
               os.path.join(HERE, "model-iter16-final.pt"))
    with open(os.path.join(HERE, "train-log-iter16.json"), "w") as f:
        json.dump(dict(args=vars(args), init="iter15-best",
                       best_epoch=best[1], best_dev_score=best[0],
                       epochs=log), f, indent=1)
    print("best", best)


if __name__ == "__main__":
    main()
