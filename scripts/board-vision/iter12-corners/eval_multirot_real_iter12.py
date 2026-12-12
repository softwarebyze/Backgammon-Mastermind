#!/usr/bin/env python3
"""Real-frame check of multi-rotation reranker, iter12.

Run only if simulation shows a clear diagonal gain. Rule is
frozen from sim_caseboards_iter12.py: rotations -45, -25, 0,
25, 45 degrees, select lowest predicted_err_px. No threshold
tuning on real frames. Diagonal and landscape end-on frames
from iter11 labels, split by source as declared at label time
in iter11: dev is development-set, heldout is validation for
this idea (it was used in iter11 to reject quad refinement,
so it is not pristine in general; flag that in reporting).
Frames local only, never committed. No em dashes.
"""
import json
import os
import sys
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def one(row):
    import sim_caseboards_iter12 as S
    path, manual = row["frame_path"], row["board_corners_px"]
    pick, cands = S.detect(path)
    chosen, all_rot = S.multirot_detect(path)
    return dict(
        source_id=row["source_id"], frame=row["frame"],
        mode=row["mode"], split=row["split"],
        base_err_px=round(S.corner_err(pick, manual), 1),
        multirot_err_px=round(
            S.corner_err(chosen["corners"], manual), 1),
        chosen_deg=chosen["deg"],
        oracle_rotation_err_px=round(min(
            S.corner_err(r["corners"], manual) for r in all_rot), 1),
        per_deg=[dict(deg=r["deg"],
                      err_px=round(S.corner_err(
                          r["corners"], manual), 1),
                      predicted_err_px=r["predicted_err_px"])
                 for r in all_rot])


def agg(recs):
    import numpy as np
    if not recs:
        return dict(n=0)
    base = np.array([r["base_err_px"] for r in recs], float)
    mr = np.array([r["multirot_err_px"] for r in recs], float)
    return dict(
        n=len(recs),
        base_mean_px=round(float(base.mean()), 1),
        base_catastrophic=int((base > 100).sum()),
        multirot_mean_px=round(float(mr.mean()), 1),
        multirot_median_px=round(float(np.median(mr)), 1),
        multirot_catastrophic=int((mr > 100).sum()),
        multirot_within_50px=int((mr < 50).sum()),
        improved=int((mr < base - 1).sum()),
        worsened=int((mr > base + 1).sum()))


def main():
    rows = [json.loads(l) for l in open(os.path.join(
        HERE, "..", "iter11-corners",
        "corner-labels-iter11.jsonl"))]
    rows = [r for r in rows
            if r.get("mode") in ("landscape_diagonal",
                                 "portrait_diagonal")
            or (r.get("mode") == "landscape_endon"
                and r.get("split") == "heldout")]
    with Pool(3) as pool:
        recs = pool.map(one, rows, chunksize=1)
    summary = {}
    for label, sel in (
            ("diagonal_all", [r for r in recs
                              if "diagonal" in r["mode"]]),
            ("diagonal_dev", [r for r in recs
                              if "diagonal" in r["mode"]
                              and r["split"] == "dev"]),
            ("diagonal_heldout", [r for r in recs
                                  if "diagonal" in r["mode"]
                                  and r["split"] == "heldout"]),
            ("endon_heldout_only", [r for r in recs
                           if r["mode"] == "landscape_endon"]),
            ("endon_heldout", [r for r in recs
                               if r["mode"] == "landscape_endon"
                               and r["split"] == "heldout"])):
        summary[label] = agg(sel)
    out = dict(
        definition="multi-rotation reranker, frozen rule lowest "
                   "predicted_err_px over -45,-25,0,25,45 deg, "
                   "selected on simulation; iter11 diagonal and "
                   "landscape end-on frames, split by source as "
                   "declared iter11; dev is development-set, "
                   "heldout previously used to reject quad in "
                   "iter11 so not pristine; corner error "
                   "rotation-invariant mean px, catastrophic "
                   "over 100 px",
        summary=summary, per_frame=recs)
    json.dump(out, open(os.path.join(
        HERE, "metrics-real-multirot-iter12.json"), "w"), indent=1)
    print(json.dumps(summary, indent=1))
    for r in recs:
        print(r["mode"], r["split"], r["source_id"],
              r["base_err_px"], "->", r["multirot_err_px"],
              "deg", r["chosen_deg"])


if __name__ == "__main__":
    main()
