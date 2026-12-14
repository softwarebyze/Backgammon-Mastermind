# V13 pre-registration (iteration 13, train worker, written before candidate training or evaluation)

Context: adopted candidate is v10 point head plus bar head
F2e2a275 (iter12-bar/model_bar_F2e2a275.npz, sha256
b0c25cbb2d397f9dc4b653f180ac4d7ea3f8bf1bc828e4bf25ae54445b7e9db2;
point arrays byte-equal to v10, verified by sorted-key array hash
before this registration) plus single-observation bar DP with
matched-pair gamma 2.0. Coordinator cells: all196 auto exact
17/196, per-point 76.3 percent, corrections 5.86, occupied
61.9 percent, bar nonzero 17/46, bar empty false positives 5,
decline 100 percent, confident-wrong 0. Pristine25 first eval of
v10: auto exact 4/25, per-point 74.0 percent, corrections 6.44.
Pristine25 sources stay OUT of training and selection in this
worker: no pristine, unseen, additions, tilted, all196, or new
data is evaluated, tuned on, or used for selection here. Honest
cells are not spent by this worker under any outcome.

Iter11 close-pair training and iter12 exact-protection training
both broke the exact guardrail: expanded94 auto exact 5-6/94 and
6-8/94 versus 11/94 for v10 (expanded94 is partly
development-set; every expanded94 number in this worker is a
development-set number and is flagged as such). Synthetic exact
protection in iter12 (93 to 96/400 raw exact) did not transfer
to real auto corners, and wrong-height same-sign errors on
expanded94 auto rose, pointing at tall-stack height under
auto-corner warp. Mandatory human review is retained in every
configuration. Decline threshold 0.6, temperature 1.12.
Downloaded frames are local evaluation data only, never
committed. No real labels are used in training. No push, no
checkpoint, label, manifest, or PR body edits by this worker.
Synthetic numbers are not real-photo accuracy.

Question: can occupied accuracy rise while exact boards survive,
using only new levers: a board-level loss term, replay of
teacher-exact boards weighted toward auto-jitter rows, a much
lower learning rate, finer alpha blending toward v10, and
auto-corner tall-stack height robustness with corner jitter
matched to measured real auto-corner error, plus Gibraltar-like
red-on-grey and London-like tilt themes in simulation (generic
themes only, never pristine25 frames or labels)?

Design, fixed now. Warm start point head from v10. Bar head
frozen byte-equal from F2e2a275 in every candidate, verified by
per-array equality and array hash in the saved files. Base loss
retained from the iter12 pipeline for comparability (height-aware
weights empty 1.0, h1 2.2, h2 3.0, h3 3.0, h4+ 3.6, tray 1.5;
sign-group lambda 0.7 on occupied point strips; empty-group
lambda 0.3; focal factor (1 minus p_true) to the 0.5; label
smoothing 0.02; dropout 0.10; Adam). The iter12 teacher anchor
distillation is NOT used. Architecture unchanged. Bar strips
excluded from point training. Workers 2, BLAS threads capped
at 2, bounded CPU, no GPU.

Training data, one shared synthetic set, train seed0 881000 for
the main chunk, order seed 13190, position sampler 50 percent
original plus 50 percent height-balanced as in iter12, except
the tall chunk below:

1. Main chunk: 1100 boards x2 variants (id, auto_jitter).
   auto_jitter is the existing measured auto-corner affine warp
   (EMPIRICAL_AUTO_AFFINE from expanded94 diagnosis, source
   balanced sampling), unchanged. Slice mix: train/mild 0.40,
   clean/mild 0.20, tilt/mild 0.15, dim/mild 0.05, hand/mild
   0.05, overlap/mild 0.05, clean/registration 0.05,
   tilt/registration 0.05. Themes of 180: classic 24,
   hue-augmented 18, saturated 18, real-board 42, hard pairs
   24, Malta/Oslo 9, close-pair 18 (3 per family, theme seed
   131001), Gibraltar-like red-on-grey 18 (theme seed 131002),
   London-like 9 (theme seed 131003).
2. Gibraltar chunk: 150 boards, auto_jitter variant only,
   Gibraltar-like themes (theme seed 131102), slice mix
   clean/mild 0.6, train/mild 0.4, seed0 882000.
3. London chunk: 150 boards, auto_jitter variant only,
   London-like themes (theme seed 131103), slice mix tilt/mild
   0.7, tilt/registration 0.3, seed0 883000. London-like means
   generic broadcast colors rendered under tilt slices plus
   measured auto-corner jitter; no pristine frame is copied.
4. Tall chunk: 150 boards, auto_jitter variant only, main theme
   list, slice mix train/mild 0.5, clean/mild 0.3, tilt/mild
   0.2, seed0 884000, tall-stack position sampler (fewer
   occupied points per side, heights shifted to 3-7, about
   70 percent of sides seed a stack of height 5 or more).

Gibraltar-like theme construction, generic: grey field
(neutral, luminance about 95-145), red and grey point triangles,
frame dark grey. Both luminance orders: (a) light grey or cream
positive versus red negative, (b) brighter red positive versus
dark grey negative. Positive is always the lighter set. Exact
colors are drawn per theme with the seeds above; held-out
synthetic Gibraltar themes use a disjoint seed. London-like
theme construction, generic: deep green, navy, or charcoal
field, cream or orange or red points, cream versus black or
white versus dark red or white versus dark blue checkers,
positive lighter.

New levers, fixed now:

1. Board-level loss term. Batches are grouped by board row
   (20 rows x 26 point+tray strips). For each row, soft exact
   P equals the product over the 24 point strips of p_true.
   Board loss is lambda_board times (1 minus P); its gradient
   wrt point-strip logits is lambda_board times P times
   (p minus onehot_true), added to the base gradient before
   the same per-strip weight normalization as iter12. Tray
   strips get no board term. This weights gradient toward
   boards that are near exact as whole boards, which per-strip
   cross-entropy cannot express. Two doses: variant B1
   lambda_board 1.5, variant B2 lambda_board 4.0. Everything
   else identical, same data, same order seed.
2. Replay of teacher-exact boards, jitter weighted. Teacher is
   v10 point head on synthetic training rows only, computed
   before training. Strip loss factor by teacher point
   correctness: auto_jitter rows exact 24/24 factor 6.0,
   near-exact 23/24 factor 2.5, other 1.0; id rows exact 3.0,
   near-exact 1.5, other 1.0. (Iter12 used 3.0/1.5 for both
   variants; the jitter row is where real exact boards died.)
3. Much lower learning rate: epoch 1 lr 0.00012, epoch 2
   lr 0.00008 (iter12 used 0.0003 and 0.00018). Two epochs.
4. Finer alpha blending toward v10 point weights: snapshots at
   epoch 1 and epoch 2 for alpha 0.1, 0.2, 0.3, 0.4, 0.5
   toward the trained weights. Twenty candidates total:
   B1e1a10, B1e1a20, B1e1a30, B1e1a40, B1e1a50, B1e2a10,
   B1e2a20, B1e2a30, B1e2a40, B1e2a50, and the same ten for B2.
   No other alphas, epochs, lambdas, or variants will be
   evaluated for selection; anything else is post-hoc and
   flagged as such.
5. Auto-corner tall-stack height robustness: on auto_jitter
   rows only, extra strip factor 1.8 for point height at
   least 4 and 1.35 for height 3, on top of height weights and
   replay factor, plus the tall chunk above. Corner jitter is
   the measured auto-corner affine, unchanged in distribution.

Selection, fixed now: ONLY held-out synthetic with fresh seeds
plus expanded94 macro and leave-one-source-out (LOSO).
Expanded94 is partly development-set. Synthetic sets, original
position sampler, id and auto_jitter variants:
- General: 400 boards, seed0 1310900, held-out classic plus
  real, hard, and Malta/Oslo themes, clean/mild 0.7 and
  train/mild 0.3, as in iter12.
- Close-pair: 240 boards (40 per family), seed0 1311900 plus
  1000 per family, close themes seed 444003 disjoint from
  training, clean/mild 0.7 and train/mild 0.3.
- Targeted: Gibraltar-like 80 boards, seed0 1312900, themes
  seed 444102 disjoint from training, clean/mild 0.6 and
  train/mild 0.4; London-like 80 boards, seed0 1313900,
  themes seed 444103 disjoint from training, tilt/mild 0.7
  and tilt/registration 0.3. Reported separately and pooled.
Synthetic reporting: raw per-point, empty, occupied, sign
flips, occupied-to-empty, wrong-height same-sign, height
slices, raw board exact count (all 24 point argmax correct),
raw mean point corrections, and synthetic confident-wrong
count, defined as boards whose raw read is not exact and whose
minimum chosen point probability after temperature 1.12 is at
least 0.6. Baseline v10 point head is measured on the same
synthetic sets in this run; expanded94 baseline is v10 point
plus F2e2a275 bar plus bar DP gamma 2 (named v10F2), measured
in this run.

Guardrails for adoption, fixed now, all versus the baseline
measured on the same selection sets in this run:
- Expanded94 auto exact at least 10/94 (hard guardrail,
  development-set). At least 11/94 preferred by ranking
  restriction below.
- Expanded94 manual exact at least 9/94 (development-set).
- Decline 100 percent and confident-wrong 0 on expanded94
  auto and manual (development-set).
- Synthetic exact not below baseline: general auto_jitter raw
  board exact count at least baseline, and close-pair
  auto_jitter raw board exact count at least baseline.
- Synthetic confident-wrong not above baseline: pooled over
  general, close-pair, and targeted sets, both variants.
- LOSO macro not below baseline: expanded94 auto macro
  per-point at least baseline and macro occupied at least
  baseline (macro is the mean over sources; LOSO range is
  reported for both). Development-set.
- Expanded94 auto empty accuracy at least 90.6 percent
  (development-set), and synthetic general auto_jitter empty
  no more than 0.5 points below baseline, synthetic general
  auto_jitter per-point no more than 0.3 points below
  baseline.

Ranking score among guardrail-passing candidates, fixed now:
0.30 times expanded94 auto macro occupied plus 0.20 times
expanded94 auto macro per-point plus 0.20 times synthetic
close-pair auto_jitter occupied plus 0.15 times synthetic
general auto_jitter per-point plus 0.15 times synthetic
targeted pooled auto_jitter occupied. If any guardrail-passing
candidate has expanded94 auto exact at least 11/94
(development-set), ranking is restricted to those; candidates
at exactly 10/94 are considered only if none reach 11/94, and
that shortfall is flagged. Recommend adopting the best ranked
candidate only if its score exceeds baseline by at least
0.0015, expanded94 auto occupied is not below baseline
(development-set), and synthetic targeted pooled auto_jitter
occupied is above baseline. Otherwise recommend rejecting all
and keeping v10 point plus F2e2a275 bar plus bar DP gamma 2.
If all candidates fail the guardrail, that is reported plainly
as a valid result. A development-set or synthetic gain alone
is not a real-photo accuracy claim; coordinator honest cells
remain the final adoption check.
