#!/usr/bin/env python3
"""Evaluate v9 candidates (iteration 9).

Selection mode (--select-only) reads expanded94 only, partly
development-set, and reports per-source macro (equal source
weight) plus leave-one-source-out macro range. Final mode
evaluates one chosen candidate against v8 on expanded94 manual
and auto, unseen31, additions18, and all143. Unseen31 and
additions18 are never used for training, tuning, or selection in
iteration 9; they are reported once for the chosen candidate as
honest held-out cells (additions18 was first evaluated in
iteration 8 in aggregate, so it is not pristine). Sign follows
the positive_is_lighter label field. Totals DP, decline 0.6,
temperature 1.12, exact means all 24 points plus both bar
counts. Mandatory review retained. Frames local only, never
committed. No em dashes.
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
EXPANDED_SOURCES = {
    "PPu38oxZNaE", "cKO7bBCb7II", "rACn3XKLOMM", "6KkgZf582ro",
    "a-NjHUOIo8w", "41aNoSehfZw", "Ow_-WNcpLKo", "d6rmNTK5zH8",
    "b8Ncyz-tht0", "DZvi938AG-k", "7KmvYPa0kus", "spW1KHxS2lU",
    "5iOq4qCi-mM", "wikimedia-commons"}
PRISTINE15_SOURCES = {"n4vUXc_UE6k", "QpmQhMLfMMA", "GmqfY2a1qjU",
                      "bPJNa7LZCIc"}
NEW16_SOURCES = {"Fk3RNL2RxSg", "xzKW7xLlExE", "VQWSsSpcGhs",
                 "zndiQmd15B8"}
UNSEEN_SOURCES = PRISTINE15_SOURCES | NEW16_SOURCES
KNOWN_SOURCES = EXPANDED_SOURCES | UNSEEN_SOURCES


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    spec.loader.exec_module(mod)
    return mod


harness = load("eval_real", os.path.join(ROOT, "iter3-eval", "eval_real.py"))


def key(row):
    return row["source_id"] + "|" + os.path.basename(row["frame_path"])


def collect(rows, model, corners_map):
    recs = []
    for row in rows:
        corners = corners_map[key(row)]
        arr = harness.warp_frame(row["frame_path"], corners)
        sign = 1 if row.get("positive_is_lighter", True) else -1
        probs = harness.probs_to_label_space(model.predict_probs(arr), sign)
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
    decline = chosen[:, :26].min(1) < 0.6
    return {
        "n": len(recs),
        "sources": len({r["source_id"] for r in recs}),
        "exact_count": int(exact.sum()),
        "exact": f"{int(exact.sum())}/{len(recs)}",
        "per_point": float((pred[:, :24] == truth[:, :24]).mean()),
        "mean_corrections": float(
            (pred[:, :26] != truth[:, :26]).sum(1).mean()),
        "decline_rate": float(decline.mean()),
        "confident_wrong": int(((~decline) & ~exact).sum()),
        "confident_wrong_strict": int(
            (((chosen[:, :26].mean(1) >= 0.90)
              & (chosen[:, :26].min(1) >= 0.75)) & ~exact).sum()),
        "empty_accuracy": float((pred[:, :24][~occ] == 0).mean()),
        "empty_to_occupied": int(((~occ) & (pred[:, :24] != 0)).sum()),
        "empty_n": int((~occ).sum()),
        "occupied_accuracy": float(
            (pred[:, :24][occ] == truth[:, :24][occ]).mean()),
        "occupied_to_empty": int((occ & (pred[:, :24] == 0)).sum()),
        "occupied_n": int(occ.sum()),
        "sign_flips": int((occ & (pred[:, :24] != 0)
                           & ((pred[:, :24] > 0)
                              != (truth[:, :24] > 0))).sum()),
        "bar_accuracy": float((pred[:, 24:26] == truth[:, 24:26]).mean()),
        "bar_nonzero_n": int(nz.sum()),
        "bar_nonzero_correct": int(
            (nz & (pred[:, 24:26] == truth[:, 24:26])).sum()),
        "bar_nonzero": f"{int((nz & (pred[:, 24:26] == truth[:, 24:26])).sum())}/{int(nz.sum())}",
        "bar_nonzero_to_empty": int((nz & (pred[:, 24:26] == 0)).sum()),
        "bar_empty_to_occupied": int(
            ((~nz) & (pred[:, 24:26] != 0)).sum()),
        "bar_raw_nonzero_correct": int(
            (nz & (raw[:, 24:26] == truth[:, 24:26])).sum()),
    }


def macro_and_loso(recs):
    by = collections.defaultdict(list)
    for r in recs:
        by[r["source_id"]].append(r)
    per = {s: stats(v) for s, v in sorted(by.items())}
    macro_pp = float(np.mean([v["per_point"] for v in per.values()]))
    loso = []
    for s in per:
        rest = [v["per_point"] for k, v in per.items() if k != s]
        loso.append(float(np.mean(rest)))
    return {
        "macro_per_point": macro_pp,
        "macro_exact_rate": float(np.mean(
            [v["exact_count"] / v["n"] for v in per.values()])),
        "macro_corrections": float(np.mean(
            [v["mean_corrections"] for v in per.values()])),
        "macro_empty_accuracy": float(np.mean(
            [v["empty_accuracy"] for v in per.values()])),
        "macro_occupied_accuracy": float(np.mean(
            [v["occupied_accuracy"] for v in per.values()])),
        "loso_macro_pp_min": float(min(loso)) if loso else None,
        "loso_macro_pp_max": float(max(loso)) if loso else None,
        "by_source": per,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", default="v8,Ae1,Ae1a50,Ae2,Ae2a50,"
                                        "Be1,Be1a50,Be2,Be2a50")
    ap.add_argument("--select-only", action="store_true",
                    help="expanded94 only, for candidate selection")
    ap.add_argument("--out", default=os.path.join(
        HERE, "metrics-v9-selection.json"))
    ap.add_argument("--per-frame-model", default="",
                    help="write per-frame jsonl for this model, all143")
    args = ap.parse_args()
    rows = harness.load_labels(LABELS)
    assert len(rows) == 143, len(rows)
    subsets = {
        "expanded94": [r for r in rows
                       if r["source_id"] in EXPANDED_SOURCES],
        "unseen31": [r for r in rows if r["source_id"] in UNSEEN_SOURCES],
        "additions18": [r for r in rows
                        if r["source_id"] not in KNOWN_SOURCES],
        "all143": rows,
    }
    assert [len(subsets[k]) for k in
            ("expanded94", "unseen31", "additions18", "all143")] == \
        [94, 31, 18, 143]
    if args.select_only:
        subsets = {"expanded94": subsets["expanded94"]}
        rows = subsets["expanded94"]
    auto = {}
    for name in ("iter6-combined/auto-corners-108.json",
                 "iter7-data/auto-corners-pristine-iter7.json"):
        auto.update(json.load(open(os.path.join(ROOT, name))))
    refit_raw = json.load(open(os.path.join(
        ROOT, "iter8-corners", "corners-refit-iter8.json")))
    refit = {k: v["board_corners_px_refit_iter8"]
             for k, v in refit_raw.items()
             if isinstance(v, dict) and "board_corners_px_refit_iter8" in v}
    manual = {key(r): refit.get(key(r), r["board_corners_px"])
              for r in rows}
    missing = [r for r in rows if key(r) not in auto]
    detected = []
    if missing:
        detector = load("corner_detect_v4", os.path.join(
            ROOT, "iter4-corners", "corner_detect_v4.py"))
        for r in missing:
            corners, score, info = detector.detect_corners(
                r["frame_path"], return_info=True)
            auto[key(r)] = [list(c) for c in corners]
            detected.append(key(r))
            print("detected auto corners for", key(r), flush=True)
    inf9 = os.path.join(HERE, "sim-prototype-v9", "inference_v9.py")
    inf8 = os.path.join(ROOT, "iter8-train", "sim-prototype-v8",
                        "inference_v8.py")
    model_defs = {"v8": (inf8, os.path.join(ROOT, "iter8-train",
                                            "model_v8.npz"))}
    for snap in ("Ae1", "Ae1a50", "Ae2", "Ae2a50",
                 "Be1", "Be1a50", "Be2", "Be2a50"):
        model_defs[snap] = (inf9, os.path.join(
            HERE, "sim-prototype-v9", f"model_v9_candidate{snap}.npz"))
    model_defs["v9"] = (inf9, os.path.join(HERE, "model_v9.npz"))
    results = {
        "note": "totals DP, decline 0.6, temperature 1.12, mandatory "
                "review, sign by positive_is_lighter; expanded94 "
                "partly development-set; selection on held-out "
                "synthetic plus expanded94 macro and LOSO only; "
                "unseen31 and additions18 honest held-out report "
                "only, never training, tuning, or selection in "
                "iteration 9 (additions18 first evaluated in "
                "iteration 8 aggregate, not pristine)",
        "detected_missing_auto": detected,
        "subsets": {}}
    for sname, srows in subsets.items():
        results["subsets"][sname] = {"n": len(srows), "models": {}}
        for mname in args.models.split(","):
            model = harness.StripModel(*model_defs[mname])
            for corner, cmap in (("manual", manual), ("auto", auto)):
                recs = collect(srows, model, cmap)
                m = stats(recs)
                m.update(macro_and_loso(recs))
                m["ow"] = stats([r for r in recs
                                 if r["source_id"] == "Ow_-WNcpLKo"])
                results["subsets"][sname]["models"][
                    f"{mname}_{corner}"] = m
                print(sname, mname, corner,
                      f"exact {m['exact']}",
                      f"pp {100*m['per_point']:.1f}%",
                      f"corr {m['mean_corrections']:.2f}",
                      f"decline {100*m['decline_rate']:.0f}%",
                      f"conf-wrong {m['confident_wrong']}",
                      f"empty {100*m['empty_accuracy']:.1f}%",
                      f"occ {100*m['occupied_accuracy']:.1f}%",
                      f"bar-nz {m['bar_nonzero']}",
                      f"bar-fp {m['bar_empty_to_occupied']}",
                      f"macro-pp {100*m['macro_per_point']:.1f}%",
                      f"macro-occ {100*m['macro_occupied_accuracy']:.1f}%",
                      f"ow-pp {100*m['ow']['per_point']:.1f}%"
                      if m["ow"]["n"] else "ow-pp n/a",
                      f"ow-empty {100*m['ow']['empty_accuracy']:.1f}%"
                      if m["ow"]["n"] else "",
                      flush=True)
                if args.per_frame_model == mname and sname == "all143":
                    path = os.path.join(
                        HERE, f"per-frame-v9-{corner}-143.jsonl")
                    with open(path, "w") as f:
                        for r in recs:
                            f.write(json.dumps({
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
                            }) + "\n")
                    print("wrote", path, flush=True)
    with open(args.out, "w") as f:
        json.dump(results, f, indent=1)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
