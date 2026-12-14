#!/usr/bin/env python3
"""Iter10 real evaluation.

1. Corner set n=14 (iter9 n=10 plus 4 new landscape tilted
   corner-only frames): reranker, iter9 refinement, iter10 quad
   refinement, oracle-rect quad refinement, rejection gate.
2. Downstream on tilted position-labeled n=3 with frozen v8
   (iter9 comparability) and v9 (current candidate): manual,
   manual rect approx, reranker, iter9 refined, quad, and
   rect-versus-quad gate choice at threshold 0.009 fixed from
   iter7 synthetic LOSO, not tuned here.
3. Rect-versus-quad gate honesty check on all 157 labeled
   frames: manual corner nonrectangularity distribution.
   Manual corners outside the tilted three are exact rectangles
   by refit convention, so this cannot validate the gate beyond
   n=3; warped-real validation is in warped_gate_eval.py.

Exact is all 24 points plus both bar, totals DP, decline min
chosen prob below 0.6, confident wrong is not declined and not
exact. Frames local only, never committed. No em dashes.
"""
import json
import os
import sys
import time

os.environ.setdefault("OPENBLAS_NUM_THREADS", "2")
os.environ.setdefault("OMP_NUM_THREADS", "2")
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "iter9-corners"))
sys.path.insert(0, os.path.join(ROOT, "iter3-eval"))
import eval_real as E  # noqa: E402
from detect_reranker import detect_reranker  # noqa: E402
from refine import refine_quad as refine9  # noqa: E402
from quad_refine import (refine_quad10, refine_quad_constrained,  # noqa: E402
                         refine_quad_sidelines, rect_approx,
                         nonrectangularity)
from gate import gate_features, gate_decide, gate_tier, GATE  # noqa: E402
from quad_downstream import refine_quad_downstream  # noqa: E402

GATE_THRESHOLD = 0.009


def corner_err(corners, ref):
    return float(np.sqrt(((np.array(corners, float)
                           - np.array(ref, float)) ** 2).sum(1)).mean())


def agg_corners(errs):
    e = np.array(errs, float)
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
    models = {
        "v8": E.StripModel(
            os.path.join(ROOT, "iter8-train", "sim-prototype-v8",
                         "inference_v8.py"),
            os.path.join(ROOT, "iter8-train", "model_v8.npz")),
        "v9": E.StripModel(
            os.path.join(ROOT, "iter9-train", "sim-prototype-v9",
                         "inference_v9.py"),
            os.path.join(ROOT, "iter9-train", "model_v9.npz")),
    }

    def predict(model, row, path, corners):
        arr = E.warp_frame(path, corners)
        probs = E.probs_to_label_space(model.predict_probs(arr),
                                       E.sign_for_row(row))
        counts, chosen = E.decode_totals_dp(probs)
        return counts.tolist(), [round(float(x), 4) for x in chosen]

    corner_rows = [json.loads(l) for l in open(
        os.path.join(HERE, "corner-labels-iter10.jsonl"))]
    corner_rows = [r for r in corner_rows
                   if r["corner_status"] != "corner_quarantined"]
    labels = [json.loads(l) for l in open(os.path.expanduser(
        "~/workspace/goals/backgammon-mastermind-board-scanner/"
        "hidden_files/real-eval-labels.jsonl"))]
    labeled = {(r["source_id"], os.path.basename(r["frame_path"])): r
               for r in labels if r.get("status") == "labeled"}

    records = []
    for r in corner_rows:
        path, manual = r["frame_path"], r["board_corners_px"]
        t0 = time.time()
        pick, info, _ = detect_reranker(path, return_candidates=True)
        refined9, _ = refine9(path, pick)
        quad10, qinfo = refine_quad_constrained(path, pick)
        quad_v1, _v1info = refine_quad10(path, pick)
        quad_side, _sideinfo = refine_quad_sidelines(path, pick)
        quad_down, _downinfo = refine_quad_downstream(path, pick)
        oracle_rect = rect_approx(manual)
        oracle_quad, oinfo = refine_quad_constrained(path,
                                                     oracle_rect)
        oracle_side, _osinfo = refine_quad_sidelines(path,
                                                     oracle_rect)
        manual_rect = oracle_rect
        nonrect_quad = nonrectangularity(quad10)
        gate_choice = ("quad" if nonrect_quad > GATE_THRESHOLD
                       else "rect")
        gate_corners = quad10 if gate_choice == "quad" \
            else rect_approx(quad10)
        feats = gate_features(info["candidates"], qinfo, nonrect_quad)
        accept, reasons = gate_decide(feats)
        methods = dict(manual=manual, manual_rect=manual_rect,
                       reranker=pick, reranker_refined9=refined9,
                       quad10=quad10, quad_v1=quad_v1,
                       quad_sidelines=quad_side,
                       quad_downstream=quad_down,
                       rect_quad_gate=gate_corners,
                       oracle_rect=oracle_rect,
                       oracle_quad=oracle_quad,
                       oracle_sidelines=oracle_side)
        row = labeled.get((r["source_id"], r["frame"]))
        for method, corners in methods.items():
            rec = dict(source_id=r["source_id"], frame=r["frame"],
                       set=r["set"], mode=r["mode"], method=method,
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
            if row is not None:
                rec["truth"] = E.label_strips(row).tolist()
                for mname, model in models.items():
                    pred, chosen = predict(model, row, path, corners)
                    rec[f"pred_{mname}"] = pred
                    rec[f"chosen_prob_{mname}"] = chosen
            records.append(rec)
        print(r["set"], r["source_id"], r["frame"],
              {m: round(corner_err(c, manual))
               for m, c in methods.items()},
              "gate", accept, reasons,
              f"{time.time()-t0:.0f}s", flush=True)

    summary = dict(corner_set={}, downstream_tilted3={},
                   rejection_gate={})
    subsets = dict(
        all14=records,
        iter9_n10=[r for r in records if r["set"] == "iter9"],
        new_n4=[r for r in records if r["set"] == "iter10_new"],
        portrait=[r for r in records
                  if r["mode"] == "portrait_endon"],
        landscape=[r for r in records
                   if r["mode"] != "portrait_endon"])
    for sname, sel in subsets.items():
        summary["corner_set"][sname] = {}
        for method in sorted({r["method"] for r in sel}):
            recs = [r for r in sel if r["method"] == method]
            summary["corner_set"][sname][method] = agg_corners(
                [r["corner_err_px"] for r in recs])
    for mname in models:
        summary["downstream_tilted3"][mname] = {}
        for method in sorted({r["method"] for r in records}):
            recs = [dict(pred=r[f"pred_{mname}"],
                         chosen_prob=r[f"chosen_prob_{mname}"],
                         truth=r["truth"])
                    for r in records
                    if r["method"] == method and "truth" in r]
            if recs:
                summary["downstream_tilted3"][mname][method] = \
                    agg_downstream(recs)
    # Rejection gate outcome by subset, catastrophic defined on
    # the quad10 error the user would initialize review with.
    for sname, sel in subsets.items():
        recs = [r for r in sel if r["method"] == "quad10"]
        acc = [r for r in recs if r["gate_accept"]]
        dec = [r for r in recs if not r["gate_accept"]]
        summary["rejection_gate"][sname] = dict(
            n=len(recs), accepted=len(acc), declined=len(dec),
            accepted_errs_px=[r["corner_err_px"] for r in acc],
            declined_errs_px=[r["corner_err_px"] for r in dec],
            catastrophic_gt100_accepted=sum(
                1 for r in acc if r["corner_err_px"] > 100),
            catastrophic_gt100_total=sum(
                1 for r in recs if r["corner_err_px"] > 100),
            good_lt50_declined=sum(
                1 for r in dec if r["corner_err_px"] < 50),
            good_lt50_total=sum(
                1 for r in recs if r["corner_err_px"] < 50))
    # Gate honesty: nonrect distribution over all labeled frames.
    nr = [nonrectangularity(r["board_corners_px"])
          for r in labels if r.get("status") == "labeled"]
    summary["labeled157_nonrect"] = dict(
        n=len(nr), median=round(float(np.median(nr)), 4),
        gt_0_009=int(sum(1 for v in nr if v > GATE_THRESHOLD)),
        note="manual corners outside tilted n=3 are exact "
             "rectangles by refit convention; gate cannot be "
             "validated downstream beyond n=3 from labels alone")
    out = dict(
        definition="exact all 24 points plus both bar; totals DP; "
                   "decline min chosen prob below 0.6; rect-quad "
                   "gate threshold 0.009 fixed iter7 synthetic "
                   "LOSO; rejection gate thresholds frozen from "
                   "sim sweep in gate.py; corner set n=14, "
                   "position-labeled tilted n=3; new corner "
                   "labels approx 15 to 35 px",
        gate_thresholds=GATE, summary=summary)
    json.dump(out, open(os.path.join(HERE, "metrics-iter10.json"),
                        "w"), indent=1)
    with open(os.path.join(HERE, "per-frame-iter10.jsonl"), "w") as f:
        for r in records:
            f.write(json.dumps(r) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
