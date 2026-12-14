# Iteration 17 corners: rectified-board verification stage

No em dashes. Nothing pushed, nothing merged, checkpoint, labels
and manifest untouched, ~/workspace/bmm untouched. Work only in
iter17-corners. Manual corners remain product default. Synthetic
numbers are not real accuracy. Real numbers are development-set,
check-only, flagged as such, never tuned on.

## Pre-registered bar

Full text in PREREG-iter17.md, written 2026-12-12T23:14Z before
generating iter17 data, training, or evaluating. Summary:
adoption only if ALL hold: (1) fresh held-out harm false accepts
exactly 0/1320; (2) held-out sim target gated accept at least
55 percent, accepted catastrophic exactly 0, accepted mean at
most 20 eq px; (3) ungated target mean at most 30 eq px,
catastrophic at most 5 percent, within-50 at least 85 percent;
(4) no target variant gated catastrophic, none ungated
catastrophic over 15 percent; (5) real development-set
check-only accept at least 5/20, accepted catastrophic 0,
ungated mean at most 150 eq px. Warn-only fallback only if harm
exactly 0/1320, sim gated accept at least 30 percent, accepted
catastrophic 0, real accepted catastrophic 0. Otherwise reject
outright. Gate form frozen: iter16 geometry_ok and verifier
probability at least T, T selected on dev only, frozen before
held-out generation and evaluation.

## Method

Proposer is the iter16 quad detector unchanged
(model-iter16-best.pt). Its presence and peak scores are recorded
but are not verifier inputs and not part of the gate, so this
tests rectified verification instead of the global presence head.
The predicted quad is canonicalized so the longer opposite-edge
pair is horizontal, warped from the native image to 120x96
(field ratio 1.25), and classified by a small CNN (196721
parameters) with 6 geometry-only scalar features (opposite-edge
log ratios, long/short log ratio, area fraction, min and max
edge fraction). No new real diagonal corner labels were created;
the real check reuses iter11 n=20, development-set, check-only.

Data, fresh seed bases never used in iter15 (1700000, 1800000,
1900000) or iter16 (2700000, 2800000, 2900000, 3900000, cross
3950000, 3960000): verifier train 4300000 (6050 scenes: target
400 each, control 150 each, harm 300 each), verifier dev 4400000
(1890 scenes), fresh held-out 4700000 (2620 scenes: target 200
each n=1000, control 60 each n=300, harm 120 each n=1320).
Renderer sim16 copied into this directory, split train for train
and dev, split heldout for held-out. Training examples: one
rectified predicted-quad crop per scene labeled by presence,
plus per positive scene one small-jitter label-1 crop (sigma 1.5
percent of long side) and one large-perturbation label-0 crop
(8 to 25 percent shift, scale, or one-corner displacement), so
mislocalized quads are explicit negatives. Total 11550 examples
(5500 positive, 6050 negative). Augmentation flips, color
jitter, occasional grayscale. Torch threads 2, render pool 2.

Two training runs, disclosed. Run 1 was exactly as
pre-registered (10 epochs, batch 64, AdamW lr 0.002 OneCycle,
BCE pos_weight 1.1). Best dev checkpoint epoch 2: dev gate at
dev harm 0/990 accepted only 22/600 targets (3.7 percent).
Dev diagnostics (dev only, held-out untouched at that point):
target verifier median 0.732, harm median 0.034, but occluded
harm median 0.302 with p90 0.845 and max 0.977, so the
threshold that zeroes dev harm also rejects nearly all true
boards. Run 1 was rejected on dev evidence alone and never
evaluated on held-out. Run 2 changed training only, still on
dev evidence, held-out still untouched and ungenerated: hard
harm variants (occluded, rectlike, broadcast_panel, cropped,
partial, double, stretched) weighted 4.0, other harm 1.5,
perturbed negatives 0.4, 14 epochs, lr 0.0015. Best dev
checkpoint epoch 1. Gate selected on dev only and frozen in
gate-config-iter17.json before held-out generation: verifier at
least 0.85 and geometry_ok; dev harm accepts 0/990, dev target
accept 20/600 (3.3 percent), dev accepted mean 7.4 eq px,
dev accepted catastrophic 0. The bar itself is unchanged.
Thresholds were not re-tuned after held-out results.

## Metrics

Equivalent px at 704 long side. Catastrophic over 100, good
under 50. Run 2, frozen gate, fresh held-out seed base 4700000.

Held-out sim target pooled (n=1000): ungated mean 14.2 eq px,
median 11.1, catastrophic 4/1000, within50 975/1000. Gated
accept 19/1000 (1.9 percent), accepted mean 8.1 eq px,
accepted catastrophic 0.

| variant | n | ungated mean | ungated cat | accept | accepted mean | verifier median |
|---|---|---|---|---|---|---|
| diag | 200 | 14.8 | 0 | 5 | 8.0 | 0.705 |
| portrait | 200 | 15.6 | 2 | 3 | 6.1 | 0.678 |
| fisheye | 200 | 13.4 | 0 | 3 | 9.3 | 0.674 |
| small | 200 | 14.3 | 1 | 1 | 11.1 | 0.680 |
| club | 200 | 13.1 | 1 | 7 | 8.1 | 0.711 |

Controls pooled (n=300): ungated mean 14.1 eq px, catastrophic
2/300, gated accept 10/300, accepted mean 7.4, accepted
catastrophic 0.

Fresh held-out harm controls (n=1320, 11 variants times 120):
false accepts 1/1320. The single accept is an occluded scene,
seed 4840023, verifier 0.854, proposer presence 0.960, peak_min
0.466, geometry valid. All other harm variants accepted 0/120
each. Harm verifier median 0.039, but occluded harm median
0.458, far above every other harm variant (next highest double
0.086). Target verifier median is only 0.687 with p90 0.805, so
the occluded tail and the positive bulk overlap: any threshold
that zeroes occluded harm on dev leaves almost no positives
above it. This is the same label tension iter16 named: positive
scenes carry foreground occlusion, and an occluded board
rectifies to a mostly valid board, so completeness is weakly
visible in the rectified crop alone at this resolution and
training scale.

Real frames, development-set, check-only, frozen gate: accept
0/20, accepted catastrophic 0 (vacuous). Ungated mean 239.3
eq px, catastrophic 16/20, within50 4/20, identical proposer
geometry to iter16 as expected. By mode: landscape diagonal
n=7 mean 307.6 catastrophic 7/7 verifier median 0.047, portrait
diagonal n=1 error 275.2, endon n=8 catastrophic 8/8, sideon
n=4 mean 29.5 catastrophic 0/4 verifier median 0.508, accept
0/4. The verifier does decline the catastrophic real quads
(real verifier median 0.048), which is the desired warn
behavior, but it also declines every usable real frame. No real
accuracy is claimed from synthetic numbers, and no new real
diagonal corner-labeled data outside pristine sets was obtained
in this iteration.

Versus iter16: harm false accepts 1/1320 in both, but gated
accept fell from 111/1000 to 19/1000 and real accept from 1/20
to 0/20. Rectified verification as implemented here is worse
than presence plus peak_min gating on accept rate at the same
harm count. The exactly-0 harm bar at useful accept rate has
now failed three times: iter15 1/600 at accept 956/1200, iter16
1/1320 at accept 111/1000, iter17 1/1320 at accept 19/1000.

## Bar verdict and decision

1. Fresh held-out harm: 1/1320. Bar requires exactly 0. FAIL.
2. Target gated: accept 19/1000 = 1.9 percent (bar at least
   55 percent), accepted mean 8.1 (bar at most 20), accepted
   catastrophic 0. FAIL on accept rate.
3. Target ungated: mean 14.2 (bar at most 30), catastrophic
   4/1000 = 0.4 percent (bar at most 5 percent), within50
   975/1000 = 97.5 percent (bar at least 85 percent). PASS.
4. Per target variant gated catastrophic 0 everywhere, worst
   ungated catastrophic rate 2/200 = 1.0 percent (bar at most
   15 percent). PASS.
5. Real development-set check-only: accept 0/20 (bar at least
   5/20), accepted catastrophic 0, ungated mean 239.3 (bar at
   most 150). FAIL.
Warn-only fallback: harm is not exactly 0 and sim accept 1.9
percent is below 30 percent. FAIL.

Decision: REJECT adoption and reject warn-only. Manual-corner
default routing stays exactly as before, with mandatory
Board/Photo review and per-corner confirmation. The detector
and verifier have no accept authority and are not recommended
even as prefill or warn gate.

Next steps:
1. Occlusion is the binding harm class in every gate design so
   far. Remove the label tension first: positives must not have
   foreground occlusion over field corners or edges, or
   occluded-corner positives must be labeled harm. Without that,
   occluded harm and true boards are not separable in principle.
2. If verification is retried, it needs corner and edge patch
   checks at native resolution plus the full-frame context, not
   only a 120x96 rectified crop, and much more occluded and
   partial training data. A single global completeness score on
   the rectified board repeats the presence-head failure.
3. Sim-to-real diagonal and endon remains the central blocker,
   unchanged: ungated real mean 239.3 eq px, diagonal 7/7
   catastrophic (plus portrait diagonal 1/1). Real diagonal
   corner-labeled data outside pristine sets is still missing
   and still needed; no gate can accept quads the proposer does
   not produce.
4. Consider whether exactly-0 harm on n=1320 with useful accept
   is reachable at all with a learned gate, or whether manual
   corners with detector prefill under mandatory review (no
   accept authority, user confirms every corner) is the honest
   product shape.

## Artifacts and reproduction

All in ~/workspace/board-vision-sim-loop/iter17-corners/:
- PREREG-iter17.md: bar pre-registered before data or training.
- RESULTS-corners-iter17.md: this file.
- sim16.py, model16.py: copied unchanged from iter16-corners.
- common17.py: proposer prediction, canonical rectification,
  geometry features.
- gen17.py: fresh-seed scene generation and rectified datasets.
- verifier17.py, gate17.py, train17.py, eval17.py: verifier
  model, dev gate selection, training (run 2 via --run2),
  frozen-order evaluation.
- verifier-iter17-best.pt: run 2 selected checkpoint, epoch 1.
- verifier-run1-best.pt, train-log-run1.json, train17-run1.log:
  rejected run 1. train-log-iter17.json, train17-run2.log: run 2.
- gate-config-iter17.json: frozen gate, verifier at least 0.85.
- metrics-corners-iter17.json, per-scene-iter17.jsonl: metrics
  and per-scene records including the harm false accept.
- rect-*-images.npy, rect-*-feats.npy, rect-*-meta.jsonl:
  generated rectified datasets (about 530 MB, regenerable, not
  for commit). gen-*.log, eval-*.log: run logs.

Reproduction, from iter17-corners:
  OMP_NUM_THREADS=2 ~/workspace/venvs/midscene-vlm/bin/python gen17.py --only train
  OMP_NUM_THREADS=2 ~/workspace/venvs/midscene-vlm/bin/python gen17.py --only dev
  OMP_NUM_THREADS=2 ~/workspace/venvs/midscene-vlm/bin/python train17.py --run2
  OMP_NUM_THREADS=2 ~/workspace/venvs/midscene-vlm/bin/python eval17.py --phase dev
  OMP_NUM_THREADS=2 ~/workspace/venvs/midscene-vlm/bin/python gen17.py --only heldout
  OMP_NUM_THREADS=2 ~/workspace/venvs/midscene-vlm/bin/python eval17.py --phase heldout

Nothing pushed, nothing merged, checkpoint, labels and manifest
untouched. Manual default unchanged.
