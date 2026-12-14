#!/usr/bin/env python3
"""Rect versus quad gate validation on warped-real frames.

Real labeled frames cannot validate the gate beyond n=3 because
manual corners outside the tilted three are exact rectangles.
This applies a known perspective homography to labeled broadcast
frames (position labels unchanged, corners transformed exactly),
at tilt magnitudes matched to the real tilted frames
(nonrectangularity about 0.025) and stronger (about 0.05, 0.09).
Methods given the true warped quad: quad, its rectangle
approximation, and the gate choice at threshold 0.009 fixed
from iter7 synthetic LOSO. Also quad refinement starting from
the rectangle approximation, measuring corner recovery on real
textures. This is warped-real, not real tilted photography;
reported as such. Downstream frozen v9, totals DP, decline
below 0.6. Frames local only. No em dashes.
"""
import json
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "iter3-eval"))
import eval_real as E  # noqa: E402
from quad_refine import (refine_quad10, rect_approx,  # noqa: E402
                         nonrectangularity, homography, warp_pts)
from eval_iter10 import agg_downstream, corner_err, agg_corners  # noqa: E402

GATE_THRESHOLD = 0.009
# Far-edge shrink fractions; nonrect measured per frame.
SHRINKS = (0.04, 0.08, 0.14)


def warp_image(path, corners, shrink):
    """Perspective-warp frame so board far edge shrinks.

    Homography maps original board quad to a trapezoid with the
    top edge shrunk symmetrically by shrink fraction of board
    width, applied to the whole image via inverse mapping.
    Returns (warped array, warped corners).
    """
    im = Image.open(path).convert("RGB")
    W, H = im.size
    q = np.array(corners, float)
    width = np.linalg.norm(q[1] - q[0])
    u = (q[1] - q[0]) / width
    dst = q.copy()
    dst[0] += shrink * width * u
    dst[1] -= shrink * width * u
    # Homography original -> warped from board quad correspondence
    # plus image corners anchoring is over-determined; use quad
    # homography in unit-square form: H_dst @ inv(H_src).
    H_src = homography(q)
    H_dst = homography(dst)
    H_fwd = H_dst @ np.linalg.inv(H_src)
    H_inv = np.linalg.inv(H_fwd)
    # PIL PERSPECTIVE needs coefficients mapping output to input.
    coeffs = (H_inv / H_inv[2, 2]).ravel()[:8]
    warped = im.transform((W, H), Image.PERSPECTIVE, coeffs,
                          Image.BILINEAR)
    return np.asarray(warped), [tuple(p) for p in dst]


def main():
    v9 = E.StripModel(
        os.path.join(ROOT, "iter9-train", "sim-prototype-v9",
                     "inference_v9.py"),
        os.path.join(ROOT, "iter9-train", "model_v9.npz"))
    labels = [json.loads(l) for l in open(os.path.expanduser(
        "~/workspace/goals/backgammon-mastermind-board-scanner/"
        "hidden_files/real-eval-labels.jsonl"))]
    rows = [r for r in labels if r.get("status") == "labeled"
            and r["source_id"] != "wikimedia-commons"
            and r.get("board_corners_px")]
    # One frame per source per shrink would be small; use up to
    # 4 frames per source, deterministic stride, cap 72 frames.
    by_source = {}
    for r in rows:
        by_source.setdefault(r["source_id"], []).append(r)
    # Round-robin across sources so the cap keeps source breadth.
    chosen = []
    for k in range(4):
        for src in sorted(by_source):
            frames = by_source[src][::max(
                1, len(by_source[src]) // 4)][:4]
            if k < len(frames):
                chosen.append(frames[k])
    chosen = chosen[:36]
    print(f"frames {len(chosen)} sources {len(by_source)}",
          flush=True)

    def predict(row, arr_path, corners):
        arr = E.warp_frame(arr_path, corners)
        probs = E.probs_to_label_space(v9.predict_probs(arr),
                                       E.sign_for_row(row))
        counts, chosen_p = E.decode_totals_dp(probs)
        return counts.tolist(), [round(float(x), 4)
                                 for x in chosen_p]

    records = []
    for shrink in SHRINKS:
        for row in chosen:
            path = row["frame_path"]
            warped, true_quad = warp_image(
                path, row["board_corners_px"], shrink)
            tmp = "/tmp/iter10_warped.jpg"
            Image.fromarray(warped).save(tmp, quality=92)
            rect = rect_approx(true_quad)
            nr = nonrectangularity(true_quad)
            gate_corners = true_quad if nr > GATE_THRESHOLD else rect
            refined, qinfo = refine_quad10(tmp, rect)
            methods = dict(true_quad=true_quad, rect=rect,
                           gate=gate_corners, quad_refined=refined)
            for method, corners in methods.items():
                pred, chosen_p = predict(row, tmp, corners)
                records.append(dict(
                    source_id=row["source_id"],
                    frame=os.path.basename(path), shrink=shrink,
                    nonrect=round(float(nr), 4), method=method,
                    corner_err_px=round(
                        corner_err(corners, true_quad), 1),
                    pred=pred, chosen_prob=chosen_p,
                    truth=E.label_strips(row).tolist()))
        print("shrink", shrink, "done", flush=True)
    summary = {}
    for shrink in SHRINKS:
        summary[str(shrink)] = {}
        sel = [r for r in records if r["shrink"] == shrink]
        summary[str(shrink)]["nonrect_median"] = round(float(
            np.median([r["nonrect"] for r in sel])), 4)
        for method in ("true_quad", "rect", "gate", "quad_refined"):
            recs = [r for r in sel if r["method"] == method]
            summary[str(shrink)][method] = dict(
                downstream=agg_downstream(recs),
                corners=agg_corners(
                    [r["corner_err_px"] for r in recs]))
        # Per-frame rect versus quad win/loss on corrections.
        wins = dict(quad_better=0, rect_better=0, tie=0)
        for row in chosen:
            key = (row["source_id"], os.path.basename(
                row["frame_path"]))
            q = [r for r in sel if r["method"] == "true_quad"
                 and (r["source_id"], r["frame"]) == key][0]
            rc = [r for r in sel if r["method"] == "rect"
                  and (r["source_id"], r["frame"]) == key][0]
            cq = sum(1 for i in range(26)
                     if q["pred"][i] != q["truth"][i])
            cr = sum(1 for i in range(26)
                     if rc["pred"][i] != rc["truth"][i])
            wins["quad_better" if cq < cr else
                 "rect_better" if cr < cq else "tie"] += 1
        summary[str(shrink)]["quad_vs_rect_corrections"] = wins
    out = dict(definition="warped-real labeled frames, known "
                          "homography, labels unchanged; gate "
                          "threshold 0.009 fixed iter7; v9 frozen; "
                          "not real tilted photography",
               frames_per_shrink=len(chosen), summary=summary)
    json.dump(out, open(os.path.join(
        HERE, "metrics-warped-gate-iter10.json"), "w"), indent=1)
    with open(os.path.join(HERE, "per-frame-warped-iter10.jsonl"),
              "w") as f:
        for r in records:
            f.write(json.dumps(r) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
