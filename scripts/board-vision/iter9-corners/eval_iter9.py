#!/usr/bin/env python3
"""Iter9 evaluation: real corner set, downstream v8, gate check.

Methods compared:
- old_auto: iter6 Hough quad pipeline on the original frame
  (iter8 pipeline unchanged, landscape assumption).
- old_auto_rot: same pipeline after orientation normalization
  (portrait frames rotated 90 degrees clockwise), corners mapped back.
- cnn: simulation-trained corner CNN on the original frame.
- cnn_rect: axis-aligned bounding rectangle of the CNN quad, in
  canonical order by nearest corner assignment.
- gate: cnn_rect when CNN quad nonrectangularity <= 0.009 else cnn
  quad. Threshold fixed from iter7 synthetic LOSO, not tuned here.
- manual: labeled corners (downstream reference, tilted n=3 only).

Downstream uses frozen v8 (iter8-train/model_v8.npz with
sim-prototype-v8/inference_v8.py), totals DP, decline min chosen
prob below 0.6, confident wrong is not declined and not exact.
Expanded94 is a development set in part and is flagged as such.
Frames local only, never committed. No em dashes.
"""
import json
import os
import sys
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "iter3-eval"))
sys.path.insert(0, os.path.join(ROOT, "iter6-corners"))
import eval_real as E  # noqa: E402
from corner_cnn import CornerCNN, detect_corners_cnn  # noqa: E402
from detect_reranker import detect_reranker  # noqa: E402
from refine import refine_quad  # noqa: E402

GATE_THRESHOLD = 0.009
EXPANDED_SOURCES = {
    "PPu38oxZNaE", "cKO7bBCb7II", "rACn3XKLOMM", "6KkgZf582ro",
    "a-NjHUOIo8w", "41aNoSehfZw", "Ow_-WNcpLKo", "d6rmNTK5zH8",
    "b8Ncyz-tht0", "DZvi938AG-k", "7KmvYPa0kus", "spW1KHxS2lU",
    "5iOq4qCi-mM", "wikimedia-commons"}


def corner_err(corners, ref):
    return float(np.sqrt(((np.array(corners, float)
                            - np.array(ref, float)) ** 2).sum(axis=1)).mean())


def nonrectangularity(quad):
    q = np.array(quad, float)
    width = (np.linalg.norm(q[1] - q[0]) + np.linalg.norm(q[2] - q[3])) / 2
    height = (np.linalg.norm(q[3] - q[0]) + np.linalg.norm(q[2] - q[1])) / 2
    c = q.mean(axis=0)
    # Axis-aligned rect in canonical orientation is not well defined
    # for portrait quads; use the iter8 definition (rect around
    # centroid with mean edge lengths) for comparability.
    rect_q = np.array([c + [-width / 2, -height / 2], c + [width / 2, -height / 2],
                       c + [width / 2, height / 2], c + [-width / 2, height / 2]])
    return float(np.sqrt(((q - rect_q) ** 2).sum(axis=1)).mean() / width)


def rect_approx(quad):
    """Best axis-aligned rectangle approximation in canonical order.

    Fits the rectangle (in the quad's own orientation frame, defined
    by the mean long-edge direction) that shares centroid and mean
    edge lengths. This is the rect alternative for the gate: same
    center and size, perspective removed.
    """
    q = np.array(quad, float)
    c = q.mean(axis=0)
    u = ((q[1] - q[0]) + (q[2] - q[3])) / 2
    v = ((q[3] - q[0]) + (q[2] - q[1])) / 2
    width, height = np.linalg.norm(u), np.linalg.norm(v)
    uh, vh = u / width, v / height
    rect = [c - uh * width / 2 - vh * height / 2,
            c + uh * width / 2 - vh * height / 2,
            c + uh * width / 2 + vh * height / 2,
            c - uh * width / 2 + vh * height / 2]
    return [tuple(p) for p in rect]


def old_auto(path, rotate=False):
    from quad_candidates import detect_quad_candidates
    if not rotate:
        corners, score, info = detect_quad_candidates(path, return_info=True)
        return corners, info["rect_corners"]
    im = Image.open(path)
    W, H = im.size
    if W >= H:
        return old_auto(path, rotate=False)
    rot = "/tmp/iter9_rot.jpg"
    im.transpose(Image.ROTATE_270).save(rot, quality=95)
    corners, score, info = detect_quad_candidates(rot, return_info=True)
    # Rotated coords (x', y') came from original (x, y) = (y', H-1-x').
    back = lambda cs: [(float(y), float(H - 1 - x)) for x, y in cs]  # noqa: E731
    return back(corners), back(info["rect_corners"])


def agg_downstream(recs):
    n = len(recs)
    if n == 0:
        return {"frames": 0}
    exact = sum(1 for r in recs if r["pred"][:26] == r["truth"][:26])
    pp = sum(1 for r in recs for i in range(24)
             if r["pred"][i] == r["truth"][i]) / (24 * n)
    corr = sum(sum(1 for i in range(26) if r["pred"][i] != r["truth"][i])
               for r in recs) / n
    decline = sum(1 for r in recs if min(r["chosen_prob"][:26]) < 0.6)
    cw = sum(1 for r in recs if min(r["chosen_prob"][:26]) >= 0.6
             and r["pred"][:26] != r["truth"][:26])
    return {"frames": n, "exact": f"{exact}/{n}", "per_point": round(pp, 4),
            "mean_corrections": round(corr, 2), "decline": f"{decline}/{n}",
            "confident_wrong": cw}


def agg_corners(errs):
    e = np.array(errs, float)
    return {"n": int(len(e)), "mean_px": round(float(e.mean()), 1),
            "median_px": round(float(np.median(e)), 1),
            "p90_px": round(float(np.percentile(e, 90)), 1),
            "max_px": round(float(e.max()), 1),
            "within_25px": int((e < 25).sum()),
            "within_50px": int((e < 50).sum())}


def main():
    model_cnn = CornerCNN.load(os.path.join(HERE, "model_corners_iter9.npz"))
    v8 = E.StripModel(os.path.join(ROOT, "iter8-train", "sim-prototype-v8",
                                   "inference_v8.py"),
                      os.path.join(ROOT, "iter8-train", "model_v8.npz"))

    def predict(row, path, corners):
        arr = E.warp_frame(path, corners)
        probs = E.probs_to_label_space(v8.predict_probs(arr),
                                       E.sign_for_row(row))
        counts, chosen = E.decode_totals_dp(probs)
        return counts.tolist(), [round(float(x), 4) for x in chosen]

    # ---- real corner set (10 frames, 6 sources)
    corner_rows = [json.loads(l) for l in
                   open(os.path.join(HERE, "corner-labels-iter9.jsonl"))]
    corner_rows = [r for r in corner_rows
                   if r["corner_status"] != "corner_quarantined"]
    labels = [json.loads(l) for l in open(os.path.expanduser(
        "~/workspace/goals/backgammon-mastermind-board-scanner/"
        "hidden_files/real-eval-labels.jsonl"))]
    labeled = {(r["source_id"], os.path.basename(r["frame_path"])): r
               for r in labels if r.get("status") == "labeled"}

    records = []
    for r in corner_rows:
        path, manual = r["frame_path"], r["board_corners_px"]
        t0 = time.time()
        cnn_corners, peaks, size = detect_corners_cnn(model_cnn, path)
        cnn_time = time.time() - t0
        rect = rect_approx(cnn_corners)
        nonrect = nonrectangularity(cnn_corners)
        gate_corners = cnn_corners if nonrect > GATE_THRESHOLD else rect
        rerank_corners, rerank_info, _ = detect_reranker(path)
        rerank_refined, _ = refine_quad(path, rerank_corners)
        cnn_refined, _ = refine_quad(path, cnn_corners)
        methods = {"manual": manual, "cnn": cnn_corners, "cnn_rect": rect,
                   "gate": gate_corners, "reranker": rerank_corners,
                   "reranker_refined": rerank_refined,
                   "cnn_refined": cnn_refined}
        # Old detector is slow; run once per frame, both orientations.
        t0 = time.time()
        try:
            old_q, old_r = old_auto(path, rotate=False)
            methods["old_auto_quad"] = old_q
            methods["old_auto_rect"] = old_r
        except Exception as exc:  # noqa: BLE001
            methods["old_auto_quad"] = None
            print("old_auto fail", r["source_id"], exc, flush=True)
        try:
            old_q2, old_r2 = old_auto(path, rotate=True)
            methods["old_auto_rot_quad"] = old_q2
            methods["old_auto_rot_rect"] = old_r2
        except Exception as exc:  # noqa: BLE001
            methods["old_auto_rot_quad"] = None
            print("old_auto_rot fail", r["source_id"], exc, flush=True)
        old_time = time.time() - t0
        row = labeled.get((r["source_id"], r["frame"]))
        for method, corners in methods.items():
            if corners is None:
                continue
            rec = {"source_id": r["source_id"], "frame": r["frame"],
                   "mode": r["mode"], "method": method,
                   "corners": [[round(float(x), 1), round(float(y), 1)]
                               for x, y in corners],
                   "corner_err_px": round(corner_err(corners, manual), 1),
                   "cnn_peaks": [round(float(p), 3) for p in peaks],
                   "nonrect": round(nonrect, 4),
                   "gate_choice": "quad" if nonrect > GATE_THRESHOLD else "rect"}
            if row is not None and method != "manual":
                pred, chosen = predict(row, path, corners)
                rec["pred"], rec["chosen_prob"] = pred, chosen
                rec["truth"] = E.label_strips(row).tolist()
            if row is not None and method == "manual":
                pred, chosen = predict(row, path, corners)
                rec["pred"], rec["chosen_prob"] = pred, chosen
                rec["truth"] = E.label_strips(row).tolist()
            records.append(rec)
        print(r["source_id"], r["frame"],
              {m: round(corner_err(c, manual)) for m, c in methods.items() if c},
              f"cnn {cnn_time:.2f}s old {old_time:.0f}s", flush=True)

    summary = {"corner_set": {}, "tilted_downstream_v8": {}}
    for method in sorted({r["method"] for r in records}):
        recs = [r for r in records if r["method"] == method]
        summary["corner_set"][method] = agg_corners(
            [r["corner_err_px"] for r in recs])
        drecs = [r for r in recs if "pred" in r]
        if drecs:
            summary["tilted_downstream_v8"][method] = agg_downstream(drecs)
    summary["gate_choices"] = {
        f"{r['source_id']}|{r['frame']}": r["gate_choice"]
        for r in records if r["method"] == "cnn"}
    summary["nonrect_values"] = {
        f"{r['source_id']}|{r['frame']}": r["nonrect"]
        for r in records if r["method"] == "cnn"}

    # ---- expanded94 downstream (development set in part)
    exp_rows = [r for r in labels if r.get("status") == "labeled"
                and r["source_id"] in EXPANDED_SOURCES]
    assert len(exp_rows) == 94, len(exp_rows)
    stored_auto = {}
    for p in (os.path.join(ROOT, "iter6-combined", "auto-corners-108.json"),
              os.path.join(ROOT, "iter7-data", "auto-corners-pristine-iter7.json")):
        stored_auto.update(json.load(open(p)))
    exp_records = []
    for row in exp_rows:
        path = row["frame_path"]
        key = f"{row['source_id']}|{os.path.basename(path)}"
        manual = row["board_corners_px"]
        cnn_corners, peaks, size = detect_corners_cnn(model_cnn, path)
        rect = rect_approx(cnn_corners)
        nonrect = nonrectangularity(cnn_corners)
        rerank_corners, rerank_info, _ = detect_reranker(path)
        methods = {"manual": manual, "cnn": cnn_corners, "cnn_rect": rect,
                   "reranker": rerank_corners,
                   "gate": cnn_corners if nonrect > GATE_THRESHOLD else rect}
        if key in stored_auto:
            methods["old_auto_stored"] = stored_auto[key]
        for method, corners in methods.items():
            pred, chosen = predict(row, path, corners)
            exp_records.append({
                "source_id": row["source_id"],
                "frame": os.path.basename(path), "method": method,
                "corners": [[round(float(x), 1), round(float(y), 1)]
                            for x, y in corners],
                "corner_err_px": round(corner_err(corners, manual), 1)
                if manual else None,
                "nonrect": round(nonrect, 4),
                "gate_choice": "quad" if nonrect > GATE_THRESHOLD else "rect",
                "pred": pred, "chosen_prob": chosen,
                "truth": E.label_strips(row).tolist()})
    summary["expanded94_downstream_v8"] = {}
    summary["expanded94_corner_err_vs_manual"] = {}
    for method in sorted({r["method"] for r in exp_records}):
        recs = [r for r in exp_records if r["method"] == method]
        summary["expanded94_downstream_v8"][method] = agg_downstream(recs)
        summary["expanded94_corner_err_vs_manual"][method] = agg_corners(
            [r["corner_err_px"] for r in recs if r["corner_err_px"] is not None])
    gate_choices = [r["gate_choice"] for r in exp_records if r["method"] == "cnn"]
    summary["expanded94_gate_quad_fraction"] = round(
        gate_choices.count("quad") / len(gate_choices), 3)

    out = {"definition": "exact all 24 points plus both bar; totals DP; "
                         "decline min chosen prob below 0.6; confident_wrong "
                         "not declined and not exact; frozen v8 model; gate "
                         "quad when CNN quad nonrectangularity above 0.009 "
                         "fixed from iter7 synthetic LOSO, not tuned on real "
                         "tilt; expanded94 development-set in part; corner "
                         "set 10 frames 6 sources, 3 position-labeled",
           "summary": summary}
    json.dump(out, open(os.path.join(HERE, "metrics-iter9.json"), "w"), indent=1)
    with open(os.path.join(HERE, "per-frame-iter9.jsonl"), "w") as f:
        for r in records:
            f.write(json.dumps(r) + "\n")
    with open(os.path.join(HERE, "per-frame-expanded94-iter9.jsonl"), "w") as f:
        for r in exp_records:
            f.write(json.dumps(r) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
