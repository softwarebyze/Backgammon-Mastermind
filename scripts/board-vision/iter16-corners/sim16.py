#!/usr/bin/env python3
"""Iter16 simulation renderer for direct quad detection.

Own renderer, broad domain randomization. Positives: diag, portrait,
fisheye, small, club, sideon, overhead, endon, lowangle, broadcast.
Negatives (presence 0): nonboard, chess, partial, double, stretched.
Held-out split shifts diagonal and club angle bases by plus 3 deg
and fisheye strength by plus 0.08, matching the preregistration.
No real frame is copied. No em dashes.
"""
import io
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

TARGET = ("diag", "portrait", "fisheye", "small", "club")
CONTROL = ("sideon", "overhead", "endon", "lowangle", "broadcast")
HARM = ("nonboard", "chess", "partial", "cropped", "occluded",
        "rectlike", "tray", "tabletop", "broadcast_panel", "double",
        "stretched")
POSITIVE = TARGET + CONTROL


def hsv(rng, h=None, s=None, v=None):
    h = rng.uniform(0, 360) if h is None else h
    s = rng.uniform(0.15, 0.9) if s is None else s
    v = rng.uniform(0.15, 0.95) if v is None else v
    c = v * s
    x = c * (1 - abs((h / 60) % 2 - 1))
    m = v - c
    rgb = [(c, x, 0), (x, c, 0), (0, c, x), (0, x, c),
           (x, 0, c), (c, 0, x)][int(h // 60) % 6]
    return tuple(int(255 * (t + m)) for t in rgb)


def shade(col, f):
    return tuple(max(0, min(255, int(c * f))) for c in col)


def theme(rng):
    style = rng.random()
    if style < 0.30:
        # Wood street or club board: brown field, cream and dark points.
        field = hsv(rng, h=rng.uniform(18, 42), s=rng.uniform(0.35, 0.75),
                    v=rng.uniform(0.22, 0.62))
        pa = hsv(rng, h=rng.uniform(25, 55), s=rng.uniform(0.05, 0.35),
                 v=rng.uniform(0.72, 0.98))
        pb = hsv(rng, h=rng.uniform(8, 35), s=rng.uniform(0.45, 0.9),
                 v=rng.uniform(0.08, 0.38))
    elif style < 0.55:
        field = hsv(rng, s=rng.uniform(0.2, 0.85), v=rng.uniform(0.08, 0.4))
        pa = hsv(rng, s=rng.uniform(0.3, 0.95), v=rng.uniform(0.45, 0.95))
        pb = hsv(rng, s=rng.uniform(0, 0.5), v=rng.uniform(0.5, 0.98))
    elif style < 0.72:
        field = hsv(rng, s=rng.uniform(0.1, 0.6), v=rng.uniform(0.35, 0.7))
        pa = hsv(rng, s=rng.uniform(0, 0.4), v=rng.uniform(0.75, 1.0))
        pb = hsv(rng, s=rng.uniform(0.2, 0.9), v=rng.uniform(0.05, 0.35))
    elif style < 0.88:
        field = hsv(rng, h=rng.uniform(15, 45), s=rng.uniform(0.3, 0.7),
                    v=rng.uniform(0.25, 0.65))
        pa = hsv(rng, h=rng.uniform(0, 60), s=rng.uniform(0, 0.25),
                 v=rng.uniform(0.75, 0.98))
        pb = hsv(rng, h=rng.uniform(0, 60), s=rng.uniform(0.4, 0.9),
                 v=rng.uniform(0.08, 0.4))
    else:
        field = hsv(rng, s=rng.uniform(0.4, 0.9), v=rng.uniform(0.3, 0.75))
        pa = hsv(rng, s=rng.uniform(0.3, 0.95), v=rng.uniform(0.4, 0.95))
        pb = hsv(rng, s=rng.uniform(0, 0.3), v=rng.uniform(0.7, 1.0))
    frame = (hsv(rng, h=rng.uniform(10, 50), s=rng.uniform(0.2, 0.8),
                 v=rng.uniform(0.08, 0.55)) if rng.random() < 0.7
             else hsv(rng, s=rng.uniform(0, 0.4), v=rng.uniform(0.05, 0.4)))
    light = hsv(rng, s=rng.uniform(0, 0.45), v=rng.uniform(0.7, 1.0))
    dark = hsv(rng, s=rng.uniform(0, 0.9), v=rng.uniform(0.03, 0.45))
    if rng.random() < 0.25:
        light = hsv(rng, s=rng.uniform(0.5, 0.95), v=rng.uniform(0.5, 0.95))
    table = (hsv(rng, h=rng.uniform(15, 55), s=rng.uniform(0.15, 0.65),
                 v=rng.uniform(0.25, 0.85)) if rng.random() < 0.75
             else hsv(rng, s=rng.uniform(0, 0.35), v=rng.uniform(0.2, 0.8)))
    return dict(field=field, pa=pa, pb=pb, frame=frame, light=light,
                dark=dark, table=table)


def board_plane(rng, th, stretch=1.0, points=6, bar=True, half=False):
    """RGBA plane, field 400x320 at offset (70, 45). Returns img, corners."""
    FW, FH = int(400 * stretch), 320
    OX, OY = 70, 45
    img = Image.new("RGBA", (FW + 140, FH + 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    rail = rng.uniform(10, 26)
    tray = rng.uniform(0, 46) if rng.random() < 0.8 else 0
    # Case body including trays at short ends.
    d.rectangle([OX - rail - tray, OY - rail, OX + FW + rail + tray,
                 OY + FH + rail], fill=th["frame"] + (255,))
    for f in (1.35, 0.65):
        inset = rng.uniform(2, 6)
        d.rectangle([OX - rail - tray + inset, OY - rail + inset,
                     OX + FW + rail + tray - inset, OY + FH + rail - inset],
                    outline=shade(th["frame"], f) + (200,), width=2)
    for txa, txb in ((OX - rail - tray, OX - rail),
                     (OX + FW + rail, OX + FW + rail + tray)):
        if tray < 14:
            continue
        d.rectangle([txa + 3, OY - rail + 4, txb - 3, OY + FH + rail - 4],
                    fill=shade(th["frame"], rng.uniform(0.55, 0.9)) + (255,))
        for i in range(1, int(rng.integers(4, 7))):
            yy = OY - rail + 4 + (FH + 2 * rail - 8) * i / 6
            d.line([txa + 4, yy, txb - 4, yy],
                   fill=shade(th["frame"], 1.3) + (255,), width=2)
    # Field.
    d.rectangle([OX, OY, OX + FW, OY + FH], fill=th["field"] + (255,))
    bar_w = rng.uniform(16, 30) if bar else 0.0
    half_w = (FW - bar_w) / 2
    pw = half_w / max(points, 1)
    tri = FH * rng.uniform(0.36, 0.46)
    point_tops = []
    for side in range(2):
        x_base = OX + side * (half_w + bar_w)
        for i in range(points):
            xa = x_base + i * pw
            col = th["pa"] if (i + side) % 2 == 0 else th["pb"]
            d.polygon([(xa + 1, OY), (xa + pw - 1, OY),
                       (xa + pw / 2, OY + tri)], fill=col + (255,))
            col2 = th["pb"] if (i + side) % 2 == 0 else th["pa"]
            d.polygon([(xa + 1, OY + FH), (xa + pw - 1, OY + FH),
                       (xa + pw / 2, OY + FH - tri)], fill=col2 + (255,))
            point_tops.append((xa + pw / 2, OY, 1))
            point_tops.append((xa + pw / 2, OY + FH, -1))
    # Wood grain and wear on the field.
    for _ in range(46):
        yy = OY + rng.uniform(0, FH)
        d.line([(OX, yy), (OX + FW, yy + rng.uniform(-7, 7))],
               fill=shade(th["field"], rng.uniform(0.72, 1.28)) + (52,),
               width=int(rng.integers(1, 3)))
    for _ in range(int(rng.integers(0, 9))):
        x, y = OX + rng.uniform(0, FW), OY + rng.uniform(0, FH)
        d.line([(x, y), (x + rng.uniform(-46, 46), y + rng.uniform(-9, 9))],
               fill=shade(th["field"], rng.uniform(0.55, 1.45)) + (90,),
               width=1)
    # Bar band.
    if bar:
        d.rectangle([OX + half_w, OY, OX + half_w + bar_w, OY + FH],
                    fill=shade(th["frame"], rng.uniform(0.8, 1.25)) + (255,))
        if rng.random() < 0.7:
            d.line([OX + half_w + bar_w / 2, OY,
                    OX + half_w + bar_w / 2, OY + FH],
                   fill=shade(th["frame"], 0.55) + (255,), width=2)
    # Checkers: random stacks on points and bar.
    r = pw * 0.46
    for (cx, cy, sgn) in point_tops:
        if rng.random() < 0.42:
            continue
        n = int(rng.choice([1, 2, 3, 4, 5], p=[0.3, 0.3, 0.2, 0.12, 0.08]))
        col = th["light"] if rng.random() < 0.5 else th["dark"]
        for j in range(n):
            yy = cy + sgn * (r + 1 + j * r * rng.uniform(1.55, 1.95))
            d.ellipse([cx - r, yy - r, cx + r, yy + r],
                      fill=col + (255,), outline=shade(col, 0.55) + (255,),
                      width=2)
            d.ellipse([cx - r * 0.55, yy - r * 0.55, cx + r * 0.55,
                       yy + r * 0.55], outline=shade(col, 1.25) + (160,),
                      width=1)
    if rng.random() < 0.4:
        col = th["light"] if rng.random() < 0.5 else th["dark"]
        for j in range(int(rng.integers(1, 4))):
            cx, cy = OX + half_w + bar_w / 2, OY + FH * rng.uniform(0.2, 0.8)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (255,),
                      outline=shade(col, 0.55) + (255,), width=2)
    # Dice and cube.
    for _ in range(int(rng.integers(0, 4))):
        s = rng.uniform(14, 24)
        x, y = OX + rng.uniform(20, FW - 40), OY + rng.uniform(20, FH - 40)
        col = hsv(rng, s=rng.uniform(0, 0.7), v=rng.uniform(0.6, 1.0))
        d.rectangle([x, y, x + s, y + s],
                    fill=col + (255,), outline=shade(col, 0.5) + (255,))
        for _ in range(int(rng.integers(1, 7))):
            px, py = x + rng.uniform(3, s - 3), y + rng.uniform(3, s - 3)
            d.ellipse([px - 2, py - 2, px + 2, py + 2], fill=(20, 20, 20, 255))
    if half:
        # Only one half of the field is a board; the rest is case lid.
        d.rectangle([OX + FW / 2, OY, OX + FW, OY + FH],
                    fill=shade(th["frame"], rng.uniform(0.75, 1.1)) + (255,))
        for _ in range(22):
            yy = OY + rng.uniform(0, FH)
            d.line([(OX + FW / 2, yy), (OX + FW, yy + rng.uniform(-5, 5))],
                   fill=shade(th["frame"], rng.uniform(0.65, 1.35)) + (70,),
                   width=1)
    corners = [(OX, OY), (OX + FW, OY), (OX + FW, OY + FH), (OX, OY + FH)]
    return img, corners


def chess_plane(rng):
    S, OX, OY = 320, 45, 45
    img = Image.new("RGBA", (S + 90, S + 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    frame = hsv(rng, h=rng.uniform(10, 50), s=rng.uniform(0.2, 0.7),
                v=rng.uniform(0.1, 0.5))
    d.rectangle([OX - 18, OY - 18, OX + S + 18, OY + S + 18],
                fill=frame + (255,))
    a = hsv(rng, s=rng.uniform(0, 0.4), v=rng.uniform(0.7, 1.0))
    b = hsv(rng, s=rng.uniform(0.1, 0.8), v=rng.uniform(0.05, 0.45))
    cell = S / 8
    for i in range(8):
        for j in range(8):
            d.rectangle([OX + i * cell, OY + j * cell, OX + (i + 1) * cell,
                         OY + (j + 1) * cell],
                        fill=(a if (i + j) % 2 == 0 else b) + (255,))
    for _ in range(int(rng.integers(4, 20))):
        cx = OX + rng.integers(0, 8) * cell + cell / 2
        cy = OY + rng.integers(0, 8) * cell + cell / 2
        col = a if rng.random() < 0.5 else b
        d.ellipse([cx - 12, cy - 12, cx + 12, cy + 12], fill=col + (255,),
                  outline=shade(col, 0.5) + (255,), width=2)
    return img, [(OX, OY), (OX + S, OY), (OX + S, OY + S), (OX, OY + S)]


def persp_coeffs(dst, src):
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        b.append(v)
    return np.linalg.solve(np.array(A, float), np.array(b, float))


def quad_from(rng, W, H, L, theta, fore, far, cx=None, cy=None,
              fit=True):
    S = L / 1.25 * fore
    skew = rng.normal(0, 0.02 * L)
    local = [(-far * L / 2 + skew, -S / 2),
             (far * L / 2 + skew, -S / 2),
             (L / 2, S / 2), (-L / 2, S / 2)]
    if rng.random() < 0.5:
        local = [(x, -y) for x, y in local][::-1]
    t = math.radians(theta)
    cx = W / 2 + rng.normal(0, 0.03 * W) if cx is None else cx
    cy = H / 2 + rng.normal(0, 0.03 * H) if cy is None else cy
    q = np.array([(cx + x * math.cos(t) - y * math.sin(t),
                   cy + x * math.sin(t) + y * math.cos(t))
                  for x, y in local], float)
    if fit:
        for _ in range(80):
            if (q[:, 0].min() >= 5 and q[:, 0].max() <= W - 5
                    and q[:, 1].min() >= 5 and q[:, 1].max() <= H - 5):
                break
            q = np.array([W / 2, H / 2]) + (q - [W / 2, H / 2]) * 0.97
    return [(float(x), float(y)) for x, y in q]


def background(rng, W, H, th, overlay=False):
    mode = rng.random()
    if mode < 0.26:
        # Outdoor street or park: sky, buildings, pavement or grass.
        img = Image.new("RGB", (W, H), th["table"])
        d = ImageDraw.Draw(img, "RGBA")
        sky = hsv(rng, h=rng.uniform(190, 230), s=rng.uniform(0.15, 0.6),
                  v=rng.uniform(0.55, 0.98))
        horizon = rng.uniform(0.10, 0.34) * H
        d.rectangle([0, 0, W, horizon], fill=sky + (255,))
        for _ in range(int(rng.integers(2, 7))):
            x = rng.uniform(-20, W)
            w, h = rng.uniform(28, 95), rng.uniform(0.4, 1.0) * horizon
            col = hsv(rng, s=rng.uniform(0.05, 0.45),
                      v=rng.uniform(0.3, 0.85))
            d.rectangle([x, horizon - h, x + w, horizon], fill=col + (255,))
            for _ in range(int(rng.integers(3, 14))):
                wx, wy = x + rng.uniform(3, max(w - 9, 4)), horizon - h + rng.uniform(3, max(h - 9, 4))
                d.rectangle([wx, wy, wx + 6, wy + 8],
                            fill=(240, 240, 225, 220))
        ground = (hsv(rng, h=rng.uniform(70, 150), s=rng.uniform(0.3, 0.8),
                      v=rng.uniform(0.2, 0.6)) if rng.random() < 0.4
                  else hsv(rng, s=rng.uniform(0.0, 0.18),
                           v=rng.uniform(0.35, 0.8)))
        d.rectangle([0, horizon, W, H], fill=ground + (255,))
        for _ in range(900):
            x, y = rng.uniform(0, W), rng.uniform(horizon, H)
            d.point((x, y), fill=shade(ground, rng.uniform(0.6, 1.5)) + (255,))
        for i in range(1, 6):
            yy = horizon + (H - horizon) * (i / 6) ** 1.6
            d.line([(0, yy), (W, yy + rng.uniform(-9, 9))],
                   fill=shade(ground, 0.62) + (170,), width=2)
        for _ in range(int(rng.integers(0, 4))):
            cx, cy = rng.uniform(0, W), rng.uniform(horizon, H)
            r = rng.uniform(22, 85)
            d.ellipse([cx - r, cy - r * 0.4, cx + r, cy + r * 0.4],
                      fill=(18, 28, 18, 74))
        # Table the board sits on.
        ty = rng.uniform(0.34, 0.58) * H
        d.polygon([(W * 0.04, H), (W * 0.16, ty), (W * 0.86, ty),
                   (W * 0.98, H)], fill=th["table"] + (255,))
        for _ in range(24):
            yy = rng.uniform(ty, H)
            d.line([(0, yy), (W, yy + rng.uniform(-14, 14))],
                   fill=shade(th["table"], rng.uniform(0.75, 1.25)) + (80,),
                   width=int(rng.integers(1, 4)))
        return img
    img = Image.new("RGB", (W, H), th["table"])
    d = ImageDraw.Draw(img, "RGBA")
    if rng.random() < 0.85:
        wall = hsv(rng, s=rng.uniform(0.02, 0.4), v=rng.uniform(0.3, 0.9))
        floor = hsv(rng, h=rng.uniform(15, 55), s=rng.uniform(0.05, 0.5),
                    v=rng.uniform(0.25, 0.85))
        wall_h = rng.uniform(0.05, 0.35) * H
        floor_y = rng.uniform(0.68, 0.95) * H
        d.rectangle([0, 0, W, wall_h], fill=wall + (255,))
        d.rectangle([0, floor_y, W, H], fill=floor + (255,))
        for _ in range(int(rng.integers(1, 5))):
            x, y = rng.uniform(0, W * 0.85), rng.uniform(0, max(wall_h - 20, 1))
            w, h = rng.uniform(40, 160), rng.uniform(20, max(wall_h, 30))
            d.rectangle([x, y, x + w, y + h],
                        fill=hsv(rng, s=rng.uniform(0, 0.6),
                                 v=rng.uniform(0.15, 0.95)) + (255,),
                        outline=shade(wall, 0.6) + (255,), width=2)
        tile = rng.uniform(45, 100)
        for x in np.arange(-tile, W + tile, tile):
            d.line([(x, floor_y), (x + (H - floor_y) * rng.uniform(-0.4, 0.4), H)],
                   fill=shade(floor, 0.65) + (160,), width=2)
        for _ in range(int(rng.integers(0, 3))):
            x = rng.uniform(-30, W - 50)
            y = rng.uniform(0, H * 0.45)
            w, h = rng.uniform(55, 130), rng.uniform(40, 100)
            col = hsv(rng, s=rng.uniform(0.05, 0.7), v=rng.uniform(0.1, 0.7))
            d.rectangle([x, y, x + w, y + h], fill=col + (255,))
            for lx in (x + 5, x + w - 10):
                d.line([(lx, y + h), (lx + rng.uniform(-10, 10),
                                       y + h + rng.uniform(40, 100))],
                       fill=shade(col, 0.6) + (255,), width=4)
        for _ in range(int(rng.integers(0, 3))):
            cx, cy = rng.uniform(0, W), rng.uniform(0, H * 0.2)
            r = rng.uniform(17, 36)
            skin = hsv(rng, h=rng.uniform(15, 35), s=rng.uniform(0.2, 0.5),
                       v=rng.uniform(0.45, 0.9))
            cloth = hsv(rng, s=rng.uniform(0.05, 0.8), v=rng.uniform(0.08, 0.75))
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=skin + (255,))
            d.rectangle([cx - r * 1.7, cy + r * 0.8, cx + r * 1.7, cy + r * 4],
                        fill=cloth + (255,))
    for _ in range(28):
        y = rng.uniform(0, H)
        d.line([(0, y), (W, y + rng.uniform(-22, 22))],
               fill=shade(th["table"], rng.uniform(0.8, 1.2)) + (70,),
               width=int(rng.integers(1, 4)))
    for _ in range(int(rng.integers(1, 7))):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        w, h = rng.uniform(24, 180), rng.uniform(16, 130)
        if rng.random() < 0.25:
            d.ellipse([x, y, x + w * 0.5, y + h * 0.5],
                      fill=hsv(rng, s=rng.uniform(0, 0.8),
                               v=rng.uniform(0.15, 0.95)) + (255,))
        else:
            d.rectangle([x, y, x + w, y + h],
                        fill=hsv(rng, s=rng.uniform(0, 0.7),
                                 v=rng.uniform(0.15, 0.95)) + (255,))
    if overlay:
        for _ in range(int(rng.integers(1, 4))):
            side = rng.random()
            if side < 0.4:
                x, y, w, h = 0, rng.uniform(0, H * 0.7), rng.uniform(70, 170), rng.uniform(45, 160)
            elif side < 0.8:
                w = rng.uniform(70, 170)
                x, y, h = W - w, rng.uniform(0, H * 0.7), rng.uniform(45, 160)
            else:
                x, y, w, h = rng.uniform(0, W * 0.6), H - rng.uniform(30, 65), rng.uniform(150, 380), rng.uniform(30, 65)
            col = hsv(rng, s=rng.uniform(0.2, 0.9), v=rng.uniform(0.1, 0.6))
            d.rectangle([x, y, x + w, y + h], fill=col + (242,))
            for r_ in range(int(h // 13)):
                d.rectangle([x + 6, y + 6 + r_ * 13,
                             x + 6 + rng.uniform(0.3, 0.9) * w, y + 11 + r_ * 13],
                            fill=(240, 240, 240, 220))
    return img


def paste_board(img, plane, plane_corners, quad, rng):
    W, H = img.size
    coeffs = persp_coeffs(quad, plane_corners)
    warped = plane.transform((W, H), Image.PERSPECTIVE, coeffs,
                             resample=Image.BILINEAR)
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    alpha = warped.split()[3].point(lambda a: int(a * 0.45))
    shadow.paste((0, 0, 0), (int(rng.uniform(3, 13)), int(rng.uniform(4, 16))),
                 alpha)
    img.paste(shadow, (0, 0), shadow)
    img.paste(warped, (0, 0), warped)
    return img


def foreground(rng, img, hand_p=0.3):
    W, H = img.size
    d = ImageDraw.Draw(img, "RGBA")
    if rng.random() < 0.42:
        # People standing or sitting around the board, cropped by frame.
        for _ in range(int(rng.integers(1, 4))):
            side = rng.random()
            r = rng.uniform(15, 34)
            if side < 0.4:
                cx, cy = rng.uniform(0, W), rng.uniform(-6, H * 0.13)
            elif side < 0.7:
                cx, cy = rng.choice([rng.uniform(-8, W * 0.08),
                                     rng.uniform(W * 0.92, W + 8)]), rng.uniform(0, H * 0.7)
            else:
                cx, cy = rng.uniform(0, W), rng.uniform(H * 0.9, H + 8)
            skin = hsv(rng, h=rng.uniform(15, 35), s=rng.uniform(0.2, 0.55),
                       v=rng.uniform(0.4, 0.92))
            cloth = hsv(rng, s=rng.uniform(0.05, 0.85),
                        v=rng.uniform(0.08, 0.8))
            d.rectangle([cx - r * 1.9, cy + r * 0.7, cx + r * 1.9,
                         cy + r * 4.6], fill=cloth + (255,))
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=skin + (255,))
            d.arc([cx - r, cy - r, cx + r, cy + r], 180, 360,
                  fill=shade(skin, 0.35) + (255,), width=int(r * 0.55))
    for _ in range(int(rng.integers(0, 3))):
        # Cup, bottle or phone near a frame edge.
        x = rng.choice([rng.uniform(0, W * 0.18), rng.uniform(W * 0.8, W * 0.96)])
        y = rng.uniform(H * 0.15, H * 0.9)
        w, h = rng.uniform(13, 30), rng.uniform(22, 52)
        col = hsv(rng, s=rng.uniform(0.1, 0.9), v=rng.uniform(0.25, 0.97))
        d.rounded_rectangle([x, y, x + w, y + h], radius=4, fill=col + (255,))
        d.rectangle([x + 2, y + 3, x + w - 2, y + h * 0.3],
                    fill=shade(col, 1.3) + (255,))
    for _ in range(int(rng.integers(0, 2))):
        x = rng.uniform(0, W * 0.85)
        y = rng.choice([rng.uniform(0, H * 0.16), rng.uniform(H * 0.74, H * 0.94)])
        w, h = rng.uniform(42, 105), rng.uniform(22, 50)
        col = hsv(rng, s=rng.uniform(0.3, 0.95), v=rng.uniform(0.4, 0.95))
        d.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=col + (255,))
        d.rectangle([x + w * 0.12, y + h * 0.25, x + w * 0.88, y + h * 0.6],
                    fill=(235, 240, 245, 255))
        for i in range(5):
            d.rectangle([x + w * (0.16 + i * 0.14), y + h * 0.34,
                         x + w * (0.24 + i * 0.14), y + h * 0.52],
                        fill=(30, 30, 40, 255))
    if rng.random() < 0.4:
        x, y = rng.uniform(W * 0.55, W * 0.88), rng.uniform(H * 0.25, H * 0.6)
        s = rng.uniform(20, 34)
        d.rounded_rectangle([x, y, x + s, y + s], radius=s * 0.28,
                            outline=(255, 255, 255, 235), width=3)
        d.ellipse([x + s * 0.28, y + s * 0.28, x + s * 0.72, y + s * 0.72],
                  outline=(255, 255, 255, 235), width=3)
    if rng.random() < hand_p:
        skin = hsv(rng, h=rng.uniform(15, 35), s=rng.uniform(0.25, 0.55),
                   v=rng.uniform(0.45, 0.9))
        edge = int(rng.integers(0, 4))
        cx = [rng.uniform(0, W), rng.uniform(0, W), 0, W][edge]
        cy = [0, H, rng.uniform(0, H), rng.uniform(0, H)][edge]
        length, width = rng.uniform(120, 320), rng.uniform(34, 72)
        ang = math.atan2(H / 2 - cy + rng.normal(0, 70),
                         W / 2 - cx + rng.normal(0, 70))
        ex, ey = cx + length * math.cos(ang), cy + length * math.sin(ang)
        d.line([(cx, cy), (ex, ey)], fill=skin + (255,), width=int(width))
        d.ellipse([ex - width * 0.55, ey - width * 0.45,
                   ex + width * 0.55, ey + width * 0.45], fill=skin + (255,))
        for _ in range(4):
            fa = ang + rng.uniform(-0.5, 0.5)
            fl = rng.uniform(26, 58)
            d.line([(ex, ey), (ex + fl * math.cos(fa), ey + fl * math.sin(fa))],
                   fill=skin + (255,), width=int(width * 0.32))
    return img


def photometric(rng, img):
    W, H = img.size
    arr = np.asarray(img).astype(np.float32)
    bright = rng.uniform(0.7, 1.24)
    gx, gy = rng.uniform(-0.28, 0.28), rng.uniform(-0.28, 0.28)
    xs = (np.arange(W, dtype=np.float32) / W - 0.5) * gx
    ys = (np.arange(H, dtype=np.float32) / H - 0.5) * gy
    arr *= (bright * (1 + ys[:, None] + xs[None, :]))[:, :, None]
    arr *= rng.uniform(0.88, 1.12, size=3)[None, None, :]
    if rng.random() < 0.3:
        gx0, gw = rng.uniform(-W * 0.2, W), rng.uniform(45, 200)
        xx = np.arange(W, dtype=np.float32)[None, :, None]
        arr += rng.uniform(16, 66) * np.exp(-((xx - gx0) / gw) ** 2)
    if rng.random() < 0.18:  # vignette
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r2 = ((xx / W - 0.5) ** 2 + (yy / H - 0.5) ** 2) * 4
        arr *= (1 - rng.uniform(0.1, 0.4) * r2)[:, :, None]
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    img = Image.fromarray(arr)
    if rng.random() < 0.22:
        # Hard shadow band across the scene, outdoor sun.
        arr2 = np.asarray(img).astype(np.float32)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        band = (xx * rng.uniform(-1, 1) + yy * rng.uniform(-1, 1))
        thr = np.quantile(band, rng.uniform(0.3, 0.75))
        arr2[band > thr] *= rng.uniform(0.45, 0.75)
        img = Image.fromarray(np.clip(arr2, 0, 255).astype(np.uint8))
    if rng.random() < 0.5:
        img = img.filter(ImageFilter.GaussianBlur(
            radius=float(rng.uniform(0.4, 1.5))))
    if rng.random() < 0.20:
        # Motion blur: shrink along one axis and stretch back.
        f = int(rng.integers(2, 5))
        if rng.random() < 0.5:
            img = img.resize((max(8, W // f), H), Image.BILINEAR).resize(
                (W, H), Image.BILINEAR)
        else:
            img = img.resize((W, max(8, H // f)), Image.BILINEAR).resize(
                (W, H), Image.BILINEAR)
    arr = np.asarray(img).astype(np.float32)
    arr += rng.standard_normal(arr.shape, dtype=np.float32) * rng.uniform(0, 9.0)
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    if rng.random() < 0.45:
        buf = io.BytesIO()
        Image.fromarray(arr).save(buf, format="JPEG",
                                  quality=int(rng.integers(42, 88)))
        buf.seek(0)
        arr = np.asarray(Image.open(buf).convert("RGB")).copy()
    return arr


def fisheye(arr, quad, k):
    """Barrel distortion. Output radius rd maps to source radius
    rd*(1+k*rn^2) in normalized units, compressing edges inward in
    the output. Corner output positions found by bisection."""
    H, W = arr.shape[:2]
    cx, cy = W / 2, H / 2
    norm = max(W, H) / 2
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    dx, dy = (xx - cx) / norm, (yy - cy) / norm
    rn2 = dx ** 2 + dy ** 2
    scale = 1 + k * rn2
    sx = np.clip(np.round(cx + dx * scale * norm).astype(int), 0, W - 1)
    sy = np.clip(np.round(cy + dy * scale * norm).astype(int), 0, H - 1)
    out = arr[sy, sx]
    new_quad = []
    for (x, y) in quad:
        vx, vy = (x - cx) / norm, (y - cy) / norm
        rs = math.hypot(vx, vy)
        if rs < 1e-9:
            new_quad.append((x, y))
            continue
        lo, hi = 0.0, rs
        for _ in range(40):
            mid = (lo + hi) / 2
            if mid * (1 + k * mid ** 2) < rs:
                lo = mid
            else:
                hi = mid
        rd = (lo + hi) / 2
        new_quad.append((cx + vx / rs * rd * norm, cy + vy / rs * rd * norm))
    return out, new_quad


def canvas_for(rng, variant):
    if variant == "portrait":
        r = rng.random()
        return (180, 320) if r < 0.45 else ((240, 320) if r < 0.8
                                            else (198, 352))
    if variant in ("diag", "small") and rng.random() < 0.3:
        return (288, 288)
    if variant == "diag" and rng.random() < 0.22:
        return (180, 320) if rng.random() < 0.5 else (240, 320)
    if variant == "broadcast":
        return (352, 198)
    return (320, 240) if rng.random() < 0.65 else (352, 198)


def geometry_for(rng, variant, W, H, split):
    shift = 3.0 if split == "heldout" else 0.0
    long_side = max(W, H)
    if variant == "diag":
        theta = rng.choice([-1, 1]) * (rng.uniform(11, 52) + shift)
        return dict(L=rng.uniform(0.40, 0.88) * max(W, H) * (0.72 if H > W else 1.0), theta=theta,
                    fore=rng.uniform(0.6, 0.98), far=rng.uniform(0.74, 0.98))
    if variant == "portrait":
        theta = 90 + rng.choice([-1, 1]) * rng.uniform(0, 34)
        return dict(L=rng.uniform(0.46, 0.88) * H, theta=theta,
                    fore=rng.uniform(0.55, 0.95), far=rng.uniform(0.7, 0.98))
    if variant == "small":
        theta = rng.uniform(-65, 65) if rng.random() < 0.7 else 90 + rng.uniform(-30, 30)
        return dict(L=rng.uniform(0.3, 0.5) * long_side, theta=theta,
                    fore=rng.uniform(0.55, 1.0), far=rng.uniform(0.72, 1.0))
    if variant == "club":
        theta = rng.choice([-1, 1]) * (rng.uniform(2, 11) + shift)
        return dict(L=rng.uniform(0.78, 0.98) * W, theta=theta,
                    fore=rng.uniform(0.74, 1.02), far=rng.uniform(0.62, 0.86))
    if variant == "sideon":
        return dict(L=rng.uniform(0.6, 0.98) * W,
                    theta=rng.uniform(-6, 6), fore=rng.uniform(0.6, 1.0),
                    far=rng.uniform(0.8, 0.99))
    if variant == "overhead":
        return dict(L=rng.uniform(0.7, 0.98) * W,
                    theta=rng.uniform(-4, 4), fore=rng.uniform(0.88, 1.0),
                    far=rng.uniform(0.94, 1.0))
    if variant == "endon":
        return dict(L=rng.uniform(0.6, 0.95) * H,
                    theta=90 + rng.uniform(-11, 11),
                    fore=rng.uniform(0.55, 0.9), far=rng.uniform(0.68, 0.96))
    if variant == "lowangle":
        return dict(L=rng.uniform(0.7, 0.98) * W,
                    theta=rng.uniform(-5, 5), fore=rng.uniform(0.32, 0.56),
                    far=rng.uniform(0.5, 0.78))
    if variant == "broadcast":
        return dict(L=rng.uniform(0.42, 0.72) * W,
                    theta=rng.uniform(-3, 3), fore=rng.uniform(0.8, 1.0),
                    far=rng.uniform(0.88, 1.0))
    raise ValueError(variant)


def rect_plane(rng, th):
    """Board-like rectangle that is not a complete backgammon board."""
    kind = rng.choice(["empty_case", "wrong_points", "no_bar", "half",
                       "rug", "screen", "frame", "book", "mat"])
    if kind == "empty_case":
        return board_plane(rng, th, points=0)
    if kind == "wrong_points":
        return board_plane(rng, th, points=int(rng.choice([3, 4, 5, 8, 10])))
    if kind == "no_bar":
        return board_plane(rng, th, bar=False)
    if kind == "half":
        return board_plane(rng, th, half=True)
    FW, FH, OX, OY = 400, 320, 45, 45
    img = Image.new("RGBA", (FW + 90, FH + 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    if kind == "rug":
        base = hsv(rng, s=rng.uniform(0.35, 0.9), v=rng.uniform(0.2, 0.7))
        d.rectangle([OX, OY, OX + FW, OY + FH], fill=base + (255,))
        for inset in (14, 34, 58):
            d.rectangle([OX + inset, OY + inset, OX + FW - inset,
                         OY + FH - inset],
                        outline=hsv(rng, s=rng.uniform(0.2, 0.9),
                                    v=rng.uniform(0.4, 0.95)) + (255,),
                        width=7)
        for i in range(7):
            for j in range(5):
                cx = OX + 45 + i * 52
                cy = OY + 42 + j * 56
                d.polygon([(cx, cy - 17), (cx + 17, cy), (cx, cy + 17),
                           (cx - 17, cy)],
                          outline=(240, 235, 220, 200), width=3)
    elif kind == "screen":
        d.rectangle([OX - 14, OY - 14, OX + FW + 14, OY + FH + 14],
                    fill=(18, 18, 22, 255))
        base = hsv(rng, h=rng.uniform(190, 260), s=rng.uniform(0.3, 0.85),
                   v=rng.uniform(0.35, 0.9))
        d.rectangle([OX, OY, OX + FW, OY + FH], fill=base + (255,))
        d.rectangle([OX, OY, OX + FW, OY + 30],
                    fill=shade(base, 0.6) + (255,))
        for r_ in range(9):
            yy = OY + 52 + r_ * 29
            d.rectangle([OX + 22, yy, OX + 22 + rng.uniform(90, 340),
                         yy + 13], fill=(238, 242, 248, 225))
        if rng.random() < 0.6:
            d.polygon([(OX + 40, OY + FH), (OX + 210, OY + 30),
                       (OX + 300, OY + 30), (OX + 150, OY + FH)],
                      fill=(255, 255, 255, 52))
    elif kind == "frame":
        fr = hsv(rng, h=rng.uniform(10, 50), s=rng.uniform(0.2, 0.8),
                 v=rng.uniform(0.1, 0.55))
        d.rectangle([OX - 20, OY - 20, OX + FW + 20, OY + FH + 20],
                    fill=fr + (255,))
        sky = hsv(rng, h=rng.uniform(190, 230), s=rng.uniform(0.2, 0.6),
                  v=rng.uniform(0.6, 0.97))
        d.rectangle([OX, OY, OX + FW, OY + FH], fill=sky + (255,))
        d.ellipse([OX + FW * 0.68, OY + 28, OX + FW * 0.68 + 56, OY + 84],
                  fill=(250, 225, 130, 255))
        d.polygon([(OX, OY + FH), (OX + FW * 0.42, OY + FH * 0.42),
                   (OX + FW * 0.72, OY + FH)],
                  fill=hsv(rng, h=rng.uniform(80, 160),
                           s=rng.uniform(0.3, 0.8),
                           v=rng.uniform(0.25, 0.6)) + (255,))
        d.polygon([(OX + FW * 0.4, OY + FH), (OX + FW * 0.78, OY + FH * 0.5),
                   (OX + FW, OY + FH)],
                  fill=hsv(rng, h=rng.uniform(80, 160),
                           s=rng.uniform(0.3, 0.8),
                           v=rng.uniform(0.2, 0.5)) + (255,))
    elif kind == "book":
        cover = hsv(rng, s=rng.uniform(0.35, 0.95), v=rng.uniform(0.25, 0.8))
        d.rectangle([OX, OY, OX + FW, OY + FH], fill=cover + (255,))
        d.rectangle([OX + 26, OY + 30, OX + FW - 26, OY + 104],
                    fill=(242, 240, 232, 255))
        for r_ in range(3):
            yy = OY + 46 + r_ * 20
            d.rectangle([OX + 44, yy, OX + 44 + rng.uniform(120, 280),
                         yy + 10], fill=(35, 35, 45, 255))
        d.ellipse([OX + FW * 0.3, OY + FH * 0.45, OX + FW * 0.7,
                   OY + FH * 0.88],
                  fill=hsv(rng, s=rng.uniform(0.3, 0.9),
                           v=rng.uniform(0.45, 0.95)) + (255,))
        d.rectangle([OX, OY, OX + 16, OY + FH],
                    fill=shade(cover, 0.55) + (255,))
    else:  # mat: plain playing mat with a border and center line
        base = hsv(rng, h=rng.uniform(90, 170), s=rng.uniform(0.3, 0.85),
                   v=rng.uniform(0.2, 0.65))
        d.rectangle([OX, OY, OX + FW, OY + FH], fill=base + (255,))
        d.rectangle([OX + 18, OY + 18, OX + FW - 18, OY + FH - 18],
                    outline=(245, 245, 240, 255), width=5)
        d.line([OX + FW / 2, OY + 18, OX + FW / 2, OY + FH - 18],
               fill=(245, 245, 240, 255), width=5)
        d.ellipse([OX + FW / 2 - 52, OY + FH / 2 - 52, OX + FW / 2 + 52,
                   OY + FH / 2 + 52], outline=(245, 245, 240, 255), width=5)
    return img, [(OX, OY), (OX + FW, OY), (OX + FW, OY + FH), (OX, OY + FH)]


def tray_plane(rng, th):
    """Checker tray or dice tray: long compartmented rectangle."""
    FW, FH, OX, OY = 430, 210, 45, 45
    img = Image.new("RGBA", (FW + 90, FH + 90), (0, 0, 0, 0))
    d = ImageDraw.Draw(img, "RGBA")
    d.rectangle([OX - 16, OY - 16, OX + FW + 16, OY + FH + 16],
                fill=th["frame"] + (255,))
    d.rectangle([OX, OY, OX + FW, OY + FH],
                fill=shade(th["frame"], rng.uniform(0.55, 0.9)) + (255,))
    ncomp = int(rng.choice([2, 3, 4]))
    cw = FW / ncomp
    for c in range(ncomp):
        xa = OX + c * cw
        d.rectangle([xa + 6, OY + 8, xa + cw - 6, OY + FH - 8],
                    outline=shade(th["frame"], 1.35) + (255,), width=3)
        col = th["light"] if c % 2 == 0 else th["dark"]
        for i in range(int(rng.integers(3, 8))):
            cx = xa + cw / 2 + rng.normal(0, cw * 0.16)
            cy = OY + 30 + i * (FH - 56) / 7
            r = min(cw, FH) * rng.uniform(0.16, 0.22)
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (255,),
                      outline=shade(col, 0.55) + (255,), width=2)
    if rng.random() < 0.5:
        for _ in range(int(rng.integers(1, 4))):
            s = rng.uniform(22, 38)
            x = OX + rng.uniform(10, FW - 50)
            y = OY + rng.uniform(10, FH - 50)
            col = hsv(rng, s=rng.uniform(0, 0.7), v=rng.uniform(0.65, 1.0))
            d.rectangle([x, y, x + s, y + s], fill=col + (255,),
                        outline=shade(col, 0.5) + (255,))
    return img, [(OX, OY), (OX + FW, OY), (OX + FW, OY + FH), (OX, OY + FH)]


def inside_corners(quad, W, H, margin=2.0):
    return [q for q in quad
            if margin <= q[0] <= W - margin and margin <= q[1] <= H - margin]


def render(rng, variant, split="train"):
    """Return (arr, quad or None, presence, visible_corners or None).

    visible_corners lists field corners actually visible, used only
    as heatmap targets. For harm scenes quad is None (no complete
    board) even when some corners are visible.
    """
    th = theme(rng)
    if variant == "fisheye":
        base = rng.choice(["diag", "portrait", "club", "sideon", "small"])
        W, H = canvas_for(rng, base)
        g = geometry_for(rng, base, W, H, split)
        img = background(rng, W, H, th)
        plane, pc = board_plane(rng, th)
        quad = quad_from(rng, W, H, **g)
        img = paste_board(img, plane, pc, quad, rng)
        img = foreground(rng, img)
        arr = photometric(rng, img)
        k = rng.uniform(0.22, 0.62) + (0.08 if split == "heldout" else 0.0)
        arr, quad = fisheye(arr, quad, k)
        return arr, quad, 1, list(quad)
    if variant in POSITIVE:
        W, H = canvas_for(rng, variant)
        g = geometry_for(rng, variant, W, H, split)
        img = background(rng, W, H, th, overlay=(variant == "broadcast"))
        plane, pc = board_plane(rng, th)
        cx = W / 2 + rng.normal(0, 0.055 * W)
        cy = H / 2 + rng.normal(0, 0.055 * H)
        if variant == "portrait" and rng.random() < 0.4:
            cy = H * rng.uniform(0.52, 0.66)
        quad = quad_from(rng, W, H, cx=cx, cy=cy, **g)
        img = paste_board(img, plane, pc, quad, rng)
        img = foreground(rng, img, hand_p=0.18)
        return photometric(rng, img), quad, 1, list(quad)
    # Harm controls, presence 0.
    W, H = canvas_for(rng, rng.choice(["diag", "portrait", "sideon"]))
    img = background(rng, W, H, th)
    if variant == "nonboard":
        img = foreground(rng, img, hand_p=0.5)
        d = ImageDraw.Draw(img, "RGBA")
        for _ in range(int(rng.integers(3, 10))):
            x, y = rng.uniform(0, W), rng.uniform(0, H)
            w, h = rng.uniform(30, 200), rng.uniform(20, 150)
            col = hsv(rng, s=rng.uniform(0, 0.8), v=rng.uniform(0.1, 0.95))
            if rng.random() < 0.5:
                d.rectangle([x, y, x + w, y + h], fill=col + (255,),
                            outline=shade(col, 0.6) + (255,), width=3)
            else:
                d.ellipse([x, y, x + w, y + h], fill=col + (255,))
        return photometric(rng, img), None, 0, None
    if variant == "chess":
        plane, pc = chess_plane(rng)
        theta = rng.uniform(-50, 50) if rng.random() < 0.6 else rng.uniform(-8, 8)
        quad = quad_from(rng, W, H, L=rng.uniform(0.45, 0.8) * max(W, H),
                         theta=theta, fore=rng.uniform(0.55, 1.0) * 1.25,
                         far=rng.uniform(0.7, 1.0))
        img = paste_board(img, plane, pc, quad, rng)
        img = foreground(rng, img)
        return photometric(rng, img), None, 0, None
    if variant in ("partial", "cropped"):
        plane, pc = board_plane(rng, th)
        base = rng.choice(["diag", "club", "portrait", "sideon"])
        g = geometry_for(rng, base, W, H, split)
        if variant == "cropped":
            # Zoomed or shifted so the frame cuts the field.
            g = dict(g)
            g["L"] = g["L"] * rng.uniform(1.15, 1.75)
            cx = W / 2 + rng.choice([-1, 1]) * rng.uniform(0.05, 0.34) * W
            cy = H / 2 + rng.choice([-1, 1]) * rng.uniform(0.05, 0.34) * H
        else:
            # Harder than iter15: often only just outside, three clean
            # corners still visible.
            push = rng.uniform(0.16, 0.42) if rng.random() < 0.6 \
                else rng.uniform(0.28, 0.48)
            cx = W / 2 + rng.choice([-1, 1]) * push * W
            cy = H / 2 + rng.choice([-1, 1]) * rng.uniform(0.04, 0.36) * H
        quad = quad_from(rng, W, H, cx=cx, cy=cy, fit=False, **g)
        if len(inside_corners(quad, W, H)) == 4:
            # Force at least one corner out.
            quad = [(x + rng.choice([-1, 1]) * 0.22 * W, y) for x, y in quad]
        img = paste_board(img, plane, pc, quad, rng)
        img = foreground(rng, img)
        return photometric(rng, img), None, 0, inside_corners(quad, W, H)
    if variant == "occluded":
        plane, pc = board_plane(rng, th)
        g = geometry_for(rng, rng.choice(["diag", "club", "portrait",
                                          "sideon"]), W, H, split)
        quad = quad_from(rng, W, H, **g)
        img = paste_board(img, plane, pc, quad, rng)
        d = ImageDraw.Draw(img, "RGBA")
        q = np.array(quad)
        mode = rng.random()
        if mode < 0.55:
            # Cover exactly one corner, the rest looks complete.
            ci = int(rng.integers(0, 4))
            cx, cy = q[ci]
            w = rng.uniform(0.20, 0.42) * W
            h = rng.uniform(0.20, 0.42) * H
            visible = [quad[i] for i in range(4) if i != ci]
        elif mode < 0.8:
            # Cover one edge and its two corners.
            ei = int(rng.integers(0, 4))
            a, b = q[ei], q[(ei + 1) % 4]
            cx, cy = (a + b) / 2
            w = rng.uniform(0.34, 0.6) * W
            h = rng.uniform(0.3, 0.55) * H
            visible = [quad[i] for i in range(4)
                       if i not in (ei, (ei + 1) % 4)]
        else:
            # Big central occluder, corners may peek out.
            cx, cy = q.mean(axis=0)
            w = (q[:, 0].max() - q[:, 0].min()) * rng.uniform(0.5, 0.85)
            h = (q[:, 1].max() - q[:, 1].min()) * rng.uniform(0.5, 0.9)
            visible = []
        kind = rng.random()
        if kind < 0.4:
            # Person torso or arm over the board.
            skin = hsv(rng, h=rng.uniform(15, 35), s=rng.uniform(0.2, 0.55),
                       v=rng.uniform(0.4, 0.92))
            cloth = hsv(rng, s=rng.uniform(0.05, 0.85),
                        v=rng.uniform(0.08, 0.8))
            d.rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2],
                        fill=cloth + (255,))
            d.ellipse([cx - w * 0.22, cy - h * 0.62, cx + w * 0.22,
                       cy - h * 0.1], fill=skin + (255,))
        elif kind < 0.7:
            col = hsv(rng, s=rng.uniform(0.1, 0.8), v=rng.uniform(0.15, 0.9))
            d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2,
                                 cy + h / 2], radius=8, fill=col + (255,))
            for r_ in range(int(h // 14)):
                d.rectangle([cx - w / 2 + 8, cy - h / 2 + 8 + r_ * 14,
                             cx - w / 2 + 8 + rng.uniform(0.3, 0.85) * w,
                             cy - h / 2 + 13 + r_ * 14],
                            fill=(240, 240, 240, 200))
        else:
            col = hsv(rng, h=rng.uniform(15, 55), s=rng.uniform(0.15, 0.65),
                      v=rng.uniform(0.25, 0.85))
            d.polygon([(cx - w / 2, cy + h / 2), (cx - w * 0.32, cy - h / 2),
                       (cx + w * 0.38, cy - h / 2), (cx + w / 2, cy + h / 2)],
                      fill=col + (255,))
            for _ in range(16):
                yy = cy + rng.uniform(-h / 2, h / 2)
                d.line([(cx - w / 2, yy), (cx + w / 2, yy + rng.uniform(-6, 6))],
                       fill=shade(col, rng.uniform(0.7, 1.3)) + (90,), width=2)
        img = foreground(rng, img)
        return photometric(rng, img), None, 0, visible
    if variant == "rectlike":
        plane, pc = rect_plane(rng, th)
        theta = rng.uniform(-52, 52) if rng.random() < 0.65 \
            else rng.uniform(-10, 10)
        quad = quad_from(rng, W, H, L=rng.uniform(0.45, 0.92) * max(W, H),
                         theta=theta, fore=rng.uniform(0.5, 1.0),
                         far=rng.uniform(0.68, 1.0))
        img = paste_board(img, plane, pc, quad, rng)
        img = foreground(rng, img)
        return photometric(rng, img), None, 0, None
    if variant == "tray":
        plane, pc = tray_plane(rng, th)
        theta = rng.uniform(-55, 55) if rng.random() < 0.7 \
            else rng.uniform(-12, 12)
        quad = quad_from(rng, W, H, L=rng.uniform(0.5, 0.95) * max(W, H),
                         theta=theta, fore=rng.uniform(0.42, 0.85),
                         far=rng.uniform(0.7, 1.0))
        img = paste_board(img, plane, pc, quad, rng)
        if rng.random() < 0.35:
            plane2, pc2 = tray_plane(rng, theme(rng))
            quad2 = quad_from(rng, W, H, L=rng.uniform(0.35, 0.6) * max(W, H),
                              theta=rng.uniform(-40, 40),
                              fore=rng.uniform(0.45, 0.8),
                              far=rng.uniform(0.75, 1.0),
                              cx=W / 2 + rng.normal(0, 0.2 * W),
                              cy=H * rng.uniform(0.72, 0.92), fit=False)
            img = paste_board(img, plane2, pc2, quad2, rng)
        img = foreground(rng, img)
        return photometric(rng, img), None, 0, None
    if variant == "tabletop":
        d = ImageDraw.Draw(img, "RGBA")
        theta = rng.uniform(-38, 38)
        quad = quad_from(rng, W, H, L=rng.uniform(0.62, 1.0) * max(W, H),
                         theta=theta, fore=rng.uniform(0.5, 0.95),
                         far=rng.uniform(0.62, 0.95))
        wood = th["table"]
        d.polygon(quad, fill=wood + (255,), outline=shade(wood, 0.55) + (255,),
                  width=4)
        q = np.array(quad)
        for t in np.linspace(0.08, 0.92, 9):
            a = q[3] + (q[0] - q[3]) * t
            b = q[2] + (q[1] - q[2]) * t
            d.line([tuple(a), tuple(b)],
                   fill=shade(wood, rng.uniform(0.7, 1.3)) + (110,), width=2)
        for t in (0.25, 0.5, 0.75):
            a = q[0] + (q[1] - q[0]) * t
            b = q[3] + (q[2] - q[3]) * t
            d.line([tuple(a), tuple(b)], fill=shade(wood, 0.6) + (150,),
                   width=2)
        for (x, y) in quad:
            d.line([(x, y), (x + rng.normal(0, 8), y + rng.uniform(34, 90))],
                   fill=shade(wood, 0.5) + (255,), width=7)
        img = foreground(rng, img, hand_p=0.45)
        return photometric(rng, img), None, 0, None
    if variant == "broadcast_panel":
        d = ImageDraw.Draw(img, "RGBA")
        if rng.random() < 0.45:
            # Real board, but a broadcast panel covers a corner or edge.
            plane, pc = board_plane(rng, th)
            g = geometry_for(rng, rng.choice(["diag", "club", "sideon"]),
                             W, H, split)
            quad = quad_from(rng, W, H, **g)
            img = paste_board(img, plane, pc, quad, rng)
            d = ImageDraw.Draw(img, "RGBA")
            ci = int(rng.integers(0, 4))
            cx, cy = quad[ci]
            w, h = rng.uniform(0.3, 0.52) * W, rng.uniform(0.26, 0.46) * H
            x = min(max(cx - w / 2, 0), W - w)
            y = min(max(cy - h / 2, 0), H - h)
            col = hsv(rng, s=rng.uniform(0.25, 0.9), v=rng.uniform(0.08, 0.5))
            d.rectangle([x, y, x + w, y + h], fill=col + (246,))
            for r_ in range(int(h // 13)):
                d.rectangle([x + 7, y + 7 + r_ * 13,
                             x + 7 + rng.uniform(0.3, 0.9) * w,
                             y + 12 + r_ * 13], fill=(240, 240, 240, 225))
            visible = [quad[i] for i in range(4) if i != ci]
            return photometric(rng, img), None, 0, visible
        # Panel scene: score panels, player windows, flat graphic board
        # inset or small picture-in-picture board. No full physical board.
        base = hsv(rng, h=rng.uniform(200, 270), s=rng.uniform(0.25, 0.8),
                   v=rng.uniform(0.08, 0.42))
        d.rectangle([0, 0, W, H], fill=base + (255,))
        # Player windows.
        for i in range(2):
            x = W * (0.04 + i * 0.52)
            y, w, h = H * 0.05, W * 0.42, H * 0.34
            col = hsv(rng, s=rng.uniform(0.1, 0.6), v=rng.uniform(0.3, 0.8))
            d.rectangle([x, y, x + w, y + h], fill=col + (255,),
                        outline=(235, 235, 240, 255), width=3)
            cx, cy, r = x + w / 2, y + h * 0.42, h * 0.24
            skin = hsv(rng, h=rng.uniform(15, 35), s=rng.uniform(0.2, 0.55),
                       v=rng.uniform(0.4, 0.92))
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=skin + (255,))
            d.rectangle([cx - r * 1.8, cy + r * 0.9, cx + r * 1.8, y + h],
                        fill=hsv(rng, s=rng.uniform(0.1, 0.85),
                                 v=rng.uniform(0.1, 0.75)) + (255,))
            d.rectangle([x, y + h - 18, x + w * rng.uniform(0.5, 0.9),
                         y + h - 5], fill=(240, 240, 240, 230))
        # Flat graphic board inset, axis aligned, inside a panel border.
        plane, pc = board_plane(rng, th)
        bw = W * rng.uniform(0.52, 0.8)
        bh = bw * 0.8
        x = rng.uniform(0.03, max(0.04, 0.97 - bw / W)) * W
        y = H * rng.uniform(0.44, 0.52)
        bh = min(bh, H - y - 26)
        panel = hsv(rng, s=rng.uniform(0.2, 0.8), v=rng.uniform(0.1, 0.45))
        d.rectangle([x - 8, y - 8, x + bw + 8, y + bh + 22],
                    fill=panel + (255,), outline=(235, 235, 240, 255), width=3)
        inset = plane.crop((70, 45, 470, 365)).resize(
            (max(8, int(bw)), max(8, int(bh))), Image.BILINEAR)
        img.paste(inset, (int(x), int(y)), inset)
        d = ImageDraw.Draw(img, "RGBA")
        for r_ in range(2):
            yy = y + bh + 4 + r_ * 9
            d.rectangle([x, yy, x + rng.uniform(0.35, 0.9) * bw, yy + 5],
                        fill=(240, 240, 240, 225))
        # Score ticker along the bottom.
        d.rectangle([0, H - 22, W, H], fill=(12, 12, 18, 255))
        xx = 8
        while xx < W - 30:
            ww = rng.uniform(24, 74)
            d.rectangle([xx, H - 16, xx + ww, H - 7],
                        fill=(240, 240, 240, 230))
            xx += ww + 14
        return photometric(rng, img), None, 0, None
    if variant == "double":
        for sgn in (-1, 1):
            plane, pc = board_plane(rng, theme(rng))
            quad = quad_from(
                rng, W, H, L=rng.uniform(0.34, 0.52) * max(W, H),
                theta=rng.uniform(-35, 35), fore=rng.uniform(0.6, 1.0),
                far=rng.uniform(0.75, 1.0),
                cx=W / 2 + sgn * rng.uniform(0.18, 0.3) * W,
                cy=H / 2 + rng.normal(0, 0.08 * H), fit=False)
            img = paste_board(img, plane, pc, quad, rng)
        img = foreground(rng, img)
        return photometric(rng, img), None, 0, None
    if variant == "stretched":
        plane, pc = board_plane(rng, th, stretch=rng.uniform(1.7, 2.1))
        quad = quad_from(rng, W, H, L=rng.uniform(0.75, 0.98) * W,
                         theta=rng.uniform(-25, 25),
                         fore=rng.uniform(0.32, 0.5), far=rng.uniform(0.8, 1.0))
        img = paste_board(img, plane, pc, quad, rng)
        img = foreground(rng, img)
        return photometric(rng, img), None, 0, None
    raise ValueError(variant)


def letterbox(arr, size=160):
    """Resize preserving aspect, pad gray. Returns img, scale, ox, oy."""
    H, W = arr.shape[:2]
    scale = size / max(W, H)
    nw, nh = max(1, round(W * scale)), max(1, round(H * scale))
    im = Image.fromarray(arr).resize((nw, nh), Image.BILINEAR)
    canvas = Image.new("RGB", (size, size), (114, 114, 114))
    ox, oy = (size - nw) // 2, (size - nh) // 2
    canvas.paste(im, (ox, oy))
    return np.asarray(canvas), scale, ox, oy
