"""On-the-fly point-strip renderer for regularizing the real-strip counter."""
import math

import numpy as np
from PIL import Image, ImageDraw

S = 4
W, H = 16, 80
SW, SH = W * S, H * S


def _shade(color, factor):
    return tuple(int(min(255, max(0, v * factor))) for v in color)


def synthetic_strip(rng, width=16, return_x=False):
    global W, SW
    W = width
    SW = W * S
    base = float(rng.uniform(20, 225))
    def color():
        b = float(rng.uniform(20, 225))
        return tuple(int(min(255, max(0, b + rng.uniform(-65, 65)))) for _ in range(3))
    img = Image.new("RGB", (SW, SH), color())
    draw = ImageDraw.Draw(img)
    rail = int(rng.uniform(0, 8) * S)
    if width == 24:
        x = float(rng.uniform(6.0, 17.0)) * S
    else:
        x = float(rng.uniform(width * 0.35, width * 0.65)) * S
    pitch = float(rng.uniform(10.0, 14.5)) * S
    heights = float(rng.uniform(45, 74)) * S
    bars = rng.random() < 0.08
    if not bars:
        tri = [color(), color()]
        for col in (-1, 0, 1):
            p = x + col * pitch
            tipx = p + float(rng.uniform(-4, 4))
            draw.polygon([(p - pitch / 2, rail), (p + pitch / 2, rail), (tipx, heights)], fill=tri[col % 2])
    draw.rectangle([0, 0, SW, rail], fill=color())
    if rail and rng.random() < 0.5:
        draw.rectangle([0, max(0, rail - 1), SW, rail + 1], fill=color())
    if rng.random() < 0.25:
        y = int(rng.uniform(52, 80) * S)
        draw.rectangle([0, y, SW, y + int(rng.uniform(2, 10))], fill=color())
    target = 0
    for col in (-1, 1, 0):
        c = color()
        count = int(rng.choice([0, 0, 0, 1, 2, 2, 3, 3, 4, 4, 5, 5, 6]))
        if bars and col == 0:
            count = int(rng.choice([0, 0, 0, 1, 2]))
        rx = float(rng.uniform(0.36, 0.54)) * pitch
        ry = rx * float(rng.uniform(0.78, 1.20))
        rim = float(rng.uniform(0.04, 0.16))
        y = rail + ry + float(rng.uniform(-2, 4))
        if bars:
            y += float(rng.uniform(0, 38)) * S
        drawn = 0
        for _ in range(count):
            if y > (H - 3) * S:
                break
            cx = round(x + pitch * col + float(rng.uniform(-0.042, 0.042)) * pitch)
            cy = round(y)
            ax, ay = max(1, round(rx)), max(1, round(ry))
            draw.ellipse([cx - ax + int(rng.integers(0, 6)), cy - ay + int(rng.integers(1, 7)),
                          cx + ax + int(rng.integers(0, 6)), cy + ay + int(rng.integers(1, 7))],
                         fill=_shade(c, float(rng.uniform(0.08, 0.6))))
            draw.ellipse([cx - ax, cy - ay, cx + ax, cy + ay], fill=_shade(c, float(rng.uniform(0.82, 1.15))))
            if rng.random() < 0.72:
                outline = [_shade(c, float(rng.uniform(0.35, 0.8))),
                           _shade(c, 1.65), color()][int(rng.integers(0, 3))]
                draw.ellipse([cx - ax, cy - ay, cx + ax, cy + ay], outline=outline,
                             width=max(1, int(rx * rim)))
            if rng.random() < 0.38:
                r = float(rng.uniform(0.5, 0.84))
                draw.ellipse([cx - int(rx * r), cy - int(ry * r), cx + int(rx * r), cy + int(ry * r)],
                             outline=_shade(c, float(rng.uniform(0.6, 1.45))), width=2)
            drawn += 1
            y += ry * float(rng.uniform(1.89, 2.15))
        if col == 0:
            target = drawn
    if rng.random() < 0.22:
        size = int(rng.uniform(3.0, 5.2) * S)
        dx = int(rng.integers(4 * S, (W - 4) * S))
        dy = int(rng.integers(3 * S, (H - 4) * S))
        face = color()
        draw.rounded_rectangle([dx, dy, dx + size, dy + size], radius=max(2, size // 5),
                               fill=face, outline=_shade(face, 0.45), width=2)
        pips = int(rng.integers(1, 7))
        for i in range(pips):
            px = dx + size * (0.3 if i % 2 == 0 else 0.7)
            py = dy + size * (0.25 + 0.5 * ((i // 2) / max(1, (pips - 1) // 2 or 1)))
            r = max(2, size // 12)
            draw.ellipse([px - r, py - r, px + r, py + r], fill=_shade(face, 0.25))
    img = img.resize((W, H), Image.BILINEAR)
    arr = np.asarray(img, dtype=np.float32)
    if return_x:
        return arr, target, x / S
    return arr, target
