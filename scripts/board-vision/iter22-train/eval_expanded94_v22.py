#!/usr/bin/env python3
"""Evaluate v22 candidates on expanded94 ONLY (iteration 22 train).

Selection protocol: held-out synthetic (in train_v18.py) plus
expanded94 per-source macro and leave-one-source-out macro range.
Expanded94 is partly development-set, flagged everywhere.
Honest, pristine, and all221 cells are not spent:
pristine32, pristine38, new sources, and all221 are never
evaluated, tuned on, or used for selection in
this worker; rows outside the expanded94 source set are filtered
out unread beyond source_id. Sign follows positive_is_lighter.
Single-observation bar DP (bar_pair_gamma 2.0), decline 0.6,
temperature 1.12, bar margin tau 0.55 retained as a decline gate
only (predictions unchanged, decline already 100 percent on this
set for v14, development-set), exact means all 24 points plus both bar counts.
Mandatory review retained. Frames local only. No em dashes.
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


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    spec.loader.exec_module(mod)
    return mod


harness = load("eval_real", os.path.join(ROOT, "iter3-eval", "eval_real.py"))
bar = load("bar_dp", os.path.join(HERE, "bar_dp.py"))


def key(row):
    return row["source_id"] + "|" + os.path.basename(row["frame_path"])


def collect(rows, model, corners_map):
    recs = []
    for row in rows:
        corners = corners_map[key(row)]
        arr = harness.warp_frame(row["frame_path"], corners)
        sign = 1 if row.get("positive_is_lighter", True) else -1
        probs = harness.probs_to_label_space(model.predict_probs(arr), sign)
        dp, chosen = bar.decode_totals_dp_bar(probs, bar.CANDIDATE_CONFIG)
        raw, _ = harness.decode_raw(probs)
        recs.append(dict(source_id=row["source_id"],
                         frame=os.path.basename(row["frame_path"]),
                         pos_color=row["positive_color"],
                         neg_color=row["negative_color"],
                         truth=harness.label_strips(row), pred=dp,
                         raw=raw, chosen=chosen))
    return recs


def slice_acc(pred, truth, mask):
    n = int(mask.sum())
    if n == 0:
        return {"n": 0, "accuracy": None}
    return {"n": n, "accuracy": float((pred[mask] == truth[mask]).mean()),
            "to_empty": int((mask & (pred == 0) & (truth != 0)).sum()),
            "sign_flip": int((mask & (pred != 0) & (truth != 0)
                              & ((pred > 0) != (truth > 0))).sum()),
            "wrong_height_same_sign": int((mask & (pred != 0) & (truth != 0)
                              & ((pred > 0) == (truth > 0))
                              & (pred != truth)).sum())}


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
    p24, t24 = pred[:, :24], truth[:, :24]
    heights = {}
    for h in (0, 1, 2, 3, 4):
        heights[str(h)] = slice_acc(p24, t24, np.abs(t24) == h)
    heights["5+"] = slice_acc(p24, t24, np.abs(t24) >= 5)
    heights["1-2"] = slice_acc(p24, t24, (np.abs(t24) >= 1) & (np.abs(t24) <= 2))
    heights["4+"] = slice_acc(p24, t24, np.abs(t24) >= 4)
    colors = {
        "positive_occupied": slice_acc(p24, t24, t24 > 0),
        "negative_occupied": slice_acc(p24, t24, t24 < 0),
    }
    by_color = {}
    for i, r in enumerate(recs):
        for cname, mask_row in ((r["pos_color"], t24[i] > 0),
                                (r["neg_color"], t24[i] < 0)):
            d = by_color.setdefault(cname, [0, 0])
            d[0] += int((p24[i][mask_row] == t24[i][mask_row]).sum())
            d[1] += int(mask_row.sum())
    colors["by_label_color_occupied"] = {
        k: {"n": n, "accuracy": (c / n if n else None)}
        for k, (c, n) in sorted(by_color.items())}
    # Color-pair occupied slices (pos/neg label colors per frame).
    pair_idx = {}
    for i, r in enumerate(recs):
        pair_idx.setdefault(r["pos_color"] + "/" + r["neg_color"], []).append(i)
    colors["by_color_pair_occupied"] = {}
    for pair, idxs in sorted(pair_idx.items()):
        pp, tt = p24[idxs], t24[idxs]
        m = tt != 0
        d = slice_acc(pp, tt, m)
        d["frames"] = len(idxs)
        d["sources"] = sorted({recs[i]["source_id"] for i in idxs})
        d["positive"] = slice_acc(pp, tt, tt > 0)
        d["negative"] = slice_acc(pp, tt, tt < 0)
        d["empty"] = slice_acc(pp, tt, tt == 0)
        colors["by_color_pair_occupied"][pair] = d
    return {
        "n": len(recs),
        "sources": len({r["source_id"] for r in recs}),
        "exact_count": int(exact.sum()),
        "exact": f"{int(exact.sum())}/{len(recs)}",
        "per_point": float((p24 == t24).mean()),
        "per_point_raw": float((raw[:, :24] == t24).mean()),
        "mean_corrections": float((pred[:, :26] != truth[:, :26]).sum(1).mean()),
        "decline_rate": float(decline.mean()),
        "confident_wrong": int(((~decline) & ~exact).sum()),
        "empty_accuracy": float((p24[~occ] == 0).mean()),
        "empty_to_occupied": int(((~occ) & (p24 != 0)).sum()),
        "empty_n": int((~occ).sum()),
        "occupied_accuracy": float((p24[occ] == t24[occ]).mean()),
        "occupied_raw_accuracy": float((raw[:, :24][occ] == t24[occ]).mean()),
        "occupied_to_empty": int((occ & (p24 == 0)).sum()),
        "occupied_n": int(occ.sum()),
        "sign_flips": int((occ & (p24 != 0)
                           & ((p24 > 0) != (t24 > 0))).sum()),
        "wrong_height_same_sign": int((occ & (p24 != 0)
                                       & ((p24 > 0) == (t24 > 0))
                                       & (p24 != t24)).sum()),
        "heights": heights,
        "colors": colors,
        "bar_accuracy": float((pred[:, 24:26] == truth[:, 24:26]).mean()),
        "bar_nonzero_n": int(nz.sum()),
        "bar_nonzero_correct": int((nz & (pred[:, 24:26] == truth[:, 24:26])).sum()),
        "bar_nonzero": f"{int((nz & (pred[:, 24:26] == truth[:, 24:26])).sum())}/{int(nz.sum())}",
        "bar_empty_to_occupied": int(((~nz) & (pred[:, 24:26] != 0)).sum()),
    }


def macro_and_loso(recs):
    by = collections.defaultdict(list)
    for r in recs:
        by[r["source_id"]].append(r)
    per = {s: stats(v) for s, v in sorted(by.items())}
    loso = [float(np.mean([v["per_point"] for k, v in per.items() if k != s]))
            for s in per]
    loso_occ = [float(np.mean([v["occupied_accuracy"]
                               for k, v in per.items() if k != s])) for s in per]
    return {
        "macro_per_point": float(np.mean([v["per_point"] for v in per.values()])),
        "macro_exact_rate": float(np.mean(
            [v["exact_count"] / v["n"] for v in per.values()])),
        "macro_corrections": float(np.mean(
            [v["mean_corrections"] for v in per.values()])),
        "macro_empty_accuracy": float(np.mean(
            [v["empty_accuracy"] for v in per.values()])),
        "macro_occupied_accuracy": float(np.mean(
            [v["occupied_accuracy"] for v in per.values()])),
        "loso_macro_pp_min": float(min(loso)),
        "loso_macro_pp_max": float(max(loso)),
        "loso_macro_occ_min": float(min(loso_occ)),
        "loso_macro_occ_max": float(max(loso_occ)),
        "by_source": {s: {k: v[k] for k in
                          ("n", "exact", "per_point", "mean_corrections",
                           "empty_accuracy", "occupied_accuracy",
                           "occupied_to_empty", "sign_flips",
                           "wrong_height_same_sign", "empty_to_occupied",
                           "bar_nonzero", "bar_empty_to_occupied")}
                      for s, v in per.items()},
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", required=True,
                    help="comma list name=path; path v14 resolves to iter14 candidate")
    ap.add_argument("--out", default=os.path.join(HERE, "metrics-v22-expanded94.json"))
    args = ap.parse_args()
    rows = [r for r in harness.load_labels(LABELS)
            if r["source_id"] in EXPANDED_SOURCES]
    assert len(rows) == 94, len(rows)
    auto = {}
    for name in ("iter6-combined/auto-corners-108.json",
                 "iter7-data/auto-corners-pristine-iter7.json"):
        auto.update(json.load(open(os.path.join(ROOT, name))))
    refit_raw = json.load(open(os.path.join(
        ROOT, "iter8-corners", "corners-refit-iter8.json")))
    refit = {k: v["board_corners_px_refit_iter8"]
             for k, v in refit_raw.items()
             if isinstance(v, dict) and "board_corners_px_refit_iter8" in v}
    manual = {key(r): refit.get(key(r), r["board_corners_px"]) for r in rows}
    missing = [r for r in rows if key(r) not in auto]
    if missing:  # wikimedia frame, same detector fallback as v9
        detector = load("corner_detect_v4", os.path.join(
            ROOT, "iter4-corners", "corner_detect_v4.py"))
        for r in missing:
            corners, score, info = detector.detect_corners(
                r["frame_path"], return_info=True)
            auto[key(r)] = [list(c) for c in corners]
            print("detected auto corners for", key(r), flush=True)
    inf = os.path.join(HERE, "sim-prototype-v22", "inference_v22.py")
    results = {
        "note": "expanded94 ONLY, development-set; selection on "
                "held-out synthetic plus expanded94 macro/LOSO; "
                "pristine32/pristine38/new/all221 never evaluated or "
                "used for selection by this worker; single-observation bar DP "
                "gamma 2.0, decline 0.6, temperature 1.12, mandatory review",
        "subsets": {"expanded94": {"n": 94, "models": {}}}}
    for spec in args.models.split(","):
        mname, mpath = spec.split("=", 1)
        if mpath == "v14":
            mpath = os.path.join(ROOT, "iter14-train",
                                 "model_v14_candidateG36e1a10.npz")
        model = harness.StripModel(inf, mpath)
        for corner, cmap in (("manual", manual), ("auto", auto)):
            recs = collect(rows, model, cmap)
            m = stats(recs)
            m.update(macro_and_loso(recs))
            results["subsets"]["expanded94"]["models"][f"{mname}_{corner}"] = m
            pf = os.path.join(HERE, f"per-frame-{mname}-{corner}-expanded94.jsonl")
            with open(pf, "w") as fh:
                for r in recs:
                    fh.write(json.dumps(dict(
                        source_id=r["source_id"], frame=r["frame"],
                        pred=[int(v) for v in r["pred"]],
                        truth=[int(v) for v in r["truth"]])) + "\n")
            h = m["heights"]
            print(mname, corner, f"exact {m['exact']}",
                  f"pp {100*m['per_point']:.1f}%",
                  f"corr {m['mean_corrections']:.2f}",
                  f"decline {100*m['decline_rate']:.0f}%",
                  f"conf-wrong {m['confident_wrong']}",
                  f"empty {100*m['empty_accuracy']:.1f}%",
                  f"occ {100*m['occupied_accuracy']:.1f}%",
                  f"h1 {100*h['1']['accuracy']:.1f}%",
                  f"h2 {100*h['2']['accuracy']:.1f}%",
                  f"h5+ {100*h['5+']['accuracy']:.1f}%",
                  f"pos {100*m['colors']['positive_occupied']['accuracy']:.1f}%",
                  f"neg {100*m['colors']['negative_occupied']['accuracy']:.1f}%",
                  f"bar-nz {m['bar_nonzero']} bar-fp {m['bar_empty_to_occupied']}",
                  f"macro-pp {100*m['macro_per_point']:.1f}%",
                  f"macro-occ {100*m['macro_occupied_accuracy']:.1f}%",
                  f"loso-pp {100*m['loso_macro_pp_min']:.1f}-{100*m['loso_macro_pp_max']:.1f}",
                  flush=True)
    with open(args.out, "w") as f:
        json.dump(results, f, indent=1)
    print("wrote", args.out)


if __name__ == "__main__":
    main()
