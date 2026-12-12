#!/usr/bin/env python3
"""Iter15 fast simulation renderer for direct quad detection.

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
HARM = ("nonboard", "chess", "partial", "double", "stretched")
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
    if style < 0.35:
        field = hsv(rng, s=rng.uniform(0.2, 0.85), v=rng.uniform(0.08, 0.4))
        pa = hsv(rng, s=rng.uniform(0.3, 0.95), v=rng.uniform(0.45, 0.95))
        pb = hsv(rng, s=rng.uniform(0, 0.5), v=rng.uniform(0.5, 0.98))
    elif style < 0.6:
        field = hsv(rng, s=rng.uniform(0.1, 0.6), v=rng.uniform(0.35, 0.7))
        pa = hsv(rng, s=rng.uniform(0, 0.4), v=rng.uniform(0.75, 1.0))
        pb = hsv(rng, s=rng.uniform(0.2, 0.9), v=rng.uniform(0.05, 0.35))
    elif style < 0.8:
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


def board_plane(rng, th, stretch=1.0):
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
    bar_w = rng.uniform(16, 30)
    half = (FW - bar_w) / 2
    pw = half / 6
    tri = FH * rng.uniform(0.36, 0.46)
    point_tops = []
    for side in range(2):
        x_base = OX + side * (half + bar_w)
        for i in range(6):
            xa = x_base + i * pw
            col = th["pa"] if (i + side) % 2 == 0 else th["pb"]
            d.polygon([(xa + 1, OY), (xa + pw - 1, OY),
                       (xa + pw / 2, OY + tri)], fill=col + (255,))
            col2 = th["pb"] if (i + side) % 2 == 0 else th["pa"]
            d.polygon([(xa + 1, OY + FH), (xa + pw - 1, OY + FH),
                       (xa + pw / 2, OY + FH - tri)], fill=col2 + (255,))
            point_tops.append((xa + pw / 2, OY, 1))
            point_tops.append((xa + pw / 2, OY + FH, -1))
    # Bar band.
    d.rectangle([OX + half, OY, OX + half + bar_w, OY + FH],
                fill=shade(th["frame"], rng.uniform(0.8, 1.25)) + (255,))
    if rng.random() < 0.7:
        d.line([OX + half + bar_w / 2, OY, OX + half + bar_w / 2, OY + FH],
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
            cx, cy = OX + half + bar_w / 2, OY + FH * rng.uniform(0.2, 0.8)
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
    for _ in range(int(rng.integers(0, 3))):
        x = rng.uniform(0, W * 0.85)
        y = rng.choice([rng.uniform(0, H * 0.16), rng.uniform(H * 0.74, H * 0.94)])
        w, h = rng.uniform(55, 145), rng.uniform(28, 68)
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
    if rng.random() < 0.5:
        img = img.filter(ImageFilter.GaussianBlur(
            radius=float(rng.uniform(0.4, 1.5))))
    arr = np.asarray(img).astype(np.float32)
    arr += rng.standard_normal(arr.shape, dtype=np.float32) * rng.uniform(0, 6.5)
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
        return (240, 320) if rng.random() < 0.6 else (198, 352)
    if variant in ("diag", "small") and rng.random() < 0.3:
        return (288, 288)
    if variant == "broadcast":
        return (352, 198)
    return (320, 240) if rng.random() < 0.65 else (352, 198)


def geometry_for(rng, variant, W, H, split):
    shift = 3.0 if split == "heldout" else 0.0
    long_side = max(W, H)
    if variant == "diag":
        theta = rng.choice([-1, 1]) * (rng.uniform(13, 47) + shift)
        return dict(L=rng.uniform(0.52, 0.86) * W, theta=theta,
                    fore=rng.uniform(0.6, 0.98), far=rng.uniform(0.74, 0.98))
    if variant == "portrait":
        theta = 90 + rng.choice([-1, 1]) * rng.uniform(0, 27)
        return dict(L=rng.uniform(0.52, 0.86) * H, theta=theta,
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


def render(rng, variant, split="train"):
    """Return (arr uint8 HxWx3, quad or None, presence int)."""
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
        return arr, quad, 1
    if variant in POSITIVE:
        W, H = canvas_for(rng, variant)
        g = geometry_for(rng, variant, W, H, split)
        img = background(rng, W, H, th, overlay=(variant == "broadcast"))
        plane, pc = board_plane(rng, th)
        quad = quad_from(rng, W, H, **g)
        img = paste_board(img, plane, pc, quad, rng)
        img = foreground(rng, img)
        return photometric(rng, img), quad, 1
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
        return photometric(rng, img), None, 0
    if variant == "chess":
        plane, pc = chess_plane(rng)
        theta = rng.uniform(-50, 50) if rng.random() < 0.6 else rng.uniform(-8, 8)
        quad = quad_from(rng, W, H, L=rng.uniform(0.45, 0.8) * max(W, H),
                         theta=theta, fore=rng.uniform(0.55, 1.0) * 1.25,
                         far=rng.uniform(0.7, 1.0))
        img = paste_board(img, plane, pc, quad, rng)
        img = foreground(rng, img)
        return photometric(rng, img), None, 0
    if variant == "partial":
        plane, pc = board_plane(rng, th)
        g = geometry_for(rng, rng.choice(["diag", "club", "portrait", "sideon"]),
                         W, H, split)
        if rng.random() < 0.55:
            # Push center so at least one corner leaves the frame.
            cx = W / 2 + rng.choice([-1, 1]) * rng.uniform(0.28, 0.45) * W
            cy = H / 2 + rng.choice([-1, 1]) * rng.uniform(0.1, 0.35) * H
            quad = quad_from(rng, W, H, cx=cx, cy=cy, fit=False, **g)
            img = paste_board(img, plane, pc, quad, rng)
        else:
            quad = quad_from(rng, W, H, **g)
            img = paste_board(img, plane, pc, quad, rng)
            d = ImageDraw.Draw(img, "RGBA")
            q = np.array(quad)
            cx, cy = q.mean(axis=0)
            w = (q[:, 0].max() - q[:, 0].min()) * rng.uniform(0.55, 0.85)
            h = (q[:, 1].max() - q[:, 1].min()) * rng.uniform(0.55, 0.9)
            col = hsv(rng, s=rng.uniform(0.1, 0.8), v=rng.uniform(0.15, 0.9))
            d.rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2],
                        fill=col + (255,))
            for r_ in range(int(h // 14)):
                d.rectangle([cx - w / 2 + 8, cy - h / 2 + 8 + r_ * 14,
                             cx - w / 2 + 8 + rng.uniform(0.3, 0.85) * w,
                             cy - h / 2 + 13 + r_ * 14],
                            fill=(240, 240, 240, 200))
        img = foreground(rng, img)
        return photometric(rng, img), None, 0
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
        return photometric(rng, img), None, 0
    if variant == "stretched":
        plane, pc = board_plane(rng, th, stretch=rng.uniform(1.7, 2.1))
        quad = quad_from(rng, W, H, L=rng.uniform(0.75, 0.98) * W,
                         theta=rng.uniform(-25, 25),
                         fore=rng.uniform(0.32, 0.5), far=rng.uniform(0.8, 1.0))
        img = paste_board(img, plane, pc, quad, rng)
        img = foreground(rng, img)
        return photometric(rng, img), None, 0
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
