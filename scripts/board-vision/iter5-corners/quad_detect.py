#!/usr/bin/env python3
"""Perspective quad corner detection, iteration 5 prototype.

Extends the iter4/5 axis-aligned rectangle detector to a four-corner
quad for tilted boards. The rectangle detector runs first and its
rectangle initializes the quad; pattern search then moves the eight
corner coordinates to maximize the same combined score, with every
score component generalized from rectangle coordinates to bilinear
board coordinates (u across, v down):

- point-triangle template sampled at bilinear(u, v), where the
  template v comes from the rectangle form a + b * width / height
  with width and height the mean quad edge lengths
- bar strip, adjacent strips, left-right symmetry, and base rows in
  (u, v) space exactly as in corner_detect_v5.grid_parts
- side edge support sampled along the quad sides (horizontal
  gradient on top/bottom sides, vertical gradient on left/right;
  an approximation for strongly tilted sides)
- side contrast from inside and outside strips offset in u or v
- same geometry priors on mean edge lengths, which fight strong
  foreshortening somewhat; noted as a limitation
- optional checker-stack term at boundary rows in v

No labeled tilted frames exist in the 77-frame set (all manual quads
are axis-aligned), so evaluation is synthetic tilt applied to real
frames with known transformed corners, in perspective_eval.py. That
measures tilt recovery, not real phone-photo accuracy. Frames are
local only, never committed. No em dashes.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import corner_detect_v5 as C  # noqa: E402


def _bilinear(quad, u, v):
    """quad (4,2) TL TR BR BL; u, v arrays -> (x, y) arrays."""
    tl, tr, br, bl = quad
    top = tl + np.outer(u, tr - tl)
    bot = bl + np.outer(u, br - bl)
    p = top + v[:, None] * (bot - top)
    return p[:, 0], p[:, 1]


def _sample(frame, quad, u, v):
    x, y = _bilinear(quad, np.asarray(u, dtype=float), np.asarray(v, dtype=float))
    xi = np.clip(np.round(x).astype(int), 0, frame.w - 1)
    yi = np.clip(np.round(y).astype(int), 0, frame.h - 1)
    return frame.rgb[yi, xi]


def _edge_lengths(quad):
    tl, tr, br, bl = quad
    width = 0.5 * (np.linalg.norm(tr - tl) + np.linalg.norm(br - bl))
    height = 0.5 * (np.linalg.norm(bl - tl) + np.linalg.norm(br - tr))
    return float(width), float(height)


def grid_parts_quad(frame, quad):
    width, height = _edge_lengths(quad)
    u = C._TEMPLATE_PTS[:, 0].astype(float)
    v = C._TEMPLATE_PTS[:, 1] + C._TEMPLATE_PTS[:, 2] * width / height
    pix = _sample(frame, quad, u, v)
    centered = pix - pix.mean(axis=0)
    proj = C._TEMPLATE @ centered
    explained = float(proj @ proj)
    total = float((centered * centered).sum())
    r2 = explained / total if total > 0 else 0.0
    std = float(np.sqrt(explained / len(pix)))
    class_means = (C._CLASS_ONEHOT.T @ pix) / C._CLASS_COUNTS[:, None]
    resid = np.sqrt(((pix - class_means[C._TEMPLATE_CLASS]) ** 2).sum(axis=1))
    frac_close = float((resid < 35).mean())

    def strip(u0, u1):
        us = np.linspace(u0, u1, 5)
        vs = np.linspace(0.05, 0.95, 24)
        uu, vv = np.meshgrid(us, vs)
        return _sample(frame, quad, uu.ravel(), vv.ravel())

    bar = strip(0.482, 0.518)
    adjacent = np.vstack([strip(0.415, 0.455), strip(0.545, 0.585)])
    bar_std = float(bar.std(axis=0).mean())
    bar_contrast = float(np.linalg.norm(bar.mean(axis=0) - adjacent.mean(axis=0)))

    uu, vv = np.meshgrid(C._SYM_U, C._SYM_V)
    patch = _sample(frame, quad, uu.ravel(), vv.ravel()).reshape(
        len(C._SYM_V), len(C._SYM_U), 3)
    a = (patch - patch.mean(axis=(0, 1))).ravel()
    b = (patch[:, ::-1] - patch.mean(axis=(0, 1))).ravel()
    denom = float(np.sqrt((a @ a) * (b @ b)))
    symmetry = float(a @ b / denom) if denom > 0 else 0.0

    def base_std(v_top, v_bot):
        us, vals = [], []
        for vv_, flip in ((v_top, 1.0), (v_bot, -1.0)):
            for i, c in enumerate(C._CENTERS):
                us.append((c, vv_))
                vals.append(flip * (1.0 if i % 2 == 0 else -1.0))
            for m in C._MIDS:
                us.append((m, vv_))
                vals.append(0.0)
        us = np.array(us)
        vals = np.array(vals, dtype=np.float32)
        vals = vals - vals.mean()
        vals = vals / np.linalg.norm(vals)
        bpix = _sample(frame, quad, us[:, 0], us[:, 1])
        bpix = bpix - bpix.mean(axis=0)
        proj = vals @ bpix
        return float(np.sqrt(float(proj @ proj) / len(bpix)))

    base_inside = np.mean([base_std(0.025, 0.975), base_std(0.06, 0.94)])
    base_outside = base_std(-0.03, 1.03)
    return {"r2": r2, "std": std, "frac_close": frac_close,
            "base_inside": float(base_inside),
            "base_outside": float(base_outside),
            "bar_std": bar_std, "bar_contrast": bar_contrast,
            "symmetry": symmetry}


def _side_edge(frame, quad):
    t = np.linspace(0.02, 0.98, 48)
    vals = []
    for (p0, p1, gmap) in ((quad[0], quad[1], frame.h_map),
                           (quad[3], quad[2], frame.h_map),
                           (quad[0], quad[3], frame.v_map),
                           (quad[1], quad[2], frame.v_map)):
        pts = p0 + np.outer(t, p1 - p0)
        xi = np.clip(np.round(pts[:, 0]).astype(int), 0, frame.w - 1)
        yi = np.clip(np.round(pts[:, 1]).astype(int), 0, frame.h - 1)
        # max over a small perpendicular-ish neighborhood: offsets in
        # both axes, cheap dilation along the sampled line
        best = gmap[yi, xi]
        for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            best = np.maximum(best, gmap[np.clip(yi + dy, 0, frame.h - 1),
                                         np.clip(xi + dx, 0, frame.w - 1)])
        vals.append(float(best.mean()))
    return float(np.mean(vals))


def _bar_support(frame, quad):
    vs = np.linspace(0.02, 0.98, 48)
    best = 0.0
    for du in (-0.02, -0.01, 0.0, 0.01, 0.02):
        x, y = _bilinear(quad, np.full_like(vs, 0.5 + du), vs)
        xi = np.clip(np.round(x).astype(int), 0, frame.w - 1)
        yi = np.clip(np.round(y).astype(int), 0, frame.h - 1)
        vals = frame.v_map[yi, xi]
        for dx in (-2, 2):
            vals = np.maximum(vals, frame.v_map[yi, np.clip(xi + dx, 0, frame.w - 1)])
        best = max(best, float(vals.mean()))
    return best


def _side_contrast(frame, quad):
    def strip_mean(u0, u1, v0, v1):
        uu, vv = np.meshgrid(np.linspace(u0, u1, 24), np.linspace(v0, v1, 6))
        return _sample(frame, quad, uu.ravel(), vv.ravel()).mean(axis=0)

    pairs = [
        (strip_mean(0.01, 0.04, 0.05, 0.95), strip_mean(-0.04, -0.01, 0.05, 0.95)),
        (strip_mean(0.96, 0.99, 0.05, 0.95), strip_mean(1.01, 1.04, 0.05, 0.95)),
        (strip_mean(0.05, 0.95, 0.01, 0.04), strip_mean(0.05, 0.95, -0.04, -0.01)),
        (strip_mean(0.05, 0.95, 0.96, 0.99), strip_mean(0.05, 0.95, 1.01, 1.04)),
    ]
    return float(np.mean([min(float(np.linalg.norm(i - o)), 90.0) for i, o in pairs]))


def _stack_term_quad(frame, quad):
    width, height = _edge_lengths(quad)
    dv = 0.078 * width / height
    ks = np.arange(1, 6, dtype=float)
    us = np.tile(C._CENTERS, 20)
    vs = np.concatenate([np.repeat(ks * dv, 12), np.repeat(1 - ks * dv, 12),
                         np.repeat((ks + 0.5) * dv, 12),
                         np.repeat(1 - (ks + 0.5) * dv, 12)])
    x, y = _bilinear(quad, us, vs)
    xi = np.clip(np.round(x).astype(int), 0, frame.w - 1)
    yi = np.clip(np.round(y).astype(int), 0, frame.h - 1)
    vals = frame.h_map[yi, xi].reshape(4, -1).mean(axis=1)
    return float(vals[:2].mean() - vals[2:].mean())


def quad_score(frame, quad):
    quad = np.asarray(quad, dtype=float)
    width, height = _edge_lengths(quad)
    if width < 0.30 * frame.w or height < 0.42 * frame.h:
        return -1e9, {}
    if (quad[:, 0].min() < -8 or quad[:, 1].min() < -8
            or quad[:, 0].max() > frame.w + 8 or quad[:, 1].max() > frame.h + 8):
        return -1e9, {}
    gp = grid_parts_quad(frame, quad)
    edge = _side_edge(frame, quad)
    bar = _bar_support(frame, quad)
    contrast = _side_contrast(frame, quad)
    W = C.WEIGHTS
    stack = _stack_term_quad(frame, quad) if W["W_STACK"] != 0.0 else None
    aspect = width / height
    score = (W["W_TEMPLATE_R2"] * gp["r2"] + W["W_TEMPLATE_STD"] * min(gp["std"], 45.0)
             + W["W_EDGE"] * edge + W["W_BAR"] * bar
             + W["W_SIDE_CONTRAST"] * contrast
             + W["W_BAR_CONTRAST"] * min(gp["bar_contrast"], 80.0)
             - W["W_BAR_STD"] * gp["bar_std"]
             + W["W_SYMMETRY"] * gp["symmetry"]
             + W["W_FRAC_CLOSE"] * gp["frac_close"]
             + W["W_BASE_INSIDE"] * min(gp["base_inside"], 40.0)
             - W["W_BASE_OUTSIDE"] * min(gp["base_outside"], 40.0)
             + (W["W_STACK"] * stack if stack is not None else 0.0)
             - W["W_ASPECT"] * np.log(aspect / C.ASPECT_CENTER) ** 2
             - W["W_HEIGHT_FRAC"] * (height / frame.h - C.HEIGHT_FRAC_CENTER) ** 2
             - W["W_WIDTH_FRAC"] * (width / frame.w - C.WIDTH_FRAC_CENTER) ** 2)
    parts = {"edge": edge, "bar": bar, "contrast": contrast,
             "aspect": float(aspect), "stack": stack, **gp}
    return float(score), parts


def refine_quad(frame, quad):
    """Pattern search over the 8 corner coordinates plus joint moves."""
    quad = np.asarray(quad, dtype=float).copy()
    best, _ = quad_score(frame, quad)
    for step in (16, 8, 4, 2):
        improved, rounds = True, 0
        while improved and rounds < 3:
            improved, rounds = False, rounds + 1
            moves = []
            for corner in range(4):
                for axis in range(2):
                    for delta in (-step, step):
                        m = np.zeros((4, 2)); m[corner, axis] = delta; moves.append(m)
            for axis in range(2):
                for delta in (-step, step):
                    m = np.zeros((4, 2)); m[:, axis] = delta; moves.append(m)
            centroid = quad.mean(axis=0)
            for factor in (1.0 + step / 300.0, 1.0 - step / 300.0):
                moves.append((quad - centroid) * (factor - 1.0))
            for m in moves:
                trial = quad + m
                score, _ = quad_score(frame, trial)
                if score > best + 1e-6:
                    quad, best = trial, score
                    improved = True
    return quad, best


def detect_quad(path, weights=None, return_info=False):
    """Rect detector init, then quad refinement. Corners in original px."""
    C.set_weights(weights)
    frame = path if isinstance(path, C._Frame) else C._Frame(path)
    corners, rect_score, info = C.detect_corners(frame, weights=weights,
                                                 return_info=True)
    l, t, r, b = info["rect_work"]
    quad0 = np.array([(l, t), (r, t), (r, b), (l, b)], dtype=float)
    quad, score = refine_quad(frame, quad0)
    inv = 1.0 / frame.scale
    corners_q = [(float(x * inv), float(y * inv)) for x, y in quad]
    if return_info:
        return corners_q, score, {"rect_corners": corners,
                                  "rect_score": rect_score,
                                  "quad_work": quad.tolist()}
    return corners_q, score
