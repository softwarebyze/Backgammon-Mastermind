#!/usr/bin/env python3
"""Fine-tune the reader on synthetic frames plus pseudo-labeled broadcast frames.

Real points are distilled from the iteration-11 teacher's strip probabilities
(KL), so noisy hard labels do not dominate. Synthetic batches keep replaying to
limit drift and preserve the bar head. Pristine22 is never loaded here.

    python scripts/board-vision/reader/finetune.py --init reader-v3 --name reader-v4 --steps 4000
"""
import argparse
import json
import math
import os
import random
import time

import numpy as np
import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader, Dataset

import geometry as G
from dataset import Augment, SynthDataset, _to_tensors
from model import RegionReader
from geometry import warp_field

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
DATA = os.path.join(REPO, "data", "board-vision")


def pick_device(name):
    if name != "auto":
        return torch.device(name)
    if torch.backends.mps.is_available():
        return torch.device("mps")
    if torch.cuda.is_available():
        return torch.device("cuda")
    return torch.device("cpu")


def masked_ce(logits, target, valid):
    b, n, c = logits.shape
    loss = F.cross_entropy(logits.reshape(b * n, c), target.reshape(b * n),
                           reduction="none").view(b, n)
    loss = loss * valid.float()
    return loss.sum() / valid.float().sum().clamp(min=1.0)


class DistillDataset(Dataset):
    def __init__(self, root=None, holdout=0, which="train"):
        root = root or os.path.join(DATA, "distill")
        rows = [json.loads(line) for line in open(os.path.join(root, "pseudo.jsonl"))
                if line.strip()]
        probs = np.load(os.path.join(root, "pseudo-probs.npz"))["probs"]
        keep = []
        for i, row in enumerate(rows):
            is_dev = bool(holdout) and i % holdout == 0
            if is_dev != (which == "dev"):
                continue
            keep.append((row, probs[i]))
        self.items = keep

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        row, p31 = self.items[i]
        image = warp_field(row["image"], row["corners"])
        x, points, bar, valid, bar_ok = _to_tensors(row, image)
        soft = torch.from_numpy(np.asarray(p31, dtype=np.float32))
        soft = soft / soft.sum(-1, keepdim=True).clamp_min(1e-6)
        return x, soft, points, bar, bar_ok


def load_model(path, device):
    ckpt = torch.load(path, map_location=device)
    cfg = ckpt.get("config", {})
    model = RegionReader(width=cfg.get("width", 64), bands=cfg.get("bands", 6),
                         hidden=cfg.get("hidden", 128)).to(device)
    model.load_state_dict(ckpt["model"])
    return model, cfg


@torch.no_grad()
def dev_agreement(model, loader, device):
    model.eval()
    agree = n = 0
    for x, soft, _points, bar, bar_ok in loader:
        pl, _ = model(x.to(device))
        pred = pl.argmax(-1).cpu()
        target = soft.argmax(-1)
        agree += (pred == target).sum().item()
        n += pred.numel()
    model.train()
    return agree / max(n, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--init", default="reader-v3")
    ap.add_argument("--name", default="reader-v4")
    ap.add_argument("--synth-root", default=os.path.join(DATA, "synth", "synth-v1"))
    ap.add_argument("--distill-root", default=os.path.join(DATA, "distill"))
    ap.add_argument("--out-dir", default=os.path.join(DATA, "models"))
    ap.add_argument("--steps", type=int, default=4000)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--real-batch", type=int, default=8)
    ap.add_argument("--lr", type=float, default=1e-4)
    ap.add_argument("--weight-decay", type=float, default=1e-4)
    ap.add_argument("--real-weight", type=float, default=1.0)
    ap.add_argument("--real-bar-weight", type=float, default=0.25)
    ap.add_argument("--width", type=int, default=64)
    ap.add_argument("--bands", type=int, default=6)
    ap.add_argument("--hidden", type=int, default=128)
    ap.add_argument("--hard", action="store_true",
                    help="CE to the DP counts instead of KL to strip probs")
    ap.add_argument("--label-smoothing", type=float, default=0.1)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--val-every", type=int, default=500)
    ap.add_argument("--device", default="auto")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--log-every", type=int, default=25)
    args = ap.parse_args()

    torch.manual_seed(args.seed)
    random.seed(args.seed)
    device = pick_device(args.device)
    print("device:", device, flush=True)

    synth = SynthDataset("train", synthetic_root=args.synth_root)
    real = DistillDataset(args.distill_root, holdout=5, which="train")
    real_dev = DistillDataset(args.distill_root, holdout=5, which="dev")
    print(f"synth {len(synth)} real {len(real)} real-dev {len(real_dev)}", flush=True)

    synth_loader = DataLoader(synth, batch_size=args.batch, shuffle=True,
                              num_workers=args.workers, drop_last=True,
                              persistent_workers=args.workers > 0,
                              prefetch_factor=2 if args.workers else None)
    real_loader = DataLoader(real, batch_size=args.real_batch, shuffle=True,
                             num_workers=0, drop_last=True)
    dev_loader = DataLoader(real_dev, batch_size=args.real_batch)

    if args.init == "none":
        model = RegionReader(width=args.width, bands=args.bands,
                             hidden=args.hidden).to(device)
    else:
        model, cfg = load_model(os.path.join(args.out_dir, args.init + ".pt"), device)
        args.width = cfg.get("width", args.width)
        args.bands = cfg.get("bands", args.bands)
        args.hidden = cfg.get("hidden", args.hidden)
    print("params:", sum(p.numel() for p in model.parameters()), flush=True)
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=args.weight_decay)
    warmup = min(100, args.steps // 10)

    def lr_at(step):
        if step < warmup:
            return args.lr * (step + 1) / warmup
        t = (step - warmup) / max(1, args.steps - warmup)
        return args.lr * (0.05 + 0.95 * 0.5 * (1 + math.cos(math.pi * t)))

    aug_s = Augment(0.12)
    aug_r = Augment(0.18)
    os.makedirs(args.out_dir, exist_ok=True)
    out_path = os.path.join(args.out_dir, args.name + ".pt")

    it_s = iter(synth_loader)
    it_r = iter(real_loader)
    step = 0
    t0 = time.time()
    while step < args.steps:
        try:
            xs, points, bar, valid, bar_ok = next(it_s)
        except StopIteration:
            it_s = iter(synth_loader)
            continue
        try:
            xr, soft, rpoints, rbar, rbar_ok = next(it_r)
        except StopIteration:
            it_r = iter(real_loader)
            continue

        for g in opt.param_groups:
            g["lr"] = lr_at(step)

        xs = aug_s(xs).to(device)
        points = points.to(device)
        bar = bar.to(device)
        valid = valid.to(device)
        bar_ok = bar_ok.to(device)
        pl, bl = model(xs)
        loss_s = masked_ce(pl, points, valid)
        bmask = bar_ok.float().unsqueeze(1)
        bloss = (F.cross_entropy(bl.reshape(-1, G.N_BAR_CLASSES), bar.reshape(-1),
                                 reduction="none").view(-1, 2) * bmask)
        loss_s = loss_s + bloss.sum() / bmask.sum().clamp(min=1.0)

        xr = aug_r(xr).to(device)
        soft = soft.to(device)
        rpoints = rpoints.to(device)
        rbar = rbar.to(device)
        rbar_ok = rbar_ok.to(device)
        pr, br = model(xr)
        if args.hard:
            loss_r = F.cross_entropy(
                pr.reshape(-1, pr.shape[-1]), rpoints.reshape(-1),
                label_smoothing=args.label_smoothing)
        else:
            loss_r = F.kl_div(F.log_softmax(pr, -1), soft, reduction="batchmean")
        rbmask = rbar_ok.float().unsqueeze(1)
        rbloss = (F.cross_entropy(br.reshape(-1, G.N_BAR_CLASSES), rbar.reshape(-1),
                                  reduction="none").view(-1, 2) * rbmask)
        loss_r = loss_r + args.real_bar_weight * rbloss.sum() / rbmask.sum().clamp(min=1.0)

        loss = loss_s + args.real_weight * loss_r
        opt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
        opt.step()
        step += 1

        if step % args.log_every == 0:
            dt = time.time() - t0
            print(f"step {step:5d} synth {loss_s.item():.3f} real {loss_r.item():.3f} "
                  f"lr {lr_at(step):.2e} {dt / step:.3f}s/it", flush=True)
        if step % args.val_every == 0 or step == args.steps:
            acc = dev_agreement(model, dev_loader, device)
            print(f"  real-dev teacher agreement {acc:.4f}", flush=True)
            torch.save({"model": model.state_dict(),
                        "config": {"width": args.width, "bands": args.bands,
                                   "hidden": args.hidden},
                        "step": step}, out_path)

    print("saved", out_path, flush=True)


if __name__ == "__main__":
    main()
