#!/usr/bin/env python3
"""Validate hard18 renderer families against frozen v14.

Renders synthetic boards per family, runs the frozen v14 point
head G36e1a10 plus bar head F2e2a275 (byte equality checked
against the iter12-bar file), decodes with the candidate bar DP
(single observation, gamma 2.0, temperature 1.12), and reports
the diagnosis taxonomy on the 24 points: occupied, positive,
negative, occupied-to-empty, sign flips, wrong height, heights.
Raw argmax taxonomy is reported alongside. Parameters were tuned
only against this synthetic v14 error profile, never against
pristine labels. Synthetic numbers are not real-photo accuracy.
Mandatory review retained; decline is reported, not weakened.
Frames and contact sheet are local only. No em dashes.
"""
import argparse
import json
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")
os.environ.setdefault("MKL_NUM_THREADS", "2")

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "sim-prototype-v18"))

import hard_themes_v18 as H  # noqa: E402
import prototype_v18 as P  # noqa: E402
import bar_dp  # noqa: E402
from inference_v18 import forward, PARAM_KEYS, apply_temperature  # noqa: E402

V14_MODEL = os.path.join(ROOT, "iter14-train",
                         "model_v14_candidateG36e1a10.npz")
BAR_MODEL = os.path.join(ROOT, "iter12-bar",
                         "model_bar_F2e2a275.npz")


def load_v14():
    with np.load(V14_MODEL) as z:
        point = {k: z["point_" + k].astype(np.float32)
                 for k in PARAM_KEYS}
        bar = {k: z["bar_" + k].astype(np.float32)
               for k in PARAM_KEYS}
    with np.load(BAR_MODEL) as z:
        bar_equal = all(np.array_equal(z["bar_" + k], bar[k])
                        for k in PARAM_KEYS)
    return point, bar, bar_equal


def probs_for(point, bar, feats):
    probs = np.empty((len(feats), 28, 17), dtype=np.float32)
    flat = feats.reshape(-1, P.FEAT_DIM)
    out = np.empty((len(flat), 17), dtype=np.float32)
    for s in range(0, len(flat), 4096):
        out[s:s + 4096] = forward(point, flat[s:s + 4096])
    probs[:] = out.reshape(len(feats), 28, 17)
    bar_flat = feats[:, 24:26].reshape(-1, P.FEAT_DIM)
    bar_out = np.empty((len(bar_flat), 17), dtype=np.float32)
    for s in range(0, len(bar_flat), 4096):
        bar_out[s:s + 4096] = forward(bar, bar_flat[s:s + 4096])
    probs[:, 24:26] = bar_out.reshape(len(feats), 2, 17).mean(
        axis=1, keepdims=True)
    return apply_temperature(probs.reshape(-1, 17)).reshape(probs.shape)


def taxonomy(pred, truth):
    """Diagnosis taxonomy on 24 points. pred/truth (N,28) ints."""
    p, t = pred[:, :24], truth[:, :24].astype(int)
    occ = t != 0

    def acc(mask):
        n = int(mask.sum())
        return {"n": n,
                "accuracy": float((p[mask] == t[mask]).mean())
                if n else None}

    def count(mask):
        return int(mask.sum())

    occ_n = int(occ.sum())
    o2e = count(occ & (p == 0))
    flip = count(occ & (p != 0) & ((p > 0) != (t > 0)))
    wrong_h = count(occ & (p != 0) & ((p > 0) == (t > 0))
                    & (p != t))
    heights = {}
    for h in (1, 2, 3, 4):
        heights[str(h)] = acc(np.abs(t) == h)
    heights["5+"] = acc(np.abs(t) >= 5)
    heights["1-2"] = acc((np.abs(t) >= 1) & (np.abs(t) <= 2))
    pos = acc(t > 0)
    neg = acc(t < 0)
    for name, mask in (("positive", t > 0), ("negative", t < 0)):
        d = pos if name == "positive" else neg
        d["to_empty_rate"] = float(
            (mask & (p == 0)).sum() / max(int(mask.sum()), 1))
        d["sign_flip_rate"] = float(
            (mask & (p != 0) & ((p > 0) != (t > 0))).sum()
            / max(int(mask.sum()), 1))
    return {
        "boards": int(len(t)),
        "per_point": float((p == t).mean()),
        "empty": acc(~occ),
        "occupied": acc(occ),
        "positive_occupied": pos,
        "negative_occupied": neg,
        "occupied_to_empty": o2e,
        "occupied_to_empty_rate": o2e / max(occ_n, 1),
        "sign_flips": flip,
        "sign_flip_rate": flip / max(occ_n, 1),
        "wrong_height_same_sign": wrong_h,
        "wrong_height_rate": wrong_h / max(occ_n, 1),
        "empty_to_occupied": count((~occ) & (p != 0)),
        "empty_to_occupied_rate": float(
            ((~occ) & (p != 0)).sum() / max(int((~occ).sum()), 1)),
        "heights": heights,
        "exact24_rate": float((p == t).all(axis=1).mean()),
        "mean_corrections24": float((p != t).sum(axis=1).mean()),
    }


def evaluate(point, bar, feats, labels):
    probs = probs_for(point, bar, feats)
    raw = probs.argmax(axis=2) - 8
    dp = bar_dp.decode_batch(probs, bar_dp.CANDIDATE_CONFIG)
    chosen = np.ones((len(labels), 28))
    for s in range(26):
        chosen[:, s] = probs[np.arange(len(labels)), s, dp[:, s] + 8]
    decline = chosen[:, :26].min(axis=1) < 0.6
    exact26 = (dp[:, :26] == labels[:, :26]).all(axis=1)
    out = taxonomy(dp, labels)
    out["raw"] = taxonomy(raw, labels)
    out["exact26_rate"] = float(exact26.mean())
    out["decline_rate"] = float(decline.mean())
    out["confident_wrong_count"] = int(((~decline) & (~exact26)).sum())
    out["bar_nonzero_truth"] = int((labels[:, 24:26] != 0).sum())
    out["bar_correct"] = int(
        (dp[:, 24:26] == labels[:, 24:26]).sum())
    out["bar_strips"] = int(labels[:, 24:26].size)
    return out


def theme_stats(themes):
    pos_lum = [H.luminance(t[4]) for t in themes]
    neg_lum = [H.luminance(t[5]) for t in themes]
    gaps = [a - b for a, b in zip(pos_lum, neg_lum)]

    def dist(a, b):
        return float(np.sqrt(sum((x - y) ** 2 for x, y in zip(a, b))))

    neg_bg = [min(dist(t[5], t[0]), dist(t[5], t[1]),
                  dist(t[5], t[2])) for t in themes]
    pos_bg = [min(dist(t[4], t[0]), dist(t[4], t[1]),
                  dist(t[4], t[2])) for t in themes]
    return {
        "themes": len(themes),
        "pos_luminance_mean": float(np.mean(pos_lum)),
        "neg_luminance_mean": float(np.mean(neg_lum)),
        "luminance_gap_mean": float(np.mean(gaps)),
        "luminance_gap_min": float(np.min(gaps)),
        "neg_nearest_background_dist_mean": float(np.mean(neg_bg)),
        "pos_nearest_background_dist_mean": float(np.mean(pos_bg)),
    }


def contact_sheet(path, theme_seed, board_seed):
    """Two rendered boards per family, local inspection only."""
    families = list(H.FAMILY_SPECS)
    cols, rows = 3, int(np.ceil(len(families) * 2 / 3))
    label_h = 22
    sheet = Image.new("RGB", (cols * P.W, rows * (P.H + label_h)),
                      (24, 24, 24))
    draw = ImageDraw.Draw(sheet)
    idx = 0
    for fi, family in enumerate(families):
        themes = H.make_family_themes(family, 48,
                                      theme_seed + 100003 * fi)
        slice_name, style_mode, _ = \
            H.FAMILY_SPECS[family]["validation_mix"][0]
        for k in range(2):
            rng = np.random.default_rng(
                np.random.SeedSequence([board_seed, fi, k, 777]))
            style_rng = np.random.default_rng(
                np.random.SeedSequence([board_seed, fi, k, 778]))
            style = P.sample_style(style_rng, style_mode) \
                if style_mode else None
            arr, labels = P.render_board(rng, themes, slice_name,
                                         style=style)
            x = (idx % cols) * P.W
            y = (idx // cols) * (P.H + label_h)
            sheet.paste(Image.fromarray(arr), (x, y + label_h))
            occ_pos = int((labels[:24] > 0).sum())
            occ_neg = int((labels[:24] < 0).sum())
            sev = style.get("hard18_severity", "none") if style else "-"
            draw.text((x + 6, y + 5),
                      f"{family} #{k} sev={sev} "
                      f"pos_pts={occ_pos} neg_pts={occ_neg}",
                      fill=(240, 240, 240))
            idx += 1
    sheet.save(path)
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boards", type=int, default=200)
    ap.add_argument("--theme-seed", type=int, default=182001)
    ap.add_argument("--board-seed", type=int, default=1829000)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--out", default=os.path.join(
        HERE, "metrics-v18-renderer.json"))
    ap.add_argument("--contact-sheet", default=os.path.join(
        HERE, "contact-sheet-hard18.png"))
    ap.add_argument("--variants", default="id,auto_jitter",
                    help="comma list, tuning probes may use id only")
    ap.add_argument("--families", default="",
                    help="comma list subset for tuning probes")
    args = ap.parse_args()

    point, bar, bar_equal = load_v14()
    print(f"bar head byte-equal to F2e2a275 file: {bar_equal}",
          flush=True)
    variants = tuple(v.strip() for v in args.variants.split(",")
                     if v.strip())
    families = ([f.strip() for f in args.families.split(",")
                 if f.strip()] or list(H.FAMILY_SPECS))
    results = {}
    pooled = {v: [] for v in variants}
    pooled_labels = {v: [] for v in variants}
    for fi, family in enumerate(families):
        themes = H.make_family_themes(family, 48,
                                      args.theme_seed + 100003 * fi)
        mix = H.FAMILY_SPECS[family]["validation_mix"]
        feats, labels, counts = P.gen_mix(
            args.boards, mix, seed0=args.board_seed + 100000 * fi,
            themes=themes, variants=variants,
            workers=args.workers, label=family)
        entry = {"theme_stats": theme_stats(themes),
                 "mix_counts": counts}
        for vi, variant in enumerate(variants):
            rows = slice(vi, None, len(variants))
            entry[variant] = evaluate(point, bar, feats[rows],
                                      labels[rows])
            if family in H.HARD_FAMILIES:
                pooled[variant].append(feats[rows])
                pooled_labels[variant].append(labels[rows])
        results[family] = entry
        m = entry[variants[0]]
        print(f"{family}: occ {m['occupied']['accuracy']:.3f} "
              f"pos {m['positive_occupied']['accuracy']:.3f} "
              f"neg {m['negative_occupied']['accuracy']:.3f} "
              f"o2e {m['occupied_to_empty_rate']:.3f} "
              f"flip {m['sign_flip_rate']:.3f} "
              f"empty {m['empty']['accuracy']:.3f} "
              f"perpt {m['per_point']:.3f}", flush=True)

    pooled_out = {}
    for variant in pooled:
        if not pooled[variant]:
            continue
        pooled_out[variant] = evaluate(
            point, bar, np.concatenate(pooled[variant]),
            np.concatenate(pooled_labels[variant]))
        m = pooled_out[variant]
        print(f"POOLED HARD {variant}: occ "
              f"{m['occupied']['accuracy']:.3f} pos "
              f"{m['positive_occupied']['accuracy']:.3f} neg "
              f"{m['negative_occupied']['accuracy']:.3f} o2e "
              f"{m['occupied_to_empty_rate']:.3f} flip "
              f"{m['sign_flip_rate']:.3f} empty "
              f"{m['empty']['accuracy']:.3f}", flush=True)

    sheet = contact_sheet(args.contact_sheet, args.theme_seed,
                          args.board_seed)
    print(f"contact sheet: {sheet}", flush=True)
    payload = {
        "model": "v14 point G36e1a10 plus bar F2e2a275 frozen, "
                 "bar DP gamma 2.0, temperature 1.12, decline 0.6",
        "bar_byte_equal_to_f2e2a275": bool(bar_equal),
        "boards_per_family": args.boards,
        "theme_seed": args.theme_seed,
        "board_seed": args.board_seed,
        "variants": "id is manual-like primary; auto_jitter "
                    "secondary, same boards warped",
        "synthetic_is_not_real_accuracy": True,
        "families": results,
        "pooled_hard7": pooled_out,
        "recommended_config": H.RECOMMENDED_CONFIG,
    }
    with open(args.out, "w") as f:
        json.dump(payload, f, indent=2)
    print(f"wrote {args.out}", flush=True)


if __name__ == "__main__":
    main()
