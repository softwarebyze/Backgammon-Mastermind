#!/usr/bin/env python3
"""Fresh-seed synthetic confirmation, candidates fixed in advance.

Candidates: frozen C_dy (pre-registered variant), T2e4a50 plus
C_cross (pre-registered cross), interp0.35 and interp0.5 toward
T2e4a50 with C_cross / C_dy (POST-HOC, from posthoc_alpha.py).
Fresh synthetic seed0 1111900, same generator as selection set,
never used before this script. Confirmation criteria, stated
before running: pooled synthetic nonzero recall at least
baseline, empty FP at most baseline plus 5 strips, mean signed
accuracy at least baseline, pooled exact at least baseline
minus 7 boards. Expanded94 numbers repeat the selection-set
evaluation (partly development-set) for reference only.
No further tuning after this run. No em dashes.
"""
import hashlib
import json
import os

import numpy as np

import bar_common as B
from finalize import load_bar
from train_bar import save_candidate, verify_point_byte_equal, bar_diff


def interp(base, trained, alpha):
    return {k: ((1 - alpha) * base[k] + alpha * trained[k]
                ).astype(np.float32) for k in B.I.PARAM_KEYS}


def main():
    raw, _, base_bar = B.load_v10()
    trained = load_bar(os.path.join(B.HERE, "model_bar_T2e4a50.npz"))
    candidates = {
        "frozen_C_dy": (base_bar, "C_dy"),
        "T2e4a50_C_cross": (trained, "C_cross"),
        "interp0.35_C_cross_POSTHOC": (interp(base_bar, trained, 0.35),
                                       "C_cross"),
        "interp0.5_C_dy_POSTHOC": (interp(base_bar, trained, 0.5),
                                   "C_dy"),
    }
    # Save the post-hoc interp0.35 candidate model, point frozen.
    params35 = candidates["interp0.35_C_cross_POSTHOC"][0]
    path = save_candidate(raw, params35,
                          "model_bar_T2e4a50_interp35.npz")
    assert verify_point_byte_equal(path, raw)
    sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
    print("saved interp35", path, sha, flush=True)

    synth = B.synthetic_selection(
        workers=2, seed0=1111900,
        cache_name="synthetic-confirm-cache.npz")
    expanded = B.expanded94()
    baseline = B.evaluate_candidate(base_bar, synth, expanded)
    print("fresh baseline", B.brief(baseline), flush=True)
    out = {"note": "fresh synthetic seed0 1111900 confirmation; "
                   "interp candidates POST-HOC; expanded94 partly "
                   "development-set",
           "interp35_file": "model_bar_T2e4a50_interp35.npz",
           "interp35_sha256": sha,
           "interp35_point_byte_equal_v10": True,
           "interp35_bar_diff_vs_v10": bar_diff(params35, base_bar),
           "baseline": baseline, "candidates": {}}
    bs = baseline["synthetic"]["pooled"]
    b_signed = np.mean([baseline["synthetic"]["id"]
                        ["bar_signed_accuracy"],
                        baseline["synthetic"]["auto_jitter"]
                        ["bar_signed_accuracy"]])
    for name, (params, shift) in candidates.items():
        result = B.evaluate_candidate(params, synth, expanded,
                                      shift_name=shift)
        cs = result["synthetic"]["pooled"]
        c_signed = np.mean([result["synthetic"]["id"]
                            ["bar_signed_accuracy"],
                            result["synthetic"]["auto_jitter"]
                            ["bar_signed_accuracy"]])
        confirm = {
            "nonzero_recall_at_least_baseline":
                cs["bar_nonzero_correct"] >= bs["bar_nonzero_correct"],
            "empty_fp_at_most_baseline_plus5":
                cs["bar_empty_fp"] <= bs["bar_empty_fp"] + 5,
            "signed_at_least_baseline": bool(c_signed >= b_signed),
            "exact_at_least_baseline_minus7":
                cs["exact_count"] >= bs["exact_count"] - 7,
        }
        confirm["all"] = all(confirm.values())
        result["confirmation"] = confirm
        out["candidates"][name] = result
        print(name, "CONFIRM" if confirm["all"] else "no",
              B.brief(result), confirm, flush=True)
    with open(os.path.join(B.HERE, "metrics-confirm-fresh.json"),
              "w") as f:
        json.dump(out, f, indent=1)
    print("wrote metrics-confirm-fresh.json")


if __name__ == "__main__":
    main()
