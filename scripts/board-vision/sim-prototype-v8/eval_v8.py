#!/usr/bin/env python3
"""Evaluate v8 bar head candidates versus v6 (iteration 8).

Expanded93 is development-set in part and is used for candidate
selection only as a per-source macro (LOSO style) alongside the
held-out synthetic selection set in train-v8-info.json. Unseen31
(pristine15 plus new16) is reported only, never selection or
tuning. Totals DP, decline 0.6, temperature 1.12, exact means all
24 points plus both bar counts. Headline sign rule is the harness
rule for checkpoint comparability; corrected-sign cells (cream and
mint as light sets) are reported alongside. Mandatory review
retained. Frames local only, never committed.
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
PRISTINE = {"n4vUXc_UE6k", "QpmQhMLfMMA", "GmqfY2a1qjU", "bPJNa7LZCIc"}
NEW16 = {"Fk3RNL2RxSg", "xzKW7xLlExE", "VQWSsSpcGhs", "zndiQmd15B8"}


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    spec.loader.exec_module(mod)
    return mod


harness = load("eval_real", os.path.join(ROOT, "iter3-eval", "eval_real.py"))


def key(r):
    return r["source_id"] + "|" + os.path.basename(r["frame_path"])


def corrected_sign(row):
    return 1 if row["positive_color"] in {"white", "red", "green",
                                           "cream", "mint"} else -1


def collect(rows, model, corners_map, sign_fn):
    recs = []
    for row in rows:
        corners = corners_map[key(row)] if corners_map else \
            harness.resolve_corners(row)[0]
        arr = harness.warp_frame(row["frame_path"], corners)
        probs = harness.probs_to_label_space(
            model.predict_probs(arr), sign_fn(row))
        dp, chosen = harness.decode_totals_dp(probs)
        raw, _ = harness.decode_raw(probs)
        recs.append(dict(source_id=row["source_id"],
                         frame=os.path.basename(row["frame_path"]),
                         pos_color=row["positive_color"],
                         neg_color=row["negative_color"],
                         truth=harness.label_strips(row), pred=dp,
                         raw=raw, chosen=chosen, probs=probs))
    return recs


def stats(recs):
    if not recs:
        return {"n": 0}
    pred = np.array([r["pred"] for r in recs])
    raw = np.array([r["raw"] for r in recs])
    truth = np.array([r["truth"] for r in recs])
    chosen = np.array([r["chosen"] for r in recs])
    exact = ~(pred[:, :26] != truth[:, :26]).any(axis=1)
    occ = truth[:, :24] != 0
    nz = truth[:, 24:26] != 0
    return {
        "n": len(recs),
        "exact_count": int(exact.sum()),
        "per_point": float((pred[:, :24] == truth[:, :24]).mean()),
        "mean_corrections": float(
            (pred[:, :26] != truth[:, :26]).sum(1).mean()),
        "decline_rate": float((chosen[:, :26].min(1) < 0.6).mean()),
        "confident_wrong": int((((chosen[:, :26].mean(1) >= 0.90)
                                 & (chosen[:, :26].min(1) >= 0.75))
                                & ~exact).sum()),
        "empty_accuracy": float((pred[:, :24][~occ] == 0).mean()),
        "empty_to_occupied": int(((~occ) & (pred[:, :24] != 0)).sum()),
        "occupied_accuracy": float(
            (pred[:, :24][occ] == truth[:, :24][occ]).mean()),
        "occupied_to_empty": int((occ & (pred[:, :24] == 0)).sum()),
        "sign_flips": int((occ & (pred[:, :24] != 0)
                           & ((pred[:, :24] > 0)
                              != (truth[:, :24] > 0))).sum()),
        "bar_accuracy": float(
            (pred[:, 24:26] == truth[:, 24:26]).mean()),
        "bar_nonzero_n": int(nz.sum()),
        "bar_nonzero_correct": int(
            (nz & (pred[:, 24:26] == truth[:, 24:26])).sum()),
        "bar_nonzero_to_empty": int(
            (nz & (pred[:, 24:26] == 0)).sum()),
        "bar_empty_to_occupied": int(
            ((~nz) & (pred[:, 24:26] != 0)).sum()),
        "bar_raw_nonzero_correct": int(
            (nz & (raw[:, 24:26] == truth[:, 24:26])).sum()),
        "bar_raw_empty_to_occupied": int(
            ((~nz) & (raw[:, 24:26] != 0)).sum()),
    }


def macro_per_source(recs):
    by = collections.defaultdict(list)
    for r in recs:
        by[r["source_id"]].append(r)
    per = {s: stats(v) for s, v in sorted(by.items())}
    macro = {
        "sources": len(per),
        "macro_per_point": float(np.mean(
            [v["per_point"] for v in per.values()])),
        "macro_exact_rate": float(np.mean(
            [v["exact_count"] / v["n"] for v in per.values()])),
        "macro_corrections": float(np.mean(
            [v["mean_corrections"] for v in per.values()])),
    }
    return macro, per


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default="v6,v8A,v8B,v8C")
    ap.add_argument("--select-only", action="store_true",
                    help="expanded93 only, for candidate selection")
    ap.add_argument("--out", default=os.path.join(HERE, "metrics-v8.json"))
    ap.add_argument("--per-frame-model", default="",
                    help="write per-frame jsonl for this model, all124")
    args = ap.parse_args()
    rows = harness.load_labels(LABELS)
    auto = {}
    for name in ("iter6-combined/auto-corners-108.json",
                 "iter7-data/auto-corners-pristine-iter7.json"):
        auto.update(json.load(open(os.path.join(ROOT, name))))
    subsets = {
        "expanded93": [r for r in rows if r["source_id"] not in PRISTINE
                       and r["source_id"] not in NEW16],
        "unseen31": [r for r in rows if r["source_id"] in PRISTINE
                     or r["source_id"] in NEW16],
        "all124": rows,
    }
    if args.select_only:
        subsets = {"expanded93": subsets["expanded93"]}
    inf6 = os.path.join(ROOT, "iter6-train", "sim-prototype-v6",
                        "inference_v6.py")
    inf8 = os.path.join(HERE, "sim-prototype-v8", "inference_v8.py")
    v6npz = os.path.join(ROOT, "iter6-train", "model_v6.npz")
    model_defs = {
        "v6": (inf6, v6npz),
        "maskonly": (inf8, v6npz),
        "v8A": (inf8, os.path.join(HERE, "sim-prototype-v8",
                                   "model_v8_candidateA.npz")),
        "v8B": (inf8, os.path.join(HERE, "sim-prototype-v8",
                                   "model_v8_candidateB.npz")),
        "v8C": (inf8, os.path.join(HERE, "sim-prototype-v8",
                                   "model_v8_candidateC.npz")),
        "v8D": (inf8, os.path.join(HERE, "sim-prototype-v8",
                                   "model_v8_candidateD.npz")),
        "v8E": (inf8, os.path.join(HERE, "sim-prototype-v8",
                                   "model_v8_candidateE.npz")),
        "v8F": (inf8, os.path.join(HERE, "sim-prototype-v8",
                                   "model_v8_candidateF.npz")),
        "v8": (inf8, os.path.join(HERE, "model_v8.npz")),
    }
    results = {"note": "totals DP, decline 0.6, temperature 1.12, "
                       "mandatory review; expanded93 development-set "
                       "in part, selection by synthetic plus "
                       "per-source macro only; unseen31 report only, "
                       "never selection or tuning; headline harness "
                       "sign, corrected sign alongside",
               "subsets": {}}
    for sname, srows in subsets.items():
        results["subsets"][sname] = {"n": len(srows), "models": {}}
        for mname in args.models.split(","):
            model = harness.StripModel(*model_defs[mname])
            for corner in ("manual", "auto"):
                cmap = auto if corner == "auto" else None
                recs = collect(srows, model, cmap, harness.sign_for_row)
                m = stats(recs)
                macro, per_src = macro_per_source(recs)
                m.update(macro)
                m["by_source"] = per_src
                m["ow"] = stats([r for r in recs
                                 if r["source_id"] == "Ow_-WNcpLKo"])
                m["danish"] = stats([r for r in recs
                                     if r["source_id"] == "n4vUXc_UE6k"])
                m["red_black"] = stats(
                    [r for r in recs if r["pos_color"] == "red"
                     and r["neg_color"] == "black"])
                recs_c = collect(srows, model, cmap, corrected_sign)
                m["corrected_sign"] = stats(recs_c)
                results["subsets"][sname]["models"][
                    f"{mname}_{corner}"] = m
                print(sname, mname, corner,
                      f"exact {m['exact_count']}/{m['n']}",
                      f"pp {100*m['per_point']:.1f}%",
                      f"corr {m['mean_corrections']:.2f}",
                      f"decline {100*m['decline_rate']:.0f}%",
                      f"conf-wrong {m['confident_wrong']}",
                      f"empty {100*m['empty_accuracy']:.1f}%",
                      f"occ {100*m['occupied_accuracy']:.1f}%",
                      f"bar-nz {m['bar_nonzero_correct']}/"
                      f"{m['bar_nonzero_n']}",
                      f"bar-fp {m['bar_empty_to_occupied']}",
                      f"macro-pp {100*m['macro_per_point']:.1f}%",
                      f"ow-pp {100*m['ow']['per_point']:.1f}%"
                      if m["ow"]["n"] else "ow-pp n/a",
                      f"danish-pp {100*m['danish']['per_point']:.1f}%"
                      if m["danish"]["n"] else "danish-pp n/a",
                      flush=True)
                if (args.per_frame_model == mname and sname == "all124"):
                    path = os.path.join(
                        HERE, f"per-frame-v8-{corner}-124.jsonl")
                    with open(path, "w") as f:
                        for r in recs:
                            d = {
                                "source_id": r["source_id"],
                                "frame": r["frame"], "decode": "dp",
                                "pred": [int(v) for v in r["pred"]],
                                "truth": [int(v) for v in r["truth"]],
                                "chosen_prob": [round(float(v), 4)
                                                for v in r["chosen"]],
                                "wrong_strips26": [
                                    int(i) for i in range(26)
                                    if r["pred"][i] != r["truth"][i]],
                                "probs_label": [
                                    [round(float(v), 6) for v in row]
                                    for row in r["probs"]],
                            }
                            f.write(json.dumps(d) + "\n")
                    print("wrote", path, flush=True)
    with open(args.out, "w") as f:
        json.dump(results, f, indent=1)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
