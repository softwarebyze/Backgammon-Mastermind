#!/usr/bin/env python3
"""Iteration 5 perspective quad evaluation on synthetic tilt of real frames.

No labeled tilted frames exist (all 77 manual quads are axis-aligned
broadcast frames), so this applies two known perspective warps to one
labeled frame per source (22 tilted images), transforms the manual
corners by the same homography, and compares:

- manual transformed corners (warp ceiling on tilted image)
- iter4/5 axis-aligned rectangle detector on the tilted image
- quad detector (rect init plus quad pattern search) on the tilted image

Corner error vs transformed manual corners and downstream v4 model,
totals DP, decline 0.6. Also runs the quad detector on the untilted
subset to check it does not regress axis-aligned frames. Synthetic
tilt of real frames measures tilt recovery under interpolation and
background fill; it is not real phone-photo accuracy. Tilted images
are written to /tmp only, frames never committed. No em dashes.
"""
import json
import os
import sys
import time

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser("~/workspace/board-vision-sim-loop/iter3-eval"))
import eval_real as E  # noqa: E402
import corner_detect_v5 as C  # noqa: E402
import quad_detect as Q  # noqa: E402

TILTS = {
    # dst image corners as fractions of (W, H), TL TR BR BL
    "tilt_mild": [(0.06, 0.05), (0.90, 0.10), (0.97, 0.95), (0.03, 0.90)],
    "tilt_strong": [(0.14, 0.10), (0.84, 0.02), (0.95, 0.92), (0.05, 0.98)],
}
OUT_DIR = "/tmp/iter5-tilt"


def homography(src, dst):
    """3x3 H mapping src points to dst points (4 correspondences)."""
    A, b = [], []
    for (x, y), (u, v) in zip(src, dst):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    h = np.linalg.solve(np.array(A, float), np.array(b, float))
    return np.array([[h[0], h[1], h[2]], [h[3], h[4], h[5]], [h[6], h[7], 1.0]])


def apply_h(H, pts):
    pts = np.asarray(pts, float)
    p = np.hstack([pts, np.ones((len(pts), 1))]) @ H.T
    return p[:, :2] / p[:, 2:3]


def downstream(records):
    s = E.summarize(records, decline_threshold=0.6)
    return {k: s[k] for k in ("n", "exact_count", "per_point", "mean_corrections",
                              "decline_rate", "confident_wrong")}


def predict_one(model, row, image_path, corners):
    arr = E.warp_frame(image_path, corners)
    probs = E.probs_to_label_space(model.predict_probs(arr), E.sign_for_row(row))
    counts, chosen = E.decode_totals_dp(probs)
    return {"source_id": row["source_id"], "frame": os.path.basename(image_path),
            "pred": counts, "truth": E.label_strips(row), "chosen_prob": chosen}


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    rows = E.load_labels(E.DEFAULT_LABELS)
    sources = sorted({r["source_id"] for r in rows})
    subset = [next(r for r in rows if r["source_id"] == s) for s in sources]
    model = E.StripModel(
        os.path.expanduser("~/workspace/board-vision-sim-loop/sim-prototype-v4/inference_v4.py"),
        os.path.expanduser("~/workspace/board-vision-sim-loop/sim-prototype-v4/model_v4.npz"))
    per_frame = []
    groups = {}
    t0 = time.time()

    def add(group, name, record, corner_err):
        g = groups.setdefault(group, {}).setdefault(
            name, {"records": [], "corner_errs": []})
        g["records"].append(record)
        if corner_err is not None:
            g["corner_errs"].append(corner_err)

    # Untilted subset: rect vs quad vs manual
    for row in subset:
        manual, _ = E.resolve_corners(row)
        frame = C._Frame(row["frame_path"])
        rect, _ = C.detect_corners(frame)
        quad, _ = Q.detect_quad(frame)
        for name, corners in (("manual", manual), ("rect", rect), ("quad", quad)):
            err = None
            if name != "manual":
                err = np.sqrt(((np.array(corners) - np.array(manual)) ** 2).sum(axis=1))
            add("untilted", name, predict_one(model, row, row["frame_path"], corners), err)
        per_frame.append({"source_id": row["source_id"], "tilt": "untilted",
                          "frame": os.path.basename(row["frame_path"]),
                          "manual": manual, "rect": rect, "quad": quad})
        print("untilted", row["source_id"], f"{time.time() - t0:.0f}s", flush=True)

    # Tilted variants
    for tilt_name, fracs in TILTS.items():
        for row in subset:
            im = Image.open(row["frame_path"]).convert("RGB")
            W, Hh = im.size
            src = [(0, 0), (W, 0), (W, Hh), (0, Hh)]
            dst = [(fx * W, fy * Hh) for fx, fy in fracs]
            H = homography(src, dst)
            coeffs = E.perspective_coeffs(dst, src)
            tilted = im.transform((W, Hh), Image.PERSPECTIVE, coeffs,
                                  resample=Image.BILINEAR, fillcolor=(110, 96, 74))
            out_path = os.path.join(
                OUT_DIR, f"{tilt_name}_{row['source_id']}_{os.path.basename(row['frame_path'])}")
            tilted.save(out_path, quality=92)
            manual, _ = E.resolve_corners(row)
            manual_t = [tuple(p) for p in apply_h(H, manual)]
            frame = C._Frame(out_path)
            rect, _ = C.detect_corners(frame)
            quad, _ = Q.detect_quad(frame)
            for name, corners in (("manual", manual_t), ("rect", rect), ("quad", quad)):
                err = None
                if name != "manual":
                    err = np.sqrt(((np.array(corners) - np.array(manual_t)) ** 2).sum(axis=1))
                add(tilt_name, name, predict_one(model, row, out_path, corners), err)
            per_frame.append({"source_id": row["source_id"], "tilt": tilt_name,
                              "frame": os.path.basename(row["frame_path"]),
                              "manual": manual_t, "rect": rect, "quad": quad})
            print(tilt_name, row["source_id"], f"{time.time() - t0:.0f}s", flush=True)

    summary = {}
    for group, names in groups.items():
        summary[group] = {}
        for name, g in names.items():
            entry = {"downstream": downstream(g["records"])}
            if g["corner_errs"]:
                errs = np.concatenate(g["corner_errs"])
                entry["corner"] = {"mean_px": float(errs.mean()),
                                   "median_px": float(np.median(errs)),
                                   "within_20px": float((errs <= 20).mean())}
            summary[group][name] = entry
            print(group, name, json.dumps(entry), flush=True)
    # Pooled tilted
    pooled = {}
    for name in ("manual", "rect", "quad"):
        recs = sum((groups[t][name]["records"] for t in TILTS), [])
        entry = {"downstream": downstream(recs)}
        errs = [e for t in TILTS for e in groups[t][name]["corner_errs"]]
        if errs:
            errs = np.concatenate(errs)
            entry["corner"] = {"mean_px": float(errs.mean()),
                               "median_px": float(np.median(errs)),
                               "within_20px": float((errs <= 20).mean())}
        pooled[name] = entry
        print("tilted_pooled", name, json.dumps(entry), flush=True)

    out = {"subset": "first labeled frame per source, 11 frames",
           "tilts": TILTS, "summary": summary, "tilted_pooled": pooled,
           "runtime_s": time.time() - t0}
    with open(os.path.join(HERE, "metrics-perspective-iter5.json"), "w") as f:
        json.dump(out, f, indent=1)
    with open(os.path.join(HERE, "per-frame-perspective-iter5.jsonl"), "w") as f:
        for pf in per_frame:
            f.write(json.dumps({k: ([[float(x), float(y)] for x, y in v]
                                     if isinstance(v, list) else v)
                                for k, v in pf.items()}) + "\n")
    print("wrote metrics-perspective-iter5.json")


if __name__ == "__main__":
    main()
