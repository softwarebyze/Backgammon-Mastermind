# Iteration 16 corners: harder negatives, realism, direct quad detector

No em dashes. Nothing pushed, nothing merged, checkpoint, labels
and manifest untouched. Work only in iter16-corners. Frames local
only. Manual-corner default routing unchanged unless every bar
below passes, and even then this worker only recommends; the
coordinator decides. Pristine32 and any new real sources are not
used. Synthetic numbers are not real accuracy. Any real-frame
number is development-set, check-only, flagged as such, and is
never tuned on.

## Pre-registered bar (written before any training or evaluation)

Written 2026-12-12T21:49Z, before generating iter16 data,
training, or evaluating anything in this iteration. Prior state
taken as given from RESULTS-corners-iter15.md: iter15 direct quad
detector rejected; held-out sim gated accept 956/1200, accepted
mean 11.0 eq px, accepted catastrophic 0; harm controls 1/600
false accept (partial board), failing the exactly-0 harm bar;
real development-set check accept 0/20, ungated 247.2 eq px,
diagonal 8/8 catastrophic. Manual corner default unchanged.

Definitions, frozen:
- Corner error: mean per-corner px, minimized over perimeter
  rotations, as iter11 to iter15. Reported in equivalent px at
  704 px long side (error scaled by 704 / max(W, H)).
- Catastrophic: equivalent error over 100 px. Good: under 50 px.
- Target variants: diag, portrait, fisheye, small, club.
  Controls (reported, not in the adoption bar): sideon, overhead,
  endon, lowangle, broadcast.
- Harm variants (presence label 0, any gate accept is a false
  accept): nonboard, chess, partial, cropped, occluded,
  rectlike, tray, tabletop, broadcast_panel, double, stretched.
  Partial means a field corner outside the frame or a corner or
  edge occluded while three corners may still be clean. Cropped
  means the board is cut by the frame edge or zoomed so part of
  the field is missing. Rectlike means board-like rectangles
  (empty case, wrong point count, half board, rug, screen, frame,
  book). Tray means checker or dice trays. Tabletop means a bare
  perspective table rectangle with objects. Broadcast_panel means
  overlay or score panels, a flat graphic board inset, or a small
  picture-in-picture board, with no full physical board.
- Splits use disjoint seed bases never used in iter15: train
  2700000, dev 2800000, held-out 2900000. Held-out harm scenes
  are fresh: new seeds and scenes, not used in training or in
  gate tuning. Held-out harm n is fixed here at 11 variants times
  120, n=1320. Held-out target n is 5 times 200, n=1000.
  Held-out controls n is 5 times 60, n=300.
- Gate: accept only if presence at least T, minimum peak score
  at least S, and quad geometry valid under the iter16 geometry
  rules (convex, area fraction, edge ratios, and all four
  corners inside the frame within 1 percent tolerance, since a
  complete board must be in frame). T and S are selected on the
  dev split only, then frozen in gate-config-iter16.json before
  any held-out evaluation. Thresholds are not re-tuned after
  held-out results are seen. The real development-set check is
  run once, after the gate is frozen, check-only.
- Checkpoint selection uses the dev split only.

Adoption bar. Recommend (coordinator decides) only if ALL hold:
1. Held-out sim target pooled, ungated: mean equivalent error
   at most 30 px, catastrophic rate at most 5%, within-50 rate
   at least 85%.
2. Held-out sim target pooled, gated: accept rate at least 55%,
   accepted mean equivalent error at most 20 px, accepted
   catastrophic count exactly 0.
3. Fresh held-out harm controls: false accepts exactly 0/1320.
   No per-variant exception.
4. No target variant individually has gated catastrophic
   accepts, and no target variant ungated catastrophic rate
   exceeds 15%.
5. Real development-set check-only (iter11 corner-labeled n=20,
   development-set, not tuned on, no pristine32, no new
   sources): materially better than iter15 0/20 accept, defined
   here as accept at least 5/20, accepted catastrophic exactly
   0, and ungated mean equivalent error at most 150 px (iter15:
   247.2).

If any count fails: reject, manual-corner default stays exactly
as before, detector has no accept authority. Even if all pass,
this worker only recommends; the coordinator decides.

## Method

Renderer sim16.py, adapted from sim15.py. Harder harm negatives,
11 variants: nonboard, chess, partial (corner just outside the
frame, three clean corners), cropped (zoomed or shifted so the
frame cuts the field), occluded (one corner, one edge, or the
center covered by a person, panel or table), rectlike (empty
case, wrong point count 3/4/5/8/10, no bar, half board, rug,
screen, picture frame, book, playing mat), tray (checker and
dice trays with compartments), tabletop (bare perspective wood
table with legs and objects), broadcast_panel (score panels,
player windows, flat graphic board inset, or a panel covering a
board corner), double, stretched. Heatmap targets for partial,
cropped and occluded scenes mark only the visible corners, while
presence label 0 teaches incompleteness.

Renderer realism aimed at real diagonal and portrait views: wood
street and club board themes, wood grain and wear on the field,
outdoor scenes (sky, buildings, pavement or grass, dappled tree
shadow, table polygon), people torsos cropped by the frame edges,
cups and bottles, hard shadow bands, motion blur, stronger noise,
color cast, portrait phone canvases including 9:16, diagonal
boards on portrait canvases, smaller and off-center boards, wider
portrait tilt. Positives still receive light foreground occlusion
(hands, clocks, people at edges), which is a known label tension
against the occluded harm class, noted below.

Data: train 10130 scenes (target 750 each, controls 220 each,
harm 480 each), dev 1890 (target 120, controls 60, harm 90
each). Seed bases train 2700000, dev 2800000, disjoint from
iter15. No real labels in training. Pristine32 and new sources
were not read.

Model model16.py: iter15 QuadNet heatmap detector with a spatial
completeness presence head (conv plus flatten of the 6x6 encoder
output at 96 input, so where board evidence sits is visible to
the head), 289562 parameters. Encoder, decoder and heat head
initialize from the iter15 best checkpoint; the presence head is
new. Geometry gate tightened: all four corners inside the frame
within 1 percent tolerance, area fraction 0.03 to 0.92, edge
ratio at most 3.1.

Two training runs, disclosed. Run 1 (7 epochs, lr 0.0015, focal
presence loss, harm weight 2.5, coefficient 2.0) was rejected on
dev evidence alone: dev presence collapsed (positive median about
0.68), and the best dev gate at dev harm zero accepted only
0.2 percent of dev targets. Its held-out look (seed base
2900000, as pre-registered) is recorded in metrics-run1.json and
not used further: target accept 7/1000, harm 0/1320 by rejecting
nearly everything, real development-set accept 0/20. Run 2
changed only training loss and selection, on dev evidence: plain
BCE presence, harm weight 1.25, coefficient 1.0, no presence
dropout, harm scenes weighted 1.6 in heat loss, checkpoint
selected by dev target mean plus 150 times one minus the best
dev gate accept rate at dev harm zero plus 100 times dev target
catastrophic rate. Run 2 trained 10 epochs, lr 0.002, batch 48,
AdamW OneCycle, augmentation flip, small affine, color jitter,
cast, occasional grayscale, noise. Best checkpoint epoch 9: dev
target mean 15.25 eq px, dev target catastrophic 0.0117, dev
best gate accept at dev harm zero 12.5 percent. Because run 1
had already consumed the pre-registered held-out seed base, run
2 used a fresh held-out set, seed base 3900000, same counts and
variants, harm n=1320, not used in training or gate tuning. The
bar itself is unchanged. Gate selected on dev only and frozen in
gate-config-iter16.json before run 2 held-out evaluation:
presence at least 0.96, peak_min at least 0.55, geometry valid;
dev harm accepts 0/990, dev target accept 75/600 at accepted
mean 9.1 eq px. Cross-renderer check (not in the bar): iter9
renderer with iter14 variant quads at fresh indices 400 to 415,
plus iter9 portrait and fisheye sideon at fresh seeds. Real
check-only: iter11 corner-labeled n=20, development-set, run
once after the gate froze, never tuned on.

## Metrics

Equivalent px at 704 long side. Catastrophic over 100, good
under 50. Synthetic numbers are not real accuracy. Run 2, frozen
gate, fresh held-out seed base 3900000.

Held-out sim target pooled (n=1000): ungated mean 14.1 eq px,
median 10.6, catastrophic 7/1000, within50 986/1000. Gated
accept 111/1000 (11.1 percent), accepted mean 8.5 eq px,
accepted catastrophic 0.

| variant | n | ungated mean | ungated cat | accept | accepted mean | accepted cat |
|---|---|---|---|---|---|---|
| diag | 200 | 13.5 | 1 | 13 | 8.1 | 0 |
| portrait | 200 | 15.8 | 1 | 20 | 10.7 | 0 |
| fisheye | 200 | 14.4 | 1 | 24 | 8.2 | 0 |
| small | 200 | 14.4 | 2 | 34 | 8.3 | 0 |
| club | 200 | 12.3 | 2 | 20 | 7.2 | 0 |

Controls pooled (n=300): accept 33/300, accepted catastrophic 0.
Sideon ungated mean 10.7, endon 18.0, lowangle 20.8, overhead
17.3, broadcast 11.8.

Fresh held-out harm controls (n=1320, 11 variants times 120):
false accepts 1/1320. The single accept is a rectlike scene,
seed 4050018, presence 0.983, peak_min 0.613, geometry valid.
All other harm variants accepted 0/120 each, including partial,
cropped, occluded, tray, tabletop and broadcast_panel, the
classes iter15 lacked or failed on. Dev diagnostics explain the
tradeoff: occluded dev presence median 0.406 with p90 0.947, and
positive peak_min median about 0.49 to 0.52, so the peak
threshold that keeps dev harm at zero (0.55) also rejects most
true boards. At dev presence 0.85 and peak 0.40, dev target
accept would be 443/600 but dev harm accepts 26/990, mostly
occluded. Presence and peak space does not separate complete
from occluded boards well enough for exactly-0 harm at useful
accept rate with this head.

Cross-renderer check-only, frozen gate: diag plus club plus
sideon pooled ungated mean 12.2 eq px, catastrophic 0/96,
within50 96/96, accept 6/96, accepted mean 7.3, accepted
catastrophic 0. Cross portrait ungated mean 25.0, catastrophic
1/32. Cross endon ungated mean 50.1, catastrophic 3/16. Ungated
geometry transfer remains strong; the gate, not the quad, is the
bottleneck.

Real frames, development-set, check-only, frozen gate: accept
1/20, accepted mean 16.3 eq px, accepted catastrophic 0.
Ungated mean 239.3 eq px, catastrophic 16/20, within50 4/20.
By mode: landscape diagonal n=7 mean 307.6 catastrophic 7/7
accept 0, portrait diagonal n=1 error 275.2, endon n=8
catastrophic 8/8 accept 0, sideon n=4 mean 29.5 catastrophic
0/4 accept 1/4. Presence on real diagonal and endon frames is
near zero, as in iter15. The one accept is a sideon frame. This
is not materially better than iter15 0/20 in any useful sense:
diagonal and endon real detection did not move, and no real
accuracy is claimed from the synthetic numbers.

Versus iter15: ungated sim geometry is comparable on a harder
renderer (14.1 versus 12.7 eq px target mean), and the new harm
classes (cropped, occluded, tray, tabletop, broadcast_panel,
partial) accepted 0/720 held-out. But the gate tradeoff is far
worse: accept 111/1000 at harm 1/1320, versus iter15 accept
956/1200 at harm 1/600. Harder negatives plus a new presence
head bought harm-class coverage at the cost of accept rate, and
still did not reach exactly 0. The exactly-0 harm bar at useful
accept rate is not met by presence plus peak_min gating on this
architecture.

## Bar verdict and decision

1. Target pooled ungated: mean 14.1 (bar at most 30),
   catastrophic 7/1000 = 0.7 percent (bar at most 5 percent),
   within50 986/1000 = 98.6 percent (bar at least 85 percent).
   PASS.
2. Target pooled gated: accept 111/1000 = 11.1 percent (bar at
   least 55 percent), accepted mean 8.5 (bar at most 20),
   accepted catastrophic 0. FAIL on accept rate.
3. Fresh held-out harm: false accepts 1/1320. Bar requires
   exactly 0. FAIL.
4. Per target variant gated catastrophic 0 everywhere, worst
   ungated catastrophic rate 2/200 = 1.0 percent (bar at most
   15 percent). PASS.
5. Real development-set check-only: accept 1/20 (bar at least
   5/20), accepted catastrophic 0, ungated mean 239.3 (bar at
   most 150). FAIL.

Decision: REJECT. Manual-corner default routing stays exactly
as before, with mandatory Board/Photo review and per-corner
confirmation. The detector has no accept authority and is not
recommended even as prefill. Thresholds were not re-tuned after
held-out results.

Next steps:
1. Remove the label tension: positives must not have foreground
   occlusion over field corners, or occluded-corner positives
   should be labeled harm. The current mix teaches that a covered
   corner can still be presence 1, which caps occluded harm
   separation.
2. Add a verification stage instead of a global presence head:
   crop the predicted quad, warp to board plane, and classify
   completeness and point pattern on the rectified board, plus
   per-corner patch checks. Presence plus peak_min has now
   failed the exactly-0 bar twice (iter15 1/600, iter16 1/1320)
   at very different accept rates.
3. Peak calibration: positive peak_min median about 0.5 makes
   peak thresholds brittle. Stronger positive heat weight or a
   separate corner-confidence head, selected on dev gated
   separability as in run 2.
4. Sim-to-real diagonal and endon remains the central blocker,
   unchanged by renderer realism here. Real diagonal
   corner-labeled data outside pristine sets is still missing
   and still needed; synthetic realism alone is not closing it.

## Artifacts and reproduction

All in ~/workspace/board-vision-sim-loop/iter16-corners/:
- RESULTS-corners-iter16.md: this file, bar pre-registered
  before training or evaluation.
- sim16.py: renderer, harder harm variants, realism, letterbox.
- gen_data16.py: train, dev, held-out generation, disjoint
  seeds; run 2 held-out regenerated with --heldout-base 3900000.
- model16.py: QuadNet with spatial completeness head, peak
  extraction, ordering, tightened geometry gate.
- train16.py: fine-tune from iter15, dev checkpoint selection.
- eval16.py: dev gate selection, freeze, held-out,
  cross-renderer and real check-only evaluation, in that order.
- model-iter16-best.pt: run 2 selected checkpoint, epoch 9.
- model-iter16-final.pt: run 2 epoch 9 weights.
- gate-config-iter16.json: frozen run 2 gate, presence 0.96,
  peak 0.55, selected on dev only.
- metrics-corners-iter16.json, per-scene-iter16.jsonl: run 2
  metrics and per-scene records including the harm false accept.
- metrics-run1.json, gate-config-run1.json, per-scene-run1.jsonl,
  train-log-run1.json, model-run1-best.pt: rejected run 1.
- train-log-iter16.json, train16.log, train16-run2.log,
  eval16.log, eval16-run2.log, gen-data16.log,
  gen-heldout-run2.log.
- data-*.npy and data-*-meta.jsonl: generated sim datasets
  (about 600 MB, regenerable, not for commit).

Reproduction, from iter16-corners:
  python3 gen_data16.py
  python3 gen_data16.py --only heldout --heldout-base 3900000
  ~/workspace/venvs/midscene-vlm/bin/python train16.py --epochs 10 --batch 48 --lr 0.002
  ~/workspace/venvs/midscene-vlm/bin/python eval16.py

Nothing pushed, nothing merged, checkpoint, labels and manifest
untouched. Manual default unchanged.
