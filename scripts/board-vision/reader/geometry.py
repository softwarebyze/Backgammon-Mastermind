#!/usr/bin/env python3
"""Canonical board geometry: field rectification + fixed region boxes.

Every frame (synthetic or broadcast) is warped so its four inner-field corners
land on FIELD_DST. Because the layout is then identical for every image, the 24
point regions and the bar are fixed rectangles; the reader pools features from
those rectangles only.
"""
import numpy as np
from PIL import Image, ImageDraw

CANVAS_W, CANVAS_H = 480, 360
FX0, FY0, FX1, FY1 = 40.0, 36.0, 440.0, 324.0
FIELD_DST = [(FX0, FY0), (FX1, FY0), (FX1, FY1), (FX0, FY1)]
BAR_RATIO = 0.08
BAR_W = (FX1 - FX0) * BAR_RATIO
POINT_W = ((FX1 - FX0) - BAR_W) / 12.0
BAR_X0 = FX0 + 6.0 * POINT_W
BAR_X1 = BAR_X0 + BAR_W
YC = (FY0 + FY1) / 2.0
CANVAS_FILL = (96, 96, 96)

N_POINTS = 24
N_CLASSES = 31          # signed count -15..15, class index = count + 15
COUNT_OFFSET = 15
N_BAR_CLASSES = 16      # 0..15


def col_x0(col):
    """Left edge of point column 0..11 (0 is the far-left column)."""
    if col < 6:
        return FX0 + col * POINT_W
    return BAR_X1 + (col - 6) * POINT_W


def point_box(p):
    """Canonical (x0, y0, x1, y1) for point p in 1..24."""
    if p <= 12:
        col = 12 - p
        y0, y1 = YC, FY1
    else:
        col = p - 13
        y0, y1 = FY0, YC
    x0 = col_x0(col)
    return (x0, y0, x0 + POINT_W, y1)


def bar_box():
    return (BAR_X0, FY0, BAR_X1, FY1)


REGION_BOXES = [point_box(p) for p in range(1, N_POINTS + 1)] + [bar_box()]


def _coeffs(dst, src):
    a, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        a.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        b.append(u)
        a.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        b.append(v)
    return np.linalg.solve(np.asarray(a, float), np.asarray(b, float))


def warp_field(image_path, corners):
    """Warp a frame so its TL/TR/BR/BL field corners fill the canonical field."""
    im = Image.open(image_path).convert("RGB")
    coeffs = _coeffs(FIELD_DST, [tuple(map(float, c)) for c in corners])
    warped = im.transform((CANVAS_W, CANVAS_H), Image.PERSPECTIVE, coeffs,
                          resample=Image.BILINEAR)
    canvas = Image.new("RGB", (CANVAS_W, CANVAS_H), CANVAS_FILL)
    mask = Image.new("L", (CANVAS_W, CANVAS_H), 0)
    ImageDraw.Draw(mask).polygon([(round(x), round(y)) for x, y in FIELD_DST],
                                 fill=255)
    canvas.paste(warped, (0, 0), mask)
    return canvas
