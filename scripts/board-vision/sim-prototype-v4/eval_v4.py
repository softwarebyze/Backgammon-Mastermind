#!/usr/bin/env python3
"""Real-frame evaluation for the v4 candidate, iteration 4.

Uses the iteration 3 harness (../iter3-eval/eval_real.py) unchanged:
manual corners, totals-constrained DP decoding over 24 points + 2 bar
strips, decline at minimum chosen-class confidence below 0.6, exact
means all 24 points and both bar counts correct. Frames are local
evaluation data only; never commit or redistribute them. No real
labels are used for training; this script only measures.

Models compared on the same 73 labeled frames:
  v3_dp            v3 weights, untempered probs (iteration 3 numbers)
  v4_phaseA_dp     v4 phase A checkpoint, temperature 1.46 applied
  v4_dp            v4 final, temperature 1.46 applied (shipped config)
  v4_raw_dp        v4 final, untempered ablation (inverse temperature)
  v4_dp_rawdecode  v4 final, DP on untempered probs but confidence
                   tempered for decline/confident-wrong (ablation)

Writes metrics-real-v4.json and per-frame-v4.jsonl next to this file.
"""

import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import inference_v4 as inf4  # noqa: E402

HARNESS = os.path.join(HERE, "..", "iter3-eval", "eval_real.py")
LABELS = os.path.expanduser(
    "~/workspace/goals/backgammon-mastermind-board-scanner/"
    "hidden_files/real-eval-labels.jsonl")
V3_INF = os.path.join(HERE, "..", "sim-prototype-v3", "inference_v3.py")
V3_MODEL = os.path.join(HERE, "..", "sim-prototype-v3", "model_v3.npz")
V4_MODEL = os.path.join(HERE, "model_v4.npz")
V4_PHASEA = os.path.join(HERE, "model_v4_phaseA.npz")
DECLINE = 0.6


def load_harness():
    spec = importlib.util.spec_from_file_location("eval_real", HARNESS)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TemperedModel:
    """Wraps a harness StripModel, applying a power transform to probs.

    exponent 1/T tempers, exponent T inverts tempering exactly.
    """

    def __init__(self, inner, exponent):
        self.inner = inner
        self.exponent = exponent

    def predict_probs(self, rectified):
        p = np.maximum(self.inner.predict_probs(rectified), 1e-12)
        q = p ** self.exponent
        return q / q.sum(axis=1, keepdims=True)


def summarize_tempered_confidence(harness, records):
    """Recompute decline/confident-wrong with tempered chosen probs.

    Records were decoded with untempered probs; chosen_prob is the
    untempered probability of the DP-chosen class. Tempering a chosen
    class probability needs the full row, which records keep as
    probs_label, so recompute from there.
    """
    out = []
    for r in records:
        probs = r["probs_label"]
        tempered = inf4.apply_temperature(probs)
        # DP inferred borne-off can exceed the 8 class cap; metrics use
        # strips 0..25 only, so clip for the tray strips.
        chosen_idx = np.clip(r["pred"] + 8, 0, 16)
        r2 = dict(r)
        r2["chosen_prob"] = tempered[np.arange(28), chosen_idx]
        out.append(r2)
    return harness.evaluate(out, decline_threshold=DECLINE)


def main():
    harness = load_harness()
    rows = harness.load_labels(LABELS)
    print(f"{len(rows)} labeled real frames")

    v3 = harness.StripModel(V3_INF, V3_MODEL)
    v4 = harness.StripModel(os.path.join(HERE, "inference_v4.py"), V4_MODEL)
    results = {}

    def run(name, model):
        records = harness.collect_predictions(rows, model, decode="dp")
        results[name] = harness.evaluate(records, decline_threshold=DECLINE)
        o = results[name]["overall"]
        print(f"{name}: exact {o['exact_count']}/{o['n']} "
              f"per-point {100 * o['per_point']:.1f}% "
              f"corrections {o['mean_corrections']:.2f} "
              f"decline {100 * o['decline_rate']:.1f}% "
              f"confident-wrong {o['confident_wrong']}")
        return records

    run("v3_dp", v3)
    if os.path.exists(V4_PHASEA):
        run("v4_phaseA_dp",
            harness.StripModel(os.path.join(HERE, "inference_v4.py"),
                               V4_PHASEA))
    records_v4 = run("v4_dp", v4)
    # Untempered ablation: invert the temperature inference_v4 applies.
    run("v4_raw_dp", TemperedModel(v4, inf4.TEMPERATURE))
    # DP on untempered probs, tempered confidence only.
    raw_records = harness.collect_predictions(
        rows, TemperedModel(v4, inf4.TEMPERATURE), decode="dp")
    results["v4_dp_rawdecode_temperedconf"] = summarize_tempered_confidence(
        harness, raw_records)
    o = results["v4_dp_rawdecode_temperedconf"]["overall"]
    print(f"v4_dp_rawdecode_temperedconf: exact {o['exact_count']}/{o['n']} "
          f"per-point {100 * o['per_point']:.1f}% "
          f"corrections {o['mean_corrections']:.2f} "
          f"decline {100 * o['decline_rate']:.1f}% "
          f"confident-wrong {o['confident_wrong']}")

    results["config"] = {
        "labels": LABELS, "n_labeled": len(rows), "decode": "dp",
        "decline_threshold": DECLINE, "temperature": inf4.TEMPERATURE,
        "corners": "manual (row corners or per-source fallback, iter3 harness)",
        "v3_model": V3_MODEL, "v4_model": V4_MODEL,
    }
    with open(os.path.join(HERE, "metrics-real-v4.json"), "w") as f:
        json.dump(results, f, indent=1)
    with open(os.path.join(HERE, "per-frame-v4.jsonl"), "w") as f:
        for r in records_v4:
            f.write(json.dumps(harness.record_to_jsonable(r)) + "\n")
    print("wrote metrics-real-v4.json and per-frame-v4.jsonl")


if __name__ == "__main__":
    main()
