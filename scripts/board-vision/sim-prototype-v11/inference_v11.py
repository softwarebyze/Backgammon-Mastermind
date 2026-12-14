#!/usr/bin/env python3
"""Standalone inference for the v9 board vision model.

V9 (iteration 9): point head warm started from v6 and trained
with measured auto-corner affine jitter (see RESULTS-v9.md);
bar head is the v8 dedicated bar head, frozen byte-equal.
Architecture, crops, temperature, and decline threshold are
unchanged from v8. V8 (iteration 8): dedicated bar head. Point and tray strips use the
v6 phase A weights unchanged. Bar strips 24 and 25 use a separate
copy of the same CNN, warm started from v6 and trained only on
synthetic bar crops. The bar crop is centered vertically on the
board center (y 79..191) because real bar checkers sit near the
vertical center of the bar, not at the field edge where the v6
renderer placed them and where the top and bottom half strips clip
them at the tip. Neighbor feature columns 0, 1, 2, 9, 10, 11 are
masked to neutral 128 for bar strips only, so adjacent point stacks
20 px from the bar center cannot bleed into the bar read. The
negative bar crop is flipped vertically. The bar head predicts one
signed bar distribution from the central crop (positive count for
the light set, negative for the dark set, zero for empty); the same
distribution, averaged over the crop and its vertical flip, is
assigned to both bar strips and the totals DP restricts each strip
to its own sign. Training one signed label per crop avoids the
contradiction of labeling the same visible checker as occupied on
one strip and empty on the other. Model file keys are point_* and bar_* prefixed copies
of PARAM_KEYS; a plain v6 file loads as both, which is the
mask-only ablation. V6 change (iteration 6): wider strips with neighbor-column context.
Strip width 24 to 48 px, feature grid 6x28 to 12x28, first conv
stride (1,1) instead of (1,2), and width pooling split into three
zones (left neighbor, center, right neighbor), each max plus mean
pooled, so neighbor stacks are visible but position-tagged rather
than pooled into the center stack. Canonical geometry is the v5
symmetric geometry, unchanged. Partial warm start from v5: every
weight except cw2 copies exactly; cw2 center-zone blocks copy v5
and neighbor-zone blocks start at zero (see prototype_v6.py).
Mandatory human review retained, decline threshold at least 0.6.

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
with the LOWER luminance. Most training pairs keep the positive set
at luminance roughly 98..252 and the negative set at roughly 15..95
(Rec. 601, before lighting), and v6 hard-pair themes add small-gap
pairs outside those bands (red positive versus black, white versus
mid-luminance gray negative, mint versus gray, green versus orange),
always with positive as the higher-luminance set. Training also
randomized checker diameter mostly 21 to 27 px in canonical
coordinates (range 19 to 30),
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
with TEMPERATURE below, carried over from the v5 leave-one-source-out
refit for comparability and not refit on v6 or v7 outputs. Decline
threshold stays at least 0.6 on the minimum tempered strip
confidence. predict_probs_raw returns untempered probabilities.
"""

import os

import numpy as np

W, H = 360, 270
STRIP_W, STRIP_H = 48, 112
FEAT_W, FEAT_H = 12, 28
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
    """Rectified strip crops, block-averaged to 12x28 RGB. Returns uint8.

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
    boxes = list(BOXES)
    # V8 dedicated bar crop: vertical center, masked neighbors below.
    boxes[24] = (BAR_X, (79, 191), False)
    boxes[25] = (BAR_X, (79, 191), True)
    for i, (cx, (y0, y1), flip) in enumerate(boxes):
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
    # Masked neighbor zones for bar strips only (v8). Adjacent point
    # centers are 20 px from the bar center, inside this 48 px crop.
    grid[24:26, :, [0, 1, 2, 9, 10, 11], :] = 128.0
    return grid.reshape(N_STRIPS, FEAT_DIM).astype(np.uint8)


# Small CNN forward pass, shared verbatim with training in prototype_v6.py.
# Input grid 28 (height, base edge on top) x 12 (width) x 3. The 48 px
# strip spans the center point plus both neighbor point centers at
# plus/minus 22 px (feature columns 0 and 11 are centered on them).
#   conv 3x3 stride (1,2), C1 channels, ReLU, output width 6 with
#     window centers at feature columns 0,2,4,6,8,10
#   zoned width pooling over conv columns: left 0..1, center 2..3,
#     right 4..5; neighbor zones max-pooled, center max plus mean
#     pooled, concatenated [max_left, max_center, mean_center,
#     max_right] (4*C1 channels). Zones keep neighbor context
#     position-tagged; a neighbor stack cannot masquerade as a center
#     stack the way it could under whole-width pooling.
#   1D conv k=3 along height, C2 then C3 channels, ReLU
#   flatten 28*C3, hidden ReLU, 17 logits
# V6 uses 20/28/28/112 like v5, partial warm start from v5 (cw2 grows
# from 120 to 240 input rows for the zoned pooling).
PARAM_KEYS = ("cw1", "cb1", "cw2", "cb2", "cw3", "cb3", "w4", "b4", "w5", "b5")


ZONE_W = 2  # conv columns per pooling zone (left, center, right)
CONV_W = 6  # conv output width, centers at feature cols 0,2,4,6,8,10


def _im2col2d(x):
    """x (B,28,12,C) -> windows (B*28*6, 9*C), zero padded, width
    stride 2 with window centers at input columns 0, 2, 4, 6, 8, 10."""
    b, h, w, c = x.shape
    xp = np.pad(x, ((0, 0), (1, 1), (1, 1), (0, 0)))[:, :, 1:, :]
    s = xp.strides
    win = np.lib.stride_tricks.as_strided(
        xp, shape=(b, h, CONV_W, 3, 3, c),
        strides=(s[0], s[1], 2 * s[2], s[1], s[2], s[3]))
    return win.reshape(b * h * CONV_W, 9 * c)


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
    h1_pre = (col1 @ params["cw1"] + params["cb1"]).reshape(
        b, FEAT_H, CONV_W, -1)
    h1 = np.maximum(h1_pre, 0)
    zones = [h1[:, :, z * ZONE_W:(z + 1) * ZONE_W, :] for z in range(3)]
    pooled = np.concatenate(
        [zones[0].max(axis=2), zones[1].max(axis=2),
         zones[1].mean(axis=2), zones[2].max(axis=2)],
        axis=2)                                  # (B,28,4*C1)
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
                     argmax_w=np.stack([z.argmax(axis=2) for z in zones], axis=2),
                     pooled=pooled,
                     col2=col2, h2_pre=h2_pre, h2=h2,
                     col3=col3, h3_pre=h3_pre, flat=flat,
                     h4_pre=h4_pre, h4=h4)
        return probs, cache
    return probs


TEMPERATURE = 1.12  # carried from v5 LOSO refit for comparability;
# not refit on v6 or v7 outputs, so no new tuning on labeled frames
DECLINE_THRESHOLD = 0.6


def load_params(path=None):
    if path is None:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                            "model_v9.npz")
    with np.load(path) as z:
        if "point_cw1" in z.files:
            return {
                "point": {k: z["point_" + k].astype(np.float32)
                          for k in PARAM_KEYS},
                "bar": {k: z["bar_" + k].astype(np.float32)
                        for k in PARAM_KEYS},
            }
        plain = {k: z[k].astype(np.float32) for k in PARAM_KEYS}
        return {"point": plain, "bar": plain}


def apply_temperature(probs, temperature=TEMPERATURE):
    """p^(1/T) renormalized; equivalent to dividing logits by T."""
    q = np.maximum(np.asarray(probs, dtype=np.float64), 1e-12) ** (1.0 / temperature)
    return (q / q.sum(axis=1, keepdims=True)).astype(np.float32)


def predict_probs_raw(arr, params=None):
    """Rectified (270,360,3) RGB array -> (28,17) untempered probabilities."""
    if params is None:
        params = load_params()
    feats = extract_features(arr)
    if isinstance(params, dict) and "point" in params:
        probs = forward(params["point"], feats)
        bar_probs = forward(params["bar"], feats[24:26]).mean(
            axis=0, keepdims=True)
        probs[24:26] = bar_probs
        return probs
    return forward(params, feats)


def predict_probs(arr, params=None):
    """Rectified (270,360,3) RGB array -> (28,17) probabilities,
    temperature scaled with TEMPERATURE below (see RESULTS-v6.md)."""
    return apply_temperature(predict_probs_raw(arr, params))


def predict_counts(arr, params=None):
    """Rectified board -> signed counts (28,) in -8..8, v1 strip order."""
    return predict_probs(arr, params).argmax(axis=1) - LABEL_OFFSET
