# Board vision simulation prototype v3 results

Synthetic only. Every number below is measured on held-out
synthetic boards from this prototype renderer. None of this is
real-photo or real-frame accuracy, and no real labeled frames
were used for training or tuning. Slice parameter definitions
(glare, tilt, dim, overlap, hand severities) and held-out test
themes match v2, but boards are now rendered with v3 realism,
so the rendering is harder than v2. For a direct comparison the
v2 model was evaluated on the identical v3 test sets.

## What changed versus v2

- Checker materials, randomized per checker set: concentric
  rings (0-2), bevel highlight and shadow rim arcs, translucent
  alpha blending toward the field, speckled or worn texture,
  gloss specular spot, and inner designs (circle, dot, ring
  plus dot, cross).
- Height parallax: checker side wall visible on the camera
  side, top face offset growing with stack height, lower
  checkers shaded darker, blurred drop shadows offset by a
  randomized light direction. Camera direction is mostly from
  the bottom edge, sometimes top or side.
- Broadcast overlays in screen space after warp: score panels
  with player rows and score boxes, lower-third bands, side
  panels, name bars, pip count boxes, logo blocks, and
  annotation arrows, occluding board edges and sometimes
  outer points or the tray.
- Rail, tray, and bar geometry inside the warp: rail bevels
  and frame shading, field inset variation, bar spine width
  18-30 px with hinge marks, tray panel position and divider,
  point spacing scale 0.98-1.02, and decorative side-stacked
  checkers on the left rail.
- Rectification corner jitter beyond v2 shift augmentation:
  perspective corner offsets both ways, scale jitter,
  rotation, and translation applied after the tilt warp.
  Shift augmentation retained with slightly wider ranges.
- Checker diameter 19-31 px weighted toward real scale
  (about 1/8 of field height, roughly 29 px canonical), long
  sharp points, saturated themes and hue-randomized checker
  pairs kept from v2 under the same luminance ordering.
- Hard-example mining mix now includes tilt 22 percent,
  clean 14, glare 14, hand 14, overlap 12, overlay 10,
  corner 8, realism 6, plus replay, so narrow slices recover
  instead of trading off against tilt.
- CNN widened slightly: conv 20 channels, 1D convs 28 and 28,
  hidden 112 (v2: 16, 24, 24, 96). Forward pass in
  inference_v3.py reads widths from the weight shapes and
  also loads v2 weights. Interface unchanged: rectified
  270x360x3 RGB in, 28x17 probabilities out, v1/v2 strip order.
- Held-out combinations: the heldout slice uses material
  designs, ring counts, translucency, camera direction, and
  overlay palette values that training never samples.

Training boards: 7500 (x2 variants, 4 epochs). Hard boards: 1800 (x2 variants plus replay, 3 epochs). Held-out boards per slice: 180.
Render plus feature extraction: 47.9 ms/board wall with 4 render workers.
Initial training time: 1185.9 s. Hard-mining retrain: 301.7 s. Total wall: 2125.1 s.
Model: 96169 parameters, 369839 bytes compressed npz (model_v3.npz).
Inference: 11.73 ms/board on this CPU (feature extraction plus forward pass, single board).
Standalone inference module max probability difference versus training model: 0.00e+00.

## Held-out synthetic metrics, main slices, after hard mining

| Slice | Exact v3 | Exact v2 same set | Totals-completed v3 | Per-point v3 | Per-point v2 | Mean corrections v3 | Wrong-confident v3 | Decline at 0.6 v3 |
|---|---|---|---|---|---|---|---|---|
| clean | 31.7% | 7.2% | 48.3% | 94.8% | 85.9% | 1.57 | 0.0% (0) | 65.6% |
| glare | 21.7% | 5.6% | 31.7% | 92.2% | 83.1% | 2.18 | 0.0% (0) | 86.7% |
| tilt | 30.0% | 8.9% | 42.8% | 92.6% | 80.4% | 2.03 | 0.0% (0) | 78.3% |
| dim | 40.0% | 11.1% | 50.0% | 95.0% | 85.4% | 1.45 | 0.0% (0) | 73.9% |
| overlap | 14.4% | 5.0% | 20.0% | 88.9% | 80.2% | 3.06 | 0.0% (0) | 95.0% |
| hand | 19.4% | 2.8% | 26.7% | 92.8% | 83.6% | 2.06 | 0.0% (0) | 88.9% |

Overall exact across main slices: v3 26.2% (before hard mining 24.9%), v2 model 6.8% on the same v3 sets. Totals-completed overall v3: 36.6%. For reference, v2 reported 74.0 percent overall exact on its own easier rendering; that number is not comparable to the v3 sets except through the v2-model column above.

## Held-out color and geometry slices, after hard mining

color and color_tilt: hue-randomized checker pairs and
saturated themes with v3 realism. big and big_tilt: classic
held-out themes, large-diameter (27.5-31 px) long-point
geometry with v3 realism.

| Slice | Exact v3 | Exact v2 same set | Totals-completed v3 | Per-point v3 | Per-point v2 | Mean corrections v3 | Wrong-confident v3 | Decline at 0.6 v3 |
|---|---|---|---|---|---|---|---|---|
| color | 34.4% | 3.9% | 46.1% | 93.4% | 81.6% | 1.91 | 0.0% (0) | 81.7% |
| color_tilt | 19.4% | 2.2% | 25.6% | 89.2% | 76.2% | 2.97 | 0.0% (0) | 90.6% |
| big | 33.9% | 7.8% | 51.1% | 95.3% | 84.2% | 1.45 | 0.0% (0) | 69.4% |
| big_tilt | 25.6% | 4.4% | 40.6% | 91.5% | 78.0% | 2.34 | 0.0% (0) | 83.9% |

## New v3 realism slices, after hard mining

materials: forced-strong checker materials. parallax:
forced-strong height parallax, stack shading, and shadows.
overlay: broadcast overlay on every board at high strength.
corner: strong rectification corner error. realism: all
features strong together. heldout: unseen combinations
(diamond/star inner designs, 3-4 rings, alpha 155-195
translucency, side camera, magenta/teal/yellow panels).

| Slice | Exact v3 | Exact v2 same set | Totals-completed v3 | Per-point v3 | Per-point v2 | Mean corrections v3 | Wrong-confident v3 | Decline at 0.6 v3 |
|---|---|---|---|---|---|---|---|---|
| materials | 34.4% | 9.4% | 45.6% | 93.8% | 84.2% | 1.83 | 0.0% (0) | 77.8% |
| parallax | 30.6% | 5.6% | 41.1% | 93.4% | 84.1% | 1.88 | 0.0% (0) | 85.6% |
| overlay | 7.2% | 1.1% | 11.1% | 88.1% | 75.0% | 3.31 | 0.0% (0) | 95.6% |
| corner | 7.8% | 0.6% | 11.7% | 81.4% | 70.5% | 5.14 | 0.0% (0) | 96.7% |
| realism | 6.1% | 1.1% | 17.2% | 87.1% | 71.1% | 3.65 | 0.0% (0) | 95.6% |
| heldout | 12.8% | 1.1% | 21.7% | 86.7% | 75.6% | 3.65 | 0.0% (0) | 90.6% |

## Legacy v2-style slices (realism off), after hard mining

Rendered without v3 realism to check for regression on the
v2 domain. Different seeds from the v2 run, same definitions.

| Slice | Exact v3 | Exact v2 same set | Totals-completed v3 | Per-point v3 | Per-point v2 | Mean corrections v3 | Wrong-confident v3 | Decline at 0.6 v3 |
|---|---|---|---|---|---|---|---|---|
| legacy_clean | 65.0% | 70.0% | 73.3% | 99.2% | 99.3% | 0.46 | 0.0% (0) | 40.0% |
| legacy_tilt | 47.2% | 50.0% | 57.2% | 97.6% | 97.5% | 0.84 | 0.0% (0) | 67.2% |

Definitions match v1/v2: exact means all 28 strips correct.
Mean corrections is the mean number of wrong strips per board.
Wrong-confident means predicted totals are 15/15, mean strip
confidence at least 0.90, minimum strip confidence at least
0.75, and the board is still wrong. Decline at 0.6 means at
least one strip has max probability below 0.60, so the board
would be flagged for review.

## Honest caveats

- Synthetic only, same renderer family as training. These
  numbers say nothing about real-frame accuracy. The v2 model
  scored 0 exact and 60.2 percent per-point on 61 held-out
  real frames; v3 must be measured on that set by the
  coordinator before any real-world claim.
- Overlay and hand occlusion can hide checkers entirely; the
  right behavior is uncertainty flagging plus mandatory
  review, not completion. Exact rate on those slices has a
  ceiling below 100 percent by construction.
- Color slices measure interpolation inside the luminance
  ordering assumption. Small luminance-gap checker pairs
  remain a known failure mode; see inference_v3.py.
- Point counts are capped at 7 in generation (model range
  -8..8), bar at 4, borne-off at 8, matching v1/v2.
- Confidence is uncalibrated on real data.

## Files and reproduce

- prototype_v3.py: v3 renderer, training, evaluation, report.
- inference_v3.py: standalone numpy inference. Input rectified
  (270, 360, 3) RGB array, output (28, 17) probabilities in
  v1/v2 strip order.
- model_v3.npz: CNN weights. metrics-v3.json: full metrics.
  samples-v3.png: sample boards per slice.

```bash
cd ~/workspace/board-vision-sim-loop/sim-prototype-v3
OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4 python3 prototype_v3.py
```

Quick smoke test: `python3 prototype_v3.py --quick --outdir /tmp/sim-v3-quick`.
