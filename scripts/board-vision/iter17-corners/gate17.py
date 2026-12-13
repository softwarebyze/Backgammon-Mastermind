#!/usr/bin/env python3
"""Iter17 gate: geometry_ok and verifier prob at least T.

Selection on dev only, frozen objective from PREREG-iter17.md.
No em dashes.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sim16  # noqa: E402

GRID = (0.50, 0.70, 0.85, 0.92, 0.96, 0.98, 0.99, 0.995, 0.998,
        0.999, 0.9995)


def gated(rec, t):
    return bool(rec["geometry_ok"] and rec["verifier"] >= t)


def select_gate(dev_recs):
    """dev_recs: scene records (crop_kind pred only) with verifier
    prob, geometry_ok, variant, err_eq. Returns (T, info)."""
    best = None
    for t in GRID:
        harm_acc = sum(1 for r in dev_recs
                       if r["variant"] in sim16.HARM and gated(r, t))
        acc_cat = sum(1 for r in dev_recs
                      if r["err_eq"] is not None and r["err_eq"] > 100
                      and gated(r, t))
        target = [r for r in dev_recs if r["variant"] in sim16.TARGET]
        acc = [r for r in target if gated(r, t)]
        acc_rate = len(acc) / max(len(target), 1)
        acc_mean = (float(np.mean([r["err_eq"] for r in acc]))
                    if acc else 999.0)
        key = (harm_acc + acc_cat, -acc_rate, acc_mean)
        if best is None or key < best[0]:
            best = (key, t, dict(dev_harm_accepts=harm_acc,
                                 dev_accepted_cat=acc_cat,
                                 dev_target_accept=f"{len(acc)}/{len(target)}",
                                 dev_target_accept_rate=round(acc_rate, 3),
                                 dev_accepted_mean_eq=round(acc_mean, 1)))
    return best[1], best[2]
