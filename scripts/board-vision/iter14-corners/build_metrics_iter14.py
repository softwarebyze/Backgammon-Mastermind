#!/usr/bin/env python3
"""Merge iter14 corner metrics into one file. No em dashes."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def load(name):
    path = os.path.join(HERE, name)
    return json.load(open(path)) if os.path.exists(path) else None


def main():
    metrics = load("metrics-corners-iter14.json")
    metrics["gate_selection_dev"] = {
        "config": load("gate-config-iter14.json")["config"],
        "note": "full dev grid in metrics-gate-selection-iter14.json; "
                "selected on sim dev only, frozen before held-out, "
                "real, and downstream evaluation"}
    metrics["downstream_sim"] = load("metrics-downstream-iter14.json")
    metrics["adoption"] = dict(
        recommendation="reject gate as accept or prefill; keep "
                       "manual-corner default for diagonal, "
                       "landscape, and end-on; rim-grid and quad "
                       "score may rank candidates behind per-corner "
                       "confirmation only, never accept",
        bar_met=False,
        reasons=[
            "held-out sim catastrophic false accepts 2, both line "
            "quads on harm controls endon and lowangle",
            "held-out diag plus club accept rate 1/40, below 25 "
            "percent bar",
            "downstream sim gated route per-point 68.0 vs manual "
            "77.1, gap over 3 points; accepted-only 40.8 vs 70.0",
            "real diagonal development-set gate declined 8/8, "
            "safe but no diagonal prefill value",
            "rim-only family dev accepts 2, both catastrophic; "
            "rim return rate under 1 percent in sim pool",
        ])
    with open(os.path.join(HERE, "metrics-corners-iter14.json"),
              "w") as f:
        json.dump(metrics, f, indent=1)
    print("merged downstream and adoption into metrics")


if __name__ == "__main__":
    main()
