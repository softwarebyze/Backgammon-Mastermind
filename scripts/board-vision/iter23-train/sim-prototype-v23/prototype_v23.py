#!/usr/bin/env python3
"""Iteration 9 synthetic (see RESULTS-v9.md; v8 notes inherited below).

V9 delta: point head warm started from v6, v8 bar head frozen.
Measured auto-corner affine jitter (expanded94, source-balanced
empirical tuples, diagnosis-corners-v9.json) applied as a whole
image warp variant, mild style registration halved so total jitter
matches the measured distribution instead of stacking broad v7
jitter on top. V6 loss weights unchanged. Malta red-on-red and
Oslo pale grey themes at 10 percent in the themes ablation only,
positive always the lighter set. No real labels in training.

Iteration 8 synthetic backgammon board vision prototype.

V8 delta from v7/v6 (see RESULTS-v8.md and diagnosis-bar-v6.md):
dedicated bar head with a vertically centered, neighbor-masked bar
crop (inference_v8.py); point strips and weights stay v6 phase A.
Renderer bar geometry fix: real bar checkers sit near the vertical
center of the bar, often straddling the half boundary, not stacked
from the field edge as in v6/v7. Bar stacks now center near y 135
with per-side vertical jitter, horizontal jitter, and separation
when both sides are on the bar; 20 percent keep the old edge
placement for convention robustness. Bar spine width range narrows
to 10..24 px (real spines are narrow rails; the old 18..30 range
was mostly overwritten by point polygons anyway). Bar sampling
weights revert to v6 (x3, endgame x2); v7 doubling overshot and
bar nonzero got worse. Themes return to the v6 mix proportions
plus a small generic targeted set (white versus black on green
and purple, red versus black on grey) at 10 percent. No Danish
appearance theme: the Danish failure is a sign mapping bug, see
diagnosis-bar-v6.md. No real labels used in
training. Mandatory review retained.

Iteration 7 synthetic backgammon board vision prototype.

V7 delta from v6 (see RESULTS-v7.md and diagnosis-v6.md): architecture
unchanged, full warm start from v6 phase A, empty versus occupied loss
rebalance candidates, hard color-pair themes raised to 40 percent,
bar sampling and nonzero-bar loss raised, broad registration slice
raised to 20 percent for auto-corner empty-point robustness. The v6
notes below are inherited history.

Iteration 6 synthetic backgammon board vision prototype.

V6 delta from v5 (see RESULTS-v6.md and diagnosis-v5.md): wider
48 px strips with zoned neighbor-context pooling, partial warm
start from v5, hard color-pair themes (red positive versus black,
white versus gray, mint versus gray, green versus orange, red
versus brown), occupied and tall-stack and bar loss upweighting
with focal-ish detached weighting, bar and tall-stack sampling
upweighting, mild registration only (phase C level), more boards
and epochs than v5. The main() below is the inherited v5 driver
and is not used for v6; train_v6.py drives training.

Worker A (geometry + retrain). Warm start from v4 weights
(../sim-prototype-v4/model_v4.npz). Architecture unchanged
(20/28/28/112, 96169 parameters). No real labeled frames are used for
training. Downloaded frames are local evaluation data only and are
never committed. Mandatory human review is retained in the product
flow; nothing here weakens the decline bar.

Geometry fix (the headline change). Old v1 to v4 canonical centers
inside the field rect x 24..312 (center 168) were
  left  35 + 22*i, i in 0..5  -> 35..145
  right 197 + 22*i, i in 0..5 -> 197..307
  bar 174
so the left margin was 11 px, the right margin 5 px, the block
midpoint 171, and the bar 6 px right of field center. A symmetric
real board warped onto the same field rect puts centers at
  left  38 + 22*i -> 38..148
  right 188 + 22*i -> 188..298
  bar 168
with both outer margins 14 px and 20 px from bar to adjacent centers.
v5 uses the symmetric centers consistently in the renderer (point
polygons and checker stacks), in inference strip extraction
(inference_v5.py BOXES), and therefore in real-frame evaluation,
whose warp target field rect (24, 20)-(312, 250) is unchanged. Tray
center stays 326 (tray panel 312..340, outside the field rect).
Iteration 4 diagnosis: symmetric extraction alone, v3 weights, moved
real per-point accuracy 61.8 to 68.3 percent (diagnostic on the
labels, not a held-out claim).

Systematic registration randomization in training (per board, in
sample_style, plus a reg_mix extraction variant):
  pitch scale (point_scale about field center 168) about 0.90..1.04,
  with tray/rail-inclusive corner modes that correlate pitch shrink
  with a global dx shift; independent left and right block offsets
  plus/minus 6 px; global dx plus/minus 8, dy plus/minus 6; stack
  base inset 0..8 px per row; wider field inset variation; warp
  anisotropy sx/sy about 0.80..1.25 and keystone asymmetry jitter,
  so checkers render as ellipses as on real rectified boards.
Real-board themes: dark saturated fields (navy, green, purple, grey,
teal), point colors white/cream versus red/black/blue/orange with a
checker color equal to one point color on most real-theme boards
(40 percent of training themes), small luminance-gap pairs
(red/black, green/orange, mint/gray) with sign by measured luminance
ordering (positive is the higher-luminance set). Checker diameter
mostly 20..26 px, stack spacing mostly 0.75..1.15 times diameter
(separated stacks), nonzero bar upweighted in position sampling and
in the loss (bar nonzero x3, occupied points x1.5).

Synthetic numbers from this script say nothing about real accuracy.
Real frames are measured separately by eval_v5.py on the snapshot
labels file in this directory. Metrics tuned or selected on those
77 frames are development-set metrics, flagged as such.
"""

import argparse
import colorsys
import io
import json
import math
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from inference_v23 import (extract_features, forward as cnn_forward,  # noqa: E402
                          PARAM_KEYS, TEMPERATURE,
                          apply_temperature)

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 360, 270
STRIP_W, STRIP_H = 48, 112
FEAT_W, FEAT_H = 12, 28
FEAT_DIM = FEAT_W * FEAT_H * 3
N_STRIPS = 28
N_CLASSES = 17  # signed counts -8..8
LABEL_OFFSET = 8

POINT_CENTERS_X = [38 + 22 * i for i in range(6)] + [188 + 22 * i for i in range(6)]
BAR_X = 168
TRAY_X = 326
TOP_Y = (20, 132)
BOTTOM_Y = (138, 250)

# theme: field, point_a, point_b, frame, light_checker, dark_checker, table
TRAIN_THEMES = [
    ((233, 221, 192), (166, 116, 76), (104, 72, 48), (92, 62, 40), (246, 240, 224), (52, 40, 34), (120, 96, 74)),
    ((196, 210, 184), (110, 138, 104), (70, 96, 72), (74, 84, 62), (240, 238, 220), (40, 52, 44), (96, 104, 88)),
    ((184, 198, 216), (104, 128, 160), (66, 88, 124), (58, 72, 96), (238, 242, 246), (34, 44, 66), (84, 96, 116)),
    ((224, 202, 172), (176, 128, 84), (128, 84, 52), (104, 72, 46), (250, 236, 210), (74, 48, 30), (132, 104, 78)),
    ((214, 214, 206), (148, 148, 142), (96, 96, 94), (70, 70, 70), (248, 248, 244), (36, 36, 38), (110, 108, 104)),
    ((206, 188, 204), (146, 112, 150), (98, 72, 108), (82, 60, 92), (244, 232, 240), (52, 36, 62), (116, 98, 122)),
]
# Held-out themes: different hues, same light-versus-dark checker ordering.
TEST_THEMES = [
    ((222, 196, 188), (158, 96, 88), (108, 58, 56), (88, 52, 50), (248, 232, 226), (62, 34, 36), (126, 92, 86)),
    ((188, 214, 210), (96, 150, 144), (58, 108, 104), (52, 88, 86), (236, 246, 238), (30, 62, 60), (88, 118, 112)),
    ((228, 216, 176), (184, 152, 92), (132, 104, 58), (110, 88, 54), (252, 244, 214), (84, 64, 34), (140, 120, 88)),
    ((198, 204, 224), (124, 132, 176), (84, 92, 140), (66, 72, 110), (240, 238, 250), (44, 48, 84), (102, 108, 136)),
]

SLICES = ["clean", "glare", "tilt", "dim", "overlap", "hand"]


def jitter_color(rng, color, amt=10):
    return tuple(int(np.clip(c + rng.integers(-amt, amt + 1), 0, 255)) for c in color)


def scale_color(color, factor):
    return tuple(int(np.clip(c * factor, 0, 255)) for c in color)


def sample_position(rng):
    """Return signed labels for 28 strips, 15 checkers per side."""
    labels = np.zeros(N_STRIPS, dtype=np.int64)
    mode = rng.random()
    if mode < 0.25:
        # Opening-like stacks, then random moves.
        light_pts = rng.choice(24, size=4, replace=False)
        rest = [p for p in range(24) if p not in set(light_pts.tolist())]
        dark_pts = rng.choice(rest, size=4, replace=False)
        for pts, sign in ((light_pts, 1), (dark_pts, -1)):
            for p, c in zip(pts, (2, 5, 3, 5)):
                labels[p] = sign * c
        for _ in range(int(rng.integers(0, 14))):
            src = int(rng.choice(np.nonzero(labels)[0]))
            sign = 1 if labels[src] > 0 else -1
            dst_choices = [i for i in range(N_STRIPS)
                           if labels[i] == 0 or np.sign(labels[i]) == sign]
            dst = int(rng.choice(dst_choices))
            cap = 7 if dst < 24 else (4 if dst < 26 else 8)
            if dst != src and abs(labels[dst]) < cap:
                labels[src] -= sign
                labels[dst] += sign
        return labels

    endgame = mode >= 0.80
    occupied = set()
    for side_idx, sign in enumerate((1, -1) if rng.random() < 0.5 else (-1, 1)):
        alpha = 0.35 if rng.random() < 0.6 else 0.8
        weights = rng.gamma(alpha, 1.0, size=26)  # 24 points, bar, off
        if endgame:
            weights[25] *= 6.0
            weights[24] *= 2.0  # v8: back to v6, v7 doubling overshot
            quad = rng.integers(0, 4)
            mask = np.zeros(24)
            mask[quad * 6:(quad + 1) * 6] = 1.0
            weights[:24] *= 0.25 + 2.5 * mask
        else:
            weights[24] *= 3.0  # v8: back to v6, v7 doubling overshot
            weights[25] *= 0.8   # borne off
        if rng.random() < 0.55:
            weights[int(rng.integers(0, 24))] *= 9.0  # v6: tall stacks
        counts = np.zeros(26, dtype=np.int64)
        caps = np.array([7] * 24 + [4, 8])
        for _ in range(15):
            allowed = np.ones(26, dtype=bool)
            for p in occupied:  # points held by the other side only
                allowed[p] = False
            allowed &= counts < caps
            w = weights * allowed
            if w.sum() <= 0:
                break
            pick = int(rng.choice(26, p=w / w.sum()))
            counts[pick] += 1
        for p in range(24):
            if counts[p]:
                occupied.add(p)
        for p in range(24):
            if counts[p]:
                labels[p] = sign * counts[p]
        if sign > 0:
            labels[24] = counts[24]
            labels[26] = counts[25]
        else:
            labels[25] = -counts[24]
            labels[27] = -counts[25]
    return labels


def slice_params(rng, slice_name):
    p = dict(spacing=float(rng.uniform(16.0, 18.0)), glare=0.0, glare_n=0,
             warp=float(rng.uniform(0, 2)), bright=float(rng.uniform(0.95, 1.06)),
             hand=False, blur=float(rng.uniform(0, 0.4)),
             noise=float(rng.uniform(1, 3)), jpeg_p=0.10, clutter_p=0.35)
    if slice_name == "train":
        r = rng.random()
        if r < 0.35:
            p["spacing"] = float(rng.uniform(12.0, 15.5))
        elif r < 0.60:
            p["spacing"] = float(rng.uniform(9.0, 12.0))
        if rng.random() < 0.40:
            p["glare"] = float(rng.uniform(0.15, 0.65))
            p["glare_n"] = int(rng.integers(1, 5))
        # Training randomization covers the held-out slice severities;
        # held-out boards differ by seed and color theme, not by being
        # outside the training effect range.
        p["warp"] = float(rng.uniform(0, 9)) if rng.random() < 0.7 \
            else float(rng.uniform(9, 14))
        p["bright"] = float(rng.uniform(0.65, 1.08)) if rng.random() < 0.7 \
            else float(rng.uniform(0.42, 0.65))
        p["hand"] = bool(rng.random() < 0.18)
        p["blur"] = float(rng.uniform(0, 1.3)) if rng.random() < 0.4 else 0.0
        p["noise"] = float(rng.uniform(2, 9))
        p["jpeg_p"] = 0.30
        p["clutter_p"] = 0.55
    elif slice_name == "glare":
        p["glare"] = float(rng.uniform(0.35, 0.65))
        p["glare_n"] = int(rng.integers(2, 5))
    elif slice_name == "tilt":
        p["warp"] = float(rng.uniform(8, 14))
    elif slice_name == "dim":
        p["bright"] = float(rng.uniform(0.42, 0.62))
        p["noise"] = float(rng.uniform(5, 11))
    elif slice_name == "overlap":
        p["spacing"] = float(rng.uniform(9.0, 11.5))
    elif slice_name == "hand":
        p["hand"] = True
    elif slice_name == "broadcast":
        # Iter21 broadcast slice: downscale, chroma-heavy JPEG,
        # slight blur (see PREREGISTRATION-iter21-train.md).
        p["warp"] = float(rng.uniform(0, 4))
        p["bright"] = float(rng.uniform(0.90, 1.05))
        p["blur"] = float(rng.uniform(0.3, 0.9))
        p["noise"] = float(rng.uniform(2, 6))
        p["jpeg_p"] = 1.0
        p["jpeg_q"] = int(rng.integers(30, 61))
        p["downscale"] = float(rng.uniform(0.50, 0.75))
    return p


# ---------------------------------------------------------------------------
# v3 renderer realism: checker materials, height parallax, drop shadows,
# broadcast overlays, rail/tray/bar geometry, rectification corner jitter.
# All parameters come from the per-board style dict built by sample_style.
# Held-out test slices use unseen themes and, for the heldout slice,
# material designs, overlay palettes, and camera directions that training
# never samples (diamond/star inner designs, 3-4 rings, magenta/teal/yellow
# panels, strong side camera, stronger translucency).
# ---------------------------------------------------------------------------

def sample_material(rng, heldout=False, strong=False):
    if heldout:
        rings = int(rng.integers(3, 5))
        inner = str(rng.choice(["diamond", "star"]))
        alpha = int(rng.integers(155, 196))
        speckle = float(rng.uniform(0.6, 1.8))
        bevel = float(rng.uniform(0.5, 1.0))
    elif strong:
        rings = int(rng.choice([1, 2, 2]))
        inner = str(rng.choice(["circle", "dot", "ring_dot", "cross"]))
        alpha = 255 if rng.random() < 0.35 else int(rng.integers(195, 246))
        speckle = float(rng.uniform(0.3, 1.6)) if rng.random() < 0.75 else 0.0
        bevel = float(rng.uniform(0.4, 1.0))
    else:
        rings = int(rng.choice([0, 1, 1, 2]))
        inner = str(rng.choice(
            ["none", "circle", "circle", "dot", "ring_dot", "cross"]))
        alpha = 255 if rng.random() < 0.55 else int(rng.integers(200, 246))
        speckle = float(rng.uniform(0.2, 1.4)) if rng.random() < 0.55 else 0.0
        bevel = float(rng.uniform(0.0, 1.0))
    return {"rings": rings, "inner": inner, "alpha": alpha,
            "speckle": speckle, "bevel": bevel,
            "gloss": float(rng.uniform(25, 150)),
            "rim": int(rng.integers(1, 4)),
            "ring_contrast": float(rng.uniform(0.15, 0.45))}


def plain_material():
    return {"rings": 1, "inner": "none", "alpha": 255, "speckle": 0.0,
            "bevel": 0.0, "gloss": 70.0, "rim": 2, "ring_contrast": 0.22}


def draw_checker(draw, cx, cy, d, fill, rng, mat=None, top_offset=(0.0, 0.0),
                 shade=1.0, light_dir=(-0.6, -0.8)):
    """One checker with material detail and height parallax.

    (cx, cy) is the base center. The top face is displaced by top_offset,
    which points away from the camera, so the side wall crescent shows on
    the camera side. Lower checkers in a stack get shade below 1.
    """
    if mat is None:
        mat = plain_material()
    r = d / 2.0
    ox, oy = top_offset
    base_fill = scale_color(fill, shade)
    alpha = mat["alpha"]
    # Side wall: interpolated ellipses from base to top face.
    if abs(ox) + abs(oy) > 0.6:
        wall = scale_color(fill, 0.52 * shade)
        for t in (0.0, 0.4, 0.75):
            wx, wy = cx + ox * t, cy + oy * t
            draw.ellipse([wx - r, wy - r, wx + r, wy + r],
                         fill=wall + (alpha,))
    tx, ty = cx + ox, cy + oy
    outline = scale_color(fill, 0.5 * shade)
    draw.ellipse([tx - r, ty - r, tx + r, ty + r],
                 fill=base_fill + (alpha,), outline=outline + (255,),
                 width=mat["rim"])
    detail_alpha = min(255, alpha + 45)
    # Concentric rings, alternating darker and lighter than the face.
    for k in range(mat["rings"]):
        frac = 0.80 - 0.16 * k
        if frac < 0.30:
            break
        rr = r * frac
        if k % 2 == 0:
            ring_color = scale_color(fill, shade * (1.0 - mat["ring_contrast"]))
        else:
            ring_color = scale_color(fill, shade * (1.0 + mat["ring_contrast"]))
        draw.ellipse([tx - rr, ty - rr, tx + rr, ty + rr],
                     outline=ring_color + (detail_alpha,),
                     width=2 if d > 24 else 1)
    # Inner design.
    inner = mat["inner"]
    if inner != "none":
        contrast = scale_color(fill, shade * 0.62) \
            if luminance(fill) > 110 else scale_color(fill, shade * 1.55)
        ir = r * 0.30
        if inner in ("circle", "ring_dot"):
            draw.ellipse([tx - ir, ty - ir, tx + ir, ty + ir],
                         outline=contrast + (detail_alpha,), width=2)
        if inner in ("dot", "ring_dot"):
            dr = r * 0.15
            draw.ellipse([tx - dr, ty - dr, tx + dr, ty + dr],
                         fill=contrast + (detail_alpha,))
        elif inner == "cross":
            draw.line([tx - ir, ty, tx + ir, ty],
                      fill=contrast + (detail_alpha,), width=2)
            draw.line([tx, ty - ir, tx, ty + ir],
                      fill=contrast + (detail_alpha,), width=2)
        elif inner == "diamond":
            draw.polygon([(tx, ty - ir), (tx + ir, ty), (tx, ty + ir),
                          (tx - ir, ty)], outline=contrast + (detail_alpha,))
        elif inner == "star":
            pts = []
            for k in range(10):
                ang = -math.pi / 2 + k * math.pi / 5
                rad = ir if k % 2 == 0 else ir * 0.45
                pts.append((tx + rad * math.cos(ang),
                            ty + rad * math.sin(ang)))
            draw.polygon(pts, fill=contrast + (detail_alpha,))
    # Speckled or worn texture: dark and light flecks inside the face.
    if mat["speckle"] > 0:
        n = int(mat["speckle"] * d * 1.6)
        if n > 0:
            angs = rng.uniform(0, 2 * math.pi, size=n)
            rads = r * 0.92 * np.sqrt(rng.uniform(0, 1, size=n))
            pts = [(float(tx + rad * math.cos(a)),
                    float(ty + rad * math.sin(a)))
                   for a, rad in zip(angs, rads)]
            half = n // 2
            draw.point(pts[:half],
                       fill=scale_color(fill, shade * 0.68) + (150,))
            draw.point(pts[half:],
                       fill=scale_color(fill, shade * 1.30) + (150,))
    # Bevel rim: bright arc toward the light, dark arc opposite.
    if mat["bevel"] > 0.05:
        light_ang = math.degrees(math.atan2(light_dir[1], light_dir[0]))
        inset = 1.5
        bbox = [tx - r + inset, ty - r + inset, tx + r - inset, ty + r - inset]
        draw.arc(bbox, start=light_ang - 70, end=light_ang + 70,
                 fill=(255, 255, 255, int(150 * mat["bevel"])), width=3)
        draw.arc(bbox, start=light_ang + 110, end=light_ang + 250,
                 fill=(0, 0, 0, int(130 * mat["bevel"])), width=3)
    # Gloss specular spot toward the light source.
    if mat["gloss"] > 5:
        gx = tx + light_dir[0] * r * 0.42
        gy = ty + light_dir[1] * r * 0.42
        hr = r * 0.30
        draw.ellipse([gx - hr, gy - hr * 0.7, gx + hr, gy + hr * 0.7],
                     fill=(255, 255, 255, int(mat["gloss"])))


def stack_positions(cx, base_y, direction, count, spacing, d, rng, messy=1.0,
                    lean=0.0):
    """Checker base centers for one stack, base first."""
    if count <= 0:
        return []
    s = spacing
    if count > 1:
        s = min(s, (100.0 - d) / (count - 1))
    out = []
    for i in range(count):
        cy = base_y + direction * (d / 2.0 + i * s) \
            + float(rng.uniform(-0.8, 0.8)) * messy
        out.append((cx + float(rng.uniform(-1.0, 1.0)) * messy + lean * i, cy))
    return out


def draw_stack(draw, positions, d, fill, rng, mat, style):
    count = len(positions)
    cam = style["cam_dir"]
    for i, (cx, cy) in enumerate(positions):
        height = min(style["checker_h"] * (i + 1), 7.0)
        top_offset = (-cam[0] * height, -cam[1] * height)
        # Lower checkers darker from stack shading and occlusion.
        shade = 1.0 - style["stack_shade"] * (count - 1 - i) / max(count, 1)
        draw_checker(draw, cx, cy, d, fill, rng, mat=mat,
                     top_offset=top_offset, shade=shade,
                     light_dir=style["light_dir"])


def draw_shadow_layer(img, stacks, style):
    """Blurred drop shadows for every checker, offset by light direction.

    stacks is a list of (positions, diameter). Shadow length grows a
    little with stack height. Drawn before the checkers themselves.
    """
    if style["shadow_len"] < 0.5 or not stacks:
        return
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    sx, sy = style["shadow_dir"]
    for positions, d in stacks:
        r = d / 2.0
        for i, (cx, cy) in enumerate(positions):
            length = style["shadow_len"] * (0.7 + 0.18 * i)
            px, py = cx + sx * length + 1.5, cy + sy * length + 2.0
            od.ellipse([px - r, py - r, px + r, py + r],
                       fill=(0, 0, 0, style["shadow_alpha"]))
    overlay = overlay.filter(ImageFilter.GaussianBlur(radius=2.0))
    img.alpha_composite(overlay)


def _fake_text(draw, rng, x, y, w, color, rows=2, row_h=7):
    """Rows of small bars that read as broadcast text at strip scale."""
    for row in range(rows):
        cx = x
        while cx < x + w - 8:
            seg = float(rng.uniform(7, 26))
            seg = min(seg, x + w - cx)
            draw.rectangle([cx, y + row * row_h, cx + seg,
                            y + row * row_h + 3.5], fill=color + (235,))
            cx += seg + float(rng.uniform(3, 7))


def draw_broadcast_overlay(img, rng, style):
    """Screen-space broadcast graphics occluding board edges.

    Drawn after warp and corner jitter, like a real broadcast overlay on
    the rectified crop: score panels, name bars, pip boxes, logo blocks,
    arrows, lower-third bands, and side panels.
    """
    if rng.random() > style["overlay_p"]:
        return
    strength = style["overlay_strength"]
    palette = style["overlay_palette"]
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay, "RGBA")

    def panel_color():
        return palette[int(rng.integers(0, len(palette)))]

    def text_color(bg):
        return (245, 245, 245) if luminance(bg) < 130 else (25, 25, 30)

    kind = rng.random()
    if kind < 0.30:
        # Score panel in a top corner, two player rows with score boxes.
        pw = float(rng.uniform(105, 165)) * (0.8 + 0.4 * strength)
        ph = float(rng.uniform(34, 50))
        x = 0 if rng.random() < 0.6 else W - pw
        y = 0 if rng.random() < 0.75 else H - ph
        bg = panel_color()
        d.rectangle([x, y, x + pw, y + ph], fill=bg + (242,))
        for row in range(2):
            ry = y + 5 + row * (ph / 2)
            chip = (220, 60, 50) if row == 0 else (240, 235, 220)
            d.rectangle([x + 6, ry, x + 16, ry + 10], fill=chip + (255,))
            _fake_text(d, rng, x + 21, ry + 1, pw - 58, text_color(bg),
                       rows=1, row_h=8)
            d.rectangle([x + pw - 30, ry - 1, x + pw - 6, ry + 12],
                        fill=text_color(bg) + (255,))
            _fake_text(d, rng, x + pw - 26, ry + 3, 18,
                       bg if luminance(bg) < 130 else (240, 240, 240),
                       rows=1, row_h=8)
    elif kind < 0.50:
        # Lower-third band across the bottom, occluding bottom points.
        bh = float(rng.uniform(24, 46)) * (0.7 + 0.6 * strength)
        bw = W * float(rng.uniform(0.55, 1.0))
        x = 0 if rng.random() < 0.7 else W - bw
        bg = panel_color()
        d.rectangle([x, H - bh, x + bw, H], fill=bg + (238,))
        accent = panel_color()
        d.rectangle([x, H - bh, x + bw, H - bh + 4], fill=accent + (255,))
        _fake_text(d, rng, x + 12, H - bh + 9, bw * 0.55, text_color(bg),
                   rows=2, row_h=9)
    elif kind < 0.65:
        # Side panel occluding the tray or the leftmost points.
        pw = float(rng.uniform(26, 48)) * (0.7 + 0.6 * strength)
        x = 0 if rng.random() < 0.5 else W - pw
        bg = panel_color()
        d.rectangle([x, 0, x + pw, H], fill=bg + (240,))
        for row in range(6):
            _fake_text(d, rng, x + 5, 14 + row * 42, pw - 10,
                       text_color(bg), rows=2, row_h=8)
    elif kind < 0.80:
        # Name bar along the top plus a pip count box near the bar.
        bh = float(rng.uniform(18, 32))
        bg = panel_color()
        d.rectangle([0, 0, W, bh], fill=bg + (240,))
        _fake_text(d, rng, 12, 6, 120, text_color(bg), rows=1, row_h=9)
        _fake_text(d, rng, W - 140, 6, 110, text_color(bg), rows=1, row_h=9)
        bw = float(rng.uniform(34, 52))
        bx = BAR_X - bw / 2 + float(rng.uniform(-30, 30))
        by = float(rng.uniform(0, 26))
        bg2 = panel_color()
        d.rectangle([bx, by, bx + bw, by + 24], fill=bg2 + (245,))
        _fake_text(d, rng, bx + 6, by + 7, bw - 12, text_color(bg2),
                   rows=1, row_h=9)
    else:
        # Logo block in a corner.
        s = float(rng.uniform(34, 58)) * (0.8 + 0.4 * strength)
        x = 0 if rng.random() < 0.5 else W - s
        y = 0 if rng.random() < 0.6 else H - s
        bg = panel_color()
        if rng.random() < 0.5:
            d.ellipse([x + 3, y + 3, x + s - 3, y + s - 3], fill=bg + (245,))
        else:
            d.rectangle([x, y, x + s, y + s * 0.75], fill=bg + (245,))
        _fake_text(d, rng, x + 8, y + s * 0.32, s - 16, text_color(bg),
                   rows=1, row_h=8)
    # Optional annotation arrow pointing at a point.
    if rng.random() < style["arrow_p"]:
        tx = float(rng.choice(POINT_CENTERS_X)) + float(rng.uniform(-6, 6))
        ty = float(rng.uniform(45, 225))
        ang = float(rng.uniform(0, 2 * math.pi))
        length = float(rng.uniform(45, 95))
        sx, sy = tx + length * math.cos(ang), ty + length * math.sin(ang)
        color = (245, 200, 40) if rng.random() < 0.6 else (230, 60, 50)
        d.line([sx, sy, tx, ty], fill=color + (225,), width=5)
        for da in (2.6, -2.6):
            hx = tx + 16 * math.cos(ang + da)
            hy = ty + 16 * math.sin(ang + da)
            d.line([tx, ty, hx, hy], fill=color + (225,), width=5)
    img.alpha_composite(overlay)


def apply_anisotropy(img, style, table):
    """Warp anisotropy and keystone asymmetry about the image center.

    aniso_ratio is sx/sy: checkers render as ellipses wider than tall
    when ratio exceeds 1, as on real boards whose physical aspect
    differs from the canonical field aspect. asym_px shifts the top
    edge one way and the bottom edge the other (keystone), asym_y_px
    does the same for left versus right edges.
    """
    ratio = float(style.get("aniso_ratio", 1.0))
    asym = float(style.get("asym_px", 0.0))
    asym_y = float(style.get("asym_y_px", 0.0))
    if abs(math.log(max(ratio, 1e-6))) < 0.01 and abs(asym) < 0.5 \
            and abs(asym_y) < 0.5:
        return img
    ax = math.sqrt(ratio)
    ay = 1.0 / math.sqrt(ratio)
    cx, cy = W / 2.0, H / 2.0
    src = [(0, 0), (W, 0), (W, H), (0, H)]
    dst = []
    for (x, y) in src:
        dx = cx + (x - cx) * ax + (asym if y == 0 else -asym)
        dy = cy + (y - cy) * ay + (asym_y if x == 0 else -asym_y)
        dst.append((dx, dy))
    coeffs = perspective_coeffs(dst, src)
    return img.transform((W, H), Image.PERSPECTIVE, coeffs,
                         resample=Image.BILINEAR, fillcolor=table)


def apply_rectification_error(img, rng, style, table):
    """Residual corner error after rectification: perspective corner
    offsets both ways, plus small scale, rotation, and translation."""
    corner = style["corner_px"]
    if corner > 0.3:
        src = [(0, 0), (W, 0), (W, H), (0, H)]
        dst = [(float(rng.uniform(-corner, corner)),
                float(rng.uniform(-corner, corner))) for _ in range(4)]
        dst = [(src[i][0] + dst[i][0], src[i][1] + dst[i][1])
               for i in range(4)]
        coeffs = perspective_coeffs(dst, src)
        img = img.transform((W, H), Image.PERSPECTIVE, coeffs,
                            resample=Image.BILINEAR, fillcolor=table)
    scale = 1.0 + float(rng.uniform(-1, 1)) * style["scale_jitter"]
    rot = math.radians(float(rng.uniform(-1, 1)) * style["rot_deg"])
    tx = float(rng.uniform(-1, 1)) * style["trans_px"]
    ty = float(rng.uniform(-1, 1)) * style["trans_px"]
    if abs(scale - 1.0) > 0.002 or abs(rot) > 0.001 or abs(tx) + abs(ty) > 0.3:
        # PIL AFFINE maps output pixels to input pixels; build the
        # inverse of scale/rotate/translate about the image center.
        cx, cy = W / 2.0, H / 2.0
        cosr, sinr = math.cos(-rot) / scale, math.sin(-rot) / scale
        a, b = cosr, -sinr
        dd, e = sinr, cosr
        c = cx - (a * (cx + tx) + b * (cy + ty))
        f = cy - (dd * (cx + tx) + e * (cy + ty))
        img = img.transform((W, H), Image.AFFINE, (a, b, c, dd, e, f),
                            resample=Image.BILINEAR, fillcolor=table)
    return img



def draw_clutter(draw, rng):
    # Dice on the center band or bar.
    for _ in range(int(rng.integers(1, 3))):
        x = float(rng.uniform(120, 230))
        y = float(rng.uniform(122, 136))
        s = float(rng.uniform(13, 17))
        draw.rectangle([x, y, x + s, y + s],
                               fill=(246, 246, 242, 255), outline=(90, 90, 90, 255))
        pips = int(rng.integers(1, 7))
        spots = [(0.3, 0.3), (0.7, 0.3), (0.5, 0.5), (0.3, 0.7), (0.7, 0.7),
                 (0.3, 0.5), (0.7, 0.5)][:pips]
        for fx, fy in spots:
            px, py = x + fx * s, y + fy * s
            draw.ellipse([px - 1.6, py - 1.6, px + 1.6, py + 1.6],
                         fill=(30, 30, 30, 255))
    if rng.random() < 0.5:
        # Doubling cube on the bar.
        x, y, s = BAR_X - 11, float(rng.uniform(118, 132)), 22
        draw.rectangle([x, y, x + s, y + s],
                               fill=(250, 248, 240, 255), outline=(70, 70, 70, 255))
        draw.text((x + 6, y + 5), str(int(rng.choice([2, 4, 8, 16, 32, 64]))),
                  fill=(40, 40, 40, 255))
    if rng.random() < 0.4:
        # Clock on the table above the board.
        x = float(rng.uniform(60, 240))
        draw.rectangle([x, 0, x + 64, 13],
                               fill=(44, 46, 52, 255), outline=(20, 20, 24, 255))
        draw.rectangle([x + 6, 3, x + 26, 10], fill=(210, 220, 210, 255))
        draw.rectangle([x + 38, 3, x + 58, 10], fill=(210, 220, 210, 255))


def draw_hand(img, rng):
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(overlay)
    skin = jitter_color(rng, (216, 172, 138), 18)
    shade = scale_color(skin, 0.82)
    cx = float(rng.uniform(60, 300))
    cy = float(rng.uniform(50, 220))
    angle = float(rng.uniform(0, math.pi))
    # Fingers first, then palm, so fingertips read as occluders.
    for i in range(4):
        off = (i - 1.5) * 15
        fx = cx + math.cos(angle) * 34 - math.sin(angle) * off
        fy = cy + math.sin(angle) * 34 + math.cos(angle) * off
        ex = fx + math.cos(angle) * float(rng.uniform(34, 52))
        ey = fy + math.sin(angle) * float(rng.uniform(34, 52))
        d.line([fx, fy, ex, ey], fill=skin + (255,), width=13)
        d.ellipse([ex - 7, ey - 7, ex + 7, ey + 7], fill=skin + (255,))
        d.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=shade + (160,))
    d.ellipse([cx - 42, cy - 30, cx + 42, cy + 30], fill=skin + (255,),
              outline=shade + (255,), width=2)
    img.alpha_composite(overlay)


def perspective_coeffs(src, dst):
    matrix = []
    for (x, y), (u, v) in zip(src, dst):
        matrix.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        matrix.append([0, 0, 0, x, y, 1, -v * x, -v * y])
    a = np.array(matrix, dtype=np.float64)
    b = np.array(dst, dtype=np.float64).reshape(8)
    return np.linalg.solve(a, b)


def default_style(rng):
    """v2-like geometry with realism off, for legacy comparison slices."""
    return {"diameter": float(rng.uniform(19.0, 21.0)),
            "spacing_scale": 1.0, "tip_top": 126.0, "point_half_w": 10.0,
            "mat_pos": plain_material(), "mat_neg": plain_material(),
            "cam_dir": (0.0, 1.0), "checker_h": 0.0,
            "shadow_len": 0.0, "shadow_dir": (0.5, 0.85),
            "shadow_alpha": 70, "light_dir": (-0.6, -0.8),
            "stack_shade": 0.0, "messy": 1.0, "lean": 0.0,
            "overlay_p": 0.0, "overlay_strength": 0.5,
            "overlay_palette": [(18, 24, 48)], "arrow_p": 0.0,
            "corner_px": 0.0, "rot_deg": 0.0, "scale_jitter": 0.0,
            "trans_px": 0.0,
            "field_x0": 24.0, "field_y0": 20.0, "field_x1": 312.0,
            "field_y1": 250.0, "bar_w": 16.0, "bar_cx_off": 0.0,
            "tray_x0": 312.0, "tray_x1": 340.0, "tray_cx_off": 0.0,
            "point_scale": 1.0, "edge_stack_p": 0.0, "frame_shade": 1.0,
            "block_off_left": 0.0, "block_off_right": 0.0,
            "reg_dx": 0.0, "reg_dy": 0.0, "base_inset_top": 0.0,
            "base_inset_bottom": 0.0, "spacing_frac": 0.0,
            "aniso_ratio": 1.0, "asym_px": 0.0, "asym_y_px": 0.0}


def render_board(rng, themes, slice_name, style=None):
    # style=None renders v2-like boards (realism off) for legacy slices.
    # A style dict from sample_style turns on v3 realism. Strip geometry
    # and labels are unchanged; geometry variation (field inset, bar
    # width, tray position, point spacing scale) moves the drawing
    # relative to the fixed canonical strips, as on real rectified
    # boards.
    if style is None:
        style = default_style(rng)
    labels = sample_position(rng)
    p = slice_params(rng, slice_name)
    theme = themes[int(rng.integers(0, len(themes)))]
    field, pa, pb, frame, light, dark, table = [jitter_color(rng, c, 8) for c in theme]
    frame = scale_color(frame, style["frame_shade"])

    img = Image.new("RGBA", (W, H), table + (255,))
    draw = ImageDraw.Draw(img, "RGBA")
    for _ in range(220):
        x, y = float(rng.uniform(0, W)), float(rng.uniform(0, H))
        c = scale_color(table, float(rng.uniform(0.85, 1.12)))
        draw.point((x, y), fill=c + (255,))
    # Rails: outer frame with bevel lines and wood grain, inside the warp.
    draw.rectangle([14, 10, 346, 260], fill=frame + (255,))
    draw.rectangle([14, 10, 346, 260],
                   outline=scale_color(frame, 1.35) + (255,), width=2)
    draw.rectangle([19, 15, 341, 255],
                   outline=scale_color(frame, 0.65) + (255,), width=2)
    for _ in range(26):
        y = float(rng.uniform(11, 259))
        draw.line([15, y, 345, y + float(rng.uniform(-3, 3))],
                  fill=scale_color(frame, float(rng.uniform(0.85, 1.1))) + (90,), width=1)
    fx0, fy0 = style["field_x0"], style["field_y0"]
    fx1, fy1 = style["field_x1"], style["field_y1"]
    draw.rectangle([fx0, fy0, fx1, fy1], fill=field + (255,))
    # Bear-off tray panel with border and center divider.
    tx0, tx1 = style["tray_x0"], style["tray_x1"]
    draw.rectangle([tx0, fy0, tx1, fy1],
                   fill=scale_color(field, 0.90) + (255,),
                   outline=scale_color(frame, 0.8) + (255,), width=2)
    draw.line([tx0, 135, tx1, 135], fill=scale_color(frame, 0.8) + (255,),
              width=2)
    # Bar spine with width variation and hinge marks.
    bar_cx = BAR_X + style["bar_cx_off"] + style.get("reg_dx", 0.0)
    draw.rectangle([bar_cx - style["bar_w"] / 2, fy0,
                    bar_cx + style["bar_w"] / 2, fy1],
                   fill=scale_color(frame, 1.12) + (255,),
                   outline=scale_color(frame, 0.7) + (255,), width=1)
    for hy in (68, 202):
        draw.ellipse([bar_cx - 4, hy - 4, bar_cx + 4, hy + 4],
                     fill=scale_color(frame, 0.6) + (255,))
    # Points: long and sharp, spacing scale moves centers off canonical.
    half_w = style["point_half_w"]
    tip_top = style["tip_top"]
    tip_bottom = 270 - tip_top
    centers = [168.0 + (cx - 168.0) * style["point_scale"]
               + (style.get("block_off_left", 0.0) if i < 6
                  else style.get("block_off_right", 0.0))
               + style.get("reg_dx", 0.0)
               for i, cx in enumerate(POINT_CENTERS_X)]
    for i, cx in enumerate(centers):
        color = pa if i % 2 == 0 else pb
        draw.polygon([(cx - half_w, fy0), (cx + half_w, fy0), (cx, tip_top)],
                     fill=color + (255,))
        color_b = pb if i % 2 == 0 else pa
        draw.polygon([(cx - half_w, fy1), (cx + half_w, fy1),
                      (cx, tip_bottom)], fill=color_b + (255,))

    d = style["diameter"]
    if style.get("spacing_frac", 0.0) > 0 and slice_name != "overlap":
        # v5: separated stacks, spacing 0.75..1.15x diameter mostly.
        spacing = d * style["spacing_frac"]
    else:
        spacing = p["spacing"] * style["spacing_scale"]
    # Collect stacks first so drop shadows land under every checker.
    base_top = fy0 + style.get("base_inset_top", 0.0) \
        + style.get("reg_dy", 0.0)
    base_bottom = fy1 - style.get("base_inset_bottom", 0.0) \
        + style.get("reg_dy", 0.0)
    stacks = []  # (positions, fill, material)
    for i, cx in enumerate(centers):
        top = labels[i]
        if top != 0:
            stacks.append((stack_positions(
                cx, base_top, 1, abs(top), spacing, d, rng,
                messy=style["messy"], lean=style["lean"]),
                light if top > 0 else dark,
                style["mat_pos"] if top > 0 else style["mat_neg"]))
        bottom = labels[12 + i]
        if bottom != 0:
            stacks.append((stack_positions(
                cx, base_bottom, -1, abs(bottom), spacing, d, rng,
                messy=style["messy"], lean=-style["lean"]),
                light if bottom > 0 else dark,
                style["mat_pos"] if bottom > 0 else style["mat_neg"]))
    tray_cx = TRAY_X + style["tray_cx_off"] + style.get("reg_dx", 0.0)
    # V8 bar placement: real bar checkers sit near the vertical
    # center of the bar. Each side stack centers near y 135 with
    # jitter; both sides nonzero separates them vertically. Twenty
    # percent keep edge placement for convention robustness.
    def bar_positions(count, side):
        if count <= 0:
            return []
        if rng.random() < 0.20:
            base = base_top if side > 0 else base_bottom
            return stack_positions(bar_cx, base, side, count, spacing,
                                   d, rng, messy=style["messy"])
        both = labels[24] > 0 and labels[25] < 0
        center_y = 135.0 + float(rng.uniform(-16, 16)) \
            + style.get("reg_dy", 0.0)
        if both:
            center_y += -0.62 * d if side > 0 else 0.62 * d
        step = min(spacing, d * float(rng.uniform(0.82, 1.05)))
        cx = bar_cx + float(rng.uniform(-3.5, 3.5))
        return [(cx + float(rng.uniform(-1.0, 1.0)) * style["messy"],
                 center_y + (i - (count - 1) / 2.0) * step
                 + float(rng.uniform(-0.8, 0.8)) * style["messy"])
                for i in range(count)]
    stacks.append((bar_positions(int(labels[24]), 1),
                   light, style["mat_pos"]))
    stacks.append((bar_positions(int(-labels[25]), -1),
                   dark, style["mat_neg"]))
    stacks.append((stack_positions(tray_cx, base_top, 1, int(labels[26]),
                                   min(spacing, 13.0), d, rng,
                                   messy=style["messy"]),
                   light, style["mat_pos"]))
    stacks.append((stack_positions(tray_cx, base_bottom, -1,
                                   int(-labels[27]),
                                   min(spacing, 13.0), d, rng,
                                   messy=style["messy"]),
                   dark, style["mat_neg"]))
    stacks = [(pos, fill, mat) for pos, fill, mat in stacks if pos]
    draw_shadow_layer(img, [(pos, d) for pos, _, _ in stacks], style)
    draw = ImageDraw.Draw(img, "RGBA")
    for positions, fill, mat in stacks:
        draw_stack(draw, positions, d, fill, rng, mat, style)
    # Decorative side-stacked checkers on the left rail, outside strips.
    if rng.random() < style["edge_stack_p"]:
        fill = light if rng.random() < 0.5 else dark
        mat = style["mat_pos"] if fill is light else style["mat_neg"]
        ex = float(rng.uniform(9, 15))
        ey = float(rng.uniform(40, 200))
        n_edge = int(rng.integers(2, 7))
        for k in range(n_edge):
            draw_checker(draw, ex, ey - k * 4.5, min(d, 24.0), fill, rng,
                         mat=mat, shade=0.85 + 0.03 * k,
                         light_dir=style["light_dir"])

    if rng.random() < p["clutter_p"]:
        draw_clutter(draw, rng)
    if p["hand"]:
        draw_hand(img, rng)
    if p["glare"] > 0:
        overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)
        for _ in range(p["glare_n"]):
            x = float(rng.uniform(-40, W))
            width = float(rng.uniform(18, 60))
            alpha = int(255 * p["glare"] * float(rng.uniform(0.5, 1.0)))
            od.polygon([(x, 0), (x + width, 0), (x + width - 90, H), (x - 90, H)],
                       fill=(255, 255, 250, alpha))
        overlay = overlay.filter(ImageFilter.GaussianBlur(radius=9))
        img.alpha_composite(overlay)

    # Lighting gradient and brightness.
    arr = np.asarray(img.convert("RGB")).astype(np.float32)
    gx = float(rng.uniform(-0.22, 0.22))
    gy = float(rng.uniform(-0.22, 0.22))
    xs = (np.arange(W, dtype=np.float32) / W - 0.5) * gx
    ys = (np.arange(H, dtype=np.float32) / H - 0.5) * gy
    factor = p["bright"] * style.get("bright_scale", 1.0) \
        * (1.0 + ys[:, None] + xs[None, :])
    cast = style.get("cast_shadow_strength", 0.0)
    if cast > 0:
        # Diagonal soft cast-shadow band (v14): projection of each
        # pixel on the shadow direction, logistic soft edge, darkening
        # down to (1 minus cast) on the shadowed side.
        ang = style.get("cast_shadow_angle", 0.0)
        xx = (np.arange(W, dtype=np.float32) / W - 0.5)
        yy = (np.arange(H, dtype=np.float32) / H - 0.5)
        proj = (xx[None, :] * math.cos(ang)
                + yy[:, None] * math.sin(ang))
        soft = max(style.get("cast_shadow_soft", 0.2), 1e-3)
        band = 1.0 / (1.0 + np.exp(
            -(proj - style.get("cast_shadow_offset", 0.0)) / soft))
        factor = factor * (1.0 - cast * band)
    arr = arr * factor[:, :, None]
    compress = style.get("contrast_compress", 1.0)
    if compress < 1.0:
        mean = arr.reshape(-1, 3).mean(axis=0)
        arr = mean[None, None, :] + (arr - mean[None, None, :]) * compress
    arr = np.clip(arr, 0, 255)
    img = Image.fromarray(arr.astype(np.uint8), "RGB")

    if p["warp"] > 0.5:
        wpx = p["warp"]
        src = [(0, 0), (W, 0), (W, H), (0, H)]
        dst = [(float(rng.uniform(0, wpx)), float(rng.uniform(0, wpx))),
               (W - float(rng.uniform(0, wpx)), float(rng.uniform(0, wpx))),
               (W - float(rng.uniform(0, wpx)), H - float(rng.uniform(0, wpx))),
               (float(rng.uniform(0, wpx)), H - float(rng.uniform(0, wpx)))]
        coeffs = perspective_coeffs(dst, src)
        img = img.transform((W, H), Image.PERSPECTIVE, coeffs,
                            resample=Image.BILINEAR, fillcolor=table)
    img = apply_anisotropy(img, style, table)
    # Residual rectification error, then screen-space broadcast overlay.
    img = apply_rectification_error(img, rng, style, table)
    img = img.convert("RGBA")
    draw_broadcast_overlay(img, rng, style)
    img = img.convert("RGB")
    if p.get("downscale"):
        f = p["downscale"]
        small = img.resize((max(8, int(round(W * f))),
                            max(8, int(round(H * f)))),
                           Image.BILINEAR)
        img = small.resize((W, H), Image.BILINEAR)
    if p["blur"] > 0.05:
        img = img.filter(ImageFilter.GaussianBlur(radius=p["blur"]))
    arr = np.asarray(img).astype(np.float32)
    if p["noise"] > 0:
        arr += rng.standard_normal(arr.shape, dtype=np.float32) * p["noise"]
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    if rng.random() < p["jpeg_p"]:
        buf = io.BytesIO()
        if p.get("jpeg_q"):
            Image.fromarray(arr).save(buf, format="JPEG",
                                      quality=p["jpeg_q"],
                                      subsampling=2)
        else:
            Image.fromarray(arr).save(buf, format="JPEG",
                                      quality=int(rng.integers(45, 86)))
        buf.seek(0)
        arr = np.asarray(Image.open(buf).convert("RGB")).copy()
    return arr, labels.astype(np.int8)




def strip_boxes():
    boxes = []
    for cx in POINT_CENTERS_X:
        boxes.append((cx, TOP_Y, False))
    for cx in POINT_CENTERS_X:
        boxes.append((cx, BOTTOM_Y, True))
    boxes.append((BAR_X, TOP_Y, False))
    boxes.append((BAR_X, BOTTOM_Y, True))
    boxes.append((TRAY_X, TOP_Y, False))
    boxes.append((TRAY_X, BOTTOM_Y, True))
    return boxes


BOXES = strip_boxes()



# ---------------------------------------------------------------------------
# Checker color augmentation.
#
# Canonical ordering: positive is the higher-luminance checker set,
# negative is the lower-luminance set. Generated pairs target positive
# luminance 98..252 and negative luminance 15..95 (Rec. 601, before the
# renderer's per-theme jitter of plus/minus 8 and before lighting), with
# a luminance gap of at least 50. Hues are otherwise randomized, which
# covers red versus black (red positive), blue versus white (blue
# negative), red versus grey or cream (red negative when darker),
# green, purple, orange, and translucent-dark blends. The 95..98 zone
# is deliberately ambiguous in absolute terms; relative ordering within
# the board is the rule. Pairs with a small luminance gap, such as red
# versus blue at similar luminance, are not covered. See inference.py.
# Field and point colors are also broadened to saturated themes (navy,
# green, grey, dark grey, wood fields; red/black, blue/white, red/cream
# points) in make_saturated_themes.
# ---------------------------------------------------------------------------

def luminance(color):
    return 0.299 * color[0] + 0.587 * color[1] + 0.114 * color[2]


def _hsv_color(rng, hue, sat, val):
    r, g, b = colorsys.hsv_to_rgb(hue % 1.0, sat, val)
    return (int(round(255 * r)), int(round(255 * g)), int(round(255 * b)))


def _sample_checker_pair(rng, field, points=()):
    """Return (positive_color, negative_color) under the ordering above."""
    kind = rng.random()
    for _ in range(200):
        if kind < 0.22:
            # Bright red versus black or very dark brown.
            pos = _hsv_color(rng, float(rng.uniform(-0.02, 0.03)),
                             float(rng.uniform(0.60, 0.88)),
                             float(rng.uniform(0.78, 0.98)))
            neg = _hsv_color(rng, float(rng.uniform(0.0, 0.10)),
                             float(rng.uniform(0.0, 0.45)),
                             float(rng.uniform(0.08, 0.22)))
        elif kind < 0.40:
            # White or cream versus blue.
            pos = _hsv_color(rng, float(rng.uniform(0.08, 0.16)),
                             float(rng.uniform(0.0, 0.14)),
                             float(rng.uniform(0.92, 1.0)))
            neg = _hsv_color(rng, float(rng.uniform(0.57, 0.67)),
                             float(rng.uniform(0.55, 0.90)),
                             float(rng.uniform(0.45, 0.85)))
        elif kind < 0.52:
            # Light set versus translucent-dark set. Translucency is
            # faked by blending a dark hue toward the field color, so
            # the checker takes on some of the background tint.
            pos = _hsv_color(rng, float(rng.random()),
                             float(rng.uniform(0.0, 0.45)),
                             float(rng.uniform(0.85, 1.0)))
            dark = _hsv_color(rng, float(rng.random()),
                              float(rng.uniform(0.35, 0.85)),
                              float(rng.uniform(0.10, 0.30)))
            frac = float(rng.uniform(0.50, 0.80))
            neg = tuple(int(round(frac * d + (1 - frac) * f))
                        for d, f in zip(dark, field))
        else:
            # General hue pair inside the luminance bands.
            pos = _hsv_color(rng, float(rng.random()),
                             float(rng.uniform(0.0, 0.85)),
                             float(rng.uniform(0.55, 1.0)))
            neg = _hsv_color(rng, float(rng.random()),
                             float(rng.uniform(0.0, 0.90)),
                             float(rng.uniform(0.08, 0.65)))
        lp, ln = luminance(pos), luminance(neg)
        if not (98 <= lp <= 252 and 15 <= ln <= 95 and lp - ln >= 50):
            continue
        # Reject a checker color that would vanish into the field.
        def dist(a, b):
            return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))
        if dist(pos, field) < 38 or dist(neg, field) < 38:
            continue
        if any(dist(pos, pt) < 24 or dist(neg, pt) < 24 for pt in points):
            continue
        if dist(pos, neg) < 70:
            continue
        return pos, neg
    # Fallback classic pair; should be rare.
    return (246, 240, 224), (45, 38, 34)


def make_augmented_themes(base_themes, n, seed):
    rng = np.random.default_rng(seed)
    themes = []
    for i in range(n):
        field, pa, pb, frame, _light, _dark, table = base_themes[i % len(base_themes)]
        pos, neg = _sample_checker_pair(rng, field)
        themes.append((field, pa, pb, frame, pos, neg, table))
    return themes


def _palette_color(rng, name):
    ranges = {
        "navy": (0.60, 0.66, 0.45, 0.75, 0.28, 0.48),
        "green_field": (0.30, 0.42, 0.35, 0.65, 0.30, 0.55),
        "grey": (0.0, 1.0, 0.0, 0.12, 0.38, 0.72),
        "dark_grey": (0.0, 1.0, 0.0, 0.15, 0.18, 0.34),
        "wood": (0.05, 0.10, 0.35, 0.65, 0.35, 0.62),
        "saturated": (0.0, 1.0, 0.40, 0.70, 0.30, 0.55),
        "red": (-0.02, 0.03, 0.55, 0.90, 0.45, 0.90),
        "black": (0.0, 1.0, 0.0, 0.25, 0.08, 0.22),
        "blue": (0.57, 0.67, 0.50, 0.90, 0.40, 0.85),
        "white": (0.08, 0.16, 0.0, 0.14, 0.90, 1.0),
        "cream": (0.09, 0.14, 0.15, 0.35, 0.85, 0.98),
        "brown": (0.04, 0.09, 0.35, 0.65, 0.22, 0.45),
    }
    h0, h1, s0, s1, v0, v1 = ranges[name]
    return _hsv_color(rng, float(rng.uniform(h0, h1)),
                      float(rng.uniform(s0, s1)),
                      float(rng.uniform(v0, v1)))


def make_saturated_themes(n, seed):
    """Broad hue themes: saturated or grey fields, contrasting point
    pairs, hue-randomized checkers under the luminance ordering."""
    rng = np.random.default_rng(seed)
    fields = ["navy", "green_field", "grey", "dark_grey", "wood",
              "saturated"]
    point_pairs = [("red", "black"), ("blue", "white"), ("red", "cream"),
                   ("red", "brown"), ("white", "black"), ("cream", "brown"),
                   ("blue", "cream"), ("red", "grey")]
    themes = []
    for _ in range(n):
        field = _palette_color(rng, fields[int(rng.integers(0, len(fields)))])
        pa_name, pb_name = point_pairs[int(rng.integers(0, len(point_pairs)))]
        pa = _palette_color(rng, pa_name)
        pb = _palette_color(rng, pb_name)
        if rng.random() < 0.5:
            pa, pb = pb, pa
        frame = _hsv_color(rng, float(rng.uniform(0.0, 0.12)),
                           float(rng.uniform(0.0, 0.5)),
                           float(rng.uniform(0.15, 0.38)))
        table = _hsv_color(rng, float(rng.random()),
                           float(rng.uniform(0.05, 0.4)),
                           float(rng.uniform(0.30, 0.60)))
        pos, neg = _sample_checker_pair(rng, field, points=(pa, pb))
        themes.append((field, pa, pb, frame, pos, neg, table))
    return themes


# Real-board themes (v5): dark saturated fields, point colors that a
# checker set often equals exactly (red on red, black on black, white
# on white, blue on blue, cream on cream, orange on orange), and small
# luminance-gap checker pairs. Positive is always the higher-luminance
# checker set. The renderer jitters every color by plus/minus 8
# independently, so equality in the table becomes near-equality on the
# rendered board, as on real boards under lighting.
# theme: field, point_a, point_b, frame, positive_checker, negative, table
REAL_BOARD_THEMES = [
    ((28, 38, 92), (238, 238, 232), (178, 32, 38), (20, 24, 52), (238, 238, 232), (24, 24, 28), (70, 64, 58)),
    ((22, 96, 64), (242, 232, 200), (30, 30, 32), (52, 38, 24), (242, 232, 200), (165, 38, 32), (84, 76, 66)),
    ((74, 44, 110), (232, 126, 36), (240, 240, 236), (40, 26, 58), (232, 126, 36), (36, 64, 150), (66, 58, 72)),
    ((112, 112, 116), (190, 40, 40), (28, 28, 30), (60, 60, 64), (190, 40, 40), (28, 28, 30), (92, 88, 84)),
    ((18, 104, 110), (240, 240, 236), (38, 78, 178), (24, 58, 62), (240, 240, 236), (38, 78, 178), (74, 80, 76)),
    ((18, 70, 44), (30, 30, 32), (242, 232, 200), (48, 34, 22), (242, 232, 200), (30, 30, 32), (80, 72, 62)),
    ((22, 30, 74), (178, 32, 38), (240, 240, 236), (18, 22, 48), (240, 240, 236), (178, 32, 38), (68, 62, 58)),
    ((96, 28, 38), (242, 232, 200), (28, 28, 30), (54, 20, 26), (242, 232, 200), (28, 28, 30), (86, 74, 68)),
    ((62, 72, 88), (168, 232, 196), (128, 128, 132), (36, 42, 54), (168, 232, 196), (128, 128, 132), (76, 80, 84)),
    ((104, 72, 44), (240, 238, 230), (96, 58, 34), (64, 42, 26), (240, 238, 230), (96, 58, 34), (96, 84, 70)),
    ((34, 84, 168), (232, 126, 36), (242, 232, 200), (24, 48, 96), (242, 232, 200), (232, 126, 36), (70, 74, 82)),
    ((36, 128, 78), (238, 204, 64), (24, 96, 52), (28, 74, 48), (238, 204, 64), (24, 96, 52), (82, 84, 72)),
    ((74, 44, 110), (240, 240, 236), (170, 230, 200), (42, 28, 62), (170, 230, 200), (84, 44, 128), (68, 60, 74)),
    ((70, 70, 74), (190, 40, 40), (242, 232, 200), (42, 42, 46), (242, 232, 200), (190, 40, 40), (88, 84, 80)),
    ((16, 88, 96), (232, 126, 36), (28, 28, 30), (20, 50, 56), (232, 126, 36), (28, 28, 30), (72, 78, 74)),
    ((28, 38, 92), (52, 96, 196), (240, 240, 236), (20, 24, 52), (240, 240, 236), (52, 96, 196), (70, 66, 60)),
    ((88, 104, 118), (64, 168, 84), (236, 138, 44), (50, 60, 70), (236, 138, 44), (64, 168, 84), (84, 86, 84)),
    ((28, 38, 92), (196, 52, 48), (28, 28, 30), (20, 24, 52), (196, 52, 48), (28, 28, 30), (70, 64, 58)),
    ((226, 214, 188), (178, 60, 48), (120, 80, 52), (104, 72, 46), (246, 242, 232), (96, 88, 84), (130, 112, 92)),
    ((24, 110, 66), (240, 240, 236), (26, 26, 28), (30, 64, 42), (240, 240, 236), (26, 26, 28), (80, 78, 70)),
]


# Hard color-pair themes (v6, from diagnosis-v5.md): pairs where v5
# occupied accuracy collapsed. Red positive versus black was 17.8
# percent on red stacks, white versus gray 30.0 percent occupied,
# mint versus gray 0 percent occupied, green versus orange heavy sign
# flips. Positive is always the higher-luminance set. Checker color
# often equals a point color, as on real boards. These themes are
# generic color combinations, not copies of any labeled frame.
HARD_PAIR_THEMES = [
    # red positive versus black, red equals a point color
    ((28, 38, 92), (196, 52, 48), (240, 240, 236), (20, 24, 52), (196, 52, 48), (26, 26, 30), (70, 64, 58)),
    ((22, 96, 64), (240, 240, 236), (178, 32, 38), (34, 44, 30), (178, 32, 38), (24, 24, 28), (80, 74, 64)),
    ((112, 112, 116), (190, 40, 40), (28, 28, 30), (60, 60, 64), (190, 40, 40), (28, 28, 30), (92, 88, 84)),
    ((70, 70, 74), (28, 28, 30), (205, 60, 50), (42, 42, 46), (205, 60, 50), (22, 22, 26), (88, 84, 80)),
    ((96, 28, 38), (242, 232, 200), (28, 28, 30), (54, 20, 26), (188, 44, 40), (28, 28, 30), (86, 74, 68)),
    ((18, 104, 110), (210, 70, 55), (240, 240, 236), (24, 58, 62), (210, 70, 55), (30, 30, 34), (74, 80, 76)),
    ((74, 44, 110), (240, 240, 236), (170, 36, 42), (42, 28, 62), (170, 36, 42), (26, 24, 30), (68, 60, 74)),
    ((34, 84, 168), (196, 52, 48), (242, 232, 200), (24, 48, 96), (196, 52, 48), (28, 28, 32), (70, 66, 60)),
    # white versus gray (gray negative, mid luminance)
    ((28, 38, 92), (240, 240, 236), (128, 128, 132), (20, 24, 52), (242, 242, 238), (128, 128, 132), (70, 64, 58)),
    ((62, 72, 88), (128, 128, 132), (240, 240, 236), (36, 42, 54), (240, 240, 236), (140, 140, 144), (76, 80, 84)),
    ((22, 96, 64), (242, 232, 200), (110, 112, 116), (34, 44, 30), (244, 244, 240), (110, 112, 116), (80, 74, 64)),
    ((112, 112, 116), (240, 240, 236), (84, 84, 88), (60, 60, 64), (242, 242, 238), (120, 120, 124), (92, 88, 84)),
    # mint versus gray, green versus orange both luminance orders
    ((62, 72, 88), (168, 232, 196), (128, 128, 132), (36, 42, 54), (168, 232, 196), (128, 128, 132), (76, 80, 84)),
    ((88, 104, 118), (64, 168, 84), (236, 138, 44), (50, 60, 70), (236, 138, 44), (64, 168, 84), (84, 86, 84)),
    ((36, 128, 78), (238, 204, 64), (24, 96, 52), (28, 74, 48), (150, 220, 140), (220, 110, 36), (82, 84, 72)),
    # red positive versus brown, bright red versus blue
    ((104, 72, 44), (178, 60, 48), (96, 58, 34), (64, 42, 26), (196, 64, 52), (92, 56, 34), (130, 112, 92)),
    ((226, 214, 188), (178, 60, 48), (120, 80, 52), (104, 72, 46), (205, 70, 55), (96, 58, 34), (130, 112, 92)),
    ((70, 70, 74), (52, 96, 196), (240, 240, 236), (42, 42, 46), (215, 75, 60), (52, 96, 196), (88, 84, 80)),
    # gray positive versus black (context check, rarer in the mix)
    ((28, 38, 92), (240, 240, 236), (28, 28, 30), (20, 24, 52), (150, 150, 154), (26, 26, 30), (70, 64, 58)),
    # black versus dark translucent style dark sets on dark fields
    ((22, 30, 74), (240, 240, 236), (52, 96, 196), (18, 22, 48), (242, 242, 238), (38, 42, 58), (68, 62, 58)),
]


def mixed_train_themes_v6():
    """V6 mix: 15 percent classic, 15 percent hue-randomized, 15
    percent saturated, 30 percent real-board, 25 percent hard pairs."""
    aug = make_augmented_themes(TRAIN_THEMES, 27, seed=414141)
    sat = make_saturated_themes(27, seed=424242)
    classic = [TRAIN_THEMES[i % len(TRAIN_THEMES)] for i in range(27)]
    rng = np.random.default_rng(6060)
    real = [REAL_BOARD_THEMES[int(i)] for i in
            rng.integers(0, len(REAL_BOARD_THEMES), size=54)]
    hard = [HARD_PAIR_THEMES[int(i)] for i in
            rng.integers(0, len(HARD_PAIR_THEMES), size=45)]
    return classic + aug + sat + real + hard


def mixed_train_themes_v7():
    """V7 mix: 10 percent classic, 10 percent hue-randomized, 10
    percent saturated, 30 percent real-board, 40 percent hard pairs
    (red versus black and other low luminance gap pairs, where v6
    occupied accuracy was still 26.6 percent)."""
    aug = make_augmented_themes(TRAIN_THEMES, 18, seed=717171)
    sat = make_saturated_themes(18, seed=727272)
    classic = [TRAIN_THEMES[i % len(TRAIN_THEMES)] for i in range(18)]
    rng = np.random.default_rng(7070)
    real = [REAL_BOARD_THEMES[int(i)] for i in
            rng.integers(0, len(REAL_BOARD_THEMES), size=54)]
    hard = [HARD_PAIR_THEMES[int(i)] for i in
            rng.integers(0, len(HARD_PAIR_THEMES), size=72)]
    return classic + aug + sat + real + hard


# Generic targeted themes (v8): white versus black on green and
# purple fields, red versus black on grey. Generic color
# combinations only; no labeled frame is copied, and no Danish
# appearance theme is included because the Danish failure is a
# sign mapping bug. Positive is the lighter set.
TARGETED_THEMES = [
    ((24, 96, 52), (232, 126, 36), (242, 232, 200), (74, 48, 30),
     (244, 240, 232), (28, 28, 30), (90, 80, 70)),
    ((74, 44, 110), (242, 232, 200), (232, 126, 36), (40, 26, 58),
     (244, 240, 232), (28, 28, 30), (90, 80, 70)),
    ((30, 110, 60), (240, 240, 236), (232, 126, 36), (60, 42, 28),
     (240, 238, 230), (24, 24, 26), (84, 76, 66)),
    ((112, 112, 116), (190, 40, 40), (28, 28, 30), (60, 60, 64),
     (196, 52, 48), (26, 26, 30), (92, 88, 84)),
]


# Malta red-on-red and Oslo pale grey themes (v9, generic color
# combinations from the iter8 weak-spot description, no labeled
# frame copied). Positive is always the lighter checker set:
# Malta positive red (luminance about 92..112) versus dark grey
# negative (about 48..64), with red point triangles so red stacks
# sit on red. Oslo positive white or cream versus pale grey
# negative (luminance about 170..185, both sets light).
MALTA_OSLO_THEMES = [
    ((96, 28, 38), (190, 40, 40), (70, 70, 74), (54, 20, 26),
     (208, 58, 48), (56, 56, 60), (86, 74, 68)),
    ((112, 112, 116), (190, 40, 40), (28, 28, 30), (60, 60, 64),
     (196, 52, 48), (52, 52, 56), (92, 88, 84)),
    ((22, 96, 64), (178, 32, 38), (242, 232, 200), (34, 44, 30),
     (210, 70, 55), (64, 64, 68), (80, 74, 64)),
    ((74, 32, 30), (178, 36, 42), (242, 232, 200), (42, 20, 20),
     (216, 64, 52), (48, 48, 52), (84, 72, 64)),
    ((28, 38, 92), (240, 240, 236), (176, 180, 184), (20, 24, 52),
     (246, 246, 242), (176, 180, 184), (70, 64, 58)),
    ((96, 100, 104), (190, 194, 198), (240, 240, 236), (54, 56, 60),
     (244, 244, 240), (172, 176, 180), (88, 86, 82)),
    ((24, 96, 66), (242, 232, 200), (184, 188, 190), (30, 64, 42),
     (244, 236, 214), (184, 188, 190), (82, 84, 72)),
    ((74, 44, 110), (168, 172, 178), (240, 240, 236), (42, 28, 62),
     (242, 242, 238), (168, 172, 178), (68, 60, 74)),
]


def mixed_train_themes_v9():
    """V9 themes ablation mix: v6 proportions scaled to 90 percent
    (classic, aug, saturated 24 each, real 49, hard 41, of 180)
    plus Malta/Oslo 18 (10 percent). Hard pairs stay below the v6
    25 percent share, far below v7 40 percent."""
    aug = make_augmented_themes(TRAIN_THEMES, 24, seed=918181)
    sat = make_saturated_themes(24, seed=928282)
    classic = [TRAIN_THEMES[i % len(TRAIN_THEMES)] for i in range(24)]
    rng = np.random.default_rng(9090)
    real = [REAL_BOARD_THEMES[int(i)] for i in
            rng.integers(0, len(REAL_BOARD_THEMES), size=49)]
    hard = [HARD_PAIR_THEMES[int(i)] for i in
            rng.integers(0, len(HARD_PAIR_THEMES), size=41)]
    targeted = [MALTA_OSLO_THEMES[i % len(MALTA_OSLO_THEMES)]
                for i in range(18)]
    return classic + aug + sat + real + hard + targeted


# Close color-pair themes (from v11, iteration 11 worker 1). Generic color
# combinations only, no labeled frame copied and no real labels used.
# Positive is always the lighter set (higher Rec.601 luminance), but
# the luminance gap is deliberately small (mostly 15..65, versus the
# 50-plus gap and wide absolute bands of the augmented themes) and
# the hue-to-sign mapping is deliberately broken: green/orange,
# grey/brown, red/grey, and pale grey pairs appear in both luminance
# orders, so the model must use relative luminance and neighbor
# context instead of a hue shortcut (for example green is positive
# and lighter in the corrected Africa sign, orange positive in other
# boards; red is positive versus black but negative versus a lighter
# grey). Families target Belgrade grey/brown, Malta red-on-red, Oslo
# pale grey, Africa green/orange with green positive, red/black, and
# mint/grey plus white/grey. Point triangles often equal a checker
# color exactly (renderer jitters each by plus/minus 8 separately),
# as on real boards. Train and held-out synthetic themes are drawn
# with different seeds, so exact held-out colors are disjoint.
CLOSE_PAIR_FAMILIES = ("grey_brown", "red_on_red", "pale_grey",
                       "green_orange", "red_black", "mint_grey")


def _close_pair(rng, family):
    """Sample (pos, neg) checker colors for one close-pair family."""
    for _ in range(400):
        r = rng.random()
        if family == "grey_brown":
            if r < 0.70:  # grey positive, brown negative (Belgrade-like)
                pos = _hsv_color(rng, float(rng.uniform(0.0, 0.12)),
                                 float(rng.uniform(0.0, 0.14)),
                                 float(rng.uniform(0.42, 0.78)))
                neg = _hsv_color(rng, float(rng.uniform(0.03, 0.10)),
                                 float(rng.uniform(0.30, 0.68)),
                                 float(rng.uniform(0.22, 0.52)))
            else:  # light tan positive, dark grey negative
                pos = _hsv_color(rng, float(rng.uniform(0.04, 0.11)),
                                 float(rng.uniform(0.28, 0.58)),
                                 float(rng.uniform(0.52, 0.82)))
                neg = _hsv_color(rng, float(rng.uniform(0.0, 0.12)),
                                 float(rng.uniform(0.0, 0.16)),
                                 float(rng.uniform(0.18, 0.46)))
        elif family == "red_on_red":
            if r < 0.75:  # red positive, dark grey negative (Malta-like)
                pos = _hsv_color(rng, float(rng.uniform(-0.02, 0.03)),
                                 float(rng.uniform(0.52, 0.92)),
                                 float(rng.uniform(0.52, 0.92)))
                neg = _hsv_color(rng, float(rng.uniform(0.0, 0.10)),
                                 float(rng.uniform(0.0, 0.30)),
                                 float(rng.uniform(0.10, 0.38)))
            else:  # grey positive, dark red negative (red not always pos)
                pos = _hsv_color(rng, float(rng.uniform(0.0, 0.12)),
                                 float(rng.uniform(0.0, 0.14)),
                                 float(rng.uniform(0.48, 0.78)))
                neg = _hsv_color(rng, float(rng.uniform(-0.02, 0.03)),
                                 float(rng.uniform(0.45, 0.85)),
                                 float(rng.uniform(0.28, 0.56)))
        elif family == "pale_grey":
            if r < 0.55:  # white/cream positive, pale grey neg (Oslo-like)
                pos = _hsv_color(rng, float(rng.uniform(0.06, 0.16)),
                                 float(rng.uniform(0.0, 0.20)),
                                 float(rng.uniform(0.88, 1.0)))
                neg = _hsv_color(rng, float(rng.uniform(0.0, 0.14)),
                                 float(rng.uniform(0.0, 0.16)),
                                 float(rng.uniform(0.56, 0.84)))
            else:  # pale grey positive, mid grey negative
                pos = _hsv_color(rng, float(rng.uniform(0.0, 0.14)),
                                 float(rng.uniform(0.0, 0.18)),
                                 float(rng.uniform(0.72, 0.92)))
                neg = _hsv_color(rng, float(rng.uniform(0.0, 0.14)),
                                 float(rng.uniform(0.0, 0.20)),
                                 float(rng.uniform(0.40, 0.68)))
        elif family == "green_orange":
            if r < 0.65:  # green positive/lighter (Africa corrected sign)
                pos = _hsv_color(rng, float(rng.uniform(0.27, 0.43)),
                                 float(rng.uniform(0.32, 0.78)),
                                 float(rng.uniform(0.52, 0.95)))
                neg = _hsv_color(rng, float(rng.uniform(0.04, 0.11)),
                                 float(rng.uniform(0.55, 0.98)),
                                 float(rng.uniform(0.42, 0.82)))
            else:  # orange positive, darker green negative
                pos = _hsv_color(rng, float(rng.uniform(0.04, 0.11)),
                                 float(rng.uniform(0.55, 0.98)),
                                 float(rng.uniform(0.78, 1.0)))
                neg = _hsv_color(rng, float(rng.uniform(0.27, 0.43)),
                                 float(rng.uniform(0.35, 0.85)),
                                 float(rng.uniform(0.28, 0.62)))
        elif family == "red_black":
            if r < 0.60:  # red positive, black negative
                pos = _hsv_color(rng, float(rng.uniform(-0.02, 0.03)),
                                 float(rng.uniform(0.50, 0.92)),
                                 float(rng.uniform(0.48, 0.92)))
                neg = _hsv_color(rng, float(rng.uniform(0.0, 0.10)),
                                 float(rng.uniform(0.0, 0.35)),
                                 float(rng.uniform(0.06, 0.24)))
            elif r < 0.85:  # red positive, brown negative, small gap
                pos = _hsv_color(rng, float(rng.uniform(-0.02, 0.04)),
                                 float(rng.uniform(0.50, 0.90)),
                                 float(rng.uniform(0.55, 0.95)))
                neg = _hsv_color(rng, float(rng.uniform(0.03, 0.10)),
                                 float(rng.uniform(0.35, 0.70)),
                                 float(rng.uniform(0.28, 0.58)))
            else:  # tan positive, dark red negative
                pos = _hsv_color(rng, float(rng.uniform(0.05, 0.12)),
                                 float(rng.uniform(0.25, 0.55)),
                                 float(rng.uniform(0.60, 0.90)))
                neg = _hsv_color(rng, float(rng.uniform(-0.02, 0.03)),
                                 float(rng.uniform(0.45, 0.85)),
                                 float(rng.uniform(0.25, 0.52)))
        else:  # mint_grey: mint/white/light-grey positive, grey negative
            if r < 0.45:
                pos = _hsv_color(rng, float(rng.uniform(0.33, 0.46)),
                                 float(rng.uniform(0.20, 0.58)),
                                 float(rng.uniform(0.72, 0.98)))
            elif r < 0.75:
                pos = _hsv_color(rng, float(rng.uniform(0.06, 0.16)),
                                 float(rng.uniform(0.0, 0.18)),
                                 float(rng.uniform(0.86, 1.0)))
            else:
                pos = _hsv_color(rng, float(rng.uniform(0.55, 0.68)),
                                 float(rng.uniform(0.05, 0.30)),
                                 float(rng.uniform(0.68, 0.92)))
            neg = _hsv_color(rng, float(rng.uniform(0.0, 0.14)),
                             float(rng.uniform(0.0, 0.22)),
                             float(rng.uniform(0.34, 0.68)))
        gap = luminance(pos) - luminance(neg)
        if 14 <= gap <= 72:
            return pos, neg
    return (190, 190, 194), (110, 84, 60)


_CLOSE_FIELDS = [(28, 38, 92), (22, 96, 64), (96, 28, 38), (70, 70, 74),
                 (112, 112, 116), (74, 44, 110), (104, 72, 44),
                 (226, 214, 188), (62, 72, 88), (24, 110, 66),
                 (88, 104, 118), (36, 36, 40)]
_CLOSE_POINT_PAIRS = [((240, 240, 236), (28, 28, 30)),
                      ((190, 40, 40), (240, 240, 236)),
                      ((128, 128, 132), (240, 240, 236)),
                      ((96, 58, 34), (242, 232, 200)),
                      ((64, 168, 84), (236, 138, 44)),
                      ((52, 96, 196), (240, 240, 236))]


def make_close_pair_themes(n_per_family, seed):
    """Return {family: [themes]} with n_per_family themes each."""
    rng = np.random.default_rng(seed)
    out = {}
    for family in CLOSE_PAIR_FAMILIES:
        themes = []
        for _ in range(n_per_family):
            pos, neg = _close_pair(rng, family)
            field = _CLOSE_FIELDS[int(rng.integers(0, len(_CLOSE_FIELDS)))]
            # Keep the field from swallowing both checker sets.
            def _d(a, b):
                return sum((x - y) ** 2 for x, y in zip(a, b)) ** 0.5
            if _d(field, pos) < 30 and _d(field, neg) < 30:
                field = (28, 38, 92)
            r = rng.random()
            if r < 0.45:
                pa, pb = pos, neg  # checker equals point color
            elif r < 0.65:
                pa, pb = neg, pos
            else:
                pa, pb = _CLOSE_POINT_PAIRS[
                    int(rng.integers(0, len(_CLOSE_POINT_PAIRS)))]
                if rng.random() < 0.5:
                    pa, pb = pb, pa
            frame = _hsv_color(rng, float(rng.uniform(0.0, 0.12)),
                               float(rng.uniform(0.0, 0.5)),
                               float(rng.uniform(0.12, 0.38)))
            table = _hsv_color(rng, float(rng.random()),
                               float(rng.uniform(0.05, 0.4)),
                               float(rng.uniform(0.28, 0.60)))
            themes.append((field, pa, pb, frame, pos, neg, table))
        out[family] = themes
    return out


# Measured auto-corner affine error, expanded94 (diagnosis-corners-
# v9.json): per source, tuples of (translation dx at board center,
# dy, scale_x, scale_y) in rectified pixels, auto warp relative to
# manual/refit warp. Wikimedia excluded (tilted, detector failure
# scale_x up to 1.60) and one 41aNoSehfZw frame with displacement
# over 30 px excluded. Rotation and shear measured at zero for
# every non-wikimedia frame (both corner sets axis-aligned), so
# only a token rotation/shear is sampled. Sampling is source
# balanced (source uniform, then frame) so repeated broadcast
# corners do not dominate, with small smoothing noise. Twenty
# percent of draws shrink toward identity, covering sources whose
# auto corners are already accurate.
EMPIRICAL_AUTO_AFFINE = {
    "41aNoSehfZw": [(2.521, 2.403, 1.0087, 1.0156), (4.037, -9.409, 1.0241, 1.0136), (3.628, -4.381, 1.016, 1.0619), (3.26, -2.58, 1.0187, 1.0721), (3.294, 2.779, 1.0295, 1.0106), (3.628, -11.431, 1.016, 1.0075), (1.748, 1.711, 1.0187, 0.9955), (2.874, 2.047, 1.016, 0.9926), (1.748, 3.787, 1.0187, 1.0015), (2.12, -5.425, 1.016, 1.0519), (2.874, 0.691, 1.016, 1.0045), (1.748, 2.763, 1.0187, 1.0045), (1.757, 2.382, 1.0241, 0.9896)],
    "5iOq4qCi-mM": [(-0.466, -10.587, 0.9951, 0.8995), (-0.929, -9.094, 0.9919, 0.9056), (-0.941, -9.39, 1.0049, 0.8965), (-0.941, -9.81, 1.0049, 0.8995), (-1.389, -4.915, 0.9887, 0.8589)],
    "6KkgZf582ro": [(1.592, -0.092, 1.0044, 0.9883), (1.584, -0.393, 0.999, 1.0063), (1.973, -0.385, 1.0017, 0.9858), (1.592, 1.096, 1.0044, 0.9985), (1.973, 1.096, 1.0017, 0.9985), (0.82, -0.385, 1.0044, 0.9858), (0.82, 1.681, 1.0044, 0.9934), (0.818, 0.445, 0.9997, 0.9858), (-0.338, -0.73, 1.0023, 0.9708), (-0.338, -1.32, 1.0023, 0.9758)],
    "7KmvYPa0kus": [(1.018, 1.322, 1.0011, 0.9957), (1.012, 6.35, 0.9952, 1.0629), (1.012, -0.665, 0.9952, 1.0014), (1.012, 0.0, 0.9952, 1.0073)],
    "DZvi938AG-k": [(0.931, -14.024, 0.9978, 0.8643)],
    "Ow_-WNcpLKo": [(5.476, -19.989, 1.0345, 0.9649), (5.098, -12.778, 1.0398, 0.9219), (5.098, 2.032, 1.0398, 0.9382), (5.098, 1.631, 1.0398, 0.9415), (5.098, 6.715, 1.0398, 0.969), (5.098, 6.319, 1.0398, 0.9725), (5.098, 7.161, 1.0398, 0.9725), (5.098, 5.833, 1.0398, 0.962), (4.611, 6.715, 1.0434, 0.969), (5.098, -20.985, 1.0398, 0.969), (5.582, 6.273, 1.0361, 0.9655), (5.098, 7.555, 1.0398, 0.969)],
    "PPu38oxZNaE": [(5.819, -14.107, 1.0196, 1.0691), (6.198, -6.557, 1.0105, 1.0066), (5.819, -3.604, 1.0196, 1.0276), (5.819, -2.567, 1.0196, 1.0246), (3.676, -1.621, 1.027, 1.0438), (3.698, -5.205, 1.0332, 1.0108), (6.198, -1.22, 1.0105, 1.0432)],
    "a-NjHUOIo8w": [(1.429, -0.885, 1.0036, 1.0177), (1.029, 0.177, 1.0, 1.0154), (1.481, -0.534, 0.9968, 1.0217), (1.481, -4.225, 0.9968, 1.0543), (1.481, -0.177, 0.9968, 1.0185), (0.514, -1.324, 1.0036, 1.088)],
    "b8Ncyz-tht0": [(0.122, -1.438, 0.989, 0.9958), (-0.365, 5.006, 0.9856, 0.9272)],
    "cKO7bBCb7II": [(0.712, 1.004, 1.0022, 0.9899), (0.368, -2.34, 1.0047, 0.9157), (1.769, -2.933, 1.0144, 1.0183), (0.719, 3.496, 1.012, 0.9682), (0.368, -1.746, 1.0047, 0.9157), (0.37, 3.19, 1.0095, 0.9709), (1.06, 1.637, 1.0047, 0.9844), (0.37, 1.646, 1.0095, 0.9899), (0.522, 1.719, 1.0, 0.9783), (-0.865, 2.693, 0.9952, 0.9917), (-0.52, -6.303, 0.9976, 0.9626), (-0.865, -0.481, 0.9952, 1.0028), (0.522, -3.45, 1.0, 1.0286)],
    "d6rmNTK5zH8": [(0.386, -0.325, 0.9933, 0.9958), (0.0, -1.281, 0.9906, 0.9819)],
    "rACn3XKLOMM": [(3.167, -0.317, 1.0104, 1.0208), (3.538, -1.68, 1.0078, 1.0268), (3.538, -1.336, 1.0078, 1.0238), (2.764, -1.328, 1.0025, 1.0178), (3.538, -1.328, 1.0078, 1.0178), (3.15, -2.014, 1.0051, 1.0238), (0.992, -0.042, 0.999, 1.007), (1.366, -0.382, 0.9964, 1.01)],
    "spW1KHxS2lU": [(1.714, 1.002, 1.0, 1.027), (2.662, -16.958, 1.0129, 0.9992), (2.645, -21.373, 1.0064, 0.9696)],
}
_AUTO_SOURCES = sorted(EMPIRICAL_AUTO_AFFINE)


def sample_auto_affine(rng):
    """(tdx, tdy, sx, sy, rot_deg, shear) matched to measured error."""
    src = _AUTO_SOURCES[int(rng.integers(0, len(_AUTO_SOURCES)))]
    tuples = EMPIRICAL_AUTO_AFFINE[src]
    tdx, tdy, sx, sy = tuples[int(rng.integers(0, len(tuples)))]
    tdx += float(rng.normal(0, 0.7))
    tdy += float(rng.normal(0, 1.0))
    sx += float(rng.normal(0, 0.004))
    sy += float(rng.normal(0, 0.006))
    if rng.random() < 0.20:
        shrink = float(rng.uniform(0.1, 0.4))
        tdx, tdy = tdx * shrink, tdy * shrink
        sx = 1.0 + (sx - 1.0) * shrink
        sy = 1.0 + (sy - 1.0) * shrink
    tdx = float(np.clip(tdx, -3.0, 7.5))
    tdy = float(np.clip(tdy, -22.0, 9.0))
    sx = float(np.clip(sx, 0.985, 1.05))
    sy = float(np.clip(sy, 0.85, 1.09))
    rot = float(np.clip(rng.normal(0, 0.25), -0.6, 0.6))
    shear = float(np.clip(rng.normal(0, 0.002), -0.005, 0.005))
    return tdx, tdy, sx, sy, rot, shear


def apply_auto_jitter(arr, rng):
    """Warp a rendered board by a measured auto-corner affine.

    Content mapping v = A (u - c) + c + t about board center
    c = (168, 135), A = R(rot) diag(sx, sy) shear. PIL AFFINE
    needs the inverse (output to input) coefficients. Warping the
    whole image moves point triangles, rails, and stacks together,
    as a real auto-corner warp does, unlike stack-only base inset.
    """
    tdx, tdy, sx, sy, rot_deg, shear = sample_auto_affine(rng)
    th = math.radians(rot_deg)
    a_mat = np.array([[math.cos(th), -math.sin(th)],
                      [math.sin(th), math.cos(th)]]) @ np.array(
                          [[sx, shear * sy], [0.0, sy]])
    center = np.array([168.0, 135.0])
    t_vec = np.array([tdx, tdy])
    inv = np.linalg.inv(a_mat)
    offset = center - inv @ (center + t_vec)
    coeffs = (inv[0, 0], inv[0, 1], offset[0],
              inv[1, 0], inv[1, 1], offset[1])
    img = Image.fromarray(np.asarray(arr).astype(np.uint8), "RGB")
    fill = tuple(int(v) for v in np.asarray(arr)[0, 0])
    warped = img.transform((W, H), Image.AFFINE, coeffs,
                           resample=Image.BILINEAR, fillcolor=fill)
    return np.asarray(warped)



def mixed_train_themes_v8():
    """V8 mix: v6 proportions scaled to 90 percent (classic, aug,
    saturated 13.5 each, real 27, hard 22.5) plus targeted 10
    percent, as counts out of 180."""
    aug = make_augmented_themes(TRAIN_THEMES, 24, seed=818181)
    sat = make_saturated_themes(24, seed=828282)
    classic = [TRAIN_THEMES[i % len(TRAIN_THEMES)] for i in range(24)]
    rng = np.random.default_rng(8080)
    real = [REAL_BOARD_THEMES[int(i)] for i in
            rng.integers(0, len(REAL_BOARD_THEMES), size=49)]
    hard = [HARD_PAIR_THEMES[int(i)] for i in
            rng.integers(0, len(HARD_PAIR_THEMES), size=41)]
    targeted = [TARGETED_THEMES[i % len(TARGETED_THEMES)]
                for i in range(18)]
    return classic + aug + sat + real + hard + targeted


def mixed_train_themes():
    """v5 mix: 20 percent classic, 20 percent hue-randomized checkers
    on classic bases, 20 percent saturated themes, 40 percent
    real-board themes (dark fields, point color equal checker color,
    small luminance gaps)."""
    aug = make_augmented_themes(TRAIN_THEMES, 36, seed=31337)
    sat = make_saturated_themes(36, seed=271828)
    classic = [TRAIN_THEMES[i % len(TRAIN_THEMES)] for i in range(36)]
    rng = np.random.default_rng(5150)
    real = [REAL_BOARD_THEMES[int(i)] for i in
            rng.integers(0, len(REAL_BOARD_THEMES), size=72)]
    return classic + aug + sat + real


TRAIN_OVERLAY_PALETTE = [(18, 24, 48), (10, 10, 12), (240, 240, 240),
                         (90, 16, 20), (14, 52, 38), (30, 30, 90)]
HELDOUT_OVERLAY_PALETTE = [(150, 20, 120), (0, 120, 130), (235, 190, 20),
                           (120, 40, 160)]


def _unit(angle):
    return (math.cos(angle), math.sin(angle))


def sample_style(rng, mode):
    """Per-board v3 realism style.

    mode train/test: full randomization (test differs by held-out themes,
    seeds, and combinations). big: large diameter long points. materials,
    parallax, overlay, corner, realism: forced-strong feature slices.
    heldout: combinations training never samples (diamond/star designs,
    3-4 rings, strong translucency, side camera, magenta/teal/yellow
    overlay panels). Diameter is weighted toward real scale, about 1/8
    of field height (roughly 29 px canonical), range kept 19..31.
    mode shadow (v14): mild geometry plus cast-shadow band, contrast
    compression, stronger drop shadows, for shadow and low-contrast
    occupied accuracy. Generic lighting only, no labeled frame copied.
    """
    shadow_mode = mode == "shadow"
    shadow_mild = mode == "shadow_mild"
    if shadow_mode or shadow_mild:
        mode = "mild"
    r = rng.random()
    if mode == "big":
        diameter = float(rng.uniform(27.5, 31.0))
    elif r < 0.70:
        diameter = float(rng.uniform(21.0, 27.0))  # v6 real scale
    elif r < 0.85:
        diameter = float(rng.uniform(19.0, 22.0))
    else:
        diameter = float(rng.uniform(26.0, 30.0))
    heldout = mode == "heldout"
    strong_mat = mode in ("materials", "realism")
    # Camera direction: mostly from the bottom edge, sometimes top or side.
    cr = rng.random()
    if heldout:
        cam_angle = float(rng.choice([0.0, math.pi])) \
            + float(rng.uniform(-0.35, 0.35))
    elif cr < 0.55:
        cam_angle = math.pi / 2 + float(rng.uniform(-0.6, 0.6))
    elif cr < 0.75:
        cam_angle = -math.pi / 2 + float(rng.uniform(-0.6, 0.6))
    else:
        cam_angle = float(rng.uniform(0, 2 * math.pi))
    if shadow_mild:
        # V16 mild shadow, no cast band: drop shadows and stack
        # shade below v14/v15 shadow ranges.
        checker_h = float(rng.uniform(0.6, 2.0))
        shadow_len = float(rng.uniform(3.0, 7.0))
        stack_shade = float(rng.uniform(0.15, 0.35))
    elif shadow_mode:
        checker_h = float(rng.uniform(0.8, 2.2))
        shadow_len = float(rng.uniform(7.0, 14.0))
        stack_shade = float(rng.uniform(0.30, 0.50))
    elif mode in ("parallax", "realism") or heldout:
        checker_h = float(rng.uniform(1.5, 2.6))
        shadow_len = float(rng.uniform(3.5, 8.0))
        stack_shade = float(rng.uniform(0.22, 0.40))
    elif rng.random() < 0.15:
        checker_h = 0.0
        shadow_len = float(rng.uniform(0.0, 2.0))
        stack_shade = float(rng.uniform(0.0, 0.12))
    else:
        checker_h = float(rng.uniform(0.6, 2.0))
        shadow_len = float(rng.uniform(1.5, 6.0))
        stack_shade = float(rng.uniform(0.05, 0.28))
    shadow_angle = float(rng.uniform(0, 2 * math.pi))
    if mode == "overlay":
        overlay_p, overlay_strength = 1.0, float(rng.uniform(0.7, 1.0))
    elif mode == "realism":
        overlay_p, overlay_strength = 0.85, float(rng.uniform(0.4, 1.0))
    elif heldout:
        overlay_p, overlay_strength = 0.75, float(rng.uniform(0.4, 1.0))
    elif mode in ("materials", "parallax", "corner"):
        overlay_p, overlay_strength = 0.20, float(rng.uniform(0.2, 0.7))
    else:
        overlay_p, overlay_strength = 0.45, float(rng.uniform(0.15, 1.0))
    if mode == "corner":
        corner_px = float(rng.uniform(6.0, 11.0))
        rot_deg = float(rng.uniform(2.0, 4.0))
        scale_jitter = float(rng.uniform(0.05, 0.08))
        trans_px = float(rng.uniform(5.0, 9.0))
    elif mode == "realism":
        corner_px = float(rng.uniform(3.0, 8.0))
        rot_deg = float(rng.uniform(0.8, 3.0))
        scale_jitter = float(rng.uniform(0.02, 0.06))
        trans_px = float(rng.uniform(2.0, 7.0))
    elif rng.random() < 0.5:
        corner_px = float(rng.uniform(0.0, 3.0))
        rot_deg = float(rng.uniform(0.0, 1.2))
        scale_jitter = float(rng.uniform(0.0, 0.025))
        trans_px = float(rng.uniform(0.0, 3.0))
    else:
        corner_px = float(rng.uniform(3.0, 7.0))
        rot_deg = float(rng.uniform(1.0, 2.6))
        scale_jitter = float(rng.uniform(0.02, 0.055))
        trans_px = float(rng.uniform(2.0, 6.0))
    # v5 systematic registration randomization. Corner conventions
    # differ by source on real frames: some quads include a tray or
    # rail on one side, which compresses pitch and shifts the board.
    corner_mode = rng.random()
    if mode == "registration":
        pitch = float(rng.choice([rng.uniform(0.90, 0.96),
                                  rng.uniform(0.99, 1.04)]))
        reg_dx = float(rng.uniform(-12, 12))
        block_l = float(rng.uniform(-8, 8))
        block_r = float(rng.uniform(-8, 8))
        inset_top = float(rng.uniform(0, 10))
        inset_bottom = float(rng.uniform(0, 10))
        aniso = float(rng.choice([rng.uniform(0.80, 0.92),
                                  rng.uniform(1.08, 1.25)]))
    elif corner_mode < 0.14:
        # Left tray/rail inside the quad: pitch shrinks, board right.
        pitch = float(rng.uniform(0.90, 0.97))
        reg_dx = float(rng.uniform(4, 12))
        block_l = float(rng.uniform(-6, 6))
        block_r = float(rng.uniform(-6, 6))
        inset_top = float(rng.uniform(0, 8))
        inset_bottom = float(rng.uniform(0, 8))
        aniso = float(rng.uniform(0.85, 1.22))
    elif corner_mode < 0.28:
        # Right tray inside the quad: pitch shrinks, board left.
        pitch = float(rng.uniform(0.90, 0.97))
        reg_dx = float(rng.uniform(-12, -4))
        block_l = float(rng.uniform(-6, 6))
        block_r = float(rng.uniform(-6, 6))
        inset_top = float(rng.uniform(0, 8))
        inset_bottom = float(rng.uniform(0, 8))
        aniso = float(rng.uniform(0.85, 1.22))
    elif corner_mode < 0.38:
        # Both rails inside: pitch shrinks, small shift.
        pitch = float(rng.uniform(0.90, 0.98))
        reg_dx = float(rng.uniform(-4, 4))
        block_l = float(rng.uniform(-6, 6))
        block_r = float(rng.uniform(-6, 6))
        inset_top = float(rng.uniform(0, 8))
        inset_bottom = float(rng.uniform(0, 8))
        aniso = float(rng.uniform(0.85, 1.22))
    else:
        pitch = float(rng.uniform(0.90, 1.04)) if rng.random() < 0.75 \
            else float(rng.uniform(0.97, 1.015))
        reg_dx = float(rng.uniform(-8, 8))
        block_l = float(rng.uniform(-6, 6))
        block_r = float(rng.uniform(-6, 6))
        inset_top = float(rng.uniform(0, 8))
        inset_bottom = float(rng.uniform(0, 8))
        aniso = float(rng.uniform(0.88, 1.18)) if rng.random() < 0.6 \
            else float(rng.uniform(0.80, 1.25))
    if mode == "mild":
        # V9 matched mild: registration components halved versus v6
        # mild, because the auto_jitter extraction variant adds the
        # measured auto-corner affine on top. Total jitter then
        # approximates the measured expanded94 distribution rather
        # than broad v7 jitter stacked on v6 jitter.
        pitch = float(rng.uniform(0.975, 1.01))
        reg_dx = float(rng.uniform(-2, 2))
        block_l = float(rng.uniform(-1.5, 1.5))
        block_r = float(rng.uniform(-1.5, 1.5))
        inset_top = float(rng.uniform(0, 2.5))
        inset_bottom = float(rng.uniform(0, 2.5))
        aniso = float(rng.uniform(0.95, 1.07))
        corner_px *= 0.5
        rot_deg *= 0.5
        scale_jitter *= 0.5
        trans_px *= 0.5
    reg_dy = float(rng.uniform(-1.5, 1.5)) if mode == "mild" \
        else float(rng.uniform(-6, 6))
    spacing_frac = float(rng.uniform(0.75, 1.15)) \
        if rng.random() < 0.85 else float(rng.uniform(0.55, 0.75))
    if shadow_mild:
        shadow_alpha = int(rng.integers(70, 121))
        cast_strength = 0.0
        cast_angle = 0.0
        cast_offset = 0.0
        cast_soft = 0.2
        contrast_compress = float(rng.uniform(0.85, 0.97))
        bright_scale = float(rng.uniform(0.85, 1.00))
    elif shadow_mode:
        shadow_alpha = int(rng.integers(130, 191))
        cast_strength = float(rng.uniform(0.35, 0.65))
        cast_angle = float(rng.uniform(0, 2 * math.pi))
        cast_offset = float(rng.uniform(-0.35, 0.35))
        cast_soft = float(rng.uniform(0.08, 0.30))
        contrast_compress = float(rng.uniform(0.55, 0.80))
        bright_scale = float(rng.uniform(0.62, 0.90))
    else:
        shadow_alpha = None
        cast_strength = 0.0
        cast_angle = 0.0
        cast_offset = 0.0
        cast_soft = 0.2
        contrast_compress = 1.0
        bright_scale = 1.0
    return {
        "diameter": diameter,
        "spacing_scale": float(rng.uniform(0.78, 1.08)),
        "spacing_frac": spacing_frac,
        "block_off_left": block_l, "block_off_right": block_r,
        "reg_dx": reg_dx, "reg_dy": reg_dy,
        "base_inset_top": inset_top, "base_inset_bottom": inset_bottom,
        "aniso_ratio": aniso,
        "asym_px": float(rng.uniform(-6, 6)),
        "asym_y_px": float(rng.uniform(-4, 4)),
        "tip_top": float(rng.uniform(127, 137)),
        "point_half_w": float(rng.uniform(7.5, 10.5)),
        "mat_pos": sample_material(rng, heldout=heldout, strong=strong_mat),
        "mat_neg": sample_material(rng, heldout=heldout, strong=strong_mat),
        "cam_dir": _unit(cam_angle),
        "checker_h": checker_h,
        "shadow_len": shadow_len,
        "shadow_dir": _unit(shadow_angle),
        "shadow_alpha": shadow_alpha if shadow_alpha is not None
        else int(rng.integers(45, 106)),
        "light_dir": _unit(shadow_angle + math.pi
                           + float(rng.uniform(-0.5, 0.5))),
        "stack_shade": stack_shade,
        "messy": float(rng.uniform(0.7, 1.9)),
        "lean": float(rng.uniform(-0.35, 0.35)),
        "overlay_p": overlay_p,
        "overlay_strength": overlay_strength,
        "overlay_palette": HELDOUT_OVERLAY_PALETTE if heldout
        else TRAIN_OVERLAY_PALETTE,
        "arrow_p": 0.30 if mode in ("overlay", "realism") else 0.12,
        "corner_px": corner_px, "rot_deg": rot_deg,
        "scale_jitter": scale_jitter, "trans_px": trans_px,
        "field_x0": float(rng.uniform(21.5, 26.5)) if mode == "mild"
        else float(rng.uniform(19, 29)),
        "field_y0": float(rng.uniform(17.5, 22.5)) if mode == "mild"
        else float(rng.uniform(15, 25)),
        "field_x1": float(rng.uniform(309.5, 314.5)) if mode == "mild"
        else float(rng.uniform(307, 317)),
        "field_y1": float(rng.uniform(247.5, 252.5)) if mode == "mild"
        else float(rng.uniform(245, 255)),
        "bar_w": float(rng.uniform(10, 24)),
        "bar_cx_off": float(rng.uniform(-2.5, 2.5)),
        "tray_x0": float(rng.uniform(306, 316)),
        "tray_x1": float(rng.uniform(337, 346)),
        "tray_cx_off": float(rng.uniform(-3.5, 3.5)),
        "point_scale": pitch,
        "edge_stack_p": 0.35,
        "frame_shade": float(rng.uniform(0.7, 1.45)),
        "cast_shadow_strength": cast_strength,
        "cast_shadow_angle": cast_angle,
        "cast_shadow_offset": cast_offset,
        "cast_shadow_soft": cast_soft,
        "contrast_compress": contrast_compress,
        "bright_scale": bright_scale,
    }



# Horizontal mirror permutation of strip indices: top points reverse,
# bottom points reverse, bar and tray strips stay (their checker sign
# is unchanged by a left-right mirror).
FLIP_PERM = (list(range(11, -1, -1)) + list(range(23, 11, -1))
             + [24, 25, 26, 27])


def flip_features(feats, labels):
    """Mirror strip features left-right and permute strips/labels."""
    grid = feats.reshape(N_STRIPS, FEAT_H, FEAT_W, 3)[:, :, ::-1, :]
    return (grid[FLIP_PERM].reshape(N_STRIPS, FEAT_DIM).copy(),
            labels[FLIP_PERM].copy())


def photometric_features(feats, rng):
    """Channel gains, contrast, brightness and gamma on standardized
    strip features (values centered near 128). Applied per board so
    relative light/dark checker ordering is mostly preserved while
    absolute colors move, mimicking broadcast color variation."""
    x = feats.astype(np.float32)
    gains = rng.uniform(0.72, 1.38, size=3).astype(np.float32)
    contrast = float(rng.uniform(0.72, 1.35))
    bright = float(rng.uniform(-18.0, 18.0))
    grid = x.reshape(N_STRIPS, FEAT_H, FEAT_W, 3)
    grid = 128.0 + (grid - 128.0) * contrast * gains + bright
    if rng.random() < 0.5:
        gamma = float(rng.uniform(0.75, 1.35))
        grid = 255.0 * np.power(np.clip(grid, 0, 255) / 255.0, gamma)
    return np.clip(grid, 0, 255).reshape(N_STRIPS, FEAT_DIM).astype(np.uint8)


def _render_chunk(task):
    """Worker: render a chunk of boards with per-board seeds.

    Deterministic regardless of worker count: board i always uses seed
    derived from (seed, i). Returns feats, labels, first sample image.
    """
    (start, count, seed, themes, slice_name, variants, style_mode) = task
    v = len(variants)
    feats = np.empty((count * v, N_STRIPS, FEAT_DIM), dtype=np.uint8)
    labels = np.empty((count * v, N_STRIPS), dtype=np.int8)
    sample = None
    for j in range(count):
        i = start + j
        rng = np.random.default_rng(
            np.random.SeedSequence([seed, i, 101]))
        aug_rng = np.random.default_rng(
            np.random.SeedSequence([seed, i, 202]))
        style = sample_style(aug_rng, style_mode) if style_mode else None
        arr, lab = render_board(rng, themes, slice_name, style=style)
        if sample is None:
            sample = arr
        base_f = None
        for k, kind in enumerate(variants):
            lab_k = lab
            if kind == "id":
                f = extract_features(arr)
                base_f = f
            elif kind == "board_shift":
                f = extract_features(arr, dx=int(aug_rng.integers(-9, 10)),
                                     dy=int(aug_rng.integers(-7, 8)))
            elif kind == "shift_mix" and aug_rng.random() < 0.45:
                f = extract_features(arr, dx=int(aug_rng.integers(-9, 10)),
                                     dy=int(aug_rng.integers(-7, 8)))
            elif kind in ("strip_jitter", "shift_mix"):
                offs = np.stack([aug_rng.integers(-7, 8, size=N_STRIPS),
                                 aug_rng.integers(-5, 6, size=N_STRIPS)],
                                axis=1)
                f = extract_features(arr, strip_offsets=offs)
            elif kind == "auto_jitter":
                # V9: measured auto-corner affine warp of the whole
                # board, then the same flip and photometric jitter
                # reg_mild applies.
                f = extract_features(apply_auto_jitter(arr, aug_rng))
                if aug_rng.random() < 0.5:
                    f, lab_k = flip_features(f, lab)
                if aug_rng.random() < 0.6:
                    f = photometric_features(f, aug_rng)
            elif kind in ("aug_mix", "reg_mix", "reg_mild"):
                # v5 reg_mix: systematic per-board registration offsets
                # at extraction (pitch, block offsets, dx/dy, base
                # inset), plus mirror flip and photometric jitter.
                r = aug_rng.random()
                if kind in ("reg_mix", "reg_mild") and r < 0.75:
                    mild_a = kind == "reg_mild"
                    pitch_a = float(aug_rng.uniform(
                        0.95, 1.02)) if mild_a else float(
                        aug_rng.uniform(0.90, 1.04))
                    dx_a = float(aug_rng.uniform(-4, 4)) if mild_a \
                        else float(aug_rng.uniform(-8, 8))
                    dy_a = float(aug_rng.uniform(-3, 3)) if mild_a \
                        else float(aug_rng.uniform(-6, 6))
                    bl = float(aug_rng.uniform(-3, 3)) if mild_a \
                        else float(aug_rng.uniform(-6, 6))
                    br = float(aug_rng.uniform(-3, 3)) if mild_a \
                        else float(aug_rng.uniform(-6, 6))
                    ins_t = float(aug_rng.uniform(0, 5)) if mild_a \
                        else float(aug_rng.uniform(0, 8))
                    ins_b = float(aug_rng.uniform(0, 5)) if mild_a \
                        else float(aug_rng.uniform(0, 8))
                    centers_a = POINT_CENTERS_X + POINT_CENTERS_X \
                        + [BAR_X, BAR_X, TRAY_X, TRAY_X]
                    offs = np.zeros((N_STRIPS, 2), dtype=int)
                    for si, cx_a in enumerate(centers_a):
                        col = si % 12 if si < 24 else -1
                        block = bl if 0 <= col < 6 else \
                            (br if col >= 6 or si >= 26 else 0.0)
                        top_row = si < 12 or si in (24, 26)
                        ox = dx_a + (cx_a - 168.0) * (pitch_a - 1.0) + block
                        oy = dy_a + (-ins_t if top_row else ins_b)
                        offs[si, 0] = int(round(ox)) \
                            + int(aug_rng.integers(-2, 3))
                        offs[si, 1] = int(round(oy)) \
                            + int(aug_rng.integers(-2, 3))
                    f = extract_features(arr, strip_offsets=offs)
                elif r < 0.35:
                    f = extract_features(
                        arr, dx=int(aug_rng.integers(-12, 13)),
                        dy=int(aug_rng.integers(-9, 10)))
                elif r < 0.65:
                    offs = np.stack(
                        [aug_rng.integers(-9, 10, size=N_STRIPS),
                         aug_rng.integers(-6, 7, size=N_STRIPS)], axis=1)
                    f = extract_features(
                        arr, dx=int(aug_rng.integers(-6, 7)),
                        dy=int(aug_rng.integers(-5, 6)),
                        strip_offsets=offs)
                else:
                    if base_f is None:
                        base_f = extract_features(arr)
                    f = base_f
                if aug_rng.random() < 0.5:
                    f, lab_k = flip_features(f, lab)
                if aug_rng.random() < 0.6:
                    f = photometric_features(f, aug_rng)
            else:
                raise ValueError(kind)
            feats[j * v + k] = f
            labels[j * v + k] = lab_k
    return start, feats, labels, sample


def make_dataset(n, seed, themes, slice_name, variants=("id",),
                 style_mode=None, workers=4):
    """Render n boards in parallel; extract each variant per board.

    Variants: "id", "board_shift", "strip_jitter", "shift_mix" (shift
    augmentation retained from v2, ranges widened slightly to match the
    corner jitter). style_mode None renders v2-like legacy boards;
    otherwise a sample_style mode. Returns feats, labels, samples,
    generation seconds.
    """
    v = len(variants)
    feats = np.empty((n * v, N_STRIPS, FEAT_DIM), dtype=np.uint8)
    labels = np.empty((n * v, N_STRIPS), dtype=np.int8)
    samples = []
    t0 = time.time()
    chunk = 60
    tasks = [(s, min(chunk, n - s), seed, themes, slice_name, variants,
              style_mode) for s in range(0, n, chunk)]
    if workers > 1 and n >= 120:
        import multiprocessing as mp
        with mp.Pool(workers) as pool:
            results = pool.imap_unordered(_render_chunk, tasks)
            for start, cfeats, clabels, sample in results:
                c = len(clabels)
                feats[start * v:start * v + c] = cfeats
                labels[start * v:start * v + c] = clabels
                if sample is not None and len(samples) < 2:
                    samples.append(sample)
    else:
        for task in tasks:
            start, cfeats, clabels, sample = _render_chunk(task)
            c = len(clabels)
            feats[start * v:start * v + c] = cfeats
            labels[start * v:start * v + c] = clabels
            if sample is not None and len(samples) < 2:
                samples.append(sample)
    return feats, labels, samples, time.time() - t0




# ---------------------------------------------------------------------------
# Small CNN with manual backprop. Forward pass is shared with
# inference.py so training and inference cannot drift apart.
# ---------------------------------------------------------------------------

class CNN:
    def __init__(self, rng, dims=None):
        # dims None reproduces the v14 architecture 20/28/28/112.
        # V18 point head: dims (32, 48, 48, 192) plus extra 1D conv
        # cw3b 48 to 48 along height, 294,817 parameters.
        def he(shape, fan_in):
            return (rng.standard_normal(shape, dtype=np.float32)
                    * math.sqrt(2.0 / fan_in)).astype(np.float32)
        if dims is None:
            c1, c2, c3, hid = 20, 28, 28, 112
            extra = {}
        else:
            c1, c2, c3, hid = dims
            extra = {"cw3b": he((3 * c3, c3), 3 * c3),
                     "cb3b": np.zeros(c3, np.float32)}
        self.p = {
            "cw1": he((27, c1), 27), "cb1": np.zeros(c1, np.float32),
            "cw2": he((12 * c1, c2), 12 * c1),
            "cb2": np.zeros(c2, np.float32),
            "cw3": he((3 * c2, c3), 3 * c2),
            "cb3": np.zeros(c3, np.float32),
            **extra,
            "w4": he((FEAT_H * c3, hid), FEAT_H * c3),
            "b4": np.zeros(hid, np.float32),
            "w5": he((hid, N_CLASSES), hid),
            "b5": np.zeros(N_CLASSES, np.float32),
        }
        self.m = {k: np.zeros_like(v) for k, v in self.p.items()}
        self.v = {k: np.zeros_like(v) for k, v in self.p.items()}
        self.step = 0

    def params(self):
        return self.p

    def probs(self, x_uint8):
        out = np.empty((len(x_uint8), N_CLASSES), dtype=np.float32)
        for s in range(0, len(x_uint8), 1024):
            out[s:s + 1024] = cnn_forward(self.p, x_uint8[s:s + 1024])
        return out

    def _backward(self, cache, grad_logits, drop_mask):
        p = self.p
        b = grad_logits.shape[0]
        grads = {}
        grads["w5"] = cache["h4"].T @ grad_logits + 1e-4 * p["w5"]
        grads["b5"] = grad_logits.sum(axis=0)
        gh4 = (grad_logits @ p["w5"].T) * drop_mask * (cache["h4_pre"] > 0)
        grads["w4"] = cache["flat"].T @ gh4 + 1e-4 * p["w4"]
        grads["b4"] = gh4.sum(axis=0)
        gh_final = (gh4 @ p["w4"].T).reshape(b, FEAT_H, -1)

        def conv1d_backward(gout, col, wkey):
            cout = gout.shape[2]
            g2 = gout.reshape(-1, cout)
            gw = col.T @ g2 + 1e-4 * p[wkey]
            gcol = (g2 @ p[wkey].T).reshape(b, FEAT_H, 3, -1)
            cin = gcol.shape[3]
            gxp = np.zeros((b, FEAT_H + 2, cin), dtype=np.float32)
            for k in range(3):
                gxp[:, k:k + FEAT_H, :] += gcol[:, :, k, :]
            return gw, gxp[:, 1:-1, :]

        if "cw3b" in p:
            g3b = gh_final * (cache["h3b_pre"] > 0)
            grads["cw3b"], gh3in = conv1d_backward(
                g3b, cache["col3b"], "cw3b")
            grads["cb3b"] = g3b.sum(axis=(0, 1))
            gh3 = gh3in * (cache["h3_pre"] > 0)
        else:
            gh3 = gh_final * (cache["h3_pre"] > 0)
        grads["cw3"], gh2 = conv1d_backward(gh3, cache["col3"], "cw3")
        grads["cb3"] = gh3.sum(axis=(0, 1))
        gh2 = gh2 * (cache["h2_pre"] > 0)
        grads["cw2"], gpooled = conv1d_backward(gh2, cache["col2"], "cw2")
        grads["cb2"] = gh2.sum(axis=(0, 1))

        # Zoned width pooling backward. Pooled channel order is
        # [max_left, max_center, mean_center, max_right], each C1
        # wide; zones are 2 conv columns each.
        c1 = cache["h1"].shape[3]
        zone_w = 2
        gh1 = np.zeros_like(cache["h1"])
        g_maxes = [gpooled[:, :, 0:c1], gpooled[:, :, c1:2 * c1],
                   gpooled[:, :, 3 * c1:4 * c1]]
        g_mean_center = gpooled[:, :, 2 * c1:3 * c1]
        gh1[:, :, zone_w:2 * zone_w, :] +=             g_mean_center[:, :, None, :] / zone_w
        for z in range(3):
            am = cache["argmax_w"][:, :, z, :]  # (B,28,C1) in 0..1
            for wpos in range(zone_w):
                gh1[:, :, z * zone_w + wpos, :] +=                     g_maxes[z] * (am == wpos)
        gh1 = gh1 * (cache["h1_pre"] > 0)

        g2 = gh1.reshape(-1, c1)
        grads["cw1"] = cache["col1"].T @ g2 + 1e-4 * p["cw1"]
        grads["cb1"] = g2.sum(axis=0)
        return grads

    def train_epochs(self, feats, labels, epochs, rng, lr0=0.003,
                     batch=512, class_weights=None, loss_weights=None,
                     strip_indices=None):
        x_all = feats.reshape(-1, FEAT_DIM)
        y_all = labels.reshape(-1).astype(np.int64) + LABEL_OFFSET
        n = len(y_all)
        if strip_indices is None:
            strip_idx = np.tile(np.arange(N_STRIPS), len(labels))
        else:
            strip_idx = np.tile(np.asarray(strip_indices), len(labels))
        flat_lab = labels.reshape(-1)
        # V6 loss weights from diagnosis-v5.md: occupied-to-empty is
        # the top error (height 1 worst), tall stacks undercount, and
        # nonzero bar was 1/19 correct under auto corners. Empty
        # points are slightly downweighted; empty-to-occupied was far
        # rarer (56) than occupied-to-empty (166) on the 93 frames.
        # V7 loss_weights keys: empty, occupied, tall, bar_nonzero,
        # bar_empty, tray_occupied. Defaults reproduce v6.
        lw = {"empty": 0.8, "occupied": 2.2, "tall": 3.0,
              "bar_nonzero": 5.0, "bar_empty": 1.0,
              "tray_occupied": 1.5}
        if loss_weights:
            lw.update(loss_weights)
        strip_factor = np.ones(n, dtype=np.float32)
        strip_factor[(strip_idx < 24) & (flat_lab == 0)] = lw["empty"]
        strip_factor[(strip_idx < 24) & (flat_lab != 0)] = lw["occupied"]
        strip_factor[(strip_idx < 24) & (np.abs(flat_lab) >= 4)] = lw["tall"]
        strip_factor[(strip_idx >= 24) & (strip_idx < 26)
                     & (flat_lab != 0)] = lw["bar_nonzero"]
        strip_factor[(strip_idx >= 24) & (strip_idx < 26)
                     & (flat_lab == 0)] = lw["bar_empty"]
        strip_factor[(strip_idx >= 26) & (flat_lab != 0)] = \
            lw["tray_occupied"]
        for epoch in range(epochs):
            lr = lr0 * (0.15 + 0.85 * 0.5 *
                        (1 + math.cos(math.pi * epoch / max(epochs, 1))))
            order = rng.permutation(n)
            total_loss, seen = 0.0, 0
            for start in range(0, n, batch):
                idx = order[start:start + batch]
                y = y_all[idx]
                drop = (rng.random((len(idx), len(self.p['b4'])), dtype=np.float32)
                        > 0.10).astype(np.float32) / 0.9
                probs, cache = cnn_forward(self.p, x_all[idx],
                                           return_cache=True,
                                           dropout_mask=drop)
                w = (class_weights[y] if class_weights is not None
                     else np.ones(len(y), np.float32)) \
                    * strip_factor[idx]
                # Focal-ish detached weighting: hard examples (low
                # true-class probability) count more. The weight is
                # treated as a constant, so this is weighted cross
                # entropy, not exact focal loss gradient.
                p_true = probs[np.arange(len(y)), y]
                w = w * np.power(1.0 - p_true, 0.5).astype(np.float32)
                total_loss += float(
                    -np.log(probs[np.arange(len(y)), y] + 1e-9).mean())
                seen += 1
                grad = probs.copy()
                grad -= 0.02 / N_CLASSES
                grad[np.arange(len(y)), y] -= 0.98
                grad *= (w / w.sum())[:, None].astype(np.float32)
                grads = self._backward(cache, grad, drop)
                self.step += 1
                for k, param in self.p.items():
                    g = grads[k].astype(np.float32)
                    self.m[k] = 0.9 * self.m[k] + 0.1 * g
                    self.v[k] = 0.999 * self.v[k] + 0.001 * g * g
                    m_hat = self.m[k] / (1 - 0.9 ** self.step)
                    v_hat = self.v[k] / (1 - 0.999 ** self.step)
                    param -= lr * m_hat / (np.sqrt(v_hat) + 1e-8)
            print(f"  epoch {epoch + 1}/{epochs} "
                  f"loss {total_loss / max(seen, 1):.4f} lr {lr:.5f}",
                  flush=True)


def predict_boards(model, feats):
    n = feats.shape[0]
    probs = np.empty((n, N_STRIPS, N_CLASSES), dtype=np.float32)
    flat = feats.reshape(-1, FEAT_DIM)
    for start in range(0, len(flat), 4096):
        probs.reshape(-1, N_CLASSES)[start:start + 4096] = \
            model.probs(flat[start:start + 4096])
    return probs


def totals_completion(pred, probs):
    """Same as v1: deficits go to the borne-off strip, surpluses are
    removed from the least confident strip of that side."""
    out = pred.copy()
    conf = probs.max(axis=2)
    for i in range(len(out)):
        for sign, off_idx in ((1, 26), (-1, 27)):
            for _ in range(20):
                total = int(np.sum(out[i][out[i] * sign > 0] * sign))
                if total == 15:
                    break
                if total < 15:
                    if abs(out[i][off_idx]) < 8:
                        out[i][off_idx] += sign
                    else:
                        break
                else:
                    cands = [j for j in range(N_STRIPS) if out[i][j] * sign > 0]
                    j = min(cands, key=lambda j: conf[i][j])
                    out[i][j] -= sign
    return out



def totals_dp_counts(probs):
    """Batched totals-constrained DP over all 28 strips.

    Maximizes summed log probability subject to each side totaling
    exactly 15, with bar/tray strips restricted to their own sign.
    probs (N, 28, 17) -> counts (N, 28). Same constraint structure as
    the real-frame harness DP, extended to the tray strips because
    synthetic boards render the tray.
    """
    n = len(probs)
    logp = np.log(np.maximum(probs, 1e-12)).astype(np.float64)
    NEG = -1e18
    dp = np.full((n, 16, 16), NEG)
    dp[:, 0, 0] = 0.0
    choices = []
    for sidx in range(N_STRIPS):
        if sidx in (24, 26):
            counts = list(range(0, 9))
        elif sidx in (25, 27):
            counts = list(range(-8, 1))
        else:
            counts = list(range(-8, 9))
        cand = np.full((len(counts), n, 16, 16), NEG)
        for ci, c in enumerate(counts):
            dpos = c if c > 0 else 0
            dneg = -c if c < 0 else 0
            cand[ci, :, dpos:, dneg:] = (
                dp[:, :16 - dpos, :16 - dneg]
                + logp[:, sidx, c + LABEL_OFFSET][:, None, None])
        best = cand.argmax(axis=0)
        dp = cand.max(axis=0)
        choices.append((counts, best.astype(np.int8)))
    out = np.zeros((n, N_STRIPS), dtype=int)
    pos = np.full(n, 15)
    neg = np.full(n, 15)
    rows = np.arange(n)
    for sidx in range(N_STRIPS - 1, -1, -1):
        counts, best = choices[sidx]
        c = np.array(counts, dtype=int)[best[rows, pos, neg]]
        out[:, sidx] = c
        pos = pos - np.where(c > 0, c, 0)
        neg = neg - np.where(c < 0, -c, 0)
    return out


def evaluate_probs(probs, labels):
    """Metric definitions identical to v1 evaluate()."""
    pred = probs.argmax(axis=2) - LABEL_OFFSET
    # Decline / wrong-confident use temperature-scaled confidence
    # (T = 1.46, iteration 3 LOSO fit), matching inference_v4.py.
    conf = apply_temperature(
        probs.reshape(-1, N_CLASSES)).reshape(
        len(probs), N_STRIPS, N_CLASSES).max(axis=2)
    entropy = -(probs * np.log(probs + 1e-9)).sum(axis=2)
    wrong = pred != labels
    exact = ~wrong.any(axis=1)
    completed = totals_completion(pred, probs)
    exact_completed = ~(completed != labels).any(axis=1)
    dp_pred = totals_dp_counts(probs)
    exact_dp = ~(dp_pred != labels).any(axis=1)
    light_total = np.where(pred > 0, pred, 0).sum(axis=1)
    dark_total = np.where(pred < 0, -pred, 0).sum(axis=1)
    totals_ok = (light_total == 15) & (dark_total == 15)
    confident = (conf.mean(axis=1) >= 0.90) & (conf.min(axis=1) >= 0.75)
    wrong_confident = totals_ok & confident & ~exact
    result = {
        "boards": int(len(labels)),
        "exact_rate": float(exact.mean()),
        "exact_rate_totals_completed": float(exact_completed.mean()),
        "exact_rate_totals_dp": float(exact_dp.mean()),
        "per_point_accuracy_totals_dp": float(
            (dp_pred[:, :24] == labels[:, :24]).mean()),
        "mean_corrections_totals_dp": float(
            (dp_pred != labels).sum(axis=1).mean()),
        "per_strip_accuracy": float((~wrong).mean()),
        "per_point_accuracy": float((~wrong[:, :24]).mean()),
        "bar_accuracy": float((~wrong[:, 24:26]).mean()),
        "borne_off_accuracy": float((~wrong[:, 26:]).mean()),
        "mean_corrections_strips": float(wrong.sum(axis=1).mean()),
        "mean_abs_count_error": float(np.abs(pred - labels).mean()),
        "totals_ok_rate": float(totals_ok.mean()),
        "wrong_confident_rate": float(wrong_confident.mean()),
        "wrong_confident_count": int(wrong_confident.sum()),
        "mean_entropy": float(entropy.mean()),
    }
    for thr in (0.5, 0.6, 0.8):
        accepted = conf.min(axis=1) >= thr
        result[f"decline_rate_minconf_{thr}"] = float(1 - accepted.mean())
        result[f"exact_among_accepted_minconf_{thr}"] = (
            float(exact[accepted].mean()) if accepted.any() else None)
    return result


def evaluate(model, feats, labels):
    return evaluate_probs(predict_boards(model, feats), labels)


class V1MLP:
    """Loads the v1 model.npz for a same-test-set comparison and as a
    check that regenerated held-out sets match the v1 run."""

    def __init__(self, path):
        with np.load(path) as z:
            self.w1, self.b1 = z["w1"], z["b1"]
            self.w2, self.b2 = z["w2"], z["b2"]

    def probs(self, x_uint8):
        x = x_uint8.astype(np.float32) / 127.5 - 1.0
        h = np.maximum(x @ self.w1 + self.b1, 0)
        logits = h @ self.w2 + self.b2
        logits -= logits.max(axis=1, keepdims=True)
        e = np.exp(logits)
        return e / e.sum(axis=1, keepdims=True)


COLOR_SLICES = [("color", "clean"), ("color_tilt", "tilt")]
GEOMETRY_SLICES = [("big", "clean"), ("big_tilt", "tilt")]
EXTRA_SLICES = COLOR_SLICES + GEOMETRY_SLICES
# New v3 realism slices: clean slice parameters, forced-strong feature.
REALISM_SLICES = ["materials", "parallax", "overlay", "corner",
                  "realism", "heldout"]
LEGACY_SLICES = ["legacy_clean", "legacy_tilt"]


class LoadedCNN:
    """Weights from an npz evaluated through the shared generic forward
    pass. Used for the v2 model on the v3 test sets."""

    def __init__(self, path):
        with np.load(path) as z:
            self.p = {k: z[k].astype(np.float32) for k in PARAM_KEYS}

    def probs(self, x_uint8):
        out = np.empty((len(x_uint8), N_CLASSES), dtype=np.float32)
        for s in range(0, len(x_uint8), 1024):
            out[s:s + 1024] = cnn_forward(self.p, x_uint8[s:s + 1024])
        return out



# Phase A mix: (slice_name, style_mode, fraction). Legacy rows use
# style_mode None (v2-like rendering, realism off) to recover the
# legacy clean slice. Phase B is the overlay/corner-heavy hard mix.
PHASE_A_MIX = (("train", "train", 0.50), ("clean", "registration", 0.15),
               ("clean", "overlay", 0.10), ("clean", "corner", 0.075),
               ("clean", "realism", 0.075), ("clean", None, 0.05),
               ("tilt", None, 0.05))
PHASE_B_MIX = (("clean", "overlay", 0.25), ("clean", "corner", 0.20),
               ("clean", "registration", 0.20), ("clean", "realism", 0.10),
               ("tilt", "train", 0.10), ("hand", "train", 0.05),
               ("overlap", "train", 0.05), ("clean", None, 0.03),
               ("tilt", None, 0.02))


def gen_mix(total, mix, seed0, themes, variants, workers, label):
    """Render a mix of slice/style parts totaling about `total` boards."""
    parts, counts = [], {}
    for k, (slice_name, style_mode, frac) in enumerate(mix):
        n = max(1, int(round(total * frac)))
        key = f"{slice_name}/{style_mode or 'legacy'}"
        counts[key] = counts.get(key, 0) + n
        print(f"Generating {n} {label} boards ({key})...", flush=True)
        feats, labels, _, _ = make_dataset(
            n, seed=seed0 + 71 * k, themes=themes, slice_name=slice_name,
            variants=variants, style_mode=style_mode, workers=workers)
        parts.append((feats, labels))
    feats = np.concatenate([f for f, _ in parts])
    labels = np.concatenate([l for _, l in parts])
    return feats, labels, counts


def class_weights_for(labels):
    flat = labels[::2].reshape(-1).astype(np.int64) + LABEL_OFFSET
    freq = np.bincount(flat, minlength=N_CLASSES).astype(np.float64)
    weights = 1.0 / np.sqrt(np.maximum(freq, 1))
    weights = (weights / weights.mean()).astype(np.float32)
    return np.clip(weights, 0.3, 5.0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--outdir", default=os.path.dirname(os.path.abspath(__file__)))
    ap.add_argument("--boards", type=int, default=2800,
                    help="phase A fresh boards (x2 variants)")
    ap.add_argument("--epochs", type=int, default=2)
    ap.add_argument("--hard-boards", type=int, default=1100,
                    help="phase B hard boards (x2 variants, plus replay)")
    ap.add_argument("--hard-epochs", type=int, default=2)
    ap.add_argument("--test-boards", type=int, default=60)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--init", default=os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..",
        "sim-prototype-v4", "model_v4.npz"),
        help="warm-start weights (v4 by default); empty string for fresh")
    ap.add_argument("--lr", type=float, default=0.0022)
    ap.add_argument("--hard-lr", type=float, default=0.0011)
    args = ap.parse_args()
    os.makedirs(args.outdir, exist_ok=True)
    rng = np.random.default_rng(5150)
    wall0 = time.time()
    n_train = 300 if args.quick else args.boards
    n_test = 30 if args.quick else args.test_boards
    n_hard = 180 if args.quick else args.hard_boards
    epochs = 1 if args.quick else args.epochs
    hard_epochs = 1 if args.quick else args.hard_epochs
    workers = args.workers
    train_themes = mixed_train_themes()
    color_themes = (make_augmented_themes(TEST_THEMES, 40, seed=424242)
                    + make_saturated_themes(40, seed=515151))
    # Held-out synthetic sanity slices from the v5 renderer (symmetric
    # geometry plus registration randomization). Seeds are fresh and
    # disjoint from training seeds. Synthetic only.
    slice_defs = [
        ("clean", "clean", "test", TEST_THEMES),
        ("tilt", "tilt", "test", TEST_THEMES),
        ("dim", "dim", "test", TEST_THEMES),
        ("overlap", "overlap", "test", TEST_THEMES),
        ("hand", "hand", "test", TEST_THEMES),
        ("overlay", "clean", "overlay", color_themes),
        ("corner", "clean", "corner", color_themes),
        ("realism", "clean", "realism", color_themes),
        ("heldout", "clean", "heldout",
         make_saturated_themes(60, seed=606060)),
        ("real_theme", "clean", "test", REAL_BOARD_THEMES),
        ("registration", "clean", "registration", TEST_THEMES),
        ("legacy_clean", "clean", None, TEST_THEMES),
    ]
    all_sets = {}
    for k, (name, slice_name, style_mode, themes) in enumerate(slice_defs):
        feats, labels, _, _ = make_dataset(
            n_test, seed=91000 + 137 * k, themes=themes,
            slice_name=slice_name, style_mode=style_mode, workers=workers)
        all_sets[name] = (feats, labels)
        print(f"held-out synthetic {name} ready", flush=True)
    model = CNN(rng)
    init_note = "fresh random init"
    if args.init:
        with np.load(args.init) as z:
            for k in PARAM_KEYS:
                model.p[k] = z[k].astype(np.float32).copy()
        init_note = f"warm start from {args.init}"
    print(init_note, flush=True)
    metrics = {"synthetic_only": True, "quick": args.quick,
               "init": init_note, "temperature": TEMPERATURE,
               "geometry": "symmetric centers 38+22i and 188+22i, bar 168, "
                           "field 24..312, tray 326",
               "phase_a_boards": n_train, "phase_a_epochs": epochs,
               "phase_a_lr": args.lr, "phase_b_boards": n_hard,
               "phase_b_epochs": hard_epochs, "phase_b_lr": args.hard_lr,
               "variants_per_board": 2, "variant_kinds": ["id", "reg_mix"],
               "n_test_per_slice": n_test, "workers": workers,
               "v4_weights_on_v5_features_diagnostic": {},
               "after_phase_a": {}, "after_phase_b": {}}
    if args.init and os.path.exists(args.init):
        # Diagnostic only: v4 weights read v5-extracted features. The
        # geometry mismatch is the point; this is not a fair v4 score.
        base_model = LoadedCNN(args.init)
        for name, (feats, labels) in all_sets.items():
            metrics["v4_weights_on_v5_features_diagnostic"][name] = \
                evaluate(base_model, feats, labels)
        del base_model
        print("v4 weights diagnostic on v5 synthetic sets done", flush=True)
    t0 = time.time()
    train_feats, train_labels, mix_counts = gen_mix(
        n_train, PHASE_A_MIX, seed0=101000, themes=train_themes,
        variants=("id", "reg_mix"), workers=workers, label="phase A")
    metrics["phase_a_mix_counts"] = mix_counts
    metrics["phase_a_render_seconds"] = time.time() - t0
    weights = class_weights_for(train_labels)
    metrics["class_weights"] = [float(v) for v in weights]
    print(f"Phase A training ({epochs} epochs on {len(train_labels)} "
          "board variants)...", flush=True)
    t0 = time.time()
    model.train_epochs(train_feats, train_labels, epochs, rng,
                       lr0=args.lr, class_weights=weights)
    metrics["phase_a_train_seconds"] = time.time() - t0
    print(f"  phase A trained in {metrics['phase_a_train_seconds']:.1f}s",
          flush=True)
    for name, (feats, labels) in all_sets.items():
        metrics["after_phase_a"][name] = evaluate(model, feats, labels)
    np.savez_compressed(os.path.join(args.outdir, "model_v5_phaseA.npz"),
                        **{k: model.p[k] for k in PARAM_KEYS})
    with open(os.path.join(args.outdir, "metrics-v5-partial.json"), "w") as f:
        json.dump(metrics, f, indent=2)
    t0 = time.time()
    hard_feats, hard_labels, hard_counts = gen_mix(
        n_hard, PHASE_B_MIX, seed0=111000, themes=train_themes,
        variants=("id", "reg_mix"), workers=workers, label="phase B")
    metrics["phase_b_mix_counts"] = hard_counts
    metrics["phase_b_render_seconds"] = time.time() - t0
    replay_n = min(600, len(train_labels))
    replay_idx = rng.choice(len(train_labels), size=replay_n, replace=False)
    mix_feats = np.concatenate([hard_feats, train_feats[replay_idx]])
    mix_labels = np.concatenate([hard_labels, train_labels[replay_idx]])
    del hard_feats, hard_labels, train_feats, train_labels
    print(f"Phase B hard-mining retrain ({hard_epochs} epochs on "
          f"{len(mix_labels)} board variants incl {replay_n} replay)...",
          flush=True)
    t0 = time.time()
    model.train_epochs(mix_feats, mix_labels, hard_epochs, rng,
                       lr0=args.hard_lr, class_weights=weights)
    metrics["phase_b_train_seconds"] = time.time() - t0
    del mix_feats, mix_labels
    for name, (feats, labels) in all_sets.items():
        metrics["after_phase_b"][name] = evaluate(model, feats, labels)
    model_path = os.path.join(args.outdir, "model_v5.npz")
    np.savez_compressed(model_path, **{k: model.p[k] for k in PARAM_KEYS})
    metrics["model_params"] = int(sum(v.size for v in model.p.values()))
    metrics["model_file_bytes"] = os.path.getsize(model_path)
    import inference_v5 as inf
    sample_rng = np.random.default_rng(7)
    sample_arr, _ = render_board(
        sample_rng, REAL_BOARD_THEMES, "clean",
        style=sample_style(sample_rng, "test"))
    direct = apply_temperature(model.probs(extract_features(sample_arr)))
    via_module = inf.predict_probs(
        sample_arr, params=inf.load_params(model_path))
    metrics["inference_module_max_prob_diff"] = float(
        np.abs(direct - via_module).max())
    reps = 100
    t0 = time.time()
    for _ in range(reps):
        feats = extract_features(sample_arr)
        _ = model.probs(feats)
    metrics["inference_ms_per_board"] = 1000 * (time.time() - t0) / reps
    metrics["wall_seconds_total"] = time.time() - wall0
    with open(os.path.join(args.outdir, "metrics-v5.json"), "w") as f:
        json.dump(metrics, f, indent=2)
    write_results(args.outdir, metrics)
    for phase in ("v4_weights_on_v5_features_diagnostic", "after_phase_a",
                  "after_phase_b"):
        if metrics[phase]:
            names = list(all_sets)
            print(phase, "all-slice exact",
                  round(overall(metrics, phase, names), 4),
                  "totals-DP exact",
                  round(overall(metrics, phase, names,
                                "exact_rate_totals_dp"), 4),
                  "clean exact",
                  round(metrics[phase]["clean"]["exact_rate"], 4),
                  "registration exact",
                  round(metrics[phase]["registration"]["exact_rate"], 4),
                  flush=True)
    print(f"wall {metrics['wall_seconds_total']:.1f}s", flush=True)

def fmt(x):
    return "n/a" if x is None else f"{100 * x:.1f}%"


def overall(m, phase, names, key="exact_rate"):
    num = sum(m[phase][s][key] * m[phase][s]["boards"] for s in names)
    den = sum(m[phase][s]["boards"] for s in names)
    return num / den


def slice_table(L, m, phase, names, v2=True):
    L.append("| Slice | Exact v4 | Exact v3 same set | Totals-DP exact v4 | "
             "Totals-DP exact v3 | Per-point v4 | Per-point v3 | "
             "Mean corrections v4 | Wrong-confident v4 | Decline at 0.6 v4 |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    for s in names:
        r = m[phase][s]
        v3r = m["v3_model_same_sets"].get(s, {}) if v2 else {}
        L.append(
            f"| {s} | {fmt(r['exact_rate'])} | {fmt(v3r.get('exact_rate'))} | "
            f"{fmt(r['exact_rate_totals_dp'])} | "
            f"{fmt(v3r.get('exact_rate_totals_dp'))} | "
            f"{fmt(r['per_point_accuracy'])} | "
            f"{fmt(v3r.get('per_point_accuracy'))} | "
            f"{r['mean_corrections_strips']:.2f} | "
            f"{fmt(r['wrong_confident_rate'])} ({r['wrong_confident_count']}) | "
            f"{fmt(r['decline_rate_minconf_0.6'])} |")
    L.append("")



def write_results(outdir, m):
    """Synthetic-only summary. Final RESULTS-v5.md is written by
    eval_v5.py and combines real-frame metrics with these slices."""
    L = []
    L.append("# Board vision v5 synthetic sanity slices")
    L.append("")
    L.append("Synthetic only, held-out boards from the v5 renderer")
    L.append("(symmetric geometry plus registration randomization),")
    L.append("fresh seeds disjoint from training. None of this is")
    L.append("real-photo or real-frame accuracy. The v4-weights column")
    L.append("is a diagnostic: v4 weights reading v5-extracted features")
    L.append("with mismatched geometry, not a fair v4 score.")
    L.append("")
    L.append(f"- Init: {m['init']}. Parameters {m['model_params']}.")
    L.append(f"- Phase A: {m['phase_a_boards']} boards x2 variants "
             f"(id + reg_mix), {m['phase_a_epochs']} epochs, "
             f"lr {m['phase_a_lr']}. Mix {m['phase_a_mix_counts']}.")
    L.append(f"- Phase B: {m['phase_b_boards']} boards x2 variants plus "
             f"replay, {m['phase_b_epochs']} epochs, "
             f"lr {m['phase_b_lr']}. Mix {m['phase_b_mix_counts']}.")
    L.append(f"- Wall {m['wall_seconds_total']:.0f}s. Inference "
             f"{m['inference_ms_per_board']:.2f} ms/board. Standalone "
             "inference max prob diff "
             f"{m['inference_module_max_prob_diff']:.2e}.")
    L.append("")
    for phase, title in (
            ("v4_weights_on_v5_features_diagnostic",
             "v4 weights on v5 features (diagnostic)"),
            ("after_phase_a", "v5 after phase A"),
            ("after_phase_b", "v5 after phase B (final)")):
        if not m.get(phase):
            continue
        L.append(f"## {title}")
        L.append("")
        L.append("| Slice | Boards | Exact | Totals-DP exact | Per-point | "
                 "Mean corrections | Wrong-confident | Decline 0.6 |")
        L.append("|---|---|---|---|---|---|---|---|")
        for name, r in m[phase].items():
            L.append(f"| {name} | {r['boards']} | {fmt(r['exact_rate'])} | "
                     f"{fmt(r['exact_rate_totals_dp'])} | "
                     f"{fmt(r['per_point_accuracy'])} | "
                     f"{r['mean_corrections_strips']:.2f} | "
                     f"{fmt(r['wrong_confident_rate'])} "
                     f"({r['wrong_confident_count']}) | "
                     f"{fmt(r['decline_rate_minconf_0.6'])} |")
        L.append("")
    L.append("Exact means all 28 strips correct. Decline and")
    L.append("wrong-confident use temperature-scaled confidence")
    L.append(f"(T = {m['temperature']} at training time; see")
    L.append("RESULTS-v5.md for the LOSO refit) with decline threshold")
    L.append("0.6 on minimum strip confidence.")
    L.append("")
    with open(os.path.join(outdir, "RESULTS-v5-synthetic.md"), "w") as f:
        f.write(chr(10).join(L) + chr(10))

if __name__ == "__main__":
    main()


# Gibraltar-like red-on-grey and London-like themes (v13, iteration 13).
# Generic color combinations only, from the iter12 weak-spot
# description (Gibraltar red-on-grey occupied 39.0 percent manual,
# London tilt 60.4 percent auto on pristine25 first eval). No
# pristine25 frame or label is copied or used; exact colors are
# drawn per theme with caller seeds, and held-out synthetic themes
# use disjoint seeds. Positive is always the lighter checker set.
# Gibraltar-like: grey field, red and grey point triangles, both
# luminance orders for the red set. London-like: generic broadcast
# colors; the tilt character comes from tilt slices plus measured
# auto-corner jitter at render time, not from the theme itself.
def make_gibraltar_themes(n, seed):
    rng = np.random.default_rng(seed)
    themes = []
    for _ in range(n):
        grey_field_v = float(rng.uniform(0.37, 0.57))
        field = _hsv_color(rng, float(rng.uniform(0.0, 0.65)),
                           float(rng.uniform(0.0, 0.10)), grey_field_v)
        if rng.random() < 0.5:
            # Light grey or cream positive, red negative.
            pos = _hsv_color(rng, float(rng.uniform(0.0, 0.14)),
                             float(rng.uniform(0.0, 0.16)),
                             float(rng.uniform(0.78, 0.96)))
            neg = _hsv_color(rng, float(rng.uniform(-0.02, 0.03)),
                             float(rng.uniform(0.55, 0.88)),
                             float(rng.uniform(0.55, 0.85)))
        else:
            # Brighter red positive, dark grey negative.
            pos = _hsv_color(rng, float(rng.uniform(-0.02, 0.03)),
                             float(rng.uniform(0.55, 0.88)),
                             float(rng.uniform(0.72, 0.95)))
            neg = _hsv_color(rng, float(rng.uniform(0.0, 0.12)),
                             float(rng.uniform(0.0, 0.14)),
                             float(rng.uniform(0.14, 0.30)))
        if luminance(pos) <= luminance(neg):
            pos, neg = neg, pos
        red_point = _hsv_color(rng, float(rng.uniform(-0.02, 0.03)),
                               float(rng.uniform(0.55, 0.85)),
                               float(rng.uniform(0.50, 0.80)))
        grey_point = _hsv_color(rng, float(rng.uniform(0.0, 0.12)),
                                float(rng.uniform(0.0, 0.12)),
                                float(rng.uniform(0.18, 0.42)))
        if rng.random() < 0.5:
            pa, pb = red_point, grey_point
        else:
            pa, pb = grey_point, red_point
        frame = _hsv_color(rng, float(rng.uniform(0.0, 0.12)),
                           float(rng.uniform(0.0, 0.12)),
                           float(rng.uniform(0.16, 0.30)))
        table = _hsv_color(rng, float(rng.uniform(0.03, 0.12)),
                           float(rng.uniform(0.05, 0.30)),
                           float(rng.uniform(0.30, 0.55)))
        themes.append((field, pa, pb, frame, pos, neg, table))
    return themes


def make_london_themes(n, seed):
    rng = np.random.default_rng(seed)
    fields = [(18, 74, 48), (22, 34, 84), (36, 38, 42), (16, 64, 72),
              (44, 30, 70)]
    point_pairs = [((242, 232, 200), (178, 40, 40)),
                   ((232, 126, 36), (240, 240, 236)),
                   ((240, 240, 236), (28, 28, 30)),
                   ((238, 204, 64), (30, 90, 60))]
    checker_pairs = [((246, 242, 232), (24, 24, 28)),
                     ((244, 244, 240), (150, 34, 38)),
                     ((246, 246, 242), (30, 52, 120)),
                     ((242, 232, 200), (36, 36, 40))]
    themes = []
    for _ in range(n):
        field = fields[int(rng.integers(0, len(fields)))]
        pa, pb = point_pairs[int(rng.integers(0, len(point_pairs)))]
        if rng.random() < 0.5:
            pa, pb = pb, pa
        pos, neg = checker_pairs[int(rng.integers(0, len(checker_pairs)))]
        # Small per-theme color jitter so train and held-out themes
        # drawn with different seeds are not identical copies.
        def jit(c):
            return tuple(int(np.clip(v + rng.integers(-14, 15), 0, 255))
                         for v in c)
        frame = jit((42, 34, 28))
        table = jit((84, 76, 66))
        themes.append((jit(field), jit(pa), jit(pb), frame,
                       jit(pos), jit(neg), table))
    return themes


# Shadow and low-contrast themes (v14, iteration 14). Generic color
# combinations only, from the coordinator weak-spot description
# (Turkish blue-black shadow, FM dark wood occupied accuracy low).
# No labeled frame or label is copied or used; exact colors are drawn
# per theme with caller seeds, held-out synthetic themes use disjoint
# seeds. Positive is always the lighter checker set. Four families in
# rotation: turkish blue-black, dark wood, low-contrast grey-brown,
# shadow red-black. The cast-shadow lighting itself comes from the
# shadow style mode in sample_style, not from the theme.
def make_shadow_themes(n, seed):
    rng = np.random.default_rng(seed)
    themes = []
    for i in range(n):
        family = i % 4
        for _ in range(400):
            if family == 0:
                # Turkish-like blue-black shadow.
                field = _hsv_color(rng, float(rng.uniform(0.58, 0.68)),
                                   float(rng.uniform(0.45, 0.85)),
                                   float(rng.uniform(0.16, 0.38)))
                pa = _hsv_color(rng, float(rng.uniform(0.58, 0.68)),
                                float(rng.uniform(0.40, 0.80)),
                                float(rng.uniform(0.10, 0.30)))
                pb = _hsv_color(rng, float(rng.uniform(0.58, 0.68)),
                                float(rng.uniform(0.25, 0.65)),
                                float(rng.uniform(0.05, 0.18)))
                pos = _hsv_color(rng, float(rng.uniform(0.57, 0.67)),
                                 float(rng.uniform(0.45, 0.90)),
                                 float(rng.uniform(0.38, 0.72)))
                neg = _hsv_color(rng, float(rng.uniform(0.55, 0.70)),
                                 float(rng.uniform(0.10, 0.60)),
                                 float(rng.uniform(0.04, 0.20)))
                frame = _hsv_color(rng, float(rng.uniform(0.58, 0.68)),
                                   float(rng.uniform(0.30, 0.70)),
                                   float(rng.uniform(0.08, 0.22)))
                table = _hsv_color(rng, float(rng.uniform(0.55, 0.68)),
                                   float(rng.uniform(0.10, 0.45)),
                                   float(rng.uniform(0.14, 0.34)))
                gap_lo, gap_hi = 18, 55
            elif family == 1:
                # FM-like dark wood.
                field = _hsv_color(rng, float(rng.uniform(0.04, 0.10)),
                                   float(rng.uniform(0.35, 0.70)),
                                   float(rng.uniform(0.20, 0.42)))
                pa = _hsv_color(rng, float(rng.uniform(0.04, 0.10)),
                                float(rng.uniform(0.30, 0.65)),
                                float(rng.uniform(0.16, 0.38)))
                pb = _hsv_color(rng, float(rng.uniform(0.03, 0.09)),
                                float(rng.uniform(0.35, 0.75)),
                                float(rng.uniform(0.10, 0.30)))
                pos = _hsv_color(rng, float(rng.uniform(0.06, 0.13)),
                                 float(rng.uniform(0.10, 0.42)),
                                 float(rng.uniform(0.55, 0.82)))
                neg = _hsv_color(rng, float(rng.uniform(0.03, 0.10)),
                                 float(rng.uniform(0.25, 0.70)),
                                 float(rng.uniform(0.06, 0.26)))
                frame = _hsv_color(rng, float(rng.uniform(0.04, 0.10)),
                                   float(rng.uniform(0.35, 0.70)),
                                   float(rng.uniform(0.10, 0.26)))
                table = _hsv_color(rng, float(rng.uniform(0.04, 0.11)),
                                   float(rng.uniform(0.15, 0.50)),
                                   float(rng.uniform(0.18, 0.40)))
                gap_lo, gap_hi = 55, 170
            elif family == 2:
                # Low-contrast grey-brown, both sets mid luminance.
                field = _hsv_color(rng, float(rng.uniform(0.03, 0.12)),
                                   float(rng.uniform(0.05, 0.35)),
                                   float(rng.uniform(0.28, 0.52)))
                pa = _hsv_color(rng, float(rng.uniform(0.03, 0.12)),
                                float(rng.uniform(0.05, 0.40)),
                                float(rng.uniform(0.22, 0.48)))
                pb = _hsv_color(rng, float(rng.uniform(0.0, 0.12)),
                                float(rng.uniform(0.0, 0.30)),
                                float(rng.uniform(0.18, 0.42)))
                pos = _hsv_color(rng, float(rng.uniform(0.0, 0.14)),
                                 float(rng.uniform(0.0, 0.38)),
                                 float(rng.uniform(0.48, 0.78)))
                neg = _hsv_color(rng, float(rng.uniform(0.0, 0.14)),
                                 float(rng.uniform(0.0, 0.42)),
                                 float(rng.uniform(0.26, 0.58)))
                frame = _hsv_color(rng, float(rng.uniform(0.03, 0.12)),
                                   float(rng.uniform(0.10, 0.45)),
                                   float(rng.uniform(0.14, 0.32)))
                table = _hsv_color(rng, float(rng.uniform(0.03, 0.12)),
                                   float(rng.uniform(0.05, 0.35)),
                                   float(rng.uniform(0.24, 0.48)))
                gap_lo, gap_hi = 15, 45
            else:
                # Shadow red-black on a dark field.
                field = _hsv_color(rng, float(rng.uniform(0.0, 0.70)),
                                   float(rng.uniform(0.15, 0.60)),
                                   float(rng.uniform(0.10, 0.32)))
                pa = _hsv_color(rng, float(rng.uniform(-0.02, 0.03)),
                                float(rng.uniform(0.40, 0.80)),
                                float(rng.uniform(0.28, 0.58)))
                pb = _hsv_color(rng, float(rng.uniform(0.0, 0.12)),
                                float(rng.uniform(0.0, 0.35)),
                                float(rng.uniform(0.06, 0.24)))
                pos = _hsv_color(rng, float(rng.uniform(-0.02, 0.03)),
                                 float(rng.uniform(0.45, 0.85)),
                                 float(rng.uniform(0.42, 0.78)))
                neg = _hsv_color(rng, float(rng.uniform(0.0, 0.12)),
                                 float(rng.uniform(0.0, 0.35)),
                                 float(rng.uniform(0.04, 0.18)))
                frame = _hsv_color(rng, float(rng.uniform(0.0, 0.12)),
                                   float(rng.uniform(0.0, 0.40)),
                                   float(rng.uniform(0.08, 0.24)))
                table = _hsv_color(rng, float(rng.uniform(0.03, 0.12)),
                                   float(rng.uniform(0.05, 0.40)),
                                   float(rng.uniform(0.16, 0.38)))
                gap_lo, gap_hi = 30, 110
            gap = luminance(pos) - luminance(neg)
            if gap_lo <= gap <= gap_hi:
                break
        if rng.random() < 0.5:
            pa, pb = pb, pa
        themes.append((field, pa, pb, frame, pos, neg, table))
    return themes


# Hard17 themes (v17, iteration 17). Generic jittered palettes matched
# qualitatively to pristine32 failure modes (dark fields, saturated
# points, red versus black, cream versus red, close-luminance
# hue-separated dark pair). No labeled frame or label copied, no
# pristine label used. Positive is always the higher-luminance set by
# construction. No tan-field black-versus-red glossy family: that
# source is sign-ambiguous and excluded from sign-sensitive training.
def make_hard17_themes(n, seed):
    rng = np.random.default_rng(seed)
    themes = []
    for i in range(n):
        family = i % 5
        for _ in range(400):
            if family == 0:
                # Charcoal field, red/white points, black versus maroon.
                field = _hsv_color(rng, float(rng.uniform(0.0, 0.7)),
                                   float(rng.uniform(0.02, 0.18)),
                                   float(rng.uniform(0.10, 0.24)))
                pa = _hsv_color(rng, float(rng.uniform(-0.02, 0.03)),
                                float(rng.uniform(0.55, 0.90)),
                                float(rng.uniform(0.45, 0.80)))
                pb = _hsv_color(rng, float(rng.uniform(0.0, 0.14)),
                                float(rng.uniform(0.0, 0.12)),
                                float(rng.uniform(0.85, 1.0)))
                pos = _hsv_color(rng, float(rng.uniform(0.0, 0.7)),
                                 float(rng.uniform(0.0, 0.20)),
                                 float(rng.uniform(0.16, 0.34)))
                neg = _hsv_color(rng, float(rng.uniform(-0.02, 0.04)),
                                 float(rng.uniform(0.45, 0.85)),
                                 float(rng.uniform(0.16, 0.36)))
                gap_lo, gap_hi = 3, 18
            elif family == 1:
                # Cream field, blue/tan points, red positive versus black.
                field = _hsv_color(rng, float(rng.uniform(0.08, 0.14)),
                                   float(rng.uniform(0.12, 0.32)),
                                   float(rng.uniform(0.82, 0.96)))
                pa = _hsv_color(rng, float(rng.uniform(0.55, 0.66)),
                                float(rng.uniform(0.45, 0.85)),
                                float(rng.uniform(0.35, 0.75)))
                pb = _hsv_color(rng, float(rng.uniform(0.06, 0.12)),
                                float(rng.uniform(0.30, 0.60)),
                                float(rng.uniform(0.50, 0.82)))
                pos = _hsv_color(rng, float(rng.uniform(-0.02, 0.03)),
                                 float(rng.uniform(0.55, 0.92)),
                                 float(rng.uniform(0.45, 0.85)))
                neg = _hsv_color(rng, float(rng.uniform(0.0, 0.12)),
                                 float(rng.uniform(0.0, 0.30)),
                                 float(rng.uniform(0.05, 0.22)))
                gap_lo, gap_hi = 25, 110
            elif family == 2:
                # Dark field, red/teal points, cream versus red.
                field = _hsv_color(rng, float(rng.uniform(0.0, 0.7)),
                                   float(rng.uniform(0.05, 0.35)),
                                   float(rng.uniform(0.08, 0.26)))
                pa = _hsv_color(rng, float(rng.uniform(-0.02, 0.03)),
                                float(rng.uniform(0.50, 0.88)),
                                float(rng.uniform(0.40, 0.78)))
                pb = _hsv_color(rng, float(rng.uniform(0.45, 0.55)),
                                float(rng.uniform(0.45, 0.85)),
                                float(rng.uniform(0.30, 0.65)))
                pos = _hsv_color(rng, float(rng.uniform(0.08, 0.14)),
                                 float(rng.uniform(0.10, 0.35)),
                                 float(rng.uniform(0.85, 1.0)))
                neg = _hsv_color(rng, float(rng.uniform(-0.02, 0.03)),
                                 float(rng.uniform(0.55, 0.90)),
                                 float(rng.uniform(0.35, 0.75)))
                gap_lo, gap_hi = 70, 190
            elif family == 3:
                if rng.random() < 0.5:
                    # Black field, green/yellow points, white versus red.
                    field = _hsv_color(rng, float(rng.uniform(0.0, 0.7)),
                                       float(rng.uniform(0.0, 0.20)),
                                       float(rng.uniform(0.05, 0.18)))
                    pa = _hsv_color(rng, float(rng.uniform(0.28, 0.42)),
                                    float(rng.uniform(0.45, 0.85)),
                                    float(rng.uniform(0.35, 0.75)))
                    pb = _hsv_color(rng, float(rng.uniform(0.11, 0.16)),
                                    float(rng.uniform(0.55, 0.92)),
                                    float(rng.uniform(0.65, 0.98)))
                    pos = _hsv_color(rng, float(rng.uniform(0.0, 0.14)),
                                     float(rng.uniform(0.0, 0.12)),
                                     float(rng.uniform(0.88, 1.0)))
                else:
                    # Light field, red/black points, cream versus red.
                    field = _hsv_color(rng, float(rng.uniform(0.06, 0.14)),
                                       float(rng.uniform(0.08, 0.28)),
                                       float(rng.uniform(0.80, 0.96)))
                    pa = _hsv_color(rng, float(rng.uniform(-0.02, 0.03)),
                                    float(rng.uniform(0.50, 0.88)),
                                    float(rng.uniform(0.40, 0.78)))
                    pb = _hsv_color(rng, float(rng.uniform(0.0, 0.12)),
                                    float(rng.uniform(0.0, 0.30)),
                                    float(rng.uniform(0.06, 0.24)))
                    pos = _hsv_color(rng, float(rng.uniform(0.08, 0.14)),
                                     float(rng.uniform(0.12, 0.38)),
                                     float(rng.uniform(0.84, 0.99)))
                neg = _hsv_color(rng, float(rng.uniform(-0.02, 0.03)),
                                 float(rng.uniform(0.55, 0.92)),
                                 float(rng.uniform(0.38, 0.80)))
                gap_lo, gap_hi = 70, 200
            else:
                # Cream field, red/black points, white versus red.
                field = _hsv_color(rng, float(rng.uniform(0.08, 0.14)),
                                   float(rng.uniform(0.10, 0.30)),
                                   float(rng.uniform(0.84, 0.97)))
                pa = _hsv_color(rng, float(rng.uniform(-0.02, 0.03)),
                                float(rng.uniform(0.50, 0.88)),
                                float(rng.uniform(0.38, 0.75)))
                pb = _hsv_color(rng, float(rng.uniform(0.0, 0.12)),
                                float(rng.uniform(0.0, 0.30)),
                                float(rng.uniform(0.06, 0.24)))
                pos = _hsv_color(rng, float(rng.uniform(0.0, 0.14)),
                                 float(rng.uniform(0.0, 0.14)),
                                 float(rng.uniform(0.88, 1.0)))
                neg = _hsv_color(rng, float(rng.uniform(-0.02, 0.03)),
                                 float(rng.uniform(0.55, 0.92)),
                                 float(rng.uniform(0.35, 0.78)))
                gap_lo, gap_hi = 70, 200
            gap = luminance(pos) - luminance(neg)
            if gap_lo <= gap <= gap_hi:
                break
        if rng.random() < 0.5:
            pa, pb = pb, pa
        frame = _hsv_color(rng, float(rng.uniform(0.0, 0.12)),
                           float(rng.uniform(0.0, 0.45)),
                           float(rng.uniform(0.10, 0.34)))
        table = _hsv_color(rng, float(rng.random()),
                           float(rng.uniform(0.05, 0.40)),
                           float(rng.uniform(0.24, 0.52)))
        themes.append((field, pa, pb, frame, pos, neg, table))
    return themes


# Hard18 themes (v18, iteration 18 track 1). Generic jittered
# palettes matched qualitatively to iter17 pristine32 diagnosis
# failure modes: negative or dark occupied 13.7 percent versus
# positive 38.0 percent, occupied-to-empty dominant, sign flips
# with hue-only separation, low stacks vanish. No labeled frame
# or label copied, no pristine label used. Positive is always the
# higher-luminance set by construction. No tan-field
# black-versus-red glossy family: that source is sign-ambiguous
# and excluded from sign-sensitive training.
def make_hard18_themes(n, seed):
    rng = np.random.default_rng(seed)
    themes = []
    for i in range(n):
        family = i % 5
        for _ in range(400):
            if family == 0:
                # Dark saturated field and points, cream positive
                # versus near-black negative low contrast on points.
                hue = float(rng.uniform(0.0, 0.75))
                field = _hsv_color(rng, hue, float(rng.uniform(0.35, 0.80)),
                                   float(rng.uniform(0.10, 0.30)))
                pa = _hsv_color(rng, hue, float(rng.uniform(0.30, 0.75)),
                                float(rng.uniform(0.08, 0.26)))
                pb = _hsv_color(rng, float(rng.uniform(0.0, 0.14)),
                                float(rng.uniform(0.0, 0.30)),
                                float(rng.uniform(0.10, 0.30)))
                pos = _hsv_color(rng, float(rng.uniform(0.06, 0.14)),
                                 float(rng.uniform(0.08, 0.35)),
                                 float(rng.uniform(0.80, 0.98)))
                neg = _hsv_color(rng, hue, float(rng.uniform(0.0, 0.55)),
                                 float(rng.uniform(0.03, 0.16)))
                gap_lo, gap_hi = 90, 230
            elif family == 1:
                # Cream field, white positive versus red negative on
                # red and black points; negative vanishes on points.
                field = _hsv_color(rng, float(rng.uniform(0.08, 0.14)),
                                   float(rng.uniform(0.10, 0.32)),
                                   float(rng.uniform(0.82, 0.97)))
                pa = _hsv_color(rng, float(rng.uniform(-0.02, 0.03)),
                                float(rng.uniform(0.50, 0.90)),
                                float(rng.uniform(0.35, 0.72)))
                pb = _hsv_color(rng, float(rng.uniform(0.0, 0.12)),
                                float(rng.uniform(0.0, 0.30)),
                                float(rng.uniform(0.05, 0.22)))
                pos = _hsv_color(rng, float(rng.uniform(0.0, 0.14)),
                                 float(rng.uniform(0.0, 0.14)),
                                 float(rng.uniform(0.88, 1.0)))
                neg = _hsv_color(rng, float(rng.uniform(-0.02, 0.03)),
                                 float(rng.uniform(0.55, 0.92)),
                                 float(rng.uniform(0.32, 0.68)))
                gap_lo, gap_hi = 70, 200
            elif family == 2:
                # Charcoal field, red and white points, black versus
                # maroon close-luminance hue-only pair.
                field = _hsv_color(rng, float(rng.uniform(0.0, 0.7)),
                                   float(rng.uniform(0.02, 0.18)),
                                   float(rng.uniform(0.10, 0.24)))
                pa = _hsv_color(rng, float(rng.uniform(-0.02, 0.03)),
                                float(rng.uniform(0.55, 0.90)),
                                float(rng.uniform(0.45, 0.80)))
                pb = _hsv_color(rng, float(rng.uniform(0.0, 0.14)),
                                float(rng.uniform(0.0, 0.12)),
                                float(rng.uniform(0.85, 1.0)))
                pos = _hsv_color(rng, float(rng.uniform(0.0, 0.7)),
                                 float(rng.uniform(0.0, 0.20)),
                                 float(rng.uniform(0.16, 0.34)))
                neg = _hsv_color(rng, float(rng.uniform(-0.02, 0.04)),
                                 float(rng.uniform(0.45, 0.85)),
                                 float(rng.uniform(0.16, 0.36)))
                gap_lo, gap_hi = 3, 18
            elif family == 3:
                # Cream-on-cream field and points, cream positive
                # close to the field versus brown-red negative.
                field = _hsv_color(rng, float(rng.uniform(0.08, 0.14)),
                                   float(rng.uniform(0.14, 0.38)),
                                   float(rng.uniform(0.78, 0.95)))
                pa = _hsv_color(rng, float(rng.uniform(0.06, 0.13)),
                                float(rng.uniform(0.20, 0.50)),
                                float(rng.uniform(0.62, 0.88)))
                pb = _hsv_color(rng, float(rng.uniform(0.08, 0.15)),
                                float(rng.uniform(0.08, 0.30)),
                                float(rng.uniform(0.84, 0.98)))
                pos = _hsv_color(rng, float(rng.uniform(0.08, 0.14)),
                                 float(rng.uniform(0.10, 0.38)),
                                 float(rng.uniform(0.84, 1.0)))
                neg = _hsv_color(rng, float(rng.uniform(0.0, 0.07)),
                                 float(rng.uniform(0.45, 0.85)),
                                 float(rng.uniform(0.28, 0.60)))
                gap_lo, gap_hi = 55, 190
            else:
                # Dark blue-green field and points, pale positive
                # versus very dark saturated negative near the field.
                hue = float(rng.uniform(0.42, 0.68))
                field = _hsv_color(rng, hue, float(rng.uniform(0.40, 0.85)),
                                   float(rng.uniform(0.10, 0.32)))
                pa = _hsv_color(rng, hue, float(rng.uniform(0.35, 0.80)),
                                float(rng.uniform(0.08, 0.28)))
                pb = _hsv_color(rng, float(rng.uniform(0.0, 0.14)),
                                float(rng.uniform(0.0, 0.25)),
                                float(rng.uniform(0.12, 0.34)))
                pos = _hsv_color(rng, float(rng.uniform(0.35, 0.65)),
                                 float(rng.uniform(0.05, 0.40)),
                                 float(rng.uniform(0.72, 0.97)))
                neg = _hsv_color(rng, hue, float(rng.uniform(0.35, 0.85)),
                                 float(rng.uniform(0.04, 0.20)))
                gap_lo, gap_hi = 80, 220
            gap = luminance(pos) - luminance(neg)
            if gap_lo <= gap <= gap_hi:
                break
        if rng.random() < 0.5:
            pa, pb = pb, pa
        frame = _hsv_color(rng, float(rng.uniform(0.0, 0.12)),
                           float(rng.uniform(0.0, 0.45)),
                           float(rng.uniform(0.10, 0.34)))
        table = _hsv_color(rng, float(rng.random()),
                           float(rng.uniform(0.05, 0.40)),
                           float(rng.uniform(0.24, 0.52)))
        themes.append((field, pa, pb, frame, pos, neg, table))
    return themes


# ---------------------------------------------------------------------------
# Iter21 midlum_positive_dark_pair family (see
# PREREGISTRATION-iter21-train.md). Generic jittered palettes from
# the iter20 diagnosis spec; no labeled frame, source, or label
# copied. Positive is always the higher-luminance set. Also the
# hue_close_lum and low_contrast_low_stacks palette makers copied
# in simplified form from the iter18 renderer families (mild style
# here), whose hard-chunk share the midlum family replaces.
# Synthetic only, not real-photo accuracy. No em dashes.
# ---------------------------------------------------------------------------

def _color_at_lum(hue, sat, lum_target):
    """HSV color at a target Rec. 601 luminance (bisection)."""
    lo, hi = 0.0, 1.0
    for _ in range(28):
        mid = 0.5 * (lo + hi)
        r, g, b = colorsys.hsv_to_rgb(hue % 1.0, sat, mid)
        if 255.0 * (0.299 * r + 0.587 * g + 0.114 * b) < lum_target:
            lo = mid
        else:
            hi = mid
    r, g, b = colorsys.hsv_to_rgb(hue % 1.0, sat, 0.5 * (lo + hi))
    return (int(round(255 * r)), int(round(255 * g)),
            int(round(255 * b)))


def _lum_color21(rng, hue_range, sat_range, lum_range):
    return _color_at_lum(float(rng.uniform(*hue_range)),
                         float(rng.uniform(*sat_range)),
                         float(rng.uniform(*lum_range)))


def _frame_table21(rng):
    frame = _lum_color21(rng, (0.03, 0.12), (0.05, 0.45), (18, 55))
    table = _lum_color21(rng, (0.03, 0.14), (0.05, 0.40), (30, 85))
    return frame, table


def _match_color(rng, color, max_dist=25.0):
    """Point color matching a checker set within RGB distance."""
    for _ in range(200):
        cand = tuple(int(np.clip(c + rng.integers(-12, 13), 0, 255))
                     for c in color)
        dist = math.sqrt(sum((a - b) ** 2
                             for a, b in zip(cand, color)))
        if dist <= max_dist:
            return cand
    return tuple(color)


def _contrast_point(rng):
    kind = rng.random()
    if kind < 0.35:
        return _lum_color21(rng, (-0.02, 0.03), (0.50, 0.88),
                            (70, 150))
    if kind < 0.65:
        return _lum_color21(rng, (0.06, 0.14), (0.08, 0.35),
                            (190, 240))
    if kind < 0.85:
        return _lum_color21(rng, (0.0, 0.14), (0.0, 0.12),
                            (215, 250))
    return _lum_color21(rng, (0.55, 0.67), (0.45, 0.85), (60, 140))


LAST_MIDLUM_META = []


def make_midlum_positive_dark_pair_themes(n, seed):
    """Mid-luminance positive versus dark negative themes.

    70 percent main variant (positive Y 75 to 140, mass 85 to
    125, hues blue/blue-gray/slate/gray/red/green; negative
    black/charcoal/dark brown Y 15 to 60; gap 35 to 90) and
    30 percent white/cream positive versus saturated dark red
    negative subvariant. Fields white/cream majority plus navy,
    grey, wood minorities. Points 50 percent both match the
    checker sets within RGB distance 25, 25 percent one matches,
    25 percent neither. Metadata for the last call is kept in
    LAST_MIDLUM_META for the sampler histogram and subvariant
    reporting.
    """
    rng = np.random.default_rng(seed)
    themes, meta = [], []
    cats = (("blue", 0.25, (0.58, 0.68), (0.15, 0.55)),
            ("blue_gray", 0.20, (0.55, 0.65), (0.15, 0.35)),
            ("slate", 0.15, (0.55, 0.65), (0.15, 0.35)),
            ("gray", 0.15, (0.0, 0.7), (0.00, 0.08)),
            ("red", 0.15, (-0.02, 0.03), (0.35, 0.85)),
            ("green", 0.10, (0.28, 0.42), (0.20, 0.60)))
    for _ in range(n):
        subvariant = bool(rng.random() < 0.30)
        if subvariant:
            pos = _lum_color21(rng, (0.06, 0.14), (0.00, 0.14),
                               (190, 250))
            neg = _lum_color21(rng, (-0.02, 0.04), (0.55, 0.92),
                               (25, 60))
            cat = "white_vs_dark_red"
        else:
            r, acc, chosen = rng.random(), 0.0, cats[-1]
            for c in cats:
                acc += c[1]
                if r < acc:
                    chosen = c
                    break
            cat = chosen[0]
            u = rng.random()
            if u < 0.70:
                pos_y = float(rng.uniform(85, 125))
            elif u < 0.85:
                pos_y = float(rng.uniform(75, 85))
            else:
                pos_y = float(rng.uniform(125, 140))
            pos = _color_at_lum(float(rng.uniform(*chosen[2])),
                                float(rng.uniform(*chosen[3])), pos_y)
            neg_lo = max(15.0, luminance(pos) - 90.0)
            neg_hi = min(60.0, luminance(pos) - 35.0)
            neg = _lum_color21(rng, (0.0, 0.12), (0.0, 0.45),
                               (neg_lo, neg_hi))
        fr = rng.random()
        if fr < 0.60:
            field = _lum_color21(rng, (0.03, 0.14), (0.0, 0.18),
                                 (225, 252))
            field_kind = "white_cream"
        elif fr < 0.75:
            field = _lum_color21(rng, (0.58, 0.68), (0.40, 0.80),
                                 (25, 70))
            field_kind = "navy"
        elif fr < 0.90:
            field = _lum_color21(rng, (0.0, 0.7), (0.0, 0.10),
                                 (90, 170))
            field_kind = "grey"
        else:
            field = _lum_color21(rng, (0.05, 0.12), (0.30, 0.60),
                                 (90, 160))
            field_kind = "wood"
        pr = rng.random()
        if pr < 0.50:
            pa = _match_color(rng, pos)
            pb = _match_color(rng, neg)
            point_match = "both"
        elif pr < 0.75:
            if rng.random() < 0.5:
                pa = _match_color(rng, pos)
                pb = _contrast_point(rng)
            else:
                pa = _contrast_point(rng)
                pb = _match_color(rng, neg)
            point_match = "one"
        else:
            if rng.random() < 0.5:
                pa = _lum_color21(rng, (-0.02, 0.03), (0.50, 0.88),
                                  (70, 150))
                pb = _lum_color21(rng, (0.06, 0.14), (0.08, 0.35),
                                  (190, 240))
            else:
                pa = _lum_color21(rng, (0.0, 0.14), (0.0, 0.12),
                                  (215, 250))
                pb = _lum_color21(rng, (0.55, 0.67), (0.45, 0.85),
                                  (60, 140))
            point_match = "neither"
        if rng.random() < 0.5:
            pa, pb = pb, pa
        frame, table = _frame_table21(rng)
        themes.append((field, pa, pb, frame, pos, neg, table))
        meta.append({
            "category": cat, "subvariant": subvariant,
            "field": field_kind, "point_match": point_match,
            "positive_y": float(luminance(pos)),
            "negative_y": float(luminance(neg)),
            "gap": float(luminance(pos) - luminance(neg)),
        })
    LAST_MIDLUM_META.clear()
    LAST_MIDLUM_META.extend(meta)
    return themes


def make_hue_close_lum_themes21(n, seed):
    """Close-luminance hue-separated dark pairs, gap 2 to 16."""
    rng = np.random.default_rng(seed)
    themes = []
    for _ in range(n):
        field = _lum_color21(rng, (0.0, 0.7), (0.02, 0.18), (25, 60))
        pa = _lum_color21(rng, (-0.02, 0.03), (0.55, 0.90), (90, 170))
        pb = _lum_color21(rng, (0.06, 0.14), (0.08, 0.35), (190, 240))
        base_y = float(rng.uniform(35, 80))
        gap = float(rng.uniform(2, 16))
        if rng.random() < 0.6:
            pos = _lum_color21(rng, (0.0, 0.7), (0.0, 0.20),
                               (base_y + gap, base_y + gap + 1))
            neg = _lum_color21(rng, (-0.02, 0.04), (0.45, 0.85),
                               (base_y, base_y + 1))
        else:
            pos = _lum_color21(rng, (-0.02, 0.04), (0.45, 0.85),
                               (base_y + gap, base_y + gap + 1))
            neg = _lum_color21(rng, (0.0, 0.7), (0.0, 0.20),
                               (base_y, base_y + 1))
        if rng.random() < 0.5:
            pa, pb = pb, pa
        frame, table = _frame_table21(rng)
        themes.append((field, pa, pb, frame, pos, neg, table))
    return themes


def make_low_contrast_themes21(n, seed):
    """Muted mid-luminance palette, both sets close to field."""
    rng = np.random.default_rng(seed)
    themes = []
    for _ in range(n):
        hue = float(rng.uniform(0.0, 0.7))
        field = _lum_color21(rng, (hue, hue + 0.05), (0.10, 0.35),
                             (110, 175))
        pa = _lum_color21(rng, (hue, hue + 0.08), (0.15, 0.45),
                          (85, 150))
        pb = _lum_color21(rng, (hue + 0.05, hue + 0.13),
                          (0.10, 0.40), (130, 200))
        pos = _lum_color21(rng, (hue, hue + 0.1), (0.05, 0.35),
                           (145, 200))
        neg = _lum_color21(rng, (hue, hue + 0.1), (0.10, 0.45),
                           (70, 125))
        if luminance(pos) <= luminance(neg):
            pos, neg = neg, pos
        if rng.random() < 0.5:
            pa, pb = pb, pa
        frame, table = _frame_table21(rng)
        themes.append((field, pa, pb, frame, pos, neg, table))
    return themes
