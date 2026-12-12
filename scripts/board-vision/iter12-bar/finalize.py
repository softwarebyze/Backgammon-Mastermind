#!/usr/bin/env python3
"""Finalize iteration 12 bar fixed mix per PREREGISTRATION.md.

Confirmation fresh synthetic seed0 1211900 runs once, only for
baseline plus candidates passing every selection guardrail.
Expanded94 is partly development-set and flagged. Pristine,
unseen, and additions are never evaluated. Mandatory review,
decline 0.6. No em dashes.
"""
import hashlib
import json
import os

import numpy as np

import bar_common as B

I = B.I
CONFIRM_SEED0 = 1211900


def load_bar(path):
    with np.load(path) as z:
        return {k: z["bar_" + k].astype(np.float32)
                for k in I.PARAM_KEYS}


def height_slices(bar_params, synth):
    """Raw signed argmax accuracy by abs signed height.

    Diagnostic only. Both-bar truth frames excluded, matching
    raw_signed_metrics. Pooled id plus auto_jitter.
    """
    _, bar_feats, labels, _ = synth
    q = I.apply_temperature(B.bar_q(bar_params, bar_feats))
    both = (labels[:, 24] > 0) & (labels[:, 25] < 0)
    keep = ~both
    truth = labels[keep, 24] + labels[keep, 25]
    pred = q[keep].argmax(axis=1) - 8
    out = {}
    for h in (0, 1, 2, 3, 4):
        m = np.abs(truth) == h
        out[str(h)] = {"n": int(m.sum()),
                       "accuracy": float((pred[m] == truth[m]).mean())
                       if m.any() else None}
    m = np.abs(truth) >= 5
    out["5plus"] = {"n": int(m.sum()),
                    "accuracy": float((pred[m] == truth[m]).mean())
                    if m.any() else None}
    return out


def main():
    with open(os.path.join(B.HERE, "metrics-train-bar-iter12.json")) as f:
        train = json.load(f)
    baseline = train["baseline"]
    candidates = train["candidates"]
    passers = [name for name, c in candidates.items()
               if c["result"]["guardrails_ok"]]
    passers.sort(key=lambda n: -candidates[n]["result"]["selection_score"])
    print("selection guardrail passers:", passers, flush=True)

    raw, _, base_bar = B.load_v10()
    expanded = B.expanded94()
    confirm = {}
    adopted = None
    if passers:
        synth_confirm = B.synthetic_selection(
            workers=2, seed0=CONFIRM_SEED0,
            cache_name="synthetic-confirm-cache.npz")
        base_confirm = B.evaluate_candidate(base_bar, synth_confirm,
                                            expanded)
        print("confirm baseline", B.brief(base_confirm), flush=True)
        confirm["baseline"] = base_confirm
        confirm["candidates"] = {}
        for name in passers:
            path = os.path.join(B.HERE, candidates[name]["file"])
            params = load_bar(path)
            result = B.evaluate_candidate(params, synth_confirm, expanded)
            ok, reasons = B.confirmation_guardrails(result, base_confirm)
            result["confirmation_ok"] = ok
            result["confirmation_reasons"] = reasons
            confirm["candidates"][name] = result
            print("confirm", name, "OK" if ok else "no",
                  B.brief(result), "; ".join(reasons), flush=True)
            if ok and adopted is None:
                adopted = name
    print("adopted:", adopted, flush=True)

    # Diagnostic height slices: baseline versus adopted, or the
    # highest-scoring candidate if none adopted. Not selection.
    synth = B.synthetic_selection(workers=2)
    diag_name = adopted or max(
        candidates, key=lambda n: candidates[n]["result"]["selection_score"])
    diag_params = load_bar(os.path.join(B.HERE,
                                        candidates[diag_name]["file"]))
    diagnostics = {
        "note": "raw signed argmax by abs signed height, selection "
                "synthetic seed0 1210900 pooled, both-bar excluded, "
                "diagnostic only",
        "baseline_v10": height_slices(base_bar, synth),
        "candidate": diag_name,
        "candidate_slices": height_slices(diag_params, synth),
    }
    print("diagnostics", json.dumps(diagnostics), flush=True)

    summary = {
        "note": "Iteration 12 worker 2 bar head fixed mix. "
                "Expanded94 partly development-set, flagged dev. "
                "Pristine/unseen/additions never evaluated; honest "
                "cells not spent. Mandatory review, decline 0.6. "
                "Alpha is weight toward trained, frozen v10 keeps "
                "0.65 to 0.80; see PREREGISTRATION wording note.",
        "baseline": "v10 plus single-observation bar DP gamma 2.0, "
                    "temperature 1.12, no C_dy",
        "baseline_reproduction_checks":
            train["baseline_reproduction_checks"],
        "selection_synthetic_seed0": B.SYNTH_SEED0,
        "confirm_synthetic_seed0": CONFIRM_SEED0,
        "train_boards": train["train_boards"],
        "signed_dist_rows": train["signed_dist_rows"],
        "mix_counts": train["mix_counts"],
        "baseline_result": baseline,
        "candidates": {
            name: {
                "file": c["file"], "sha256": c["sha256"],
                "point_byte_equal_v10": c["point_byte_equal_v10"],
                "loss": c["loss"], "epoch": c["epoch"],
                "alpha_toward_trained": c["alpha_toward_trained"],
                "bar_diff_total_l2": c["bar_diff_vs_v10"]["total_l2"],
                "selection_score": c["result"]["selection_score"],
                "guardrails_ok": c["result"]["guardrails_ok"],
                "guardrail_reasons": c["result"]["guardrail_reasons"],
                "result": c["result"],
            } for name, c in candidates.items()},
        "selection_passers": passers,
        "confirmation": confirm,
        "adopted": adopted,
        "diagnostics_height_slices": diagnostics,
    }
    with open(os.path.join(B.HERE, "metrics-bar-iter12.json"), "w") as f:
        json.dump(summary, f, indent=1)
    print("wrote metrics-bar-iter12.json", flush=True)

    if adopted:
        c = candidates[adopted]
        path = os.path.join(B.HERE, c["file"])
        sha = hashlib.sha256(open(path, "rb").read()).hexdigest()
        assert sha == c["sha256"]
        assert c["point_byte_equal_v10"]
        config = {
            "candidate_name": f"v10 point head frozen plus bar head "
                              f"{adopted} plus bar DP gamma 2.0",
            "model_file": c["file"],
            "model_sha256": sha,
            "point_weights": "byte-equal to v10, verified",
            "bar_head": {
                "training": "fixed mix empty 45 percent, heights 4 "
                            "to 5 total 10 percent, close-pair "
                            "themes, warm start v10 bar head",
                "loss": c["loss"], "epoch": c["epoch"],
                "alpha_toward_trained": c["alpha_toward_trained"],
                "alpha_toward_frozen_v10":
                    1.0 - c["alpha_toward_trained"],
                "bar_diff_total_l2_vs_v10":
                    c["bar_diff_vs_v10"]["total_l2"],
            },
            "decode": dict(B.BASE_CONFIG),
            "temperature": 1.12,
            "decline_threshold": 0.6,
            "mandatory_review": True,
            "recommendation": "provisional adopt, coordinator "
                              "honest-cell check required; this "
                              "worker never evaluated pristine, "
                              "unseen, or additions",
            "caveat": "Selection on fresh synthetic plus expanded94 "
                      "macro/LOSO only; expanded94 is partly "
                      "development-set. Synthetic numbers are not "
                      "real-photo accuracy.",
        }
        with open(os.path.join(B.HERE, "candidate-config.json"), "w") as f:
            json.dump(config, f, indent=1)
        print("wrote candidate-config.json", flush=True)


if __name__ == "__main__":
    main()
