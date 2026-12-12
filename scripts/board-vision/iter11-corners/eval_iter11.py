#!/usr/bin/env python3
"""Iter11 evaluation: current auto corners plus catastrophic
gate on the enlarged tilted/handheld set, downstream with
frozen v10 plus bar DP, manual corners as reference.

New frames were labeled before any detector run. Split by
source was declared at label time in
build_corner_labels_iter11.py: dev sources may be used to
explore changes, heldout sources are validation only. The
iter10 corner set (n=14) is development-set. No thresholds
are tuned in this script; gate and rect-quad threshold are
frozen from iter10 and iter7.

Corner error is mean per-corner Euclidean distance, minimized
over the 4 perimeter rotations of the manual quad so diagonal
boards are not penalized for start-corner choice. Exact is
all 24 points plus both bar, decline min chosen prob below
0.6, confident wrong is not declined and not exact.
Frames local only, never committed. No em dashes.
"""
import importlib.util
import json
import os
import sys
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, os.path.join(ROOT, "iter9-corners"))
sys.path.insert(0, os.path.join(ROOT, "iter10-corners"))
sys.path.insert(0, os.path.join(ROOT, "iter3-eval"))
import eval_real as E  # noqa: E402
from detect_reranker import detect_reranker  # noqa: E402
from refine import refine_quad as refine9  # noqa: E402
from quad_refine import (refine_quad_constrained, rect_approx,
                         nonrectangularity)  # noqa: E402
from gate import gate_features, gate_decide, gate_tier, GATE  # noqa: E402


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.path.insert(0, os.path.dirname(path))
    spec.loader.exec_module(mod)
    return mod


bar = load("bar_dp", os.path.join(ROOT, "iter10-bar", "bar_dp.py"))
GATE_THRESHOLD = 0.009


def corner_err(corners, ref):
    c = np.array(corners, float)
    r = np.array(ref, float)
    return float(min(
        np.sqrt(((c - np.roll(r, k, axis=0)) ** 2).sum(1)).mean()
        for k in range(4)))


def agg_corners(errs):
    e = np.array(errs, float)
    if len(e) == 0:
        return dict(n=0)
    return dict(n=int(len(e)), mean_px=round(float(e.mean()), 1),
                median_px=round(float(np.median(e)), 1),
                p90_px=round(float(np.percentile(e, 90)), 1),
                max_px=round(float(e.max()), 1),
                within_25px=int((e < 25).sum()),
                within_50px=int((e < 50).sum()),
                catastrophic_gt100=int((e > 100).sum()))


def agg_downstream(recs):
    n = len(recs)
    if n == 0:
        return dict(frames=0)
    exact = sum(1 for r in recs if r["pred"][:26] == r["truth"][:26])
    pp = sum(1 for r in recs for i in range(24)
             if r["pred"][i] == r["truth"][i]) / (24 * n)
    corr = sum(sum(1 for i in range(26)
                   if r["pred"][i] != r["truth"][i])
               for r in recs) / n
    decline = sum(1 for r in recs if min(r["chosen_prob"][:26]) < 0.6)
    cw = sum(1 for r in recs if min(r["chosen_prob"][:26]) >= 0.6
             and r["pred"][:26] != r["truth"][:26])
    return dict(frames=n, exact=f"{exact}/{n}",
                per_point=round(pp, 4),
                mean_corrections=round(corr, 2),
                decline=f"{decline}/{n}", confident_wrong=cw)


def main():
    model = E.StripModel(
        os.path.join(ROOT, "iter10-train", "sim-prototype-v10",
                     "inference_v10.py"),
        os.path.join(ROOT, "iter10-train", "model_v10.npz"))

    def predict(row, path, corners):
        arr = E.warp_frame(path, corners)
        sign = 1 if row.get("positive_is_lighter", True) else -1
        probs = E.probs_to_label_space(
            model.predict_probs(arr), sign)
        counts, chosen = bar.decode_totals_dp_bar(
            probs, bar.CANDIDATE_CONFIG)
        return ([int(v) for v in counts],
                [round(float(x), 4) for x in chosen])

    new_rows = [json.loads(l) for l in open(
        os.path.join(HERE, "corner-labels-iter11.jsonl"))]
    new_rows = [r for r in new_rows
                if r["corner_status"] != "corner_quarantined"]
    old_rows = [json.loads(l) for l in open(os.path.join(
        ROOT, "iter10-corners", "corner-labels-iter10.jsonl"))]
    old_rows = [r for r in old_rows
                if r["corner_status"] != "corner_quarantined"]
    for r in old_rows:
        r["split"] = "dev_iter10"
        r["set"] = "iter10"
    labels = [json.loads(l) for l in open(os.path.expanduser(
        "~/workspace/goals/backgammon-mastermind-board-scanner/"
        "hidden_files/real-eval-labels.jsonl"))]
    labeled = {(r["source_id"], os.path.basename(r["frame_path"])): r
               for r in labels if r.get("status") == "labeled"}
    proposed = [json.loads(l) for l in open(os.path.join(
        HERE, "labels-additions-proposed-iter11.jsonl"))]
    for r in proposed:
        if r.get("status") == "labeled":
            labeled[(r["source_id"],
                     os.path.basename(r["frame_path"]))] = r

    records = []
    for r in old_rows + new_rows:
        path, manual = r["frame_path"], r["board_corners_px"]
        t0 = time.time()
        pick, info, _ = detect_reranker(path, return_candidates=True)
        refined9, _ = refine9(path, pick)
        quad10, qinfo = refine_quad_constrained(path, pick)
        oracle_rect = rect_approx(manual)
        nonrect_quad = nonrectangularity(quad10)
        gate_choice = ("quad" if nonrect_quad > GATE_THRESHOLD
                       else "rect")
        gate_corners = quad10 if gate_choice == "quad" \
            else rect_approx(quad10)
        feats = gate_features(info["candidates"], qinfo, nonrect_quad)
        accept, reasons = gate_decide(feats)
        methods = dict(manual=manual, manual_rect=oracle_rect,
                       reranker=pick, reranker_refined9=refined9,
                       quad_constrained=quad10,
                       rect_quad_gate=gate_corners)
        row = labeled.get((r["source_id"], r["frame"]))
        for method, corners in methods.items():
            rec = dict(source_id=r["source_id"], frame=r["frame"],
                       set=r["set"], split=r["split"],
                       mode=r["mode"], method=method,
                       corners=[[round(float(x), 1),
                                 round(float(y), 1)]
                                for x, y in corners],
                       corner_err_px=round(
                           corner_err(corners, manual), 1),
                       nonrect_manual=round(
                           nonrectangularity(manual), 4),
                       gate_accept=accept, gate_reasons=reasons,
                       gate_tier=gate_tier(feats),
                       gate_feats=feats,
                       rect_quad_gate_choice=gate_choice)
            if row is not None and method in (
                    "manual", "manual_rect", "reranker",
                    "reranker_refined9", "quad_constrained",
                    "rect_quad_gate"):
                # Downstream warp needs canonical orientation;
                # position-labeled frames are all side-on or
                # portrait with canonical manual order, and auto
                # corners come in canonical order.
                rec["truth"] = [int(v) for v in E.label_strips(row)]
                pred, chosen = predict(row, path, corners)
                rec["pred"] = pred
                rec["chosen_prob"] = chosen
            records.append(rec)
        print(r["set"], r["split"], r["source_id"], r["frame"],
              {m: round(corner_err(c, manual))
               for m, c in methods.items()},
              "tier", gate_tier(feats), reasons,
              f"{time.time()-t0:.0f}s", flush=True)

    subsets = dict(
        all_enlarged=records,
        iter10_dev=[r for r in records if r["set"] == "iter10"],
        iter11_new=[r for r in records if r["set"] == "iter11_new"],
        iter11_dev=[r for r in records if r["split"] == "dev"],
        iter11_heldout=[r for r in records
                        if r["split"] == "heldout"],
        portrait=[r for r in records
                  if r["mode"] == "portrait_endon"],
        landscape=[r for r in records
                   if r["mode"] != "portrait_endon"],
        endon=[r for r in records if "endon" in r["mode"]],
        diagonal=[r for r in records if "diagonal" in r["mode"]],
        sideon=[r for r in records if "sideon" in r["mode"]])
    summary = dict(corner_set={}, downstream_v10_bardp={},
                   rejection_gate={})
    for sname, sel in subsets.items():
        summary["corner_set"][sname] = {}
        for method in sorted({r["method"] for r in sel}):
            recs = [r for r in sel if r["method"] == method]
            summary["corner_set"][sname][method] = agg_corners(
                [r["corner_err_px"] for r in recs])
        summary["downstream_v10_bardp"][sname] = {}
        for method in sorted({r["method"] for r in sel}):
            recs = [r for r in sel
                    if r["method"] == method and "truth" in r]
            if recs:
                summary["downstream_v10_bardp"][sname][method] = \
                    agg_downstream(recs)
        recs = [r for r in sel if r["method"] == "reranker"]
        tiers = {}
        for tier in ("accept", "warn", "decline"):
            t = [r for r in recs if r["gate_tier"] == tier]
            tiers[tier] = dict(
                n=len(t),
                errs_px=[r["corner_err_px"] for r in t],
                catastrophic_gt100=sum(
                    1 for r in t if r["corner_err_px"] > 100),
                good_lt50=sum(1 for r in t
                              if r["corner_err_px"] < 50))
        summary["rejection_gate"][sname] = dict(
            n=len(recs), tiers=tiers,
            catastrophic_gt100_total=sum(
                1 for r in recs if r["corner_err_px"] > 100),
            catastrophic_declined=sum(
                1 for r in recs if r["corner_err_px"] > 100
                and r["gate_tier"] == "decline"),
            catastrophic_warned=sum(
                1 for r in recs if r["corner_err_px"] > 100
                and r["gate_tier"] == "warn"),
            catastrophic_accepted=sum(
                1 for r in recs if r["corner_err_px"] > 100
                and r["gate_tier"] == "accept"))
    out = dict(
        definition="exact all 24 points plus both bar; frozen v10 "
                   "plus bar DP candidate; decline min chosen prob "
                   "below 0.6; rect-quad gate threshold 0.009 "
                   "frozen iter7; catastrophic gate thresholds "
                   "frozen iter10 sim selection; new frames labeled "
                   "before detector run, split by source declared "
                   "at label time; iter10 set is development-set; "
                   "corner error rotation-invariant mean px; "
                   "manual corners approx 15 to 40 px",
        gate_thresholds=GATE, summary=summary)
    json.dump(out, open(os.path.join(HERE, "metrics-iter11.json"),
                        "w"), indent=1)
    with open(os.path.join(HERE, "per-frame-iter11.jsonl"), "w") as f:
        for r in records:
            f.write(json.dumps(r) + "\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
