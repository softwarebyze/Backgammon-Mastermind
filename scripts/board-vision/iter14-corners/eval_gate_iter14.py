#!/usr/bin/env python3
"""Apply frozen iter14 gate to held-out sim and real frames.

No em dashes. Gate config must already exist from
select_gate_iter14.py (sim dev selection). Real frames are iter11
corner-labeled, development-set, flagged in every output.
Pristine38 and iter14 sources are not read. Manual default,
per-corner confirmation, and mandatory review unchanged.
"""
import json
import os

from gate_common_iter14 import (apply_gate, candidate_summary,
                                summarize_gate)

HERE = os.path.dirname(os.path.abspath(__file__))


def load_jsonl(name):
    path = os.path.join(HERE, name)
    if not os.path.exists(path):
        return []
    return [json.loads(line) for line in open(path)]


def main():
    frozen = json.load(open(os.path.join(HERE,
                                         "gate-config-iter14.json")))
    config = frozen["config"]
    sim = load_jsonl("per-scene-candidates-iter14.jsonl")
    real = load_jsonl("per-frame-candidates-iter14.jsonl")
    out = dict(
        definition="corner error mean per-corner px minimized over "
                   "perimeter rotations; catastrophic over 100 px; "
                   "good under 50 px; gate selected on sim dev "
                   "only and frozen before this evaluation; real "
                   "frames iter11 development-set; synthetic is "
                   "not real accuracy; manual default and "
                   "mandatory review retained",
        gate_config=config,
        sim_dev_candidates=candidate_summary(
            [r for r in sim if r["split"] == "dev"]),
        sim_heldout_candidates=candidate_summary(
            [r for r in sim if r["split"] == "heldout"]),
        sim_dev_gate=summarize_gate(
            [r for r in sim if r["split"] == "dev"], config),
        sim_heldout_gate=summarize_gate(
            [r for r in sim if r["split"] == "heldout"], config))
    if real:
        out["real_development_set_candidates"] = candidate_summary(
            real, variant_key="mode")
        out["real_development_set_gate"] = summarize_gate(
            real, config, variant_key="mode")
        diag = [r for r in real if "diagonal" in r["mode"]]
        out["real_diagonal_development_set_gate"] = summarize_gate(
            diag, config, variant_key="mode")
        out["real_diagonal_development_set_candidates"] = \
            candidate_summary(diag, variant_key="mode")
        # Per-frame gate decisions for explicit false-accept audit.
        decisions = []
        for rec in real:
            sel = apply_gate(rec["candidates"], config)
            decisions.append(dict(
                source_id=rec["source_id"], mode=rec["mode"],
                split=rec["split"], accepted=bool(sel.get("accepted")),
                err_px=sel.get("err_px"),
                catastrophic=sel.get("catastrophic"),
                kind=sel.get("kind") or sel.get("init_kind"),
                quad_score=sel.get("quad_score"),
                margin=sel.get("margin"),
                development_set=True))
        out["real_gate_decisions_development_set"] = decisions
    # Held-out false accepts, explicit.
    held = [r for r in sim if r["split"] == "heldout"]
    false_accepts = []
    for rec in held:
        sel = apply_gate(rec["candidates"], config)
        if sel.get("accepted") and sel.get("catastrophic"):
            false_accepts.append(dict(
                variant=rec["variant"], seed=rec["seed"],
                err_px=sel.get("err_px"),
                kind=sel.get("kind") or sel.get("init_kind")))
    out["heldout_sim_false_accepts"] = false_accepts
    with open(os.path.join(HERE, "metrics-corners-iter14.json"),
              "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
