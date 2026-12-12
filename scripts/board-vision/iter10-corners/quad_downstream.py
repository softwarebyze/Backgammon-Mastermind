#!/usr/bin/env python3
"""Downstream-confidence-guided quad refinement, iter10 v4.

Template and side-line objectives failed on real frames (eta2
rises with excessive shrink; side lines chase tray rails). This
optimizes the frozen strip model confidence over the constrained
perspective parameters of quad_refine.apply_params: mean log
max-probability over the 26 read strips of the warped board,
minus a movement penalty. The true quad should rectify points
into the strip geometry the model was trained on. Sign of
checkers does not matter for confidence, so no label or color
information is used. No em dashes.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "iter3-eval"))
import eval_real as E  # noqa: E402
from quad_refine import (CanonImg, apply_params, PARAM0,  # noqa: E402
                         PARAM_BOUNDS, quad_objective)

_MODEL = None


def _model():
    global _MODEL
    if _MODEL is None:
        _MODEL = E.StripModel(
            os.path.join(ROOT, "iter9-train", "sim-prototype-v9",
                         "inference_v9.py"),
            os.path.join(ROOT, "iter9-train", "model_v9.npz"))
    return _MODEL


def _warp(im, corners):
    coeffs = E.perspective_coeffs(E.FIELD_DST, corners)
    warped = im.transform((E.CANVAS_W, E.CANVAS_H), Image.PERSPECTIVE,
                          coeffs, resample=Image.BILINEAR)
    canvas = Image.new("RGB", (E.CANVAS_W, E.CANVAS_H),
                       E.CANVAS_FILL)
    mask = Image.new("L", (E.CANVAS_W, E.CANVAS_H), 0)
    ImageDraw.Draw(mask).rectangle([24, 20, 312, 250], fill=255)
    canvas.paste(warped, (0, 0), mask)
    return np.asarray(canvas)


def strip_confidence(im, corners):
    probs = _model().predict_probs(_warp(im, corners))[:26]
    return float(np.log(np.maximum(probs.max(axis=1), 1e-9)).mean())


def refine_quad_downstream(path, corners_orig, move_pen=1.0,
                           accept_margin=0.01):
    im = Image.open(path).convert("RGB")
    img = CanonImg(path)
    quad0 = img.to_canon_work(corners_orig)
    long_e = max(np.linalg.norm(quad0[1] - quad0[0]),
                 np.linalg.norm(quad0[3] - quad0[0]))

    def objective(params):
        quad = apply_params(quad0, params)
        corners = img.to_orig(quad)
        conf = strip_confidence(im, corners)
        move = float(np.sqrt(((quad - quad0) ** 2).sum(1)).mean()
                     ) / long_e
        return conf - move_pen * move, conf

    params = dict(PARAM0)
    best, conf0 = objective(params)
    steps = dict(far_shrink=0.03, near_shrink=0.02, scale_u=0.015,
                 scale_v=0.015, trans_u=0.012, trans_v=0.012,
                 shear=0.015)
    for _round in range(6):
        improved = False
        for key, step in steps.items():
            for s in (-step, step):
                trial = dict(params)
                lo, hi = PARAM_BOUNDS[key]
                trial[key] = float(np.clip(params[key] + s, lo, hi))
                if trial[key] == params[key]:
                    continue
                score, _conf = objective(trial)
                if score > best + 1e-6:
                    params, best = trial, score
                    improved = True
        if not improved:
            steps = {k: v / 2 for k, v in steps.items()}
            if max(steps.values()) < 0.002:
                break
    quad = apply_params(quad0, params)
    _score, conf1 = objective(params)
    accepted = bool(best > conf0 + accept_margin)
    out_quad = quad if accepted else quad0
    score0, parts0 = quad_objective(img, quad0, quad0)
    score1, parts = quad_objective(img, quad, quad0)
    info = dict(objective_rect=round(float(score0), 4),
                objective_quad=round(float(score1), 4),
                objective_gain=round(float(score1 - score0), 4),
                strip_conf_rect=round(float(conf0), 4),
                strip_conf_quad=round(float(conf1), 4),
                params={k: round(float(v), 4)
                        for k, v in params.items()},
                accepted=accepted, parts_rect=parts0,
                parts_quad=parts,
                displacement_px_orig=round(float(
                    np.sqrt(((out_quad - quad0) ** 2).sum(1)).mean()
                    / img.scale), 1))
    return img.to_orig(out_quad), info
