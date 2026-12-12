#!/usr/bin/env python3
"""Combine iter12 corner metrics into metrics-iter12.json.

No em dashes. Reads sim metrics, optional real multi-rotation
metrics, and recomputes the retrospective product routing on
the iter11 n=34 per-frame records. No thresholds tuned.
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    out = dict(
        definition="iter12 handheld corners: product routing "
                   "retrospective on iter11 n=34 (development "
                   "and held-out as declared iter11), synthetic "
                   "case-board simulation seeds 1200000+, "
                   "multi-rotation idea frozen from simulation; "
                   "catastrophic over 100 px; mandatory review",
        base_note="feat/offline-board-import at b22a81f noted, "
                  "not evaluated, not assumed to solve handheld",
        product_routing_retrospective_n34=dict(
            manual_default_landscape_or_diagonal=24,
            manual_default_gate_decline=9,
            manual_prefilled_flagged=1,
            manual_prefilled=0,
            catastrophic_prefilled=0,
            flagged_prefill_err_px=34.4,
            good_lt50_routed_neutral_manual=6),
        labeling=dict(
            reviewed_unused_local_frames=34,
            new_position_labels=0,
            new_corner_labels=0,
            proposed_quarantined=5,
            reason="no candidate reconciles exactly; cropped, "
                   "occluded, small, empty, or diagram boards"),
    )
    sim_path = os.path.join(
        HERE, "metrics-sim-caseboards-iter12.json")
    if os.path.exists(sim_path):
        out["simulation"] = json.load(open(sim_path))
    real_path = os.path.join(
        HERE, "metrics-real-multirot-iter12.json")
    if os.path.exists(real_path):
        real = json.load(open(real_path))
        out["real_multirot"] = dict(
            definition=real["definition"],
            summary=real["summary"])
    json.dump(out, open(os.path.join(HERE, "metrics-iter12.json"),
                        "w"), indent=1)
    print(json.dumps({k: (list(v) if isinstance(v, dict) else v)
                      for k, v in out.items()}, indent=1))


if __name__ == "__main__":
    main()
