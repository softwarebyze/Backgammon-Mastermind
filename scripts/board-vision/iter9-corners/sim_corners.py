#!/usr/bin/env python3
"""Simulation renderer for handheld case-board corner detection, iter9.

Draws a backgammon case board in board-plane coordinates (field,
point triangles, hinge or bar band, rails, slot trays at the short
ends or a side tray, checker stacks, dice), warps it by a camera
homography onto a table scene with clutter, clocks, scorecards,
overlay panels, hands, and photometric degradation. Field corners
are known exactly from the homography. Canonical corner order is
board-intrinsic TL TR BR BL as drawn; portrait end-on scenes rotate
the board so the canonical TL lands at image bottom-left, matching
the iter8 labeling convention. No real frame is copied; colors and
geometry are randomized broadly so the detector must learn board
structure, not a specific board. No em dashes.
"""
import io
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

FIELD_W, FIELD_H = 1000.0, 800.0


def _hsv(rng, h=None, s=None, v=None):
    h = rng.uniform(0, 360) if h is None else h
    s = rng.uniform(0.15, 0.9) if s is None else s
    v = rng.uniform(0.15, 0.95) if v is None else v
    c = v * s
    x = c * (1 - abs((h / 60) % 2 - 1))
    m = v - c
    rgb = [(c, x, 0), (x, c, 0), (0, c, x), (0, x, c), (x, 0, c), (c, 0, x)][int(h // 60) % 6]
    return tuple(int(255 * (t + m)) for t in rgb)


def _shade(color, f):
    return tuple(max(0, min(255, int(c * f))) for c in color)


def _mix(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


def sample_theme(rng):
    style = rng.random()
    if style < 0.35:  # dark field, two lighter point colors
        field = _hsv(rng, s=rng.uniform(0.2, 0.85), v=rng.uniform(0.08, 0.4))
        pa = _hsv(rng, s=rng.uniform(0.3, 0.95), v=rng.uniform(0.45, 0.95))
        pb = _hsv(rng, s=rng.uniform(0.0, 0.5), v=rng.uniform(0.5, 0.98))
    elif style < 0.6:  # mid field, one light one dark point
        field = _hsv(rng, s=rng.uniform(0.1, 0.6), v=rng.uniform(0.35, 0.7))
        pa = _hsv(rng, s=rng.uniform(0.0, 0.4), v=rng.uniform(0.75, 1.0))
        pb = _hsv(rng, s=rng.uniform(0.2, 0.9), v=rng.uniform(0.05, 0.35))
    elif style < 0.8:  # wood field
        field = _hsv(rng, h=rng.uniform(15, 45), s=rng.uniform(0.3, 0.7),
                     v=rng.uniform(0.25, 0.65))
        pa = _hsv(rng, h=rng.uniform(0, 60), s=rng.uniform(0.0, 0.25),
                  v=rng.uniform(0.75, 0.98))
        pb = _hsv(rng, h=rng.uniform(0, 60), s=rng.uniform(0.4, 0.9),
                  v=rng.uniform(0.08, 0.4))
    else:  # saturated broadcast-like
        field = _hsv(rng, s=rng.uniform(0.4, 0.9), v=rng.uniform(0.3, 0.75))
        pa = _hsv(rng, s=rng.uniform(0.3, 0.95), v=rng.uniform(0.4, 0.95))
        pb = _hsv(rng, s=rng.uniform(0.0, 0.3), v=rng.uniform(0.7, 1.0))
    frame = _hsv(rng, h=rng.uniform(10, 50), s=rng.uniform(0.2, 0.8),
                 v=rng.uniform(0.08, 0.55)) if rng.random() < 0.7 else _hsv(rng, s=rng.uniform(0, 0.4), v=rng.uniform(0.05, 0.4))
    light = _hsv(rng, s=rng.uniform(0.0, 0.45), v=rng.uniform(0.7, 1.0))
    dark = _hsv(rng, s=rng.uniform(0.0, 0.9), v=rng.uniform(0.03, 0.45))
    if rng.random() < 0.25:  # colored checker set
        light = _hsv(rng, s=rng.uniform(0.5, 0.95), v=rng.uniform(0.5, 0.95))
    table = _hsv(rng, h=rng.uniform(15, 55), s=rng.uniform(0.15, 0.65),
                 v=rng.uniform(0.25, 0.85)) if rng.random() < 0.75 else _hsv(rng, s=rng.uniform(0, 0.35), v=rng.uniform(0.2, 0.8))
    return dict(field=field, pa=pa, pb=pb, frame=frame, light=light,
                dark=dark, table=table)


def draw_board_plane(rng, theme, mode):
    """Return (RGBA plane image, field corners in plane px, plane origin).

    Plane coordinates: field rect (0,0)-(FIELD_W,FIELD_H). The image
    has a margin so case, trays, and rails are included.
    """
    rail = rng.uniform(22, 62)
    tray_w = rng.uniform(55, 150) if mode != "broadcast" else rng.uniform(0, 40)
    tray_near = rng.random() < 0.85
    tray_far = rng.random() < 0.55
    side_tray = mode == "broadcast" and rng.random() < 0.8
    side_tray_w = rng.uniform(70, 130) if side_tray else 0.0
    # Plane extent in field coordinates.
    x0 = -rail - (tray_w if tray_far else 0) - 8
    x1 = FIELD_W + rail + (tray_w if tray_near else 0) + side_tray_w + 8
    y0, y1 = -rail - 8, FIELD_H + rail + 8
    scale = 0.5  # plane px per field unit
    W = int((x1 - x0) * scale)
    H = int((y1 - y0) * scale)
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")

    def P(x, y):
        return ((x - x0) * scale, (y - y0) * scale)

    def rect(xa, ya, xb, yb, **kw):
        d.rectangle([P(xa, ya), P(xb, yb)], **kw)

    frame, field = theme["frame"], theme["field"]
    # Case body: outer rect from tray to tray, with bevel lines.
    case_x0 = -rail - (tray_w if tray_far else 0)
    case_x1 = FIELD_W + rail + (tray_w if tray_near else 0) + side_tray_w
    rect(case_x0, -rail, case_x1, FIELD_H + rail, fill=frame + (255,))
    for f in (1.35, 0.65, 1.15):
        inset = rng.uniform(2, 10)
        rect(case_x0 + inset, -rail + inset, case_x1 - inset,
             FIELD_H + rail - inset, outline=_shade(frame, f) + (200,),
             width=max(1, int(2 * scale * 2)))
    # Wood grain on case.
    for _ in range(18):
        yy = rng.uniform(-rail, FIELD_H + rail)
        d.line([P(case_x0, yy), P(case_x1, yy + rng.uniform(-14, 14))],
               fill=_shade(frame, rng.uniform(0.8, 1.2)) + (70,), width=1)
    # Slot trays at short ends: recessed panel with slot dividers.
    for txa, txb, present in ((-rail - tray_w, -rail, tray_far),
                              (FIELD_W + rail, FIELD_W + rail + tray_w, tray_near)):
        if not present or tray_w <= 30:
            continue
        rect(txa + 6, -rail + 8, txb - 6, FIELD_H + rail - 8,
             fill=_shade(frame, rng.uniform(0.55, 0.9)) + (255,))
        nslots = int(rng.integers(4, 7))
        for i in range(1, nslots):
            yy = -rail + 8 + (FIELD_H + 2 * rail - 16) * i / nslots
            d.line([P(txa + 8, yy), P(txb - 8, yy)],
                   fill=_shade(frame, 1.3) + (255,), width=max(1, int(3 * scale)))
        # Tray divider rail between tray and field.
        rect(txb - 7 if txa < 0 else txa, -rail, txb if txa < 0 else txa + 7,
             FIELD_H + rail, fill=_shade(frame, 1.2) + (255,))
    # Side tray panel (broadcast style).
    if side_tray:
        rect(FIELD_W + rail, -rail + 6, FIELD_W + rail + side_tray_w,
             FIELD_H + rail - 6, fill=_shade(field, 0.9) + (255,),
             outline=_shade(frame, 0.7) + (255,), width=2)
        d.line([P(FIELD_W + rail, FIELD_H / 2),
                P(FIELD_W + rail + side_tray_w, FIELD_H / 2)],
               fill=_shade(frame, 0.7) + (255,), width=2)
    # Field.
    rect(0, 0, FIELD_W, FIELD_H, fill=field + (255,))
    # Field texture: subtle grain or felt noise.
    for _ in range(22):
        yy = rng.uniform(0, FIELD_H)
        d.line([P(0, yy), P(FIELD_W, yy + rng.uniform(-20, 20))],
               fill=_shade(field, rng.uniform(0.9, 1.1)) + (46,), width=1)
    # Hinge / bar band at center.
    bar_w = rng.uniform(26, 78)
    bar_color = _mix(frame, field, rng.uniform(0, 0.4))
    rect(FIELD_W / 2 - bar_w / 2, 0, FIELD_W / 2 + bar_w / 2, FIELD_H,
         fill=bar_color + (255,))
    d.line([P(FIELD_W / 2 - bar_w / 2, 0), P(FIELD_W / 2 - bar_w / 2, FIELD_H)],
           fill=_shade(bar_color, 0.6) + (255,), width=2)
    d.line([P(FIELD_W / 2 + bar_w / 2, 0), P(FIELD_W / 2 + bar_w / 2, FIELD_H)],
           fill=_shade(bar_color, 1.3) + (255,), width=2)
    for hy in (FIELD_H * rng.uniform(0.12, 0.3), FIELD_H * rng.uniform(0.7, 0.88)):
        cx, cy = P(FIELD_W / 2, hy)
        r = bar_w * scale * rng.uniform(0.28, 0.45)
        d.rectangle([cx - r, cy - r * 0.7, cx + r, cy + r * 0.7],
                    fill=_hsv(rng, h=45, s=0.55, v=rng.uniform(0.5, 0.9)) + (255,))
    # Point triangles.
    a_frac = rng.uniform(0.033, 0.06)
    pitch_frac = rng.uniform(0.066, 0.082)
    centers = ([a_frac + pitch_frac * i for i in range(6)]
               + [1 - a_frac - pitch_frac * (5 - i) for i in range(6)])
    tri_len = rng.uniform(0.30, 0.47) * FIELD_H
    half_base = pitch_frac * FIELD_W * rng.uniform(0.42, 0.5)
    for i, c in enumerate(centers):
        cx = c * FIELD_W
        col_top = theme["pa"] if i % 2 == 0 else theme["pb"]
        col_bot = theme["pb"] if i % 2 == 0 else theme["pa"]
        d.polygon([P(cx - half_base, 0), P(cx + half_base, 0), P(cx, tri_len)],
                  fill=col_top + (255,))
        d.polygon([P(cx - half_base, FIELD_H), P(cx + half_base, FIELD_H),
                   P(cx, FIELD_H - tri_len)], fill=col_bot + (255,))
    # Checkers: random stacks.
    diam = pitch_frac * FIELD_W * rng.uniform(0.85, 1.0)

    def checker(cx, cy, color, dd=None):
        dd = diam if dd is None else dd
        px, py = P(cx, cy)
        r = dd * scale / 2
        d.ellipse([px - r, py - r * 0.94, px + r, py + r * 0.94],
                  fill=_shade(color, 0.72) + (255,))
        d.ellipse([px - r * 0.92, py - r * 0.88, px + r * 0.92, py + r * 0.8],
                  fill=color + (255,))
        d.ellipse([px - r * 0.55, py - r * 0.52, px + r * 0.55, py + r * 0.42],
                  outline=_shade(color, rng.uniform(0.7, 1.25)) + (220,),
                  width=max(1, int(r * 0.14)))

    def stack(cx, base_y, direction, count, color):
        spacing = diam * rng.uniform(0.78, 1.02)
        for k in range(count):
            cy = base_y + direction * (diam / 2 + k * spacing)
            checker(cx + rng.normal(0, diam * 0.03), cy, color)

    # Random position: distribute checkers over points, bar, trays.
    for side, color in ((1, theme["light"]), (-1, theme["dark"])):
        remaining = 15
        order = list(range(24))
        rng.shuffle(order)
        for idx in order:
            if remaining <= 0:
                break
            if rng.random() < 0.45:
                continue
            count = int(min(remaining, rng.integers(1, 6)))
            remaining -= count
            col = idx % 12
            cx = centers[col] * FIELD_W
            if idx < 12:
                stack(cx, 0, 1, count, color)
            else:
                stack(cx, FIELD_H, -1, count, color)
        if remaining > 0 and rng.random() < 0.7:
            stack(FIELD_W / 2 + rng.normal(0, 8), FIELD_H * rng.uniform(0.3, 0.7),
                  side, min(remaining, int(rng.integers(1, 4))), color)
    # Dice on field.
    for _ in range(int(rng.integers(0, 4))):
        cx, cy = rng.uniform(80, FIELD_W - 80), rng.uniform(120, FIELD_H - 120)
        s = rng.uniform(26, 44)
        col = _hsv(rng, s=rng.uniform(0, 0.9), v=rng.uniform(0.5, 1.0))
        px, py = P(cx, cy)
        d.rounded_rectangle([px - s * scale / 2, py - s * scale / 2,
                             px + s * scale / 2, py + s * scale / 2],
                            radius=4, fill=col + (255,))
        for _ in range(int(rng.integers(1, 7))):
            dx, dy = rng.uniform(-0.28, 0.28) * s * scale, rng.uniform(-0.28, 0.28) * s * scale
            d.ellipse([px + dx - 2.5, py + dy - 2.5, px + dx + 2.5, py + dy + 2.5],
                      fill=(20, 20, 20, 255))
    corners_plane = [P(0, 0), P(FIELD_W, 0), P(FIELD_W, FIELD_H), P(0, FIELD_H)]
    return img, corners_plane


def perspective_coeffs(dst, src):
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        b.append(v)
    return np.linalg.solve(np.array(A, float), np.array(b, float))


def _rotate_quad(quad, cx, cy, deg):
    t = math.radians(deg)
    out = []
    for x, y in quad:
        dx, dy = x - cx, y - cy
        out.append((cx + dx * math.cos(t) - dy * math.sin(t),
                    cy + dx * math.sin(t) + dy * math.cos(t)))
    return out


def target_quad(rng, mode, W, H):
    """Field quad in image px, canonical TL TR BR BL order."""
    if mode == "portrait_endon":
        # Board long axis vertical, near short edge at bottom.
        # Canonical TL bottom-left, TR top-left, BR top-right, BL bottom-right.
        near_w = rng.uniform(0.68, 0.99) * W
        far_w = near_w * rng.uniform(0.78, 0.97)
        cx = W / 2 + rng.normal(0, 0.03 * W)
        # Physical aspect: long axis projected length is near width
        # times board long/short ratio 1.25 times foreshortening.
        field_h = near_w * 1.25 * rng.uniform(0.52, 0.88)
        top = rng.uniform(0.06, max(0.08, 0.92 - field_h / H)) * H
        bot = top + field_h
        skew = rng.normal(0, 0.012 * W)
        quad = [(cx - near_w / 2, bot), (cx - far_w / 2 + skew, top),
                (cx + far_w / 2 + skew, top + rng.normal(0, 0.008 * H)),
                (cx + near_w / 2, bot + rng.normal(0, 0.008 * H))]
        if rng.random() < 0.12:  # near edge at top (phone flipped)
            quad = [(W - x, H - y) for x, y in quad]
    elif mode == "landscape_sideon":
        near_w = rng.uniform(0.62, 0.98) * W
        far_w = near_w * rng.uniform(0.82, 0.99)
        cx = W / 2 + rng.normal(0, 0.03 * W)
        field_h = near_w * 0.8 * rng.uniform(0.62, 1.0)
        top = rng.uniform(0.03, max(0.05, 0.97 - field_h / H)) * H
        bot = top + field_h
        skew = rng.normal(0, 0.02 * W)
        quad = [(cx - far_w / 2 + skew, top), (cx + far_w / 2 + skew, top),
                (cx + near_w / 2, bot), (cx - near_w / 2, bot)]
        if rng.random() < 0.10:
            quad = [(W - x, H - y) for x, y in quad]
    elif mode == "broadcast":
        w = rng.uniform(0.40, 0.70) * W
        h = min(0.96 * H, w * 0.8 * rng.uniform(0.85, 1.05))
        cx = W * rng.uniform(0.36, 0.62)
        cy = H / 2 + rng.normal(0, 0.03 * H)
        tilt = rng.uniform(0, 0.05)
        quad = [(cx - w / 2 * (1 - tilt), cy - h / 2),
                (cx + w / 2 * (1 - tilt), cy - h / 2),
                (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
    else:  # overhead landscape, board fills frame
        w = rng.uniform(0.72, 0.98) * W
        h = min(0.98 * H, w * 0.8 * rng.uniform(0.82, 1.0))
        cx, cy = W / 2 + rng.normal(0, 0.02 * W), H / 2 + rng.normal(0, 0.02 * H)
        quad = [(cx - w / 2, cy - h / 2), (cx + w / 2, cy - h / 2),
                (cx + w / 2, cy + h / 2), (cx - w / 2, cy + h / 2)]
    quad = _rotate_quad(quad, W / 2, H / 2, rng.normal(0, 2.2 if mode != "broadcast" else 0.7))
    return [(float(x), float(y)) for x, y in quad]


MODES = ("portrait_endon", "landscape_sideon", "broadcast", "overhead")
MODE_P = (0.42, 0.28, 0.20, 0.10)


def render_scene(rng, mode=None):
    """Return (RGB uint8 array, corners_px list, mode, (W,H))."""
    if mode is None:
        mode = MODES[int(rng.choice(len(MODES), p=MODE_P))]
    if mode == "portrait_endon":
        W, H = 384, int(rng.uniform(640, 760))
    elif mode == "broadcast":
        W, H = 704, 396
    elif mode == "landscape_sideon":
        W, H = 704, int(rng.choice([396, 448, 512]))
    else:
        W, H = 704, int(rng.choice([448, 512]))
    theme = sample_theme(rng)
    plane, corners_plane = draw_board_plane(rng, theme, mode)
    quad = target_quad(rng, mode, W, H)
    # Room and table scene: horizontal bands (wall, table, floor),
    # tile grid, chairs, people silhouettes, and clutter. Phone
    # photos show a room around the board, not a flat table, and a
    # flat-background renderer taught the detector to expand the
    # quad to the image edges on real scenes.
    table = theme["table"]
    img = Image.new("RGB", (W, H), table)
    d = ImageDraw.Draw(img, "RGBA")
    if mode != "broadcast" and rng.random() < 0.85:
        wall = _hsv(rng, s=rng.uniform(0.02, 0.4), v=rng.uniform(0.3, 0.9))
        floor = _hsv(rng, h=rng.uniform(15, 55), s=rng.uniform(0.05, 0.5),
                     v=rng.uniform(0.25, 0.85))
        wall_h = rng.uniform(0.05, 0.35) * H
        floor_y = rng.uniform(0.68, 0.95) * H
        d.rectangle([0, 0, W, wall_h], fill=wall + (255,))
        d.rectangle([0, floor_y, W, H], fill=floor + (255,))
        # Wall panels / windows / shelves.
        for _ in range(int(rng.integers(1, 5))):
            x, y = rng.uniform(0, W * 0.85), rng.uniform(0, max(wall_h - 30, 1))
            w, h = rng.uniform(50, 220), rng.uniform(25, max(wall_h, 40))
            d.rectangle([x, y, x + w, y + h],
                        fill=_hsv(rng, s=rng.uniform(0, 0.6),
                                  v=rng.uniform(0.15, 0.95)) + (255,),
                        outline=_shade(wall, 0.6) + (255,), width=2)
        # Floor tiles.
        tile = rng.uniform(55, 130)
        for x in np.arange(-tile, W + tile, tile):
            d.line([(x, floor_y), (x + (H - floor_y) * rng.uniform(-0.4, 0.4), H)],
                   fill=_shade(floor, 0.65) + (160,), width=2)
        for y in np.arange(floor_y, H, tile * 0.55):
            d.line([(0, y), (W, y)], fill=_shade(floor, 0.7) + (140,), width=2)
        # Chairs: seat rectangle with legs, near top or sides.
        for _ in range(int(rng.integers(0, 4))):
            x = rng.uniform(-40, W - 60)
            y = rng.uniform(0, H * 0.45)
            w, h = rng.uniform(70, 170), rng.uniform(50, 130)
            col = _hsv(rng, s=rng.uniform(0.05, 0.7), v=rng.uniform(0.1, 0.7))
            d.rectangle([x, y, x + w, y + h], fill=col + (255,))
            for lx in (x + 6, x + w - 12):
                d.line([(lx, y + h), (lx + rng.uniform(-14, 14), y + h + rng.uniform(50, 140))],
                       fill=_shade(col, 0.6) + (255,), width=5)
        # People silhouettes at the far side.
        for _ in range(int(rng.integers(0, 3))):
            cx = rng.uniform(0, W)
            cy = rng.uniform(0, H * 0.22)
            r = rng.uniform(22, 48)
            skin = _hsv(rng, h=rng.uniform(15, 35), s=rng.uniform(0.2, 0.5),
                        v=rng.uniform(0.45, 0.9))
            cloth = _hsv(rng, s=rng.uniform(0.05, 0.8), v=rng.uniform(0.08, 0.75))
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=skin + (255,))
            d.rectangle([cx - r * 1.7, cy + r * 0.8, cx + r * 1.7, cy + r * 4.2],
                        fill=cloth + (255,))
        # Table edge line across the scene.
        if rng.random() < 0.6:
            ey = rng.uniform(0.55, 0.92) * H
            d.line([(0, ey), (W, ey + rng.normal(0, 12))],
                   fill=_shade(table, 0.55) + (220,), width=int(rng.integers(2, 6)))
    for _ in range(40):  # table grain / texture
        y = rng.uniform(0, H)
        d.line([(0, y), (W, y + rng.uniform(-30, 30))],
               fill=_shade(table, rng.uniform(0.8, 1.2)) + (70,), width=int(rng.integers(1, 4)))
    for _ in range(int(rng.integers(1, 7))):  # background clutter
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        w, h = rng.uniform(30, 240), rng.uniform(20, 170)
        if rng.random() < 0.25:
            d.ellipse([x, y, x + w * 0.5, y + h * 0.5],
                      fill=_hsv(rng, s=rng.uniform(0, 0.8), v=rng.uniform(0.15, 0.95)) + (255,))
        else:
            d.rectangle([x, y, x + w, y + h],
                        fill=_hsv(rng, s=rng.uniform(0, 0.7), v=rng.uniform(0.15, 0.95)) + (255,))
    # Warp board plane onto scene.
    coeffs = perspective_coeffs(quad, corners_plane)
    warped = plane.transform((W, H), Image.PERSPECTIVE, coeffs,
                             resample=Image.BILINEAR)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    alpha = warped.split()[3].point(lambda a: int(a * 0.45))
    shadow.paste((0, 0, 0), (int(rng.uniform(4, 18)), int(rng.uniform(6, 22))), alpha)
    img.paste(shadow, (0, 0), shadow)
    img.paste(warped, (0, 0), warped)
    d = ImageDraw.Draw(img, "RGBA")
    # Clock / scorecard / phone near board.
    for _ in range(int(rng.integers(0, 3))):
        x, y = rng.uniform(0, W * 0.85), rng.choice([rng.uniform(0, H * 0.18),
                                                     rng.uniform(H * 0.72, H * 0.95)])
        w, h = rng.uniform(70, 190), rng.uniform(35, 90)
        col = _hsv(rng, s=rng.uniform(0.3, 0.95), v=rng.uniform(0.4, 0.95))
        d.rounded_rectangle([x, y, x + w, y + h], radius=8, fill=col + (255,))
        d.rectangle([x + w * 0.12, y + h * 0.25, x + w * 0.88, y + h * 0.6],
                    fill=(235, 240, 245, 255))
        for i in range(5):
            d.rectangle([x + w * (0.16 + i * 0.14), y + h * 0.34,
                         x + w * (0.24 + i * 0.14), y + h * 0.52],
                        fill=(30, 30, 40, 255))
    # Broadcast overlay panels with fake text.
    if mode == "broadcast":
        for _ in range(int(rng.integers(1, 4))):
            side = rng.random()
            if side < 0.4:
                x, y, w, h = 0, rng.uniform(0, H * 0.7), rng.uniform(90, 230), rng.uniform(60, 220)
            elif side < 0.8:
                w = rng.uniform(90, 230)
                x, y, h = W - w, rng.uniform(0, H * 0.7), rng.uniform(60, 220)
            else:
                x, y, w, h = rng.uniform(0, W * 0.6), H - rng.uniform(40, 90), rng.uniform(200, 500), rng.uniform(40, 90)
            col = _hsv(rng, s=rng.uniform(0.2, 0.9), v=rng.uniform(0.1, 0.6))
            d.rectangle([x, y, x + w, y + h], fill=col + (242,))
            for r in range(int(h // 16)):
                tw = rng.uniform(0.3, 0.9) * w
                d.rectangle([x + 8, y + 8 + r * 16, x + 8 + tw, y + 15 + r * 16],
                            fill=(240, 240, 240, 220))
    # Social overlay icon and handle text bar.
    if rng.random() < 0.45:
        x, y = rng.uniform(W * 0.55, W * 0.88), rng.uniform(H * 0.25, H * 0.6)
        s = rng.uniform(26, 44)
        d.rounded_rectangle([x, y, x + s, y + s], radius=s * 0.28,
                            outline=(255, 255, 255, 235), width=3)
        d.ellipse([x + s * 0.28, y + s * 0.28, x + s * 0.72, y + s * 0.72],
                  outline=(255, 255, 255, 235), width=3)
        d.rectangle([x - rng.uniform(90, 170), y + s + 6, x + s, y + s + 15],
                    fill=(255, 255, 255, 200))
    # Hand or arm occluder from an edge.
    if rng.random() < 0.38:
        skin = _hsv(rng, h=rng.uniform(15, 35), s=rng.uniform(0.25, 0.55),
                   v=rng.uniform(0.45, 0.9))
        edge = int(rng.integers(0, 4))
        cx = [rng.uniform(0, W), rng.uniform(0, W), 0, W][edge]
        cy = [0, H, rng.uniform(0, H), rng.uniform(0, H)][edge]
        length, width = rng.uniform(160, 420), rng.uniform(45, 95)
        ang = math.atan2(H / 2 - cy + rng.normal(0, 90), W / 2 - cx + rng.normal(0, 90))
        ex, ey = cx + length * math.cos(ang), cy + length * math.sin(ang)
        d.line([(cx, cy), (ex, ey)], fill=skin + (255,), width=int(width))
        d.ellipse([ex - width * 0.55, ey - width * 0.45, ex + width * 0.55, ey + width * 0.45],
                  fill=skin + (255,))
        for i in range(4):
            fa = ang + rng.uniform(-0.5, 0.5)
            fl = rng.uniform(35, 75)
            d.line([(ex, ey), (ex + fl * math.cos(fa), ey + fl * math.sin(fa))],
                   fill=skin + (255,), width=int(width * 0.32))
    # Photometric degradation.
    arr = np.asarray(img).astype(np.float32)
    bright = rng.uniform(0.72, 1.22)
    gx, gy = rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25)
    xs = (np.arange(W, dtype=np.float32) / W - 0.5) * gx
    ys = (np.arange(H, dtype=np.float32) / H - 0.5) * gy
    arr *= (bright * (1 + ys[:, None] + xs[None, :]))[:, :, None]
    arr *= rng.uniform(0.9, 1.1, size=3)[None, None, :]
    if rng.random() < 0.3:  # glare
        gx0 = rng.uniform(-W * 0.2, W)
        gw = rng.uniform(60, 260)
        xx = np.arange(W, dtype=np.float32)[None, :, None]
        arr += rng.uniform(18, 70) * np.exp(-((xx - gx0) / gw) ** 2)
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr)
    if rng.random() < 0.5:
        img = img.filter(ImageFilter.GaussianBlur(radius=float(rng.uniform(0.4, 1.6))))
    arr = np.asarray(img).astype(np.float32)
    arr += rng.standard_normal(arr.shape, dtype=np.float32) * rng.uniform(0, 7)
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    if rng.random() < 0.6:
        buf = io.BytesIO()
        Image.fromarray(arr).save(buf, format="JPEG", quality=int(rng.integers(42, 88)))
        buf.seek(0)
        arr = np.asarray(Image.open(buf).convert("RGB")).copy()
    return arr, quad, mode, (W, H)


if __name__ == "__main__":
    import time
    rng = np.random.default_rng(0)
    t0 = time.time()
    ims = []
    for mode in MODES:
        for _ in range(2):
            arr, quad, m, (W, H) = render_scene(rng, mode)
            im = Image.fromarray(arr)
            d = ImageDraw.Draw(im)
            d.line(quad + [quad[0]], fill=(255, 0, 0), width=4)
            for i, (x, y) in enumerate(quad):
                d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=(255, 255, 0))
                d.text((x + 10, y), str(i), fill=(255, 0, 0))
            im.thumbnail((360, 540))
            ims.append(im)
            print(m, W, H, [(round(x), round(y)) for x, y in quad])
    print("render sec per scene", (time.time() - t0) / len(ims))
    sheet = Image.new("RGB", (360 * 4, 540 * 2), "white")
    for k, im in enumerate(ims):
        sheet.paste(im, ((k % 4) * 360, (k // 4) * 540))
    sheet.save("/tmp/sim_corners_sheet.jpg", quality=88)
    print("saved /tmp/sim_corners_sheet.jpg")
