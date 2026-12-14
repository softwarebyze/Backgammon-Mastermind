# Board vision simulation prototype results

Synthetic only. Every number below is measured on held-out
synthetic boards from this prototype renderer, with held-out
color themes and disjoint seeds. None of this is real-photo
accuracy, and the slices are not directly comparable to the
PR #397 synthetic stress numbers because the renderer, effect
severities, and rectification assumption differ.

## What was built

- `prototype.py`: standalone renderer plus model, numpy and PIL only.
- Renderer: 360x270 board, randomized themes, point colors, checker
  colors and rings, frame wood grain, table speckle, lighting
  gradient, glare streaks, checker shadows, stack spacing from
  separated to heavily overlapped, perspective warp as residual
  rectification error, blur, noise, JPEG artifacts, dice, doubling
  cube and clock clutter, and hand-like occluders. Exact labels for
  24 points, bar per side, and borne-off tray per side (28 strips,
  signed counts, 15 per side, point cap 7, bar cap 4, off cap 8).
- Model: shared per-strip MLP. Each strip crop (24x112) is flipped so
  the base edge is on top, block-averaged to 6x28 RGB (504 inputs),
  hidden layer 160 with dropout, 17 outputs for signed counts
  -8..8. Softmax entropy and max probability give uncertainty.
  This replaces crop-only classification with a count model that
  also reads bar and borne-off strips, so the 15/15 totals check
  is meaningful instead of true by construction.
- Totals completion variant: deficits are added to the borne-off
  strip and surpluses removed from the least confident strip.
- Hard-example mining: one extra round of glare, overlap, and hand
  boards (weakest slices in the PR #397 baseline) plus replay of
  original training boards, then retraining at lower learning rate.

Training boards: 2600. Held-out boards per slice: 180.
Render plus feature extraction: 39.1 ms/board.
Initial training time: 205.3 s. Hard-mining retrain: 35.8 s.
Model: 83537 parameters, 311232 bytes compressed npz.
Inference: 5.89 ms/board on this CPU (feature extraction plus forward pass, single board).

## Held-out synthetic metrics: Before hard-example mining

| Slice | Exact | Exact (totals completed) | Per-point acc | Mean corrections | Totals 15/15 | Wrong-confident | Decline at 0.6 | Exact among accepted |
|---|---|---|---|---|---|---|---|---|
| clean | 90.6% | 91.1% | 100.0% | 0.11 | 90.6% | 0.0% (0) | 2.8% | 91.4% |
| glare | 84.4% | 87.8% | 99.7% | 0.19 | 84.4% | 0.0% (0) | 26.1% | 92.5% |
| tilt | 52.8% | 60.0% | 97.0% | 0.96 | 52.8% | 0.0% (0) | 45.6% | 72.4% |
| dim | 91.7% | 91.7% | 100.0% | 0.09 | 91.7% | 0.0% (0) | 4.4% | 91.9% |
| overlap | 53.9% | 59.4% | 97.5% | 0.78 | 53.9% | 0.0% (0) | 46.1% | 78.4% |
| hand | 47.2% | 55.6% | 97.2% | 0.85 | 48.3% | 0.0% (0) | 57.8% | 73.7% |

## Held-out synthetic metrics: After hard-example mining

| Slice | Exact | Exact (totals completed) | Per-point acc | Mean corrections | Totals 15/15 | Wrong-confident | Decline at 0.6 | Exact among accepted |
|---|---|---|---|---|---|---|---|---|
| clean | 91.1% | 91.1% | 100.0% | 0.10 | 91.1% | 0.0% (0) | 0.6% | 91.1% |
| glare | 87.8% | 90.0% | 99.8% | 0.15 | 87.8% | 0.0% (0) | 13.9% | 92.3% |
| tilt | 49.4% | 59.4% | 96.8% | 1.03 | 50.0% | 0.0% (0) | 53.9% | 75.9% |
| dim | 91.7% | 92.2% | 100.0% | 0.09 | 91.7% | 0.0% (0) | 1.7% | 92.1% |
| overlap | 71.7% | 77.2% | 98.9% | 0.38 | 71.7% | 0.0% (0) | 29.4% | 86.6% |
| hand | 48.3% | 56.1% | 97.2% | 0.82 | 50.6% | 0.0% (0) | 53.3% | 77.4% |

Definitions: exact means all 28 strips correct. Mean corrections
is the mean number of wrong strips per board. Wrong-confident means
predicted totals are 15/15, mean strip confidence at least 0.90,
minimum strip confidence at least 0.75, and the board is still wrong.
Decline at 0.6 means at least one strip has max probability below
0.60, so the board would be flagged for review. metrics.json also
records decline rates at 0.5 and 0.8.

## Interpretation

- Overall exact across slices: 70.1% before hard mining, 73.3% after; with totals completion 77.7%.
- Hard mining helped overlap most (53.9% to 71.7%) and glare (84.4% to 87.8%), but tilt regressed (52.8% to 49.4%) because the hard mix contained no tilt boards. Next round should include tilt in the mix and add shift augmentation or a small convolutional model, since the MLP has no translation invariance.
- Clean and dim per-point accuracy is near perfect, so remaining exact-board losses there come mostly from bar (96.9% clean) and borne-off strips (98.1% clean), which are rarer in training and use compressed tray stacks.
- No wrong-confident boards in any slice under the definition above, but decline rates are high on tilt and hand, which is the desired trade for mandatory review: flag rather than guess.
- Hand occlusion exact rate stays near half even after mining. Occluded checkers are often simply not visible, so the right product behavior is uncertainty flagging plus review, not a confident completion.

## Reproduce

```bash
cd ~/workspace/board-vision-sim-loop/sim-prototype
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 python3 prototype.py
```

Quick smoke test: `python3 prototype.py --quick --outdir /tmp/sim-quick`.
Outputs: `metrics.json`, `model.npz`, `samples.png`, `RESULTS.md`.

## Integration into PR #397 once repo access is cleared

1. Keep the existing board detection and rectification. After warping
   to a canonical board image, cut the same 28 strips (24 points,
   bar per side, borne-off tray per side) and run this MLP per strip.
   The weights are small enough to ship as a JSON or binary asset and
   run in plain TypeScript or onnxruntime-web; about 84k parameters is a
   few hundred KB at float32, less quantized to int8.
2. Map checker color clusters to players globally first (two clusters
   plus user confirmation in review), because this prototype assumes
   light checkers are the positive player. Feed the model crops in a
   canonical light-versus-dark ordering, or train a color-cluster
   conditioned variant.
3. Use per-strip entropy to flag ambiguous points in the existing
   mandatory Board/Photo review, rank alternative boards by joint
   log probability under the 15/15 totals constraint, and decline or
   highlight when minimum strip confidence is low.
4. Retrain the same architecture on the PR #397 renderer with its
   stress slices, then fine-tune or calibrate on labeled real frames
   split by source video or session. Synthetic numbers here must not
   be quoted as expected real-photo performance.
5. Known gaps: point counts capped at 7 in generation (model range
   -8..8), residual warp only (no full board detection), hand
   occluders are crude ellipses, and no broadcast overlay, checker
   height parallax, or real material textures yet.
