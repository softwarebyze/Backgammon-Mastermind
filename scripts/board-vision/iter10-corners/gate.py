#!/usr/bin/env python3
"""Catastrophic-pick rejection gate, iter10.

The reranker always returns a rectangle, even when the pick is
catastrophic (iter9: 230 px and 165 px picks on n=10). This gate
decides whether the pick may initialize mandatory Board/Photo
review or must decline to fully manual corner placement.
Declining is acceptable; a confident catastrophic initialization
is not. Mandatory review is retained either way.

Features, all available at inference without labels:
- predicted_err_px: reranker MLP predicted corner error of pick.
- margin_px: predicted error of the best spatially distinct
  alternative (mean corner distance over 80 px from pick) minus
  pick predicted error. Small margin means a competing board
  hypothesis is nearly as good.
- consensus10: fraction of top-10 candidates within 50 px mean
  corner distance of the pick.
- top5_dispersion_px: mean distance of top-5 candidates to pick.
- eta2_best, side_edge_min, old_score: structural features of
  the pick (iter9 candidate_features).
- quad_gain, quad_displacement_px, eta2_quad: quad refinement
  objective gain, displacement, and refined template fit.
- nonrect: nonrectangularity of the refined quad.

Thresholds are selected on simulation scenes only (sim_eval.py),
frozen in GATE below, then applied unchanged to real frames.
No em dashes.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "iter9-corners"))
from candidate_features import FEATURE_NAMES  # noqa: E402

# Frozen after sim selection (sim_eval.py, 36 portrait scenes):
# margin to the best spatially distinct alternative was the
# strongest catastrophic signal (AUC 0.82 catastrophic versus
# good); predicted error alone was weak (AUC 0.61) and eta2
# scale is far below earlier guesses (sim median 0.032).
# Margin at least 25 accepted 16/36 portrait scenes, 16/29 good
# picks, 0/4 catastrophic, accepted mean err 26.2 px. Margin
# 15 accepted more good picks but also 1/4 catastrophic.
GATE = dict(margin_min=25.0, consensus10_min=0.5,
            dispersion_max=50.0, pred_err_max=60.0)
WARN_MARGIN_MIN = 15.0


def corner_dist(a, b):
    return float(np.sqrt(((np.array(a, float)
                           - np.array(b, float)) ** 2).sum(1)).mean())


def gate_features(candidates, quad_info=None, nonrect=None):
    """candidates: reranker candidate list sorted by predicted
    error, each with corners, predicted_err_px, features."""
    pick = candidates[0]
    dists = [corner_dist(c["corners"], pick["corners"])
             for c in candidates]
    distinct = [c for c, d in zip(candidates, dists) if d > 80]
    margin = (distinct[0]["predicted_err_px"]
              - pick["predicted_err_px"]) if distinct else 999.0
    top10 = dists[:10]
    feats = dict(zip(FEATURE_NAMES, pick["features"]))
    out = dict(
        predicted_err_px=round(float(pick["predicted_err_px"]), 1),
        margin_px=round(float(margin), 1),
        consensus10=round(float(np.mean([d < 50 for d in top10])), 3),
        top5_dispersion_px=round(float(np.mean(dists[:5])), 1),
        eta2_best=round(float(feats["eta2_best"]), 4),
        side_edge_min=round(float(feats["side_edge_min"]), 2),
        old_score=round(float(feats["old_score"]), 2),
        aspect=round(float(feats["aspect"]), 3),
        wfrac=round(float(feats["wfrac"]), 3),
    )
    if quad_info is not None:
        out["quad_gain"] = quad_info["objective_gain"]
        out["quad_displacement_px"] = quad_info[
            "displacement_px_orig"]
        out["eta2_quad"] = quad_info["parts_quad"]["eta2"]
        out["quad_accepted"] = quad_info["accepted"]
    if nonrect is not None:
        out["nonrect"] = round(float(nonrect), 4)
    return out


def gate_decide(feats, gate=GATE):
    """Return (accept_bool, reasons list). Accept means the pick
    may initialize mandatory review; decline means manual corners.
    """
    reasons = []
    if feats["margin_px"] < gate["margin_min"]:
        reasons.append("low_margin")
    if feats["predicted_err_px"] > gate["pred_err_max"]:
        reasons.append("predicted_err")
    if feats["consensus10"] < gate["consensus10_min"]:
        reasons.append("low_consensus")
    if feats["top5_dispersion_px"] > gate["dispersion_max"]:
        reasons.append("high_dispersion")
    return (len(reasons) == 0), reasons


def gate_tier(feats, gate=GATE):
    """accept: initialize review. warn: initialize but flag
    low margin. decline: manual corners."""
    accept, reasons = gate_decide(feats, gate)
    if accept:
        return "accept"
    if (feats["margin_px"] >= WARN_MARGIN_MIN
            and feats["consensus10"] >= gate["consensus10_min"]
            and feats["top5_dispersion_px"] <= gate["dispersion_max"]
            and feats["predicted_err_px"] <= gate["pred_err_max"]):
        return "warn"
    return "decline"
