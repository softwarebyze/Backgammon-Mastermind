#!/usr/bin/env python3
"""Recover v11 snapshots interrupted by a runtime restart.

The training process died after saving Se2a25 and before saving
Se2a35 and Se2a50 or dumping their synthetic metrics. Se2a35 and
Se2a50 are alpha interpolations of the same trained S epoch2
weights toward v10, and Se2a25 is alpha 0.25 of those weights, so
the trained weights are recovered algebraically from Se2a25 and
v10 point weights. Synthetic selection sets are regenerated with
the identical seeds and themes; recovery is accepted only if the
regenerated v10 and Ce2a50 synthetic metrics match the recorded
metrics exactly. Candidate grid and selection rule are unchanged
from PREREGISTRATION-v11.md. No em dashes.
"""
import json
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "sim-prototype-v11"))
import prototype_v11 as P
import train_v11 as T
from inference_v11 import PARAM_KEYS

ROOT = os.path.join(HERE, "..")
info_path = os.path.join(HERE, "train-v11-info.json")
info = json.load(open(info_path))
v10 = T.load_npz(os.path.join(ROOT, "iter10-train", "model_v10.npz"))
v10_point = {k: v10["point_" + k] for k in PARAM_KEYS}
bar_params = {k: v10["bar_" + k] for k in PARAM_KEYS}
assert T.bar_hash(bar_params) == info["bar_head_sha256_arrays"]

se2a25 = T.load_npz(os.path.join(HERE, "model_v11_candidateSe2a25.npz"))
trained = {k: (v10_point[k] + (se2a25["point_" + k] - v10_point[k])
               / 0.25).astype(np.float32) for k in PARAM_KEYS}
recovered = {}
for alpha in (0.25, 0.35, 0.5):
    snap = f"Se2a{int(alpha * 100)}"
    params = {k: (alpha * trained[k]
                  + (1.0 - alpha) * v10_point[k]).astype(np.float32)
              for k in PARAM_KEYS}
    recovered[snap] = params
    if alpha == 0.25:
        max_diff = max(float(np.abs(params[k] - se2a25["point_" + k]).max())
                       for k in PARAM_KEYS)
        print("Se2a25 reconstruction max abs diff", max_diff, flush=True)
        assert max_diff < 1e-5
    else:
        path = T.save_candidate(params, bar_params,
                                f"model_v11_candidate{snap}.npz")
        saved = T.load_npz(path)
        saved_bar = {k: saved["bar_" + k] for k in PARAM_KEYS}
        assert T.bar_hash(saved_bar) == info["bar_head_sha256_arrays"]
        assert all(np.array_equal(saved_bar[k], bar_params[k])
                   for k in PARAM_KEYS)

# Regenerate held-out synthetic sets with identical seeds and themes.
P.sample_position = T.ORIG_SAMPLE_POSITION
test_themes = (P.TEST_THEMES * 10 + P.REAL_BOARD_THEMES
               + P.HARD_PAIR_THEMES + P.MALTA_OSLO_THEMES)
test_feats, test_labels, _ = P.gen_mix(
    500, (("clean", "mild", 0.7), ("train", "mild", 0.3)),
    seed0=1110900, themes=test_themes, variants=("id", "auto_jitter"),
    workers=2, label="v11 recovery synthetic general")
close_themes = P.make_close_pair_themes(9, seed=222002)
close_sets = {}
for i, fam in enumerate(P.CLOSE_PAIR_FAMILIES):
    f, l, _ = P.gen_mix(
        60, (("clean", "mild", 0.7), ("train", "mild", 0.3)),
        seed0=1111900 + 1000 * i, themes=close_themes[fam],
        variants=("id", "auto_jitter"), workers=2,
        label=f"v11 recovery synthetic close {fam}")
    close_sets[fam] = (f, l)


def check(name, params):
    gen = T.synthetic_point_eval(params, test_feats, test_labels)
    close = T.pooled_close_eval(params, close_sets)
    for kind, got in (("synthetic_general", gen),
                      ("synthetic_close_pooled", close)):
        want = info[kind][name]
        for variant in ("id", "auto_jitter"):
            for key in ("per_point_raw", "occupied_accuracy",
                        "empty_accuracy", "sign_flips",
                        "occupied_to_empty"):
                assert got[variant][key] == want[variant][key], (
                    name, kind, variant, key, got[variant][key],
                    want[variant][key])
    print("regenerated synthetic sets match recorded metrics for", name,
          flush=True)


check("v10", v10_point)
ce2a50 = T.load_npz(os.path.join(HERE, "model_v11_candidateCe2a50.npz"))
check("Ce2a50", {k: ce2a50["point_" + k] for k in PARAM_KEYS})

for snap, params in recovered.items():
    gen = T.synthetic_point_eval(params, test_feats, test_labels)
    close = T.pooled_close_eval(params, close_sets)
    info["synthetic_general"][snap] = gen
    info["synthetic_close_pooled"][snap] = close
    info["synthetic_close_by_family"][snap] = {
        fam: T.synthetic_point_eval(params, f, l)
        for fam, (f, l) in close_sets.items()}
    g, c = gen["auto_jitter"], close["auto_jitter"]
    print(f"{snap} general jitter pp {100*g['per_point_raw']:.1f}% occ "
          f"{100*g['occupied_accuracy']:.1f}% empty "
          f"{100*g['empty_accuracy']:.1f}% flips {g['sign_flips']} | "
          f"close jitter pp {100*c['per_point_raw']:.1f}% occ "
          f"{100*c['occupied_accuracy']:.1f}% empty "
          f"{100*c['empty_accuracy']:.1f}% flips {c['sign_flips']} "
          f"to-empty {c['occupied_to_empty']}", flush=True)

snapshots = info["candidates"]["S"]["snapshots"]
for alpha in (0.25, 0.35, 0.5):
    snap = f"Se2a{int(alpha * 100)}"
    snapshots[snap] = {
        "epoch": 2, "lr": 0.00018, "alpha_toward_trained": alpha,
        "loss": 0.5074,
        "recovered_after_runtime_restart": True,
        "bar_head_sha256_arrays": info["bar_head_sha256_arrays"],
        "bar_head_byte_equal_v10": True}
info["recovery_note"] = (
    "Runtime restart interrupted training after Se2a25 was saved; "
    "Se2a35 and Se2a50 reconstructed algebraically from Se2a25 and "
    "v10, synthetic sets regenerated with identical seeds and "
    "verified exact against recorded v10 and Ce2a50 metrics; "
    "candidate grid unchanged.")
with open(info_path, "w") as fh:
    json.dump(info, fh, indent=1)
print("recovery complete")
