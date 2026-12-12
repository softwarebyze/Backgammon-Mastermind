#!/usr/bin/env python3
"""Synthetic companion to port_rim_grid_eval.py. No em dashes.

Uses the iter9 case-board renderer plus iter12 target quads, fresh seeds
1300000+, n=12 per variant, initial quads manual truth, shrink8 and
topcut12 as in the real-frame port check. Synthetic only: flat rendered
checker ellipses are not metallic rims, and these numbers are not real
accuracy. Purpose is mechanism coverage in geometries the real corner
set barely contains (board-filling side-on and low angle), plus harm
checks on diagonal and portrait end-on.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "iter9-corners"))
sys.path.insert(0, os.path.join(ROOT, "iter12-corners"))

from port_rim_grid_eval import (angled_photo, corner_err, perturb,  # noqa: E402
                                refine_rim_grid)
import sim_corners  # noqa: E402
from sim_caseboards_iter12 import make_target_quad  # noqa: E402

VARIANTS = ("landscape_sideon", "lowangle_sideon", "diagonal25",
            "portrait_endon")
N_PER = 12


def main():
    records = []
    for vi, variant in enumerate(VARIANTS):
        for idx in range(N_PER):
            seed = 1300000 + vi * 10000 + idx
            rng = np.random.default_rng(seed)
            if variant in ("landscape_sideon", "portrait_endon"):
                arr, quad, _m, (w, h) = sim_corners.render_scene(
                    rng, mode=variant)
            else:
                params = {}
                orig = sim_corners.target_quad
                sim_corners.target_quad = make_target_quad(variant, params)
                try:
                    arr, quad, _m, (w, h) = sim_corners.render_scene(
                        rng, mode="landscape_sideon")
                finally:
                    sim_corners.target_quad = orig
            for kind in ("manual", "shrink8", "topcut12"):
                init = perturb(quad, kind)
                refined, diag = refine_rim_grid(arr, init)
                rec = dict(variant=variant, seed=seed, init=kind,
                           image_wh=[w, h],
                           angled_gate_init=angled_photo(w, h, init),
                           init_err_px=round(corner_err(init, quad), 1),
                           returned=refined is not None, **diag)
                if refined is not None:
                    rec["refined_err_px"] = round(
                        corner_err(refined, quad), 1)
                records.append(rec)
                print(variant, seed, kind, "gate",
                      rec["angled_gate_init"], "init",
                      rec["init_err_px"], "rims", diag.get("rims"),
                      "returned", rec["returned"],
                      rec.get("refined_err_px", diag.get("reject")))
    out = os.path.join(HERE, "per-scene-rimgrid-sim-iter13.jsonl")
    with open(out, "w") as f:
        for rec in records:
            f.write(json.dumps(rec) + "\n")
    print("wrote", out, len(records))


if __name__ == "__main__":
    main()
