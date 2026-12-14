#!/usr/bin/env python3
"""Final candidate vs base table, iteration 10 worker 2.

Writes candidate-config.json and metrics-bar-iter10-final.json.
Expanded94 is partly development-set. Synthetic is fresh held-out
seed0 1010900. No pristine/unseen/additions evaluation. No em
dashes.
"""
import json
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
from analyze_bar import load_per_frame, arrays, metrics, get_synthetic
from analyze_bar3 import subset_bar
from bar_dp import (decode_batch, decode_totals_dp_bar, point_dp,
                    CANDIDATE_CONFIG, DEFAULT_CONFIG)


def main():
    data = {}
    for mode in ("auto", "manual"):
        rows = load_per_frame(os.path.join(
            ROOT, "iter9-train", f"per-frame-v9-{mode}-143.jsonl"))
        probs, truth, stored, sources = arrays(rows)
        data[f"expanded94_{mode}"] = (probs, truth, sources)
        # Base DP must reproduce stored v9 predictions exactly.
        pred0 = decode_batch(probs, {})
        assert (pred0[:, :26] == stored[:, :26]).all(), mode
        # Single-board drop-in must match batched candidate decode.
        pred_c = decode_batch(probs, CANDIDATE_CONFIG)
        for i in range(0, len(rows), 17):
            counts, chosen = decode_totals_dp_bar(
                probs[i], CANDIDATE_CONFIG)
            assert (counts == pred_c[i]).all(), (mode, i)
    synth_probs, synth_labels, variant = get_synthetic()
    for var in ("id", "auto_jitter"):
        m = variant == var
        data[f"synthetic_{var}"] = (synth_probs[m], synth_labels[m], None)

    configs = {
        "base_v9_dp": dict(DEFAULT_CONFIG),
        "candidate_single_obs_pair2": dict(CANDIDATE_CONFIG),
        "alt_both_gamma4": dict(DEFAULT_CONFIG, both_bar_gamma=4.0),
        "optional_candidate_plus_slack0.1": dict(
            CANDIDATE_CONFIG, slack_mu=0.1),
    }
    out = {"candidate_config": CANDIDATE_CONFIG,
           "note": "Expanded94 partly development-set; synthetic "
                   "fresh held-out seed0 1010900, 700 boards per "
                   "variant; pristine/unseen/additions not evaluated "
                   "in iteration 10 worker 2.",
           "results": {}}
    for cname, c in configs.items():
        out["results"][cname] = {}
        for name, (probs, truth, sources) in data.items():
            cache = point_dp(np.log(np.maximum(probs, 1e-12)))
            pred = decode_batch(probs, c, point_cache=cache)
            m = metrics(pred, truth, probs, sources)
            m["by_truth_pattern"] = subset_bar(pred, truth)
            out["results"][cname][name] = m
            print(cname, name, m["exact"],
                  f"pp {m['per_point']:.4f}",
                  f"corr {m['mean_corrections']:.4f}",
                  f"barNZ {m['bar_nonzero_correct']}/{m['bar_nonzero_n']}",
                  f"FP {m['bar_empty_fp']}/{m['bar_empty_n']}",
                  f"signedAcc {m['bar_signed_accuracy']:.4f}",
                  f"decline {m['decline_rate']:.3f}",
                  f"confWrong {m['confident_wrong']}", flush=True)
    with open(os.path.join(HERE, "candidate-config.json"), "w") as f:
        json.dump({"candidate": CANDIDATE_CONFIG,
                   "optional_slack_mu": 0.1,
                   "optional_slack_note": "Separate total prior, "
                   "default off, see RESULTS-bar-iter10.md"},
                  f, indent=1)
    with open(os.path.join(HERE, "metrics-bar-iter10-final.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("wrote candidate-config.json and metrics-bar-iter10-final.json")


if __name__ == "__main__":
    main()
