#!/usr/bin/env python3
"""Standalone port check of base b22a81f rim-grid alignment. No em dashes.

Ports, line for line in logic and thresholds, from PR #397 files read via
ghapi at b22a81f1841e60847ac8b89a82644cb0b43780fb:
  src/lib/board-vision/rim-grid.ts (rims, barAxis, refineRimGrid,
  angledPhoto), gradients.ts, geometry.ts (boardProjection, rectifyBoard
  600x500 bilinear with edge clamp).
Not ported: locateRails rail search, recognizeBoard, completeRead gate,
wide slope retry. So this tests refineRimGrid as a candidate generator
from a supplied initial quad, not the shipped locateBoard pipeline, and
not downstream position accuracy. No repo code is executed.

Predeclared protocol, frozen before running, no threshold tuning:
  Frames: iter11 corner-labeled new set, n=20 (dev 10, heldout 10,
  split by source at label time). Heldout was validation for quad and
  gate ideas in iter11 and iter12; this is its first rim-grid look, and
  after this run it is development-set for rim-grid decisions.
  Initial quads per frame: (a) manual corners (oracle initialization,
  harm check), (b) manual shrunk 8 percent toward centroid (crop inside
  the field), (c) top edge moved 12 percent toward bottom edge (crop
  cutting the far row, the failure b22a81f describes), (d) manual
  expanded 8 percent from centroid (crop including case rim).
  Corner error: mean per-corner px, minimized over 4 perimeter
  rotations, same definition as iter11. Also normalized by image width.
  Report angledPhoto gate on the manual quad, refinement return rate,
  and error change where it returns. Frames local only, never copied.
"""
import json
import math
import os

import numpy as np
from PIL import Image

ROOT = os.path.expanduser("~/workspace/board-vision-sim-loop")
LABELS = os.path.join(ROOT, "iter11-corners", "corner-labels-iter11.jsonl")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                   "per-frame-rimgrid-iter13.jsonl")

RAYS = [(math.cos(i * math.pi / 16), math.sin(i * math.pi / 16))
        for i in range(32)]


def board_projection(corners):
    a, b, c, d = [tuple(map(float, p)) for p in corners]
    dx = a[0] - b[0] + c[0] - d[0]
    dy = a[1] - b[1] + c[1] - d[1]
    den = (b[0] - c[0]) * (d[1] - c[1]) - (d[0] - c[0]) * (b[1] - c[1])
    g = (dx * (d[1] - c[1]) - (d[0] - c[0]) * dy) / den
    h = ((b[0] - c[0]) * dy - dx * (b[1] - c[1])) / den

    def project(x, y):
        x = np.asarray(x, float)
        y = np.asarray(y, float)
        w = g * x + h * y + 1
        px = ((b[0] - a[0] + g * b[0]) * x
              + (d[0] - a[0] + h * d[0]) * y + a[0]) / w
        py = ((b[1] - a[1] + g * b[1]) * x
              + (d[1] - a[1] + h * d[1]) * y + a[1]) / w
        return px, py
    return project


def rectify(image, corners):
    """600x500 bilinear, edge clamp, as geometry.ts with allowPadding."""
    h_img, w_img = image.shape[:2]
    project = board_projection(corners)
    xs = np.arange(600) / 599.0
    ys = np.arange(500) / 499.0
    gx, gy = np.meshgrid(xs, ys)
    px, py = project(gx, gy)
    sx = np.clip(px, 0, w_img - 2)
    sy = np.clip(py, 0, h_img - 2)
    ix = np.floor(sx).astype(int)
    iy = np.floor(sy).astype(int)
    fx = (sx - ix)[..., None]
    fy = (sy - iy)[..., None]
    img = image.astype(float)
    top = img[iy, ix] * (1 - fx) + img[iy, ix + 1] * fx
    bot = img[iy + 1, ix] * (1 - fx) + img[iy + 1, ix + 1] * fx
    return top * (1 - fy) + bot * fy


def gradients(frame):
    """Strongest RGB channel derivative at plus/minus 2 px, floor 16."""
    dx = np.zeros(frame.shape[:2] + (3,))
    dy = np.zeros_like(dx)
    dx[:, 2:-2] = frame[:, 4:] - frame[:, :-4]
    dy[2:-2, :] = frame[4:, :] - frame[:-4, :]
    mag = np.sqrt(dx ** 2 + dy ** 2)
    best = mag.max(axis=2)
    chan = mag.argmax(axis=2)
    gx = np.take_along_axis(dx, chan[..., None], 2)[..., 0]
    gy = np.take_along_axis(dy, chan[..., None], 2)[..., 0]
    with np.errstate(invalid="ignore", divide="ignore"):
        gx = np.where(best >= 16, gx / np.maximum(best, 1e-9), 0.0)
        gy = np.where(best >= 16, gy / np.maximum(best, 1e-9), 0.0)
    gx[:2] = gx[-2:] = 0
    gy[:2] = gy[-2:] = 0
    gx[:, :2] = gx[:, -2:] = 0
    gy[:, :2] = gy[:, -2:] = 0
    return gx, gy


def rims(frame):
    gx, gy = gradients(frame)
    ys = np.arange(21, 479, 2)
    ys = ys[(ys <= 222) | (ys >= 278)]
    xs = np.arange(24, 576, 2)
    found = []
    for r in (13, 15, 17, 19, 21):
        score = np.zeros((len(ys), len(xs)))
        for rx, ry in RAYS:
            ox = int(round(rx * r))
            oy = int(round(ry * r * 0.9))
            v = np.abs(gx[np.ix_(ys + oy, xs + ox)] * rx
                       + gy[np.ix_(ys + oy, xs + ox)] * ry)
            score += np.where(v > 0.8, v, 0.0)
        hit_y, hit_x = np.nonzero(score > 24)
        for j, i in zip(hit_y, hit_x):
            found.append((float(score[j, i]), int(xs[i]), int(ys[j])))
    selected = []
    for s, x, y in sorted(found, reverse=True):
        if not any(math.hypot(x - ox, y - oy) < 27
                   for _, ox, oy in selected):
            selected.append((s, x, y))
    return [(x, y, s) for s, x, y in selected]


def bar_axis(frame):
    samples = []
    for i in range(40):
        y = 55 + i * 10
        line = np.zeros(600)
        diff = np.abs(frame[y, 197:407] - frame[y, 193:403])
        line[195:405] = np.minimum(90, diff.max(axis=1))
        samples.append((line, y))
    best, center, slope = 0.0, 300.0, 0.0
    tilt = -0.18
    while tilt < 0.181:
        scores = np.zeros(600)
        for line, y in samples:
            shift = int(round((y - 250) * tilt))
            scores[235:366] += line[235 + shift:366 + shift] / 40
        for x in range(235, 326):
            for width in range(27, 48):
                mid = x + width / 2
                value = (min(scores[x], scores[x + width])
                         - abs(mid - 300) * 0.25
                         - abs(width - 36) * 0.35)
                if value > best:
                    best, center, slope = value, mid, tilt
        tilt += 0.005
    if best <= 27:
        return None, best
    return (lambda y: center + slope * (y - 250)), best


def refine_rim_grid(image, corners):
    """Returns (corners or None, diagnostics dict)."""
    diag = {}
    project = board_projection(corners)
    extended = []
    for u, v in ((-0.13, -0.13), (1.13, -0.13), (1.13, 1.13),
                 (-0.13, 1.13)):
        px, py = project(u, v)
        extended.append((float(px), float(py)))
    frame = rectify(image, extended)
    disks = rims(frame)
    diag["rims"] = len(disks)
    if len(disks) < 18 or len(disks) > 32:
        diag["reject"] = "rim_count"
        return None, diag
    axis, axis_score = bar_axis(frame)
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
                    cost += 160 if col == 6 or col < 0 or col > 12 else \
                        min(160, (p[0] - start - (col + 0.5) * pitch) ** 2)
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
    amap = board_projection(quad)
    for v, row in enumerate(rows):
        mx, my = amap(0.5, v)
        dx = axis(float(my)) - float(mx)
        if abs(dx) > 28:
            diag["reject"] = "axis_anchor"
            return None, diag
        for p in row:
            p[0] += dx
    to_photo = board_projection(extended)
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


def angled_photo(width, height, corners):
    if width > height * 1.48:
        return False
    a, b, c, d = corners
    top = math.hypot(a[0] - b[0], a[1] - b[1])
    bottom = math.hypot(c[0] - d[0], c[1] - d[1])
    return max(top, bottom) > 1.15 * min(top, bottom)


def corner_err(corners, ref):
    c = np.array(corners, float)
    r = np.array(ref, float)
    return float(min(np.sqrt(((c - np.roll(r, k, axis=0)) ** 2)
                              .sum(1)).mean() for k in range(4)))


def perturb(manual, kind):
    m = np.array(manual, float)
    if kind == "manual":
        return m.tolist()
    centroid = m.mean(axis=0)
    if kind == "shrink8":
        return (centroid + (m - centroid) * 0.92).tolist()
    if kind == "expand8":
        return (centroid + (m - centroid) * 1.08).tolist()
    if kind == "topcut12":
        out = m.copy()
        out[0] = m[0] + (m[3] - m[0]) * 0.12
        out[1] = m[1] + (m[2] - m[1]) * 0.12
        return out.tolist()
    raise ValueError(kind)


def main():
    rows = [json.loads(line) for line in open(LABELS)]
    rows = [r for r in rows if r.get("set") == "iter11_new"]
    records = []
    for r in rows:
        image = np.asarray(Image.open(r["frame_path"]).convert("RGB"))
        height, width = image.shape[:2]
        manual = r["board_corners_px"]
        for kind in ("manual", "shrink8", "topcut12", "expand8"):
            init = perturb(manual, kind)
            refined, diag = refine_rim_grid(image, init)
            rec = dict(source_id=r["source_id"], mode=r["mode"],
                       split=r["split"], init=kind,
                       image_wh=[width, height],
                       angled_gate_manual=angled_photo(width, height,
                                                       manual),
                       angled_gate_init=angled_photo(width, height, init),
                       init_err_px=round(corner_err(init, manual), 1),
                       returned=refined is not None, **diag)
            if refined is not None:
                rec["refined_err_px"] = round(corner_err(refined, manual), 1)
                rec["refined_corners"] = [[round(x, 1) for x in p]
                                          for p in refined]
            records.append(rec)
            print(rec["source_id"], r["mode"], r["split"], kind,
                  "gate", rec["angled_gate_init"],
                  "init", rec["init_err_px"], "rims", diag.get("rims"),
                  "returned", rec["returned"],
                  rec.get("refined_err_px", diag.get("reject")))
    with open(OUT, "w") as f:
        for rec in records:
            f.write(json.dumps(rec) + "\n")
    print("wrote", OUT, len(records))


if __name__ == "__main__":
    main()
