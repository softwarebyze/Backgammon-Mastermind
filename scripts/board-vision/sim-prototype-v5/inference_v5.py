#!/usr/bin/env python3
"""Standalone inference for the v5 per-strip board vision model.

Input: rectified board image as an RGB array of shape (270, 360, 3),
uint8 or float in 0..255. Canonical geometry v5 (symmetric, iteration 5
fix): the field rect is x 24..312, y 20..250 (center x 168), point
centers are x = 38 + 22*i for i in 0..5 (38..148) and x = 188 + 22*i
for i in 0..5 (188..298), bar x = 168, tray x = 326, top strips
y 20..132, bottom strips y 138..250. Left and right field margins to
the outer point centers are both 14 px, and the bar is 20 px from each
adjacent point center. The old v1 to v4 geometry (35 + 22*i and
197 + 22*i, bar 174) was asymmetric inside the same field rect: left
margin 11, right margin 5, bar 6 px right of field center. If the
coordinator rectifies a real board, it must warp the field quad onto
(24, 20)-(312, 250) so symmetric point centers land on the v5
coordinates above. Mandatory human review is retained; decline below
the threshold routes a board to review, never to silent acceptance.

Output: probabilities of shape (28, 17). Strip order is identical to v1:
  0..11   top points, left to right
  12..23  bottom points, left to right
  24      bar, positive player
  25      bar, negative player
  26      borne-off tray, positive player
  27      borne-off tray, negative player
Class index c corresponds to signed count c - 8 (range -8..8).

Canonical ordering assumption (important): the positive player is the
checker set with the HIGHER luminance, the negative player is the set
with the LOWER luminance. Training checker pairs kept the positive set
at luminance roughly 98..252 and the negative set at roughly 15..95
(Rec. 601, before lighting) with a gap of at least 50, while
randomizing hues and field and point themes, so red versus black reads
red as positive, blue versus white reads blue as negative, and red
versus grey or cream reads red as negative when it is the darker set.
Training also randomized checker diameter from 19 to 31 px in canonical
coordinates (real boards are about 29 px, roughly 1/8 of field height,
wider than the 24 px strip, with larger diameters weighted more),
point length and width, stack spacing scale, checker materials
(concentric rings, bevel rim, translucency, speckle, gloss specular,
inner circle designs), checker height parallax and drop shadows,
broadcast overlays occluding edges, rail/tray/bar geometry variation,
and rectification corner jitter. The coordinator should estimate the two checker
color clusters, map the lighter cluster to the positive sign, and flip
all signs if its player assignment is the opposite. Known failure mode:
pairs with a small luminance gap (for example red versus blue at
similar luminance, or a bright red versus white where red sits above
the negative band) can be read as the same sign. For such boards the
coordinator should either recolor the two clusters toward canonical
light and dark before calling this module, or flag the board for review.
A predicted 15/15 totals mismatch is one such flag signal.

Synthetic-trained model. predict_probs applies temperature scaling
with TEMPERATURE below, refit by leave-one-source-out on the 77
labeled real frames for v5 (manual corners; development-set, see
RESULTS-v5.md). Decline threshold stays at least 0.6.
probabilities for ablation. Decline threshold stays at least 0.6 on
the minimum tempered strip confidence.
"""

import os

import numpy as np

W, H = 360, 270
STRIP_W, STRIP_H = 24, 112
FEAT_W, FEAT_H = 6, 28
FEAT_DIM = FEAT_W * FEAT_H * 3
N_STRIPS = 28
N_CLASSES = 17
LABEL_OFFSET = 8

POINT_CENTERS_X = [38 + 22 * i for i in range(6)] + [188 + 22 * i for i in range(6)]
BAR_X = 168
TRAY_X = 326
TOP_Y = (20, 132)
BOTTOM_Y = (138, 250)


def strip_boxes():
    boxes = []
    for cx in POINT_CENTERS_X:
        boxes.append((cx, TOP_Y, False))
    for cx in POINT_CENTERS_X:
        boxes.append((cx, BOTTOM_Y, True))
    boxes.append((BAR_X, TOP_Y, False))
    boxes.append((BAR_X, BOTTOM_Y, True))
    boxes.append((TRAY_X, TOP_Y, False))
    boxes.append((TRAY_X, BOTTOM_Y, True))
    return boxes


BOXES = strip_boxes()


def extract_features(arr, dx=0, dy=0, strip_offsets=None):
    """Rectified strip crops, block-averaged to 6x28 RGB. Returns uint8.

    dx, dy shift every crop window by that many pixels (board
    translation / rectification error). strip_offsets, if given, is a
    (28, 2) integer array of per-strip (dx, dy) added on top. With zero
    offsets this is byte-identical to the v1 extract_features.
    """
    arr = np.asarray(arr)
    if arr.shape != (H, W, 3):
        raise ValueError(f"expected rectified board shape {(H, W, 3)}, got {arr.shape}")
    pad = 32
    padded = np.pad(arr.astype(np.float32), ((pad, pad), (pad, pad), (0, 0)),
                    mode="edge")
    feats = np.empty((N_STRIPS, FEAT_DIM), dtype=np.uint8)
    for i, (cx, (y0, y1), flip) in enumerate(BOXES):
        ox, oy = int(dx), int(dy)
        if strip_offsets is not None:
            ox += int(strip_offsets[i, 0])
            oy += int(strip_offsets[i, 1])
        ox = int(np.clip(ox, -pad + 1, pad - 1))
        oy = int(np.clip(oy, -pad + 1, pad - 1))
        crop = padded[pad + y0 + oy:pad + y1 + oy,
                      pad + cx - STRIP_W // 2 + ox:pad + cx + STRIP_W // 2 + ox]
        if flip:
            crop = crop[::-1]
        small = crop.reshape(FEAT_H, 4, FEAT_W, 4, 3).mean(axis=(1, 3))
        feats[i] = small.reshape(-1).astype(np.uint8)
    # Per-board channel standardization, stored back as uint8. Identical
    # to v1: makes dim and bright boards comparable while preserving the
    # relative light-versus-dark checker ordering within a board.
    grid = feats.reshape(N_STRIPS, FEAT_H, FEAT_W, 3).astype(np.float32)
    mean = grid.mean(axis=(0, 1, 2), keepdims=True)
    std = np.maximum(grid.std(axis=(0, 1, 2), keepdims=True), 8.0)
    grid = np.clip(128.0 + (grid - mean) * (45.0 / std), 0, 255)
    return grid.reshape(N_STRIPS, FEAT_DIM).astype(np.uint8)


# Small CNN forward pass, shared verbatim with training in prototype_v5.py.
# Input grid 28 (height, base edge on top) x 6 (width) x 3.
#   conv 3x3 stride (1,2), C1 channels, ReLU, output width 3
#   horizontal max-pool and mean-pool over width, concatenated (2*C1 ch)
#     gives horizontal translation invariance, which is the main tilt and
#     rectification-shift direction, without pooling away the vertical
#     stack profile that carries the count.
#   1D conv k=3 along height, C2 then C3 channels, ReLU
#   flatten 28*C3, hidden ReLU, 17 logits
# Channel widths are read from the weight shapes, so this module also
# loads the narrower v2 weights (16/24/24/96) for comparison. v5 uses
# 20/28/28/112, warm-started from v4 (see prototype_v5.py).
PARAM_KEYS = ("cw1", "cb1", "cw2", "cb2", "cw3", "cb3", "w4", "b4", "w5", "b5")


def _im2col2d(x):
    """x (B,28,6,C) -> windows (B*28*3, 9*C), zero padded, width
    stride 2 with window centers at input columns 1, 3, 5."""
    b, h, w, c = x.shape
    xp = np.pad(x, ((0, 0), (1, 1), (1, 1), (0, 0)))[:, :, 1:, :]
    s = xp.strides
    win = np.lib.stride_tricks.as_strided(
        xp, shape=(b, h, 3, 3, 3, c),
        strides=(s[0], s[1], 2 * s[2], s[1], s[2], s[3]))
    return win.reshape(b * h * 3, 9 * c)


def _im2col1d(x):
    """x (B,28,C) -> windows (B*28, 3*C), zero padded along height."""
    b, h, c = x.shape
    xp = np.pad(x, ((0, 0), (1, 1), (0, 0)))
    s = xp.strides
    win = np.lib.stride_tricks.as_strided(
        xp, shape=(b, h, 3, c), strides=(s[0], s[1], s[1], s[2]))
    return win.reshape(b * h, 3 * c)


def forward(params, feats_uint8, return_cache=False, dropout_mask=None):
    """feats_uint8 (B, 504) -> probs (B, 17)."""
    x = feats_uint8.reshape(-1, FEAT_H, FEAT_W, 3).astype(np.float32) / 127.5 - 1.0
    b = x.shape[0]
    col1 = _im2col2d(x)
    h1_pre = (col1 @ params["cw1"] + params["cb1"]).reshape(b, FEAT_H, 3, -1)
    h1 = np.maximum(h1_pre, 0)
    pool_max = h1.max(axis=2)                    # (B,28,16)
    pool_mean = h1.mean(axis=2)                  # (B,28,16)
    pooled = np.concatenate([pool_max, pool_mean], axis=2)  # (B,28,32)
    col2 = _im2col1d(pooled)
    h2_pre = (col2 @ params["cw2"] + params["cb2"]).reshape(b, FEAT_H, -1)
    h2 = np.maximum(h2_pre, 0)
    col3 = _im2col1d(h2)
    h3_pre = (col3 @ params["cw3"] + params["cb3"]).reshape(b, FEAT_H, -1)
    h3 = np.maximum(h3_pre, 0)
    flat = h3.reshape(b, -1)
    h4_pre = flat @ params["w4"] + params["b4"]
    h4 = np.maximum(h4_pre, 0)
    if dropout_mask is not None:
        h4 = h4 * dropout_mask
    logits = h4 @ params["w5"] + params["b5"]
    logits = logits - logits.max(axis=1, keepdims=True)
    e = np.exp(logits)
    probs = e / e.sum(axis=1, keepdims=True)
    if return_cache:
        cache = dict(x=x, col1=col1, h1_pre=h1_pre, h1=h1,
                     argmax_w=h1.argmax(axis=2), pooled=pooled,
                     col2=col2, h2_pre=h2_pre, h2=h2,
                     col3=col3, h3_pre=h3_pre, flat=flat,
                     h4_pre=h4_pre, h4=h4)
        return probs, cache
    return probs


TEMPERATURE = 1.12  # v5 LOSO refit, manual corners, 77 frames (development-set)
DECLINE_THRESHOLD = 0.6


def load_params(path=None):
    if path is None:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "model_v5.npz")
    with np.load(path) as z:
        return {k: z[k].astype(np.float32) for k in PARAM_KEYS}


def apply_temperature(probs, temperature=TEMPERATURE):
    """p^(1/T) renormalized; equivalent to dividing logits by T."""
    q = np.maximum(np.asarray(probs, dtype=np.float64), 1e-12) ** (1.0 / temperature)
    return (q / q.sum(axis=1, keepdims=True)).astype(np.float32)


def predict_probs_raw(arr, params=None):
    """Rectified (270,360,3) RGB array -> (28,17) untempered probabilities."""
    if params is None:
        params = load_params()
    feats = extract_features(arr)
    return forward(params, feats)


def predict_probs(arr, params=None):
    """Rectified (270,360,3) RGB array -> (28,17) probabilities,
    temperature scaled with TEMPERATURE below (see RESULTS-v5.md)."""
    return apply_temperature(predict_probs_raw(arr, params))


def predict_counts(arr, params=None):
    """Rectified board -> signed counts (28,) in -8..8, v1 strip order."""
    return predict_probs(arr, params).argmax(axis=1) - LABEL_OFFSET
