#!/usr/bin/env python3
"""Iter7 synthetic tilt: quad vs rect auto corners with a tilt gate.

One labeled frame per source, 18 sources (14 prior with iter6 refit
corners, pristine15 sources with iter7 refit corners). Tilt levels:
none, mild, strong, using the iter5/iter6 perspective warp fractions.
Warped frames are synthetic, written to /tmp only, never reported as
real phone-photo accuracy. Quad detection reuses iter6-corners
quad_candidates.detect_quad_candidates; rect is the rectangle detector
output inside that pipeline (entry rect_corners), matching iter6 tilt
eval. Iter6 quad caches are reused for the 14 prior sources under tilt;
new detections are cached in quad-corners-tilt-iter7.json.

Gate: choose quad when a single inference-time feature exceeds a
threshold. Features from detected corners only: quad nonrectangularity
(mean corner deviation from the best axis-aligned rectangle through
the quad centroid, normalized by quad width), top edge angle, and
foreshortening ratio (top width over bottom width deviation from 1).
Threshold selection is leave-one-source-out: for each held source,
pick the feature and threshold maximizing per-point accuracy on the
other 17 sources across all tilt levels, then apply to the held
source. Downstream v6, totals DP, decline 0.6. No em dashes.
"""
import importlib.util
import json
import math
import os
import sys
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "iter6-corners"))
sys.path.insert(0, os.path.join(ROOT, "iter3-eval"))
import eval_real as E  # noqa: E402
from refit_pristine import corners as pristine_refit  # noqa: E402

TILTS = {
    "none": None,
    "tilt_mild": [(0.06, 0.05), (0.90, 0.10), (0.97, 0.95), (0.03, 0.90)],
    "tilt_strong": [(0.14, 0.10), (0.84, 0.02), (0.95, 0.92), (0.05, 0.98)],
}
PRISTINE = {"n4vUXc_UE6k", "QpmQhMLfMMA", "GmqfY2a1qjU", "bPJNa7LZCIc"}


def homography(src, dst):
    A, b = [], []
    for (x, y), (u, v) in zip(src, dst):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); b.append(v)
    h = np.linalg.solve(np.array(A, float), np.array(b, float))
    return np.array([[h[0], h[1], h[2]], [h[3], h[4], h[5]],
                     [h[6], h[7], 1.0]])


def apply_h(H, pts):
    pts = np.asarray(pts, float)
    p = np.hstack([pts, np.ones((len(pts), 1))]) @ H.T
    return p[:, :2] / p[:, 2:3]


def corner_err(corners, ref):
    return float(np.sqrt(((np.array(corners, float)
                           - np.array(ref, float)) ** 2).sum(axis=1)).mean())


def gate_features(quad, rect):
    q = np.array(quad, float)
    width = (np.linalg.norm(q[1] - q[0]) + np.linalg.norm(q[2] - q[3])) / 2
    height = (np.linalg.norm(q[3] - q[0]) + np.linalg.norm(q[2] - q[1])) / 2
    # Deviation of quad corners from axis-aligned rectangle with same
    # centroid and mean width/height, normalized by width.
    c = q.mean(axis=0)
    rect_q = np.array([c + [-width / 2, -height / 2],
                       c + [width / 2, -height / 2],
                       c + [width / 2, height / 2],
                       c + [-width / 2, height / 2]])
    nonrect = float(np.sqrt(((q - rect_q) ** 2).sum(axis=1)).mean() / width)
    top_angle = abs(math.degrees(math.atan2(q[1][1] - q[0][1],
                                            q[1][0] - q[0][0])))
    bot_angle = abs(math.degrees(math.atan2(q[2][1] - q[3][1],
                                            q[2][0] - q[3][0])))
    top_w = np.linalg.norm(q[1] - q[0])
    bot_w = np.linalg.norm(q[2] - q[3])
    foreshorten = abs(math.log(top_w / bot_w)) if bot_w > 0 else 0.0
    left_h = np.linalg.norm(q[3] - q[0])
    right_h = np.linalg.norm(q[2] - q[1])
    side_ratio = abs(math.log(left_h / right_h)) if right_h > 0 else 0.0
    # Quad vs rect disagreement, normalized.
    disagree = corner_err(quad, rect) / width if width > 0 else 0.0
    return {"nonrect": nonrect, "edge_angle_deg": max(top_angle, bot_angle),
            "foreshorten": float(foreshorten), "side_ratio": float(side_ratio),
            "quad_rect_disagree": float(disagree)}


def main():
    rows_all = E.load_labels(E.DEFAULT_LABELS)
    # One frame per source: first labeled row per source, except keep
    # the iter6 tilt subset choice (first row per source) for cache reuse.
    subset = []
    seen = set()
    for r in rows_all:
        if r["source_id"] not in seen:
            seen.add(r["source_id"])
            subset.append(r)
    subset.sort(key=lambda r: r["source_id"])
    print(len(subset), "sources", [r["source_id"] for r in subset], flush=True)

    def true_corners(row):
        if row["source_id"] in PRISTINE:
            return [tuple(v) for v in pristine_refit(row["source_id"])]
        return [tuple(c) for c in row["board_corners_px"]]

    cache_path = os.path.join(HERE, "quad-corners-tilt-iter7.json")
    cache = {}
    if os.path.exists(cache_path):
        cache = json.load(open(cache_path))
    iter6_tilt = {}
    p6 = os.path.join(ROOT, "iter6-corners", "quad-corners-tilt.json")
    if os.path.exists(p6):
        iter6_tilt = json.load(open(p6))
    iter6_untilted = {}
    p6u = os.path.join(ROOT, "iter6-corners", "quad-corners-93.json")
    if os.path.exists(p6u):
        iter6_untilted = json.load(open(p6u))

    out_dir = "/tmp/iter7-tilt"
    os.makedirs(out_dir, exist_ok=True)
    model = E.StripModel(
        os.path.join(ROOT, "iter6-train", "sim-prototype-v6",
                     "inference_v6.py"),
        os.path.join(ROOT, "iter6-train", "model_v6.npz"))

    records = []  # per frame-tilt-method prediction record plus features
    for tilt_name, fracs in TILTS.items():
        for row in subset:
            im = Image.open(row["frame_path"]).convert("RGB")
            W, H = im.size
            if fracs is None:
                path = row["frame_path"]
                true_c = true_corners(row)
            else:
                src = [(0, 0), (W, 0), (W, H), (0, H)]
                dst = [(fx * W, fy * H) for fx, fy in fracs]
                Hm = homography(src, dst)
                coeffs = E.perspective_coeffs(dst, src)
                tilted = im.transform((W, H), Image.PERSPECTIVE, coeffs,
                                      resample=Image.BILINEAR,
                                      fillcolor=(110, 96, 74))
                path = os.path.join(
                    out_dir, f"{tilt_name}_{row['source_id']}_"
                             f"{os.path.basename(row['frame_path'])}")
                tilted.save(path, quality=92)
                true_c = apply_h(Hm, true_corners(row)).tolist()
            ckey = tilt_name + "|" + row["source_id"] + "|" + \
                os.path.basename(row["frame_path"])
            if ckey not in cache:
                entry = None
                if tilt_name != "none":
                    e6 = iter6_tilt.get(tilt_name + "|" + row["source_id"]
                                        + "|" + os.path.basename(
                                            row["frame_path"]))
                    if e6 is not None:
                        entry = {"corners": e6["corners"],
                                 "rect_corners": e6["rect_corners"],
                                 "best_origin": e6["best_origin"],
                                 "origin_cache": "iter6"}
                else:
                    e6 = iter6_untilted.get(row["source_id"] + "|"
                                            + os.path.basename(
                                                row["frame_path"]))
                    if e6 is not None:
                        entry = {"corners": e6["corners"],
                                 "rect_corners": e6["rect_corners"],
                                 "best_origin": e6["best_origin"],
                                 "origin_cache": "iter6"}
                if entry is None:
                    from quad_candidates import detect_quad_candidates
                    t0 = time.time()
                    corners, score, info = detect_quad_candidates(
                        path, return_info=True)
                    entry = {"corners": corners,
                             "rect_corners": info["rect_corners"],
                             "best_origin": info["best_origin"],
                             "score": score,
                             "seconds": round(time.time() - t0, 2),
                             "origin_cache": "iter7"}
                    print("quad", ckey, entry["best_origin"],
                          entry["seconds"], "s", flush=True)
                cache[ckey] = entry
                with open(cache_path, "w") as f:
                    json.dump(cache, f, indent=1)
            entry = cache[ckey]
            feats = gate_features(entry["corners"], entry["rect_corners"])
            for method, corners in (
                    ("true_refit", true_c),
                    ("auto_rect", entry["rect_corners"]),
                    ("quad", entry["corners"])):
                arr = E.warp_frame(path, corners)
                probs = E.probs_to_label_space(
                    model.predict_probs(arr), E.sign_for_row(row))
                counts, chosen = E.decode_totals_dp(probs)
                records.append({
                    "tilt": tilt_name, "source_id": row["source_id"],
                    "frame": os.path.basename(row["frame_path"]),
                    "method": method, "pred": counts,
                    "truth": E.label_strips(row), "chosen_prob": chosen,
                    "corner_err_px": (None if method == "true_refit"
                                      else corner_err(corners, true_c)),
                    "features": feats,
                    "best_origin": entry["best_origin"],
                })
            print(tilt_name, row["source_id"], "done", flush=True)

    def summarize(recs):
        m = E.summarize(recs, 0.6)
        errs = [r["corner_err_px"] for r in recs
                if r["corner_err_px"] is not None]
        return {"n": m["n"], "exact_count": m["exact_count"],
                "per_point": m["per_point"],
                "mean_corrections": m["mean_corrections"],
                "decline_rate": m["decline_rate"],
                "confident_wrong": m["confident_wrong"],
                "corner_mean_px": float(np.mean(errs)) if errs else None,
                "corner_median_px": float(np.median(errs)) if errs else None}

    summary = {}
    for tilt_name in TILTS:
        summary[tilt_name] = {}
        for method in ("true_refit", "auto_rect", "quad"):
            recs = [r for r in records if r["tilt"] == tilt_name
                    and r["method"] == method]
            summary[tilt_name][method] = summarize(recs)
            s = summary[tilt_name][method]
            print(tilt_name, method, f"exact {s['exact_count']}/{s['n']}",
                  f"per-point {s['per_point']:.3f}",
                  f"corr {s['mean_corrections']:.2f}",
                  "corner mean", s["corner_mean_px"], flush=True)

    # Gate LOSO. Unit is one frame-tilt with rect and quad records.
    units = {}
    for r in records:
        if r["method"] in ("auto_rect", "quad"):
            units.setdefault((r["tilt"], r["source_id"]), {})[r["method"]] = r
    unit_list = list(units.values())
    feature_names = list(unit_list[0]["quad"]["features"].keys())

    def per_point_of(recs):
        return E.summarize(recs, 0.6)["per_point"]

    def gated(units_, feature, threshold):
        return [u["quad"] if u["quad"]["features"][feature] > threshold
                else u["auto_rect"] for u in units_]

    # In-sample best gate per feature, for reference only.
    in_sample = {}
    for feat in feature_names:
        vals = sorted({u["quad"]["features"][feat] for u in unit_list})
        cands = [vals[0] - 1e-9] + [(a + b) / 2 for a, b in
                                     zip(vals, vals[1:])] + [vals[-1] + 1e-9]
        best = max(cands, key=lambda t: per_point_of(
            gated(unit_list, feat, t)))
        in_sample[feat] = {"threshold": best,
                           "per_point": per_point_of(
                               gated(unit_list, feat, best)),
                           "quad_chosen": sum(
                               1 for u in unit_list
                               if u["quad"]["features"][feat] > best)}
    print("in-sample gates", json.dumps(in_sample, indent=1), flush=True)

    sources = sorted({r["source_id"] for r in subset})
    loso_recs = []
    loso_choices = []
    for held in sources:
        train = [u for u in unit_list
                 if u["quad"]["source_id"] != held]
        test = [u for u in unit_list if u["quad"]["source_id"] == held]
        best = None
        for feat in feature_names:
            vals = sorted({u["quad"]["features"][feat] for u in train})
            cands = [vals[0] - 1e-9] + [(a + b) / 2 for a, b in
                                         zip(vals, vals[1:])] + \
                    [vals[-1] + 1e-9]
            for t in cands:
                pp = per_point_of(gated(train, feat, t))
                if best is None or pp > best[0]:
                    best = (pp, feat, t)
        _, feat, thr = best
        chosen = gated(test, feat, thr)
        loso_recs.extend(chosen)
        loso_choices.append({"held_source": held, "feature": feat,
                             "threshold": thr,
                             "train_per_point": best[0],
                             "test_methods": [c["method"] for c in chosen],
                             "test_tilts": [c["tilt"] for c in chosen]})
        print("LOSO", held, feat, round(thr, 4), flush=True)
    loso_summary = {"overall": summarize(loso_recs), "by_tilt": {},
                    "choices": loso_choices}
    for tilt_name in TILTS:
        recs = [r for r in loso_recs if r["tilt"] == tilt_name]
        loso_summary["by_tilt"][tilt_name] = summarize(recs)
    print("LOSO gate overall", loso_summary["overall"], flush=True)
    for tilt_name in TILTS:
        print("LOSO gate", tilt_name, loso_summary["by_tilt"][tilt_name],
              flush=True)
    # Fixed simple gate for proposal: nonrect threshold from in-sample,
    # reported with LOSO honesty note.
    out = {"note": "synthetic tilt only, not real phone-photo accuracy; "
                   "v6 downstream, totals DP, decline 0.6; one frame per "
                   "source, 18 sources; gate features from detected "
                   "corners only; LOSO threshold selection",
           "summary": summary, "in_sample_gates": in_sample,
           "loso_gate": loso_summary,
           "per_unit": [{"tilt": u["quad"]["tilt"],
                         "source_id": u["quad"]["source_id"],
                         "features": u["quad"]["features"],
                         "rect_per_point_correct": int(
                             (u["auto_rect"]["pred"][:24]
                              == u["auto_rect"]["truth"][:24]).sum()),
                         "quad_per_point_correct": int(
                             (u["quad"]["pred"][:24]
                              == u["quad"]["truth"][:24]).sum()),
                         "rect_corner_err_px": u["auto_rect"]["corner_err_px"],
                         "quad_corner_err_px": u["quad"]["corner_err_px"]}
                        for u in unit_list]}
    with open(os.path.join(HERE, "metrics-tilt-gate-iter7.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("wrote metrics-tilt-gate-iter7.json", flush=True)


if __name__ == "__main__":
    main()
