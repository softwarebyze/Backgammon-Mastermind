#!/usr/bin/env python3
"""Africa Open sign check from actual frames. No model used.

Two Africa sources carry opposite positive assignments, both with
positive_is_lighter true:
  d6rmNTK5zH8 (iter2): positive=green, negative=orange
  qmzJObOuKb4 (iter9): positive=orange, negative=green
Segment checker pixels inside the labeled inner-field rect by hue
(green/teal vs orange/amber), then compare luminance distributions.
Also per-connected-component medians so a few specular highlights
cannot drive the result. No em dashes.
"""
import colorsys, json, os
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
LABELS = "/home/hatch/workspace/goals/backgammon-mastermind-board-scanner/hidden_files/real-eval-labels.jsonl"
rows = [json.loads(l) for l in open(LABELS)]
rows = [r for r in rows if r.get("status") == "labeled"
        and r["source_id"] in ("qmzJObOuKb4", "d6rmNTK5zH8")]

def stats(vals):
    v = np.asarray(vals, dtype=float)
    return {"n_px": int(len(v)), "median": round(float(np.median(v)), 1),
            "mean": round(float(v.mean()), 1),
            "p25": round(float(np.percentile(v, 25)), 1),
            "p75": round(float(np.percentile(v, 75)), 1)}

out = {"method": "hue segmentation inside labeled inner-field rect; "
                 "green hue 90-190deg, orange hue 5-55deg, both "
                 "saturation>0.35 and value>0.25 (HSV); luminance "
                 "Rec709 Y=0.2126R+0.7152G+0.0722B on 0-255; "
                 "components >=800px, per-component median Y",
       "frames": []}
for r in rows:
    im = np.asarray(Image.open(r["frame_path"]).convert("RGB")).astype(float)
    (x0, y0), (x1, _), (_, y1), _ = r["board_corners_px"]
    crop = im[int(y0):int(y1), int(x0):int(x1)]
    R, G, B = crop[..., 0]/255, crop[..., 1]/255, crop[..., 2]/255
    mx, mn = crop.max(2)/255, crop.min(2)/255
    d = mx - mn
    hue = np.zeros_like(mx)
    m = d > 1e-6
    # standard hue in degrees
    idx = m & (mx == R); hue[idx] = (60*((G-B)[idx]/d[idx]) + 360) % 360
    idx = m & (mx == G); hue[idx] = 60*((B-R)[idx]/d[idx]) + 120
    idx = m & (mx == B); hue[idx] = 60*((R-G)[idx]/d[idx]) + 240
    sat = np.where(mx > 0, d/np.maximum(mx, 1e-9), 0)
    Y = 0.2126*crop[..., 0] + 0.7152*crop[..., 1] + 0.0722*crop[..., 2]
    Y601 = 0.299*crop[..., 0] + 0.587*crop[..., 1] + 0.114*crop[..., 2]
    base = (sat > 0.35) & (mx > 0.25)
    masks = {"green": base & (hue >= 90) & (hue <= 190),
             "orange": base & (hue >= 5) & (hue <= 55)}
    rec = {"source_id": r["source_id"], "frame": os.path.basename(r["frame_path"]),
           "timestamp_s": r["timestamp_in_video_s"],
           "labeled_positive_color": r["positive_color"],
           "positive_is_lighter": r.get("positive_is_lighter")}
    for name, mask in masks.items():
        lab, n = ndimage.label(mask)
        comp_medians, comp_rgb = [], []
        for i in range(1, n+1):
            cm = lab == i
            if cm.sum() >= 800:
                comp_medians.append(float(np.median(Y[cm])))
                comp_rgb.append([round(float(np.median(crop[..., c][cm])), 1)
                                 for c in range(3)])
        rec[name] = {"Y709": stats(Y[mask]), "Y601_median":
                     round(float(np.median(Y601[mask])), 1),
                     "median_rgb": [round(float(np.median(crop[..., c][mask])), 1)
                                    for c in range(3)],
                     "components_ge800px": len(comp_medians),
                     "component_median_Y709": [round(v, 1) for v in sorted(comp_medians)],
                     "component_median_of_medians_Y709":
                         round(float(np.median(comp_medians)), 1) if comp_medians else None,
                     "component_median_rgb": comp_rgb}
    rec["green_minus_orange_median_Y709"] = round(
        rec["green"]["Y709"]["median"] - rec["orange"]["Y709"]["median"], 1)
    out["frames"].append(rec)
    print(r["source_id"], r["timestamp_in_video_s"],
          "pos=", r["positive_color"],
          "greenYmed", rec["green"]["Y709"]["median"], rec["green"]["median_rgb"],
          "orangeYmed", rec["orange"]["Y709"]["median"], rec["orange"]["median_rgb"],
          "diff", rec["green_minus_orange_median_Y709"],
          "comp med-of-med green", rec["green"]["component_median_of_medians_Y709"],
          "orange", rec["orange"]["component_median_of_medians_Y709"])
json.dump(out, open(os.path.join(HERE, "africa-sign-evidence.json"), "w"), indent=1)
print("wrote africa-sign-evidence.json")
