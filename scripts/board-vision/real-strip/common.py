"""Rectification and per-point strip sampling that mirror the on-device reader."""
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data/board-vision"
CANVAS_W, CANVAS_H = 600, 500
BAR_RATIO = 0.08
STRIP_H, STRIP_W = 80, 16
WIDE_W = 24
WIDE_H = 96
WIDE_LEFT = (WIDE_W - STRIP_W) // 2

REAL_CORPUS_LABELS = ROOT / "scripts/board-vision/real-corpus/labels.jsonl"
PRISTINE_LABELS = ROOT / "scripts/board-vision/datasets/pristine22.jsonl"


def image_path(row):
    if "image" in row:
        return DATA / row["image"]
    return DATA / "frames" / row["source_id"] / f"frame_{int(row['timestamp_s']):05d}s.jpg"


def load_row_image(row):
    return np.asarray(Image.open(image_path(row)).convert("RGB"), dtype=np.float32)


def load_labels(path):
    rows = []
    for line in Path(path).read_text().splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("status") == "labeled" and row.get("points") is not None:
            rows.append(row)
    return rows


def _proj(corners):
    a, b, c, d = [np.asarray(p, np.float64) for p in corners]
    dx = a[0] - b[0] + c[0] - d[0]
    dy = a[1] - b[1] + c[1] - d[1]
    den = (b[0] - c[0]) * (d[1] - c[1]) - (d[0] - c[0]) * (b[1] - c[1])
    g = (dx * (d[1] - c[1]) - (d[0] - c[0]) * dy) / den
    h = ((b[0] - c[0]) * dy - dx * (b[1] - c[1])) / den
    return a, b, d, g, h


def rectify(img, corners, width=CANVAS_W, height=CANVAS_H):
    sh, sw = img.shape[:2]
    a, b, d, g, h = _proj(corners)
    xs = np.arange(width, dtype=np.float64) / (width - 1)
    ys = np.arange(height, dtype=np.float64) / (height - 1)
    gx, gy = np.meshgrid(xs, ys)
    den = g * gx + h * gy + 1
    px = ((b[0] - a[0] + g * b[0]) * gx + (d[0] - a[0] + h * d[0]) * gy + a[0]) / den
    py = ((b[1] - a[1] + g * b[1]) * gx + (d[1] - a[1] + h * d[1]) * gy + a[1]) / den
    sx = np.clip(px, 0, sw - 2).astype(np.float32)
    sy = np.clip(py, 0, sh - 2).astype(np.float32)
    ix = sx.astype(np.int32)
    iy = sy.astype(np.int32)
    fx = (sx - ix)[..., None]
    fy = (sy - iy)[..., None]
    top = img[iy, ix] * (1 - fx) + img[iy, ix + 1] * fx
    bot = img[iy + 1, ix] * (1 - fx) + img[iy + 1, ix + 1] * fx
    return (top * (1 - fy) + bot * fy).astype(np.float32)


def point_for_strip(n):
    col = n % 12
    return col + 13 if n < 12 else 12 - col


def strip_index_for_point(p):
    return (p - 13) if p >= 13 else (24 - p)


def _tap_indices(width, height, n_rows, n_cols, bar_ratio):
    cell = width * (1 - bar_ratio) / 12
    rows = np.arange(n_rows)
    cols = np.arange(n_cols)
    y = np.maximum(0.0, (rows - 3.5) * height / 144.0)
    out = {}
    for column in range(12):
        x = (column + 0.5) * cell + (bar_ratio * width if column >= 6 else 0)
        u = x + (cols - (n_cols - 1) / 2.0) * cell / 12.0
        taps = []
        for dy in (-1, 1):
            v = np.maximum(0, np.round(y + dy).astype(np.int32))
            for dx in (-1, 1):
                xx = np.clip(np.round(u + dx).astype(np.int32), 0, width - 1)
                taps.append((v, xx))
        out[column] = taps
    return out


_WIDE_TAPS = _tap_indices(CANVAS_W, CANVAS_H, WIDE_H, WIDE_W, BAR_RATIO)
_NARROW_TAPS = _tap_indices(CANVAS_W, CANVAS_H, STRIP_H, STRIP_W, BAR_RATIO)


def _sample(rect, taps, column, bottom):
    height = rect.shape[0]
    pairs = taps[column]
    acc = np.zeros((pairs[0][0].shape[0], pairs[0][1].shape[0], 3), dtype=np.float32)
    for v, xx in pairs:
        yy = (height - 1 - v) if bottom else v
        acc += rect[yy[:, None], xx[None, :]]
    return acc / 4.0


def wide_strip(rect, column, bottom, bar_ratio=BAR_RATIO):
    return _sample(rect, _WIDE_TAPS, column, bottom)


def narrow_strip(rect, column, bottom):
    return _sample(rect, _NARROW_TAPS, column, bottom)


def center_crop(wide):
    return wide[:STRIP_H, WIDE_LEFT:WIDE_LEFT + STRIP_W]


def count_input(wide, input_width=STRIP_W):
    left = (WIDE_W - input_width) // 2
    return wide[:STRIP_H, left:left + input_width]


def normalize_strip(rgb):
    out = np.empty((3, rgb.shape[0], rgb.shape[1]), dtype=np.float32)
    for k in range(3):
        ch = rgb[..., k]
        avg = ch.mean()
        sq = (ch * ch).mean()
        std = math.sqrt(max(324.0, sq - avg * avg))
        out[k] = (ch - avg) / std
    return out


def normalize_gray(rgb):
    luma = rgb[..., 0] * 0.299 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.114
    std = math.sqrt(max(324.0, float((luma * luma).mean() - luma.mean() ** 2)))
    return ((luma - luma.mean()) / std).astype(np.float32)[None]


def normalize_rgb_gray(rgb):
    out = np.empty((4, rgb.shape[0], rgb.shape[1]), dtype=np.float32)
    for k in range(3):
        ch = rgb[..., k]
        avg = float(ch.mean())
        std = math.sqrt(max(324.0, float((ch * ch).mean() - avg * avg)))
        out[k] = (ch - avg) / std
    luma = rgb[..., 0] * 0.299 + rgb[..., 1] * 0.587 + rgb[..., 2] * 0.114
    avg = float(luma.mean())
    std = math.sqrt(max(324.0, float((luma * luma).mean() - avg * avg)))
    out[3] = (luma - avg) / std
    return out


def wide_strips_for_row(rect):
    out = np.empty((24, WIDE_H, WIDE_W, 3), dtype=np.float32)
    for n in range(24):
        out[n] = wide_strip(rect, n % 12, n >= 12)
    return out


def labels_for_row(row):
    counts = np.array([abs(int(v)) for v in row["points"]], dtype=np.int64)
    signs = np.array([0 if int(v) == 0 else (1 if int(v) > 0 else -1) for v in row["points"]], dtype=np.int64)
    return counts, signs


def prepare_rows(path):
    items = []
    for row in load_labels(path):
        rect = rectify(load_row_image(row), row["corners"])
        wide = wide_strips_for_row(rect)
        counts, signs = labels_for_row(row)
        order = np.array([strip_index_for_point(p) for p in range(1, 25)], dtype=np.int64)
        items.append({
            "row": row,
            "rect": rect,
            "wide": wide[order],
            "counts": counts,
            "signs": signs,
            "source_id": row["source_id"],
            "timestamp_s": row.get("timestamp_s"),
        })
    return items
