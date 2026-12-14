#!/usr/bin/env python3
"""Quad refinement of a reranker rectangle, iter10.

Works in canonical landscape orientation (portrait frames rotated
90 degrees clockwise, as iter9), where the quad is TL TR BR BL and
the u axis runs along the 12 points. Objective, all structural and
color-geometry invariant:

- 3-class triangle template eta-squared sampled through the quad
  homography (generalizes iter9 candidate_features rect sampling),
  best over triangle lengths, plus frac-within-30 of class medians.
- Base-row and tip-row eta-squared.
- Side edge support: perpendicular gradient along each side plus
  inside-versus-outside contrast (generalizes iter9 refine.py).
- Bar band: gradient support at u = 0.5 +- 0.035 and band contrast.
- Weak geometry prior on aspect and a movement penalty from the
  initial rectangle, with a hard per-corner bound, so refinement
  cannot wander to a tray or case edge on a catastrophic pick.

Pattern search over corner moves, side moves, trapezoid moves
(far or near edge symmetric shrink/expand along u, the perspective
degree of freedom a rectangle lacks), scale and translation.
Multi-start from trapezoid seeds. Weights and bounds are selected
on simulation scenes only (sim_eval.py); no real frame is fit.
No em dashes.
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "iter9-corners"))
from candidate_features import CENTERS, MIDS, _TEMPLATES, _eta2  # noqa: E402


class CanonImg:
    """Canonical-orientation image at working width, with gradients."""

    def __init__(self, path_or_array, work_width=720):
        if isinstance(path_or_array, str):
            im = Image.open(path_or_array).convert("RGB")
        else:
            im = Image.fromarray(np.asarray(path_or_array).astype(np.uint8))
        self.orig_w, self.orig_h = im.size
        self.portrait = self.orig_w < self.orig_h
        if self.portrait:
            im = im.transpose(Image.ROTATE_270)  # 90 deg clockwise
        self.canon_w, self.canon_h = im.size
        self.scale = work_width / self.canon_w
        small = im.resize((work_width,
                           max(1, int(round(self.canon_h * self.scale)))))
        self.rgb = np.asarray(small).astype(np.float32)
        self.h, self.w = self.rgb.shape[:2]
        gray = self.rgb.mean(axis=2)
        gx = np.zeros_like(gray)
        gy = np.zeros_like(gray)
        gx[:, 1:-1] = gray[:, 2:] - gray[:, :-2]
        gy[1:-1, :] = gray[2:, :] - gray[:-2, :]
        self.gx = np.minimum(np.abs(gx), 70.0)
        self.gy = np.minimum(np.abs(gy), 70.0)

    def to_canon_work(self, quad_orig):
        """Original px quad (iter9 order) to canonical working px."""
        q = np.array(quad_orig, float)
        if self.portrait:
            # inverse of back(): canon (x, y) from orig (y, H-1-x) form;
            # orig point (ox, oy) came from canon (H-1-oy, ox)
            q = np.stack([self.orig_h - 1 - q[:, 1], q[:, 0]], axis=1)
        return q * self.scale

    def to_orig(self, quad_work):
        q = np.array(quad_work, float) / self.scale
        if self.portrait:
            q = np.stack([q[:, 1], self.orig_h - 1 - q[:, 0]], axis=1)
        return [(float(x), float(y)) for x, y in q]

    def sample(self, pts, arr):
        xi = np.clip(np.round(pts[:, 0]).astype(int), 0, self.w - 1)
        yi = np.clip(np.round(pts[:, 1]).astype(int), 0, self.h - 1)
        return arr[yi, xi]


def homography(quad):
    """Map unit square (u, v) to quad TL TR BR BL working px."""
    src = np.array([[0, 0], [1, 0], [1, 1], [0, 1]], float)
    A, b = [], []
    for (u, v), (x, y) in zip(src, quad):
        A.append([u, v, 1, 0, 0, 0, -u * x, -v * x])
        b.append(x)
        A.append([0, 0, 0, u, v, 1, -u * y, -v * y])
        b.append(y)
    h = np.linalg.solve(np.array(A), np.array(b))
    return np.array([[h[0], h[1], h[2]], [h[3], h[4], h[5]],
                     [h[6], h[7], 1.0]])


def warp_pts(H, uv):
    uv = np.asarray(uv, float)
    p = np.concatenate([uv, np.ones((len(uv), 1))], axis=1) @ H.T
    return p[:, :2] / p[:, 2:3]


# Objective weights, selected on simulation (sim_eval.py grid).
DEFAULT_W = dict(eta=3.0, frac=1.0, base=0.8, tip=0.5, edge=1.0,
                 contrast=0.35, bar=0.5, aspect=0.15, move=0.6)


def quad_objective(img, quad, quad0, weights=DEFAULT_W):
    quad = np.asarray(quad, float)
    long_e = (np.linalg.norm(quad[1] - quad[0])
              + np.linalg.norm(quad[2] - quad[3])) / 2
    short_e = (np.linalg.norm(quad[3] - quad[0])
               + np.linalg.norm(quad[2] - quad[1])) / 2
    if long_e < 60 or short_e < 40:
        return -1e9, {}
    try:
        H = homography(quad)
    except np.linalg.LinAlgError:
        return -1e9, {}
    # Template eta2 over triangle lengths.
    best = (0.0, 0.0)
    for tri_v, (pts, cls) in _TEMPLATES.items():
        pix = img.sample(warp_pts(H, pts), img.rgb)
        eta, frac, _sep = _eta2(pix, cls)
        if eta > best[0]:
            best = (eta, frac)
    eta2, frac30 = best
    us = np.concatenate([CENTERS, MIDS])
    cls_tip = np.array([1 if i % 2 == 0 else 2 for i in range(12)]
                       + [0] * len(MIDS))
    cls2 = np.concatenate([cls_tip, cls_tip])
    base_pix = img.sample(warp_pts(H, np.vstack([
        np.stack([us, np.full_like(us, 0.045)], 1),
        np.stack([us, np.full_like(us, 0.955)], 1)])), img.rgb)
    base_eta, _, _ = _eta2(base_pix, cls2)
    tip_pix = img.sample(warp_pts(H, np.vstack([
        np.stack([us, np.full_like(us, 0.38)], 1),
        np.stack([us, np.full_like(us, 0.62)], 1)])), img.rgb)
    tip_eta, _, _ = _eta2(tip_pix, cls2)
    # Side edge support and contrast.
    center = quad.mean(axis=0)
    t = np.linspace(0.04, 0.96, 44)
    edge_tot, con_tot = 0.0, 0.0
    for i in range(4):
        p0, p1 = quad[i], quad[(i + 1) % 4]
        edge = p1 - p0
        length = np.linalg.norm(edge)
        normal = np.array([-edge[1], edge[0]]) / length
        if np.dot(normal, center - (p0 + p1) / 2) < 0:
            normal = -normal
        pts = p0 + np.outer(t, edge)
        g = (abs(normal[1]) * img.sample(pts, img.gy)
             + abs(normal[0]) * img.sample(pts, img.gx))
        for off in (-2.0, 2.0):
            g = np.maximum(g, abs(normal[1])
                           * img.sample(pts + off * normal, img.gy)
                           + abs(normal[0])
                           * img.sample(pts + off * normal, img.gx))
        edge_tot += float(np.mean(np.minimum(g, 55.0))) / 55.0
        inside = img.sample(pts + 6.0 * normal, img.rgb).mean(axis=0)
        outside = img.sample(pts - 6.0 * normal, img.rgb).mean(axis=0)
        con_tot += min(float(np.linalg.norm(inside - outside)), 90.0) / 90.0
    edge_s, con_s = edge_tot / 4, con_tot / 4
    # Bar band gradient and contrast at u near 0.5.
    vs = np.linspace(0.03, 0.97, 40)
    bar_g = 0.0
    for du in (-0.035, 0.035):
        pts = warp_pts(H, np.stack([np.full_like(vs, 0.5 + du), vs], 1))
        # gradient component along u: approximate with gx/gy mix by
        # local u direction
        du_vec = warp_pts(H, [[0.51, 0.5]])[0] - warp_pts(H, [[0.49, 0.5]])[0]
        du_vec = du_vec / (np.linalg.norm(du_vec) + 1e-9)
        bar_g += float((abs(du_vec[0]) * img.sample(pts, img.gx)
                        + abs(du_vec[1]) * img.sample(pts, img.gy)).mean())
    bar_s = min(bar_g / 2, 55.0) / 55.0
    # Geometry and movement priors.
    aspect = long_e / short_e
    aspect_pen = abs(np.log(aspect / 0.95))  # foreshortened ok, weak
    move = float(np.sqrt(((quad - quad0) ** 2).sum(1)).mean()) / long_e
    w = weights
    score = (w["eta"] * eta2 + w["frac"] * frac30 + w["base"] * base_eta
             + w["tip"] * tip_eta + w["edge"] * edge_s
             + w["contrast"] * con_s + w["bar"] * bar_s
             - w["aspect"] * aspect_pen - w["move"] * move)
    parts = dict(eta2=round(float(eta2), 4), frac30=round(float(frac30), 4),
                 base_eta=round(float(base_eta), 4),
                 tip_eta=round(float(tip_eta), 4),
                 edge=round(float(edge_s), 4),
                 contrast=round(float(con_s), 4),
                 bar=round(float(bar_s), 4),
                 aspect=round(float(aspect), 3),
                 move_frac=round(float(move), 4))
    return float(score), parts


def _moves(quad, step):
    """Pattern-search move set at a step size (working px)."""
    moves = []
    center = quad.mean(axis=0)
    u_vec = ((quad[1] - quad[0]) + (quad[2] - quad[3])) / 2
    u_vec = u_vec / np.linalg.norm(u_vec)
    v_vec = ((quad[3] - quad[0]) + (quad[2] - quad[1])) / 2
    v_vec = v_vec / np.linalg.norm(v_vec)
    for corner in range(4):
        for vec in (u_vec, v_vec):
            for s in (-step, step):
                m = np.zeros((4, 2))
                m[corner] = s * vec
                moves.append(m)
    for i in range(4):  # side offsets along v or u normal-ish
        vec = v_vec if i in (0, 2) else u_vec
        for s in (-step, step):
            m = np.zeros((4, 2))
            m[i] += s * vec
            m[(i + 1) % 4] += s * vec
            moves.append(m)
    # Trapezoid: shrink/expand far edge (1,2) or near edge (0,3)
    # symmetrically along v (points axis). In canonical orientation
    # the far edge is the right edge; perspective foreshortening
    # makes it shorter along v than the near edge. This is the
    # perspective degree of freedom a rectangle lacks.
    for a, b in ((1, 2), (0, 3)):
        for s in (-step, step):
            m = np.zeros((4, 2))
            m[a] += s * v_vec
            m[b] -= s * v_vec
            moves.append(m)
    # Scale about center and translation.
    for s in (-step, step):
        moves.append((quad - center) * (s / max(
            np.linalg.norm(quad[1] - quad[0]), 1.0)))
        for vec in (u_vec, v_vec):
            moves.append(np.tile(s * vec, (4, 1)))
    return moves


def refine_quad10(path_or_array, corners_orig, weights=DEFAULT_W,
                  max_move_frac=0.16, seeds=(0.0, 0.05, 0.10, -0.05)):
    """Refine initial quad (original px, iter9 order) to a quad.

    seeds: far-edge symmetric shrink fractions of the v extent
    tried as multi-starts (positive shrinks the far/right edge
    along v, perspective prior for end-on views; both signs are
    tried and the objective decides). Returns (corners, info).
    """
    img = CanonImg(path_or_array)
    quad0 = img.to_canon_work(corners_orig)
    long_e = (np.linalg.norm(quad0[1] - quad0[0])
              + np.linalg.norm(quad0[2] - quad0[3])) / 2
    max_move = max_move_frac * long_e
    v_vec = ((quad0[3] - quad0[0]) + (quad0[2] - quad0[1])) / 2
    v_len = np.linalg.norm(v_vec)
    v_vec = v_vec / v_len
    best_overall = None
    for seed in seeds:
        quad = quad0.copy()
        if seed != 0.0:
            quad[1] += seed * v_len * v_vec
            quad[2] -= seed * v_len * v_vec
        best, parts = quad_objective(img, quad, quad0, weights)
        for step_frac in (0.045, 0.025, 0.012, 0.006, 0.003):
            step = step_frac * long_e
            improved, rounds = True, 0
            while improved and rounds < 4:
                improved, rounds = False, rounds + 1
                for m in _moves(quad, step):
                    trial = quad + m
                    if np.abs(trial - quad0).max() > max_move:
                        continue
                    # keep quad convex-ish: signed areas same sign
                    areas = []
                    for i in range(4):
                        a = trial[i] - trial[(i - 1) % 4]
                        b = trial[(i + 1) % 4] - trial[i]
                        areas.append(a[0] * b[1] - a[1] * b[0])
                    if min(areas) <= 0:
                        continue
                    score, _ = quad_objective(img, trial, quad0, weights)
                    if score > best + 1e-6:
                        quad, best = trial, score
                        improved = True
        _s, parts = quad_objective(img, quad, quad0, weights)
        if best_overall is None or best > best_overall[0]:
            best_overall = (best, quad, seed, parts)
    score0, parts0 = quad_objective(img, quad0, quad0, weights)
    best, quad, seed, parts = best_overall
    # Accept refinement only if objective improves by a margin;
    # otherwise keep the rectangle (gate against wandering).
    accepted = bool(best > score0 + 0.02)
    out_quad = quad if accepted else quad0
    info = dict(objective_rect=round(float(score0), 4),
                objective_quad=round(float(best), 4),
                objective_gain=round(float(best - score0), 4),
                seed=seed, accepted=accepted,
                parts_rect=parts0, parts_quad=parts,
                displacement_px_orig=round(float(
                    np.sqrt(((out_quad - quad0) ** 2).sum(1)).mean()
                    / img.scale), 1))
    return img.to_orig(out_quad), info


def nonrectangularity(quad):
    """Deviation from best-fit rectangle in quad own orientation,
    normalized by mean long edge. Orientation-correct definition
    (iter9 RESULTS); do not use the iter8 axis-aligned one."""
    q = np.array(quad, float)
    c = q.mean(axis=0)
    u = ((q[1] - q[0]) + (q[2] - q[3])) / 2
    v = ((q[3] - q[0]) + (q[2] - q[1])) / 2
    width, height = np.linalg.norm(u), np.linalg.norm(v)
    uh, vh = u / width, v / height
    # rect corners in same order as q: q0=-u/2-v/2 etc. only valid
    # when q order is TL TR BR BL in its own frame; for portrait
    # iter9 order, u is the short axis. Use edge-mean frame either
    # way: rect_q built from signed combos matching q positions.
    rect = np.array([c - u / 2 - v / 2, c + u / 2 - v / 2,
                     c + u / 2 + v / 2, c - u / 2 + v / 2])
    # If q order is rotated (portrait), rect order is rotated too;
    # take min over cyclic shifts.
    errs = []
    for s in range(4):
        r = np.roll(rect, s, axis=0)
        errs.append(np.sqrt(((q - r) ** 2).sum(1)).mean())
    return float(min(errs) / max(width, height))


def rect_approx(quad):
    """Best-fit rectangle sharing centroid and mean edge vectors,
    returned in the same corner order as the input quad."""
    q = np.array(quad, float)
    c = q.mean(axis=0)
    u = ((q[1] - q[0]) + (q[2] - q[3])) / 2
    v = ((q[3] - q[0]) + (q[2] - q[1])) / 2
    rect = np.array([c - u / 2 - v / 2, c + u / 2 - v / 2,
                     c + u / 2 + v / 2, c - u / 2 + v / 2])
    # Choose cyclic shift closest to q so order matches input.
    best = min(range(4), key=lambda s: float(
        ((q - np.roll(rect, s, axis=0)) ** 2).sum()))
    return [tuple(p) for p in np.roll(rect, best, axis=0)]


# Constrained perspective refinement (v2). Per-corner pattern
# search (v1 above) chases tray and case edges and eta2 rises
# with excessive shrink on real frames; oracle-rect start went
# 17.8 to 63 px mean. v2 parameterizes only the perspective and
# similarity degrees of freedom: far/near edge shrink along v,
# scale, translation, shear. 7 parameters, hard bounds.
PARAM_BOUNDS = dict(far_shrink=(-0.03, 0.13), near_shrink=(-0.03, 0.08),
                    scale_u=(0.95, 1.05), scale_v=(0.95, 1.05),
                    trans_u=(-0.04, 0.04), trans_v=(-0.04, 0.04),
                    shear=(-0.05, 0.05))
PARAM0 = dict(far_shrink=0.0, near_shrink=0.0, scale_u=1.0,
              scale_v=1.0, trans_u=0.0, trans_v=0.0, shear=0.0)


def apply_params(quad0, params):
    q = np.array(quad0, float)
    center = q.mean(axis=0)
    u_vec = ((q[1] - q[0]) + (q[2] - q[3])) / 2
    u_len = np.linalg.norm(u_vec)
    u_vec = u_vec / u_len
    v_vec = ((q[3] - q[0]) + (q[2] - q[1])) / 2
    v_len = np.linalg.norm(v_vec)
    v_vec = v_vec / v_len
    # Coordinates in (u, v) frame relative to center, in px.
    rel = q - center
    cu = rel @ u_vec
    cv = rel @ v_vec
    cu = cu * params["scale_u"] + params["trans_u"] * u_len
    cv = cv * params["scale_v"] + params["trans_v"] * v_len
    # Far edge corners are indices 1, 2 (positive u side in
    # canonical orientation); near edge 0, 3.
    for i in (1, 2):
        cv[i] -= np.sign(cv[i]) * params["far_shrink"] * v_len / 2
        cu[i] += params["shear"] * u_len
    for i in (0, 3):
        cv[i] -= np.sign(cv[i]) * params["near_shrink"] * v_len / 2
    return center + np.outer(cu, u_vec) + np.outer(cv, v_vec)


def refine_quad_constrained(path_or_array, corners_orig,
                            weights=None, accept_margin=0.02):
    if weights is None:
        weights = dict(DEFAULT_W, move=2.0)
    img = CanonImg(path_or_array)
    quad0 = img.to_canon_work(corners_orig)
    params = dict(PARAM0)
    best, _ = quad_objective(img, apply_params(quad0, params),
                             quad0, weights)
    steps = dict(far_shrink=0.03, near_shrink=0.02, scale_u=0.015,
                 scale_v=0.015, trans_u=0.012, trans_v=0.012,
                 shear=0.015)
    for _round in range(6):
        improved = False
        for key, step in steps.items():
            for s in (-step, step):
                trial = dict(params)
                lo, hi = PARAM_BOUNDS[key]
                trial[key] = float(np.clip(params[key] + s, lo, hi))
                if trial[key] == params[key]:
                    continue
                score, _ = quad_objective(
                    img, apply_params(quad0, trial), quad0, weights)
                if score > best + 1e-6:
                    params, best = trial, score
                    improved = True
        if not improved:
            steps = {k: v / 2 for k, v in steps.items()}
            if max(steps.values()) < 0.002:
                break
    quad = apply_params(quad0, params)
    score0, parts0 = quad_objective(img, quad0, quad0, weights)
    _s, parts = quad_objective(img, quad, quad0, weights)
    accepted = bool(best > score0 + accept_margin)
    out_quad = quad if accepted else quad0
    info = dict(objective_rect=round(float(score0), 4),
                objective_quad=round(float(best), 4),
                objective_gain=round(float(best - score0), 4),
                params={k: round(float(v), 4)
                        for k, v in params.items()},
                accepted=accepted, parts_rect=parts0,
                parts_quad=parts,
                displacement_px_orig=round(float(
                    np.sqrt(((out_quad - quad0) ** 2).sum(1)).mean()
                    / img.scale), 1))
    return img.to_orig(out_quad), info


# Side-line fitting (v3). Each side line is searched over angle
# and normal offset maximizing perpendicular gradient support
# (trimmed mean, resisting occlusion) plus inside-outside
# contrast, with a prior penalty on angle and offset. Corners
# are line intersections. This targets the field boundary lines
# directly instead of the checker-occluded triangle template.
def _side_score(img, p0, p1, center):
    edge = p1 - p0
    length = np.linalg.norm(edge)
    if length < 40:
        return -1e9
    normal = np.array([-edge[1], edge[0]]) / length
    if np.dot(normal, center - (p0 + p1) / 2) < 0:
        normal = -normal
    t = np.linspace(0.05, 0.95, 48)
    pts = p0 + np.outer(t, edge)
    g = (abs(normal[1]) * img.sample(pts, img.gy)
         + abs(normal[0]) * img.sample(pts, img.gx))
    for off in (-2.0, 2.0):
        g = np.maximum(g, abs(normal[1])
                       * img.sample(pts + off * normal, img.gy)
                       + abs(normal[0])
                       * img.sample(pts + off * normal, img.gx))
    g = np.minimum(g, 55.0) / 55.0
    # Trimmed mean: drop weakest quarter (occlusion, hands).
    g_sorted = np.sort(g)
    edge_s = float(g_sorted[len(g) // 4:].mean())
    inside = img.sample(pts + 6.0 * normal, img.rgb).mean(axis=0)
    outside = img.sample(pts - 6.0 * normal, img.rgb).mean(axis=0)
    con_s = min(float(np.linalg.norm(inside - outside)), 90.0) / 90.0
    return edge_s + 0.35 * con_s


def _line_intersect(p0, d0, p1, d1):
    A = np.stack([d0, -d1], axis=1)
    if abs(np.linalg.det(A)) < 1e-9:
        return (p0 + p1) / 2
    t = np.linalg.solve(A, p1 - p0)
    return p0 + t[0] * d0


def refine_quad_sidelines(path_or_array, corners_orig,
                          angle_pen=1.5, offset_pen=2.0,
                          max_angle=0.14, max_offset_frac=0.07):
    img = CanonImg(path_or_array)
    quad0 = img.to_canon_work(corners_orig)
    center = quad0.mean(axis=0)
    extent = max(np.linalg.norm(quad0[1] - quad0[0]),
                 np.linalg.norm(quad0[3] - quad0[0]))
    lines = []
    side_info = []
    for i in range(4):
        p0, p1 = quad0[i], quad0[(i + 1) % 4]
        mid = (p0 + p1) / 2
        direction = (p1 - p0) / np.linalg.norm(p1 - p0)
        normal = np.array([-direction[1], direction[0]])
        if np.dot(normal, center - mid) < 0:
            normal = -normal
        half = np.linalg.norm(p1 - p0) / 2
        best = None
        # Coarse grid then local refine.
        for angles, offsets in (
                (np.linspace(-max_angle, max_angle, 15),
                 np.linspace(-max_offset_frac, max_offset_frac, 9)
                 * extent),
                (None, None)):
            if angles is None:
                ba, bo = best[1], best[2]
                angles = ba + np.linspace(-0.02, 0.02, 9)
                offsets = bo + np.linspace(-0.012, 0.012, 9) * extent
            for ang in angles:
                ca, sa = np.cos(ang), np.sin(ang)
                d = np.array([ca * direction[0] - sa * direction[1],
                              sa * direction[0] + ca * direction[1]])
                n = np.array([-d[1], d[0]])
                if np.dot(n, center - mid) < 0:
                    n = -n
                for off in offsets:
                    m = mid + off * normal
                    score = _side_score(img, m - half * d,
                                        m + half * d, center)
                    score -= (angle_pen * abs(ang)
                              + offset_pen * abs(off) / extent)
                    if best is None or score > best[0]:
                        best = (score, float(ang), float(off), m, d)
        _score, ang, off, m, d = best
        lines.append((m, d))
        side_info.append(dict(side=i, angle=round(ang, 4),
                              offset_frac=round(off / extent, 4)))
    quad = np.array([
        _line_intersect(lines[3][0], lines[3][1],
                        lines[0][0], lines[0][1]),
        _line_intersect(lines[0][0], lines[0][1],
                        lines[1][0], lines[1][1]),
        _line_intersect(lines[1][0], lines[1][1],
                        lines[2][0], lines[2][1]),
        _line_intersect(lines[2][0], lines[2][1],
                        lines[3][0], lines[3][1])])
    # Bound corner displacement; fall back per corner if wild.
    disp = np.sqrt(((quad - quad0) ** 2).sum(1))
    max_disp = 0.16 * extent
    quad = np.where((disp > max_disp)[:, None], quad0, quad)
    score0, parts0 = quad_objective(img, quad0, quad0)
    score1, parts = quad_objective(img, quad, quad0)
    info = dict(objective_rect=round(float(score0), 4),
                objective_quad=round(float(score1), 4),
                objective_gain=round(float(score1 - score0), 4),
                accepted=True, sides=side_info,
                parts_rect=parts0, parts_quad=parts,
                displacement_px_orig=round(float(
                    np.sqrt(((quad - quad0) ** 2).sum(1)).mean()
                    / img.scale), 1))
    return img.to_orig(quad), info
