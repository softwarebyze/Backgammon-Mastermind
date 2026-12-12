#!/usr/bin/env python3
"""Evaluate v6 vs v5 on the 93 labeled frames (iteration 6, worker A).

Manual corners and iter5 auto corners (auto-corners-93.json), totals
DP, decline threshold 0.6, exact means all 24 points plus both bar
counts. Subsets: orig77 (original 77, development-set for v5 phase
selection and auto corner tuning), expanded93, new16, newsources13
(13 frames, 3 sources never seen in iterations 1-4; reported only,
never used for tuning or model selection). Use --orig77-only for
intermediate checkpoint checks so new sources stay pristine until the
final model is fixed. Frames local only, never committed. Mandatory
review retained.
"""
import argparse
import collections
import importlib.util
import json
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
LABELS = os.path.expanduser(
    "~/workspace/goals/backgammon-mastermind-board-scanner/"
    "hidden_files/real-eval-labels.jsonl")
NEW_SOURCES = {"7KmvYPa0kus", "spW1KHxS2lU", "5iOq4qCi-mM"}


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    spec.loader.exec_module(mod)
    return mod


def extra(records):
    pred = np.array([r["pred"] for r in records])
    truth = np.array([r["truth"] for r in records])
    pp, tt = pred[:, :24], truth[:, :24]
    occ = tt != 0
    out = {
        "occupied_accuracy": float((pp[occ] == tt[occ]).mean()),
        "occupied_n": int(occ.sum()),
        "occupied_to_empty": int((occ & (pp == 0)).sum()),
        "empty_accuracy": float((pp[~occ] == 0).mean()),
        "empty_to_occupied": int(((~occ) & (pp != 0)).sum()),
        "sign_flips": int((occ & (pp != 0)
                           & ((pp > 0) != (tt > 0))).sum()),
        "undercounts": int((occ & (pp != 0) & ((pp > 0) == (tt > 0))
                            & (np.abs(pp) < np.abs(tt))).sum()),
        "overcounts": int((occ & (pp != 0) & ((pp > 0) == (tt > 0))
                           & (np.abs(pp) > np.abs(tt))).sum()),
        "bar_accuracy": float((pred[:, 24:26] == truth[:, 24:26]).mean()),
        "bar_nonzero_n": int((truth[:, 24:26] != 0).sum()),
        "bar_nonzero_correct": int(((truth[:, 24:26] != 0)
                                    & (pred[:, 24:26]
                                       == truth[:, 24:26])).sum()),
        "by_height": {},
        "by_source": {},
    }
    for h in (0, 1, 2, 3, 4, 5):
        m = (np.abs(tt) == h) if h < 5 else (np.abs(tt) >= 5)
        if m.any():
            out["by_height"]["5+" if h == 5 else str(h)] = {
                "n": int(m.sum()),
                "accuracy": float((pp[m] == tt[m]).mean()),
                "to_empty": int((m & (pp == 0) & occ).sum()),
                "mean_abs_err": float(np.abs(pp[m] - tt[m]).mean()),
            }
    by_src = collections.defaultdict(list)
    for r in records:
        by_src[r["source_id"]].append(r)
    for src, recs in sorted(by_src.items()):
        p = np.array([r["pred"] for r in recs])
        t = np.array([r["truth"] for r in recs])
        out["by_source"][src] = {
            "n": len(recs),
            "exact_count": int((~(p[:, :26] != t[:, :26]).any(axis=1)).sum()),
            "per_point": float((p[:, :24] == t[:, :24]).mean()),
            "mean_corrections": float((p[:, :26] != t[:, :26]).sum(axis=1).mean()),
            "occupied_to_empty": int(((t[:, :24] != 0)
                                      & (p[:, :24] == 0)).sum()),
        }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--orig77-only", action="store_true")
    ap.add_argument("--models", default="v5,v6",
                    help="comma list among v5,v6,v6_phaseA,v6_phaseB")
    ap.add_argument("--out", default=os.path.join(HERE, "metrics-v6.json"))
    ap.add_argument("--synthetic", action="store_true")
    args = ap.parse_args()
    harness = load("eval_real", os.path.join(ROOT, "iter3-eval", "eval_real.py"))
    rows = harness.load_labels(LABELS)
    add_keys = set()
    for line in open(os.path.join(ROOT, "iter5-data", "additions.jsonl")):
        r = json.loads(line)
        add_keys.add((r["source_id"], os.path.basename(r["frame_path"])))
    subsets = {
        "orig77": [r for r in rows if (r["source_id"],
                   os.path.basename(r["frame_path"])) not in add_keys],
        "expanded93": rows,
        "new16": [r for r in rows if (r["source_id"],
                  os.path.basename(r["frame_path"])) in add_keys],
        "newsources13": [r for r in rows if r["source_id"] in NEW_SOURCES],
    }
    if args.orig77_only:
        subsets = {"orig77": subsets["orig77"]}
    auto = {tuple(k.split("|", 1)): [tuple(c) for c in v] for k, v in
            json.load(open(os.path.join(
                ROOT, "iter5-combined", "auto-corners-93.json"))).items()}
    model_defs = {
        "v5": (os.path.join(ROOT, "sim-prototype-v5", "inference_v5.py"),
               os.path.join(ROOT, "sim-prototype-v5", "model_v5.npz")),
        "v6": (os.path.join(HERE, "sim-prototype-v6", "inference_v6.py"),
               os.path.join(HERE, "sim-prototype-v6", "model_v6.npz")),
        "v6_phaseA": (os.path.join(HERE, "sim-prototype-v6", "inference_v6.py"),
                      os.path.join(HERE, "sim-prototype-v6",
                                   "model_v6_phaseA.npz")),
        "v6_phaseB": (os.path.join(HERE, "sim-prototype-v6", "inference_v6.py"),
                      os.path.join(HERE, "sim-prototype-v6",
                                   "model_v6_phaseB.npz")),
    }
    results = {"note": "totals DP, decline 0.6, mandatory review; "
                       "orig77 and auto corners development-set; "
                       "newsources13 reported only, not tuned on",
               "subsets": {}}
    for sname, srows in subsets.items():
        results["subsets"][sname] = {"n": len(srows), "models": {}}
        for mname in args.models.split(","):
            inf_path, model_path = model_defs[mname]
            model = harness.StripModel(inf_path, model_path)
            for corner in ("manual", "auto"):
                override = None
                if corner == "auto":
                    override = lambda row, c: auto[(row["source_id"],
                               os.path.basename(row["frame_path"]))]
                recs = harness.collect_predictions(
                    srows, model, decode="dp", corners_override=override)
                m = harness.summarize(recs, 0.6)
                m.update(extra(recs))
                results["subsets"][sname]["models"][f"{mname}_{corner}"] = m
                print(sname, mname, corner,
                      f"exact {m['exact_count']}/{m['n']}",
                      f"per-point {100*m['per_point']:.1f}%",
                      f"corr {m['mean_corrections']:.2f}",
                      f"decline {100*m['decline_rate']:.0f}%",
                      f"conf-wrong {m['confident_wrong']}",
                      f"occ-to-empty {m['occupied_to_empty']}",
                      f"bar-nonzero {m['bar_nonzero_correct']}/"
                      f"{m['bar_nonzero_n']}", flush=True)
                if sname == "expanded93" and mname in ("v5", "v6"):
                    path = os.path.join(
                        HERE, f"per-frame-{mname}-{corner}-93.jsonl")
                    with open(path, "w") as f:
                        for r in recs:
                            d = harness.record_to_jsonable(r)
                            d["probs_label"] = [
                                [round(float(v), 6) for v in row]
                                for row in r["probs_label"]]
                            f.write(json.dumps(d) + "\n")
                    print("wrote", path, flush=True)
    if args.synthetic:
        results["synthetic_v6_only"] = synthetic()
    with open(args.out, "w") as f:
        json.dump(results, f, indent=1)
    print("wrote", args.out)


def synthetic(n=40):
    """V6 synthetic sanity slices, fresh seeds. Synthetic only, not
    real accuracy, and not comparable to v5 synthetic slices because
    extraction changed."""
    sys.path.insert(0, os.path.join(HERE, "sim-prototype-v6"))
    import prototype_v6 as P
    import inference_v6 as inf
    params = inf.load_params(os.path.join(
        HERE, "sim-prototype-v6", "model_v6.npz"))

    class M:
        p = params

        def probs(self, x):
            out = np.empty((len(x), 17), dtype=np.float32)
            for s in range(0, len(x), 1024):
                out[s:s + 1024] = inf.forward(params, x[s:s + 1024])
            return out

    color_themes = (P.make_augmented_themes(P.TEST_THEMES, 40, seed=424242)
                    + P.make_saturated_themes(40, seed=515151))
    slice_defs = [
        ("mild", "clean", "mild", P.mixed_train_themes_v6()),
        ("clean", "clean", "test", P.TEST_THEMES),
        ("tilt", "tilt", "test", P.TEST_THEMES),
        ("dim", "dim", "test", P.TEST_THEMES),
        ("overlap", "overlap", "test", P.TEST_THEMES),
        ("hand", "hand", "test", P.TEST_THEMES),
        ("overlay", "clean", "overlay", color_themes),
        ("corner", "clean", "corner", color_themes),
        ("realism", "clean", "realism", color_themes),
        ("heldout", "clean", "heldout",
         P.make_saturated_themes(60, seed=606060)),
        ("real_theme", "clean", "test", P.REAL_BOARD_THEMES),
        ("hard_theme", "clean", "mild", P.HARD_PAIR_THEMES),
        ("registration", "clean", "registration", P.TEST_THEMES),
        ("legacy_clean", "clean", None, P.TEST_THEMES),
    ]
    out = {}
    for k, (name, slice_name, style_mode, themes) in enumerate(slice_defs):
        feats, labels, _, _ = P.make_dataset(
            n, seed=301000 + 137 * k, themes=themes,
            slice_name=slice_name, style_mode=style_mode, workers=2)
        r = P.evaluate(M(), feats, labels)
        out[name] = r
        print("synthetic", name, f"exact {100*r['exact_rate']:.1f}%",
              f"dp {100*r['exact_rate_totals_dp']:.1f}%",
              f"per-point {100*r['per_point_accuracy']:.1f}%",
              f"wrong-conf {r['wrong_confident_count']}", flush=True)
    return out


if __name__ == "__main__":
    main()
