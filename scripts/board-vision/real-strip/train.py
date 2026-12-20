#!/usr/bin/env python3
"""Train a point-strip counter on labeled real frames plus synthetic strips.

Holds out pristine22 for cross-source evaluation; never trains on it.
"""
import argparse
import json
import math
import random
import time
from pathlib import Path

import numpy as np
import torch
from PIL import Image, ImageFilter
from torch import nn

import common as C
import synth as S
from model import StripCountNet, StripCountWideNet

ROOT = C.ROOT
MODELS = ROOT / "data/board-vision/models"


def _norm(rgb, mode):
    if mode == 'rgb':
        return C.normalize_strip(rgb)
    if mode == 'gray':
        return C.normalize_gray(rgb)
    return C.normalize_rgb_gray(rgb)


def augment_wide(wide, rng, mode='rgb', input_width=C.STRIP_W, dx_range=3.5):
    padded = np.concatenate([np.repeat(wide[0:1], 8, axis=0), wide, np.repeat(wide[-1:], 4, axis=0)], axis=0)
    image = Image.fromarray(padded.clip(0, 255).astype(np.uint8))
    zoom_y = float(rng.uniform(0.90, 1.15))
    half_y = 40.0 / zoom_y
    dy_lo, dy_hi = max(-3.0, half_y - 47.0), min(3.0, 60.0 - half_y)
    dy = float(rng.uniform(dy_lo, dy_hi)) if dy_lo < dy_hi else 0.0
    if input_width != C.WIDE_W:
        zoom_x = float(rng.uniform(0.90, 1.15))
        half_x = ((input_width - 1) / 2.0) / zoom_x
        dx_lo, dx_hi = max(-dx_range, half_x - 11.7), min(dx_range, 11.7 - half_x)
        dx = float(rng.uniform(dx_lo, dx_hi)) if dx_lo < dx_hi else 0.0
    else:
        zoom_x = float(rng.uniform(1.0, 1.05))
        dx = 0.0
    angle = float(rng.uniform(-0.035, 0.035))
    ca, sa = math.cos(angle), math.sin(angle)
    xc, yc = input_width / 2.0 - 0.5, 39.5
    cx = C.WIDE_LEFT + 7.5 + dx
    cy = 47.5 + dy
    a = ca / zoom_x
    b = -sa / zoom_x
    c = cx - a * xc - b * yc
    d = sa / zoom_y
    e = ca / zoom_y
    f = cy - d * xc - e * yc
    out = image.transform((input_width, C.STRIP_H), Image.AFFINE, (a, b, c, d, e, f),
                          resample=Image.BILINEAR, fillcolor=tuple(int(v) for v in np.median(wide[0], axis=0)))
    arr = np.asarray(out, dtype=np.float32)
    if rng.random() < 0.6:
        gain = float(rng.uniform(0.88, 1.12))
        bias = float(rng.uniform(-14, 14))
        arr = arr * gain + bias
    if rng.random() < 0.5:
        gamma = float(rng.uniform(0.85, 1.18))
        arr = 255.0 * np.power(np.clip(arr, 0, 255) / 255.0, gamma)
    if rng.random() < 0.5:
        sat = float(rng.uniform(0.85, 1.15))
        luma = arr[..., 0] * 0.299 + arr[..., 1] * 0.587 + arr[..., 2] * 0.114
        arr = luma[..., None] + (arr - luma[..., None]) * sat
    if rng.random() < 0.5:
        arr = arr * rng.uniform(0.96, 1.04, size=(1, 1, 3)).astype(np.float32)
    if rng.random() < 0.25:
        blurred = Image.fromarray(arr.clip(0, 255).astype(np.uint8)).filter(
            ImageFilter.GaussianBlur(float(rng.uniform(0.2, 0.9))))
        arr = np.asarray(blurred, dtype=np.float32)
    if rng.random() < 0.5:
        arr = arr + rng.normal(0, float(rng.uniform(0.5, 5.0)), arr.shape).astype(np.float32)
    return _norm(arr.clip(0, 255), mode)


def eval_tensor(wide, mode='rgb', input_width=C.STRIP_W):
    rgb = C.count_input(wide, input_width)
    return _norm(rgb, mode)


def evaluate(model, items, device, mode='rgb', input_width=C.STRIP_W):
    model.eval()
    rows = []
    confusion = np.zeros((9, 9), dtype=np.int64)
    correct = occ_ok = total = board_exact = 0
    abs_err = 0.0
    with torch.no_grad():
        for item in items:
            batch = np.stack([eval_tensor(item["wide"][p], mode, input_width) for p in range(24)])
            x = torch.from_numpy(batch).to(device)
            logits = model(x)
            pred = logits.argmax(-1).cpu().numpy()
            truth = item["counts"]
            for p in range(24):
                a, b = int(pred[p]), int(truth[p])
                confusion[a, b] += 1
                correct += int(a == b)
                occ_ok += int((a > 0) == (b > 0))
                abs_err += abs(a - b)
            total += 24
            wrong = int((pred != truth).sum())
            board_exact += int(wrong == 0)
            rows.append({
                "source_id": item["source_id"], "timestamp_s": item["timestamp_s"],
                "pred": [int(v) for v in pred], "truth": [int(v) for v in truth],
                "wrong": wrong,
            })
    model.train()
    return {
        "frames": len(items),
        "board_exact": board_exact,
        "exact_rate": board_exact / max(1, len(items)),
        "count_acc": correct / max(1, total),
        "occupancy_acc": occ_ok / max(1, total),
        "mean_abs_err": abs_err / max(1, total),
        "confusion": confusion.tolist(),
    }, rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--steps", type=int, default=1800)
    ap.add_argument("--batch", type=int, default=96)
    ap.add_argument("--real-frac", type=float, default=0.5)
    ap.add_argument("--synth-only", action="store_true")
    ap.add_argument("--seed", type=int, default=979)
    ap.add_argument("--mode", choices=["rgb", "gray", "rgbg"], default="rgb")
    ap.add_argument("--lr", type=float, default=1.2e-3)
    ap.add_argument("--weight-decay", type=float, default=2e-4)
    ap.add_argument("--eval-every", type=int, default=300)
    ap.add_argument("--out", default=str(MODELS / "real-strip-count.pt"))
    ap.add_argument("--p22", action="store_true", help="also score pristine22 during training")
    ap.add_argument("--in-ch", type=int, default=0)
    ap.add_argument("--channel-drop", type=float, default=0.0)
    ap.add_argument("--input-width", type=int, choices=[12, 14, 16, 24], default=16)
    ap.add_argument("--dx-range", type=float, default=3.5)
    ap.add_argument("--init", default="")
    ap.add_argument("--arch", choices=["narrow", "wide"], default="narrow")
    args = ap.parse_args()

    seed = args.seed
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    device = torch.device("mps" if torch.backends.mps.is_available() else "cpu")
    print("device", device, flush=True)

    train_items = C.prepare_rows(C.REAL_CORPUS_LABELS)
    p22_items = C.prepare_rows(C.PRISTINE_LABELS)
    print("train frames", len(train_items), "p22 frames", len(p22_items), flush=True)

    real_pool = []
    for item in train_items:
        for p in range(24):
            real_pool.append((item["wide"][p], int(item["counts"][p])))
    print("real strips", len(real_pool), flush=True)

    in_ch = args.in_ch or {"rgb": 3, "gray": 1, "rgbg": 4}[args.mode]
    model = (StripCountWideNet(in_ch=in_ch) if args.arch == "wide" else StripCountNet(in_ch=in_ch)).to(device)
    if args.init:
        ckpt = torch.load(args.init, map_location="cpu")
        model.load_state_dict(ckpt.get("model", ckpt))
        print("init", args.init, flush=True)
    print("params", sum(p.numel() for p in model.parameters()), flush=True)
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=args.weight_decay)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=args.steps, eta_min=args.lr * 0.08)
    loss_fn = nn.CrossEntropyLoss(label_smoothing=0.04)
    rng = np.random.default_rng(seed)
    py_rng = random.Random(seed)

    def maybe_drop(x):
        if args.mode != 'rgbg' or args.channel_drop <= 0:
            return x
        r = py_rng.random()
        if r < args.channel_drop * 0.5:
            x = x.copy()
            x[:3] = 0.0
        elif r < args.channel_drop:
            x = x.copy()
            x[3] = 0.0
        return x

    def make_batch(size):
        xs = np.empty((size, in_ch, C.STRIP_H, args.input_width), dtype=np.float32)
        ys = np.empty(size, dtype=np.int64)
        for i in range(size):
            if (not args.synth_only) and py_rng.random() < args.real_frac:
                wide, label = real_pool[py_rng.randrange(len(real_pool))]
                xs[i] = maybe_drop(augment_wide(wide, rng, args.mode, args.input_width, args.dx_range))
            else:
                raw, label = S.synthetic_strip(rng, width=args.input_width)
                xs[i] = maybe_drop(_norm(raw, args.mode))
            ys[i] = label
        return xs, ys

    start = time.time()
    for step in range(1, args.steps + 1):
        xs, ys = make_batch(args.batch)
        x = torch.from_numpy(xs).to(device)
        y = torch.from_numpy(ys).to(device)
        logits = model(x)
        loss = loss_fn(logits, y)
        opt.zero_grad()
        loss.backward()
        opt.step()
        sched.step()
        if step % 50 == 0:
            acc = (logits.argmax(-1) == y).float().mean().item()
            print(f"step {step}/{args.steps} loss {loss.item():.4f} acc {acc:.3f} {time.time()-start:.1f}s", flush=True)
        if step % args.eval_every == 0 or step == args.steps:
            train_metrics, _ = evaluate(model, train_items, device, args.mode, args.input_width)
            print("train", json.dumps({k: train_metrics[k] for k in ("exact_rate", "count_acc", "occupancy_acc", "mean_abs_err")}), flush=True)
            if args.p22:
                p22_metrics, _ = evaluate(model, p22_items, device, args.mode, args.input_width)
                print("p22", json.dumps({k: p22_metrics[k] for k in ("exact_rate", "count_acc", "occupancy_acc", "mean_abs_err")}), flush=True)
            Path(args.out).parent.mkdir(parents=True, exist_ok=True)
            torch.save({"config": {"classes": 9, "hidden": 64, "in_ch": in_ch, "mode": args.mode, "input_width": args.input_width, "arch": args.arch}, "model": model.state_dict()}, args.out)

    final_train, train_rows = evaluate(model, train_items, device, args.mode, args.input_width)
    final_p22, p22_rows = evaluate(model, p22_items, device, args.mode, args.input_width)
    report = {"args": vars(args), "train": final_train, "p22": final_p22,
              "p22_rows": p22_rows, "train_rows": train_rows}
    out = Path(args.out).with_suffix(".json")
    out.write_text(json.dumps(report, indent=1))
    print("final p22", json.dumps({k: final_p22[k] for k in ("exact_rate", "count_acc", "occupancy_acc", "mean_abs_err")}), flush=True)
    print("report", out, flush=True)


if __name__ == "__main__":
    main()
