#!/usr/bin/env python3
"""Whole-board reader: shared CNN trunk + fixed-region pooling heads."""
import torch
import torch.nn as nn
import torch.nn.functional as F

import geometry as G


def ds_block(cin, cout, stride=1):
    return nn.Sequential(
        nn.Conv2d(cin, cin, 3, stride, 1, groups=cin, bias=False),
        nn.BatchNorm2d(cin),
        nn.ReLU(inplace=True),
        nn.Conv2d(cin, cout, 1, bias=False),
        nn.BatchNorm2d(cout),
        nn.ReLU(inplace=True),
    )


class RegionReader(nn.Module):
    """Pools a stride-8 feature map over the 24 canonical point boxes + bar."""

    def __init__(self, width=64, stride=8, bands=6, hidden=128):
        super().__init__()
        self.stride = stride
        self.bands = bands
        self.trunk = nn.Sequential(
            nn.InstanceNorm2d(3, affine=False),
            nn.Conv2d(3, 16, 3, 2, 1, bias=False), nn.BatchNorm2d(16), nn.ReLU(inplace=True),
            ds_block(16, 32, 2),
            ds_block(32, 48, 2),
            ds_block(48, width, 1),
            ds_block(width, width, 1),
        )
        self.grid = [(x0 / stride, y0 / stride, x1 / stride, y1 / stride)
                     for x0, y0, x1, y1 in G.REGION_BOXES]
        self.point_head = nn.Sequential(
            nn.Linear(width * bands, hidden), nn.ReLU(inplace=True), nn.Dropout(0.10),
            nn.Linear(hidden, G.N_CLASSES),
        )
        self.bar_head = nn.Sequential(
            nn.Linear(width * bands, hidden), nn.ReLU(inplace=True), nn.Dropout(0.10),
            nn.Linear(hidden, 2 * G.N_BAR_CLASSES),
        )

    def _pool(self, f, box):
        x0, y0, x1, y1 = box
        h, w = f.shape[-2:]
        ix0 = max(0, min(w - 1, int(round(x0))))
        iy0 = max(0, min(h - 1, int(round(y0))))
        ix1 = max(ix0 + 1, min(w, int(round(x1))))
        iy1 = max(iy0 + 1, min(h, int(round(y1))))
        crop = f[:, :, iy0:iy1, ix0:ix1]
        h = crop.shape[2]
        outs = []
        for i in range(self.bands):
            start = i * h // self.bands
            end = -((-(i + 1) * h) // self.bands)
            outs.append(crop[:, :, start:end, :].mean(dim=(2, 3)))
        return torch.stack(outs, dim=2).flatten(1)

    def forward(self, x):
        f = self.trunk(x)
        vecs = torch.stack([self._pool(f, b) for b in self.grid[:-1]], dim=1)
        point_logits = self.point_head(vecs)
        bar_vec = self._pool(f, self.grid[-1])
        bar_logits = self.bar_head(bar_vec).view(-1, 2, G.N_BAR_CLASSES)
        return point_logits, bar_logits
