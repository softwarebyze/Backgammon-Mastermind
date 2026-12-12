#!/usr/bin/env python3
"""Iteration 6 corner evaluation.

Compares, downstream with the v5 model, totals DP, decline 0.6:
- old_manual: row board_corners_px or iter2 per-source fallback
  (eval_real.resolve_corners), the iter5 manual definition
- refit_manual: iter6 visual inner-field refits (refit_corners.py)
- auto_rect: iter5-combined/auto-corners-93.json (iter4 weights,
  tuned on original 77, development-set on 93; new sources 13 are
  the closest to pristine for the corner weights)
- quad_hough: quad_candidates.py, Hough line proposals plus
  quad-score rerank plus refinement, rect-init quad included in the
  candidate set, fixed parameters, score weights iter4 defaults
  with geometry priors at one quarter (fixed a priori)

Also synthetic tilt (mild and strong, iter5 transforms) on one frame
per source, 14 sources, refit corners transformed as ceiling.
Synthetic tilt measures tilt recovery, not phone-photo accuracy.

Outputs corners-additions.json, metrics-corners-iter6.json,
per-frame-corners-iter6.jsonl, quad corner caches. Frames local
only, never committed. Labels file is read only. No em dashes.
"""
import json
import os
import sys
import time

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "iter3-eval"))
import eval_real as E  # noqa: E402
from refit_corners import refit_corners, refit_confidence  # noqa: E402

NEW_SOURCES = {"7KmvYPa0kus", "spW1KHxS2lU", "5iOq4qCi-mM"}
FLAGGED = {"a-NjHUOIo8w", "rACn3XKLOMM", "b8Ncyz-tht0", "d6rmNTK5zH8"}
TILTS = {
    "tilt_mild": [(0.06, 0.05), (0.90, 0.10), (0.97, 0.95), (0.03, 0.90)],
    "tilt_strong": [(0.14, 0.10), (0.84, 0.02), (0.95, 0.92), (0.05, 0.98)],
}


def key(row):
    return row["source_id"] + "|" + os.path.basename(row["frame_path"])


def corner_err(corners, ref):
    return float(np.sqrt(((np.array(corners, float)
                            - np.array(ref, float)) ** 2).sum(axis=1)).mean())


def build_additions(rows):
    additions = []
    for row in rows:
        old_row = row.get("board_corners_px")
        old_resolved, origin = E.resolve_corners(row)
        new = refit_corners(row)
        additions.append({
            "source_id": row["source_id"],
            "frame": os.path.basename(row["frame_path"]),
            "frame_dir": os.path.basename(os.path.dirname(row["frame_path"])),
            "frame_path": row["frame_path"],
            "timestamp_in_video_s": row.get("timestamp_in_video_s"),
            "old_corners_row": old_row,
            "old_corners_resolved": old_resolved,
            "old_corners_origin": origin,
            "new_corners": [[x, y] for x, y in new],
            "confidence": refit_confidence(row),
            "method": ("visual inner-field refit on representative frame "
                       "per source and resolution, point-center tick "
                       "verification overlay, fixed broadcast camera"),
            "mean_corner_shift_px_vs_old_resolved": round(
                corner_err(new, old_resolved), 1),
        })
    return additions


def quad_corners_cached(rows, auto):
    cache_path = os.path.join(HERE, "quad-corners-93.json")
    cache = {}
    if os.path.exists(cache_path):
        cache = json.load(open(cache_path))
    need = [r for r in rows if key(r) not in cache]
    if need:
        from quad_candidates import detect_quad_candidates
        for i, row in enumerate(need):
            t0 = time.time()
            corners, score, info = detect_quad_candidates(
                row["frame_path"], return_info=True,
                rect_corners=auto[key(row)])
            cache[key(row)] = {
                "corners": corners, "score": score,
                "best_origin": info["best_origin"],
                "counts": info["counts"],
                "n_combinations_plausible": info["n_combinations_plausible"],
                "results": [{"origin": d["origin"], "score": d["score"],
                             "corners": d["corners"]}
                            for d in info["results"]],
                "rect_corners": info["rect_corners"],
                "seconds": round(time.time() - t0, 2),
            }
            with open(cache_path, "w") as f:
                json.dump(cache, f, indent=1)
            print("quad", i + 1, "/", len(need), key(row),
                  info["best_origin"], f"{time.time() - t0:.1f}s", flush=True)
    return cache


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


def tilt_eval(rows, model):
    cache_path = os.path.join(HERE, "quad-corners-tilt.json")
    cache = {}
    if os.path.exists(cache_path):
        cache = json.load(open(cache_path))
    subset = [next(r for r in rows if r["source_id"] == s)
              for s in sorted({r["source_id"] for r in rows})]
    out_dir = "/tmp/iter6-tilt"
    os.makedirs(out_dir, exist_ok=True)
    groups = {}
    per_frame = []

    def add(group, name, record, err):
        g = groups.setdefault(group, {}).setdefault(
            name, {"records": [], "corner_errs": []})
        g["records"].append(record)
        if err is not None:
            g["corner_errs"].append(err)

    def predict(row, path, corners):
        arr = E.warp_frame(path, corners)
        probs = E.probs_to_label_space(model.predict_probs(arr),
                                       E.sign_for_row(row))
        counts, chosen = E.decode_totals_dp(probs)
        return {"source_id": row["source_id"],
                "frame": os.path.basename(path), "pred": counts,
                "truth": E.label_strips(row), "chosen_prob": chosen}

    for tilt_name, fracs in TILTS.items():
        for row in subset:
            im = Image.open(row["frame_path"]).convert("RGB")
            W, H = im.size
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
            true_corners = apply_h(Hm, refit_corners(row)).tolist()
            ckey = tilt_name + "|" + key(row)
            if ckey not in cache:
                from quad_candidates import detect_quad_candidates
                t0 = time.time()
                corners, score, info = detect_quad_candidates(
                    path, return_info=True)
                cache[ckey] = {
                    "corners": corners, "score": score,
                    "best_origin": info["best_origin"],
                    "counts": info["counts"],
                    "n_combinations_plausible":
                        info["n_combinations_plausible"],
                    "results": [{"origin": d["origin"],
                                 "score": d["score"],
                                 "corners": d["corners"]}
                                for d in info["results"]],
                    "rect_corners": info["rect_corners"],
                    "true_corners": true_corners,
                    "seconds": round(time.time() - t0, 2),
                }
                with open(cache_path, "w") as f:
                    json.dump(cache, f, indent=1)
                print("tilt quad", ckey, info["best_origin"],
                      f"{time.time() - t0:.1f}s", flush=True)
            entry = cache[ckey]
            methods = {
                "refit_transformed": true_corners,
                "auto_rect": entry["rect_corners"],
                "quad_hough": entry["corners"],
            }
            hough = [d for d in entry["results"] if d["origin"] == "hough"]
            if hough:
                methods["quad_hough_only_best_score"] = max(
                    hough, key=lambda d: d["score"])["corners"]
                methods["quad_hough_oracle_best_err"] = min(
                    hough, key=lambda d: corner_err(d["corners"],
                                                    true_corners))["corners"]
            rec = {"tilt": tilt_name, "source_id": row["source_id"],
                   "frame": os.path.basename(row["frame_path"]),
                   "best_origin": entry["best_origin"]}
            for name, corners in methods.items():
                err = (None if name == "refit_transformed"
                       else corner_err(corners, true_corners))
                add(tilt_name, name, predict(row, path, corners), err)
                rec[name + "_corner_err_px"] = (
                    None if err is None else round(err, 1))
            per_frame.append(rec)
    summary = {}
    for group, methods in groups.items():
        summary[group] = {}
        for name, g in methods.items():
            m = E.summarize(g["records"], 0.6)
            entry = {k: m[k] for k in ("n", "exact_count", "per_point",
                                        "mean_corrections", "decline_rate",
                                        "confident_wrong")}
            if g["corner_errs"]:
                entry["corner_mean_px_vs_refit"] = float(
                    np.mean(g["corner_errs"]))
                entry["corner_median_px_vs_refit"] = float(
                    np.median(g["corner_errs"]))
            summary[group][name] = entry
    return summary, per_frame


def main():
    rows = E.load_labels(E.DEFAULT_LABELS)
    print(len(rows), "labeled rows",
          len({r["source_id"] for r in rows}), "sources")
    additions = build_additions(rows)
    with open(os.path.join(HERE, "corners-additions.json"), "w") as f:
        json.dump({
            "note": ("Iteration 6 manual corner refits. Coordinator merges; "
                     "labels file untouched. Convention: inner playing "
                     "field TL TR BR BL original px. See refit_corners.py."),
            "n_rows": len(additions),
            "rows": additions,
        }, f, indent=1)
    auto = json.load(open(os.path.join(
        ROOT, "iter5-combined", "auto-corners-93.json")))
    quad = quad_corners_cached(rows, auto)
    model = E.StripModel(
        os.path.join(ROOT, "sim-prototype-v5", "inference_v5.py"),
        os.path.join(ROOT, "sim-prototype-v5", "model_v5.npz"))
    corner_sets = {
        "old_manual": lambda row: E.resolve_corners(row)[0],
        "refit_manual": lambda row: refit_corners(row),
        "auto_rect": lambda row: [tuple(c) for c in auto[key(row)]],
        "quad_hough": lambda row: [tuple(c) for c in quad[key(row)]["corners"]],
    }
    # Iter5 additions define original 77 vs new 16.
    add_keys = set()
    add_path = os.path.join(ROOT, "iter5-data", "additions.jsonl")
    if os.path.exists(add_path):
        for line in open(add_path):
            r = json.loads(line)
            add_keys.add((r["source_id"], os.path.basename(r["frame_path"])))
    subsets = {
        "all93": rows,
        "original77": [r for r in rows if (r["source_id"],
                       os.path.basename(r["frame_path"])) not in add_keys],
        "newsources13": [r for r in rows if r["source_id"] in NEW_SOURCES],
        "flagged_sources": [r for r in rows if r["source_id"] in FLAGGED],
        "rows_without_row_corners": [r for r in rows
                                     if not r.get("board_corners_px")],
    }
    results = {
        "note": ("v5 model, totals DP, decline 0.6. Auto rect weights "
                 "tuned on original 77: development-set on all93 and "
                 "original77, closest to pristine on newsources13. "
                 "Quad parameters fixed, score weights iter4 defaults "
                 "with geometry priors at one quarter. Refit manual "
                 "corners estimated visually, not fit to downstream. "
                 "Mandatory review retained."),
        "subsets": {}, "per_source": {}, "corner_error_vs_refit": {},
        "quad_origin_counts": {},
    }
    for row in rows:
        o = quad[key(row)]["best_origin"]
        results["quad_origin_counts"][o] = \
            results["quad_origin_counts"].get(o, 0) + 1
    per_frame = []
    records_by_method = {}
    for name, fn in corner_sets.items():
        recs = E.collect_predictions(
            rows, model, decode="dp",
            corners_override=lambda row, c, fn=fn: fn(row))
        records_by_method[name] = recs
        errs = [corner_err(fn(r), refit_corners(r)) for r in rows]
        results["corner_error_vs_refit"][name] = {
            "mean_px": float(np.mean(errs)),
            "median_px": float(np.median(errs)),
            "within_20px_frac": float(np.mean(np.array(errs) <= 20)),
        }
        print(name, "corner mean vs refit", round(float(np.mean(errs)), 1))
    for sname, srows in subsets.items():
        idx = [rows.index(r) for r in srows]
        results["subsets"][sname] = {"n": len(srows), "methods": {}}
        for name, recs in records_by_method.items():
            m = E.summarize([recs[i] for i in idx], 0.6)
            results["subsets"][sname]["methods"][name] = m
            print(sname, name, f"exact {m['exact_count']}/{m['n']}",
                  f"per-point {m['per_point']:.3f}",
                  f"corr {m['mean_corrections']:.2f}",
                  f"decline {m['decline_rate']:.3f}",
                  f"conf-wrong {m['confident_wrong']}", flush=True)
    for source in sorted({r["source_id"] for r in rows}):
        idx = [i for i, r in enumerate(rows) if r["source_id"] == source]
        results["per_source"][source] = {"n": len(idx), "methods": {}}
        for name, recs in records_by_method.items():
            m = E.summarize([recs[i] for i in idx], 0.6)
            results["per_source"][source]["methods"][name] = {
                k: m[k] for k in ("n", "exact_count", "per_point",
                                  "mean_corrections", "decline_rate",
                                  "confident_wrong")}
            errs = [corner_err(corner_sets[name](rows[i]),
                               refit_corners(rows[i])) for i in idx]
            results["per_source"][source]["methods"][name][
                "corner_mean_px_vs_refit"] = float(np.mean(errs))
    for i, row in enumerate(rows):
        rec = {"source_id": row["source_id"],
               "frame": os.path.basename(row["frame_path"]),
               "quad_best_origin": quad[key(row)]["best_origin"]}
        for name, recs in records_by_method.items():
            r = recs[i]
            rec[name] = {
                "corners": [[float(x), float(y)] for x, y in r["corners"]],
                "corner_err_px_vs_refit": round(
                    corner_err(r["corners"], refit_corners(row)), 1),
                "wrong_strips26": [int(j) for j in range(26)
                                   if r["pred"][j] != r["truth"][j]],
                "per_point_correct": int(
                    (r["pred"][:24] == r["truth"][:24]).sum()),
                "min_confidence": round(
                    float(r["chosen_prob"][:26].min()), 4),
            }
        per_frame.append(rec)
    if "--tilt" in sys.argv:
        tilt_summary, tilt_per_frame = tilt_eval(rows, model)
        results["synthetic_tilt"] = tilt_summary
        results["synthetic_tilt_per_frame"] = tilt_per_frame
        print(json.dumps(tilt_summary, indent=1))
    with open(os.path.join(HERE, "metrics-corners-iter6.json"), "w") as f:
        json.dump(results, f, indent=1)
    with open(os.path.join(HERE, "per-frame-corners-iter6.jsonl"), "w") as f:
        for rec in per_frame:
            f.write(json.dumps(rec) + "\n")
    print("wrote corners-additions.json, metrics-corners-iter6.json, "
          "per-frame-corners-iter6.jsonl")


if __name__ == "__main__":
    main()
