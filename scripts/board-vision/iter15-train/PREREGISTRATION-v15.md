# V15 pre-registration (iteration 15, train worker, written before candidate training or selection evaluation)

Context: adopted candidate v14 is point head G36e1a10
(iter14-train/model_v14_candidateG36e1a10.npz, sha256
844adc8fbd7deb070057cfb89ba2bd1274d3023075b5b019d65628d2c23884a3)
plus bar head F2e2a275 frozen plus single-observation bar DP
gamma 2.0 plus bar margin decline tau 0.55, decline 0.6.
Coordinator cells (not re-evaluated here): all221 auto exact
21/221, per-point 76.6 percent, corrections 5.79, occupied
62.4 percent, bar nonzero 17/50, bar empty false positives 6,
decline 100 percent, confident-wrong 0. Expanded94 is a
development-set; every expanded94 number in this worker is a
development-set number and is flagged as such. Expanded94 auto
for v14 (development-set): exact 11/94, per-point 78.4 percent,
occupied 65.7 percent, macro per-point 74.8, macro occupied
60.0. Synthetic confident-wrong pooled for v14 in iter14
selection was 22. Pristine30, pristine38, new sources, and
all221 stay OUT of training and selection in this worker: none
is evaluated, tuned on, or used for selection here. Honest
cells are not spent by this worker under any outcome. No push,
no merge, no checkpoint, label, or manifest edits. No real
labels in training. Mandatory human review retained. Synthetic
numbers are not real-photo accuracy. No em dashes.

Question: can occupied, shadow, and low-contrast accuracy rise
while exact boards survive, using only these levers, as iter14
suggested: a longer lower-rate schedule (3 epochs), stronger
shadow and low-contrast themes and cast-shadow style, close-pair
emphasis (more close themes plus a dedicated close chunk plus
an exact-replay arm), and board-loss variants (geometric-mean
lambda 36 versus 72), warm started from v14 with alpha blending
toward v14 at finer steps including alpha 0.15?

Design, fixed now. Warm start point head from v14 G36e1a10.
Teacher for exact replay is v14. Bar head frozen byte-equal from
F2e2a275 in every candidate, verified by per-array equality and
array hash. Architecture unchanged. Bar strips excluded from
point training. Workers 2, BLAS threads capped at 2, CPU only.
Renderer copied from iter14-train/sim-prototype-v14 to
sim-prototype-v15 and edited only in the copy; prior files are
not modified.

Base loss retained from v14: sign-group lambda 0.7 on occupied
point strips, empty-group lambda 0.3, focal factor
(1 minus p_true) to the 0.5, label smoothing 0.02, dropout
0.10, Adam, height weights empty 1.0, h1 2.6, h2 3.6, h3 3.8,
h4 and above 4.4, tray occupied 1.5, auto_jitter tall boost
2.0 for height at least 4 and 1.5 for height 3, position
sampler 40 percent original plus 60 percent height-balanced,
tall chunk retained. Teacher-exact replay base factors as v14
(jitter exact 6.0, near-exact 2.5; id exact 3.0, near-exact
1.5; other 1.0), except the R36 arm below.

New levers, fixed now:

1. Stronger shadow style in the v15 renderer copy, shadow mode
   only: shadow_len 7 to 14 (v14 6 to 12), shadow_alpha 130 to
   190 (v14 110 to 170), stack_shade 0.30 to 0.50 (v14 0.25 to
   0.45), cast-shadow strength 0.35 to 0.65 (v14 0.30 to 0.55),
   contrast compression 0.55 to 0.80 (v14 0.65 to 0.85),
   brightness scale 0.62 to 0.90 (v14 0.70 to 0.95). Non-shadow
   modes render as before apart from fresh seeds. The synthetic
   shadow selection set uses this same strengthened renderer,
   with the v14 baseline measured on the identical sets in this
   run, so the comparison is matched; the distribution is
   harder than iter14 shadow and counts are not comparable
   across iterations.
2. Stronger theme mix, main list of 180: classic 12,
   hue-augmented 9, saturated 9, real-board 27, hard pairs 12,
   Malta/Oslo 6, close-pair 30 (5 per family, theme seed
   151001), Gibraltar-like 9 (seed 151002), London-like 9
   (seed 151003), shadow 57 (seed 151004). V14 was shadow
   39/180 and close 18/180.
3. Main slice mix: train/mild 0.32, clean/mild 0.13,
   tilt/mild 0.15, dim/shadow 0.12, clean/shadow 0.08,
   hand/mild 0.05, overlap/mild 0.05, clean/registration 0.05,
   tilt/registration 0.05.
4. Chunks: main 1100 boards x2 variants (id, auto_jitter),
   seed0 951000. Shadow chunk 250 boards auto_jitter only,
   shadow themes seed 151104, dim/shadow 0.5, train/shadow
   0.3, clean/shadow 0.2, seed0 952000. New close chunk 250
   boards auto_jitter only, close-pair themes 8 per family
   seed 151105 flattened, clean/mild 0.6, train/mild 0.4,
   seed0 955000. Tall chunk 150 boards auto_jitter only, main
   themes, train/mild 0.5, clean/mild 0.3, tilt/mild 0.2,
   seed0 953000, tall-stack sampler. Targeted chunk 150 boards
   auto_jitter only, Gibraltar-like themes seed 151102 plus
   London-like seed 151103, clean/mild 0.5, tilt/mild 0.5,
   seed0 954000. Total rows 3000.
5. Longer schedule: 3 epochs, learning rates epoch 1 0.00010,
   epoch 2 0.00007, epoch 3 0.00005 (v14: 2 epochs at
   0.00012, 0.00008). Order seed 15190, same data and order
   seed for every arm.
6. Three arms, everything else identical: G36 geometric-mean
   board loss lambda_geo 36 (v14 continuation), G72 lambda_geo
   72 (stronger board loss, since board-loss credit was weak
   at adoptable alpha in v14), R36 lambda_geo 36 plus doubled
   teacher-exact replay factors (jitter exact 12.0, near 5.0;
   id exact 6.0, near 3.0), the close-pair and exact replay
   arm iter14 suggested.
7. Alpha blending toward v14 point weights: snapshots at
   epochs 1, 2, 3 for alpha 0.05, 0.10, 0.15, 0.20 toward the
   trained weights. Thirty-six candidates total: G36, G72, R36
   crossed with e1, e2, e3 crossed with a05, a10, a15, a20.
   No other alphas, epochs, lambdas, or variants will be
   evaluated for selection; anything else is post-hoc and
   flagged as such.

Selection, fixed now: ONLY held-out synthetic with fresh seeds
plus expanded94 macro and leave-one-source-out (LOSO).
Expanded94 is a development-set. Synthetic sets, original
position sampler, id and auto_jitter variants:
- General: 400 boards, seed0 1510900, held-out classic plus
  real, hard, and Malta/Oslo themes, clean/mild 0.7 and
  train/mild 0.3, as in v14.
- Close-pair: 240 boards (40 per family), seed0 1511900 plus
  1000 per family, close themes seed 645003 disjoint from
  training, clean/mild 0.7 and train/mild 0.3.
- Shadow: 160 boards, seed0 1512900, shadow themes seed
  645102 disjoint from training, dim/shadow 0.5, train/shadow
  0.3, clean/shadow 0.2, strengthened v15 shadow style.
- Gibraltar-like: 80 boards, seed0 1513900, themes seed
  645103. London-like: 80 boards, seed0 1514900, themes seed
  645104. Gibraltar plus London plus shadow pooled as
  targeted (320 boards).
Synthetic reporting as v14: raw per-point, empty, occupied,
sign flips, occupied-to-empty, wrong-height same-sign, height
slices, raw board exact count, raw mean point corrections,
synthetic confident-wrong count (raw board not exact and
minimum chosen point probability after temperature 1.12 at
least 0.6), pooled over general, close-pair, and targeted,
both variants. Baseline v14 point head measured on the same
synthetic sets in this run; expanded94 baseline is the v14
candidate file, measured in this run (development-set).

Adoption bar, fixed now, all versus the v14 baseline measured
on the same selection sets in this run unless stated:
- Expanded94 auto exact at least 11/94 (hard, no exact loss,
  development-set).
- Expanded94 manual exact at least 10/94 (development-set).
- Decline 100 percent and confident-wrong 0 on expanded94
  auto and manual (development-set).
- Synthetic per-point and occupied gains: general auto_jitter
  per-point strictly above baseline, shadow auto_jitter
  occupied strictly above baseline, close-pair auto_jitter
  occupied at least baseline, targeted pooled auto_jitter
  per-point strictly above baseline.
- Synthetic exact not below baseline: general and close-pair
  auto_jitter raw board exact count at least baseline, shadow
  auto_jitter raw board exact at least baseline minus 2.
- Synthetic confident-wrong pooled at most 22, the v14 pooled
  count from iter14 selection (absolute bar), and reported
  against the same-set baseline.
- LOSO macro not below baseline: expanded94 auto macro
  per-point and macro occupied at least baseline
  (development-set).
- Expanded94 auto occupied at least baseline and empty at
  least 90.6 percent (development-set); synthetic general
  auto_jitter empty no more than 0.5 points below baseline.
- Bar head frozen byte-equal to F2e2a275 in the saved file.

Ranking score among candidates passing every guardrail, fixed
now, same formula as v14: 0.30 times expanded94 auto macro
occupied plus 0.20 times expanded94 auto macro per-point plus
0.20 times synthetic shadow auto_jitter occupied plus 0.15
times synthetic general auto_jitter per-point plus 0.15 times
synthetic close-pair auto_jitter occupied. Recommend adopting
the best ranked guardrail-passing candidate only if its score
exceeds baseline by at least 0.0015. Otherwise recommend
rejecting all and keeping v14. If all candidates fail, that is
reported plainly as a valid result. A development-set or
synthetic gain alone is not a real-photo accuracy claim;
coordinator honest cells remain the final adoption check. If
adopted, per-frame predictions for expanded94 auto and manual
(development-set) are saved in the iter14-combined jsonl format
for the coordinator; all221 and pristine per-frame files are
the coordinator honest check and are not produced here.

A smoke test on reduced board counts is permitted before the
registered run to check code paths; smoke outputs are deleted,
no hyperparameter or design choice may change after the smoke
test except bug fixes that restore the registered design, and
smoke numbers play no part in selection.
