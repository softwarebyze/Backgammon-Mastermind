#!/usr/bin/env python3
"""Iter17 shared code: iter16 proposer, rectification, features.

No em dashes.
"""
import math
import os
import sys

import numpy as np
import torch
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
import sim16  # noqa: E402
from model16 import QuadNet, extract_peaks, order_quad, geometry_ok, corner_err  # noqa: E402,F401

torch.set_num_threads(2)
RECT_W, RECT_H = 120, 96


def load_proposer():
    model = QuadNet()
    ckpt = torch.load(os.path.join(ROOT, "iter16-corners",
                                   "model-iter16-best.pt"),
                      map_location="cpu", weights_only=False)
    model.load_state_dict(ckpt["state_dict"])
    model.eval()
    return model


def predict_native(model, arrs):
    """arrs: list of native RGB arrays. Returns proposer dicts with
    quad in native coords. Presence and peak recorded only."""
    out = []
    lbs, metas = [], []
    for arr in arrs:
        H, W = arr.shape[:2]
        lb, scale, ox, oy = sim16.letterbox(arr, 160)
        lbs.append(lb)
        metas.append((W, H, scale, ox, oy))
    with torch.no_grad():
        for i in range(0, len(lbs), 64):
            batch = np.stack(lbs[i:i + 64]).astype(np.float32) / 255.0
            x = torch.from_numpy(batch).permute(0, 3, 1, 2)
            x = torch.nn.functional.interpolate(
                x, size=96, mode="bilinear", align_corners=False)
            heat, pres = model(x)
            heat = heat.numpy()
            pres = torch.sigmoid(pres).numpy()
            for j in range(len(batch)):
                W, H, scale, ox, oy = metas[i + j]
                peaks = extract_peaks(heat[j])
                pred_lb = order_quad([(p[0], p[1]) for p in peaks])
                quad = [[float((px - ox) / scale),
                         float((py - oy) / scale)] for px, py in pred_lb]
                out.append(dict(
                    presence=float(pres[j]),
                    peak_min=float(min(p[2] for p in peaks)),
                    peak_mean=float(np.mean([p[2] for p in peaks])),
                    quad=quad, size=[int(W), int(H)],
                    geometry_ok=bool(geometry_ok(quad, W, H))))
    return out


def canonical_quad(quad):
    """Roll perimeter quad so the longer opposite-edge pair is the
    horizontal (top and bottom) pair."""
    q = np.array(quad, float)
    edges = [float(np.linalg.norm(q[(i + 1) % 4] - q[i]))
             for i in range(4)]
    if edges[0] + edges[2] >= edges[1] + edges[3]:
        return q
    return np.roll(q, 1, axis=0)


def rectify(arr, quad):
    """Warp predicted quad from native image to RECT_W x RECT_H."""
    q = canonical_quad(quad)
    dst = [(0, 0), (RECT_W - 1, 0), (RECT_W - 1, RECT_H - 1),
           (0, RECT_H - 1)]
    try:
        coeffs = sim16.persp_coeffs(dst, [tuple(p) for p in q])
        img = Image.fromarray(arr).transform(
            (RECT_W, RECT_H), Image.PERSPECTIVE, coeffs,
            resample=Image.BILINEAR, fillcolor=(114, 114, 114))
        return np.asarray(img)
    except Exception:
        return np.full((RECT_H, RECT_W, 3), 114, np.uint8)


def geom_features(quad, W, H):
    """Geometry-only scalars, roughly unit scale. No presence or
    peak information."""
    q = np.array(quad, float)
    edges = np.array([np.linalg.norm(q[(i + 1) % 4] - q[i])
                      for i in range(4)])
    edges = np.maximum(edges, 1e-6)
    area = 0.5 * abs(np.dot(q[:, 0], np.roll(q[:, 1], 1))
                     - np.dot(q[:, 1], np.roll(q[:, 0], 1)))
    long_pair = max(edges[0] + edges[2], edges[1] + edges[3])
    short_pair = min(edges[0] + edges[2], edges[1] + edges[3])
    return np.array([
        math.log(edges[0] / edges[2]),
        math.log(edges[1] / edges[3]),
        math.log(long_pair / max(short_pair, 1e-6)),
        area / float(W * H),
        edges.min() / max(W, H),
        edges.max() / max(W, H),
    ], np.float32)
