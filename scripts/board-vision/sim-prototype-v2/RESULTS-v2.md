# Board vision simulation prototype v2 results

Synthetic only. Every number below is measured on held-out
synthetic boards from this prototype renderer. None of this is
real-photo accuracy. The six main slices use identical slice
definitions, seeds, and held-out test themes to v1, and the v1
model was re-evaluated on the regenerated sets as a check (see
metrics-v2.json, v1_model_same_test_sets). The color and geometry slices
are new in v2. No real labeled frames were used for training
or tuning.

## What changed versus v1

- Tilt added to hard-example mining. Mix: tilt 35 percent, hand
  25, glare 20, overlap 20, plus replay. v1 omitted tilt and its
  tilt slice regressed after mining.
- Shift augmentation. Each training board is extracted two
  ways: identity, and either one random board translation
  (dx -8..8 px, dy -6..6 px) or independent per-strip crop
  jitter (dx -6..6, dy -4..4). Hard boards get the same pair.
- Small CNN instead of the MLP. Strip grid 28x6x3, 3x3 conv
  with width stride 2 and 16 channels, horizontal max-pool and
  mean-pool concatenated (translation invariance across the
  strip width without pooling away the vertical stack profile),
  two 1D convs along the stack axis with 24 channels, hidden
  96, 17 signed-count outputs.
  Forward pass lives in inference.py and is shared with training.
- Checker color and theme augmentation. 65 percent of training
  boards use hue-randomized checker pairs (red versus black,
  blue versus white, translucent-dark blends toward the field
  color, general hue pairs), half of those on saturated field
  and point themes: navy, green, grey, dark grey, and wood
  fields with red/black, blue/white, red/cream, red/brown, or
  white/black points. Canonical ordering: positive is the
  higher-luminance checker set (target luminance 98..252),
  negative the lower (15..95), gap at least 50, before renderer
  jitter and lighting. The coordinator maps the lighter checker
  cluster to the positive sign and flips all signs if its player
  assignment is opposite. Pairs with a small luminance gap (for
  example red versus blue at similar luminance) are not covered
  and can read as one sign; recolor clusters toward canonical
  light and dark, or flag for review, on such boards. See
  inference.py docstring.
- Real-geometry broadening, generic and not tuned on real
  labels: checker diameter randomized 19..31 px in canonical
  coordinates (real boards about 29 px, roughly 1/8 of field
  height, wider than the 24 px strip, stack of 5 filling much
  of the strip), stack spacing scale 0.80..1.10 with the stack
  fit cap binding at large diameters, longer sharper points
  (tip y 124..136 versus v1 126, half-width 8..11.5), and gloss
  strength. This addresses the v1 real-frame failure mode where
  checker scale and theme were far outside the training domain,
  without using any real labels.
- Strip geometry, strip order, labels, totals completion, and
  metric definitions are unchanged from v1.

Training boards: 3200 (x2 variants). Held-out boards per slice: 180.
Render plus feature extraction: 40.2 ms/board.
Initial training time: 549.3 s. Hard-mining retrain: 134.0 s. Total wall: 924.4 s.
Model: 70785 parameters, 268849 bytes compressed npz (model_v2.npz).
Inference: 9.70 ms/board on this CPU (feature extraction plus forward pass, single board).
Standalone inference module max probability difference versus training model: 0.00e+00.

## Held-out synthetic metrics, main slices, after hard mining

| Slice | Exact v2 | Exact v1 same set | Totals-completed v2 | Totals-completed v1 | Per-point v2 | Mean corrections v2 | Wrong-confident v2 | Decline at 0.6 v2 | Exact among accepted v2 |
|---|---|---|---|---|---|---|---|---|---|
| clean | 85.0% | 91.1% | 87.2% | 91.1% | 99.7% | 0.17 | 0.0% (0) | 10.0% | 88.9% |
| glare | 76.7% | 87.8% | 80.0% | 90.0% | 99.3% | 0.30 | 0.0% (0) | 28.3% | 90.7% |
| tilt | 69.4% | 49.4% | 73.9% | 59.4% | 98.8% | 0.47 | 0.0% (0) | 32.8% | 81.8% |
| dim | 89.4% | 91.7% | 89.4% | 92.2% | 99.9% | 0.12 | 0.0% (0) | 6.1% | 89.9% |
| overlap | 81.1% | 71.7% | 84.4% | 77.2% | 99.5% | 0.23 | 0.0% (0) | 22.2% | 89.3% |
| hand | 42.2% | 48.3% | 51.7% | 56.1% | 96.6% | 0.97 | 0.0% (0) | 57.2% | 72.7% |

Overall exact across main slices: v2 74.0% (before hard mining 66.6%), v1 73.3% on the same sets. Totals-completed overall: v2 77.8%, v1 77.7%.

## Held-out synthetic metrics, v2 before hard mining

| Slice | Exact | Totals-completed | Per-point acc | Mean corrections | Wrong-confident | Decline at 0.6 |
|---|---|---|---|---|---|---|
| clean | 79.4% | 82.8% | 99.6% | 0.23 | 0.0% (0) | 17.2% |
| glare | 68.3% | 70.6% | 98.6% | 0.46 | 0.0% (0) | 36.7% |
| tilt | 64.4% | 65.6% | 98.3% | 0.57 | 0.0% (0) | 36.7% |
| dim | 81.7% | 83.9% | 99.6% | 0.20 | 0.0% (0) | 12.2% |
| overlap | 66.1% | 69.4% | 98.5% | 0.51 | 0.0% (0) | 32.8% |
| hand | 39.4% | 43.3% | 96.4% | 1.02 | 0.0% (0) | 50.0% |

## Held-out color and geometry slices, after hard mining

color and color_tilt: hue-randomized checker pairs and
saturated themes with randomized geometry, same generator
family as training with unseen combinations, clean and tilt
slice parameters. big and big_tilt: classic held-out themes
but large-diameter (27.5..31 px) long-point geometry, clean
and tilt parameters, isolating the real-scale gap. The v1
model saw none of these domains in training.

| Slice | Exact v2 | Exact v1 | Totals-completed v2 | Per-point v2 | Mean corrections v2 | Wrong-confident v2 | Decline at 0.6 v2 |
|---|---|---|---|---|---|---|---|
| color | 85.6% | 7.2% | 87.8% | 99.2% | 0.27 | 0.0% (0) | 18.3% |
| color_tilt | 54.4% | 2.2% | 66.7% | 97.3% | 0.82 | 0.0% (0) | 50.0% |
| big | 91.1% | 0.0% | 92.8% | 100.0% | 0.10 | 0.0% (0) | 4.4% |
| big_tilt | 65.0% | 0.0% | 79.4% | 98.2% | 0.56 | 0.0% (0) | 37.8% |

Definitions match v1: exact means all 28 strips correct. Mean
corrections is the mean number of wrong strips per board.
Wrong-confident means predicted totals are 15/15, mean strip
confidence at least 0.90, minimum strip confidence at least
0.75, and the board is still wrong. Decline at 0.6 means at
least one strip has max probability below 0.60, so the board
would be flagged for review.

## Honest caveats

- Synthetic only, same renderer family as training. Real boards
  add materials, checker height parallax, broadcast overlays,
  imperfect rectification beyond the warp and shift ranges here,
  and checker designs (rings, translucent plastic, worn felt)
  that this renderer only approximates. Do not quote these
  numbers as expected real-photo performance.
- Color slices use the same pair generator as training, so they
  measure interpolation inside the luminance-band assumption,
  not arbitrary real checker colors. Small luminance-gap pairs
  remain a known failure mode; see the ordering
  note above.
- Hand occluders are crude ellipses and occluded checkers are
  often simply not visible. The right behavior there is
  uncertainty flagging plus mandatory review, not completion.
- Point counts are capped at 7 in generation (model range
  -8..8), bar at 4, borne-off at 8, matching v1.
- Confidence is uncalibrated on real data. Decline thresholds
  need calibration on labeled real frames split by source.

## Files and reproduce

- prototype_v2.py: renderer (copied from v1), color themes,
  shift augmentation, CNN training, evaluation, this report.
- inference.py: standalone numpy inference. Input rectified
  (270, 360, 3) RGB array, output (28, 17) probabilities in v1
  strip order. Documents geometry and the ordering assumption.
- model_v2.npz: CNN weights. metrics-v2.json: full metrics.
  samples-v2.png: sample boards per slice.

```bash
cd ~/workspace/board-vision-sim-loop/sim-prototype-v2
OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4 python3 prototype_v2.py
```

Quick smoke test: `python3 prototype_v2.py --quick --outdir /tmp/sim-v2-quick`.
