#!/usr/bin/env python3
"""Reproduce v10 plus bar DP baseline (iteration 11 worker 2).

Fresh synthetic seed0 1110900 plus expanded94 only (partly
development-set). Checkpoint targets expanded94 auto exact
11/94 bar nonzero 9/19 FP 1, manual exact 11/94 bar nonzero
8/19 FP 0. No em dashes.
"""
import json
import os
import time

import bar_common as B


def main():
    t0 = time.time()
    _, _, bar = B.load_v10()
    synth = B.synthetic_selection(workers=2)
    expanded = B.expanded94()
    result = B.evaluate_candidate(bar, synth, expanded)
    print("baseline", B.brief(result), flush=True)
    a = result["expanded94"]["auto"]
    m = result["expanded94"]["manual"]
    checks = {
        "auto_exact_11_94": a["exact"] == "11/94",
        "auto_bar_nonzero_9_19": a["bar_nonzero"] == "9/19",
        "auto_bar_fp_1": a["bar_empty_fp"] == 1,
        "manual_exact_11_94": m["exact"] == "11/94",
        "manual_bar_nonzero_8_19": m["bar_nonzero"] == "8/19",
        "manual_bar_fp_0": m["bar_empty_fp"] == 0,
        "decline_100_both": a["decline_rate"] == 1.0
        and m["decline_rate"] == 1.0,
        "confident_wrong_0_both": a["confident_wrong"] == 0
        and m["confident_wrong"] == 0,
    }
    print("reproduction checks", checks, flush=True)
    out = {"note": "v10 plus single-observation bar DP gamma 2.0; "
                   "synthetic fresh seed0 1110900; expanded94 "
                   "partly development-set; pristine/unseen/"
                   "additions never evaluated",
           "checks": checks, "baseline": result,
           "seconds": time.time() - t0}
    with open(os.path.join(B.HERE, "metrics-baseline.json"), "w") as f:
        json.dump(out, f, indent=1)
    assert all(checks.values()), checks
    print(f"wrote metrics-baseline.json in {out['seconds']:.0f}s")


if __name__ == "__main__":
    main()
