#!/usr/bin/env python3
"""Iteration 10 worker 2, part 2: structural bar fix sweep.

Families: extended both_bar_gamma, gamma x bar_temp, single
observation score log q(a-b) with pair gamma, and the leading
config plus slack_mu. Same tuning discipline as analyze_bar.py:
fresh synthetic plus expanded94 (partly development-set) macro and
nested LOSO only. No pristine/unseen/additions numbers. No em
dashes.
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
from analyze_bar import (load_per_frame, arrays, metrics, slim,
                         get_synthetic)
from bar_dp import decode_batch, point_dp, DEFAULT_CONFIG


def cfg(**kw):
    c = dict(DEFAULT_CONFIG)
    c.update(kw)
    return c


def main():
    data, rows_by = {}, {}
    for mode in ("auto", "manual"):
        rows = load_per_frame(os.path.join(
            ROOT, "iter9-train", f"per-frame-v9-{mode}-143.jsonl"))
        rows_by[mode] = rows
        probs, truth, stored, sources = arrays(rows)
        data[f"expanded94_{mode}"] = (probs, truth, sources)
    synth_probs, synth_labels, variant = get_synthetic()
    for var in ("id", "auto_jitter"):
        m = variant == var
        data[f"synthetic_{var}"] = (synth_probs[m], synth_labels[m], None)

    # Mirror check: strip 25 row should be strip 24 reversed.
    for name, (probs, truth, _) in data.items():
        diff = np.abs(probs[:, 25, :] - probs[:, 24, ::-1]).max()
        print(name, "bar mirror max abs diff", float(diff), flush=True)

    # FP classification under base DP: phantom opposite side?
    diag = {}
    for name, (probs, truth, sources) in data.items():
        pred = decode_batch(probs, {})
        both_pred = (pred[:, 24] > 0) & (pred[:, 25] < 0)
        fp_mask = (truth[:, 24:26] == 0) & (pred[:, 24:26] != 0)
        fp_frames = np.where(fp_mask.any(axis=1))[0]
        diag[name] = {
            "both_pred_frames": int(both_pred.sum()),
            "both_truth_frames": int(((truth[:, 24] > 0)
                                       & (truth[:, 25] < 0)).sum()),
            "fp_strips": int(fp_mask.sum()),
            "fp_strips_on_both_pred_frames": int(
                fp_mask[both_pred].sum()) if both_pred.any() else 0,
            "fp_strips_opposite_truth_nonzero": int(sum(
                1 for i in fp_frames for s in (24, 25)
                if fp_mask[i, s - 24] and truth[i, 49 - s] != 0)),
            "fp_strips_truth_both_empty": int(sum(
                1 for i in fp_frames for s in (24, 25)
                if fp_mask[i, s - 24]
                and truth[i, 24] == 0 and truth[i, 25] == 0)),
            "base": slim(metrics(pred, truth, probs, sources)),
        }
        print("diag", name, {k: v for k, v in diag[name].items()
                             if k != "base"}, flush=True)

    # Which expanded frames have different v8 vs v9 bar probs, and
    # why that does not contradict the frozen bar head (corner or
    # sign-convention changes between the per-frame files).
    prob_diff = {}
    for mode in ("auto", "manual"):
        v8rows = load_per_frame(os.path.join(
            ROOT, "iter8-train", f"per-frame-v8-{mode}-124.jsonl"))
        v9map = {(r["source_id"], r["frame"]): r for r in rows_by[mode]}
        diffs = []
        for r in v8rows:
            r9 = v9map.get((r["source_id"], r["frame"]))
            if r9 is None:
                continue
            d = float(np.abs(np.array(r["probs_label"])[24:26]
                             - np.array(r9["probs_label"])[24:26]).max())
            if d > 1e-6:
                diffs.append({"source_id": r["source_id"],
                              "frame": r["frame"], "max_abs_diff": d})
        prob_diff[mode] = diffs
        print("v8-v9 bar prob diff frames", mode, len(diffs), diffs[:20],
              flush=True)

    families = {
        "both_gamma_ext": [cfg(both_bar_gamma=v)
                           for v in [0, 1, 2, 3, 4, 6, 8, 12]],
        "gamma_x_temp": [cfg(both_bar_gamma=g, bar_temp=t)
                         for g in [2, 4, 8] for t in [1, 1.5, 2, 2.5]],
        "single_obs_pair": [cfg(bar_single_obs=True, bar_pair_gamma=v)
                            for v in [0, 0.5, 1, 1.5, 2, 3, 4, 6, 8]],
        "single_obs_x_temp": [cfg(bar_single_obs=True, bar_pair_gamma=g,
                                  bar_temp=t)
                              for g in [1, 2, 4] for t in [1, 1.5, 2]],
        "single_obs_x_flat": [cfg(bar_single_obs=True, bar_pair_gamma=2,
                                  bar_flat=v)
                              for v in [0, 0.25, 0.5]],
    }
    caches = {name: point_dp(np.log(np.maximum(p, 1e-12)))
              for name, (p, t, s) in data.items()}
    sweeps = {}
    for fam, configs in families.items():
        sweeps[fam] = []
        print(f"== {fam}", flush=True)
        for c in configs:
            row = {"config": {k: c[k] for k in c
                              if c[k] != DEFAULT_CONFIG[k]}}
            for name, (probs, truth, sources) in data.items():
                pred = decode_batch(probs, c, point_cache=caches[name])
                row[name] = metrics(pred, truth, probs, sources)
            sweeps[fam].append(row)
            a, man = row["expanded94_auto"], row["expanded94_manual"]
            si, sj = row["synthetic_id"], row["synthetic_auto_jitter"]
            print(row["config"],
                  f"| expAuto exact {a['exact']} pp {a['per_point']:.3f} corr {a['mean_corrections']:.3f} macroCorr {a['macro_corrections']:.3f} barNZ {a['bar_nonzero_correct']}/{a['bar_nonzero_n']} FP {a['bar_empty_fp']}/{a['bar_empty_n']} bothPred {a['bar_both_pred_frames']}",
                  f"| expMan exact {man['exact']} corr {man['mean_corrections']:.3f} barNZ {man['bar_nonzero_correct']}/{man['bar_nonzero_n']} FP {man['bar_empty_fp']}",
                  f"| synId exact {si['exact']} corr {si['mean_corrections']:.3f} barNZ {si['bar_nonzero_correct']}/{si['bar_nonzero_n']} FP {si['bar_empty_fp']}/{si['bar_empty_n']} bothPred {si['bar_both_pred_frames']}",
                  f"| synJit exact {sj['exact']} corr {sj['mean_corrections']:.3f} barNZ {sj['bar_nonzero_correct']}/{sj['bar_nonzero_n']} FP {sj['bar_empty_fp']}/{sj['bar_empty_n']}",
                  flush=True)

    # Nested LOSO for the two structural families, expanded94 auto
    # primary and manual secondary. Selection on other sources by
    # pooled corrections, tie-break toward the smaller gamma, then
    # synthetic is only a guardrail reported alongside.
    loso_families = {
        "both_gamma": [cfg(both_bar_gamma=v)
                       for v in [0, 0.5, 1, 2, 3, 4, 6, 8]],
        "single_obs_pair": [cfg(bar_single_obs=True, bar_pair_gamma=v)
                            for v in [0, 0.5, 1, 1.5, 2, 3, 4, 6, 8]],
    }
    loso = {}
    for fam, configs in loso_families.items():
        loso[fam] = {}
        for mode in ("auto", "manual"):
            probs, truth, sources = data[f"expanded94_{mode}"]
            cache = caches[f"expanded94_{mode}"]
            preds = [decode_batch(probs, c, point_cache=cache)
                     for c in configs]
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
                "base": metrics(preds[0], truth, probs, sources),
            }
            print("nested LOSO", fam, mode, chosen, flush=True)
            print(" nested", slim(loso[fam][mode]["nested"]),
                  "base", slim(loso[fam][mode]["base"]), flush=True)

    out = {
        "note": "Structural bar DP sweep. Tuning only on fresh "
                "synthetic plus expanded94 (partly development-set) "
                "macro and nested LOSO.",
        "fp_diagnosis": diag,
        "v8_v9_bar_prob_diff_expanded93": prob_diff,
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
    }
    with open(os.path.join(HERE, "metrics-bar-iter10-part2.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("wrote metrics-bar-iter10-part2.json", flush=True)


if __name__ == "__main__":
    main()
