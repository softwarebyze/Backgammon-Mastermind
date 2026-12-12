#!/usr/bin/env python3
"""Handheld corner detector: orientation normalization plus
simulation-trained candidate reranker, iter9. No em dashes.
"""
import os
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "iter6-corners"))
import corner_detect_v5 as C  # noqa: E402
from candidate_features import candidate_features, propose_rects  # noqa: E402
from train_reranker import MLP, augment  # noqa: E402


def canonical_frame(path):
    """Return (frame, back_fn, image_size).

    Portrait images are rotated 90 degrees clockwise so the board
    long axis is horizontal in canonical orientation. back_fn maps
    canonical-frame pixel corners to original image pixels,
    preserving canonical TL TR BR BL order.
    """
    im = Image.open(path).convert("RGB")
    W, H = im.size
    if W < H:
        rot = "/tmp/iter9_canonical.jpg"
        im.transpose(Image.ROTATE_270).save(rot, quality=95)
        frame = C._Frame(rot)

        def back(quad):
            return [(float(y), float(H - 1 - x)) for x, y in quad]
        return frame, back, (W, H)
    frame = C._Frame(path)
    return frame, lambda quad: [(float(x), float(y)) for x, y in quad], (W, H)


def detect_reranker(path, model_path=None, return_candidates=False):
    if model_path is None:
        model_path = os.path.join(HERE, "model_reranker_iter9.npz")
    model, mean, std = MLP.load(model_path)
    frame, back, size = canonical_frame(path)
    rects = propose_rects(frame)
    feats = np.stack([candidate_features(frame, r) for r in rects])
    x = augment(feats, np.zeros(len(feats), dtype=int))
    x = ((x - mean) / std).astype(np.float32)
    pred = model.forward(x)
    order = np.argsort(pred)
    quads = []
    for rect in rects:
        l, t, r, b = [v / frame.scale for v in rect]
        quads.append(back([(l, t), (r, t), (r, b), (l, b)]))
    best = int(order[0])
    info = {"predicted_log_err": float(pred[best]),
            "predicted_err_px": float(np.exp(pred[best]) - 5),
            "n_candidates": len(rects),
            "rect_canonical_px": [float(v / frame.scale) for v in rects[best]]}
    if return_candidates:
        info["candidates"] = [
            {"corners": quads[i], "predicted_err_px": float(np.exp(pred[i]) - 5),
             "features": feats[i].tolist()} for i in order]
    return quads[best], info, size
