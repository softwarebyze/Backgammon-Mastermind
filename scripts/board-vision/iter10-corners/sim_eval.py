#!/usr/bin/env python3
"""Simulation evaluation for quad refinement and rejection gate.

Scenes from iter9 sim_corners renderer, seeds 900000+ disjoint
from iter9 reranker train (300000) and val (700000). Portrait
end-on is the reranker route; landscape side-on included to
measure gate decline behavior off-route. Per scene: reranker
pick, iter9 side-snap refinement, iter10 quad refinement,
oracle-rectangle quad refinement, gate features. Thresholds
for the gate are selected here on simulation only and frozen
in gate.py before real evaluation. No real frame used.
No em dashes.
"""
import json
import os
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "iter9-corners"))
sys.path.insert(0, os.path.join(ROOT, "iter6-corners"))


def corner_err(corners, ref):
    return float(np.sqrt(((np.array(corners, float)
                           - np.array(ref, float)) ** 2).sum(1)).mean())


def one(args):
    seed, mode = args
    os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    from sim_corners import render_scene
    from detect_reranker import detect_reranker
    from refine import refine_quad as refine9
    from quad_refine import refine_quad_constrained, rect_approx, nonrectangularity
    from gate import gate_features
    rng = np.random.default_rng(seed)
    arr, quad, mode_out, (W, H) = render_scene(rng, mode=mode)
    path = f"/tmp/iter10_sim_{seed}.jpg"
    Image.fromarray(arr).save(path, quality=92)
    try:
        pick, info, _size = detect_reranker(path,
                                            return_candidates=True)
        refined9, _ = refine9(path, pick)
        quad10, qinfo = refine_quad_constrained(path, pick)
        oracle_rect = rect_approx(quad)
        oracle_quad, oinfo = refine_quad_constrained(path, oracle_rect)
        feats = gate_features(info["candidates"], qinfo,
                              nonrectangularity(quad10))
        return dict(seed=seed, mode=mode_out, size=[W, H],
                    err_reranker=round(corner_err(pick, quad), 1),
                    err_refined9=round(corner_err(refined9, quad), 1),
                    err_quad10=round(corner_err(quad10, quad), 1),
                    err_oracle_rect=round(
                        corner_err(oracle_rect, quad), 1),
                    err_oracle_quad=round(
                        corner_err(oracle_quad, quad), 1),
                    nonrect_true=round(nonrectangularity(quad), 4),
                    gate_feats=feats,
                    quad_info={k: qinfo[k] for k in
                               ("objective_gain", "accepted", "params",
                                "displacement_px_orig")})
    finally:
        if os.path.exists(path):
            os.remove(path)


def agg(recs, key):
    e = np.array([r[key] for r in recs], float)
    return dict(n=int(len(e)), mean_px=round(float(e.mean()), 1),
                median_px=round(float(np.median(e)), 1),
                p90_px=round(float(np.percentile(e, 90)), 1),
                within_50px=int((e < 50).sum()),
                catastrophic_gt100=int((e > 100).sum()))


def gate_sweep(recs):
    """Margin-rule sweep on sim. Decline unless margin to best
    distinct alternative, consensus, dispersion, and predicted
    error all pass. Frozen gate is margin 25 (gate.py)."""
    rows = []
    for margin_min in (0, 10, 15, 20, 25, 30):
        acc = [r for r in recs
               if r["gate_feats"]["margin_px"] >= margin_min
               and r["gate_feats"]["consensus10"] >= 0.5
               and r["gate_feats"]["top5_dispersion_px"] <= 50
               and r["gate_feats"]["predicted_err_px"] <= 60]
        good = [r for r in recs if r["err_reranker"] < 50]
        bad = [r for r in recs if r["err_reranker"] > 100]
        rows.append(dict(
            margin_min=margin_min, accepted=len(acc), n=len(recs),
            good_accepted=f"{sum(1 for r in acc if r['err_reranker'] < 50)}/{len(good)}",
            catastrophic_accepted=f"{sum(1 for r in acc if r['err_reranker'] > 100)}/{len(bad)}",
            accepted_mean_err_px=round(float(
                np.mean([r["err_reranker"] for r in acc])), 1)
            if acc else None))
    return rows


def main():
    n_portrait = int(os.environ.get("N_PORTRAIT", "40"))
    n_land = int(os.environ.get("N_LAND", "20"))
    jobs = ([(900000 + i, "portrait_endon")
             for i in range(n_portrait)]
            + [(910000 + i, "landscape_sideon")
               for i in range(n_land)])
    with Pool(3) as pool:
        recs = pool.map(one, jobs, chunksize=2)
    summary = {}
    for label, sel in (("all", recs),
                       ("portrait_endon",
                        [r for r in recs
                         if r["mode"] == "portrait_endon"]),
                       ("landscape_sideon",
                        [r for r in recs
                         if r["mode"] == "landscape_sideon"])):
        summary[label] = {k: agg(sel, k) for k in
                          ("err_reranker", "err_refined9",
                           "err_quad10", "err_oracle_rect",
                           "err_oracle_quad")}
    summary["gate_sweep_portrait"] = gate_sweep(
        [r for r in recs if r["mode"] == "portrait_endon"])
    summary["gate_sweep_all"] = gate_sweep(recs)
    out = dict(definition="sim scenes seeds 900000+, disjoint from "
                          "iter9 reranker train/val; catastrophic "
                          "is reranker err over 100 px, good under "
                          "50 px; gate thresholds selected on sim "
                          "portrait sweep",
               summary=summary)
    json.dump(out, open(os.path.join(HERE, "metrics-sim-iter10.json"),
                        "w"), indent=1)
    with open(os.path.join(HERE, "per-scene-sim-iter10.jsonl"),
              "w") as f:
        for r in recs:
            f.write(json.dumps(r) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
