#!/usr/bin/env python3
"""Downstream per-point accuracy with v3 inference: manual vs auto corners.

Reads auto corners from a metrics-corners json produced by
eval_corners.py, then runs the iter3 eval harness warp and decoding
(raw and totals DP) with manual corners and with auto corners.
Frames are local only, never committed. No em dashes.
"""
import json
import os
import sys

sys.path.insert(0, os.path.expanduser("~/workspace/board-vision-sim-loop/iter3-eval"))
import eval_real as E  # noqa: E402

INFERENCE = os.path.expanduser(
    "~/workspace/board-vision-sim-loop/sim-prototype-v3/inference_v3.py")
MODEL = os.path.expanduser(
    "~/workspace/board-vision-sim-loop/sim-prototype-v3/model_v3.npz")


def main():
    corners_json = sys.argv[1] if len(sys.argv) > 1 else "metrics-corners-v4.json"
    out_json = sys.argv[2] if len(sys.argv) > 2 else "metrics-downstream-v4.json"
    with open(corners_json) as f:
        corner_result = json.load(f)
    auto_by_key = {}
    for pf in corner_result["per_frame"]:
        if pf["detected"]:
            auto_by_key[(pf["source_id"], pf["frame"])] = [
                tuple(c) for c in pf["auto_corners"]]
    rows = E.load_labels(E.DEFAULT_LABELS)
    rows = [r for r in rows
            if (r["source_id"], os.path.basename(r["frame_path"])) in auto_by_key]
    model = E.StripModel(INFERENCE, MODEL)
    result = {"corners_json": corners_json, "n_frames": len(rows),
              "model": MODEL, "inference": INFERENCE}
    for decode in ("raw", "dp"):
        manual = E.collect_predictions(rows, model, decode=decode)
        auto = E.collect_predictions(
            rows, model, decode=decode,
            corners_override=lambda row, corners: auto_by_key[
                (row["source_id"], os.path.basename(row["frame_path"]))])
        result[decode] = {"manual": E.evaluate(manual),
                          "auto": E.evaluate(auto)}
        for name, records in (("manual", manual), ("auto", auto)):
            s = E.summarize(records)
            print(decode, name, "exact", s["exact_count"], "/", s["n"],
                  "per_point", round(s["per_point"], 4),
                  "per_strip26", round(s["per_strip26"], 4),
                  "mean_corrections", round(s["mean_corrections"], 3),
                  "mean_abs_count_error", round(s["mean_abs_count_error"], 3),
                  "decline", round(s["decline_rate"], 3),
                  "confident_wrong", s["confident_wrong"])
    with open(out_json, "w") as f:
        json.dump(result, f, indent=1)
    print("wrote", out_json)


if __name__ == "__main__":
    main()
