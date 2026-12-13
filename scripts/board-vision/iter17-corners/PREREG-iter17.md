# Iteration 17 corners pre-registration

Written 2026-12-12T23:14Z, before generating any iter17 data,
training, or evaluating anything in this iteration. No em dashes.
Work only in iter17-corners. Manual corners are product default.
Nothing pushed, checkpoint, labels and manifest untouched,
~/workspace/bmm untouched. Synthetic numbers are not real accuracy.

## Prior state taken as given

Iter15 quad detector rejected, harm 1/600. Iter16 rejected:
fresh held-out harm 1/1320, gated sim accept 111/1000, accepted
catastrophic 0, real development-set check accept 1/20, ungated
239.3 eq px, diagonal 7/7 catastrophic. Presence plus peak_min
gating has failed the exactly-0 harm bar twice. Iter16 next step:
rectified-board verification stage instead of a global presence
head, and real diagonal corner-labeled data outside pristine sets.
This iteration tries the verification stage. No new real diagonal
corner labels are created here (bounded CPU, parallel tracks);
the real check reuses the iter11 n=20 set, flagged
development-set, check-only, never tuned on. That reuse cannot
support adoption on real data by itself.

## Method, frozen

- Proposer: iter16 model-iter16-best.pt, unchanged, copied code
  sim16.py and model16.py into this directory. Its presence and
  peak scores are recorded for reporting but are NOT inputs to
  the verifier and NOT part of the gate.
- Verifier: small CNN on the rectified board. The predicted quad
  is canonicalized so the longer opposite-edge pair is horizontal,
  then warped from the native-resolution image to 120x96
  (field ratio 1.25). Scalar inputs are geometry only: log ratios
  of opposite edges, log long/short edge ratio, quad area
  fraction, minimum edge fraction of long image side. Output is
  one logit: complete correctly localized board (1) versus harm
  or mislocalized quad (0).
- Gate, frozen form: accept only if iter16 geometry_ok and
  verifier probability at least T. T is selected on the verifier
  dev split only (grid 0.50 to 0.9995), objective zero dev harm
  accepts and zero dev accepted catastrophic first, then highest
  dev target accept rate, then lowest accepted mean error. T is
  frozen in gate-config-iter17.json before any held-out or real
  evaluation. No re-tuning after held-out results.
- Data, all fresh seed bases never used in iter15 (1700000,
  1800000, 1900000) or iter16 (2700000, 2800000, 2900000,
  3900000, cross 3950000, 3960000): verifier train base 4300000,
  verifier dev base 4400000, fresh held-out base 4700000.
  Renderer sim16, split train for train and dev, split heldout
  for held-out. Seed is base plus variant index times 10000 plus
  scene index, variants in TARGET plus CONTROL plus HARM order.
- Counts: train target 400 each (2000), control 150 each (750),
  harm 300 each (3300), total 6050 scenes. Dev target 120 each
  (600), control 60 each (300), harm 90 each (990), total 1890.
  Held-out target 200 each (1000), control 60 each (300), harm
  120 each (1320), total 2620. Held-out harm n=1320 is fixed here.
- Verifier training examples: one rectified predicted-quad crop
  per train scene, label presence. Plus, for each positive train
  scene, one small-jitter crop (per-corner Gaussian sigma 1.5
  percent of image long side, label 1) and one large-perturbation
  crop (shift, scale about centroid, or one corner displaced,
  magnitude 8 to 25 percent of long side, label 0), so the
  verifier must reject mislocalized quads, not only harm scenes.
  Augmentation: random horizontal flip, vertical flip, color
  jitter, occasional grayscale. One training run: 10 epochs,
  batch 64, AdamW, lr 0.002, OneCycle, BCE with positive weight
  set from training label counts, torch threads 2.
- Checkpoint selection on dev only, each epoch: best dev gate
  under the frozen objective above. No held-out peeking.
- Definitions as iter16: corner error mean per-corner px
  minimized over perimeter rotations, equivalent px at 704 long
  side, catastrophic over 100 eq px, good under 50. Target,
  control and harm variant lists as sim16.
- Real check, once, after gate freeze: iter11 corner-labeled
  n=20, development-set, check-only. Rectify from native frames
  with the predicted quad. No pristine sets, no new sources.

## Adoption bar

Recommend adoption (coordinator decides) only if ALL hold:
1. Fresh held-out harm: false accepts exactly 0/1320.
2. Held-out sim target gated: accept at least 55 percent,
   accepted catastrophic exactly 0, accepted mean at most 20
   eq px.
3. Held-out sim target ungated: mean at most 30 eq px,
   catastrophic at most 5 percent, within-50 at least 85 percent.
4. No target variant gated catastrophic accepts, and no target
   variant ungated catastrophic rate over 15 percent.
5. Real development-set check-only: accept at least 5/20,
   accepted catastrophic exactly 0, ungated mean at most 150
   eq px.

If any fails: reject adoption, manual-corner default unchanged,
detector has no accept authority.

## Warn-only fallback bar, pre-registered

A decline/warn-only gate is an acceptable outcome. Recommend it
for coordinator consideration (still no accept authority, manual
default unchanged) only if: fresh held-out harm exactly 0/1320,
held-out sim target gated accept at least 30 percent, accepted
catastrophic exactly 0, and real development-set accepted
catastrophic exactly 0. Otherwise reject outright.
