#!/usr/bin/env python3
"""Evaluate the real-image strip prototype: count ensemble, margin correction, and checker color."""
import argparse
import json
from pathlib import Path

import numpy as np
import torch
from PIL import Image

import common as C
import bar as B
from model import StripCountNet, StripCountWideNet, StripOffsetNet

MODES = {
    "rgb": C.normalize_strip,
    "gray": C.normalize_gray,
    "rgbg": C.normalize_rgb_gray,
}
SIGN_ROWS = slice(8, 18)
SIGN_COLS = slice(4, 18)
NEG_OFFSET_CUTOFF = -1.5
NEG_OFFSET_DX = -2
POS_OFFSET_RANGE = (1.0, 2.0)
POS_OFFSET_DX = 1
EDGE_SHRINK_MIN_COUNT = 6
EDGE_SHRINK_DX = 4
MAX_ON_BOARD = 30


def transform_wide(wide, dy, dx=0.0, out_w=C.STRIP_W):
    pt, pb, pl, pr = 32, 32, 8, 8
    padded = np.pad(wide, ((pt, pb), (pl, pr), (0, 0)), mode="edge")
    img = Image.fromarray(padded.clip(0, 255).astype(np.uint8))
    xc, yc = out_w / 2.0 - 0.5, 39.5
    cx = pl + C.WIDE_LEFT + 7.5 + dx
    cy = pt + 39.5 + dy
    out = img.transform(
        (out_w, C.STRIP_H), Image.AFFINE,
        (1.0, 0.0, cx - xc, 0.0, 1.0, cy - yc),
        resample=Image.BILINEAR,
        fillcolor=tuple(int(v) for v in np.median(wide[0], axis=0)),
    )
    return np.asarray(out, dtype=np.float32)


def _luma(rgb):
    return 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]


def load_model(path, mode, device):
    ckpt = torch.load(path, map_location="cpu")
    in_ch = {"rgb": 3, "gray": 1, "rgbg": 4}[mode]
    if "config" in ckpt and "in_ch" in ckpt["config"]:
        in_ch = ckpt["config"]["in_ch"]
    arch = ckpt.get("config", {}).get("arch", "narrow") if isinstance(ckpt, dict) else "narrow"
    model = (StripCountWideNet(in_ch=in_ch) if arch == "wide" else StripCountNet(in_ch=in_ch))
    state = ckpt["model"] if "model" in ckpt else ckpt
    model.load_state_dict(state)
    model.input_width = int(ckpt.get("config", {}).get("input_width", C.STRIP_W)) if isinstance(ckpt, dict) else C.STRIP_W
    return model.to(device).eval()


def count_logits(models, items, device, tta_dy, dx=0.0):
    out = np.zeros((len(items), 24, 9), dtype=np.float32)
    for model, mode, weight in models:
        norm = MODES[mode]
        input_width = getattr(model, "input_width", C.STRIP_W)
        with torch.no_grad():
            for dy in tta_dy:
                for i, item in enumerate(items):
                    batch = np.stack([
                        norm(C.count_input(item["wide"][p], input_width)
                             if dy == 0 and dx == 0
                             else transform_wide(item["wide"][p], dy, dx, out_w=input_width))
                        for p in range(24)
                    ])
                    out[i] += weight * model(torch.from_numpy(batch).to(device)).cpu().numpy()
    total_weight = sum(weight for _, _, weight in models)
    out /= max(1.0, total_weight * len(tta_dy))
    return out


def load_offset_model(path, device):
    ckpt = torch.load(path, map_location="cpu")
    in_ch = ckpt.get("config", {}).get("in_ch", 4) if isinstance(ckpt, dict) else 4
    model = StripOffsetNet(in_ch=in_ch)
    model.load_state_dict(ckpt["model"] if "model" in ckpt else ckpt)
    return model.to(device).eval()


def predict_offsets(model, items, device):
    out = np.zeros((len(items), 24), dtype=np.float32)
    with torch.no_grad():
        for i, item in enumerate(items):
            batch = np.stack([
                C.normalize_rgb_gray(item["wide"][p][:80]) for p in range(24)
            ])
            out[i] = (model(torch.from_numpy(batch).to(device)).cpu().numpy() - 11.5)
    return out


def predict_counts(models, items, device, margin_threshold, tta_dy, offset_model=None,
                   occupancy_model=None):
    base_logits = count_logits(models, items, device, tta_dy)
    base = correct_counts(base_logits, margin_threshold)
    shifts = np.zeros_like(base)
    if offset_model is not None:
        offsets = predict_offsets(offset_model, items, device)
        for condition, dx in [
            (offsets < NEG_OFFSET_CUTOFF, NEG_OFFSET_DX),
            ((offsets > POS_OFFSET_RANGE[0]) & (offsets < POS_OFFSET_RANGE[1]), POS_OFFSET_DX),
        ]:
            cand = correct_counts(count_logits(models, items, device, tta_dy, dx=dx), margin_threshold)
            pick = condition & (cand > base)
            base[pick] = cand[pick]
            shifts[pick] = dx
    if (base >= EDGE_SHRINK_MIN_COUNT).any():
        edges = [
            correct_counts(count_logits(models, items, device, tta_dy, dx=dx), margin_threshold)
            for dx in (-EDGE_SHRINK_DX, EDGE_SHRINK_DX)
        ]
        pick = (base >= EDGE_SHRINK_MIN_COUNT) & (edges[0] == edges[1]) & (edges[0] < base)
        base[pick] = edges[0][pick]
    if occupancy_model is not None:
        occ = count_logits([(occupancy_model, "rgb", 1.0)], items, device, tta_dy).argmax(-1)
        base = np.where(occ == 0, 0, base)
    # At most 30 checkers exist on the board (15 per side); bar and borne-off
    # checkers only reduce that total. Trim the least-confident decrement when
    # the prediction exceeds the physical bound.
    for i in range(base.shape[0]):
        while int(base[i].sum()) > MAX_ON_BOARD:
            best_p, best_gap = -1, float("inf")
            for p in range(24):
                k = int(base[i, p])
                if k <= 0 or k > 8:
                    continue
                gap = float(base_logits[i, p, k] - base_logits[i, p, k - 1])
                if gap < best_gap:
                    best_p, best_gap = p, gap
            if best_p < 0:
                break
            base[i, best_p] -= 1
    return base, shifts


def correct_counts(logits, margin_threshold):
    pred = logits.argmax(-1).copy()
    if margin_threshold > 0:
        for i in range(pred.shape[0]):
            for p in range(pred.shape[1]):
                k = int(pred[i, p])
                if k > 0 and float(logits[i, p, k] - logits[i, p, :k].max()) < margin_threshold:
                    pred[i, p] = int(logits[i, p, :k].argmax())
    return pred


def color_threshold(item, counts):
    occupied = np.where(counts > 0)[0]
    if len(occupied) == 0:
        return None
    values = []
    for p in occupied:
        raw = item["wide"][p][SIGN_ROWS, SIGN_COLS].reshape(-1, 3)
        values.append(float(_luma(np.median(raw, axis=0))))
    values = np.asarray(values)
    c0, c1 = np.percentile(values, 20), np.percentile(values, 80)
    if c0 == c1:
        return None
    for _ in range(30):
        group = values > (c0 + c1) / 2
        if group.all() or (~group).all():
            break
        c0, c1 = values[~group].mean(), values[group].mean()
    if c0 == c1:
        return None
    return float((c0 + c1) / 2)


def color_signs(item, counts):
    signs = np.zeros(24, dtype=np.int64)
    occupied = np.where(counts > 0)[0]
    if len(occupied) == 0:
        return signs
    values = []
    for p in occupied:
        raw = item["wide"][p][SIGN_ROWS, SIGN_COLS].reshape(-1, 3)
        values.append(float(_luma(np.median(raw, axis=0))))
    values = np.asarray(values)
    c0, c1 = np.percentile(values, 20), np.percentile(values, 80)
    if c0 == c1:
        return signs
    for _ in range(30):
        group = values > (c0 + c1) / 2
        if group.all() or (~group).all():
            break
        c0, c1 = values[~group].mean(), values[group].mean()
    if c0 == c1:
        return signs
    threshold = (c0 + c1) / 2
    scores = values - threshold
    counts_on = np.asarray([int(counts[p]) for p in occupied], dtype=np.int64)
    total_checkers = int(counts_on.sum())
    lo = max(0, total_checkers - 15)
    hi = min(15, total_checkers)
    if lo > hi:
        for j, p in enumerate(occupied):
            signs[p] = 1 if values[j] > threshold else -1
        return signs
    # Each side has at most 15 checkers: choose the highest-color-score
    # positive subset whose checker count fits both sides.
    n = len(occupied)
    dp = np.full((n + 1, hi + 1), -1e9)
    take = np.zeros((n + 1, hi + 1), dtype=bool)
    dp[0, 0] = 0.0
    for j in range(n):
        c = int(counts_on[j])
        w = float(scores[j])
        for k in range(hi + 1):
            dp[j + 1, k] = dp[j, k]
            if k >= c and dp[j, k - c] + w > dp[j + 1, k] + 1e-9:
                dp[j + 1, k] = dp[j, k - c] + w
                take[j + 1, k] = True
    k = max(range(lo, hi + 1), key=lambda kk: dp[n, kk])
    chosen = np.zeros(n, dtype=bool)
    for j in range(n, 0, -1):
        if take[j, k]:
            chosen[j - 1] = True
            k -= int(counts_on[j - 1])
    for j, p in enumerate(occupied):
        signs[p] = 1 if chosen[j] else -1
    return signs


def evaluate(models, items, device, margin_threshold, tta_dy, offset_model=None,
             occupancy_model=None):
    pred_counts, shifts = predict_counts(
        models, items, device, margin_threshold, tta_dy, offset_model, occupancy_model)
    count_ok = occ_ok = sign_ok = sign_total = true_occ = 0
    abs_err = 0.0
    board_exact = signed_exact = corrected = 0
    full_exact = 0
    bar_sides = bar_sides_exact = bar_nonzero = bar_nonzero_hit = 0
    bar_false_pos = 0
    corrections = 0.0
    total = len(items) * 24
    rows = []
    for i, item in enumerate(items):
        truth_counts = item["counts"]
        truth_signs = item["signs"]
        pred_signs = color_signs(item, pred_counts[i])
        pred_signed = pred_counts[i] * pred_signs
        true_signed = truth_counts * truth_signs
        count_ok += int((pred_counts[i] == truth_counts).sum())
        occ_ok += int(((pred_counts[i] > 0) == (truth_counts > 0)).sum())
        abs_err += float(np.abs(pred_counts[i] - truth_counts).sum())
        for p in range(24):
            if truth_counts[p] > 0 and pred_counts[i, p] > 0:
                sign_total += 1
                sign_ok += int(pred_signs[p] == truth_signs[p])
            true_occ += int(truth_counts[p] > 0)
        board_exact += int(np.array_equal(pred_counts[i], truth_counts))
        signed_exact += int(np.array_equal(pred_signed, true_signed))
        threshold = color_threshold(item, pred_counts[i])
        pred_bar, bar_det = B.read_bar(item["rect"], threshold)
        truth_bar_raw = item["row"].get("bar") or {}
        truth_bar = (int(truth_bar_raw.get("positive", 0)), int(truth_bar_raw.get("negative", 0)))
        pos_on = int(np.clip(pred_signed, 0, None).sum())
        neg_on = int(np.clip(-pred_signed, 0, None).sum())
        pred_bar = (min(pred_bar[0], max(0, 15 - pos_on)), min(pred_bar[1], max(0, 15 - neg_on)))
        pred_borne = (max(0, 15 - pos_on - pred_bar[0]), max(0, 15 - neg_on - pred_bar[1]))
        truth_borne_raw = item["row"].get("borne_off") or {}
        truth_borne = (int(truth_borne_raw.get("positive", 0)), int(truth_borne_raw.get("negative", 0)))
        if pred_bar == truth_bar:
            bar_sides_exact += 1
        for side in range(2):
            if truth_bar[side] > 0:
                bar_nonzero += 1
                if pred_bar[side] == truth_bar[side]:
                    bar_nonzero_hit += 1
            elif pred_bar[side] > 0:
                bar_false_pos += 1
        bar_sides += 1
        full_match = bool(np.array_equal(pred_counts[i], truth_counts)
                          and np.array_equal(pred_signed, true_signed)
                          and pred_bar == truth_bar and pred_borne == truth_borne)
        full_exact += int(full_match)
        corrections += float(np.abs(pred_counts[i] - truth_counts).sum()
                             + abs(pred_bar[0] - truth_bar[0]) + abs(pred_bar[1] - truth_bar[1])
                             + abs(pred_borne[0] - truth_borne[0]) + abs(pred_borne[1] - truth_borne[1]))
        rows.append({
            "source_id": item["source_id"],
            "timestamp_s": item["timestamp_s"],
            "pred_counts": [int(v) for v in pred_counts[i]],
            "truth_counts": [int(v) for v in truth_counts],
            "pred_signed": [int(v) for v in pred_signed],
            "truth_signed": [int(v) for v in true_signed],
            "offset_shifts": [int(v) for v in shifts[i]],
            "count_errors": int((pred_counts[i] != truth_counts).sum()),
            "pred_bar": list(pred_bar),
            "truth_bar": list(truth_bar),
            "pred_borne_off": list(pred_borne),
            "truth_borne_off": list(truth_borne),
            "bar_detection": bar_det,
            "full_board_exact": full_match,
        })
        corrected += int((shifts[i] != 0).sum())
    return {
        "frames": len(items),
        "count_acc": count_ok / max(1, total),
        "occupancy_acc": occ_ok / max(1, total),
        "mean_abs_err": abs_err / max(1, total),
        "sign_acc_on_both_occupied": sign_ok / max(1, sign_total),
        "occupied_points": true_occ,
        "count_board_exact": board_exact,
        "count_board_exact_rate": board_exact / max(1, len(items)),
        "signed_board_exact": signed_exact,
        "signed_board_exact_rate": signed_exact / max(1, len(items)),
        "offset_corrected_points": corrected,
        "bar_board_exact": bar_sides_exact,
        "bar_board_exact_rate": bar_sides_exact / max(1, len(items)),
        "bar_nonzero_recall": bar_nonzero_hit / max(1, bar_nonzero),
        "bar_false_positive_rate": bar_false_pos / max(1, bar_sides - bar_nonzero),
        "full_board_exact": full_exact,
        "full_board_exact_rate": full_exact / max(1, len(items)),
        "mean_corrections_incl_bar_off": corrections / max(1, len(items)),
        "rows": rows,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--device", default="mps" if torch.backends.mps.is_available() else "cpu")
    ap.add_argument("--margin-threshold", type=float, default=0.5)
    ap.add_argument("--tta-dy", default="0,2")
    ap.add_argument("--dataset", choices=["real", "p22", "both"], default="both")
    ap.add_argument("--offset-model", default="data/board-vision/models/real-strip-offset.pt")
    ap.add_argument("--occupancy-model", default="data/board-vision/models/real-strip-occupancy.pt")
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    models = []
    for mode, path in [("rgb", "data/board-vision/models/real-strip-rgb.pt"),
                       ("gray", "data/board-vision/models/real-strip-gray.pt")]:
        full = Path(path)
        if not full.is_absolute():
            full = C.ROOT / full
        models.append((load_model(full, mode, args.device), mode, 1.0))
    offset_model = None
    if args.offset_model.lower() not in ("", "none"):
        offset_path = Path(args.offset_model)
        if not offset_path.is_absolute():
            offset_path = C.ROOT / offset_path
        offset_model = load_offset_model(offset_path, args.device)
    occupancy_model = None
    if args.occupancy_model:
        occ_path = Path(args.occupancy_model)
        if not occ_path.is_absolute():
            occ_path = C.ROOT / occ_path
        occupancy_model = load_model(occ_path, "rgb", args.device)
    datasets = []
    if args.dataset in ("real", "both"):
        datasets.append(("real", C.REAL_CORPUS_LABELS))
    if args.dataset in ("p22", "both"):
        datasets.append(("p22", C.PRISTINE_LABELS))
    tta_dy = [float(v) for v in args.tta_dy.split(",") if v.strip()]
    report = {"margin_threshold": args.margin_threshold, "tta_dy": tta_dy,
              "offset_model": args.offset_model, "occupancy_model": args.occupancy_model}
    for name, path in datasets:
        metrics = evaluate(models, C.prepare_rows(path), args.device, args.margin_threshold,
                           tta_dy, offset_model, occupancy_model)
        report[name] = metrics
        print(name, json.dumps({k: v for k, v in metrics.items() if k != "rows"}))
    if args.out:
        Path(args.out).write_text(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
