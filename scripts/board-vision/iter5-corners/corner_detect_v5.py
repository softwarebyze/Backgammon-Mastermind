#!/usr/bin/env python3
"""Tray-aware automatic board corner detection, iteration 5 (copy of iter4).

Standalone numpy + PIL. Frames are local only, never committed.
No em dashes in this file by project convention.

Method
------
1. Candidate rectangles from long-edge projection peaks (same family as
   iter3 corner_detect.py), keeping the top diverse candidates instead
   of only the best edge-score rectangle. Outer tray and rail edges,
   inner field edges, and overlay panel edges all appear as candidates.
2. Each candidate is reranked with a board-grid score that iter3 lacked:
   a point-triangle template (12 columns, alternating colors, top and
   bottom triangles mirrored, bar column blank) in physical symmetric
   geometry, correlated with the candidate patch in RGB. The score is
   the fraction of patch color variance explained by the template
   (R2), plus capped explained standard deviation. A rectangle that
   includes a tray on one side, or an overlay panel, misaligns the
   triangle periodicity and scores far lower than the inner field
   rectangle, even when its sides are stronger long edges.
3. Combined score adds side edge support, bar-center vertical edge
   support, bar strip contrast and uniformity, left-right symmetry,
   class-residual closeness, a base-row alternating pattern term
   (centers just inside the top and bottom edges, penalized just
   outside), inside-versus-outside side contrast, and weak geometry
   priors (aspect ratio, height and width fractions). The bar and
   symmetry terms reject periodic template locks shifted by several
   columns onto overlay panels. The edge and geometry terms counter
   the template score tendency to shrink onto a uniform subregion.
4. The top diverse candidates are refined by pattern search over
   the four sides (steps 24 down to 2 px at working resolution,
   plus joint shift and scale moves), optimizing the same combined
   score. The best refined rectangle wins.

Template geometry note: column centers are at fractions
0.041 + 0.078i (left half) and 0.569 + 0.078i (right half), and
triangle length is tied to rectangle width, not height. An earlier
template with 0.0725 spacing systematically stretched the rectangle
by about one column on each side to match real point spacing, and
a height-tied triangle length let the rectangle shrink vertically.
Both were measured failures and are documented in RESULTS-corners.md.

Assumptions: axis-aligned field (broadcast overhead cameras), point
triangles visible in at least one color contrasting with the field.
Development-set honesty: weights were chosen while measuring on the
73 labeled frames, so metrics are development-set numbers, not
held-out generalization. Manual corners are themselves approximate
and inconsistent about tray inclusion across sources, which bounds
the corner error any consistent inner-field detector can reach.
"""

import os
import sys

import numpy as np
from PIL import Image

WORK_WIDTH = 720
GRAD_CAP = 60.0
N_PEAKS = 28
PEAK_DIST = 9
N_CANDIDATES = 200

# Combined-score weights (development-set tuned in iter4, see
# iter4-corners/RESULTS-corners.md). Iter5 makes them overridable so
# leave-one-source-out selection can rerun the detector under
# alternative weight vectors without editing code. Default values are
# exactly the iter4 constants. W_STACK is new in iter5, default 0
# (off), so default behavior reproduces iter4.
DEFAULT_WEIGHTS = {
    "W_TEMPLATE_R2": 60.0,
    "W_TEMPLATE_STD": 1.10,
    "W_EDGE": 0.45,
    "W_BAR": 0.12,
    "W_SIDE_CONTRAST": 0.045,
    "W_ASPECT": 70.0,
    "W_HEIGHT_FRAC": 140.0,
    "W_WIDTH_FRAC": 160.0,
    "W_BAR_CONTRAST": 0.10,
    "W_BAR_STD": 0.14,
    "W_SYMMETRY": 14.0,
    "W_FRAC_CLOSE": 26.0,
    "W_BASE_INSIDE": 0.20,
    "W_BASE_OUTSIDE": 0.12,
    "W_STACK": 0.0,
}
ASPECT_CENTER = 1.04
HEIGHT_FRAC_CENTER = 0.83
WIDTH_FRAC_CENTER = 0.52
WEIGHTS = dict(DEFAULT_WEIGHTS)


def set_weights(overrides=None):
    """Reset WEIGHTS to iter4 defaults, then apply overrides dict."""
    WEIGHTS.clear()
    WEIGHTS.update(DEFAULT_WEIGHTS)
    if overrides:
        unknown = set(overrides) - set(DEFAULT_WEIGHTS)
        if unknown:
            raise KeyError(f"unknown weight names: {sorted(unknown)}")
        WEIGHTS.update(overrides)
    return dict(WEIGHTS)


def _gradient_maps(gray):
    gx = np.zeros_like(gray)
    gy = np.zeros_like(gray)
    gx[:, 1:-1] = gray[:, 2:] - gray[:, :-2]
    gy[1:-1, :] = gray[2:, :] - gray[:-2, :]
    return np.minimum(np.abs(gx), GRAD_CAP), np.minimum(np.abs(gy), GRAD_CAP)


def _dilate(mat, axis, radius=2):
    out = mat.copy()
    for d in range(1, radius + 1):
        out = np.maximum(out, np.roll(mat, d, axis=axis))
        out = np.maximum(out, np.roll(mat, -d, axis=axis))
    return out


def _peaks(profile, k=N_PEAKS, dist=PEAK_DIST):
    order = np.argsort(profile)[::-1]
    chosen = []
    for i in order:
        i = int(i)
        if all(abs(i - j) > dist for j in chosen):
            chosen.append(i)
        if len(chosen) >= k:
            break
    return sorted(chosen)


def _integral(mat):
    return np.pad(mat, ((1, 0), (1, 0))).cumsum(0).cumsum(1)


class _Frame:
    """Downscaled frame plus gradient integral images and template data."""

    def __init__(self, path):
        im = Image.open(path).convert("RGB")
        self.orig_w, self.orig_h = im.size
        scale = WORK_WIDTH / self.orig_w
        self.scale = scale
        small = im.resize((WORK_WIDTH, max(1, int(round(self.orig_h * scale)))))
        self.rgb = np.asarray(small).astype(np.float32)
        self.h, self.w = self.rgb.shape[:2]
        gray = self.rgb.mean(axis=2)
        gray = (gray + np.roll(gray, 1, 0) + np.roll(gray, -1, 0)
                + np.roll(gray, 1, 1) + np.roll(gray, -1, 1)) / 5.0
        v_map, h_map = _gradient_maps(gray)
        self.v_map, self.h_map = v_map, h_map
        self.vi = _integral(_dilate(v_map, axis=1))
        self.hi = _integral(_dilate(h_map, axis=0))
        self.ys = _peaks(h_map.mean(axis=1))
        self.xs = _peaks(v_map.mean(axis=0))
        self.rgb_i = np.pad(self.rgb, ((1, 0), (1, 0), (0, 0))).cumsum(0).cumsum(1)
        self.parts_cache = {}
        self.candidates_cache = None

    def hseg(self, y, left, right):
        y = int(np.clip(y, 0, self.h - 1))
        left = int(np.clip(left, 0, self.w - 1))
        right = int(np.clip(right, left, self.w - 1))
        return float((self.hi[y + 1, right + 1] - self.hi[y, right + 1]
                      - self.hi[y + 1, left] + self.hi[y, left])
                     / (right - left + 1))

    def vseg(self, x, top, bot):
        x = int(np.clip(x, 0, self.w - 1))
        top = int(np.clip(top, 0, self.h - 1))
        bot = int(np.clip(bot, top, self.h - 1))
        return float((self.vi[bot + 1, x + 1] - self.vi[top, x + 1]
                      - self.vi[bot + 1, x] + self.vi[top, x])
                     / (bot - top + 1))

    def bar_support(self, left, top, right, bot):
        cx = int(round((left + right) / 2))
        cols = np.clip(cx + np.arange(-8, 9, 2), 0, self.w - 1)
        top_i = int(np.clip(top, 0, self.h - 1))
        bot_i = int(np.clip(bot, top_i, self.h - 1))
        vals = (self.vi[bot_i + 1, cols + 1] - self.vi[top_i, cols + 1]
                - self.vi[bot_i + 1, cols] + self.vi[top_i, cols]) / (bot_i - top_i + 1)
        return float(vals.max())

    def side_contrast(self, left, top, right, bot):
        """Mean capped color difference just inside vs just outside sides."""
        d = 7
        L, T, R, B = [int(round(v)) for v in (left, top, right, bot)]
        vals = []
        def strip(x0, x1, y0, y1):
            x0, x1 = max(0, x0), min(self.w, x1)
            y0, y1 = max(0, y0), min(self.h, y1)
            if x1 <= x0 or y1 <= y0:
                return None
            total = (self.rgb_i[y1, x1] - self.rgb_i[y0, x1]
                     - self.rgb_i[y1, x0] + self.rgb_i[y0, x0])
            return total / ((x1 - x0) * (y1 - y0))
        pairs = [
            (strip(L + 2, L + d, T, B), strip(L - d, L - 2, T, B)),
            (strip(R - d, R - 2, T, B), strip(R + 2, R + d, T, B)),
            (strip(L, R, T + 2, T + d), strip(L, R, T - d, T - 2)),
            (strip(L, R, B - d, B - 2), strip(L, R, B + 2, B + d)),
        ]
        for inside, outside in pairs:
            if inside is not None and outside is not None:
                vals.append(min(float(np.linalg.norm(inside - outside)), 90.0))
        return float(np.mean(vals)) if vals else 0.0


# Point-triangle template as sample points. Each sample is
# (u, a, b): x = left + u * width, y = top + a * height + b * width.
# Triangle length is tied to width (point length is about 0.37 of
# field width), not to height, so shrinking the rectangle vertically
# to match a fixed tip fraction does not game the score. Values are
# +1 / -1 for the two point colors and 0 for field and bar.
def _build_template():
    centers = ([0.041 + 0.078 * i for i in range(6)]
               + [0.569 + 0.078 * i for i in range(6)])
    pts, vals = [], []
    tri_len, half = 0.42, 0.037
    for i, c in enumerate(centers):
        for t in np.linspace(0.04, 0.96, 14):
            hw = half * (1 - t)
            for off in (-0.55, 0.0, 0.55):
                pts.append((c + off * hw, 0.0, t * tri_len))
                vals.append(1.0 if i % 2 == 0 else -1.0)
                pts.append((c + off * hw, 1.0, -t * tri_len))
                vals.append(-1.0 if i % 2 == 0 else 1.0)
    mids = [(centers[i] + centers[i + 1]) / 2 for i in range(11) if i != 5]
    for m in mids:
        for t in np.linspace(0.04, 0.96, 10):
            pts.append((m, 0.0, t * tri_len))
            vals.append(0.0)
            pts.append((m, 1.0, -t * tri_len))
            vals.append(0.0)
    for u in np.linspace(0.03, 0.97, 25):
        if abs(u - 0.5) > 0.03:
            pts.append((u, 0.5, 0.0))
            vals.append(0.0)
    for a in np.linspace(0.05, 0.95, 10):
        pts.append((0.5, a, 0.0))
        vals.append(0.0)
    vals = np.array(vals, dtype=np.float32)
    vals = vals - vals.mean()
    return np.array(pts, dtype=np.float32), vals / np.linalg.norm(vals)


_TEMPLATE_PTS, _TEMPLATE = _build_template()
_TEMPLATE_CLASS = np.where(_TEMPLATE > 0.001, 1,
                           np.where(_TEMPLATE < -0.001, 2, 0))
_CLASS_ONEHOT = np.zeros((len(_TEMPLATE), 3), np.float32)
_CLASS_ONEHOT[np.arange(len(_TEMPLATE)), _TEMPLATE_CLASS] = 1.0
_CLASS_COUNTS = _CLASS_ONEHOT.sum(axis=0)
_SYM_U = np.linspace(0.02, 0.98, 36)
_SYM_V = np.linspace(0.02, 0.98, 27)
_CENTERS = np.array([0.041 + 0.078 * i for i in range(6)]
                    + [0.569 + 0.078 * i for i in range(6)])
_MIDS = np.array([(_CENTERS[i] + _CENTERS[i + 1]) / 2
                  for i in range(11) if i != 5])


def template_score(frame, left, top, right, bot):
    """(R2, explained std) of triangle template against candidate patch."""
    parts = grid_parts(frame, left, top, right, bot)
    return parts["r2"], parts["std"]


def grid_parts(frame, left, top, right, bot):
    """Template, class-residual, bar, and symmetry scores for a rect.

    Bar contrast and symmetry are the terms that reject periodic
    template locks shifted by several columns onto overlay panels:
    a shifted rectangle has no real bar at its center and its left
    and right halves do not mirror each other.
    """
    width, height = right - left, bot - top
    xi = np.clip(np.round(left + _TEMPLATE_PTS[:, 0] * width).astype(int),
                 0, frame.w - 1)
    yi = np.clip(np.round(top + _TEMPLATE_PTS[:, 1] * height
                          + _TEMPLATE_PTS[:, 2] * width).astype(int),
                 0, frame.h - 1)
    pix = frame.rgb[yi, xi]
    centered = pix - pix.mean(axis=0)
    proj = _TEMPLATE @ centered
    explained = float(proj @ proj)
    total = float((centered * centered).sum())
    r2 = explained / total if total > 0 else 0.0
    std = float(np.sqrt(explained / len(pix)))
    class_means = (_CLASS_ONEHOT.T @ pix) / _CLASS_COUNTS[:, None]
    resid = np.sqrt(((pix - class_means[_TEMPLATE_CLASS]) ** 2).sum(axis=1))
    frac_close = float((resid < 35).mean())

    def strip(u0, u1):
        xs = np.clip(np.round(np.linspace(left + u0 * width,
                                          left + u1 * width, 5)).astype(int),
                     0, frame.w - 1)
        ys = np.clip(np.round(np.linspace(top + 0.05 * height,
                                          bot - 0.05 * height, 24)).astype(int),
                     0, frame.h - 1)
        return frame.rgb[np.ix_(ys, xs)].reshape(-1, 3)

    bar = strip(0.482, 0.518)
    adjacent = np.vstack([strip(0.415, 0.455), strip(0.545, 0.585)])
    bar_std = float(bar.std(axis=0).mean())
    bar_contrast = float(np.linalg.norm(bar.mean(axis=0)
                                        - adjacent.mean(axis=0)))

    xs = np.clip(np.round(left + _SYM_U * width).astype(int), 0, frame.w - 1)
    ys = np.clip(np.round(top + _SYM_V * height).astype(int), 0, frame.h - 1)
    patch = frame.rgb[np.ix_(ys, xs)]
    a = (patch - patch.mean(axis=(0, 1))).ravel()
    b = (patch[:, ::-1] - patch.mean(axis=(0, 1))).ravel()
    denom = float(np.sqrt((a @ a) * (b @ b)))
    symmetry = float(a @ b / denom) if denom > 0 else 0.0
    def base_std(y_top, y_bot):
        us, vals = [], []
        for y, flip in ((y_top, 1.0), (y_bot, -1.0)):
            for i, c in enumerate(_CENTERS):
                us.append((c, y))
                vals.append(flip * (1.0 if i % 2 == 0 else -1.0))
            for m in _MIDS:
                us.append((m, y))
                vals.append(0.0)
        us = np.array(us)
        vals = np.array(vals, dtype=np.float32)
        vals = vals - vals.mean()
        vals = vals / np.linalg.norm(vals)
        bx = np.clip(np.round(left + us[:, 0] * width).astype(int), 0, frame.w - 1)
        by = np.clip(np.round(us[:, 1]).astype(int), 0, frame.h - 1)
        bpix = frame.rgb[by, bx]
        bpix = bpix - bpix.mean(axis=0)
        proj = vals @ bpix
        return float(np.sqrt(float(proj @ proj) / len(bpix)))

    base_inside = np.mean([
        base_std(top + 0.025 * height, bot - 0.025 * height),
        base_std(top + 0.06 * height, bot - 0.06 * height)])
    base_outside = base_std(top - 0.03 * height, bot + 0.03 * height)
    return {"r2": r2, "std": std, "frac_close": frac_close,
            "base_inside": float(base_inside),
            "base_outside": float(base_outside),
            "bar_std": bar_std, "bar_contrast": bar_contrast,
            "symmetry": symmetry}


def combined_score(frame, rect):
    # No score cache: scores depend on the current WEIGHTS, which the
    # LOSO sweep changes between runs on the same frame. The expensive
    # weight-independent components are cached per rect in
    # frame.parts_cache instead.
    return _combined_score_uncached(frame, rect)


def stack_term(frame, left, top, right, bot):
    """Checker-stack vertical anchoring term (iter5, checkpoint idea).

    Stacked checkers have horizontal boundaries at roughly one checker
    diameter from the base edge, then every diameter after that.
    Diameter is approximated by the column pitch, 0.078 of field
    width. The term is mean horizontal-gradient magnitude sampled at
    point-column centers on the expected boundary rows (top + k*d and
    bot - k*d, k = 1..5) minus the same at rows offset half a
    diameter toward the center, where checker centers sit and
    horizontal gradient should be weak. Correct T/B anchoring should
    maximize it; a shifted T or B misaligns every boundary row.
    Empty points contribute little either way (triangle edges are
    diagonal), occupied stacks drive the signal.
    """
    width = right - left
    d = 0.078 * width
    xs = np.clip(np.round(left + _CENTERS * width).astype(int), 0, frame.w - 1)
    xs = np.unique(np.concatenate([xs - 2, xs, xs + 2]).clip(0, frame.w - 1))

    def row_mean(ys):
        yi = np.clip(np.round(np.asarray(ys, dtype=float)).astype(int),
                     0, frame.h - 1)
        return float(frame.h_map[np.ix_(yi, xs)].mean())

    ks = np.arange(1, 6, dtype=float)
    boundary = row_mean(np.concatenate([top + ks * d, bot - ks * d]))
    offset = row_mean(np.concatenate([top + (ks + 0.5) * d,
                                      bot - (ks + 0.5) * d]))
    return boundary - offset


def _combined_score_uncached(frame, rect):
    left, top, right, bot = [float(v) for v in rect]
    width, height = right - left, bot - top
    if width < 0.32 * frame.w or height < 0.50 * frame.h:
        return -1e9, {}
    if left < -5 or top < -5 or right > frame.w + 5 or bot > frame.h + 5:
        return -1e9, {}
    key = tuple(int(round(v)) for v in rect)
    comp = frame.parts_cache.get(key)
    if comp is None:
        gp = grid_parts(frame, left, top, right, bot)
        Li, Ti, Ri, Bi = [int(np.clip(round(v), 0, lim - 1)) for v, lim in
                          ((left, frame.w), (top, frame.h),
                           (right, frame.w), (bot, frame.h))]
        hi, vi = frame.hi, frame.vi
        edge = 0.25 * (
            (hi[Ti + 1, Ri + 1] - hi[Ti, Ri + 1] - hi[Ti + 1, Li] + hi[Ti, Li]) / (Ri - Li + 1)
            + (hi[Bi + 1, Ri + 1] - hi[Bi, Ri + 1] - hi[Bi + 1, Li] + hi[Bi, Li]) / (Ri - Li + 1)
            + (vi[Bi + 1, Li + 1] - vi[Ti, Li + 1] - vi[Bi + 1, Li] + vi[Ti, Li]) / (Bi - Ti + 1)
            + (vi[Bi + 1, Ri + 1] - vi[Ti, Ri + 1] - vi[Bi + 1, Ri] + vi[Ti, Ri]) / (Bi - Ti + 1))
        comp = {"gp": gp, "edge": float(edge),
                "bar": float(frame.bar_support(left, top, right, bot)),
                "contrast": frame.side_contrast(left, top, right, bot),
                "stack": None}
        frame.parts_cache[key] = comp
    if WEIGHTS["W_STACK"] != 0.0 and comp["stack"] is None:
        comp["stack"] = stack_term(frame, left, top, right, bot)
    gp = comp["gp"]
    r2, std = gp["r2"], gp["std"]
    aspect = width / height
    W = WEIGHTS
    score = (W["W_TEMPLATE_R2"] * r2 + W["W_TEMPLATE_STD"] * min(std, 45.0)
             + W["W_EDGE"] * comp["edge"] + W["W_BAR"] * comp["bar"]
             + W["W_SIDE_CONTRAST"] * comp["contrast"]
             + W["W_BAR_CONTRAST"] * min(gp["bar_contrast"], 80.0)
             - W["W_BAR_STD"] * gp["bar_std"]
             + W["W_SYMMETRY"] * gp["symmetry"]
             + W["W_FRAC_CLOSE"] * gp["frac_close"]
             + W["W_BASE_INSIDE"] * min(gp["base_inside"], 40.0)
             - W["W_BASE_OUTSIDE"] * min(gp["base_outside"], 40.0)
             + (W["W_STACK"] * comp["stack"] if comp["stack"] is not None else 0.0)
             - W["W_ASPECT"] * np.log(aspect / ASPECT_CENTER) ** 2
             - W["W_HEIGHT_FRAC"] * (height / frame.h - HEIGHT_FRAC_CENTER) ** 2
             - W["W_WIDTH_FRAC"] * (width / frame.w - WIDTH_FRAC_CENTER) ** 2)
    parts = {"r2": r2, "std": std, "edge": comp["edge"], "bar": comp["bar"],
             "contrast": comp["contrast"], "aspect": float(aspect),
             "stack": comp["stack"], **gp}
    return float(score), parts


def _candidates(frame):
    """Edge-peak rectangles ranked by iter3-style edge score, diversified.

    Weight-independent, so cached on the frame for the LOSO sweep.
    """
    if frame.candidates_cache is not None:
        return frame.candidates_cache
    h, w = frame.h, frame.w
    xs = np.array(frame.xs)
    cand = []
    for top in frame.ys:
        for bot in frame.ys:
            height = bot - top
            if height < 0.40 * h or height > 0.99 * h:
                continue
            # Bar support per column over this row span, max-filtered.
            barcol = (frame.vi[bot + 1, 1:] - frame.vi[top, 1:]
                      - frame.vi[bot + 1, :-1] + frame.vi[top, :-1]) / (height + 1)
            bar_max = barcol.copy()
            for d in range(1, 7):
                bar_max[d:] = np.maximum(bar_max[d:], barcol[:-d])
                bar_max[:-d] = np.maximum(bar_max[:-d], barcol[d:])
            for left in frame.xs:
                rights = xs[xs > left]
                if len(rights) == 0:
                    continue
                widths = rights - left
                ratio = widths / height
                ok = (widths > 0.28 * w) & (ratio >= 0.82) & (ratio <= 1.45)
                if not ok.any():
                    continue
                rights, widths, ratio = rights[ok], widths[ok], ratio[ok]
                def hseg(y):
                    return (frame.hi[y + 1, rights + 1] - frame.hi[y, rights + 1]
                            - frame.hi[y + 1, left] + frame.hi[y, left]) / (widths + 1)
                def vseg(cols):
                    return (frame.vi[bot + 1, cols + 1] - frame.vi[top, cols + 1]
                            - frame.vi[bot + 1, cols] + frame.vi[top, cols]) / (height + 1)
                edge = (hseg(top) + hseg(bot)
                        + vseg(np.array([left]))[0] + vseg(rights)) / 4.0
                centers = np.clip((left + rights) // 2, 0, w - 1)
                score = edge + 0.35 * bar_max[centers] - 6.0 * np.abs(np.log(ratio / 1.08))
                for j in np.argsort(score)[::-1][:2]:
                    cand.append((float(score[j]), int(left), int(top),
                                 int(rights[j]), int(bot)))
    cand.sort(reverse=True)
    chosen = []
    for item in cand:
        _, l, t, r, b = item
        if all(abs(l - c[1]) + abs(t - c[2]) + abs(r - c[3]) + abs(b - c[4]) > 30
               for c in chosen):
            chosen.append(item)
        if len(chosen) >= N_CANDIDATES:
            break
    result = [(c[1], c[2], c[3], c[4]) for c in chosen]
    frame.candidates_cache = result
    return result


def _refine(frame, rect):
    """Pattern search over the four sides on the combined score."""
    rect = [float(v) for v in rect]
    best, _ = combined_score(frame, rect)
    for step in (24, 14, 8, 4, 2):
        improved = True
        rounds = 0
        while improved and rounds < 4:
            improved = False
            rounds += 1
            for side in range(4):
                for delta in (-step, step):
                    trial = list(rect)
                    trial[side] += delta
                    if trial[2] - trial[0] < 0.25 * frame.w:
                        continue
                    if trial[3] - trial[1] < 0.38 * frame.h:
                        continue
                    score, _ = combined_score(frame, trial)
                    if score > best + 1e-6:
                        rect, best = trial, score
                        improved = True
            # Joint moves: shift and scale, which single-side moves
            # reach only slowly through a periodic template landscape.
            for dl, dr in ((-step, -step), (step, step),
                           (-step, step), (step, -step)):
                trial = [rect[0] + dl, rect[1], rect[2] + dr, rect[3]]
                if trial[2] - trial[0] < 0.25 * frame.w:
                    continue
                score, _ = combined_score(frame, trial)
                if score > best + 1e-6:
                    rect, best = trial, score
                    improved = True
            for dt, db in ((-step, -step), (step, step),
                           (-step, step), (step, -step)):
                trial = [rect[0], rect[1] + dt, rect[2], rect[3] + db]
                if trial[3] - trial[1] < 0.38 * frame.h:
                    continue
                score, _ = combined_score(frame, trial)
                if score > best + 1e-6:
                    rect, best = trial, score
                    improved = True
    return rect, best


def detect_corners(path, return_info=False, weights=None):
    """Return ([TL, TR, BR, BL] corners in original image px, score).

    path may be an image path or a prebuilt _Frame (reused across
    weight configs in the LOSO sweep, with its parts and candidate
    caches). weights is an overrides dict for set_weights; None
    resets to the iter4 defaults.
    """
    set_weights(weights)
    frame = path if isinstance(path, _Frame) else _Frame(path)
    best_rect, best_score, best_parts = None, -1e18, None
    scored = []
    for rect in _candidates(frame):
        score, parts = combined_score(frame, rect)
        scored.append((score, rect, parts))
    scored.sort(key=lambda s: -s[0])
    # Refine the top few diverse candidates; template landscape is
    # periodic, so a single start can lock onto a shifted grid.
    starts = []
    for score, rect, parts in scored:
        if all(sum(abs(a - b) for a, b in zip(rect, s)) > 64 for s in starts):
            starts.append(rect)
        if len(starts) >= 10:
            break
    for rect in starts:
        refined, score = _refine(frame, rect)
        if score > best_score:
            best_rect, best_score = refined, score
            _, best_parts = combined_score(frame, refined)
    if best_rect is None:
        return (None, None, None) if return_info else (None, None)
    inv = 1.0 / frame.scale
    left, top, right, bot = [v * inv for v in best_rect]
    corners = [(left, top), (right, top), (right, bot), (left, bot)]
    if return_info:
        info = {"score": best_score, "parts": best_parts,
                "rect_work": best_rect, "n_candidates": len(scored)}
        return corners, best_score, info
    return corners, best_score


if __name__ == "__main__":
    for path in sys.argv[1:]:
        corners, score, info = detect_corners(path, return_info=True)
        print(os.path.basename(path),
              [(round(x), round(y)) for x, y in corners],
              round(score, 2), {k: round(v, 3) for k, v in info["parts"].items()})
