# V16 pre-registration (iteration 16, train worker, written before candidate training or selection evaluation)

Context: candidate v14 is point head G36e1a10
(iter14-train/model_v14_candidateG36e1a10.npz, sha256
844adc8fbd7deb070057cfb89ba2bd1274d3023075b5b019d65628d2c23884a3)
plus bar head F2e2a275 frozen byte-equal plus single-observation
bar DP gamma 2.0 plus bar margin decline tau 0.55, decline 0.6,
temperature 1.12. Coordinator cells (not re-evaluated here):
all221 auto exact 21/221, per-point 76.6 percent, corrections
5.79, occupied 62.4 percent, decline 100 percent,
confident-wrong 0. Expanded94 is a development-set; every
expanded94 number in this worker is a development-set number and
is flagged as such. Expanded94 auto for v14 (development-set):
exact 11/94, per-point 78.4 percent, occupied 65.7 percent,
macro per-point 74.8, macro occupied 60.0; manual exact 11/94
(development-set). Iteration 15 stronger-shadow training: all 36
candidates rejected, best expanded94 auto exact 10/94 versus v14
11/94 (development-set), manual corners improved while auto
corners regressed at every alpha including 0.05, so the step-size
cliff for that distribution was below 0.05 and the regression was
auto-corner specific. Pristine32, pristine38, new sources, and
all221 stay OUT of training and selection in this worker: none is
evaluated, tuned on, or used for selection here. Honest cells are
not spent by this worker under any outcome. No push, no merge,
no checkpoint, label, or manifest edits. Downloaded frames are
local evaluation data only, never committed. No real labels in
training. Mandatory human review retained. Synthetic numbers are
not real-photo accuracy. No em dashes.

Question: can occupied and shadow accuracy rise while exact
boards survive, using only these levers, as iteration 15
suggested: shadow themes WITHOUT the cast-shadow style change at
milder shadow strength and share than iteration 15 (and below
iteration 14 share), plus auto-corner strip distribution matching
(train strips sampled to match the measured auto-corner
rectification error distribution, not half manual-clean strips),
warm started from v14 with a small alpha grid including very
small steps 0.02, 0.05, 0.10?

Design, fixed now. Warm start point head from v14 G36e1a10.
Teacher for exact replay is v14. Bar head frozen byte-equal from
F2e2a275 in every candidate, verified by per-array equality and
array hash in the saved files. Architecture unchanged. Bar strips
excluded from point training. Workers 2, BLAS threads capped at
2, CPU only. Renderer copied from iter15-train/sim-prototype-v15
to sim-prototype-v16 and edited only in the copy; prior files are
not modified.

Base loss retained from v14/v15: sign-group lambda 0.7 on
occupied point strips, empty-group lambda 0.3, focal factor
(1 minus p_true) to the 0.5, label smoothing 0.02, dropout 0.10,
Adam, height weights empty 1.0, h1 2.6, h2 3.6, h3 3.8, h4 and
above 4.4, tray occupied 1.5, auto_jitter tall boost 2.0 for
height at least 4 and 1.5 for height 3, position sampler
40 percent original plus 60 percent height-balanced, tall chunk
retained. Teacher-exact replay factors as v14/v15 (jitter exact
6.0, near-exact 2.5; id exact 3.0, near-exact 1.5; other 1.0).
Schedule: 2 epochs, learning rates epoch 1 0.00010, epoch 2
0.00007. Order seed 16190, same order seed for every arm.

New levers, fixed now:

1. Milder shadow style, new renderer mode shadow_mild in the v16
   copy, shadow themes only, NO cast-shadow band:
   cast_shadow_strength exactly 0.0 (v15 0.35 to 0.65, v14 0.30
   to 0.55), shadow_len 3.0 to 7.0 (v15 7 to 14), shadow_alpha
   70 to 120 (v15 130 to 190), stack_shade 0.15 to 0.35 (v15
   0.30 to 0.50), checker_h 0.6 to 2.0, contrast compression
   0.85 to 0.97 (v15 0.55 to 0.80), brightness scale 0.85 to
   1.00 (v15 0.62 to 0.90), mild geometry otherwise. The old
   strong shadow mode is not used anywhere in training or
   selection in this worker. The synthetic shadow selection set
   uses this same shadow_mild renderer, with the v14 baseline
   measured on the identical sets in this run, so the comparison
   is matched; the distribution is milder than iteration 15
   shadow and counts are not comparable across iterations.
2. Milder shadow share and reversion of the other iteration 15
   share increases toward iteration 14. Main themes of 180:
   classic 18, hue-augmented 12, saturated 12, real-board 45,
   hard pairs 21, Malta/Oslo 9, close-pair 18 (3 per family,
   theme seed 161001), Gibraltar-like 9 (seed 161002),
   London-like 12 (seed 161003), shadow 24 (seed 161004).
   Shadow themes are 24/180 (v15 57/180, v14 39/180); close-pair
   is back to 18/180 (v15 30/180) and there is no close chunk
   (v15 had a 250-board close chunk). Main slice mix:
   train/mild 0.40, clean/mild 0.15, tilt/mild 0.15,
   dim/shadow_mild 0.06, clean/shadow_mild 0.04, hand/mild 0.05,
   overlap/mild 0.05, clean/registration 0.05,
   tilt/registration 0.05. Shadow style slice is 0.10 of main
   (v15 0.20, v14 0.15).
3. Auto-corner strip distribution matching. The auto_jitter
   variant is unchanged: whole-board warp by the measured
   expanded94 auto-corner affine error distribution
   (source-balanced empirical translation, scale_x, scale_y
   tuples with smoothing noise and 20 percent shrink toward
   identity, token rotation/shear), so triangle bases, rails,
   inset, pitch, and stacks move together as under real auto
   corners, plus the existing mirror flip and photometric jitter
   on jitter rows. What changes is the training strip mix: in
   the A arms every training row is an auto_jitter row. The main
   chunk renders 1100 boards with two independent auto_jitter
   draws per board instead of one manual-clean id row plus one
   auto_jitter row, and all chunks are auto_jitter only, so
   2650 of 2650 training rows carry auto-corner rectification
   error (v15: 1900 of 3000 jitter rows, main half id). Teacher
   replay and tall boost then apply at the jitter factors on
   every row. The C36 control arm below keeps the v14/v15 strip
   mix (main id plus auto_jitter) on identical boards, themes,
   slices, and seeds, so the A36 versus C36 contrast isolates
   the strip distribution matching lever.
4. Chunks, per dataset: main 1100 boards x2 variants, seed0
   961000. Shadow chunk 150 boards auto_jitter only (v15 250),
   shadow themes seed 161104, dim/shadow_mild 0.5,
   train/shadow_mild 0.3, clean/shadow_mild 0.2, seed0 962000.
   Tall chunk 150 boards auto_jitter only, main themes,
   train/mild 0.5, clean/mild 0.3, tilt/mild 0.2, seed0 963000,
   tall-stack sampler. Targeted chunk 150 boards auto_jitter
   only, Gibraltar-like themes seed 161102 plus London-like seed
   161103, clean/mild 0.5, tilt/mild 0.5, seed0 964000. Total
   rows 2650 per dataset. The A dataset (main auto_jitter plus
   auto_jitter) and the C dataset (main id plus auto_jitter)
   share identical chunk renders by seed; only the main variant
   pair differs.
5. Three arms, everything else identical: A36 auto-matched
   strips, geometric-mean board loss lambda_geo 36; A72
   auto-matched strips, lambda_geo 72 (the stronger board loss
   that ranked best synthetically in iteration 15); C36 control
   strip mix (main id plus auto_jitter), lambda_geo 36.
6. Alpha blending toward v14 point weights: snapshots at epochs
   1 and 2 for alpha 0.02, 0.05, 0.10 toward the trained
   weights. Eighteen candidates total: A36, A72, C36 crossed
   with e1, e2 crossed with a02, a05, a10. No other alphas,
   epochs, lambdas, or variants will be evaluated for selection;
   anything else is post-hoc and flagged as such.

Selection, fixed now: ONLY held-out synthetic with fresh seeds
plus expanded94 macro and leave-one-source-out (LOSO).
Expanded94 is a development-set. Synthetic sets, original
position sampler, id and auto_jitter variants:
- General: 400 boards, seed0 1610900, held-out classic plus
  real, hard, and Malta/Oslo themes, clean/mild 0.7 and
  train/mild 0.3, as in v14/v15.
- Close-pair: 240 boards (40 per family), seed0 1611900 plus
  1000 per family, close themes seed 745003 disjoint from
  training, clean/mild 0.7 and train/mild 0.3.
- Shadow: 160 boards, seed0 1612900, shadow themes seed 745102
  disjoint from training, dim/shadow_mild 0.5,
  train/shadow_mild 0.3, clean/shadow_mild 0.2, mild no-cast
  shadow style.
- Gibraltar-like: 80 boards, seed0 1613900, themes seed 745103.
  London-like: 80 boards, seed0 1614900, themes seed 745104.
  Gibraltar plus London plus shadow pooled as targeted
  (320 boards).
Synthetic reporting as v14/v15: raw per-point, empty, occupied,
sign flips, occupied-to-empty, wrong-height same-sign, height
slices, raw board exact count, raw mean point corrections,
synthetic confident-wrong count (raw board not exact and minimum
chosen point probability after temperature 1.12 at least 0.6),
pooled over general, close-pair, and targeted, both variants.
Baseline v14 point head measured on the same synthetic sets in
this run; expanded94 baseline is the v14 candidate file, measured
in this run (development-set).

Adoption bar, fixed now, all versus the v14 baseline measured on
the same selection sets in this run unless stated:
- Expanded94 auto exact at least 11/94 (hard, no exact loss,
  development-set).
- Expanded94 manual exact at least 10/94 (development-set).
- Decline 100 percent and confident-wrong 0 on expanded94 auto
  and manual (development-set).
- Synthetic per-point and occupied gains: general auto_jitter
  per-point strictly above baseline, shadow auto_jitter occupied
  strictly above baseline, close-pair auto_jitter occupied at
  least baseline, targeted pooled auto_jitter per-point strictly
  above baseline.
- Synthetic exact not below baseline: general and close-pair
  auto_jitter raw board exact count at least baseline, shadow
  auto_jitter raw board exact at least baseline minus 2.
- Synthetic confident-wrong pooled at most 22, the v14 pooled
  count from iteration 14 selection (absolute bar), and reported
  against the same-set baseline.
- LOSO macro not below baseline: expanded94 auto macro per-point
  and macro occupied at least baseline (development-set).
- Expanded94 auto occupied at least baseline and empty at least
  90.6 percent (development-set); synthetic general auto_jitter
  empty no more than 0.5 points below baseline.
- Bar head frozen byte-equal to F2e2a275 in the saved file,
  verified per array.

Ranking score among candidates passing every guardrail, fixed
now, same formula as v14/v15: 0.30 times expanded94 auto macro
occupied plus 0.20 times expanded94 auto macro per-point plus
0.20 times synthetic shadow auto_jitter occupied plus 0.15 times
synthetic general auto_jitter per-point plus 0.15 times synthetic
close-pair auto_jitter occupied. Recommend adopting the best
ranked guardrail-passing candidate only if its score exceeds
baseline by at least 0.0015. Otherwise recommend rejecting all
and keeping v14. If all candidates fail, that is reported plainly
as a valid result. A development-set or synthetic gain alone is
not a real-photo accuracy claim; coordinator honest cells remain
the final adoption check. If a candidate passes all guardrails,
its per-frame expanded94 auto and manual predictions
(development-set) are saved in the iter14-combined jsonl format
and the coordinator honest check is warranted; this worker does
not run honest cells itself. All221 and pristine per-frame files
are the coordinator honest check and are not produced here.

A smoke test on reduced board counts is permitted before the
registered run to check code paths; smoke outputs are deleted,
no hyperparameter or design choice may change after the smoke
test except bug fixes that restore the registered design, and
smoke numbers play no part in selection.
