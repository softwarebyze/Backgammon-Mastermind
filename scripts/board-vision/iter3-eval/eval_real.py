#!/usr/bin/env python3
"""Reusable real-frame evaluation harness for board vision strip models.

Iteration 3, child B. Standalone: numpy + PIL only, no repo imports.
Frames are local evaluation data only; never commit or redistribute them.
No real labels are used for training or tuning by this harness. It only
measures.

Model interface (same as sim-prototype-v2/inference.py, so a v3 model
with the same interface can be dropped in unchanged):

    params = module.load_params(model_path)          # optional
    probs  = module.predict_probs(rectified, params) # (28, 17)
    # or, if load_params is absent: module.predict_probs(rectified)

Rectified input: RGB array (270, 360, 3). The manual field quad
(board_corners_px, TL TR BR BL in image pixels) is warped onto the
field rect (24, 20)-(312, 250) of the 360x270 canvas, exactly as
iteration 2 did (iter2/real_eval.py warp, iter2/eval_v2.py sign rule).
Tray strips (26, 27) therefore see blank canvas and are NOT read;
borne off is assessed only through totals. Exact means all 24 points
and both bar counts correct (26 strips).

Strip order (model space, positive = higher-luminance checker set):
    0..11 top points left to right, 12..23 bottom points left to right,
    24 bar positive, 25 bar negative, 26 tray positive, 27 tray negative.
Class index c is signed count c - 8.

Label convention (real-eval-labels.jsonl): points[0] is point 1 at
bottom right, proceeding left along the bottom to point 12, then
point 13 at top left proceeding right to point 24. Positive counts are
positive_color checkers. Sign conversion to label space follows
iteration 2: label positive counts as the light set when positive_color
is white, red, or green; otherwise all signs flip and the bar (and
tray) strip pair swaps.

Corners: rows with board_corners_px use them (34 of 61 labeled rows).
The other 27 rows use the per-source manual corners from iteration 2
(FALLBACK_CORNERS below, copied verbatim from iter2/real_eval.py;
wikimedia rows are keyed by filename). Those fallback corners were
estimated per source from grid overlays for fixed broadcast cameras.

Decoding options:
    raw   per-strip argmax (iteration 2 definition).
    dp    totals-constrained DP over the 24 points + 2 bar strips,
          maximizing summed log probability subject to each side
          totaling at most 15, with borne off as free slack
          (borne_off = 15 - points - bar per side). This is the
          correct totals decoding for this warp, because the tray
          is outside the warped field. Bar strips are restricted to
          their own sign.
    dp28  ablation only: DP over all 28 strips including the tray
          strip probabilities, each side totaling exactly 15. The
          tray strips see blank canvas in this warp, so their
          probabilities are meaningless, and the class cap of 8
          cannot represent borne-off counts above 8. Included to
          measure how much damage reading the blank tray does.
          Do not use dp28 for model selection.

Metrics (overall and per source): exact rate (26 strips), per-point
accuracy (24 points), per-strip accuracy (26), mean corrections
(wrong strips among 26 per frame), mean absolute count error,
decline rate (min chosen-class probability over 26 strips below the
decline threshold, default 0.6, iteration 2 definition),
exact among accepted, and confident-wrong count. Confident-wrong
uses the iteration 2 real-eval definition: mean strip confidence
>= 0.90 and min strip confidence >= 0.75 over the 26 strips, and the
board is wrong. A stricter variant that also requires predicted
points+bar totals of exactly 15/15 is reported alongside as
confident_wrong_strict_totals. For dp decoding, confidence means the
probability of the chosen class; for raw decoding that is the max
probability, so raw numbers reproduce iteration 2 exactly.

Usage:
    python3 eval_real.py \
        --inference ~/workspace/board-vision-sim-loop/sim-prototype-v2/inference.py \
        --model ~/workspace/board-vision-sim-loop/sim-prototype-v2/model_v2.npz \
        --labels ~/workspace/goals/backgammon-mastermind-board-scanner/hidden_files/real-eval-labels.jsonl \
        --decode raw --out metrics-raw.json --per-frame per-frame-raw.jsonl

Defaults point at the v2 model and the current labels file so a bare
run reproduces the iteration 2 v2 numbers (exact 0/61, per-point
60.2 percent, mean corrections 10.25, decline 100 percent,
confident-wrong 0).
"""

import argparse
import importlib.util
import json
import os
import sys
from collections import defaultdict

import numpy as np
from PIL import Image, ImageDraw

CANVAS_W, CANVAS_H = 360, 270
FIELD_DST = [(24, 20), (312, 20), (312, 250), (24, 250)]  # TL TR BR BL
CANVAS_FILL = (110, 96, 74)
N_STRIPS = 28
LABEL_OFFSET = 8
LIGHT_POSITIVE = {"white", "red", "green", "cream", "mint", "yellow"}  # iter8 fix: positive_color is the lighter set by labeling convention; cream/mint/yellow were flipped (Danish n4vUXc_UE6k, DZvi938AG-k)

# Per-source manual corners from iter2/real_eval.py, verbatim. Used only
# for labeled rows without board_corners_px. Wikimedia keyed by filename.
FALLBACK_CORNERS = {
    "PPu38oxZNaE": [(238, 42), (868, 42), (868, 668), (238, 668)],
    "cKO7bBCb7II": [(295, 35), (1090, 35), (1090, 675), (295, 675)],
    "rACn3XKLOMM": [(365, 35), (1055, 35), (1055, 675), (365, 675)],
    "6KkgZf582ro": [(275, 15), (970, 15), (970, 700), (275, 700)],
    "a-NjHUOIo8w": [(445, 65), (1085, 65), (1085, 650), (445, 650)],
    "Tavli_Board_with_slots_jpg.jpg": [(255, 105), (995, 105), (995, 800), (255, 800)],
    "Tavli_Board_without_slots_traditional_1960s_jpg.jpg": [(185, 125), (1065, 125), (1065, 975), (185, 975)],
}

DEFAULT_LABELS = os.path.expanduser(
    "~/workspace/goals/backgammon-mastermind-board-scanner/hidden_files/real-eval-labels.jsonl")
DEFAULT_INFERENCE = os.path.expanduser(
    "~/workspace/board-vision-sim-loop/sim-prototype-v2/inference.py")
DEFAULT_MODEL = os.path.expanduser(
    "~/workspace/board-vision-sim-loop/sim-prototype-v2/model_v2.npz")


# ---------------------------------------------------------------- labels

def load_labels(path):
    """Return labeled rows only (status == 'labeled')."""
    rows = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            if r.get("status") == "labeled":
                rows.append(r)
    return rows


def resolve_corners(row):
    """Manual field corners TL TR BR BL, or None. Also returns origin."""
    if row.get("board_corners_px"):
        return [tuple(float(v) for v in c) for c in row["board_corners_px"]], "row"
    if row.get("board_corners"):
        return [tuple(float(v) for v in c) for c in row["board_corners"]], "row"
    key = (os.path.basename(row["frame_path"])
           if row["source_id"] == "wikimedia-commons" else row["source_id"])
    if key in FALLBACK_CORNERS:
        return [(float(x), float(y)) for x, y in FALLBACK_CORNERS[key]], "fallback_per_source"
    return None, "missing"


def label_strips(row):
    """28 signed counts in strip order, positive = label positive color."""
    pts = row["points"]
    strips = [0] * 28
    for i in range(12):
        strips[i] = pts[12 + i]       # top left to right = points 13..24
        strips[12 + i] = pts[11 - i]  # bottom left to right = points 12..1
    strips[24] = row["bar"]["positive"]
    strips[25] = -row["bar"]["negative"]
    strips[26] = row["borne_off"]["positive"]
    strips[27] = -row["borne_off"]["negative"]
    return np.array(strips, dtype=int)


def sign_for_row(row):
    """+1 if label positive is the light (model positive) set, else -1."""
    return 1 if row["positive_color"] in LIGHT_POSITIVE else -1


# ------------------------------------------------------------------ warp

def perspective_coeffs(dst, src):
    """PIL PERSPECTIVE coefficients mapping output (dst) to input (src).

    PIL transform needs, for each output pixel (x, y), the input pixel
    ((a x + b y + c) / (g x + h y + 1), (d x + e y + f) / (g x + h y + 1)).
    Solve the 8x8 system from the four corner correspondences.
    """
    A, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        b.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        b.append(v)
    return np.linalg.solve(np.array(A, dtype=float), np.array(b, dtype=float))


def warp_frame(path, corners):
    """Warp the field quad onto FIELD_DST of a 360x270 canvas (iter2 warp)."""
    im = Image.open(path).convert("RGB")
    coeffs = perspective_coeffs(FIELD_DST, corners)
    warped = im.transform((CANVAS_W, CANVAS_H), Image.PERSPECTIVE,
                          coeffs, resample=Image.BILINEAR)
    canvas = Image.new("RGB", (CANVAS_W, CANVAS_H), CANVAS_FILL)
    mask = Image.new("L", (CANVAS_W, CANVAS_H), 0)
    ImageDraw.Draw(mask).rectangle([24, 20, 312, 250], fill=255)
    canvas.paste(warped, (0, 0), mask)
    return np.asarray(canvas)


# ----------------------------------------------------------------- model

def load_inference_module(path):
    spec = importlib.util.spec_from_file_location("board_inference", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class StripModel:
    """Wraps an inference module + optional weights file."""

    def __init__(self, inference_path, model_path=None):
        self.module = load_inference_module(inference_path)
        self.params = None
        if hasattr(self.module, "load_params"):
            self.params = self.module.load_params(model_path)

    def predict_probs(self, rectified):
        """Rectified (270, 360, 3) array -> (28, 17) probabilities."""
        if self.params is not None:
            probs = self.module.predict_probs(rectified, self.params)
        else:
            probs = self.module.predict_probs(rectified)
        probs = np.asarray(probs, dtype=np.float64)
        if probs.shape != (N_STRIPS, 17):
            raise ValueError(f"expected probs shape (28, 17), got {probs.shape}")
        return probs


def probs_to_label_space(probs, sign):
    """Convert (28, 17) model-space probs to label-positive space.

    sign +1: unchanged. sign -1: point strip classes flip (count c
    becomes -c, i.e. reverse the class axis) and the bar pair and tray
    pair swap strips and flip, because strip 24/26 hold the light set
    in model space and the label positive set is the dark set.
    """
    if sign > 0:
        return probs.copy()
    out = probs[:, ::-1].copy()
    out[24] = probs[25, ::-1]
    out[25] = probs[24, ::-1]
    out[26] = probs[27, ::-1]
    out[27] = probs[26, ::-1]
    return out


# --------------------------------------------------------------- decoding

def decode_raw(probs_label):
    """Per-strip argmax. Returns (counts (28,), chosen prob (28,))."""
    idx = probs_label.argmax(axis=1)
    counts = idx - LABEL_OFFSET
    chosen = probs_label[np.arange(N_STRIPS), idx]
    return counts, chosen


# Allowed signed counts per strip for totals DP, in label space.
def _allowed_counts(strip, include_tray):
    if strip < 24:
        return list(range(-8, 9))
    if strip in (24, 26):      # bar positive, tray positive
        return list(range(0, 9))
    return list(range(-8, 1))  # bar negative, tray negative


def decode_totals_dp(probs_label, include_tray=False):
    """Totals-constrained DP decoding in label space.

    Maximizes summed log probability over strips subject to per-side
    totals. With include_tray=False (the 'dp' mode) only strips 0..25
    are decoded, each side totals at most 15, and borne off is the
    free slack remainder; returned counts for strips 26/27 are that
    inferred borne-off (positive, negative as signed counts). With
    include_tray=True (the 'dp28' ablation) all 28 strips are decoded
    and each side must total exactly 15.

    Returns (counts (28,), chosen prob (28,)). Chosen prob for slack
    borne-off strips in dp mode is 1.0 by construction (not a model
    probability); metrics use strips 0..25 only.
    """
    strips = list(range(28 if include_tray else 26))
    logp = np.log(np.maximum(probs_label, 1e-12))
    NEG = -1e18
    # dp[pos][neg] = best score; backpointers per strip layer.
    dp = np.full((16, 16), NEG)
    dp[0, 0] = 0.0
    back = []  # per strip: dict (pos, neg) -> (prev_pos, prev_neg, count)
    for s in strips:
        ndp = np.full((16, 16), NEG)
        bp = {}
        for count in _allowed_counts(s, include_tray):
            dpos = count if count > 0 else 0
            dneg = -count if count < 0 else 0
            score = logp[s, count + LABEL_OFFSET]
            cand = np.full((16, 16), NEG)
            cand[dpos:, dneg:] = dp[:16 - dpos, :16 - dneg] + score
            better = cand > ndp
            if better.any():
                ndp = np.where(better, cand, ndp)
                for pos, neg in zip(*np.where(better)):
                    bp[(int(pos), int(neg))] = (int(pos - dpos), int(neg - dneg), count)
        dp = ndp
        back.append(bp)
    if include_tray:
        end = (15, 15)
        if dp[end] <= NEG / 2:
            raise ValueError("dp28 infeasible: cannot reach 15/15")
    else:
        end = tuple(int(v) for v in np.unravel_index(np.argmax(dp), dp.shape))
    counts = np.zeros(28, dtype=int)
    chosen = np.ones(28, dtype=float)
    pos, neg = end
    for layer in range(len(strips) - 1, -1, -1):
        prev_pos, prev_neg, count = back[layer][(pos, neg)]
        s = strips[layer]
        counts[s] = count
        chosen[s] = probs_label[s, count + LABEL_OFFSET]
        pos, neg = prev_pos, prev_neg
    if not include_tray:
        counts[26] = 15 - end[0]    # inferred borne off, positive
        counts[27] = -(15 - end[1])  # inferred borne off, negative
    return counts, chosen


DECODERS = {
    "raw": lambda p: decode_raw(p),
    "dp": lambda p: decode_totals_dp(p, include_tray=False),
    "dp28": lambda p: decode_totals_dp(p, include_tray=True),
}


# -------------------------------------------------------------- evaluation

def collect_predictions(rows, model, decode="raw", corners_override=None):
    """Run the model on every labeled row. Returns list of record dicts.

    corners_override, if given, is a function (row, corners) -> corners,
    used by the jitter and auto-corner analyses. Records keep the full
    label-space probability matrix so calibration and re-decoding do
    not need to rerun the model.
    """
    decoder = DECODERS[decode]
    records = []
    for row in rows:
        corners, origin = resolve_corners(row)
        if corners is None:
            raise ValueError(f"no corners for {row['source_id']} {row['frame_path']}")
        if corners_override is not None:
            corners = corners_override(row, corners)
        arr = warp_frame(row["frame_path"], corners)
        probs_model = model.predict_probs(arr)
        sign = sign_for_row(row)
        probs_label = probs_to_label_space(probs_model, sign)
        counts, chosen = decoder(probs_label)
        records.append({
            "source_id": row["source_id"],
            "frame": os.path.basename(row["frame_path"]),
            "frame_path": row["frame_path"],
            "corners": corners,
            "corners_origin": origin,
            "sign": sign,
            "positive_color": row["positive_color"],
            "negative_color": row["negative_color"],
            "truth": label_strips(row),
            "pred": counts,
            "chosen_prob": chosen,
            "probs_label": probs_label,
            "decode": decode,
        })
    return records


def summarize(records, decline_threshold=0.6):
    """Metrics over a set of records (26 strips: points + bar)."""
    if not records:
        return {"n": 0}
    pred = np.array([r["pred"] for r in records])
    truth = np.array([r["truth"] for r in records])
    chosen = np.array([r["chosen_prob"] for r in records])
    wrong26 = pred[:, :26] != truth[:, :26]
    exact = ~wrong26.any(axis=1)
    conf_mean = chosen[:, :26].mean(axis=1)
    conf_min = chosen[:, :26].min(axis=1)
    decline = conf_min < decline_threshold
    confident = (conf_mean >= 0.90) & (conf_min >= 0.75)
    pos_tot = np.where(pred[:, :26] > 0, pred[:, :26], 0).sum(axis=1)
    neg_tot = np.where(pred[:, :26] < 0, -pred[:, :26], 0).sum(axis=1)
    totals_exact = (pos_tot == 15) & (neg_tot == 15)
    n = len(records)
    return {
        "n": n,
        "exact": float(exact.mean()),
        "exact_count": int(exact.sum()),
        "per_point": float(1.0 - wrong26[:, :24].mean()),
        "per_strip26": float(1.0 - wrong26.mean()),
        "mean_corrections": float(wrong26.sum(axis=1).mean()),
        "mean_abs_count_error": float(np.abs(pred[:, :26] - truth[:, :26]).mean()),
        "decline_rate": float(decline.mean()),
        "decline_threshold": decline_threshold,
        "accepted": int((~decline).sum()),
        "exact_among_accepted": (float(exact[~decline].mean())
                                 if (~decline).any() else None),
        "confident_wrong": int((confident & ~exact).sum()),
        "confident_wrong_strict_totals": int((confident & totals_exact & ~exact).sum()),
        "mean_min_confidence": float(conf_min.mean()),
        "mean_mean_confidence": float(conf_mean.mean()),
    }


def evaluate(records, decline_threshold=0.6):
    """Overall + per-source metrics."""
    by_source = defaultdict(list)
    for r in records:
        by_source[r["source_id"]].append(r)
    return {
        "overall": summarize(records, decline_threshold),
        "per_source": {s: summarize(by_source[s], decline_threshold)
                       for s in sorted(by_source)},
    }


def record_to_jsonable(r):
    return {
        "source_id": r["source_id"],
        "frame": r["frame"],
        "corners_origin": r["corners_origin"],
        "decode": r["decode"],
        "pred": [int(v) for v in r["pred"]],
        "truth": [int(v) for v in r["truth"]],
        "chosen_prob": [round(float(v), 4) for v in r["chosen_prob"]],
        "wrong_strips26": [int(i) for i in range(26) if r["pred"][i] != r["truth"][i]],
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--inference", default=DEFAULT_INFERENCE,
                    help="path to inference module (load_params + predict_probs)")
    ap.add_argument("--model", default=DEFAULT_MODEL, help="path to model weights")
    ap.add_argument("--labels", default=DEFAULT_LABELS, help="labels jsonl")
    ap.add_argument("--decode", choices=sorted(DECODERS), default="raw")
    ap.add_argument("--decline-threshold", type=float, default=0.6)
    ap.add_argument("--out", default=None, help="write metrics json here")
    ap.add_argument("--per-frame", default=None, help="write per-frame jsonl here")
    args = ap.parse_args(argv)

    rows = load_labels(args.labels)
    model = StripModel(args.inference, args.model)
    records = collect_predictions(rows, model, decode=args.decode)
    metrics = evaluate(records, decline_threshold=args.decline_threshold)
    metrics["config"] = {
        "inference": args.inference, "model": args.model,
        "labels": args.labels, "decode": args.decode,
        "n_labeled": len(rows),
        "corners_from_row": sum(1 for r in records if r["corners_origin"] == "row"),
        "corners_fallback_per_source": sum(
            1 for r in records if r["corners_origin"] == "fallback_per_source"),
    }
    print(json.dumps(metrics, indent=1))
    if args.out:
        with open(args.out, "w") as f:
            json.dump(metrics, f, indent=1)
    if args.per_frame:
        with open(args.per_frame, "w") as f:
            for r in records:
                f.write(json.dumps(record_to_jsonable(r)) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
