#!/usr/bin/env python3
"""Broadcast-realism synthetic backgammon renderer.

Generates full camera frames (board + table + broadcast overlays + optional
hands) with exact field corners and exact signed counts. Local-only data.

This is deliberately 2.5D, not a full 3D engine: the board is rendered flat at
high resolution, stacks are drawn as overlapping checkers with a height offset
and shadow, and a random homography produces the camera tilt. That covers the
variation that breaks real readers (perspective, materials, lighting, overlays,
compression) without a 3D dependency.

Usage:
    python render.py --count 2000 --seed 1000 --out data/board-vision/synth/train
    python render.py --count 200 --seed 2000 --out .../val --split val
"""
import argparse
import json
import math
import multiprocessing as mp
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# Board layer geometry (pre-camera). The field is the playable surface; its
# corners are the labels. Frame and trays live outside it.
LAYER_W, LAYER_H = 1400, 1050
FIELD = (150, 120, 1250, 930)  # x0, y0, x1, y1
BAR_RATIO = 0.08

PALETTES = [
    # field, frame, point A, point B, light, dark
    ("#101a33", "#1b2436", "#1d3f7a", "#e9edf3", "#f2efe6", "#20242b"),  # navy field, blue/white
    ("#0d0f14", "#20232a", "#c8542f", "#1f6f6b", "#f4f0e4", "#1c1b1a"),  # black field, orange/teal
    ("#efe3cf", "#6b4a2e", "#9b4a3d", "#cfc3a5", "#f7f1e3", "#5a1f2a"),  # cream field, rust/grey
    ("#101c16", "#243024", "#c8a83e", "#2f6b4f", "#f3edda", "#2a2118"),  # green field, yellow/green
    ("#141824", "#2a2f3d", "#b23a48", "#e4ddd0", "#efe9dd", "#141418"),  # dark field, red/ivory
    ("#1a2530", "#3a2a22", "#d0a35a", "#7a4a3a", "#f1ead9", "#1a1a1c"),  # teal field, tan/brown
    ("#e9e2d4", "#3c3c42", "#2f5d8a", "#b9a27c", "#fbf7ee", "#3a2b2b"),  # cream field, blue/tan
    ("#0e1526", "#222a3a", "#3b6fb0", "#d9c28f", "#f0ede4", "#181c24"),  # navy field, blue/gold
    ("#141414", "#3a3a3a", "#7a1f2b", "#c9c4b8", "#f5f1e5", "#101012"),  # black field, burgundy/silver
    ("#22303a", "#5a4632", "#c56a3a", "#3d7a78", "#f2ede0", "#242018"),  # slate field, orange/teal
    ("#efe3cf", "#5a3a24", "#8a2f2f", "#20242b", "#f4efe2", "#7a2330"),  # cream field, white/burgundy
    ("#efe3cf", "#6b4a2e", "#2f5d8a", "#c9bda0", "#d8362a", "#17171b"),  # cream field, red/black
    ("#1b1b20", "#3a2a22", "#2f6b4f", "#d8cfbc", "#efe9dd", "#b02a34"),  # black field, ivory/red
    ("#e9dfcc", "#4a3324", "#9c3b2e", "#27312f", "#f2ede0", "#c03a2c"),  # cream field, ivory/red-on-rust
]

RIMS = ["#f4f2ea", "#c9c9c9", "#d6b25e", "#8c8c8c", "#ffffff", "#3a3a3a"]

MATERIALS = ["solid", "ridged", "marble", "embossed", "logo"]

BGS = ["#121417", "#1b2430", "#22301f", "#2a2118", "#1a1a1a", "#0e1418"]

POINT_ORDER_TOP = list(range(13, 25))      # left to right
POINT_ORDER_BOTTOM = list(range(12, 0, -1))  # left to right


def hexrgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def shade(rgb, f):
    return tuple(max(0, min(255, int(c * f))) for c in rgb)


def mix(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


def sample_position(rng):
    """Return {point: (count, side)}, bar {side: n}, off {side: n}."""
    phase = rng.choices(["opening", "midgame", "race", "bearoff"],
                        weights=[0.12, 0.48, 0.20, 0.20])[0]
    if phase == "opening":
        off = {"light": 0, "dark": 0}
        bar = {"light": rng.choice([0, 0, 0, 1]), "dark": rng.choice([0, 0, 0, 1])}
    elif phase == "race":
        off = {"light": rng.randint(0, 7), "dark": rng.randint(0, 7)}
        bar = {"light": rng.choice([0, 0, 1]), "dark": rng.choice([0, 0, 1])}
    elif phase == "bearoff":
        off = {"light": rng.randint(4, 13), "dark": rng.randint(4, 13)}
        bar = {"light": 0, "dark": 0}
    else:
        off = {"light": rng.choice([0, 0, 0, 1]), "dark": rng.choice([0, 0, 0, 1])}
        bar = {"light": rng.choice([0, 0, 1, 2]), "dark": rng.choice([0, 0, 1, 2])}

    points = {}
    used = set()
    for side in ("light", "dark"):
        on_board = 15 - off[side] - bar[side]
        if on_board <= 0:
            continue
        if phase == "opening":
            k = rng.randint(min(6, on_board), min(12, on_board))
        elif phase == "bearoff":
            k = rng.randint(1, min(5, on_board))
        elif phase == "race":
            k = rng.randint(min(3, on_board), min(9, on_board))
        else:
            k = rng.randint(min(4, on_board), min(11, on_board))
        choices = [p for p in range(1, 25) if p not in used]
        if k > len(choices):
            continue
        chosen = rng.sample(choices, k)
        used.update(chosen)
        # Random composition of on_board into k positive parts, capped at 6
        # (occasionally taller). Redistribute overflow.
        counts = [1] * k
        rest = on_board - k
        cap = rng.choice([5, 6, 6, 8])
        guard = 0
        while rest > 0 and guard < 500:
            guard += 1
            i = rng.randrange(k)
            if counts[i] < cap:
                counts[i] += 1
                rest -= 1
        j = 0
        while rest > 0:
            counts[j % k] += 1
            rest -= 1
            j += 1
        rng.shuffle(chosen)
        for p, c in zip(chosen, counts):
            points[p] = (c, side)
    return {"phase": phase, "points": points, "bar": bar, "off": off,
            "positive_is_lighter": True}


def luma(rgb):
    r, g, b = rgb
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ensure_contrast(field, tri, min_delta=45.0):
    """Push a triangle color away from the field until they differ in luma."""
    if abs(luma(tri) - luma(field)) >= min_delta:
        return tri
    target = (0, 0, 0) if luma(tri) < luma(field) else (255, 255, 255)
    for i in range(1, 21):
        c = mix(tri, target, i / 20.0)
        if abs(luma(c) - luma(field)) >= min_delta:
            return c
    return target


def make_theme(rng):
    base = list(rng.choice(PALETTES))
    # Occasionally perturb the palette so colors do not overfit.
    for i in (0, 1, 2, 3, 4, 5):
        base[i] = shade(hexrgb(base[i]), rng.uniform(0.75, 1.25))
    base[2] = ensure_contrast(base[0], base[2])
    base[3] = ensure_contrast(base[0], base[3])
    # Low-contrast checker themes. Real broadcasts put burgundy on burgundy
    # points or red on a red field; the reader must use shape and small colour
    # deltas there. Blend one checker set toward the field or a triangle while
    # keeping a floor on the visible colour difference.
    blended = None
    if rng.random() < 0.55:
        anchor = rng.choice([base[0], base[0], base[2], base[3]])
        which = rng.choice([4, 5])
        t = rng.uniform(0.45, 0.90)
        cand = mix(base[which], anchor, t)
        while t > 0.15 and sum(abs(cand[i] - anchor[i]) for i in range(3)) < 20:
            t -= 0.1
            cand = mix(base[which], anchor, t)
        base[which] = cand
        blended = which
    theme = {
        "field": base[0], "frame": base[1], "tri": [base[2], base[3]],
        "light": base[4], "dark": base[5],
        "rim_light": (hexrgb(rng.choice(RIMS)) if rng.random() < 0.15
                      else shade(base[4], rng.uniform(0.55, 0.80))),
        "rim_dark": (hexrgb(rng.choice(RIMS)) if rng.random() < 0.15
                     else shade(base[5], rng.uniform(0.55, 0.80))),
        "mat_light": rng.choice(MATERIALS), "mat_dark": rng.choice(MATERIALS),
        "bg": hexrgb(rng.choice(BGS)),
        "grain": rng.uniform(0.0, 1.0),
        "point_len": rng.uniform(0.62, 0.86),
        "light_dir": rng.uniform(0, 2 * math.pi),
    }
    if blended is not None:
        color_key, rim_key = ("light", "rim_light") if blended == 4 else ("dark", "rim_dark")
        color = theme[color_key]
        if abs(luma(theme[rim_key]) - luma(color)) < 22:
            theme[rim_key] = ensure_contrast(color, theme[rim_key], 22)
    return theme


def checker_sprite(r, color, rim, material, rng):
    """RGBA checker at 2r x 2r, drawn bottom-up."""
    s = int(r * 2 + 6)
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = cy = s // 2
    # shadow
    d.ellipse([cx - r + 2, cy - r + 3, cx + r + 2, cy + r + 3], fill=(0, 0, 0, 90))
    # rim
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=rim + (255,))
    r2 = r * 0.84
    d.ellipse([cx - r2, cy - r2, cx + r2, cy + r2], fill=color + (255,))
    if material == "ridged":
        for k in range(3):
            rr = r2 * (0.78 - 0.12 * k)
            d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=shade(color, 0.72) + (220,),
                      width=max(1, int(r * 0.05)))
    elif material == "marble":
        for k in range(3):
            off = (rng.random() - 0.5) * r * 0.5
            d.arc([cx - r2 * 0.9, cy - r2 * 0.9 + off, cx + r2 * 0.9, cy + r2 * 0.9 + off],
                  200, 340, fill=shade(color, 0.65) + (160,), width=max(1, int(r * 0.06)))
    elif material == "embossed":
        rr = r2 * 0.55
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=shade(color, 1.25) + (180,),
                  width=max(1, int(r * 0.05)))
    elif material == "logo":
        d.ellipse([cx - r2 * 0.5, cy - r2 * 0.5, cx + r2 * 0.5, cy + r2 * 0.5],
                  fill=shade(color, 0.82) + (255,))
    # soft, occasional specular (real checkers are mostly matte)
    if rng.random() < 0.55:
        hr = r * rng.uniform(0.10, 0.22)
        hx = cx - r * rng.uniform(0.20, 0.40)
        hy = cy - r * rng.uniform(0.24, 0.44)
        d.ellipse([hx - hr, hy - hr * 0.6, hx + hr, hy + hr * 0.6],
                  fill=(255, 255, 255, rng.randint(18, 45)))
    return im


def draw_stack(im, sprite_cache, cx, cy, count, r, color, rim, material, rng,
               dx=0.0, dy=0.0):
    """Draw `count` checkers bottom-to-top with a height offset."""
    for j in range(count):
        ox = dx * j + (rng.random() - 0.5) * r * 0.05
        oy = dy * j + (rng.random() - 0.5) * r * 0.04
        key = (int(r), color, rim, material)
        if key not in sprite_cache:
            sprite_cache[key] = checker_sprite(r, color, rim, material, rng)
        sp = sprite_cache[key]
        im.alpha_composite(sp, (int(cx - sp.width / 2 + ox), int(cy - sp.height / 2 + oy)))


def make_board_layer(theme, pos, rng):
    layer = Image.new("RGBA", (LAYER_W, LAYER_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    fx0, fy0, fx1, fy1 = FIELD
    fw, fh = fx1 - fx0, fy1 - fy0
    bar_w = fw * BAR_RATIO
    half_w = (fw - bar_w) / 2
    col_w = half_w / 6
    half_h = fh / 2
    r = min(col_w * rng.uniform(0.40, 0.52), half_h * 0.12)

    # frame
    margin = 70
    d.rounded_rectangle([fx0 - margin, fy0 - margin, fx1 + margin, fy1 + margin],
                        radius=26, fill=theme["frame"] + (255,), outline=shade(theme["frame"], 1.3) + (255,), width=4)
    # trays
    d.rectangle([8, fy0 - 10, fx0 - margin - 8, fy1 + 10], fill=shade(theme["frame"], 0.7) + (255,))
    d.rectangle([fx1 + margin + 8, fy0 - 10, LAYER_W - 8, fy1 + 10], fill=shade(theme["frame"], 0.7) + (255,))

    # field
    d.rectangle([fx0, fy0, fx1, fy1], fill=theme["field"] + (255,))
    if theme["grain"] > 0.35:
        # structured grain, low amplitude
        g = Image.new("L", (fw, fh), 0)
        gd = ImageDraw.Draw(g)
        for _ in range(80):
            x = rng.randrange(0, fw)
            gd.line([(x, 0), (x + rng.randint(-12, 12), fh)], fill=rng.randint(6, 18), width=1)
        g = g.filter(ImageFilter.GaussianBlur(1.2))
        layer.paste(Image.merge("RGBA", (
            Image.new("L", (fw, fh), 0), Image.new("L", (fw, fh), 0),
            Image.new("L", (fw, fh), 0), g)), (fx0, fy0), g)

    # points (triangles) and edge lines
    bar_x0 = fx0 + half_w
    bar_x1 = bar_x0 + bar_w
    for side_i, (x_start, cols) in enumerate(((fx0, 6), (bar_x1, 6))):
        for c in range(cols):
            x0 = x_start + c * col_w
            x1 = x0 + col_w
            color = theme["tri"][c % 2]
            d.polygon([(x0 + 2, fy0), (x1 - 2, fy0), ((x0 + x1) / 2, fy0 + half_h * theme["point_len"])],
                      fill=color + (255,))
            d.polygon([(x0 + 2, fy1), (x1 - 2, fy1), ((x0 + x1) / 2, fy1 - half_h * theme["point_len"])],
                      fill=color + (255,))
            # subtle edge
            d.line([(x0, fy0), ((x0 + x1) / 2, fy0 + half_h * theme["point_len"])], fill=shade(color, 0.8) + (120,), width=1)

    # bar
    d.rectangle([bar_x0, fy0, bar_x1, fy1], fill=shade(theme["field"], 0.72) + (255,))
    d.line([((bar_x0 + bar_x1) / 2, fy0), ((bar_x0 + bar_x1) / 2, fy1)],
           fill=shade(theme["frame"], 1.5) + (200,), width=3)

    cache = {}
    centers = {}

    def col_center(col):
        """x center for logical column 0..11, skipping the bar."""
        if col < 6:
            return fx0 + col * col_w + col_w / 2
        return bar_x1 + (col - 6) * col_w + col_w / 2

    # point checkers
    for p, (count, side) in pos["points"].items():
        if p >= 13:
            col = p - 13
            cx = col_center(col)
            base_y = fy0 + r + 6
            inward = 1
        else:
            col = 12 - p
            cx = col_center(col)
            base_y = fy1 - r - 6
            inward = -1
        dx = r * 0.015
        dy = r * rng.uniform(0.10, 0.24) + inward * r * 0.04
        # height offset toward the near (bottom) edge, plus a touch inward
        draw_stack(layer, cache, cx, base_y, count, r,
                   theme["light"] if side == "light" else theme["dark"],
                   theme["rim_light"] if side == "light" else theme["rim_dark"],
                   theme["mat_light"] if side == "light" else theme["mat_dark"],
                   rng, dx=dx, dy=dy)
        mid = (count - 1) / 2.0
        centers[p] = (cx + dx * mid, base_y + dy * mid, r)

    # bar checkers: light stacked down from the top, dark up from the bottom
    bx = (bar_x0 + bar_x1) / 2
    for side in ("light", "dark"):
        n = pos["bar"][side]
        if n <= 0:
            continue
        cy = fy0 + r * 0.9 + 8 if side == "light" else fy1 - r * 0.9 - 8
        dy = r * 0.18 * (1 if side == "light" else -1)
        draw_stack(layer, cache, bx, cy, n, r * 0.8,
                   theme["light"] if side == "light" else theme["dark"],
                   theme["rim_light"] if side == "light" else theme["rim_dark"],
                   theme["mat_light"] if side == "light" else theme["mat_dark"],
                   rng, dx=0, dy=dy)
        centers["bar_" + side] = (bx, cy + dy * (n - 1) / 2.0, r * 0.8)

    # off-tray checkers (outside the field, not labeled by the reader)
    rr = r * 0.5
    for side, x0 in (("light", 12), ("dark", fx1 + margin + 16)):
        n = pos["off"][side]
        for i in range(min(n, 15)):
            cx = x0 + (i % 2) * rr * 2.2
            cy = fy0 + 24 + (i // 2) * rr * 2.2
            draw_stack(layer, cache, cx, cy, 1, rr,
                       theme["light"] if side == "light" else theme["dark"],
                       theme["rim_light"] if side == "light" else theme["rim_dark"],
                       theme["mat_light"] if side == "light" else theme["mat_dark"], rng)

    # dice / cube distractors
    if rng.random() < 0.55:
        for _ in range(rng.randint(1, 2)):
            x = rng.uniform(fx0 + col_w, fx1 - col_w)
            y = rng.uniform(fy0 + half_h * 0.35, fy1 - half_h * 0.35)
            s = r * 0.9
            d.rounded_rectangle([x, y, x + s, y + s], radius=3, fill=(245, 242, 230, 255),
                                outline=(180, 176, 165, 255))
            for pip in range(rng.randint(1, 6)):
                px = x + s * (0.28 + 0.44 * ((pip % 3) / 2))
                py = y + s * (0.28 + 0.44 * ((pip // 3) / 1))
                pr = s * 0.07
                d.ellipse([px - pr, py - pr, px + pr, py + pr], fill=(40, 40, 40, 255))
    return layer, centers


def project(H, x, y):
    v = H @ np.array([x, y, 1.0])
    return float(v[0] / v[2]), float(v[1] / v[2])


def homography(src, dst):
    A, b = [], []
    for (x, y), (u, v) in zip(src, dst):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        b.extend([u, v])
    h = np.linalg.solve(np.array(A, dtype=float), np.array(b, dtype=float))
    return np.array([[h[0], h[1], h[2]], [h[3], h[4], h[5]], [h[6], h[7], 1.0]])


def target_quad(size, rng):
    W, H = size
    field_aspect = (FIELD[2] - FIELD[0]) / (FIELD[3] - FIELD[1])

    # Pick a board size that keeps the whole field inside the frame (real
    # broadcasts show the whole board, usually with a side panel).
    bw = W * rng.uniform(0.58, 0.86)
    bh = bw / field_aspect
    max_bh = H * rng.uniform(0.60, 0.82)
    if bh > max_bh:
        bh = max_bh
        bw = bh * field_aspect

    rot = math.radians(rng.uniform(-5, 5))
    tilt = rng.uniform(0.0, 0.18)
    skew = rng.uniform(-0.035, 0.035)

    # Half-extent including rotation/tilt slack, so the quad never clips.
    pad_x = bw * (0.5 * (abs(math.cos(rot)) + abs(math.sin(rot))) + 0.06)
    pad_y = bh * (0.5 * (abs(math.cos(rot)) + abs(math.sin(rot))) + 0.06)
    cx = W / 2 if 2 * pad_x >= W else min(max(W * rng.uniform(0.45, 0.55), pad_x), W - pad_x)
    cy = H / 2 if 2 * pad_y >= H else min(max(H * rng.uniform(0.47, 0.55), pad_y), H - pad_y)

    pts = [(-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5)]
    out = []
    for px, py in pts:
        x = px * bw
        y = py * bh
        # perspective: shrink far edge, shear
        shrink = 1.0 - tilt * (py + 0.5) * 0.5
        x *= shrink
        y *= 1.0 - tilt * 0.25
        x += y * skew
        xr = x * math.cos(rot) - y * math.sin(rot)
        yr = x * math.sin(rot) + y * math.cos(rot)
        out.append((cx + xr, cy + yr))
    return out


def make_background(size, theme, rng):
    W, H = size
    bg = Image.new("RGB", size, theme["bg"])
    d = ImageDraw.Draw(bg)
    # soft table/room bands
    for _ in range(rng.randint(2, 5)):
        y = rng.randrange(0, H)
        h = rng.randrange(H // 20, H // 4)
        d.rectangle([0, y, W, y + h], fill=shade(theme["bg"], rng.uniform(0.8, 1.25)))
    bg = bg.filter(ImageFilter.GaussianBlur(rng.uniform(2, 9)))
    return bg


def add_panel(img, rng, theme, board_layer):
    W, H = img.size
    d = ImageDraw.Draw(img, "RGBA")
    regions = []
    if rng.random() < 0.72:
        w = int(W * rng.uniform(0.16, 0.27))
        x0 = W - w
        panel = Image.new("RGBA", (w, H), shade(theme["bg"], rng.uniform(1.1, 1.5)) + (255,))
        pd = ImageDraw.Draw(panel)
        pd.rectangle([0, 0, w, H], outline=(255, 255, 255, 40), width=2)
        try:
            font = ImageFont.load_default(size=max(12, int(H * 0.022)))
            big = ImageFont.load_default(size=max(18, int(H * 0.036)))
        except Exception:
            font = big = ImageFont.load_default()
        for i in range(rng.randint(2, 4)):
            y = int(H * (0.12 + 0.2 * i))
            pd.text((14, y), rng.choice(["PLAYERS CUP", "MATCH SCORE", "PIP COUNT", "BODGER", "KEISLER"]),
                    fill=(240, 240, 240, 230), font=font)
            pd.text((14, y + int(H * 0.04)), rng.choice(["0", "1", "2", "5", "7", "11", "15"]),
                    fill=(255, 220, 120, 240), font=big)
        img.paste(panel, (x0, 0), panel)
        d = ImageDraw.Draw(img, "RGBA")
        regions.append(("rect", "panel", x0, 0, W, H))
    if rng.random() < 0.5:
        h = int(H * 0.10)
        d.rectangle([0, 0, W, h], fill=(10, 12, 18, 190))
        try:
            font = ImageFont.load_default(size=max(14, int(H * 0.030)))
        except Exception:
            font = ImageFont.load_default()
        d.text((int(W * 0.04), int(H * 0.022)), rng.choice(["BODGER MILLERD", "THOMAS KEISLER", "PLAYERS CUP ROUND 2"]),
               fill=(245, 245, 245, 235), font=font)
        regions.append(("rect", "banner", 0, 0, W, h))
    if rng.random() < 0.38:
        # inset camera: a second board at a different angle, a hard distractor
        iw = int(W * rng.uniform(0.13, 0.22))
        ih = int(iw * 0.62)
        x = W - iw - int(W * 0.02)
        y = H - ih - int(H * 0.03)
        try:
            inset = board_layer.resize((iw * 2, int(iw * 2 * LAYER_H / LAYER_W)), Image.BILINEAR)
            inset = inset.crop((int(iw * 0.35), int(iw * 0.2), int(iw * 1.65), int(iw * 0.2) + ih * 2))
            inset = inset.resize((iw, ih), Image.BILINEAR).convert("RGB")
        except Exception:
            inset = Image.new("RGB", (iw, ih), (20, 30, 50))
        d.rectangle([x - 3, y - 3, x + iw + 3, y + ih + 3], fill=(15, 18, 24, 255))
        img.paste(inset, (x, y))
        d = ImageDraw.Draw(img, "RGBA")
        regions.append(("rect", "inset", x - 3, y - 3, x + iw + 3, y + ih + 3))
    if rng.random() < 0.30:
        # name plates
        for x in (int(W * 0.02), int(W * 0.72)):
            d.rounded_rectangle([x, H - int(H * 0.08), x + int(W * 0.24), H - int(H * 0.02)],
                                radius=8, fill=(10, 12, 18, 210))
            regions.append(("rect", "nameplate", x, H - int(H * 0.08),
                            x + int(W * 0.24), H - int(H * 0.02)))
    return regions


def add_hand(img, rng, theme):
    W, H = img.size
    d = ImageDraw.Draw(img, "RGBA")
    regions = []
    for _ in range(rng.randint(1, 2)):
        cx = rng.uniform(W * 0.2, W * 0.8)
        cy = rng.uniform(H * 0.3, H * 0.8)
        w = rng.uniform(W * 0.05, W * 0.14)
        h = rng.uniform(H * 0.10, H * 0.24)
        skin = rng.choice([(224, 172, 140), (196, 140, 108), (160, 104, 76), (236, 190, 160)])
        d.ellipse([cx - w, cy - h, cx + w, cy + h], fill=skin + (235,))
        # shadow
        d.ellipse([cx - w + 8, cy - h + 10, cx + w + 8, cy + h + 10], fill=(0, 0, 0, 55))
        # fingers
        for k in range(4):
            fx = cx - w * 0.7 + k * w * 0.45
            d.ellipse([fx - w * 0.10, cy + h * 0.55, fx + w * 0.10, cy + h * 0.95], fill=skin + (235,))
        regions.append(("ellipse", "hand", cx, cy, w, h))
    return regions


def postprocess(img, rng, theme, size):
    W, H = size
    arr = np.asarray(img).astype(np.float32)
    # directional light
    yy, xx = np.mgrid[0:H, 0:W]
    ang = theme["light_dir"]
    gx = (xx / max(1, W - 1)) - 0.5
    gy = (yy / max(1, H - 1)) - 0.5
    grad = 0.82 + 0.30 * (np.cos(ang) * gx + np.sin(ang) * gy + 0.5)
    arr *= grad[..., None]
    # color cast
    cast = np.array([rng.uniform(0.90, 1.10), rng.uniform(0.90, 1.10), rng.uniform(0.90, 1.10)], np.float32)
    arr *= cast
    # vignette
    v = 1.0 - 0.35 * ((gx ** 2 + gy ** 2) * 2.0)
    arr *= np.clip(v, 0.55, 1.0)[..., None]
    # noise
    arr += np.random.default_rng(rng.randrange(1 << 30)).normal(0, rng.uniform(1.0, 6.0), arr.shape)
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    out = Image.fromarray(arr)
    if rng.random() < 0.45:
        out = out.filter(ImageFilter.GaussianBlur(rng.uniform(0.2, 1.0)))
    return out


def render_one(seed, split, size=(1280, 720)):
    rng = random.Random(seed)
    np.random.seed(seed & 0x7FFFFFFF)
    theme = make_theme(rng)
    pos = sample_position(rng)
    size = (int(size[0]), int(size[1]))
    layer, layer_centers = make_board_layer(theme, pos, rng)
    bg = make_background(size, theme, rng)

    src = [(FIELD[0], FIELD[1]), (FIELD[2], FIELD[1]), (FIELD[2], FIELD[3]), (FIELD[0], FIELD[3])]
    dst = target_quad(size, rng)
    H = homography(src, dst)
    Hinv = np.linalg.inv(H)
    coeffs = (Hinv[0, 0], Hinv[0, 1], Hinv[0, 2],
              Hinv[1, 0], Hinv[1, 1], Hinv[1, 2],
              Hinv[2, 0], Hinv[2, 1])
    warped = layer.transform(size, Image.PERSPECTIVE, coeffs, resample=Image.BILINEAR,
                             fillcolor=(0, 0, 0, 0))
    # board shadow
    d = ImageDraw.Draw(bg, "RGBA")
    shadow = [(x + 12, y + 16) for x, y in dst]
    d.polygon(shadow, fill=(0, 0, 0, 90))
    bg = bg.filter(ImageFilter.GaussianBlur(6))
    bg.paste(warped, (0, 0), warped)
    img = bg.convert("RGB")

    occluders = []
    if rng.random() < 0.20:
        occluders += add_hand(img, rng, theme)
    occluders += add_panel(img, rng, theme, layer)
    img = postprocess(img, rng, theme, size)

    pos_side = "light" if luma(theme["light"]) >= luma(theme["dark"]) else "dark"
    neg_side = "dark" if pos_side == "light" else "light"

    def proj_radius(x, y, rad):
        u, v = project(H, x, y)
        ux, vx = project(H, x + rad, y)
        uy, vy = project(H, x, y + rad)
        rr = max(1.0, math.hypot(ux - u, vx - v), math.hypot(uy - u, vy - v))
        return u, v, rr

    def hits(u, v, rr, region):
        if region[0] == "rect":
            _, _, x0, y0, x1, y1 = region
            nx = min(max(u, x0), x1)
            ny = min(max(v, y0), y1)
            return math.hypot(u - nx, v - ny) <= rr
        _, _, ex, ey, rx, ry = region
        return ((u - ex) / (rx + rr)) ** 2 + ((v - ey) / (ry + rr)) ** 2 <= 1.0

    def covered(qx, qy, rad):
        u, v, rr = proj_radius(qx, qy, rad)
        return any(hits(u, v, rr, r) for r in occluders)

    occluded_points = sorted(p for p, geo in layer_centers.items()
                             if isinstance(p, int) and covered(*geo))
    occluded_bar = {}
    for side in ("light", "dark"):
        tag = "positive" if side == pos_side else "negative"
        geo = layer_centers.get("bar_" + side)
        occluded_bar[tag] = bool(geo and covered(*geo))
    occluded = bool(occluded_points or any(occluded_bar.values()))

    # labels: signed counts in canonical order (index 0 = point 1).
    # Positive is always the higher-luminance checker set, matching real labels.
    points = [0] * 24
    for p, (c, side) in pos["points"].items():
        points[p - 1] = c if side == pos_side else -c
    label = {
        "version": 2, "seed": seed, "split": split, "source": "synthetic",
        "image_size": list(size),
        "corners": [[round(x, 2), round(y, 2)] for x, y in dst],
        "bar_ratio": BAR_RATIO,
        "points": points,
        "bar": {"positive": pos["bar"][pos_side], "negative": pos["bar"][neg_side]},
        "borne_off": {"positive": pos["off"][pos_side], "negative": pos["off"][neg_side]},
        "borne_off_inferred": False,
        "positive_is_lighter": True,
        "positive_color": list(theme[pos_side]),
        "negative_color": list(theme[neg_side]),
        "phase": pos["phase"],
        "occluded": occluded,
        "occluded_points": occluded_points,
        "occluded_bar": occluded_bar,
        "occluders": sorted({r[1] for r in occluders}),
        "theme": {k: (list(v) if isinstance(v, tuple) else v) for k, v in theme.items()},
    }
    return img, label


def worker(job):
    seed, split, size, outdir, index, quality = job
    img, label = render_one(seed, split, size)
    stem = f"{split}-{index:06d}-{seed}"
    path = os.path.join(outdir, "images", stem + ".jpg")
    img.save(path, quality=quality, subsampling=2)
    label["image"] = os.path.join("images", stem + ".jpg")
    return label


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=2000)
    ap.add_argument("--seed", type=int, default=1000)
    ap.add_argument("--split", default="train")
    ap.add_argument("--out", required=True)
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 1))
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=720)
    ap.add_argument("--quality", type=int, default=85)
    ap.add_argument("--shard", type=int, default=0)
    ap.add_argument("--shards", type=int, default=1)
    args = ap.parse_args()

    os.makedirs(os.path.join(args.out, "images"), exist_ok=True)
    seeds = list(range(args.seed, args.seed + args.count))
    seeds = seeds[args.shard::args.shards]
    jobs = [(s, args.split, (args.width, args.height), args.out, i, args.quality)
            for i, s in enumerate(seeds)]
    manifest_path = os.path.join(args.out, f"labels-{args.split}-{args.shard:03d}.jsonl")
    done = 0
    with mp.Pool(args.jobs) as pool, open(manifest_path, "w") as f:
        for label in pool.imap_unordered(worker, jobs, chunksize=8):
            f.write(json.dumps(label) + "\n")
            done += 1
            if done % 50 == 0:
                print(f"{done}/{len(jobs)}", flush=True)
    print(f"wrote {done} images to {args.out} ({manifest_path})")


if __name__ == "__main__":
    main()
