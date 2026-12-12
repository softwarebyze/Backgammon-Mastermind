#!/usr/bin/env python3
"""Select iter14 gate on sim dev only, freeze config. No em dashes.

Grid and objective frozen in PREREGISTRATION-corners-iter14.md and
its amendment: zero catastrophic dev accepts first, then highest
dev diagonal plus club accept rate, then lowest accepted mean
error. Held-out sim, real, pristine, and iter14 sources are not
read here. Output gate-config-iter14.json plus the full dev grid
in metrics-gate-selection-iter14.json.
"""
import itertools
import json
import os

from gate_common_iter14 import summarize_gate

HERE = os.path.dirname(os.path.abspath(__file__))


def objective(summary):
    alls = summary["all"]
    diag = summary.get("diag_plus_club", dict(accept_rate=0))
    mean_err = alls["accepted_mean_err_px"]
    return (0 if alls["catastrophic_accepted"] == 0 else 1,
            -diag["accept_rate"],
            mean_err if mean_err is not None else 1e9,
            -alls["accepted"])


def main():
    records = [json.loads(line) for line in open(os.path.join(
        HERE, "per-scene-candidates-iter14.jsonl"))]
    dev = [r for r in records if r["split"] == "dev"]
    assert dev, "no dev records"
    grid = []
    for D, A in itertools.product((15, 25, 40, 60), (28, 35, 45)):
        config = dict(family="rim_only", D=D, A=A)
        summary = summarize_gate(dev, config)
        grid.append(dict(config=config, dev=summary,
                         objective=[float(v) for v in
                                    objective(summary)]))
    for T, M, rim in itertools.product(
            (25, 35, 45, 55), (0, 5, 10, 20),
            ("none", "rims12_or_returned", "rim_verified_40_28")):
        config = dict(family="quad_score", T=T, M=M,
                      rim_condition=rim)
        summary = summarize_gate(dev, config)
        grid.append(dict(config=config, dev=summary,
                         objective=[float(v) for v in
                                    objective(summary)]))
    grid.sort(key=lambda g: g["objective"])
    best = grid[0]
    # Decline-all if nothing accepts with zero catastrophic dev.
    if (best["dev"]["all"]["catastrophic_accepted"] > 0
            or best["dev"]["all"]["accepted"] == 0):
        config = dict(family="decline_all",
                      note="no grid point accepted with zero "
                           "catastrophic dev accepts")
    else:
        config = best["config"]
    frozen = dict(
        config=config,
        selected_on="sim dev split only, seeds 1400000+, "
                    "n=%d scenes" % len(dev),
        objective="zero catastrophic dev accepts, then highest "
                  "dev diag plus club accept rate, then lowest "
                  "accepted mean err",
        dev_summary_of_selected=best["dev"],
        manual_default_unchanged=True,
        per_corner_confirmation_required=True,
        mandatory_review_retained=True)
    with open(os.path.join(HERE, "gate-config-iter14.json"), "w") as f:
        json.dump(frozen, f, indent=1)
    with open(os.path.join(
            HERE, "metrics-gate-selection-iter14.json"), "w") as f:
        json.dump(dict(dev_n=len(dev), grid=grid), f, indent=1)
    print(json.dumps(frozen, indent=1))
    print("top 5 grid:")
    for g in grid[:5]:
        print(g["config"], "diag_accept",
              g["dev"].get("diag_plus_club", {}).get("accept_rate"),
              "cat_acc", g["dev"]["all"]["catastrophic_accepted"],
              "acc", g["dev"]["all"]["accepted"],
              "mean_err", g["dev"]["all"]["accepted_mean_err_px"])


if __name__ == "__main__":
    main()
