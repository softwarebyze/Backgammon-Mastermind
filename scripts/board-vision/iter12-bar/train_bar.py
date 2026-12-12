#!/usr/bin/env python3
"""Retrain bar head only, iteration 12 worker 2, fixed mix.

Pre-registered in PREREGISTRATION.md: fixed mix empty 45
percent, heights 4 to 5 upweighted to 10 percent, empty loss
guardrail, alpha 0.20/0.275/0.35 toward trained (frozen v10
keeps 0.65 to 0.80). Warm start from v10 bar head, point
weights frozen byte-equal. F1/F2 loss variants. No real labels
in training. Selection synthetic fresh seed0 1210900 plus
expanded94 macro/LOSO (partly development-set). Pristine,
unseen, additions never evaluated. No em dashes.
"""
import hashlib
import json
import os
import time

import numpy as np

import bar_common as B

P = B.P
I = B.I
MIX = (("train", "mild", 0.45), ("clean", "mild", 0.25),
       ("tilt", "mild", 0.10), ("dim", "mild", 0.05),
       ("hand", "mild", 0.05), ("overlap", "mild", 0.05),
       ("clean", "registration", 0.05))
ORIG_SAMPLE_POSITION = P.sample_position
SIGNED_VALUES = np.array([0, 1, -1, 2, -2, 3, -3, 4, -4, 5, -5])
SIGNED_PROBS = np.array([0.45, 0.11, 0.11, 0.07, 0.07, 0.045, 0.045,
                         0.03, 0.03, 0.02, 0.02])

# Generic close-pair themes. Positive is always the lighter set.
# Theme: field, point_a, point_b, frame, positive, negative, table.
CLOSE_THEMES = [
    # grey positive versus brown negative
    ((28, 38, 92), (240, 240, 236), (190, 40, 40), (20, 24, 52),
     (150, 150, 154), (96, 58, 34), (70, 64, 58)),
    ((22, 96, 64), (242, 232, 200), (30, 30, 32), (34, 44, 30),
     (178, 178, 182), (110, 72, 44), (80, 74, 64)),
    ((70, 70, 74), (190, 40, 40), (242, 232, 200), (42, 42, 46),
     (162, 158, 150), (104, 70, 46), (88, 84, 80)),
    # cream versus pale grey, cream versus pale yellow
    ((24, 96, 66), (242, 232, 200), (184, 188, 190), (30, 64, 42),
     (244, 236, 214), (188, 190, 192), (82, 84, 72)),
    ((96, 100, 104), (240, 240, 236), (190, 194, 198), (54, 56, 60),
     (246, 240, 224), (232, 214, 140), (88, 86, 82)),
    # red versus black, mint versus grey
    ((112, 112, 116), (190, 40, 40), (28, 28, 30), (60, 60, 64),
     (196, 52, 48), (26, 26, 30), (92, 88, 84)),
    ((62, 72, 88), (168, 232, 196), (128, 128, 132), (36, 42, 54),
     (168, 232, 196), (128, 128, 132), (76, 80, 84)),
    # green versus orange, both luminance orders
    ((36, 128, 78), (238, 204, 64), (24, 96, 52), (28, 74, 48),
     (150, 220, 140), (220, 110, 36), (82, 84, 72)),
    ((88, 104, 118), (64, 168, 84), (236, 138, 44), (50, 60, 70),
     (236, 138, 44), (64, 168, 84), (84, 86, 84)),
    # blue versus black-grey, grey versus dark blue, tan versus brown
    ((70, 70, 74), (52, 96, 196), (240, 240, 236), (42, 42, 46),
     (110, 150, 220), (52, 56, 64), (88, 84, 80)),
    ((28, 38, 92), (240, 240, 236), (52, 96, 196), (20, 24, 52),
     (160, 162, 166), (52, 72, 120), (70, 64, 58)),
    ((104, 72, 44), (240, 238, 230), (96, 58, 34), (64, 42, 26),
     (210, 180, 140), (120, 84, 52), (96, 84, 70)),
]


def forced_bar_position(rng):
    """15 per side, signed bar from SIGNED_PROBS, other side zero."""
    labels = np.zeros(P.N_STRIPS, dtype=np.int64)
    signed = int(rng.choice(SIGNED_VALUES, p=SIGNED_PROBS))
    bar_counts = {1: max(signed, 0), -1: max(-signed, 0)}
    occupied = set()
    order = (1, -1) if rng.random() < 0.5 else (-1, 1)
    for sign in order:
        bar = bar_counts[sign]
        off = int(rng.choice([0, 1, 2, 3, 5],
                             p=[0.68, 0.14, 0.09, 0.06, 0.03]))
        off = min(off, 15 - bar - 4)
        need = 15 - bar - off
        k = int(np.clip(round(need / rng.uniform(1.7, 2.6)), 4, 9))
        heights = np.ones(k, dtype=int)
        remaining = need - k
        inc_w = {1: 2.6, 2: 2.2, 3: 1.6, 4: 1.2, 5: 0.9, 6: 0.6}
        for _ in range(remaining):
            w = np.array([inc_w.get(int(h), 0.0) for h in heights])
            if w.sum() <= 0:
                break
            heights[int(rng.choice(k, p=w / w.sum()))] += 1
        free = [p for p in range(24) if p not in occupied]
        pts = rng.choice(free, size=k, replace=False)
        for p, h in zip(pts, heights):
            labels[int(p)] = sign * int(h)
            occupied.add(int(p))
        if sign > 0:
            labels[24] = bar
            labels[26] = off
        else:
            labels[25] = -bar
            labels[27] = -off
    return labels


def train_themes():
    aug = P.make_augmented_themes(P.TRAIN_THEMES, 18, seed=1118181)
    sat = P.make_saturated_themes(18, seed=1128282)
    classic = [P.TRAIN_THEMES[i % len(P.TRAIN_THEMES)]
               for i in range(18)]
    rng = np.random.default_rng(11100)
    real = [P.REAL_BOARD_THEMES[int(i)] for i in
            rng.integers(0, len(P.REAL_BOARD_THEMES), size=36)]
    hard = [P.HARD_PAIR_THEMES[int(i)] for i in
            rng.integers(0, len(P.HARD_PAIR_THEMES), size=45)]
    malta = [P.MALTA_OSLO_THEMES[i % len(P.MALTA_OSLO_THEMES)]
             for i in range(27)]
    close = [CLOSE_THEMES[i % len(CLOSE_THEMES)] for i in range(38)]
    themes = classic + aug + sat + real + hard + malta + close
    assert len(themes) == 200, len(themes)
    return themes


def bar_examples(feats, labels):
    pos = labels[:, 24].astype(int)
    neg = labels[:, 25].astype(int)
    assert not ((pos > 0) & (neg < 0)).any(), "both-bar in forced set"
    signed = np.where(pos > 0, pos, neg)
    crops = np.concatenate([feats[:, 24], feats[:, 25]], axis=0)
    labs = np.concatenate([signed, signed], axis=0)
    return crops[:, None, :], labs[:, None].astype(np.int8), signed


def class_weights_signed(labels):
    flat = labels.reshape(-1).astype(np.int64) + P.LABEL_OFFSET
    freq = np.bincount(flat, minlength=P.N_CLASSES).astype(np.float64)
    weights = 1.0 / np.sqrt(np.maximum(freq, 1))
    weights = (weights / weights.mean()).astype(np.float32)
    return np.clip(weights, 0.6, 2.0), freq


def save_candidate(point_raw, bar_params, name):
    path = os.path.join(B.HERE, name)
    out = {}
    for k in I.PARAM_KEYS:
        out["point_" + k] = point_raw["point_" + k]
        out["bar_" + k] = bar_params[k].astype(np.float32)
    np.savez_compressed(path, **out)
    return path


def verify_point_byte_equal(path, point_raw):
    with np.load(path) as z:
        for k in I.PARAM_KEYS:
            a = z["point_" + k]
            b = point_raw["point_" + k]
            if a.dtype != b.dtype or a.shape != b.shape \
                    or a.tobytes() != b.tobytes():
                return False
    return True


def bar_diff(bar_params, base_bar):
    diffs = {}
    total_sq = 0.0
    total_n = 0
    for k in I.PARAM_KEYS:
        d = bar_params[k].astype(np.float64) - base_bar[k].astype(np.float64)
        diffs[k] = {"l2": float(np.sqrt((d ** 2).sum())),
                    "max_abs": float(np.abs(d).max()),
                    "n": int(d.size)}
        total_sq += float((d ** 2).sum())
        total_n += int(d.size)
    return {"per_key": diffs, "total_l2": float(np.sqrt(total_sq)),
            "rms": float(np.sqrt(total_sq / total_n)),
            "params": total_n}


SNAPSHOTS = {
    "F1": {"loss": {"bar_nonzero": 1.6, "bar_empty": 1.6},
           "snapshots": [(2, 0.20), (2, 0.275), (2, 0.35),
                         (4, 0.20), (4, 0.275), (4, 0.35)]},
    "F2": {"loss": {"bar_nonzero": 2.2, "bar_empty": 1.8},
           "snapshots": [(2, 0.20), (2, 0.275), (2, 0.35),
                         (4, 0.20), (4, 0.275), (4, 0.35)]},
}
LRS = [0.0008, 0.0006, 0.00045, 0.0003]


def main():
    t0 = time.time()
    raw, point, base_bar = B.load_v10()
    cache = os.path.join(B.HERE, "bar-train-cache.npz")
    if os.path.exists(cache):
        z = np.load(cache)
        feats_bar = z["bar_feats"]
        labels = z["labels"]
        counts = json.loads(str(z["counts"]))
        print("loaded train cache", feats_bar.shape, flush=True)
        # Rebuild full-feats-shaped view for bar_examples: only
        # strips 24/25 are used, so place them in a dummy array.
        feats = np.zeros((len(labels), 28, P.FEAT_DIM), dtype=np.uint8)
        feats[:, 24:26] = feats_bar
    else:
        P.sample_position = forced_bar_position
        try:
            feats, labels, counts = P.gen_mix(
                3200, MIX, seed0=662200, themes=train_themes(),
                variants=("id", "auto_jitter"), workers=2,
                label="iter12 bar train fixed mix")
        finally:
            P.sample_position = ORIG_SAMPLE_POSITION
        np.savez_compressed(
            cache, bar_feats=feats[:, 24:26].copy(),
            labels=labels.astype(np.int64),
            counts=json.dumps(counts))
        print("train render counts", counts, feats.shape, flush=True)
    bar_feats, bar_labels, signed = bar_examples(feats, labels)
    weights, freq = class_weights_signed(bar_labels)
    signed_dist = {str(int(v)): int((signed == v).sum())
                   for v in sorted(set(signed.tolist()))}
    print(f"bar examples {len(bar_feats)} signed dist {signed_dist} "
          f"nonzero frac {(signed != 0).mean():.3f}", flush=True)

    synth = B.synthetic_selection(workers=2)
    expanded = B.expanded94()
    baseline = B.evaluate_candidate(base_bar, synth, expanded)
    print("baseline", B.brief(baseline), flush=True)
    ba = baseline["expanded94"]["auto"]
    bm = baseline["expanded94"]["manual"]
    checks = {
        "auto_exact_11_94": ba["exact_count"] == 11,
        "auto_bar_nonzero_9_19": ba["bar_nonzero_correct"] == 9,
        "auto_bar_fp_1": ba["bar_empty_fp"] == 1,
        "manual_exact_11_94": bm["exact_count"] == 11,
        "manual_bar_nonzero_8_19": bm["bar_nonzero_correct"] == 8,
        "manual_bar_fp_0": bm["bar_empty_fp"] == 0,
        "decline_100_both": ba["decline_rate"] == 1.0 and bm["decline_rate"] == 1.0,
        "confident_wrong_0_both": ba["confident_wrong"] == 0 and bm["confident_wrong"] == 0,
    }
    print("baseline reproduction checks", checks, flush=True)
    assert all(checks.values()), checks

    info = {"note": "bar head only fixed mix, point frozen "
                    "byte-equal; synthetic selection fresh seed0 "
                    "1210900; expanded94 partly development-set; "
                    "no real labels in training; pristine/unseen/"
                    "additions never evaluated",
            "train_boards": 3200, "variants": ["id", "auto_jitter"],
            "mix_counts": counts, "signed_dist_rows": signed_dist,
            "class_weights": [float(v) for v in weights],
            "baseline": baseline, "baseline_reproduction_checks": checks,
            "candidates": {}}
    for variant, cfg in SNAPSHOTS.items():
        rng = np.random.default_rng(11190)
        model = P.CNN(rng)
        for k in I.PARAM_KEYS:
            model.p[k] = base_bar[k].copy()
        train_rng = np.random.default_rng(11191)
        wanted = {}
        for epoch, alpha in cfg["snapshots"]:
            wanted.setdefault(epoch, []).append(alpha)
        for epoch in range(1, 5):
            te = time.time()
            model.train_epochs(bar_feats, bar_labels, 1, train_rng,
                               lr0=LRS[epoch - 1],
                               class_weights=weights,
                               loss_weights=cfg["loss"],
                               strip_indices=[24])
            print(f"{variant} epoch {epoch} "
                  f"{time.time() - te:.0f}s", flush=True)
            for alpha in wanted.get(epoch, []):
                name = f"{variant}e{epoch}a{int(round(alpha * 1000)) // 10 if alpha != 0.275 else 275}"
                params = {k: (alpha * model.p[k]
                              + (1.0 - alpha) * base_bar[k]
                              ).astype(np.float32)
                          for k in I.PARAM_KEYS}
                fname = f"model_bar_{name}.npz"
                path = save_candidate(raw, params, fname)
                byte_equal = verify_point_byte_equal(path, raw)
                assert byte_equal, name
                result = B.evaluate_candidate(params, synth, expanded)
                ok, reasons = B.guardrails(result, baseline)
                result["guardrails_ok"] = ok
                result["guardrail_reasons"] = reasons
                sha = hashlib.sha256(
                    open(path, "rb").read()).hexdigest()
                info["candidates"][name] = {
                    "file": fname, "sha256": sha,
                    "point_byte_equal_v10": byte_equal,
                    "bar_diff_vs_v10": bar_diff(params, base_bar),
                    "loss": cfg["loss"], "epoch": epoch,
                    "alpha_toward_trained": alpha,
                    "result": result}
                print(name, "OK" if ok else "no", B.brief(result),
                      ("; ".join(reasons) if reasons else ""),
                      flush=True)
        info["seconds"] = time.time() - t0
        with open(os.path.join(B.HERE, "metrics-train-bar-iter12.json"),
                  "w") as f:
            json.dump(info, f, indent=1)
    print(f"wrote metrics-train-bar-iter12.json in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
