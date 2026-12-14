#!/usr/bin/env python3
"""Iter14 diagonal corner candidate generation. No em dashes.

Protocol frozen in PREREGISTRATION-corners-iter14.md before any run.
Candidate pool per scene or frame: frozen iter9 reranker picks at
image rotations -36, -18, 0, 18, 36 degrees; rim-grid refinement
(iter13 standalone port of base b22a81f, thresholds unchanged)
initialized from each rotation pick and from each line quad;
Hough line-pair quad fits, top 3 by perimeter edge support.
Every init candidate records rim diagnostics (rim count, hinge
axis score, reject reason, refined quad, displacement). Gate thresholds are NOT chosen
here; select_gate_iter14.py chooses them on sim dev only, then
eval_gate_iter14.py applies the frozen gate to held-out sim and
real development-set frames.

Sim: iter9 case-board renderer, iter14 target quads, dev seeds
1400000+, held-out seeds 1500000+ with diagonal rotation bases
shifted plus 3 degrees. Real: iter11 corner-labeled frames,
development-set, frames local only, never copied. Pristine38 and
iter14 sources are not read. Synthetic numbers are not real
accuracy. Manual default and mandatory review unchanged.
"""
import itertools
import json
import math
import os
import sys
import tempfile
import time
from multiprocessing import Pool

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("OMP_NUM_THREADS", "1")
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
for sub in ("iter9-corners", "iter10-corners", "iter12-corners",
            "iter13-base", "iter6-corners"):
    sys.path.insert(0, os.path.join(ROOT, sub))

ROTATIONS = (-30, 0, 30)
VARIANTS = ("diag15", "diag28", "diag42", "diag_small",
            "club_persp", "sideon", "endon", "lowangle")
N_PER = int(os.environ.get("N_PER", "12"))


def corner_err(corners, ref):
    c = np.array(corners, float)
    r = np.array(ref, float)
    errs = [float(np.sqrt(((c - np.roll(r, k, axis=0)) ** 2)
                          .sum(1)).mean()) for k in range(4)]
    k = int(np.argmin(errs))
    return errs[k], errs[0], k


def corner_dist(a, b):
    return float(np.sqrt(((np.array(a, float)
                           - np.array(b, float)) ** 2).sum(1)).mean())


def quad_area(q):
    q = np.array(q, float)
    return float(0.5 * abs(np.dot(q[:, 0], np.roll(q[:, 1], 1))
                           - np.dot(q[:, 1], np.roll(q[:, 0], 1))))


def long_axis_deg(q):
    q = np.array(q, float)
    edges = [q[(i + 1) % 4] - q[i] for i in range(4)]
    e = max(edges, key=lambda v: np.linalg.norm(v))
    return float(math.degrees(math.atan2(e[1], e[0])) % 180)


def geometry(corners, W, H):
    q = np.array(corners, float)
    edges = [float(np.linalg.norm(q[(i + 1) % 4] - q[i]))
             for i in range(4)]
    return dict(
        area_frac=round(quad_area(q) / max(W * H, 1), 3),
        aspect=round(max(edges) / max(min(edges), 1e-9), 3),
        axis_deg=round(long_axis_deg(q), 1),
        center=[round(float(v), 1) for v in q.mean(axis=0)],
        edges_px=[round(e, 1) for e in edges])


# ---------------- line-pair quad fits ----------------

def line_quads(arr, top_n=2):
    """Hough long lines, quads from two opposite line pairs.

    Returns list of dicts with corners (perimeter order), edge
    support score, and line votes. Classical candidate generation
    only; no labels, no tuning on real frames.
    """
    im = Image.fromarray(arr)
    W, H = im.size
    scale = min(1.0, 440.0 / W)
    small = im.resize((max(1, int(W * scale)),
                       max(1, int(H * scale)))) if scale < 1 else im
    g = np.asarray(small).astype(float).mean(axis=2)
    gy, gx = np.gradient(g)
    mag = np.hypot(gx, gy)
    thresh = max(22.0, float(np.percentile(mag, 93)))
    ys, xs = np.nonzero(mag > thresh)
    if len(xs) < 200:
        return []
    wts = np.minimum(mag[ys, xs], 80.0)
    thetas = np.deg2rad(np.arange(0, 180, 2.0))
    diag = int(math.hypot(g.shape[1], g.shape[0])) + 2
    rho_bin = 3.0
    n_rho = int(2 * diag / rho_bin) + 1
    votes = np.zeros((len(thetas), n_rho))
    xf, yf = xs.astype(float), ys.astype(float)
    # Orientation-aligned voting: an edge pixel votes only for line
    # normals near its gradient direction, which suppresses the
    # clutter lines that unoriented voting produces in room scenes.
    normal_deg = (np.degrees(np.arctan2(gy[ys, xs], gx[ys, xs]))
                  % 180)
    normal_bin = np.round(normal_deg / 2.0).astype(int) % 90
    for ti, th in enumerate(thetas):
        sel = np.isin(normal_bin,
                      [(ti - 1) % 90, ti, (ti + 1) % 90])
        if not sel.any():
            continue
        rho = xf[sel] * math.cos(th) + yf[sel] * math.sin(th)
        idx = np.clip(((rho + diag) / rho_bin).astype(int),
                      0, n_rho - 1)
        votes[ti] = np.bincount(idx, weights=wts[sel],
                                minlength=n_rho)
    order = np.argsort(votes.ravel())[::-1]
    lines = []
    for flat in order[:4000]:
        ti, ri = divmod(int(flat), n_rho)
        if votes[ti, ri] <= 0:
            break
        th = float(thetas[ti])
        rho = ri * rho_bin - diag
        dup = False
        for (th2, rho2, _v) in lines:
            dth = abs((math.degrees(th - th2) + 90) % 180 - 90)
            if dth < 7 and abs(rho - rho2) < 13:
                dup = True
                break
        if dup:
            continue
        lines.append((th, rho, float(votes[ti, ri])))
        if len(lines) >= 24:
            break
    if len(lines) < 4:
        return []

    def intersect(l1, l2):
        th1, rho1, _ = l1
        th2, rho2, _ = l2
        A = np.array([[math.cos(th1), math.sin(th1)],
                      [math.cos(th2), math.sin(th2)]])
        if abs(np.linalg.det(A)) < 0.25:
            return None
        p = np.linalg.solve(A, np.array([rho1, rho2]))
        return p / scale

    def edge_support(q):
        total = 0.0
        for i in range(4):
            a = np.array(q[i], float) * scale
            b = np.array(q[(i + 1) % 4], float) * scale
            ts = np.linspace(0.04, 0.96, 36)
            px = np.clip(np.round(a[0] + (b[0] - a[0]) * ts).astype(int),
                         0, mag.shape[1] - 1)
            py = np.clip(np.round(a[1] + (b[1] - a[1]) * ts).astype(int),
                         0, mag.shape[0] - 1)
            total += float(np.minimum(mag[py, px], 60.0).mean())
        return total / 4.0

    cands = []
    for combo in itertools.combinations(range(len(lines)), 4):
        ls = [lines[i] for i in combo]
        for pairing in (((0, 1), (2, 3)), ((0, 2), (1, 3)),
                        ((0, 3), (1, 2))):
            (a, b), (c, d) = [(ls[i], ls[j]) for i, j in pairing]
            def angdiff(l1, l2):
                return abs((math.degrees(l1[0] - l2[0]) + 90) % 180 - 90)
            if angdiff(a, b) > 28 or angdiff(c, d) > 28:
                continue
            if not (52 <= angdiff(a, c) <= 128):
                continue
            # Opposite lines must be separated in rho, allowing for
            # the sign flip when normals point opposite ways.
            def sep(l1, l2):
                r2 = l2[1] if math.cos(l1[0] - l2[0]) >= 0 else -l2[1]
                return abs(l1[1] - r2) / scale
            if sep(a, b) < 0.18 * min(W, H):
                continue
            if sep(c, d) < 0.25 * min(W, H):
                continue
            pts = [intersect(a, c), intersect(a, d),
                   intersect(b, d), intersect(b, c)]
            if any(p is None for p in pts):
                continue
            q = [(float(p[0]), float(p[1])) for p in pts]
            if any(x < -0.25 * W or x > 1.25 * W or
                   y < -0.25 * H or y > 1.25 * H for x, y in q):
                continue
            qa = np.array(q)
            crosses = []
            for i in range(4):
                e1 = qa[(i + 1) % 4] - qa[i]
                e2 = qa[(i + 2) % 4] - qa[(i + 1) % 4]
                crosses.append(e1[0] * e2[1] - e1[1] * e2[0])
            if not (all(v > 0 for v in crosses)
                    or all(v < 0 for v in crosses)):
                continue
            area_frac = quad_area(q) / (W * H)
            if not (0.04 <= area_frac <= 0.95):
                continue
            edges = [float(np.linalg.norm(qa[(i + 1) % 4] - qa[i]))
                     for i in range(4)]
            if max(edges) / max(min(edges), 1e-9) > 2.4:
                continue
            if not (0.42 <= edges[0] / max(edges[2], 1e-9) <= 2.4):
                continue
            if not (0.42 <= edges[1] / max(edges[3], 1e-9) <= 2.4):
                continue
            center = qa.mean(axis=0)
            if not (0 <= center[0] <= W and 0 <= center[1] <= H):
                continue
            vote = float(np.mean([l[2] for l in ls]))
            cands.append(dict(corners=q, line_vote=round(vote, 1)))
    # Perimeter edge support only for the strongest-vote quads.
    cands.sort(key=lambda r: -r["line_vote"])
    scored = []
    for cand in cands[:240]:
        support = edge_support(cand["corners"])
        cand["edge_support"] = round(support, 2)
        cand["score"] = support + 0.004 * cand["line_vote"]
        scored.append(cand)
    cands = scored
    cands.sort(key=lambda r: -r["score"])
    kept = []
    for cand in cands:
        if any(corner_err(cand["corners"], k["corners"])[0] < 32
               for k in kept):
            continue
        kept.append(cand)
        if len(kept) >= top_n:
            break
    for cand in kept:
        cand.pop("score")
    return kept


def quad_template_features(arr, corners, rotations=(0, 2)):
    """Warp quad to canonical field, iter9 template features.

    Best over perimeter rotations; offset recorded. Primary score
    is old_score. This is the quad scorer feature set from the
    preregistration amendment.
    """
    import corner_detect_v5 as C
    from candidate_features import FEATURE_NAMES, candidate_features
    from PIL import ImageDraw
    im = Image.fromarray(arr)
    field_dst = [(24, 20), (312, 20), (312, 250), (24, 250)]

    def coeffs(dst, src):
        A, b = [], []
        for (x, y), (u, v) in zip(dst, src):
            A.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
            b.append(u)
            A.append([0, 0, 0, x, y, 1, -v * x, -v * y])
            b.append(v)
        return np.linalg.solve(np.array(A, float),
                               np.array(b, float))

    best = None
    for k in rotations:
        q = [corners[(i + k) % 4] for i in range(4)]
        try:
            cf = coeffs(field_dst, q)
        except np.linalg.LinAlgError:
            continue
        warped = im.transform((360, 270), Image.PERSPECTIVE, cf,
                              resample=Image.BILINEAR)
        canvas = Image.new("RGB", (360, 270), (110, 96, 74))
        mask = Image.new("L", (360, 270), 0)
        ImageDraw.Draw(mask).rectangle([24, 20, 312, 250], fill=255)
        canvas.paste(warped, (0, 0), mask)
        fd, path = tempfile.mkstemp(suffix=".jpg")
        os.close(fd)
        try:
            canvas.save(path, quality=95)
            frame = C._Frame(path)
            s = frame.scale
            rect = (24 * s, 20 * s, 312 * s, 250 * s)
            feats = dict(zip(FEATURE_NAMES,
                             candidate_features(frame, rect)))
        finally:
            os.remove(path)
        if best is None or feats["old_score"] > best[1]["old_score"]:
            best = (k, feats)
    if best is None:
        return dict(old_score=-999.0, eta2_best=0.0, offset=None)
    k, feats = best
    keep = ("old_score", "eta2_best", "eta2_frac30", "bar_edge",
            "periodicity", "side_edge_min", "symmetry", "frac_close",
            "bar", "contrast")
    out = {name: round(float(feats[name]), 4) for name in keep}
    out["offset"] = k
    return out


# ---------------- candidate pool for one image ----------------

def fast_bar_axis(frame):
    """Vectorized equivalent of port_rim_grid_eval.bar_axis.

    Same samples, tilt grid, width grid, penalties, and threshold;
    only the inner x/width loop is numpy broadcasting. Verified
    identical to the port on smoke inits in the run log notes.
    """
    samples = []
    for i in range(40):
        y = 55 + i * 10
        line = np.zeros(600)
        diff = np.abs(frame[y, 197:407] - frame[y, 193:403])
        line[195:405] = np.minimum(90, diff.max(axis=1))
        samples.append((line, y))
    xs = np.arange(235, 326)
    widths = np.arange(27, 48)
    mid = xs[:, None] + widths[None, :] / 2
    penalty = (np.abs(mid - 300) * 0.25
               + np.abs(widths[None, :] - 36) * 0.35)
    best, center, slope = 0.0, 300.0, 0.0
    tilt = -0.18
    while tilt < 0.181:
        scores = np.zeros(600)
        for line, y in samples:
            shift = int(round((y - 250) * tilt))
            scores[235:366] += line[235 + shift:366 + shift] / 40
        vals = (np.minimum(scores[xs][:, None],
                           scores[xs[:, None] + widths[None, :]])
                - penalty)
        flat = int(np.argmax(vals))
        if vals.ravel()[flat] > best:
            xi, wi = divmod(flat, len(widths))
            best = float(vals[xi, wi])
            center = float(xs[xi] + widths[wi] / 2)
            slope = tilt
        tilt += 0.005
    if best <= 27:
        return None, best
    return (lambda y: center + slope * (y - 250)), best


def refine_rim_grid_fast(image, corners):
    """Iter13 port logic with fast_bar_axis; thresholds unchanged."""
    import port_rim_grid_eval as R
    diag = {}
    project = R.board_projection(corners)
    extended = []
    for u, v in ((-0.13, -0.13), (1.13, -0.13), (1.13, 1.13),
                 (-0.13, 1.13)):
        px, py = project(u, v)
        extended.append((float(px), float(py)))
    frame = R.rectify(image, extended)
    disks = R.rims(frame)
    diag["rims"] = len(disks)
    if len(disks) < 18 or len(disks) > 32:
        diag["reject"] = "rim_count"
        return None, diag
    axis, axis_score = fast_bar_axis(frame)
    diag["axis_score"] = round(float(axis_score), 1)
    if axis is None:
        diag["reject"] = "no_hinge_axis"
        return None, diag

    def fit(bottom):
        group = [p for p in disks if p[1] > 380] if bottom else \
            [p for p in disks if p[1] < 120]
        if len(group) < 3:
            return None
        direction = 1 if bottom else -1
        outer = max(group, key=lambda p: direction * p[1])
        row = sorted([p for p in group if abs(p[1] - outer[1]) < 21],
                     key=lambda p: p[0])
        if len(row) < 3:
            return None
        x = sum(p[0] for p in row) / len(row)
        y = sum(p[1] for p in row) / len(row)
        den = sum((p[0] - x) ** 2 for p in row)
        slope = sum((p[0] - x) * (p[1] - y) for p in row) / den \
            if den else float("nan")
        if not math.isfinite(slope) or abs(slope) > 0.12:
            return None
        best, left, right = math.inf, 0.0, 0.0
        pitch = 32.0
        while pitch <= 42:
            for start in range(5, 115):
                end = start + pitch * 13
                if end < 482 or end > 597:
                    continue
                mid = (start + end) / 2
                error = mid - axis(y + (mid - x) * slope)
                if abs(error) > 8:
                    continue
                cost = ((start - 62) ** 2 + (end - 537) ** 2) * 0.016 \
                    + error ** 2 * 1.4
                for p in row:
                    col = round((p[0] - start) / pitch - 0.5)
                    cost += 160 if col == 6 or col < 0 or col > 12 \
                        else min(160, (p[0] - start
                                       - (col + 0.5) * pitch) ** 2)
                if cost < best:
                    best, left, right = cost, float(start), float(end)
            pitch += 0.25
        if not math.isfinite(best):
            return None
        edge = lambda u: [u, y + (u - x) * slope + direction * 17]
        return [edge(left), edge(right)]

    top_row = fit(False)
    bot_row = fit(True)
    if top_row is None or bot_row is None:
        diag["reject"] = "row_fit"
        return None, diag
    rows = [top_row, bot_row]
    quad = [top_row[0], top_row[1], bot_row[1], bot_row[0]]
    amap = R.board_projection(quad)
    for v, row in enumerate(rows):
        mx, my = amap(0.5, v)
        dx = axis(float(my)) - float(mx)
        if abs(dx) > 28:
            diag["reject"] = "axis_anchor"
            return None, diag
        for p in row:
            p[0] += dx
    to_photo = R.board_projection(extended)
    out = []
    for p in quad:
        px, py = to_photo(p[0] / 599, p[1] / 499)
        out.append([float(px), float(py)])
    h_img, w_img = image.shape[:2]
    if any(p[0] < 0 or p[0] >= w_img or p[1] < 0 or p[1] >= h_img
           for p in out):
        diag["reject"] = "corners_outside"
        return None, diag
    return out, diag


def rim_record(arr, corners):
    refined, diag = refine_rim_grid_fast(arr, corners)
    rec = dict(rims=diag.get("rims"),
               axis_score=diag.get("axis_score"),
               reject=diag.get("reject"),
               returned=refined is not None)
    if refined is not None:
        rec["refined_corners"] = [[round(float(x), 1),
                                   round(float(y), 1)]
                                  for x, y in refined]
        rec["displacement_px"] = round(corner_dist(corners, refined), 1)
    return rec, refined


def candidate_pool(arr):
    """All candidates for one RGB uint8 image array."""
    from gate import gate_features, gate_tier
    from sim_caseboards_iter12 import detect, rotate_image_points
    im = Image.fromarray(arr)
    W, H = im.size
    pool = []
    for deg in ROTATIONS:
        if deg == 0:
            work, size = im, im.size
        else:
            work = im.rotate(deg, expand=True, fillcolor=(90, 90, 90))
            size = work.size
        fd, path = tempfile.mkstemp(suffix=".jpg")
        os.close(fd)
        try:
            work.save(path, quality=92)
            pick, cands = detect(path)
        finally:
            os.remove(path)
        if deg != 0:
            pick = rotate_image_points(pick, size, (W, H), -deg)
            for cand in cands:
                cand["corners"] = rotate_image_points(
                    cand["corners"], size, (W, H), -deg)
        feats = gate_features(cands)
        rim, refined = rim_record(arr, pick)
        pool.append(dict(
            kind="reranker", rotation_deg=deg,
            corners=[[round(float(x), 1), round(float(y), 1)]
                     for x, y in pick],
            predicted_err_px=round(
                float(cands[0]["predicted_err_px"]), 1),
            gate_feats=feats, gate_tier=gate_tier(feats),
            geometry=geometry(pick, W, H), rim=rim))
        if refined is not None:
            pool.append(dict(
                kind="rim_from_reranker", rotation_deg=deg,
                corners=[[round(float(x), 1), round(float(y), 1)]
                         for x, y in refined],
                geometry=geometry(refined, W, H), rim=dict(returned=None),
                init_displacement_px=rim["displacement_px"],
                init_axis_score=rim.get("axis_score"),
                init_rims=rim.get("rims")))
    for rank, cand in enumerate(line_quads(arr)):
        q = cand["corners"]
        rim, refined = rim_record(arr, q)
        pool.append(dict(
            kind="line", line_rank=rank,
            corners=[[round(float(x), 1), round(float(y), 1)]
                     for x, y in q],
            edge_support=cand["edge_support"],
            line_vote=cand["line_vote"],
            geometry=geometry(q, W, H), rim=rim))
        if refined is not None:
            pool.append(dict(
                kind="rim_from_line", line_rank=rank,
                corners=[[round(float(x), 1), round(float(y), 1)]
                         for x, y in refined],
                geometry=geometry(refined, W, H), rim=dict(returned=None),
                init_displacement_px=rim["displacement_px"],
                init_axis_score=rim.get("axis_score"),
                init_rims=rim.get("rims")))
    for cand in pool:
        rots = (0, 1, 2, 3) if cand["kind"].startswith("line") \
            or cand["kind"] == "rim_from_line" else (0, 2)
        cand["quad_feats"] = quad_template_features(
            arr, cand["corners"], rotations=rots)
        cand["quad_score"] = cand["quad_feats"]["old_score"]
    return pool


def annotate(pool, truth):
    for cand in pool:
        err, ordered, offset = corner_err(cand["corners"], truth)
        cand["err_px"] = round(err, 1)
        cand["ordered_err_px"] = round(ordered, 1)
        cand["rotation_offset"] = offset
        cand["catastrophic"] = bool(err > 100)
    return pool


# ---------------- sim scenes ----------------

def rotate_quad(quad, cx, cy, deg):
    t = math.radians(deg)
    return [(cx + (x - cx) * math.cos(t) - (y - cy) * math.sin(t),
             cy + (x - cx) * math.sin(t) + (y - cy) * math.cos(t))
            for x, y in quad]


def sideon_quad(rng, W, H, width_frac, far_ratio, height_frac,
                cx_frac=0.5, cy_frac=0.52, skew_frac=0.015):
    near_w = width_frac * W
    far_w = near_w * far_ratio
    field_h = near_w * 0.8 * height_frac
    cx = cx_frac * W + rng.normal(0, 0.02 * W)
    cy = cy_frac * H + rng.normal(0, 0.02 * H)
    skew = rng.normal(0, skew_frac * W)
    top, bot = cy - field_h / 2, cy + field_h / 2
    return [(cx - far_w / 2 + skew, top),
            (cx + far_w / 2 + skew, top + rng.normal(0, 0.006 * H)),
            (cx + near_w / 2, bot + rng.normal(0, 0.006 * H)),
            (cx - near_w / 2, bot)]


def fit_in_frame(quad, W, H, margin=4.0):
    q = np.array(quad, float)
    center = np.array([W / 2, H / 2])
    for _ in range(60):
        if (q[:, 0].min() >= margin and q[:, 0].max() <= W - margin
                and q[:, 1].min() >= margin
                and q[:, 1].max() <= H - margin):
            break
        q = center + (q - center) * 0.97
    return [(float(x), float(y)) for x, y in q]


def make_quad(variant, split, params):
    shift = 3.0 if split == "heldout" else 0.0

    def tq(rng, mode, W, H):
        if variant.startswith("diag") and variant != "diag_small":
            base = float(variant[4:]) + shift
            deg = base * rng.choice([-1, 1]) + rng.normal(0, 3)
            quad = sideon_quad(rng, W, H, rng.uniform(0.56, 0.74),
                               rng.uniform(0.78, 0.97),
                               rng.uniform(0.62, 0.95))
            quad = rotate_quad(quad, W / 2, H / 2, deg)
            params.update(rotation_deg=round(float(deg), 1))
        elif variant == "diag_small":
            deg = rng.uniform(20, 40) * rng.choice([-1, 1])
            quad = sideon_quad(
                rng, W, H, rng.uniform(0.34, 0.52),
                rng.uniform(0.8, 0.98), rng.uniform(0.6, 1.0),
                cx_frac=rng.uniform(0.36, 0.64),
                cy_frac=rng.uniform(0.4, 0.62))
            quad = rotate_quad(quad, W / 2, H / 2, deg)
            params.update(rotation_deg=round(float(deg), 1))
        elif variant == "club_persp":
            deg = rng.uniform(4, 10) * rng.choice([-1, 1])
            quad = sideon_quad(rng, W, H, rng.uniform(0.78, 0.95),
                               rng.uniform(0.68, 0.85),
                               rng.uniform(0.78, 1.02),
                               skew_frac=0.035)
            quad = rotate_quad(quad, W / 2, H / 2, deg)
            params.update(rotation_deg=round(float(deg), 1))
        elif variant == "lowangle":
            quad = sideon_quad(rng, W, H, rng.uniform(0.7, 0.97),
                               rng.uniform(0.5, 0.75),
                               rng.uniform(0.35, 0.55))
            params.update(rotation_deg=0.0)
        else:
            raise ValueError(variant)
        return fit_in_frame(quad, W, H)
    return tq


def render_sim(variant, split, idx):
    import sim_corners
    from sim_caseboards_iter12 import make_target_quad
    base_seed = 1400000 if split == "dev" else 1500000
    seed = base_seed + VARIANTS.index(variant) * 10000 + idx
    rng = np.random.default_rng(seed)
    params = {}
    if variant == "sideon":
        arr, quad, _m, (W, H) = sim_corners.render_scene(
            rng, mode="landscape_sideon")
        params.update(rotation_deg=None)
    elif variant == "endon":
        orig = sim_corners.target_quad
        sim_corners.target_quad = make_target_quad(
            "landscape_endon", params)
        try:
            arr, quad, _m, (W, H) = sim_corners.render_scene(
                rng, mode="landscape_sideon")
        finally:
            sim_corners.target_quad = orig
    else:
        orig = sim_corners.target_quad
        sim_corners.target_quad = make_quad(variant, split, params)
        try:
            arr, quad, _m, (W, H) = sim_corners.render_scene(
                rng, mode="landscape_sideon")
        finally:
            sim_corners.target_quad = orig
    return arr, quad, (W, H), seed, params


def one_sim(args):
    variant, split, idx = args
    t0 = time.time()
    arr, quad, (W, H), seed, params = render_sim(variant, split, idx)
    pool = annotate(candidate_pool(arr), quad)
    rec = dict(variant=variant, split=split, seed=seed,
               size=[W, H], params=params,
               truth=[[round(float(x), 1), round(float(y), 1)]
                      for x, y in quad],
               candidates=pool, seconds=round(time.time() - t0, 1))
    base = [c for c in pool if c["kind"] == "reranker"
            and c["rotation_deg"] == 0][0]
    print(split, variant, idx, "base_err", base["err_px"],
          "oracle_err", min(c["err_px"] for c in pool),
          "ncand", len(pool), f"{rec['seconds']}s", flush=True)
    return rec


def one_real(row):
    t0 = time.time()
    arr = np.asarray(Image.open(row["frame_path"]).convert("RGB"))
    H, W = arr.shape[:2]
    pool = annotate(candidate_pool(arr), row["board_corners_px"])
    rec = dict(source_id=row["source_id"], frame=row["frame"],
               mode=row["mode"], split=row["split"],
               corner_status=row["corner_status"],
               size=[W, H],
               manual=[[float(x), float(y)]
                       for x, y in row["board_corners_px"]],
               candidates=pool, seconds=round(time.time() - t0, 1),
               development_set=True)
    base = [c for c in pool if c["kind"] == "reranker"
            and c["rotation_deg"] == 0][0]
    print("real", row["mode"], row["split"], row["source_id"],
          "base_err", base["err_px"],
          "oracle_err", min(c["err_px"] for c in pool),
          f"{rec['seconds']}s", flush=True)
    return rec


def main():
    what = sys.argv[1] if len(sys.argv) > 1 else "sim"
    if what == "sim":
        jobs = [(v, s, i) for s in ("dev", "heldout")
                for v in VARIANTS for i in range(N_PER)]
        with Pool(3) as pool:
            recs = pool.map(one_sim, jobs, chunksize=1)
        out = os.path.join(HERE, "per-scene-candidates-iter14.jsonl")
    elif what == "real":
        rows = [json.loads(line) for line in open(os.path.join(
            ROOT, "iter11-corners", "corner-labels-iter11.jsonl"))]
        rows = [r for r in rows if r.get("set") == "iter11_new"]
        with Pool(3) as pool:
            recs = pool.map(one_real, rows, chunksize=1)
        out = os.path.join(HERE, "per-frame-candidates-iter14.jsonl")
    else:
        raise ValueError(what)
    with open(out, "w") as f:
        for rec in recs:
            f.write(json.dumps(rec) + "\n")
    print("wrote", out, len(recs))


if __name__ == "__main__":
    main()
