#!/usr/bin/env python3
"""Iter16 direct quad detector: corner heatmap plus presence logit.

Unordered corner heatmap at stride 4 (40x40 for 160 input), peaks
extracted with NMS and sub-cell centroid refinement, ordered by
angle around centroid (clockwise in image coordinates). Presence
logit gates harm controls. No em dashes.
"""
import math

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


def conv(cin, cout, stride=1):
    return nn.Sequential(
        nn.Conv2d(cin, cout, 3, stride=stride, padding=1, bias=False),
        nn.BatchNorm2d(cout), nn.ReLU(inplace=True))


class QuadNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.stem = nn.Sequential(
            nn.Conv2d(3, 12, 5, stride=2, padding=2, bias=False),
            nn.BatchNorm2d(12), nn.ReLU(inplace=True),
            conv(12, 12))
        self.down1 = nn.Sequential(conv(12, 24, 2), conv(24, 24))
        self.down2 = nn.Sequential(conv(24, 48, 2), conv(48, 48))
        self.down3 = nn.Sequential(conv(48, 72, 2), conv(72, 72))
        self.up = nn.Sequential(conv(72 + 48, 48), conv(48, 36))
        self.skip = conv(24, 36)
        self.heat = nn.Conv2d(36, 1, 1)
        # Spatial completeness head: at 96 input the encoder output
        # is 6x6, so flattening keeps where board evidence sits,
        # which a global-mean linear head cannot use to tell a
        # complete board from a partial or cropped one.
        self.presence_conv = nn.Sequential(conv(72, 32))
        self.presence = nn.Sequential(
            nn.Flatten(), nn.Linear(32 * 6 * 6, 64), nn.ReLU(inplace=True),
            nn.Linear(64, 1))
        nn.init.constant_(self.heat.bias, -4.0)

    def forward(self, x):
        a = self.stem(x)          # 80
        b = self.down1(a)         # 40
        c = self.down2(b)         # 20
        d = self.down3(c)         # 10
        up = F.interpolate(d, size=c.shape[-2:], mode="bilinear",
                           align_corners=False)
        up = self.up(torch.cat([up, c], dim=1))   # 20
        up = F.interpolate(up, size=b.shape[-2:], mode="bilinear",
                           align_corners=False)
        heat = self.heat(up + self.skip(b))
        pres = self.presence(self.presence_conv(d)).squeeze(1)
        return heat.squeeze(1), pres


def extract_peaks(heat_logit, nms_radius=3, top=4):
    """heat_logit: GxG numpy. Returns list of (x, y, score) in
    160-space coordinates, score is sigmoid of peak logit."""
    h = heat_logit.copy()
    peaks = []
    for _ in range(top):
        idx = int(np.argmax(h))
        y, x = divmod(idx, h.shape[1])
        score = 1.0 / (1.0 + math.exp(-float(h[y, x])))
        # Sub-cell centroid in 5x5 window, weights sigmoid^6.
        G = h.shape[0]
        x0, x1 = max(0, x - 2), min(G, x + 3)
        y0, y1 = max(0, y - 2), min(G, y + 3)
        win = 1.0 / (1.0 + np.exp(-h[y0:y1, x0:x1].astype(np.float64)))
        w = win ** 6
        ys, xs = np.mgrid[y0:y1, x0:x1]
        cx = float((w * (xs + 0.5)).sum() / w.sum())
        cy = float((w * (ys + 0.5)).sum() / w.sum())
        peaks.append((cx * 160.0 / G, cy * 160.0 / G, score))
        yy, xx = np.mgrid[0:G, 0:G]
        h[(xx - x) ** 2 + (yy - y) ** 2 <= nms_radius ** 2] = -1e9
    return peaks


def order_quad(points):
    pts = np.array(points, float)
    c = pts.mean(axis=0)
    ang = np.arctan2(pts[:, 1] - c[1], pts[:, 0] - c[0])
    return pts[np.argsort(ang)]


def geometry_ok(quad, W, H):
    q = np.array(quad, float)
    if len(q) != 4:
        return False
    crosses = []
    for i in range(4):
        e1 = q[(i + 1) % 4] - q[i]
        e2 = q[(i + 2) % 4] - q[(i + 1) % 4]
        crosses.append(e1[0] * e2[1] - e1[1] * e2[0])
    if not (all(v > 0 for v in crosses) or all(v < 0 for v in crosses)):
        return False
    area = 0.5 * abs(np.dot(q[:, 0], np.roll(q[:, 1], 1))
                     - np.dot(q[:, 1], np.roll(q[:, 0], 1)))
    if not (0.03 <= area / (W * H) <= 0.92):
        return False
    edges = [float(np.linalg.norm(q[(i + 1) % 4] - q[i])) for i in range(4)]
    if min(edges) < 0.07 * max(W, H):
        return False
    if max(edges) / max(min(edges), 1e-9) > 3.1:
        return False
    for a, b in ((0, 2), (1, 3)):
        r = edges[a] / max(edges[b], 1e-9)
        if not (0.32 <= r <= 3.1):
            return False
    if (q[:, 0].min() < -0.01 * W or q[:, 0].max() > 1.01 * W
            or q[:, 1].min() < -0.01 * H or q[:, 1].max() > 1.01 * H):
        return False
    return True


def corner_err(pred, truth):
    """Mean per-corner px minimized over perimeter rotations."""
    p = np.array(pred, float)
    t = np.array(truth, float)
    errs = [float(np.sqrt(((p - np.roll(t, k, axis=0)) ** 2)
                          .sum(1)).mean()) for k in range(4)]
    return min(errs)
