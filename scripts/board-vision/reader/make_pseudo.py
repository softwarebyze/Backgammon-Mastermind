#!/usr/bin/env python3
"""Pseudo-label extra broadcast frames with the iteration-11 teacher.

The teacher is the v10 per-strip CNN plus the bar-aware totals DP (iteration 10
candidate config). For every frame it writes the DP counts, the per-point 17-way
strip probabilities remapped to the reader's signed-count classes, and a
confidence score. Frames whose board cannot be located near the source camera
are skipped.

    python scripts/board-vision/reader/make_pseudo.py \
        --frames data/board-vision/distill --out data/board-vision/distill

Writes pseudo.jsonl and pseudo-probs.npz in --out. Broadcast pixels stay local.
"""
import argparse
import glob
import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
DATA = os.path.join(REPO, "data", "board-vision")
MANIFEST = os.path.join(HERE, "..", "datasets", "pristine22.jsonl")
V10_DIR = os.path.join(HERE, "..", "sim-prototype-v10")
ITER3 = os.path.join(HERE, "..", "iter3-eval", "eval_real.py")
BAR_DP = os.path.join(HERE, "..", "iter10-bar", "bar_dp.py")
CORNER4 = os.path.join(HERE, "..", "iter4-corners", "corner_detect_v4.py")

COUNT_OFFSET = 15
N_CLASSES = 31


def quality_reason(row, min_confidence=0.35, require_conservation=True):
    """Return a rejection reason, or None when the teacher output is usable."""
    points = row.get("points") or []
    bar = row.get("bar") or {}
    borne_off = row.get("borne_off") or {}
    if len(points) != 24 or not isinstance(bar.get("positive"), int) or \
            not isinstance(bar.get("negative"), int) or \
            not isinstance(borne_off.get("positive", 0), int) or \
            not isinstance(borne_off.get("negative", 0), int):
        return "schema"
    if borne_off.get("positive", 0) or borne_off.get("negative", 0):
        return "borne_off"
    if require_conservation:
        positive = sum(v for v in points if v > 0) + bar["positive"]
        negative = sum(-v for v in points if v < 0) + bar["negative"]
        if positive != 15 or negative != 15:
            return "conservation"
    if float(row.get("confidence", 0.0)) < min_confidence:
        return "confidence"
    return None


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def expected_corners():
    out = {}
    for line in open(MANIFEST):
        if not line.strip():
            continue
        row = json.loads(line)
        if row.get("corners"):
            out[row["source_id"]] = np.asarray(row["corners"], dtype=np.float64)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--frames", default=os.path.join(DATA, "distill"))
    ap.add_argument("--out", default=os.path.join(DATA, "distill"))
    ap.add_argument("--min-score", type=float, default=60.0)
    ap.add_argument("--max-dist", type=float, default=150.0)
    ap.add_argument("--min-confidence", type=float, default=0.35)
    ap.add_argument("--no-conservation", action="store_true",
                    help="keep teacher outputs that do not total 15/15")
    args = ap.parse_args()

    sys.path.insert(0, V10_DIR)
    inf = __import__("inference_v10")
    it3 = _load("iter3_eval_real", ITER3)
    bar_dp = _load("iter10_bar_dp", BAR_DP)
    cd4 = _load("iter4_corner_detect", CORNER4)
    params = inf.load_params(os.path.join(V10_DIR, "model_v10.npz"))
    exp = expected_corners()

    rows = []
    probs_out = []
    skipped = []
    for src in sorted(exp):
        files = sorted(glob.glob(os.path.join(args.frames, src, "*.jpg")))
        for path in files:
            t = int(os.path.basename(path).split("_")[1].split("s")[0])
            corners, score, _ = cd4.detect_corners(path, return_info=True)
            corners = np.asarray(corners, dtype=np.float64)
            d = float(np.abs(corners - exp[src]).max())
            if score < args.min_score or d > args.max_dist:
                skipped.append({"image": path, "source_id": src, "t": t,
                                "reason": "corner_score" if score < args.min_score
                                else "corner_dist",
                                "score": round(float(score), 2),
                                "max_dist": round(d, 1)})
                continue
            arr = it3.warp_frame(path, corners.tolist())
            probs = inf.predict_probs(arr, params)                     # (28, 17)
            dp, chosen = bar_dp.decode_totals_dp_bar(probs, bar_dp.CANDIDATE_CONFIG)
            counts = [int(v) for v in dp[:28]]

            points = [0] * 24
            p31 = np.zeros((24, N_CLASSES), dtype=np.float32)
            conf = []
            for i in range(12):
                q = probs[i]
                points[12 + i] = counts[i]
                for c in range(-8, 9):
                    p31[12 + i, c + COUNT_OFFSET] = q[c + 8]
                conf.append(float(chosen[i]))
                q = probs[12 + i]
                points[11 - i] = counts[12 + i]
                for c in range(-8, 9):
                    p31[11 - i, c + COUNT_OFFSET] = q[c + 8]
                conf.append(float(chosen[12 + i]))
            bar = {"positive": max(0, min(15, counts[24])),
                   "negative": max(0, min(15, -counts[25]))}
            borne_off = {"positive": max(0, counts[26]),
                         "negative": max(0, -counts[27])}
            rows.append({"image": path, "source_id": src, "timestamp_s": t,
                         "corners": corners.tolist(), "points": points, "bar": bar,
                         "borne_off": borne_off,
                         "confidence": round(float(np.mean(conf)), 4),
                         "min_confidence": round(float(np.min(conf)), 4),
                         "corner_score": round(float(score), 2),
                         "corner_dist": round(d, 1)})
            reason = quality_reason(rows[-1], args.min_confidence,
                                    not args.no_conservation)
            if reason:
                skipped.append({"image": path, "source_id": src, "t": t,
                                "reason": reason,
                                "confidence": rows[-1]["confidence"],
                                "min_confidence": rows[-1]["min_confidence"],
                                "points": points, "bar": bar,
                                "borne_off": borne_off})
                rows.pop()
            else:
                probs_out.append(p31.astype(np.float16))

    os.makedirs(args.out, exist_ok=True)
    with open(os.path.join(args.out, "pseudo.jsonl"), "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    probs = np.stack(probs_out) if probs_out else np.empty(
        (0, 24, N_CLASSES), dtype=np.float16)
    np.savez_compressed(os.path.join(args.out, "pseudo-probs.npz"), probs=probs)
    with open(os.path.join(args.out, "pseudo-skipped.jsonl"), "w") as f:
        for r in skipped:
            f.write(json.dumps(r) + "\n")
    print(f"pseudo {len(rows)} skipped {len(skipped)}", flush=True)


if __name__ == "__main__":
    main()
