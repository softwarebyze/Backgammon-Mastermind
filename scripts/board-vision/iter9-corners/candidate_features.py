#!/usr/bin/env python3
"""Structural features for board quad candidates, iter9.

Candidates are axis-aligned rectangles in a canonical-orientation
frame (portrait frames rotated 90 degrees clockwise first, so the
board long axis is horizontal). Features describe triangle template
fit in a color-geometry-invariant 3-class form, hinge/bar band,
side edges and contrast, base and tip periodicity, symmetry, and
geometry. Used by a simulation-trained reranker; no real frame is
used for training. No em dashes.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "iter6-corners"))
import corner_detect_v5 as C  # noqa: E402

CENTERS = np.array([0.041 + 0.078 * i for i in range(6)]
                   + [0.569 + 0.078 * i for i in range(6)])
MIDS = np.array([(CENTERS[i] + CENTERS[i + 1]) / 2 for i in range(11) if i != 5])


def _template_pts(tri_v):
    pts, cls = [], []
    for i, c in enumerate(CENTERS):
        for t in np.linspace(0.12, 0.92, 7):
            hw = 0.037 * (1 - t)
            for off in (-0.5, 0.0, 0.5):
                pts.append((c + off * hw, t * tri_v))
                cls.append(1 if i % 2 == 0 else 2)
                pts.append((c + off * hw, 1 - t * tri_v))
                cls.append(2 if i % 2 == 0 else 1)
    for m in MIDS:
        for t in np.linspace(0.12, 0.92, 5):
            pts.append((m, t * tri_v))
            cls.append(0)
            pts.append((m, 1 - t * tri_v))
            cls.append(0)
    for u in np.linspace(0.05, 0.95, 19):
        if abs(u - 0.5) > 0.04:
            pts.append((u, 0.5))
            cls.append(0)
    return np.array(pts), np.array(cls)


_TEMPLATES = {tv: _template_pts(tv) for tv in (0.30, 0.38, 0.46)}


def _sample(frame, rect, us, vs):
    l, t, r, b = rect
    xi = np.clip(np.round(l + us * (r - l)).astype(int), 0, frame.w - 1)
    yi = np.clip(np.round(t + vs * (b - t)).astype(int), 0, frame.h - 1)
    return frame.rgb[yi, xi]


def _eta2(pix, cls):
    grand = pix.mean(axis=0)
    total = float(((pix - grand) ** 2).sum())
    if total <= 0:
        return 0.0, 0.0, 0.0
    between = 0.0
    meds = []
    for k in range(3):
        sel = pix[cls == k]
        between += len(sel) * float(((sel.mean(axis=0) - grand) ** 2).sum())
        meds.append(np.median(sel, axis=0))
    meds = np.array(meds)
    resid = np.sqrt(((pix - meds[cls]) ** 2).sum(axis=1))
    sep = min(np.linalg.norm(meds[i] - meds[j])
              for i, j in ((0, 1), (0, 2), (1, 2)))
    return between / total, float((resid < 30).mean()), float(sep)


FEATURE_NAMES = [
    "old_score", "r2", "std", "edge", "bar", "contrast", "bar_contrast",
    "bar_std", "symmetry", "frac_close", "base_inside", "base_outside",
    "aspect", "wfrac", "hfrac", "cx", "cy",
    "eta2_best", "eta2_frac30", "eta2_sep", "eta2_tri_v",
    "tip_eta", "base_eta", "bar_edge", "bar_band_contrast",
    "side_edge_min", "side_contrast_min", "center_std",
    "outside_short_grad", "inside_edge_grad", "periodicity",
]


def candidate_features(frame, rect):
    """rect (l,t,r,b) working px. Returns feature vector float32."""
    l, t, r, b = [float(v) for v in rect]
    w, h = r - l, b - t
    C.set_weights()
    old_score, parts = C.combined_score(frame, rect)
    if not parts:
        # Broadcast geometry gates rejected this candidate; compute
        # the grid parts directly so the reranker can still use it.
        gp = C.grid_parts(frame, l, t, r, b)
        parts = {"r2": gp["r2"], "std": gp["std"], "edge": 0.0,
                 "bar": float(frame.bar_support(l, t, r, b)),
                 "contrast": frame.side_contrast(l, t, r, b),
                 "bar_contrast": gp["bar_contrast"],
                 "bar_std": gp["bar_std"], "symmetry": gp["symmetry"],
                 "frac_close": gp["frac_close"],
                 "base_inside": gp["base_inside"],
                 "base_outside": gp["base_outside"]}
        old_score = -50.0
    # 3-class template eta2 over triangle lengths.
    best = (0.0, 0.0, 0.0, 0.38)
    for tri_v, (pts, cls) in _TEMPLATES.items():
        pix = _sample(frame, rect, pts[:, 0], pts[:, 1])
        eta, frac, sep = _eta2(pix, cls)
        if eta > best[0]:
            best = (eta, frac, sep, tri_v)
    eta2_best, eta2_frac, eta2_sep, eta2_tri = best
    # Tip row: centers vs mids at v = tri_v and 1-tri_v.
    us = np.concatenate([CENTERS, MIDS])
    cls_tip = np.array([1 if i % 2 == 0 else 2 for i in range(12)]
                       + [0] * len(MIDS))
    pix = np.vstack([_sample(frame, rect, us, np.full_like(us, eta2_tri)),
                     _sample(frame, rect, us, np.full_like(us, 1 - eta2_tri))])
    tip_eta, _, _ = _eta2(pix, np.concatenate([cls_tip, cls_tip]))
    # Base rows just inside top and bottom edges.
    pix = np.vstack([_sample(frame, rect, us, np.full_like(us, 0.045)),
                     _sample(frame, rect, us, np.full_like(us, 0.955))])
    base_eta, _, _ = _eta2(pix, np.concatenate([cls_tip, cls_tip]))
    # Bar band edges at u = 0.5 +- 0.03: vertical gradient support.
    vs = np.linspace(0.03, 0.97, 40)
    bar_edge = 0.0
    for du in (-0.035, 0.035):
        xi = int(np.clip(round(l + (0.5 + du) * w), 0, frame.w - 1))
        yi = np.clip(np.round(t + vs * h).astype(int), 0, frame.h - 1)
        bar_edge += float(frame.v_map[yi, xi].mean())
    bar_edge /= 2
    # Bar band contrast vs adjacent field.
    def strip(u0, u1):
        uu, vv = np.meshgrid(np.linspace(u0, u1, 4), np.linspace(0.05, 0.95, 24))
        return _sample(frame, rect, uu.ravel(), vv.ravel())
    bar_band = strip(0.475, 0.525).mean(axis=0)
    adjacent = np.vstack([strip(0.40, 0.45), strip(0.55, 0.60)]).mean(axis=0)
    bar_band_contrast = float(np.linalg.norm(bar_band - adjacent))
    # Per-side edge and contrast, minimum over sides.
    side_edges, side_contrasts = [], []
    ts = np.linspace(0.03, 0.97, 40)
    for side in range(4):
        if side == 0:
            pts_u, pts_v = ts, np.zeros_like(ts)
            in_u, in_v = ts, np.full_like(ts, 0.02)
            out_u, out_v = ts, np.full_like(ts, -0.02)
            gmap = frame.h_map
        elif side == 1:
            pts_u, pts_v = np.ones_like(ts), ts
            in_u, in_v = np.full_like(ts, 0.98), ts
            out_u, out_v = np.full_like(ts, 1.02), ts
            gmap = frame.v_map
        elif side == 2:
            pts_u, pts_v = ts, np.ones_like(ts)
            in_u, in_v = ts, np.full_like(ts, 0.98)
            out_u, out_v = ts, np.full_like(ts, 1.02)
            gmap = frame.h_map
        else:
            pts_u, pts_v = np.zeros_like(ts), ts
            in_u, in_v = np.full_like(ts, 0.02), ts
            out_u, out_v = np.full_like(ts, -0.02), ts
            gmap = frame.v_map
        xi = np.clip(np.round(l + pts_u * w).astype(int), 0, frame.w - 1)
        yi = np.clip(np.round(t + pts_v * h).astype(int), 0, frame.h - 1)
        side_edges.append(float(gmap[yi, xi].mean()))
        inside = _sample(frame, rect, in_u, in_v).mean(axis=0)
        outside = _sample(frame, rect, out_u, out_v).mean(axis=0)
        side_contrasts.append(float(np.linalg.norm(inside - outside)))
    # Center band uniformity.
    uu, vv = np.meshgrid(np.linspace(0.06, 0.94, 24), np.linspace(0.44, 0.56, 6))
    center_pix = _sample(frame, rect, uu.ravel(), vv.ravel())
    center_std = float(center_pix.std(axis=0).mean())
    # Gradient just outside short edges (tray slots / rail) vs inside.
    def grad_at(us_, vs_):
        xi = np.clip(np.round(l + us_ * w).astype(int), 0, frame.w - 1)
        yi = np.clip(np.round(t + vs_ * h).astype(int), 0, frame.h - 1)
        return float(np.hypot(frame.v_map[yi, xi], frame.h_map[yi, xi]).mean())
    vv = np.linspace(0.05, 0.95, 32)
    outside_short = np.mean([grad_at(np.full_like(vv, -0.04), vv),
                             grad_at(np.full_like(vv, 1.04), vv)])
    inside_edge = np.mean([grad_at(np.full_like(vv, 0.03), vv),
                           grad_at(np.full_like(vv, 0.97), vv)])
    # Base-row periodicity: autocorrelation of luminance profile at
    # column pitch lag versus mean autocorrelation.
    us96 = np.linspace(0.01, 0.99, 96)
    prof = np.concatenate([
        _sample(frame, rect, us96, np.full_like(us96, 0.08)).mean(axis=1),
        _sample(frame, rect, us96, np.full_like(us96, 0.92)).mean(axis=1)])
    prof = prof - prof.mean()
    denom = float(prof @ prof) + 1e-6
    lag = int(round(0.078 * 96))
    periodicity = float(prof[:-lag] @ prof[lag:] / denom)
    feats = [
        old_score, parts["r2"], parts["std"], parts["edge"], parts["bar"],
        parts["contrast"], parts["bar_contrast"], parts["bar_std"],
        parts["symmetry"], parts["frac_close"], parts["base_inside"],
        parts["base_outside"], w / h, w / frame.w, h / frame.h,
        (l + r) / 2 / frame.w, (t + b) / 2 / frame.h,
        eta2_best, eta2_frac, eta2_sep, eta2_tri,
        tip_eta, base_eta, bar_edge, bar_band_contrast,
        min(side_edges), min(side_contrasts), center_std,
        float(outside_short), float(inside_edge), periodicity,
    ]
    return np.array(feats, dtype=np.float32)


def propose_rects(frame, n_keep=300):
    """Rectangle candidates with handheld-relaxed geometry gates.

    Based on iter5 _candidates (edge-peak rectangles scored by side
    edge plus bar support), but ratio gate widened to 0.52..1.65
    and width gate lowered, because foreshortened portrait boards
    have field aspect 0.7..0.9 in canonical orientation and the
    broadcast ratio gate 0.82..1.45 excluded the true rectangle.
    """
    h, w = frame.h, frame.w
    xs = np.array(frame.xs)
    cand = []
    for top in frame.ys:
        for bot in frame.ys:
            height = bot - top
            if height < 0.34 * h or height > 0.99 * h:
                continue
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
                ok = (widths > 0.20 * w) & (ratio >= 0.52) & (ratio <= 1.65)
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
                score = edge + 0.35 * bar_max[centers] \
                    - 4.0 * np.abs(np.log(ratio / 0.95))
                for j in np.argsort(score)[::-1][:3]:
                    cand.append((float(score[j]), int(left), int(top),
                                 int(rights[j]), int(bot)))
    cand.sort(reverse=True)
    chosen = []
    for item in cand:
        _, l, t, r, b = item
        if all(abs(l - c[1]) + abs(t - c[2]) + abs(r - c[3]) + abs(b - c[4]) > 26
               for c in chosen):
            chosen.append(item)
        if len(chosen) >= n_keep:
            break
    return [(c[1], c[2], c[3], c[4]) for c in chosen]
