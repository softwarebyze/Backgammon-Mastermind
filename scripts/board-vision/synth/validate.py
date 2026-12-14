#!/usr/bin/env python3
"""Validate synthetic label files and their images.

Checks that every row is internally consistent (15 checkers per side), that
geometry is sane, and that the referenced image exists at the stated size.

Usage:
    python validate.py data/board-vision/synth/train/labels-train-000.jsonl
    python validate.py data/board-vision/synth/train/*.jsonl --limit 500
"""
import argparse
import glob
import json
import os
import sys

from PIL import Image


def luma(rgb):
    r, g, b = rgb
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def check_row(row, base):
    errs = []
    img_rel = row.get("image")
    if not img_rel:
        return ["missing image path"], None
    path = img_rel if os.path.isabs(img_rel) else os.path.join(base, img_rel)
    if not os.path.exists(path):
        return [f"missing image: {path}"], None
    with Image.open(path) as im:
        if list(im.size) != list(row["image_size"]):
            errs.append(f"size {im.size} != label {row['image_size']}")

    pts = row.get("points")
    if not isinstance(pts, list) or len(pts) != 24:
        return ["points must be a 24-length list"], None
    light = sum(v for v in pts if v > 0)
    dark = -sum(v for v in pts if v < 0)
    if any(abs(v) > 15 for v in pts):
        errs.append("point count out of range")
    bar = row.get("bar", {})
    off = row.get("borne_off", row.get("off", {}))
    light += bar.get("positive", 0) + off.get("positive", 0)
    dark += bar.get("negative", 0) + off.get("negative", 0)
    if light != 15:
        errs.append(f"positive checkers {light} != 15")
    if dark != 15:
        errs.append(f"negative checkers {dark} != 15")

    corners = row.get("corners")
    if not corners or len(corners) != 4:
        errs.append("corners must have 4 points")
    else:
        w, h = row["image_size"]
        for x, y in corners:
            if not (-2 <= x <= w + 2 and -2 <= y <= h + 2):
                errs.append(f"corner out of bounds: {x},{y}")
        # non-degenerate quad (signed area)
        area = 0.0
        for i in range(4):
            x0, y0 = corners[i]
            x1, y1 = corners[(i + 1) % 4]
            area += x0 * y1 - x1 * y0
        if abs(area) < 1.0:
            errs.append("degenerate corner quad")

    pc, nc = row.get("positive_color"), row.get("negative_color")
    if isinstance(pc, list) and isinstance(nc, list):
        if not row.get("positive_is_lighter"):
            errs.append("positive_is_lighter must be true for synthetic rows")
        if luma(pc) < luma(nc):
            errs.append("positive checker is not the higher-luminance set")

    occ = row.get("occluded_points")
    if occ is not None:
        if not isinstance(occ, list):
            errs.append("occluded_points must be a list")
        else:
            for p in occ:
                if not isinstance(p, int) or not (1 <= p <= 24):
                    errs.append(f"occluded point out of range: {p}")
                elif pts[p - 1] == 0:
                    errs.append(f"occluded point {p} is empty")
    return errs, row


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("labels", nargs="+", help="label jsonl paths or globs")
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    paths = []
    for p in args.labels:
        paths.extend(sorted(glob.glob(p)))
    if not paths:
        print("no label files matched", file=sys.stderr)
        return 2

    bad = 0
    total = 0
    for path in paths:
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                total += 1
                if args.limit and total > args.limit:
                    break
                row = json.loads(line)
                errs, _ = check_row(row, os.path.dirname(path))
                if errs:
                    bad += 1
                    seed = row.get("seed")
                    print(f"{path}: seed={seed}: " + "; ".join(errs))
            if args.limit and total > args.limit:
                break
    print(f"checked {min(total, args.limit or total)} rows, {bad} bad")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
