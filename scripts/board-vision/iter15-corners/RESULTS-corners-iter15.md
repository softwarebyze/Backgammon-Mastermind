# Iteration 15 corners: simulation-trained direct quad detector

No em dashes. Nothing pushed, nothing merged, checkpoint, labels
and manifest untouched. Work only in iter15-corners. Manual-corner
default routing unchanged unless the pre-registered bar below
passes in full, and even then only as prefill behind mandatory
per-corner confirmation, never as an auto default. Pristine30,
pristine38 and all221 are not tuned on and not evaluated.
Synthetic numbers are not real accuracy. Any real-frame number is
development-set, check-only, flagged as such.

## Pre-registered gate bar (written before any training or evaluation)

Written 2026-12-12, before generating training data, training, or
evaluating anything in this iteration. Prior state taken as given:
iter14 gate rejected (held-out sim diag plus club accepted 1/40,
harm controls accepted 2/16 both catastrophic, oracle pool mean
76.2 px on held-out diag plus club), v14 adopted for reading,
all221 auto exact 21/221 per-point 76.6%, pristine30 auto portrait
21.7% and fisheye 43.8% per-point collapse, manual default stays.

Definitions, frozen:
- Corner error: mean per-corner px, minimized over perimeter
  rotations, matching iter11 to iter14. Reported in equivalent px
  at 704 px long side (error scaled by 704 / max(W, H)) so portrait
  and landscape scenes are comparable to iter14 numbers.
- Catastrophic: equivalent error over 100 px. Good: under 50 px.
- Target variants: diagonal, portrait, fisheye, small, club.
- Harm controls: non-board clutter, chess or checker pattern,
  partial board (a field corner outside the frame or at least 35%
  of the board occluded), double-board or wrong-quad scenes. Any
  gate accept on a harm control is a catastrophic false accept.
- Gate thresholds (presence score, peak score, geometry validity)
  are selected on a development split only, then frozen before any
  held-out evaluation. Held-out synthetic scenes use seeds and
  parameter shifts never trained on. A cross-renderer held-out set
  (iter9 case-board renderer with iter14 variant quads, fresh
  indices never used in iter14) is reported separately and is part
  of the bar, so same-renderer numbers alone cannot pass it.

Adoption bar. Recommend prefill behind per-corner confirmation
only if ALL of the following hold on held-out data:
1. Target variants pooled, ungated detector: mean equivalent
   error at most 35 px, catastrophic rate at most 5%, within-50
   rate at least 70%. This must beat the iter14 oracle pool
   (76.2 px mean, 4/40 catastrophic, 5/40 within 50) by a wide
   margin, since candidate generation was the bottleneck.
2. Target variants pooled, gated: accept rate at least 50%,
   accepted mean equivalent error at most 25 px, accepted
   catastrophic count exactly 0.
3. Harm controls held-out: catastrophic false accepts exactly 0,
   and total accepts exactly 0.
4. Cross-renderer held-out diag plus club plus sideon: ungated
   mean equivalent error at most 50 px, catastrophic rate at most
   10%, gated catastrophic accepts exactly 0 including its endon
   and lowangle harm variants.
5. No target variant individually has gated catastrophic accepts,
   and no target variant ungated catastrophic rate exceeds 15%.

If any count fails: reject as prefill, manual default stays
exactly as iter12 to iter14 specified, detector may at most be
reported as a candidate-ranking or warn feature behind
confirmation with no accept authority. Thresholds are not
re-tuned after held-out results are seen.

## Method

Renderer: new fast custom simulator in sim15.py, written for this
iteration because the iter9 renderer is too slow for direct
detector training on shared CPU. Board plane with case, trays,
rails, point triangles, bar band, checker stacks, dice, warped by
homography into room scenes with wall, table, floor, clutter,
chairs, people silhouettes, clocks, overlay panels, hand
occluders, glare, vignette, blur, noise and JPEG degradation.
Themes randomized broadly. Geometry variants: diag (long axis
13 to 47 degrees), portrait (portrait canvas, long axis near
vertical plus or minus 27 degrees), fisheye (diag, portrait, club,
sideon or small geometry plus radial barrel distortion, corner
positions transformed analytically), small (long side 0.30 to 0.50
of canvas), club (board filling, far edge 0.62 to 0.86 of near,
2 to 11 degrees), plus sideon, overhead, endon, lowangle and
broadcast controls. Harm negatives with presence label 0:
nonboard clutter, chess board, partial board (corner outside the
frame or at least 55% occluder over the board center), double
board, stretched board (wrong aspect). Held-out split shifts diag
and club angle bases by plus 3 degrees and fisheye strength by
plus 0.08.

Data: train 9300 scenes (target variants 1100 each, controls 400
each, harm 360 each), dev 1300, held-out 2200 (target 240 each,
controls 80 each, harm 120 each). Seeds disjoint by split
(1700000, 1800000, 1900000 bases). No real labels in training.
Pristine30, pristine38 and all221 were not read.

Model: QuadNet in model15.py, 194,978 parameters. Input letterboxed
to 160 then resized to 96 square. Small CNN encoder (channels
12, 24, 48, 72) with decoder skip to a stride-4 unordered corner
heatmap (24x24) plus a board-presence logit from global pooling.
Corners extracted by greedy peak NMS (radius 3 cells) with sub-cell
centroid refinement, ordered by angle around centroid. Unordered
heatmap avoids canonical corner assignment under board symmetry;
orientation is left to per-corner confirmation, as in iter14.
Gate: accept only if presence at least T, minimum peak score at
least S, and quad geometry valid (convex, area fraction, edge
ratios, in frame). T and S selected on dev only, frozen in
gate-config-iter15.json before held-out evaluation: T 0.92,
S 0.55, dev harm accepts 0/400, dev target accept 451/600 at
accepted mean 10.8 eq px.

Training: torch 2.14.0+cpu in ~/workspace/venvs/midscene-vlm,
AdamW lr 0.003 OneCycle, batch 48, 9 epochs, augmentation flip,
small affine, color jitter. Checkpoint selected on dev score
(target mean error plus 200 times harm false-positive rate at
0.5): epoch 7, dev target mean 11.78 eq px, catastrophic 0/600,
harm FP 5.75% at presence 0.5. Timing note, disclosed: two
earlier runs were killed before any held-out look, one for CPU
time at 160 input with a larger model, one after finding the
focal loss had zero positive cells on resized gaussian targets;
the final run uses weighted soft BCE on sigma-1-cell gaussians
at the 24 grid. No held-out, cross-renderer or real result
informed those changes; dev numbers only.

Cross-renderer held-out: iter9 case-board renderer with iter14
variant quads at fresh indices 200 to 215 (never used in iter14),
16 per variant, plus iter9 portrait_endon n=32 and fisheye
distorted iter9 sideon n=32. This renderer family was never
trained on. Real check-only slice: iter11 corner-labeled n=20,
development-set, used in iter11 to iter14, evaluated once with
the frozen gate, never tuned on.

## Metrics

Equivalent px at 704 long side. Catastrophic over 100, good
under 50. Synthetic numbers are not real accuracy.

Held-out sim, own renderer, frozen gate:

| variant | n | ungated mean | ungated cat | within50 | accept | accepted mean | accepted cat |
|---|---|---|---|---|---|---|---|
| diag | 240 | 12.0 | 1 | 238 | 187 | 10.6 | 0 |
| portrait | 240 | 15.0 | 2 | 237 | 201 | 12.4 | 0 |
| fisheye | 240 | 12.6 | 1 | 239 | 203 | 11.0 | 0 |
| small | 240 | 13.8 | 1 | 236 | 156 | 11.3 | 0 |
| club | 240 | 10.1 | 0 | 240 | 209 | 9.7 | 0 |
| target pooled | 1200 | 12.7 | 5 | 1190 | 956 | 11.0 | 0 |
| controls pooled | 400 | 12.1 | 2 | 398 | 293 | 10.6 | 0 |
| harm pooled | 600 | n/a | n/a | n/a | 1 | n/a | 1 false accept |

The single harm false accept is a partial-board scene, seed
2020118, presence 0.979, peak min 0.644, geometry valid. Chess,
nonboard, double and stretched harm variants accepted 0/120 each;
partial accepted 1/120. Lowangle control accept rate is low
(22/80) because presence stays under threshold on strongly
foreshortened boards; accepted lowangle mean is 12.2 with 0
catastrophic, so the gate declines rather than misleads there.

Cross-renderer held-out, frozen gate:

| variant | n | ungated mean | ungated cat | within50 | accept | accepted mean | accepted cat |
|---|---|---|---|---|---|---|---|
| cross diag15 | 16 | 11.3 | 0 | 16 | 9 | 10.6 | 0 |
| cross diag28 | 16 | 10.1 | 0 | 16 | 13 | 10.6 | 0 |
| cross diag42 | 16 | 10.0 | 0 | 16 | 16 | 10.0 | 0 |
| cross diag_small | 16 | 12.8 | 0 | 16 | 10 | 11.6 | 0 |
| cross club_persp | 16 | 11.1 | 0 | 16 | 15 | 11.0 | 0 |
| cross sideon | 16 | 14.9 | 0 | 16 | 9 | 14.0 | 0 |
| diag+club+sideon pooled | 96 | 11.7 | 0 | 96 | 72 | 11.1 | 0 |
| cross endon (harm) | 16 | 58.0 | 4 | 9 | 7 | 23.7 | 0 |
| cross lowangle (harm) | 16 | 12.3 | 0 | 16 | 8 | 9.1 | 0 |
| cross portrait | 32 | 59.6 | 7 | 19 | 4 | 15.8 | 0 |
| cross fisheye | 32 | 12.3 | 0 | 32 | 30 | 12.5 | 0 |

Cross-renderer diagonal and club transfer is strong, which says
the detector learned board geometry rather than only its own
renderer texture. Cross portrait and cross endon are weak
ungated (means 59.6 and 58.0, catastrophic 7/32 and 4/16); the
gate declines most of them and accepted catastrophic stays 0,
but accept rate there is too low to help portrait or end-on
prefill. The iter9 portrait geometry (near edge at bottom,
canonical rotation) differs from this iteration portrait mix,
and that gap is real.

Versus iter14: held-out diag plus club ungated mean 11.1 eq px,
catastrophic 1/480, within50 478/480, gate accept 396/480 at
accepted mean 10.1, versus iter14 oracle pool 76.2 px mean,
4/40 catastrophic, 5/40 within 50, and frozen gate accept 1/40
diag plus club with harm accepts 2/16 both catastrophic.
Candidate generation is no longer the bottleneck in simulation;
the direct detector produces good quads at high rate on both
renderers for diagonal and club geometry. Harm behavior is far
better than iter14 (1/600 versus 2/16) but not zero.

Real frames, development-set, check-only, frozen gate: accept
0/20, catastrophic accepted 0. Ungated mean 247.2 eq px,
catastrophic 16/20. By mode: landscape diagonal n=7 mean 318.8
catastrophic 7/7, portrait diagonal n=1 error 285.0, endon n=8
catastrophic 8/8, sideon n=4 mean 28.2 catastrophic 0/4
within50 4/4. Presence on real diagonal and endon frames is near
zero (mostly under 0.04) and peak scores are tiny, so the gate
declines everything, which is safe and useless. These are mostly
small street boards in room scenes, far from both simulators.
The sim-to-real gap for diagonal geometry remains the central
blocker, exactly as iter11, iter12 and iter14 found; this
iteration does not move real diagonal detection, and no real
accuracy is claimed from the synthetic numbers. Sideon real
ungated error 28.2 eq px is in line with prior side-on behavior
but gate presence is too low to accept any of the 4.

## Bar verdict and decision

1. Target pooled ungated: mean 12.7 (bar at most 35), catastrophic
   5/1200 = 0.4% (bar at most 5%), within50 1190/1200 = 99.2%
   (bar at least 70%). PASS.
2. Target pooled gated: accept 956/1200 = 79.7% (bar at least
   50%), accepted mean 11.0 (bar at most 25), accepted
   catastrophic 0. PASS.
3. Harm held-out: false accepts 1/600, total accepts 1. Bar
   requires exactly 0. FAIL.
4. Cross-renderer diag plus club plus sideon: ungated mean 11.7
   (bar at most 50), catastrophic 0/96 (bar at most 10%), gated
   catastrophic 0 including endon and lowangle. PASS.
5. Per target variant gated catastrophic 0 everywhere, worst
   ungated catastrophic rate portrait 2/240 = 0.8% (bar at most
   15%). PASS.

Decision: REJECT as prefill. The pre-registered bar fails on
count 3, and thresholds are not re-tuned after held-out results.
Manual-corner default routing stays exactly as iter12 to iter14
specified for diagonal, landscape, end-on and portrait, with
mandatory Board/Photo review and per-corner confirmation. The
real development-set check independently supports rejection:
gate accepts 0/20 real frames and ungated diagonal is 8/8
catastrophic there.

Adopt as next-iteration starting point, with no accept authority:
the direct heatmap detector design, the sim variant suite
including harm negatives, and the cross-renderer evaluation
protocol. Candidate generation in simulation is solved to a
degree the classical pool never approached; what remains is
harm-control perfection, cross portrait and endon geometry, and
above all sim-to-real transfer for small diagonal street and
club boards.

Next steps:
1. Harder partial-board negatives (the one false accept class):
   more partial variants in training, especially occluder and
   corner-outside cases that still show three clean corners, and
   a presence head trained with higher weight or a separate
   partial-versus-full classifier. Select any new gate on dev
   only and re-run a fresh held-out harm set; do not tune on
   seed 2020118 or this held-out split.
2. Sim-to-real: renderer realism for street and club photos
   (wood boards, outdoor light, people around the board, small
   board in frame, phone photo noise and motion blur), plus
   training geometry matched to iter9 portrait and endon
   conventions. Real diagonal corner-labeled data outside
   pristine sets is still missing and still needed.
3. Larger input or a refinement stage for cross portrait and
   endon, where ungated error is 3 to 5 times the diagonal
   slices. CPU budget permitting, 128 input with the fixed loss
   is the first knob.
4. Downstream reading check only after a detector passes the
   full bar including harm zero and shows non-degenerate
   presence on real development-set diagonal frames.

## Artifacts and reproduction

All in ~/workspace/board-vision-sim-loop/iter15-corners/:
- RESULTS-corners-iter15.md: this file, bar pre-registered
  before training or evaluation.
- sim15.py: renderer, variants, harm controls, fisheye, letterbox.
- gen_data15.py: train, dev, held-out generation, disjoint seeds.
- resize96.py, regen_heat24.py: 96px train images and 24-grid
  heatmap targets.
- model15.py: QuadNet, peak extraction, ordering, geometry gate.
- train15.py: training, dev checkpoint selection.
- eval15.py: dev gate selection, freeze, held-out, cross-renderer
  and real check-only evaluation, in that order.
- model-iter15-best.pt: selected checkpoint, epoch 7, 787 KB.
- model-iter15-final.pt: epoch 8 weights.
- gate-config-iter15.json: frozen gate, presence 0.92, peak 0.55.
- metrics-corners-iter15.json, per-scene-iter15.jsonl: all metrics
  and per-scene records including the harm false accept.
- train-log-iter15.json, train15.log, eval15.log, gen-data15.log.
- data-*.npy and data-*-meta.jsonl: generated sim datasets
  (about 1.1 GB, regenerable, not for commit).

Reproduction, from iter15-corners:
  python3 gen_data15.py
  python3 resize96.py
  python3 regen_heat24.py
  ~/workspace/venvs/midscene-vlm/bin/python train15.py --epochs 9 --batch 48 --lr 0.003
  ~/workspace/venvs/midscene-vlm/bin/python eval15.py

Nothing pushed, nothing merged, checkpoint, labels and manifest
untouched, ~/workspace/bmm untouched. Manual default unchanged.
