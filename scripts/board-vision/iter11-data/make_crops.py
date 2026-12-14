#!/usr/bin/env python3
"""Board crops with canonical tick grid for labeling. Local only.
Usage: make_crops.py SID x0 y0 x1 y1  (inner field rect estimate)
Ticks: point centers at field fractions: left half centers
(0.5..5.5)/13? Canonical iter9: centers 38+22i and 188+22i in 336
wide warp, bar 168, field 24..312. So fraction=(c-24)/288.
"""
import os, sys
from PIL import Image, ImageDraw
sid = sys.argv[1]; x0, y0, x1, y1 = [float(v) for v in sys.argv[2:6]]
DATA = "/home/hatch/workspace/board-vision-sim-loop/data"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "overlays")
os.makedirs(OUT, exist_ok=True)
centers = [38+22*i for i in range(6)] + [188+22*i for i in range(6)]
fracs = [(c-24)/288 for c in centers]
for fn in sorted(os.listdir(f"{DATA}/{sid}")):
    im = Image.open(f"{DATA}/{sid}/{fn}").convert("RGB")
    crop = im.crop((int(x0), int(y0), int(x1), int(y1)))
    crop = crop.resize((crop.width*2, crop.height*2), Image.LANCZOS)
    d = ImageDraw.Draw(crop)
    for i, f in enumerate(fracs):
        x = f*crop.width
        d.line([(x, 0), (x, 60)], fill=(255, 0, 0), width=3)
        d.line([(x, crop.height-60), (x, crop.height)], fill=(255, 0, 0), width=3)
        d.text((x-8, 62), str(i+1), fill=(255, 0, 0))
        d.text((x-8, crop.height-82), str(i+1), fill=(255, 0, 0))
    bx = (168-24)/288*crop.width
    d.line([(bx, 0), (bx, crop.height)], fill=(0, 200, 0), width=2)
    out = f"{OUT}/crop_{sid}_{fn}"
    crop.save(out, quality=90)
    print(out, crop.size)
