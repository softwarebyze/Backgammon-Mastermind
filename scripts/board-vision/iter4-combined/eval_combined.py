#!/usr/bin/env python3
"""Iteration 4 combined eval: v4 model + iter4 auto corners, corrected labels.
Manual vs auto corners, totals DP, decline 0.6. Frames local only. No em dashes."""
import json, os, sys
sys.path.insert(0, os.path.expanduser("~/workspace/board-vision-sim-loop/iter3-eval"))
sys.path.insert(0, os.path.expanduser("~/workspace/board-vision-sim-loop/iter4-corners"))
import eval_real as E
import corner_detect_v4 as C

rows = E.load_labels(E.DEFAULT_LABELS)
print("labeled rows", len(rows))
auto = {}
for r in rows:
    corners, score, info = C.detect_corners(r["frame_path"], return_info=True)
    auto[(r["source_id"], os.path.basename(r["frame_path"]))] = [tuple(c) for c in corners]
print("auto corners detected", len(auto), "/", len(rows))
model = E.StripModel(os.path.expanduser("~/workspace/board-vision-sim-loop/sim-prototype-v4/inference_v4.py"),
                     os.path.expanduser("~/workspace/board-vision-sim-loop/sim-prototype-v4/model_v4.npz"))
out = {"n": len(rows), "model": "v4 tempered T=1.46", "decode": "totals DP", "decline": 0.6}
for name, override in (("manual", None),
                       ("auto_v4", lambda row, corners: auto[(row["source_id"], os.path.basename(row["frame_path"]))])):
    recs = E.collect_predictions(rows, model, decode="dp", corners_override=override)
    s = E.summarize(recs)
    out[name] = {k: s[k] for k in ("exact_count","n","per_point","mean_corrections","mean_abs_count_error","decline_rate","confident_wrong")}
    print(name, out[name])
    with open(os.path.expanduser(f"~/workspace/board-vision-sim-loop/iter4-combined/per-frame-v4-{name}-77.jsonl"), "w") as f:
        for r in recs: f.write(json.dumps(E.record_to_jsonable(r))+"\n")
with open(os.path.expanduser("~/workspace/board-vision-sim-loop/iter4-combined/metrics-combined-77.json"), "w") as f:
    json.dump(out, f, indent=1)
