#!/usr/bin/env python3
"""Iteration 9 diagnosis: auto corner error vs manual/refit corners.

Expanded94 only (partly development-set). No pristine, unseen31, or
additions18 rows are read for metrics here. The relative transform is
measured in rectified strip coordinates: a board feature at canonical
position u under the manual warp appears at v = Ha(Hm^-1(u)) under
the auto warp, where Hm and Ha map manual and auto corners onto the
field rect (24,20)-(312,250). Displacement v-u is sampled at the 24
point centers, the bar center, and a field grid. An affine fit over
the grid decomposes displacement into translation, scale, rotation,
and shear. Ow_-WNcpLKo empty-to-occupied errors under v8 are broken
down by strip, neighbor occupancy, and displacement direction.
Frames local only, never committed. Mandatory review retained.
No em dashes.
"""
import collections
import importlib.util
import json
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
LABELS = os.path.expanduser(
    "~/workspace/goals/backgammon-mastermind-board-scanner/"
    "hidden_files/real-eval-labels.jsonl")
EXPANDED_SOURCES = {
    "PPu38oxZNaE", "cKO7bBCb7II", "rACn3XKLOMM", "6KkgZf582ro",
    "a-NjHUOIo8w", "41aNoSehfZw", "Ow_-WNcpLKo", "d6rmNTK5zH8",
    "b8Ncyz-tht0", "DZvi938AG-k", "7KmvYPa0kus", "spW1KHxS2lU",
    "5iOq4qCi-mM", "wikimedia-commons"}
FIELD = np.array([(24, 20), (312, 20), (312, 250), (24, 250)],
                 dtype=float)
POINT_X = [38 + 22 * i for i in range(6)] + [188 + 22 * i for i in range(6)]
# Strip centers: top strips y 20..132 center 76, bottom 138..250 center 194.
STRIP_CENTERS = ([(x, 76) for x in POINT_X] + [(x, 194) for x in POINT_X]
                 + [(168, 135)])
# Stack base centers are more relevant than strip centers for overlap:
# first checker center sits roughly 14 px inside the field edge.
BASE_CENTERS = ([(x, 34) for x in POINT_X] + [(x, 236) for x in POINT_X])


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    spec.loader.exec_module(mod)
    return mod


harness = load("eval_real", os.path.join(ROOT, "iter3-eval", "eval_real.py"))


def key(row):
    return row["source_id"] + "|" + os.path.basename(row["frame_path"])


def homography(src, dst):
    """3x3 H with dst ~ H src, src and dst are (4,2)."""
    a, b = [], []
    for (x, y), (u, v) in zip(src, dst):
        a.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        b.append(u)
        a.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        b.append(v)
    h = np.linalg.solve(np.array(a, float), np.array(b, float))
    return np.array([[h[0], h[1], h[2]], [h[3], h[4], h[5]],
                     [h[6], h[7], 1.0]])


def apply_h(h, pts):
    pts = np.asarray(pts, float)
    q = np.concatenate([pts, np.ones((len(pts), 1))], axis=1) @ h.T
    return q[:, :2] / q[:, 2:3]


def quantiles(x):
    x = np.asarray(x, float)
    qs = [0, 5, 10, 25, 50, 75, 90, 95, 100]
    return {"mean": float(x.mean()), "std": float(x.std()),
            "q": {str(q): float(np.percentile(x, q)) for q in qs},
            "mean_abs": float(np.abs(x).mean())}


def main():
    rows = [r for r in harness.load_labels(LABELS)
            if r["source_id"] in EXPANDED_SOURCES]
    assert len(rows) == 94, len(rows)
    auto = {}
    for name in ("iter6-combined/auto-corners-108.json",
                 "iter7-data/auto-corners-pristine-iter7.json"):
        auto.update(json.load(open(os.path.join(ROOT, name))))
    refit_raw = json.load(open(os.path.join(
        ROOT, "iter8-corners", "corners-refit-iter8.json")))
    refit = {k: v["board_corners_px_refit_iter8"]
             for k, v in refit_raw.items()
             if isinstance(v, dict) and "board_corners_px_refit_iter8" in v}
    missing = [r for r in rows if key(r) not in auto]
    detected = []
    if missing:
        detector = load("corner_detect_v4", os.path.join(
            ROOT, "iter4-corners", "corner_detect_v4.py"))
        for r in missing:
            corners, score, info = detector.detect_corners(
                r["frame_path"], return_info=True)
            auto[key(r)] = [list(c) for c in corners]
            detected.append(key(r))
            print("detected auto corners for", key(r), flush=True)

    grid = np.array([(x, y) for y in np.linspace(20, 250, 12)
                     for x in np.linspace(24, 312, 15)], float)
    per_frame = []
    for r in rows:
        manual = np.array(refit.get(key(r), r["board_corners_px"]), float)
        auto_c = np.array(auto[key(r)], float)
        # v = Ha(Hm^-1(u)): Hm^-1 maps FIELD to manual corners, then
        # Ha maps manual corners to their auto-canonical positions.
        # Equivalently the homography FIELD -> Ha(manual corners).
        ha = homography(auto_c, FIELD)
        dst_corners = apply_h(ha, manual)
        h_rel = homography(FIELD, dst_corners)
        disp_grid = apply_h(h_rel, grid) - grid
        disp_strip = apply_h(h_rel, STRIP_CENTERS) - np.array(STRIP_CENTERS)
        disp_base = apply_h(h_rel, BASE_CENTERS) - np.array(BASE_CENTERS)
        # Affine fit v = A u + t over the grid.
        aug = np.concatenate([grid, np.ones((len(grid), 1))], axis=1)
        coef, *_ = np.linalg.lstsq(aug, grid + disp_grid, rcond=None)
        a_mat = coef[:2].T          # rows: output x, output y
        t_vec = coef[2]
        center = np.array([168.0, 135.0])
        trans_center = (a_mat @ center + t_vec) - center
        # Polar-ish decomposition summaries.
        sx = float(np.hypot(a_mat[0, 0], a_mat[1, 0]))
        sy = float(np.hypot(a_mat[0, 1], a_mat[1, 1]))
        rot = float(np.degrees(np.arctan2(a_mat[1, 0], a_mat[0, 0])))
        shear_xy = float(a_mat[0, 1])   # dx per unit y
        shear_yx = float(a_mat[1, 0])   # dy per unit x
        resid = (grid + disp_grid) - (aug @ coef)
        per_frame.append({
            "source_id": r["source_id"],
            "frame": os.path.basename(r["frame_path"]),
            "manual_corners": manual.tolist(),
            "auto_corners": auto_c.tolist(),
            "corner_disp_rectified": (dst_corners - FIELD).tolist(),
            "disp_strip_centers": disp_strip.tolist(),
            "disp_base_centers": disp_base.tolist(),
            "affine_A": a_mat.tolist(), "affine_t": t_vec.tolist(),
            "translation_at_center": trans_center.tolist(),
            "scale_x": sx, "scale_y": sy, "rotation_deg": rot,
            "shear_dx_per_y": shear_xy, "shear_dy_per_x": shear_yx,
            "affine_resid_rms_px": float(np.sqrt((resid ** 2).sum(1).mean())),
            "disp_grid_mean": disp_grid.mean(0).tolist(),
            "disp_grid_std": disp_grid.std(0).tolist(),
            "disp_abs_max": float(np.abs(disp_grid).max()),
        })

    def agg(frames, label):
        strip = np.array([f["disp_strip_centers"][:24] for f in frames])
        base = np.array([f["disp_base_centers"] for f in frames])
        out = {"label": label, "frames": len(frames),
               "sources": len({f["source_id"] for f in frames})}
        for name, vals in [
                ("translation_center_dx",
                 [f["translation_at_center"][0] for f in frames]),
                ("translation_center_dy",
                 [f["translation_at_center"][1] for f in frames]),
                ("scale_x_minus_1", [f["scale_x"] - 1 for f in frames]),
                ("scale_y_minus_1", [f["scale_y"] - 1 for f in frames]),
                ("rotation_deg", [f["rotation_deg"] for f in frames]),
                ("shear_dx_per_y", [f["shear_dx_per_y"] for f in frames]),
                ("shear_dy_per_x", [f["shear_dy_per_x"] for f in frames]),
                ("affine_resid_rms_px",
                 [f["affine_resid_rms_px"] for f in frames]),
                ("strip_dx", strip[:, :, 0].reshape(-1)),
                ("strip_dy", strip[:, :, 1].reshape(-1)),
                ("base_dx", base[:, :, 0].reshape(-1)),
                ("base_dy", base[:, :, 1].reshape(-1)),
                ("strip_disp_norm", np.hypot(strip[:, :, 0],
                                             strip[:, :, 1]).reshape(-1)),
        ]:
            out[name] = quantiles(vals)
        # Per-column and per-row displacement means (pitch signature).
        out["strip_dx_mean_by_column"] = [
            float(np.mean(np.concatenate(
                [strip[:, c, 0], strip[:, 12 + c, 0]]))) for c in range(12)]
        out["strip_dy_mean_top"] = float(strip[:, :12, 1].mean())
        out["strip_dy_mean_bottom"] = float(strip[:, 12:, 1].mean())
        out["strip_dx_mean_left_block"] = float(
            np.concatenate([strip[:, :6, 0].reshape(-1),
                            strip[:, 12:18, 0].reshape(-1)]).mean())
        out["strip_dx_mean_right_block"] = float(
            np.concatenate([strip[:, 6:12, 0].reshape(-1),
                            strip[:, 18:24, 0].reshape(-1)]).mean())
        out["frac_strips_abs_dx_gt_4"] = float((np.abs(strip[:, :, 0]) > 4).mean())
        out["frac_strips_abs_dx_gt_8"] = float((np.abs(strip[:, :, 0]) > 8).mean())
        out["frac_strips_abs_dx_gt_11"] = float((np.abs(strip[:, :, 0]) > 11).mean())
        out["frac_frames_mean_abs_dx_gt_4"] = float(
            (np.abs(strip[:, :, 0]).mean(1) > 4).mean())
        return out

    summary = {"expanded94": agg(per_frame, "expanded94")}
    by_src = collections.defaultdict(list)
    for f in per_frame:
        by_src[f["source_id"]].append(f)
    summary["by_source"] = {s: agg(v, s) for s, v in sorted(by_src.items())}
    # Source-macro: each source one vote, since corners repeat per source.
    src_means = {}
    for field in ("translation_center_dx", "translation_center_dy",
                  "scale_x_minus_1", "scale_y_minus_1", "rotation_deg"):
        vals = [summary["by_source"][s][field]["mean"] for s in by_src]
        src_means[field] = quantiles(vals)
    summary["source_macro"] = src_means

    # Ow diagnosis with v8, manual vs auto, expanded94 rows only.
    model = harness.StripModel(
        os.path.join(ROOT, "iter8-train", "sim-prototype-v8",
                     "inference_v8.py"),
        os.path.join(ROOT, "iter8-train", "model_v8.npz"))
    ow_rows = [r for r in rows if r["source_id"] == "Ow_-WNcpLKo"]
    ow_frames = {f["frame"]: f for f in per_frame
                 if f["source_id"] == "Ow_-WNcpLKo"}
    ow_detail = []
    strip_stats = collections.defaultdict(
        lambda: {"empty_n": 0, "empty_to_occ_auto": 0,
                 "empty_to_occ_manual": 0, "occ_n": 0,
                 "occ_correct_auto": 0, "occ_correct_manual": 0,
                 "pred_signs_auto": collections.Counter(),
                 "neighbor_occ_when_error": [],
                 "neighbor_counts_when_error": []})
    for r in ow_rows:
        truth = harness.label_strips(r)
        sign = 1 if r.get("positive_is_lighter", True) else -1
        rec = {"frame": os.path.basename(r["frame_path"]),
               "truth": [int(v) for v in truth]}
        for mode, corners in (
                ("manual", refit.get(key(r), r["board_corners_px"])),
                ("auto", auto[key(r)])):
            arr = harness.warp_frame(r["frame_path"], corners)
            probs = harness.probs_to_label_space(
                model.predict_probs(arr), sign)
            dp, chosen = harness.decode_totals_dp(probs)
            raw, _ = harness.decode_raw(probs)
            rec[mode + "_pred"] = [int(v) for v in dp]
            rec[mode + "_raw"] = [int(v) for v in raw]
            rec[mode + "_p_empty"] = [round(float(probs[i, 8]), 4)
                                      for i in range(24)]
            rec[mode + "_p_occupied"] = [
                round(float(1.0 - probs[i, 8]), 4) for i in range(24)]
        rec["disp_strip"] = ow_frames[rec["frame"]]["disp_strip_centers"][:24]
        rec["disp_base"] = ow_frames[rec["frame"]]["disp_base_centers"]
        ow_detail.append(rec)
        for s in range(24):
            st = strip_stats[s]
            col = s % 12
            neigh = []
            for dc in (-1, 1):
                nc = col + dc
                if 0 <= nc < 12:
                    ns = (s // 12) * 12 + nc
                    # Bar sits between columns 5 and 6: not a point
                    # neighbor across the bar for strip purposes, but
                    # the adjacent point center is 40 px away there.
                    if not (col == 5 and nc == 6) and not (col == 6 and nc == 5):
                        neigh.append(int(truth[ns]))
            if truth[s] == 0:
                st["empty_n"] += 1
                if rec["auto_pred"][s] != 0:
                    st["empty_to_occ_auto"] += 1
                    st["pred_signs_auto"][str(rec["auto_pred"][s])] += 1
                    st["neighbor_occ_when_error"].append(
                        int(any(v != 0 for v in neigh)))
                    st["neighbor_counts_when_error"].append(neigh)
                if rec["manual_pred"][s] != 0:
                    st["empty_to_occ_manual"] += 1
            else:
                st["occ_n"] += 1
                st["occ_correct_auto"] += int(rec["auto_pred"][s] == truth[s])
                st["occ_correct_manual"] += int(
                    rec["manual_pred"][s] == truth[s])
    # Point number for strip s: top strips are points 13..24 left to
    # right, bottom strips points 12..1 left to right.
    ow_by_strip = {}
    for s in range(24):
        st = dict(strip_stats[s])
        st["pred_signs_auto"] = dict(st["pred_signs_auto"])
        st["point_number"] = 13 + s if s < 12 else 24 - s
        st["row"] = "top" if s < 12 else "bottom"
        st["column"] = s % 12
        st["center_x"] = POINT_X[s % 12]
        disps = np.array([f["disp_strip_centers"][s]
                          for f in ow_frames.values()])
        st["disp_mean"] = disps.mean(0).tolist()
        st["disp_std"] = disps.std(0).tolist()
        ow_by_strip[str(s)] = st

    def ow_agg(mode):
        pred = np.array([r[mode + "_pred"][:24] for r in ow_detail])
        truth = np.array([r["truth"][:24] for r in ow_detail])
        occ = truth != 0
        return {"per_point": float((pred == truth).mean()),
                "empty_accuracy": float((pred[~occ] == 0).mean()),
                "empty_to_occupied": int(((~occ) & (pred != 0)).sum()),
                "empty_n": int((~occ).sum()),
                "occupied_accuracy": float((pred[occ] == truth[occ]).mean()),
                "occupied_n": int(occ.sum())}

    result = {
        "note": "expanded94 partly development-set; auto vs manual/refit "
                "corners in rectified strip coordinates; Ow diagnosis "
                "with v8 totals DP; no pristine/unseen/additions rows",
        "detected_missing_auto": detected,
        "summary": summary,
        "ow": {"manual": ow_agg("manual"), "auto": ow_agg("auto"),
               "by_strip": ow_by_strip, "frames": ow_detail},
        "per_frame": per_frame,
    }
    out = os.path.join(HERE, "diagnosis-corners-v9.json")
    with open(out, "w") as f:
        json.dump(result, f, indent=1)
    print("wrote", out)
    e = summary["expanded94"]
    for k in ("translation_center_dx", "translation_center_dy",
              "scale_x_minus_1", "scale_y_minus_1", "rotation_deg",
              "shear_dx_per_y", "shear_dy_per_x", "strip_dx", "strip_dy",
              "base_dx", "base_dy", "strip_disp_norm"):
        q = e[k]
        print(k, "mean %.3f std %.3f meanabs %.3f q10 %.3f q50 %.3f q90 %.3f"
              % (q["mean"], q["std"], q["mean_abs"], q["q"]["10"],
                 q["q"]["50"], q["q"]["90"]))
    print("dx by column", [round(v, 2) for v in e["strip_dx_mean_by_column"]])
    print("dy top/bottom", round(e["strip_dy_mean_top"], 2),
          round(e["strip_dy_mean_bottom"], 2))
    print("frac |dx|>4/8/11", e["frac_strips_abs_dx_gt_4"],
          e["frac_strips_abs_dx_gt_8"], e["frac_strips_abs_dx_gt_11"])
    for s, v in summary["by_source"].items():
        print(s, v["frames"],
              "tdx %.2f tdy %.2f sx-1 %.3f sy-1 %.3f rot %.2f stripdx %.2f+-%.2f"
              % (v["translation_center_dx"]["mean"],
                 v["translation_center_dy"]["mean"],
                 v["scale_x_minus_1"]["mean"], v["scale_y_minus_1"]["mean"],
                 v["rotation_deg"]["mean"], v["strip_dx"]["mean"],
                 v["strip_dx"]["std"]))
    print("Ow manual", result["ow"]["manual"])
    print("Ow auto", result["ow"]["auto"])
    for s in range(24):
        st = ow_by_strip[str(s)]
        if st["empty_to_occ_auto"] or st["empty_n"]:
            print("strip", s, "point", st["point_number"], st["row"],
                  "col", st["column"], "empty", st["empty_n"],
                  "e2o auto", st["empty_to_occ_auto"],
                  "manual", st["empty_to_occ_manual"],
                  "occ", st["occ_n"], "occCorrA", st["occ_correct_auto"],
                  "disp", [round(v, 2) for v in st["disp_mean"]],
                  "preds", st["pred_signs_auto"],
                  "neighOccErr", st["neighbor_occ_when_error"])


if __name__ == "__main__":
    main()
