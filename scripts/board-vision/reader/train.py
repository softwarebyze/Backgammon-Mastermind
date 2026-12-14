#!/usr/bin/env python3
"""Train the whole-board reader on synthetic frames.

    python scripts/board-vision/reader/train.py --steps 2500 --batch 16

Checkpoints are written to data/board-vision/models/<name>.pt (gitignored) with
the config needed to rebuild the model.
"""
import argparse
import json
import math
import os
import time

import torch
import torch.nn.functional as F
from torch.utils.data import DataLoader

import geometry as G
from dataset import Augment, SynthDataset
from model import RegionReader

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
                           reduction="none").view(b, n)   # (B, 24)
    loss = loss * valid.float()
    return loss.sum() / valid.float().sum().clamp(min=1.0)


@torch.no_grad()
def evaluate(model, loader, device, max_batches=None):
    model.eval()
    n = correct = exact = 0
    for i, (x, points, bar, valid, bar_ok) in enumerate(loader):
        if max_batches and i >= max_batches:
            break
        x = x.to(device)
        pl, bl = model(x)
        pred = pl.argmax(-1).cpu()
        bp = bl.argmax(-1).cpu()
        v = valid
        correct += ((pred == points) & v).sum().item()
        n += v.sum().item()
        ok = ((pred == points) | ~v).all(1)
        ok &= (bp == bar).all(1) | ~bar_ok
        exact += ok.sum().item()
    model.train()
    return correct / max(n, 1), exact / max(len(loader.dataset), 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", default="reader-v1")
    ap.add_argument("--synth-root", default=os.path.join(DATA, "synth", "synth-v1"))
    ap.add_argument("--out-dir", default=os.path.join(DATA, "models"))
    ap.add_argument("--steps", type=int, default=2500)
    ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--lr", type=float, default=3e-4)
    ap.add_argument("--weight-decay", type=float, default=1e-4)
    ap.add_argument("--width", type=int, default=64)
    ap.add_argument("--bands", type=int, default=6)
    ap.add_argument("--hidden", type=int, default=128)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--val-every", type=int, default=250)
    ap.add_argument("--val-batches", type=int, default=16)
    ap.add_argument("--device", default="auto")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--log-every", type=int, default=25)
    args = ap.parse_args()

    torch.manual_seed(args.seed)
    device = pick_device(args.device)
    print("device:", device, flush=True)

    train_ds = SynthDataset("train", synthetic_root=args.synth_root)
    val_ds = SynthDataset("val", synthetic_root=args.synth_root)
    print(f"train {len(train_ds)} val {len(val_ds)}", flush=True)

    aug = Augment()
    train_loader = DataLoader(
        train_ds, batch_size=args.batch, shuffle=True, num_workers=args.workers,
        drop_last=True, persistent_workers=args.workers > 0,
        prefetch_factor=2 if args.workers else None,
    )
    val_loader = DataLoader(val_ds, batch_size=args.batch, shuffle=False,
                            num_workers=max(1, args.workers // 2))

    model = RegionReader(width=args.width, bands=args.bands, hidden=args.hidden).to(device)
    print("params:", sum(p.numel() for p in model.parameters()), flush=True)
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=args.weight_decay)
    warmup = min(100, args.steps // 10)

    def lr_at(step):
        if step < warmup:
            return args.lr * (step + 1) / warmup
        t = (step - warmup) / max(1, args.steps - warmup)
        return args.lr * (0.05 + 0.95 * 0.5 * (1 + math.cos(math.pi * t)))

    os.makedirs(args.out_dir, exist_ok=True)
    out_path = os.path.join(args.out_dir, args.name + ".pt")
    step = 0
    t0 = time.time()
    it = iter(train_loader)
    while step < args.steps:
        try:
            x, points, bar, valid, bar_ok = next(it)
        except StopIteration:
            it = iter(train_loader)
            continue
        for g in opt.param_groups:
            g["lr"] = lr_at(step)
        x = aug(x).to(device)
        points = points.to(device)
        bar = bar.to(device)
        valid = valid.to(device)
        bar_ok = bar_ok.to(device)

        pl, bl = model(x)
        loss = masked_ce(pl, points, valid)
        bmask = bar_ok.float().unsqueeze(1)
        bloss = (F.cross_entropy(bl.reshape(-1, G.N_BAR_CLASSES),
                                 bar.reshape(-1), reduction="none").view(-1, 2) * bmask)
        loss = loss + bloss.sum() / bmask.sum().clamp(min=1.0)

        opt.zero_grad(set_to_none=True)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
        opt.step()
        step += 1

        if step % args.log_every == 0:
            dt = time.time() - t0
            print(f"step {step:5d} loss {loss.item():.3f} lr {lr_at(step):.2e} "
                  f"{dt / step:.3f}s/it", flush=True)
        if step % args.val_every == 0 or step == args.steps:
            pacc, vexact = evaluate(model, val_loader, device, args.val_batches)
            print(f"  val point-acc {pacc:.4f} exact {vexact:.4f}", flush=True)
            torch.save({"model": model.state_dict(),
                        "config": {"width": args.width, "bands": args.bands,
                                   "hidden": args.hidden},
                        "step": step}, out_path)

    print("saved", out_path, flush=True)


if __name__ == "__main__":
    main()
