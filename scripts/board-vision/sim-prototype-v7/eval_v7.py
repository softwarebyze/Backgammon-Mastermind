#!/usr/bin/env python3
"""Evaluate v6 vs v7 candidates (iteration 7, worker A).

Labels 108, manual refit corners from label rows, auto corners from
iter6-combined/auto-corners-108.json. Totals DP, decline 0.6,
temperature 1.12, exact means all 24 points plus both bar counts.
Subsets: orig77 (development-set, candidate selection only),
expanded93 (development-set in part), pristine15 (report only, never
selection or tuning), all108. Newsources13 is inside expanded93 and
is never tuned on. Use --orig77-only first to select the candidate,
then run full with --models v6,v7 for the selected model. Frames
local only, never committed. Mandatory review retained.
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
PRISTINE_SOURCES = {"n4vUXc_UE6k", "QpmQhMLfMMA", "GmqfY2a1qjU",
                    "bPJNa7LZCIc"}
ITER5_SOURCES = {"7KmvYPa0kus", "spW1KHxS2lU", "5iOq4qCi-mM"}


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    spec.loader.exec_module(mod)
    return mod


def key(r):
    return (r["source_id"], os.path.basename(r["frame_path"]))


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
        "empty_n": int((~occ).sum()),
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
        "bar_nonzero_to_empty": int(((truth[:, 24:26] != 0)
                                     & (pred[:, 24:26] == 0)).sum()),
        "bar_empty_to_occupied": int(((truth[:, 24:26] == 0)
                                      & (pred[:, 24:26] != 0)).sum()),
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
        occ_s = t[:, :24] != 0
        out["by_source"][src] = {
            "n": len(recs),
            "exact_count": int((~(p[:, :26] != t[:, :26]).any(axis=1)).sum()),
            "per_point": float((p[:, :24] == t[:, :24]).mean()),
            "mean_corrections": float((p[:, :26] != t[:, :26]).sum(axis=1).mean()),
            "empty_accuracy": float((p[:, :24][~occ_s] == 0).mean()),
            "occupied_accuracy": float(
                (p[:, :24][occ_s] == t[:, :24][occ_s]).mean()),
            "occupied_to_empty": int(((t[:, :24] != 0)
                                      & (p[:, :24] == 0)).sum()),
            "empty_to_occupied": int(((t[:, :24] == 0)
                                      & (p[:, :24] != 0)).sum()),
        }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--orig77-only", action="store_true")
    ap.add_argument("--models", default="v6,v7",
                    help="comma list among v6,v7,v7A,v7B,v7C")
    ap.add_argument("--out", default=os.path.join(HERE, "metrics-v7.json"))
    args = ap.parse_args()
    harness = load("eval_real", os.path.join(ROOT, "iter3-eval",
                                            "eval_real.py"))
    rows = harness.load_labels(LABELS)
    subsets = {
        "orig77": [r for r in rows
                   if r["source_id"] not in PRISTINE_SOURCES
                   and r["source_id"] not in ITER5_SOURCES
                   and r.get("iteration", 0) < 5],
        "expanded93": [r for r in rows
                       if r["source_id"] not in PRISTINE_SOURCES],
        "pristine15": [r for r in rows
                       if r["source_id"] in PRISTINE_SOURCES],
        "all108": rows,
    }
    if len(subsets["orig77"]) != 77:
        add5 = set()
        for line in open(os.path.join(ROOT, "iter5-data",
                                      "additions.jsonl")):
            r = json.loads(line)
            add5.add((r["source_id"], os.path.basename(r["frame_path"])))
        subsets["orig77"] = [r for r in subsets["expanded93"]
                             if key(r) not in add5]
    for k, v in subsets.items():
        print(k, len(v), len({r["source_id"] for r in v}), "sources",
              flush=True)
    if args.orig77_only:
        subsets = {"orig77": subsets["orig77"]}
    auto = {tuple(k.split("|", 1)): [tuple(c) for c in v]
            for k, v in json.load(open(os.path.join(
                ROOT, "iter6-combined", "auto-corners-108.json"))).items()}
    missing = [key(r) for r in rows if key(r) not in auto]
    assert not missing, missing
    model_defs = {
        "v6": (os.path.join(ROOT, "iter6-train", "sim-prototype-v6",
                            "inference_v6.py"),
               os.path.join(ROOT, "iter6-train", "model_v6.npz")),
        "v7": (os.path.join(HERE, "sim-prototype-v7", "inference_v7.py"),
               os.path.join(HERE, "model_v7.npz")),
        "v7A": (os.path.join(HERE, "sim-prototype-v7", "inference_v7.py"),
                os.path.join(HERE, "sim-prototype-v7",
                             "model_v7_candidateA.npz")),
        "v7B": (os.path.join(HERE, "sim-prototype-v7", "inference_v7.py"),
                os.path.join(HERE, "sim-prototype-v7",
                             "model_v7_candidateB.npz")),
        "v7C": (os.path.join(HERE, "sim-prototype-v7", "inference_v7.py"),
                os.path.join(HERE, "sim-prototype-v7",
                             "model_v7_candidateC.npz")),
    }
    results = {"note": "totals DP, decline 0.6, temperature 1.12, "
                       "mandatory review; orig77 development-set "
                       "selection, expanded93 development-set in part, "
                       "pristine15 report only never tuned on",
               "subsets": {}}
    for sname, srows in subsets.items():
        results["subsets"][sname] = {"n": len(srows), "models": {}}
        for mname in args.models.split(","):
            inf_path, model_path = model_defs[mname]
            model = harness.StripModel(inf_path, model_path)
            for corner in ("manual_refit", "auto"):
                override = None
                if corner == "auto":
                    override = lambda row, c: auto[key(row)]
                recs = harness.collect_predictions(
                    srows, model, decode="dp", corners_override=override)
                m = harness.summarize(recs, 0.6)
                m.update(extra(recs))
                results["subsets"][sname]["models"][
                    f"{mname}_{corner}"] = m
                print(sname, mname, corner,
                      f"exact {m['exact_count']}/{m['n']}",
                      f"per-point {100*m['per_point']:.1f}%",
                      f"corr {m['mean_corrections']:.2f}",
                      f"decline {100*m['decline_rate']:.0f}%",
                      f"conf-wrong {m['confident_wrong']}",
                      f"empty {100*m['empty_accuracy']:.1f}%",
                      f"occ {100*m['occupied_accuracy']:.1f}%",
                      f"occ-to-empty {m['occupied_to_empty']}",
                      f"flips {m['sign_flips']}",
                      f"bar-nonzero {m['bar_nonzero_correct']}/"
                      f"{m['bar_nonzero_n']}", flush=True)
                if sname == "all108" and mname == "v7":
                    path = os.path.join(
                        HERE, f"per-frame-v7-{corner}-108.jsonl")
                    with open(path, "w") as f:
                        for r in recs:
                            d = harness.record_to_jsonable(r)
                            if "probs_label" in r:
                                d["probs_label"] = [
                                    [round(float(v), 6) for v in row]
                                    for row in r["probs_label"]]
                            f.write(json.dumps(d) + "\n")
                    print("wrote", path, flush=True)
    with open(args.out, "w") as f:
        json.dump(results, f, indent=1)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
