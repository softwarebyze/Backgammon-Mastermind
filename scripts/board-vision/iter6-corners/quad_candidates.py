#!/usr/bin/env python3
"""Quad candidate generation by long-line (Hough) proposals, iter6.

The iter5 quad prototype only refined the axis-aligned rectangle
detector output, so it could not recover when that initialization
locked onto an overlay panel or subregion under tilt. This module
proposes quad candidates independently of the rectangle detector:

1. Gradient edge pixels on the 720 px working image (corner_detect_v5
   _Frame), strongest 20000 by gradient magnitude above a fixed floor.
2. Hough accumulator over line normal angle phi and rho, in two
   families: near-horizontal lines (phi 65..115 deg, board top and
   bottom edges under tilt) and near-vertical lines (phi -25..25 deg,
   board left and right edges). One degree steps, 2 px rho bins.
3. Greedy peak picking with non-maximum suppression in (phi, rho),
   28 peaks per family. Peaks are split into top, bottom, left, right
   by where the line crosses the image center lines.
4. All top x bottom x left x right line combinations whose
   intersections form a plausible field quad (fixed geometry gates:
   mean width 0.28..0.88 of image width, mean height 0.42..1.02 of
   image height, aspect 0.72..1.50, corners inside a small margin)
   are cheap-scored by summed line support plus a weak aspect prior.
   The best 140 are reranked with the iter5 quad_score (template, bar,
   symmetry, base rows, side edge and contrast) with the broadcast
   geometry prior weights reduced to one quarter, fixed a priori,
   because foreshortening legitimately violates them.
5. The best 3 diverse reranked candidates are refined with the iter5
   pattern search (refine_quad). The rectangle-initialized quad is
   also refined and included, so the candidate set is a superset of
   iter5. The highest final quad_score wins.

Parameters are fixed constants for the final evaluation. Peak count,
cheap-keep count, and support normalization were adjusted once after
a 3-frame proposal diagnostic (corner error against refits, no
downstream model output), so quad results on the 93 are
development-set, not pristine. The underlying score weights are
the iter4 defaults (development-set on the original 77, see iter5
LOSO report). Frames are local only, never committed. No em dashes.
"""
import itertools
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import corner_detect_v5 as C  # noqa: E402
import quad_detect as Q  # noqa: E402

# Fixed parameters (not tuned on the 93 frames).
EDGE_MAG_FLOOR = 22.0
EDGE_MAX_PIXELS = 20000
PHI_STEP_DEG = 1.0
RHO_BIN = 2.0
PEAKS_PER_FAMILY = 28
NMS_RHO_PX = 10.0
NMS_PHI_DEG = 3.0
CHEAP_KEEP = 140
REFINE_KEEP = 3
GEOM_PRIOR_SCALE = 0.25


def _edge_pixels(frame):
    gray = frame.rgb.mean(axis=2)
    gx = np.zeros_like(gray)
    gy = np.zeros_like(gray)
    gx[:, 1:-1] = gray[:, 2:] - gray[:, :-2]
    gy[1:-1, :] = gray[2:, :] - gray[:-2, :]
    mag = np.hypot(gx, gy)
    ys, xs = np.nonzero(mag > EDGE_MAG_FLOOR)
    if len(xs) == 0:
        return xs.astype(float), ys.astype(float)
    vals = mag[ys, xs]
    if len(xs) > EDGE_MAX_PIXELS:
        keep = np.argpartition(vals, -EDGE_MAX_PIXELS)[-EDGE_MAX_PIXELS:]
        xs, ys = xs[keep], ys[keep]
    return xs.astype(float), ys.astype(float)


def _hough_peaks(frame, xs, ys, phi_deg_range):
    """Greedy NMS peaks in (phi, rho). Returns list of dicts."""
    phis = np.deg2rad(np.arange(phi_deg_range[0], phi_deg_range[1] + 0.5,
                                 PHI_STEP_DEG))
    diag = float(np.hypot(frame.w, frame.h))
    rho_min, rho_max = -diag, diag
    nbins = int((rho_max - rho_min) / RHO_BIN) + 1
    acc = np.zeros((len(phis), nbins), dtype=np.int32)
    for i, phi in enumerate(phis):
        rho = xs * np.cos(phi) + ys * np.sin(phi)
        idx = np.clip(((rho - rho_min) / RHO_BIN).astype(int), 0, nbins - 1)
        acc[i] = np.bincount(idx, minlength=nbins)
    peaks = []
    work = acc.astype(float).copy()
    phi_degs = np.rad2deg(phis)
    for _ in range(PEAKS_PER_FAMILY):
        i, j = np.unravel_index(np.argmax(work), work.shape)
        support = float(work[i, j])
        if support <= 0:
            break
        rho = rho_min + (j + 0.5) * RHO_BIN
        peaks.append({"phi_deg": float(phi_degs[i]), "rho": float(rho),
                      "support": support})
        # Suppress neighborhood: close in both phi and rho.
        dphi = np.abs(phi_degs - phi_degs[i]) <= NMS_PHI_DEG
        rhos = rho_min + (np.arange(nbins) + 0.5) * RHO_BIN
        drho = np.abs(rhos - rho) <= NMS_RHO_PX
        work[np.ix_(dphi, drho)] = 0.0
    return peaks


def _line_y_at_x(peak, x):
    phi = np.deg2rad(peak["phi_deg"])
    if abs(np.sin(phi)) < 1e-6:
        return np.inf
    return (peak["rho"] - x * np.cos(phi)) / np.sin(phi)


def _line_x_at_y(peak, y):
    phi = np.deg2rad(peak["phi_deg"])
    if abs(np.cos(phi)) < 1e-6:
        return np.inf
    return (peak["rho"] - y * np.sin(phi)) / np.cos(phi)


def _intersect(p, q):
    """Intersection of two lines given by (phi, rho)."""
    a = np.array([[np.cos(np.deg2rad(p["phi_deg"])),
                   np.sin(np.deg2rad(p["phi_deg"]))],
                  [np.cos(np.deg2rad(q["phi_deg"])),
                   np.sin(np.deg2rad(q["phi_deg"]))]])
    if abs(np.linalg.det(a)) < 0.2:
        return None
    return np.linalg.solve(a, np.array([p["rho"], q["rho"]]))


def propose_quads(frame):
    """Hough line combinations -> plausible quads with cheap scores.

    Returns (candidates, info) where candidates is a list of
    (cheap_score, quad_work) sorted descending, quad_work is (4, 2)
    TL TR BR BL in working-image pixels.
    """
    xs, ys = _edge_pixels(frame)
    horiz = _hough_peaks(frame, xs, ys, (65.0, 115.0))
    vert = _hough_peaks(frame, xs, ys, (-25.0, 25.0))
    cx, cy = frame.w / 2.0, frame.h / 2.0
    tops = [p for p in horiz if 0.0 <= _line_y_at_x(p, cx) < 0.48 * frame.h]
    bots = [p for p in horiz if 0.52 * frame.h < _line_y_at_x(p, cx) <= frame.h]
    lefts = [p for p in vert if 0.0 <= _line_x_at_y(p, cy) < 0.48 * frame.w]
    rights = [p for p in vert if 0.52 * frame.w < _line_x_at_y(p, cy) <= frame.w]
    info = {"n_edge_pixels": int(len(xs)),
            "horiz_peaks": horiz, "vert_peaks": vert,
            "counts": {"top": len(tops), "bottom": len(bots),
                       "left": len(lefts), "right": len(rights)}}
    tops = [(p, _line_y_at_x(p, cx)) for p in tops]
    bots = [(p, _line_y_at_x(p, cx)) for p in bots]
    lefts = [(p, _line_x_at_y(p, cy)) for p in lefts]
    rights = [(p, _line_x_at_y(p, cy)) for p in rights]
    cands = []
    for (top, y_top), (bot, y_bot), (left, x_left), (right, x_right) in \
            itertools.product(tops, bots, lefts, rights):
        approx_w, approx_h = x_right - x_left, y_bot - y_top
        if not (0.26 * frame.w <= approx_w <= 0.92 * frame.w):
            continue
        if not (0.40 * frame.h <= approx_h <= 1.06 * frame.h):
            continue
        if not (0.68 <= approx_w / approx_h <= 1.56):
            continue
        tl = _intersect(top, left)
        tr = _intersect(top, right)
        br = _intersect(bot, right)
        bl = _intersect(bot, left)
        if any(p is None for p in (tl, tr, br, bl)):
            continue
        quad = np.array([tl, tr, br, bl], dtype=float)
        if (quad[:, 0].min() < -0.04 * frame.w
                or quad[:, 0].max() > 1.04 * frame.w
                or quad[:, 1].min() < -0.04 * frame.h
                or quad[:, 1].max() > 1.04 * frame.h):
            continue
        width, height = Q._edge_lengths(quad)
        if not (0.28 * frame.w <= width <= 0.88 * frame.w):
            continue
        if not (0.42 * frame.h <= height <= 1.02 * frame.h):
            continue
        aspect = width / height
        if not (0.72 <= aspect <= 1.50):
            continue
        # Convex and roughly rectangular: opposite edge length ratios.
        edges = [np.linalg.norm(quad[(i + 1) % 4] - quad[i]) for i in range(4)]
        if min(edges) < 0.45 * max(edges[0], edges[2]):
            continue
        if min(edges[1], edges[3]) < 0.45 * max(edges[1], edges[3]):
            continue
        support = (top["support"] + bot["support"]
                   + left["support"] + right["support"])
        cheap = support / 100.0 - 8.0 * np.log(aspect / 1.04) ** 2
        cheap_norm = (support * 100.0 / max(sum(edges), 1.0)
                      - 8.0 * np.log(aspect / 1.04) ** 2)
        cands.append((float(cheap), float(cheap_norm), quad))
    # Keep half by raw line support and half by support per unit
    # perimeter: raw support favors large overlay quads, normalized
    # support favors small subregions, and each ranking alone dropped
    # the true quad on one of three diagnostic frames.
    kept = []
    for rank_idx in (0, 1):
        for cand in sorted(cands, key=lambda t: -t[rank_idx]):
            if len(kept) >= CHEAP_KEEP // 2 * (rank_idx + 1):
                break
            if all(np.abs(cand[2] - kq).max() > 6.0 for _, kq in kept):
                kept.append((cand[0], cand[2]))
    info["n_combinations_plausible"] = len(cands)
    info["n_cheap_kept"] = len(kept)
    return kept, info


def _set_weakened_priors():
    C.set_weights({
        "W_ASPECT": C.DEFAULT_WEIGHTS["W_ASPECT"] * GEOM_PRIOR_SCALE,
        "W_HEIGHT_FRAC": C.DEFAULT_WEIGHTS["W_HEIGHT_FRAC"] * GEOM_PRIOR_SCALE,
        "W_WIDTH_FRAC": C.DEFAULT_WEIGHTS["W_WIDTH_FRAC"] * GEOM_PRIOR_SCALE,
    })


def refine_quad_fast(frame, quad):
    """Coordinate-descent pattern search, cheaper than iter5 refine.

    Steps 16 down to 2 working px, at most 2 passes per step, moves
    are single-corner axis moves plus joint shift and scale. Accepts
    a move immediately when it improves quad_score.
    """
    quad = np.asarray(quad, dtype=float).copy()
    best, _ = Q.quad_score(frame, quad)
    for step in (16, 8, 4, 2):
        for _pass in range(2):
            improved = False
            moves = []
            for corner in range(4):
                for axis in range(2):
                    for delta in (-step, step):
                        m = np.zeros((4, 2)); m[corner, axis] = delta
                        moves.append(m)
            for axis in range(2):
                for delta in (-step, step):
                    m = np.zeros((4, 2)); m[:, axis] = delta
                    moves.append(m)
            centroid = quad.mean(axis=0)
            for factor in (1.0 + step / 300.0, 1.0 - step / 300.0):
                moves.append((quad - centroid) * (factor - 1.0))
            for m in moves:
                trial = quad + m
                score, _ = Q.quad_score(frame, trial)
                if score > best + 1e-6:
                    quad, best = trial, score
                    improved = True
            if not improved:
                break
    return quad, best


def detect_quad_candidates(path, include_rect_init=True, return_info=False,
                           rect_corners=None):
    """Full pipeline: Hough proposals, quad-score rerank, refinement.

    Returns (corners_original_px, score) or with return_info also a
    dict with proposal counts, the rect-init quad, and per-candidate
    scores so failures can be attributed to proposal vs scoring.
    """
    frame = path if isinstance(path, C._Frame) else C._Frame(path)
    _set_weakened_priors()
    proposals, info = propose_quads(frame)
    scored = []
    for cheap, quad in proposals:
        score, _ = Q.quad_score(frame, quad)
        scored.append((score, cheap, quad))
    scored.sort(key=lambda t: -t[0])
    # Refine the best few diverse candidates.
    refine_seeds = []
    for score, cheap, quad in scored:
        if all(np.abs(quad - q).max() > 10.0 for _, _, q in refine_seeds):
            refine_seeds.append((score, cheap, quad))
        if len(refine_seeds) >= REFINE_KEEP:
            break
    results = []
    for score, cheap, quad in refine_seeds:
        rq, rs = refine_quad_fast(frame, quad)
        results.append({"origin": "hough", "seed_score": score,
                        "cheap_score": cheap, "score": rs, "quad_work": rq})
    if include_rect_init:
        if rect_corners is None:
            # Rectangle detector with its own default weights, then
            # quad refinement under weakened priors as Hough seeds.
            C.set_weights()
            rect_corners, _rect_score, rinfo = C.detect_corners(
                frame, return_info=True)
            l, t, r, b = rinfo["rect_work"]
            quad0 = np.array([(l, t), (r, t), (r, b), (l, b)],
                             dtype=float)
        else:
            # Caller supplied rectangle detector output (for example
            # the cached auto corners), in original image pixels.
            quad0 = np.asarray(rect_corners, dtype=float) * frame.scale
        _set_weakened_priors()
        rq, rs = refine_quad_fast(frame, quad0)
        results.append({"origin": "rect_init", "seed_score": None,
                        "cheap_score": None, "score": rs, "quad_work": rq})
    if not results:
        C.set_weights()
        raise RuntimeError("no quad candidates")
    best = max(results, key=lambda d: d["score"])
    inv = 1.0 / frame.scale
    corners = [(float(x * inv), float(y * inv)) for x, y in best["quad_work"]]
    C.set_weights()
    if return_info:
        info = dict(info)
        info["results"] = [
            {"origin": d["origin"], "score": d["score"],
             "seed_score": d["seed_score"],
             "corners": [(float(x * inv), float(y * inv))
                         for x, y in d["quad_work"]]}
            for d in results]
        info["best_origin"] = best["origin"]
        info["rect_corners"] = rect_corners
        info["n_scored"] = len(scored)
        if scored:
            info["best_seed_score"] = scored[0][0]
        return corners, best["score"], info
    return corners, best["score"]
