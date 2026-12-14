#!/usr/bin/env python3
"""Torch datasets for the whole-board reader.

Both datasets emit the same tensors, so a model trained on synthetic frames can
be scored on broadcast frames without any glue code:

    image   float32 (3, H, W), scaled to [0, 1]
    points  int64 (24,) signed counts shifted by +15 (class index)
    bar     int64 (2,) positive/negative bar counts (classes 0..15)
    valid   bool (24,) False for points hidden by an occluder (synthetic only)
    bar_ok  bool scalar, False when the bar is occluded (synthetic only)
"""
import json
import os
import random

import numpy as np
import torch
from torch.utils.data import Dataset

from geometry import COUNT_OFFSET, warp_field

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
DATA = os.path.join(REPO, "data", "board-vision")


def _to_tensors(label, image):
    arr = np.asarray(image, dtype=np.float32) / 255.0
    x = torch.from_numpy(arr).permute(2, 0, 1).contiguous()
    pts = label["points"]
    points = torch.tensor([int(v) + COUNT_OFFSET for v in pts], dtype=torch.long)
    bar = torch.tensor([int(label["bar"]["positive"]),
                        int(label["bar"]["negative"])], dtype=torch.long)
    occluded = set(int(p) for p in label.get("occluded_points") or [])
    valid = torch.tensor([p not in occluded for p in range(1, 25)], dtype=torch.bool)
    bar_ok = torch.tensor(not label.get("occluded_bar"), dtype=torch.bool)
    return x, points, bar, valid, bar_ok


class SynthDataset(Dataset):
    def __init__(self, split="train", root=None, synthetic_root=None):
        self.dir = os.path.join(synthetic_root or os.path.join(DATA, "synth", "synth-v1"), split)
        labels_path = os.path.join(self.dir, f"labels-{split}-000.jsonl")
        self.rows = [json.loads(line) for line in open(labels_path) if line.strip()]

    def __len__(self):
        return len(self.rows)

    def __getitem__(self, i):
        label = self.rows[i]
        image = warp_field(os.path.join(self.dir, label["image"]), label["corners"])
        return _to_tensors(label, image)


class PristineDataset(Dataset):
    def __init__(self, manifest=None, frames_root=None, campaign=None):
        manifest = manifest or os.path.join(
            os.path.dirname(__file__), "..", "datasets", "pristine22.jsonl")
        frames_root = frames_root or os.path.join(DATA, "frames")
        rows = [json.loads(line) for line in open(manifest) if line.strip()]
        self.items = []
        for row in rows:
            if row.get("status") != "labeled":
                continue
            if campaign and row.get("campaign", "pristine22") != campaign:
                continue
            path = os.path.join(frames_root, row["source_id"],
                                f"frame_{int(row['timestamp_s']):05d}s.jpg")
            self.items.append((row, path))

    def __len__(self):
        return len(self.items)

    def __getitem__(self, i):
        row, path = self.items[i]
        image = warp_field(path, row["corners"])
        return _to_tensors(row, image)


class Augment:
    """Mild photometric jitter; never flips light/dark ordering."""

    def __init__(self, strength=0.12):
        self.s = strength

    def __call__(self, x):
        b = 1.0 + random.uniform(-self.s, self.s)
        c = 1.0 + random.uniform(-self.s, self.s)
        x = x * b
        mean = x.mean()
        x = (x - mean) * c + mean
        if random.random() < 0.5:
            x = x + torch.randn_like(x) * random.uniform(0.0, 0.02)
        return x.clamp_(0.0, 1.0)
