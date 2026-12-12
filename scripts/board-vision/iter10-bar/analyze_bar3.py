#!/usr/bin/env python3
"""Iteration 10 worker 2, part 3: candidate refinement.

Negative pair gamma (matched-pair bonus under single observation),
slack_mu combinations, nested LOSO for slack families, and
per-subset bar breakdowns for base vs gamma4 vs single-obs.
Same tuning discipline: fresh synthetic plus expanded94 (partly
development-set) only. No em dashes.
"""
import json
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
from analyze_bar import load_per_frame, arrays, metrics, slim, get_synthetic
from bar_dp import decode_batch, point_dp, DEFAULT_CONFIG


def cfg(**kw):
    c = dict(DEFAULT_CONFIG)
    c.update(kw)
    return c


def subset_bar(pred, truth):
    """Bar metrics split by truth pattern: empty, single, both."""
    out = {}
    patterns = {
        "truth_empty": (truth[:, 24] == 0) & (truth[:, 25] == 0),
        "truth_single": ((truth[:, 24] > 0) ^ (truth[:, 25] < 0)),
        "truth_both": (truth[:, 24] > 0) & (truth[:, 25] < 0),
    }
    for name, m in patterns.items():
        if m.sum() == 0:
            out[name] = {"frames": 0}
            continue
        out[name] = {
            "frames": int(m.sum()),
            "bar_pair_exact": float(
                (pred[m, 24:26] == truth[m, 24:26]).all(axis=1).mean()),
            "bar_strip_accuracy": float(
                (pred[m, 24:26] == truth[m, 24:26]).mean()),
            "fp_strips": int(((truth[m, 24:26] == 0)
                              & (pred[m, 24:26] != 0)).sum()),
            "nz_correct": int(((truth[m, 24:26] != 0)
                               & (pred[m, 24:26] == truth[m, 24:26])).sum()),
            "nz_n": int((truth[m, 24:26] != 0).sum()),
            "both_pred_frames": int(((pred[m, 24] > 0)
                                     & (pred[m, 25] < 0)).sum()),
        }
    return out


def main():
    data = {}
    for mode in ("auto", "manual"):
        rows = load_per_frame(os.path.join(
            ROOT, "iter9-train", f"per-frame-v9-{mode}-143.jsonl"))
        probs, truth, stored, sources = arrays(rows)
        data[f"expanded94_{mode}"] = (probs, truth, sources)
        print(mode, "bar rows identical max diff",
              float(np.abs(probs[:, 24] - probs[:, 25]).max()), flush=True)
    synth_probs, synth_labels, variant = get_synthetic()
    for var in ("id", "auto_jitter"):
        m = variant == var
        data[f"synthetic_{var}"] = (synth_probs[m], synth_labels[m], None)
        print(var, "bar rows identical max diff",
              float(np.abs(synth_probs[m, 24]
                           - synth_probs[m, 25]).max()), flush=True)

    caches = {name: point_dp(np.log(np.maximum(p, 1e-12)))
              for name, (p, t, s) in data.items()}

    def evaluate(c):
        row = {"config": {k: c[k] for k in c
                          if c[k] != DEFAULT_CONFIG[k]}}
        for name, (probs, truth, sources) in data.items():
            pred = decode_batch(probs, c, point_cache=caches[name])
            row[name] = metrics(pred, truth, probs, sources)
        return row

    def show(row):
        a, man = row["expanded94_auto"], row["expanded94_manual"]
        si, sj = row["synthetic_id"], row["synthetic_auto_jitter"]
        print(row["config"],
              f"| expAuto exact {a['exact']} pp {a['per_point']:.3f} corr {a['mean_corrections']:.3f} macroCorr {a['macro_corrections']:.3f} barNZ {a['bar_nonzero_correct']}/{a['bar_nonzero_n']} FP {a['bar_empty_fp']}/{a['bar_empty_n']}",
              f"| expMan exact {man['exact']} corr {man['mean_corrections']:.3f} macroCorr {man['macro_corrections']:.3f} barNZ {man['bar_nonzero_correct']}/{man['bar_nonzero_n']} FP {man['bar_empty_fp']}",
              f"| synId exact {si['exact']} corr {si['mean_corrections']:.3f} barNZ {si['bar_nonzero_correct']}/{si['bar_nonzero_n']} FP {si['bar_empty_fp']}/{si['bar_empty_n']}",
              f"| synJit exact {sj['exact']} corr {sj['mean_corrections']:.3f} barNZ {sj['bar_nonzero_correct']}/{sj['bar_nonzero_n']} FP {sj['bar_empty_fp']}/{sj['bar_empty_n']}",
              flush=True)

    families = {
        "single_pair_bonus": [cfg(bar_single_obs=True, bar_pair_gamma=v)
                              for v in [2, 0, -0.5, -1, -1.5, -2, -3]],
        "single_x_slack": [cfg(bar_single_obs=True, bar_pair_gamma=2,
                               slack_mu=v)
                           for v in [0, 0.05, 0.1, 0.15, 0.2]],
        "gamma4_x_slack": [cfg(both_bar_gamma=4, slack_mu=v)
                           for v in [0, 0.05, 0.1, 0.2]],
        "single_bonus_x_slack": [
            cfg(bar_single_obs=True, bar_pair_gamma=g, slack_mu=s)
            for g in [-1, -2] for s in [0.05, 0.1]],
    }
    sweeps = {}
    for fam, configs in families.items():
        print(f"== {fam}", flush=True)
        sweeps[fam] = []
        for c in configs:
            row = evaluate(c)
            sweeps[fam].append(row)
            show(row)

    # Nested LOSO: slack alone and single-obs plus slack.
    loso_families = {
        "slack_mu": [cfg(slack_mu=v)
                     for v in [0, 0.05, 0.1, 0.15, 0.2, 0.3]],
        "single_x_slack": [cfg(bar_single_obs=True, bar_pair_gamma=2,
                               slack_mu=v)
                           for v in [0, 0.05, 0.1, 0.15, 0.2, 0.3]],
        "single_pair_bonus": [cfg(bar_single_obs=True, bar_pair_gamma=v)
                              for v in [2, 0, -0.5, -1, -1.5, -2, -3]],
    }
    loso = {}
    for fam, configs in loso_families.items():
        loso[fam] = {}
        for mode in ("auto", "manual"):
            probs, truth, sources = data[f"expanded94_{mode}"]
            cache = caches[f"expanded94_{mode}"]
            preds = [decode_batch(probs, c, point_cache=cache)
                     for c in configs]
            base_pred = decode_batch(probs, {}, point_cache=cache)
            held = np.zeros_like(truth)
            chosen = {}
            for s in sorted(set(sources)):
                tr = [i for i, x in enumerate(sources) if x != s]
                te = [i for i, x in enumerate(sources) if x == s]
                keys = [(int((p[tr, :26] != truth[tr, :26]).sum()), j)
                        for j, p in enumerate(preds)]
                j = min(keys)[1]
                chosen[s] = {k: configs[j][k] for k in configs[j]
                             if configs[j][k] != DEFAULT_CONFIG[k]}
                held[te] = preds[j][te]
            loso[fam][mode] = {
                "chosen_by_held_source": chosen,
                "nested": metrics(held, truth, probs, sources),
                "base": metrics(base_pred, truth, probs, sources),
            }
            print("nested LOSO", fam, mode, chosen, flush=True)
            print(" nested", slim(loso[fam][mode]["nested"]),
                  "base", slim(loso[fam][mode]["base"]), flush=True)

    # Per-subset bar breakdown for the three structural options.
    options = {
        "base": cfg(),
        "both_gamma4": cfg(both_bar_gamma=4),
        "single_obs_pair2": cfg(bar_single_obs=True, bar_pair_gamma=2),
        "single_obs_bonus1": cfg(bar_single_obs=True, bar_pair_gamma=-1),
    }
    breakdown = {}
    for oname, c in options.items():
        breakdown[oname] = {}
        for name, (probs, truth, sources) in data.items():
            pred = decode_batch(probs, c, point_cache=caches[name])
            breakdown[oname][name] = {
                "overall": slim(metrics(pred, truth, probs, sources)),
                "by_truth_pattern": subset_bar(pred, truth),
            }
            print(oname, name, breakdown[oname][name]["by_truth_pattern"],
                  flush=True)

    out = {
        "note": "Candidate refinement, synthetic plus expanded94 "
                "(partly development-set) only.",
        "sweeps": {fam: [{"config": r["config"],
                          **{name: slim(r[name]) for name in r
                             if name != "config"}}
                         for r in rows]
                   for fam, rows in sweeps.items()},
        "nested_loso": {
            fam: {mode: {"chosen_by_held_source": v["chosen_by_held_source"],
                         "nested": slim(v["nested"]),
                         "base": slim(v["base"])}
                  for mode, v in modes.items()}
            for fam, modes in loso.items()},
        "breakdown": breakdown,
    }
    with open(os.path.join(HERE, "metrics-bar-iter10-part3.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("wrote metrics-bar-iter10-part3.json", flush=True)


if __name__ == "__main__":
    main()
