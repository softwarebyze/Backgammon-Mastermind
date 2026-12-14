#!/usr/bin/env python3
"""Iteration 5 leave-one-source-out (LOSO) evaluation of auto corners.

Weight family: iter4 default plus one-at-a-time group scalings and the
new checker-stack term at two weights. Every config is run on every
labeled frame independently (detector is per-frame), so per-fold
selection using only the other 10 sources is exact for this family:
for each held-out source, select the config that is best on the other
10 by (a) mean corner error vs manual, and (b) downstream per-point
accuracy (v4 model, totals DP, decline 0.6), then report that config
on the held-out source. Pooling the 11 held-out folds gives the LOSO
numbers. The fixed iter4 default is reported alongside as the
development-set reference (its weights were tuned on all 77 frames).

Honesty limits, also stated in RESULTS-corners-iter5.md: the config
family and scaling ranges were chosen knowing iter4 development
results on all sources, so LOSO here is held-out conditional on that
family, not a pristine untouched-source test. Manual corners mix
field, rail, and tray conventions by source, which bounds corner
error. Frames are local only, never committed. No em dashes.
"""
import json
import os
import sys
import time
from collections import defaultdict
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.expanduser("~/workspace/board-vision-sim-loop/iter3-eval"))
import eval_real as E  # noqa: E402
import corner_detect_v5 as C  # noqa: E402

D = C.DEFAULT_WEIGHTS


def scaled(names, factor):
    return {n: D[n] * factor for n in names}


CONFIGS = [
    ("default_iter4", {}),
    ("template_low", scaled(["W_TEMPLATE_R2", "W_TEMPLATE_STD", "W_FRAC_CLOSE"], 0.6)),
    ("template_high", scaled(["W_TEMPLATE_R2", "W_TEMPLATE_STD", "W_FRAC_CLOSE"], 1.6)),
    ("edge_low", scaled(["W_EDGE", "W_SIDE_CONTRAST"], 0.4)),
    ("edge_high", scaled(["W_EDGE", "W_SIDE_CONTRAST"], 2.5)),
    ("bar_sym_low", scaled(["W_BAR", "W_BAR_CONTRAST", "W_BAR_STD", "W_SYMMETRY"], 0.4)),
    ("bar_sym_high", scaled(["W_BAR", "W_BAR_CONTRAST", "W_BAR_STD", "W_SYMMETRY"], 2.5)),
    ("geom_low", scaled(["W_ASPECT", "W_HEIGHT_FRAC", "W_WIDTH_FRAC"], 0.4)),
    ("geom_high", scaled(["W_ASPECT", "W_HEIGHT_FRAC", "W_WIDTH_FRAC"], 2.5)),
    ("base_off", {"W_BASE_INSIDE": 0.0, "W_BASE_OUTSIDE": 0.0}),
    ("base_high", scaled(["W_BASE_INSIDE", "W_BASE_OUTSIDE"], 2.0)),
    ("stack_015", {"W_STACK": 0.15}),
    ("stack_04", {"W_STACK": 0.4}),
]


def run_frame(task):
    idx, frame_path = task
    frame = C._Frame(frame_path)
    out = {}
    for name, overrides in CONFIGS:
        corners, score = C.detect_corners(frame, weights=overrides)
        out[name] = {"corners": [[float(x), float(y)] for x, y in corners],
                     "score": float(score)}
    return idx, out


def corner_stats(errs):
    errs = np.asarray(errs, dtype=float)
    return {"mean_px": float(errs.mean()), "median_px": float(np.median(errs)),
            "within_10px": float((errs <= 10).mean()),
            "within_20px": float((errs <= 20).mean()),
            "within_40px": float((errs <= 40).mean())}


def main():
    t0 = time.time()
    rows = E.load_labels(E.DEFAULT_LABELS)
    sources = sorted({r["source_id"] for r in rows})
    print(f"{len(rows)} labeled frames, {len(sources)} sources, "
          f"{len(CONFIGS)} configs", flush=True)
    tasks = [(i, r["frame_path"]) for i, r in enumerate(rows)]
    with Pool(2) as pool:
        results = dict(pool.imap_unordered(run_frame, tasks, chunksize=1))
    print(f"detection done in {time.time() - t0:.0f}s", flush=True)

    manual = [E.resolve_corners(r)[0] for r in rows]
    # Corner errors per config per frame: (4,) array
    cerr = {name: [] for name, _ in CONFIGS}
    for i in range(len(rows)):
        for name, _ in CONFIGS:
            auto = np.array(results[i][name]["corners"])
            cerr[name].append(np.sqrt(((auto - np.array(manual[i])) ** 2).sum(axis=1)))

    model = E.StripModel(
        os.path.expanduser("~/workspace/board-vision-sim-loop/sim-prototype-v4/inference_v4.py"),
        os.path.expanduser("~/workspace/board-vision-sim-loop/sim-prototype-v4/model_v4.npz"))
    # Downstream records per config, plus manual corners
    records = {}
    manual_records = E.collect_predictions(rows, model, decode="dp")
    records["manual"] = manual_records
    for name, _ in CONFIGS:
        auto_by_idx = {i: [tuple(c) for c in results[i][name]["corners"]]
                       for i in range(len(rows))}
        idx_by_key = {(r["source_id"], os.path.basename(r["frame_path"])): i
                      for i, r in enumerate(rows)}
        records[name] = E.collect_predictions(
            rows, model, decode="dp",
            corners_override=lambda row, corners, m=auto_by_idx, k=idx_by_key:
                m[k[(row["source_id"], os.path.basename(row["frame_path"]))]])
    print(f"downstream done in {time.time() - t0:.0f}s", flush=True)

    def downstream_summary(recs):
        s = E.summarize(recs, decline_threshold=0.6)
        return {k: s[k] for k in ("n", "exact_count", "per_point", "per_strip26",
                                  "mean_corrections", "mean_abs_count_error",
                                  "decline_rate", "confident_wrong")}

    # Per-config overall and per-source tables (sensitivity analysis;
    # these are development-set numbers for every config)
    per_config = {}
    for name, _ in CONFIGS:
        all_errs = np.concatenate(cerr[name])
        per_source = {}
        for src in sources:
            idxs = [i for i, r in enumerate(rows) if r["source_id"] == src]
            per_source[src] = {
                "n": len(idxs),
                "corner": corner_stats(np.concatenate([cerr[name][i] for i in idxs])),
                "downstream": downstream_summary([records[name][i] for i in idxs]),
            }
        per_config[name] = {
            "overrides": dict(CONFIGS)[name],
            "corner_overall": corner_stats(all_errs),
            "downstream_overall": downstream_summary(records[name]),
            "per_source": per_source,
        }
        co = per_config[name]["corner_overall"]
        do = per_config[name]["downstream_overall"]
        print(f"{name:16s} corner mean {co['mean_px']:.1f} within20 {co['within_20px']:.3f} "
              f"downstream per_point {do['per_point']:.4f} exact {do['exact_count']}/{do['n']}",
              flush=True)

    manual_per_source = {}
    for src in sources:
        idxs = [i for i, r in enumerate(rows) if r["source_id"] == src]
        manual_per_source[src] = downstream_summary([manual_records[i] for i in idxs])
    print("manual downstream", downstream_summary(manual_records), flush=True)

    # LOSO selection per fold, two criteria
    loso = {}
    for criterion in ("corner", "downstream"):
        folds = {}
        held_records, held_errs = [], []
        for src in sources:
            train = [i for i, r in enumerate(rows) if r["source_id"] != src]
            test = [i for i, r in enumerate(rows) if r["source_id"] == src]
            best_name, best_key = None, None
            for name, _ in CONFIGS:
                if criterion == "corner":
                    key = float(np.concatenate([cerr[name][i] for i in train]).mean())
                    better = best_key is None or key < best_key
                else:
                    s = downstream_summary([records[name][i] for i in train])
                    key = (s["per_point"], s["exact_count"])
                    better = best_key is None or key > best_key
                if better:
                    best_name, best_key = name, key
            folds[src] = {
                "selected_config": best_name,
                "train_criterion_value": best_key if criterion == "corner" else list(best_key),
                "n_test": len(test),
                "corner": corner_stats(np.concatenate([cerr[best_name][i] for i in test])),
                "downstream": downstream_summary([records[best_name][i] for i in test]),
                "default_corner": corner_stats(np.concatenate(
                    [cerr["default_iter4"][i] for i in test])),
                "default_downstream": downstream_summary(
                    [records["default_iter4"][i] for i in test]),
                "manual_downstream": manual_per_source[src],
            }
            held_records += [records[best_name][i] for i in test]
            held_errs += [cerr[best_name][i] for i in test]
            print(f"LOSO-{criterion} hold {src:20s} n={len(test):2d} "
                  f"select {best_name:16s} corner {folds[src]['corner']['mean_px']:.1f} "
                  f"per_point {folds[src]['downstream']['per_point']:.3f} "
                  f"(default {folds[src]['default_downstream']['per_point']:.3f}, "
                  f"manual {manual_per_source[src]['per_point']:.3f})", flush=True)
        loso[criterion] = {
            "folds": folds,
            "pooled_corner": corner_stats(np.concatenate(held_errs)),
            "pooled_downstream": downstream_summary(held_records),
        }

    out = {
        "n_frames": len(rows), "sources": sources,
        "model": "sim-prototype-v4/model_v4.npz, totals DP, decline 0.6",
        "configs": {name: ov for name, ov in CONFIGS},
        "manual_downstream_overall": downstream_summary(manual_records),
        "manual_downstream_per_source": manual_per_source,
        "per_config_development_set": per_config,
        "loso": loso,
        "runtime_s": time.time() - t0,
    }
    with open(os.path.join(HERE, "metrics-loso-iter5.json"), "w") as f:
        json.dump(out, f, indent=1)

    # Per-frame jsonl: manual, default, both LOSO selections, all configs corner mean
    with open(os.path.join(HERE, "per-frame-loso-iter5.jsonl"), "w") as f:
        for i, r in enumerate(rows):
            src = r["source_id"]
            row_out = {
                "source_id": src,
                "frame": os.path.basename(r["frame_path"]),
                "manual_corners": [[float(x), float(y)] for x, y in manual[i]],
                "config_mean_corner_error_px": {
                    name: float(cerr[name][i].mean()) for name, _ in CONFIGS},
                "config_per_point_correct": {
                    name: int((records[name][i]["pred"][:24]
                               == records[name][i]["truth"][:24]).sum())
                    for name, _ in CONFIGS},
                "manual_per_point_correct": int(
                    (manual_records[i]["pred"][:24] == manual_records[i]["truth"][:24]).sum()),
            }
            for criterion in ("corner", "downstream"):
                sel = loso[criterion]["folds"][src]["selected_config"]
                row_out[f"loso_{criterion}_config"] = sel
                row_out[f"loso_{criterion}_corners"] = results[i][sel]["corners"]
                row_out[f"loso_{criterion}_mean_corner_error_px"] = float(cerr[sel][i].mean())
            row_out["default_corners"] = results[i]["default_iter4"]["corners"]
            f.write(json.dumps(row_out) + "\n")
    print("wrote metrics-loso-iter5.json and per-frame-loso-iter5.jsonl")
    print(json.dumps({c: {"corner": loso[c]["pooled_corner"],
                           "downstream": loso[c]["pooled_downstream"]}
                      for c in loso}, indent=1))


if __name__ == "__main__":
    main()
