#!/usr/bin/env python3
"""Automatic board field corner detection prototype (numpy + PIL only).

No OpenCV in this environment, so this is a hand-rolled edge and
projection-profile rectangle search:

1. Downscale to width 640, grayscale, light blur.
2. Gradient maps |gx| (vertical edges) and |gy| (horizontal edges),
   capped, then dilated by 2 px across the edge normal so a side a
   couple of pixels off still gets support.
3. Candidate side positions are peaks of the row projection of |gy|
   and the column projection of |gx|.
4. Every candidate rectangle with plausible field geometry (height
   45 to 98 percent of image height, width above 30 percent of image
   width, width/height ratio 0.88 to 1.38) is scored by mean edge
   support along its four sides, plus a bonus for a vertical edge
   near the horizontal center (the bar), minus a mild penalty for
   aspect ratio far from 1.08. Variants tried on these same frames
   and rejected: interior edge density bonus (attracted broadcast
   overlay panels, mean error 64 px), stronger aspect-ratio penalty
   (58 px at penalty 20, 55 px at 40, versus 49 px at 6), narrower
   or no full-resolution side refinement (53 to 54 px versus 49 px
   with plus/minus 20 px refinement). The dominant failure is
   picking outer tray or rail edges instead of the field edge, so
   rectangles run too wide, worst on a-NjHUOIo8w, b8Ncyz-tht0, and
   6KkgZf582ro. See the honesty note below. Integral images make side support O(1).
5. Each side is refined at full resolution: within plus/minus 20 px,
   pick the row or column with the strongest mean gradient along the
   side segment (trimmed 5 percent at each end), twice.

Assumptions, stated plainly: the field is an axis-aligned rectangle
(true for all 61 manual quads here, broadcast overhead cameras; a
tilted phone photo would break this), the field edges are long
straight lines, and there is a bar edge near the center. Broadcast
overlays, score panels, trays, and the outer board frame all produce
competing long edges, which is the main failure mode.

Honesty note: this prototype was developed while measuring against
these same 61 frames and their manual corners. Its numbers are a
development-set measurement, not held-out generalization. Do not
quote them as expected accuracy on new sources without a fresh
held-out check. Frames are local only, never committed.
"""

import os
import sys
from collections import defaultdict

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eval_real as E

WORK_WIDTH = 640
GRAD_CAP = 60.0
N_PEAKS = 28
PEAK_DIST = 8
BAR_WEIGHT = 0.35
RATIO_PENALTY = 6.0
RATIO_CENTER = 1.08
INTERIOR_WEIGHT = 0.0  # tried 0.5: hurt, attracted overlay panels


def _gradient_maps(gray):
    gx = np.zeros_like(gray)
    gy = np.zeros_like(gray)
    gx[:, 1:-1] = gray[:, 2:] - gray[:, :-2]
    gy[1:-1, :] = gray[2:, :] - gray[:-2, :]
    return np.minimum(np.abs(gx), GRAD_CAP), np.minimum(np.abs(gy), GRAD_CAP)


def _dilate(mat, axis, radius=2):
    out = mat.copy()
    for d in range(1, radius + 1):
        out = np.maximum(out, np.roll(mat, d, axis=axis))
        out = np.maximum(out, np.roll(mat, -d, axis=axis))
    return out


def _peaks(profile, k=N_PEAKS, dist=PEAK_DIST):
    order = np.argsort(profile)[::-1]
    chosen = []
    for i in order:
        i = int(i)
        if all(abs(i - j) > dist for j in chosen):
            chosen.append(i)
        if len(chosen) >= k:
            break
    return sorted(chosen)


def _integral(mat):
    return np.pad(mat, ((1, 0), (1, 0))).cumsum(0).cumsum(1)


def _search_rectangle(gray_small):
    """Best field rectangle (left, top, right, bottom) in small coords."""
    h, w = gray_small.shape
    v_map, h_map = _gradient_maps(gray_small)
    v_dil = _dilate(v_map, axis=1)   # vertical edges, tolerate x offset
    h_dil = _dilate(h_map, axis=0)   # horizontal edges, tolerate y offset
    ys = _peaks(h_map.mean(axis=1))
    xs = _peaks(v_map.mean(axis=0))
    hi = _integral(h_dil)
    vi = _integral(v_dil)
    ii = _integral((v_map + h_map) / 2.0)

    def hseg(y, left, rights):
        return (hi[y + 1, rights + 1] - hi[y, rights + 1]
                - hi[y + 1, left] + hi[y, left]) / (rights - left + 1)

    def vseg(cols, top, bot):
        return (vi[bot + 1, cols + 1] - vi[top, cols + 1]
                - vi[bot + 1, cols] + vi[top, cols]) / (bot - top + 1)

    best = None  # (score, left, top, right, bot)
    xs_arr = np.array(xs)
    for top in ys:
        for bot in ys:
            height = bot - top
            if height < 0.45 * h or height > 0.98 * h:
                continue
            # Bar support: mean vertical-edge strength per column over
            # this row span, max-filtered over plus/minus 6 px.
            barcol = (vi[bot + 1, 1:] - vi[top, 1:]
                      - vi[bot + 1, :-1] + vi[top, :-1]) / (height + 1)
            bar_max = barcol.copy()
            for d in range(1, 7):
                bar_max[d:] = np.maximum(bar_max[d:], barcol[:-d])
                bar_max[:-d] = np.maximum(bar_max[:-d], barcol[d:])
            for left in xs:
                rights = xs_arr[xs_arr > left]
                if len(rights) == 0:
                    continue
                widths = rights - left
                ratio = widths / height
                ok = (widths > 0.30 * w) & (ratio >= 0.88) & (ratio <= 1.38)
                if not ok.any():
                    continue
                rights, widths, ratio = rights[ok], widths[ok], ratio[ok]
                edge = (hseg(top, left, rights) + hseg(bot, left, rights)
                        + vseg(np.array([left]), top, bot)[0]
                        + vseg(rights, top, bot)) / 4.0
                centers = (left + rights) // 2
                interior = (ii[bot + 1, rights + 1] - ii[top, rights + 1]
                            - ii[bot + 1, left] + ii[top, left]) / (
                                (bot - top + 1) * (rights - left + 1))
                score = (edge + BAR_WEIGHT * bar_max[centers]
                         + INTERIOR_WEIGHT * interior
                         - RATIO_PENALTY * np.abs(np.log(ratio / RATIO_CENTER)))
                j = int(np.argmax(score))
                if best is None or score[j] > best[0]:
                    best = (float(score[j]), int(left), int(top),
                            int(rights[j]), int(bot))
    return best


def _refine_sides(gray_full, rect, search=20):
    """Refine each side at full resolution by gradient projection."""
    v_map, h_map = _gradient_maps(gray_full)
    left, top, right, bot = [float(v) for v in rect]
    H, W = gray_full.shape
    for _ in range(2):
        wdt, hgt = right - left, bot - top
        x0, x1 = int(left + 0.05 * wdt), int(right - 0.05 * wdt)
        y0, y1 = int(top + 0.05 * hgt), int(bot - 0.05 * hgt)
        row_prof = h_map[:, x0:x1].mean(axis=1)
        col_prof = v_map[y0:y1, :].mean(axis=0)
        # Smooth profiles over 3 px before picking the peak.
        row_prof = np.convolve(row_prof, np.ones(3) / 3, mode="same")
        col_prof = np.convolve(col_prof, np.ones(3) / 3, mode="same")

        def pick(profile, center, limit):
            lo = max(0, int(round(center)) - search)
            hi_ = min(limit, int(round(center)) + search + 1)
            return float(lo + int(np.argmax(profile[lo:hi_])))

        top = pick(row_prof, top, H)
        bot = pick(row_prof, bot, H)
        left = pick(col_prof, left, W)
        right = pick(col_prof, right, W)
    return left, top, right, bot


def detect_corners(path):
    """Return ([TL, TR, BR, BL] corners in image px, score) or (None, None)."""
    im = Image.open(path).convert("L")
    W, H = im.size
    scale = WORK_WIDTH / W
    small = im.resize((WORK_WIDTH, max(1, int(round(H * scale)))))
    gray_small = np.asarray(small).astype(np.float32)
    gray_small = (gray_small + np.roll(gray_small, 1, 0)
                  + np.roll(gray_small, -1, 0) + np.roll(gray_small, 1, 1)
                  + np.roll(gray_small, -1, 1)) / 5.0
    found = _search_rectangle(gray_small)
    if found is None:
        return None, None
    score, left, top, right, bot = found
    inv = 1.0 / scale
    rect = (left * inv, top * inv, right * inv, bot * inv)
    gray_full = np.asarray(im).astype(np.float32)
    left, top, right, bot = _refine_sides(gray_full, rect)
    corners = [(left, top), (right, top), (right, bot), (left, bot)]
    return corners, score


def evaluate_auto_corners(rows, model):
    """Corner error vs manual + downstream raw decoding, auto vs manual."""
    per_frame = []
    auto_by_path = {}
    errors = []
    for row in rows:
        manual, _ = E.resolve_corners(row)
        auto, score = detect_corners(row["frame_path"])
        if auto is None:
            per_frame.append({"source_id": row["source_id"],
                              "frame": os.path.basename(row["frame_path"]),
                              "detected": False})
            continue
        auto_by_path[row["frame_path"]] = auto
        err = np.sqrt(((np.array(auto) - np.array(manual)) ** 2).sum(axis=1))
        errors.append(err)
        per_frame.append({
            "source_id": row["source_id"],
            "frame": os.path.basename(row["frame_path"]),
            "detected": True,
            "score": score,
            "manual_corners": [[float(x), float(y)] for x, y in manual],
            "auto_corners": [[float(x), float(y)] for x, y in auto],
            "corner_errors_px": [float(v) for v in err],
            "mean_corner_error_px": float(err.mean()),
        })
    errors = np.array(errors) if errors else np.zeros((0, 4))

    by_source = defaultdict(list)
    for pf in per_frame:
        if pf["detected"]:
            by_source[pf["source_id"]].append(pf["mean_corner_error_px"])

    detected_rows = [r for r in rows if r["frame_path"] in auto_by_path]
    manual_records = E.collect_predictions(detected_rows, model, decode="raw")
    auto_records = E.collect_predictions(
        detected_rows, model, decode="raw",
        corners_override=lambda row, corners: auto_by_path[row["frame_path"]])
    auto_dp_records = E.collect_predictions(
        detected_rows, model, decode="dp",
        corners_override=lambda row, corners: auto_by_path[row["frame_path"]])

    return {
        "method": "edge projection-profile rectangle search, numpy/PIL, "
                  "axis-aligned assumption; developed and measured on the "
                  "same 61 frames, so this is a development-set prototype "
                  "measurement, not held-out generalization",
        "n_frames": len(rows),
        "n_detected": int(len(errors)),
        "mean_corner_error_px": float(errors.mean()) if len(errors) else None,
        "median_corner_error_px": float(np.median(errors)) if len(errors) else None,
        "frac_corners_within_10px": float((errors <= 10).mean()) if len(errors) else None,
        "frac_corners_within_20px": float((errors <= 20).mean()) if len(errors) else None,
        "frac_corners_within_40px": float((errors <= 40).mean()) if len(errors) else None,
        "frac_frames_mean_error_within_20px": (
            float((errors.mean(axis=1) <= 20).mean()) if len(errors) else None),
        "per_source_mean_corner_error_px": {
            s: float(np.mean(v)) for s, v in sorted(by_source.items())},
        "downstream_manual": E.summarize(manual_records),
        "downstream_auto": E.summarize(auto_records),
        "downstream_auto_dp": E.summarize(auto_dp_records),
        "per_frame": per_frame,
    }
