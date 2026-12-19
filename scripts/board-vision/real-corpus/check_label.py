#!/usr/bin/env python3
"""Draw corners, point columns, and labels on a frame for visual QA."""
import argparse
import json
import os

from PIL import Image, ImageDraw, ImageFont

import sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "reader"))
import geometry as G


def load_homography(dst, src):
    return G._coeffs(dst, src)


def map_pt(c, x, y):
    a, b, c0, d, e, f, g, h = c
    w = g * x + h * y + 1.0
    return ((a * x + b * y + c0) / w, (d * x + e * y + f) / w)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("labels")
    ap.add_argument("--data-root", default="data/board-vision")
    ap.add_argument("--out-dir", default="/tmp/bv-scrape/qa")
    ap.add_argument("--only", default="", help="source_id@timestamp")
    args = ap.parse_args()
    os.makedirs(args.out_dir, exist_ok=True)
    rows = [json.loads(l) for l in open(args.labels) if l.strip()]
    for row in rows:
        tag = f"{row['source_id']}@{int(row['timestamp_s'])}"
        if args.only and tag != args.only:
            continue
        img = Image.open(os.path.join(args.data_root, row["image"])).convert("RGB")
        d = ImageDraw.Draw(img)
        corners = row["corners"]
        d.polygon([tuple(c) for c in corners], outline=(0, 255, 0), width=3)
        # map canonical region centers to source coords via inverse: solve src->canon then use inverse matrix
        inv = G._coeffs(G.FIELD_DST, [tuple(map(float, c)) for c in corners])  # canonical -> source
        # point columns: draw center line + label
        for p in range(1, 25):
            x0, y0, x1, y1 = G.point_box(p)
            cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
            px, py = map_pt(inv, cx, cy)
            v = row["points"][p - 1]
            color = (255, 255, 0) if v > 0 else ((0, 255, 255) if v < 0 else (160, 160, 160))
            r = 6
            d.ellipse([px - r, py - r, px + r, py + r], outline=color, width=2)
            d.text((px + 8, py - 8), f"{p}:{v:+d}" if v else f"{p}:0", fill=color)
        for name, (bx0, by0, bx1, by1) in [("bar", G.bar_box())]:
            for (cx, cy, key) in [((bx0 + bx1) / 2, G.FY0 + 40, "positive"),
                                  ((bx0 + bx1) / 2, G.FY1 - 40, "negative")]:
                px, py = map_pt(inv, cx, cy)
                d.text((px - 20, py), str(row["bar"][key]), fill=(255, 128, 0))
        small = img.copy()
        small.thumbnail((1600, 1600))
        out = os.path.join(args.out_dir, tag.replace("@", "_") + ".jpg")
        small.save(out, quality=88)
        print(out)


if __name__ == "__main__":
    main()
