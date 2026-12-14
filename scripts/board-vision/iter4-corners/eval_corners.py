#!/usr/bin/env python3
"""Evaluate a corner detector on the 73 labeled frames vs manual corners.

Usage: python3 eval_corners.py [detector_module_path] [out_json]
Default detector is corner_detect_v4.py in this directory. Pass the
iter3 corner_detect.py path to reproduce the baseline on 73 frames.
Frames are local only, never committed. No em dashes.
"""
import importlib.util
import json
import os
import sys
from collections import defaultdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.expanduser("~/workspace/board-vision-sim-loop/iter3-eval"))
import eval_real as E  # noqa: E402


def load_detector(path):
    spec = importlib.util.spec_from_file_location("detector", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def evaluate(detector_path):
    det = load_detector(detector_path)
    rows = E.load_labels(E.DEFAULT_LABELS)
    per_frame, errors = [], []
    for row in rows:
        manual, origin = E.resolve_corners(row)
        auto, score = det.detect_corners(row["frame_path"])
        if auto is None:
            per_frame.append({"source_id": row["source_id"],
                              "frame": os.path.basename(row["frame_path"]),
                              "detected": False})
            continue
        err = np.sqrt(((np.array(auto) - np.array(manual)) ** 2).sum(axis=1))
        errors.append(err)
        per_frame.append({
            "source_id": row["source_id"],
            "frame": os.path.basename(row["frame_path"]),
            "detected": True, "score": score,
            "manual_corners": [[float(x), float(y)] for x, y in manual],
            "auto_corners": [[float(x), float(y)] for x, y in auto],
            "corner_errors_px": [float(v) for v in err],
            "mean_corner_error_px": float(err.mean()),
            "side_errors_px": {
                "left": float(auto[0][0] - manual[0][0]),
                "top": float(auto[0][1] - manual[0][1]),
                "right": float(auto[1][0] - manual[1][0]),
                "bottom": float(auto[2][1] - manual[2][1]),
            },
        })
    errors = np.array(errors)
    by_source = defaultdict(list)
    for pf in per_frame:
        if pf["detected"]:
            by_source[pf["source_id"]].append(pf)
    per_source = {}
    for src, frames in sorted(by_source.items()):
        errs = np.array([f["corner_errors_px"] for f in frames])
        per_source[src] = {
            "n": len(frames),
            "mean_corner_error_px": float(errs.mean()),
            "median_corner_error_px": float(np.median(errs)),
            "frac_within_10px": float((errs <= 10).mean()),
            "frac_within_20px": float((errs <= 20).mean()),
            "mean_side_error_px": {
                side: float(np.mean([f["side_errors_px"][side] for f in frames]))
                for side in ("left", "top", "right", "bottom")},
        }
    return {
        "detector": detector_path,
        "n_frames": len(rows), "n_detected": int(len(errors)),
        "mean_corner_error_px": float(errors.mean()),
        "median_corner_error_px": float(np.median(errors)),
        "frac_corners_within_10px": float((errors <= 10).mean()),
        "frac_corners_within_20px": float((errors <= 20).mean()),
        "frac_corners_within_40px": float((errors <= 40).mean()),
        "frac_frames_mean_error_within_20px": float((errors.mean(axis=1) <= 20).mean()),
        "per_source": per_source,
        "per_frame": per_frame,
    }


if __name__ == "__main__":
    detector = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "corner_detect_v4.py")
    out = sys.argv[2] if len(sys.argv) > 2 else None
    result = evaluate(detector)
    summary = {k: v for k, v in result.items() if k != "per_frame"}
    print(json.dumps(summary, indent=1))
    if out:
        with open(out, "w") as f:
            json.dump(result, f, indent=1)
        print("wrote", out)
