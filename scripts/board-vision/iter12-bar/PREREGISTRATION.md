# Iteration 12 worker 2 preregistration: bar head fixed mix

Written before any iteration 12 training or evaluation run.
No em dashes. Mandatory review and decline 0.6 stay in every
config. Frames stay local. Nothing outside iter12-bar is
written. No checkpoint, labels, or PR edits. No push.

## Baseline

Frozen v10 model (point head Be2a35, bar head frozen from v8)
plus single-observation bar DP: score log q(a-b) minus 2.0 per
matched pair, temperature 1.12, decline 0.6, mandatory review.
C_dy shift averaging is not in the baseline and not in any
candidate: it was not adopted after the iteration 11 honest
check (all196 auto bar nonzero 16/46 to 17/46, FP 7 both, exact
flat, but pristine13 auto nonzero 2/5 to 1/5 and FP 1 to 3).
Checkpoint context for the baseline, coordinator-measured, not
re-measured here: all196 auto exact 17/196, bar nonzero 16/46,
bar empty FP 7.

Baseline reproduction check on expanded94 (partly
development-set) must match before any candidate is judged:
auto exact 11/94, bar nonzero 9/19, empty FP 1; manual exact
11/94, bar nonzero 8/19, empty FP 0; decline 100 percent and
confident-wrong 0 in both modes. If reproduction misses, stop
and diagnose.

## Alpha definition, and a wording note

The task text says alpha 0.2 to 0.35 toward the frozen v10 bar
head. The iteration 11 source documents say the opposite
direction: RESULTS-bar-iter11.md recommends smaller alphas
0.2 to 0.35 toward trained, because alpha 0.5 toward trained
already returned synthetic empty FP, and the post-hoc
interp0.35 that held FP was 0.35 toward trained. A literal
0.2 to 0.35 toward frozen would put 0.65 to 0.8 weight on the
trained head, which is the direction that failed. This
preregistration therefore follows the source documents:
alpha is the weight on the trained bar head, alpha in
{0.20, 0.275, 0.35}, so the frozen v10 bar head keeps weight
0.80, 0.725, or 0.65. Candidate names encode alpha toward
trained (a20, a275, a35). This choice is flagged in the
results so the coordinator can overrule it.

## Fixed training mix

Warm start the bar head from v10 bar weights. Point weights
frozen and copied byte-equal; every candidate must verify
point weights byte-equal to v10 and report the bar head diff.
No real labels in training. One shared synthetic training set:

- 3200 boards, variants id and auto_jitter, seed0 662200.
- Slice mix as iteration 11: train/mild 0.45, clean/mild 0.25,
  tilt/mild 0.10, dim/mild 0.05, hand/mild 0.05,
  overlap/mild 0.05, clean/registration 0.05.
- Forced signed bar sampler, other side bar zero, 15 per side,
  one color per point. Fixed mix, empty about 45 percent and
  heights 4 to 5 upweighted versus iteration 11 (empty 32
  percent, heights 4 to 5 total 6 percent):
  signed 0 with p 0.45; plus/minus 1 with p 0.11 each;
  plus/minus 2 with p 0.07 each; plus/minus 3 with p 0.045
  each; plus/minus 4 with p 0.03 each; plus/minus 5 with
  p 0.02 each. Heights 4 to 5 total 10 percent of rows.
  Remaining checkers distributed over points and borne off as
  in iteration 11.
- Themes, 200 slots, same composition as iteration 11:
  classic 18, hue-augmented 18, saturated 18, real-board 36,
  hard pairs 45, Malta/Oslo 27, generic close pairs 38
  (grey versus brown, cream versus pale grey/yellow, red
  versus black, mint versus grey, green versus orange, blue
  versus black-grey, tan versus brown; positive always the
  lighter set, no labeled frame copied).
- Bar examples: both vertical crops per board row, signed
  label. Class weights inverse sqrt frequency, capped
  0.6 to 2.0 (narrower than the iteration 11 cap 0.3 to 3.0,
  so the empty class is not downweighted as hard and tall
  classes are not upweighted as hard).

## Bounded candidate grid

Two loss variants, same data, same order seed, four epochs,
lr per epoch [0.0008, 0.0006, 0.00045, 0.0003]. The empty
loss weight is the guardrail that iteration 11 lacked
(iteration 11 used bar_nonzero 2.0 to 3.0 against bar_empty
1.0 to 1.2):

- F1: bar_nonzero 1.6, bar_empty 1.6 (equal weights).
- F2: bar_nonzero 2.2, bar_empty 1.8 (mild nonzero tilt,
  empty weight still near parity).

Snapshots at epochs 2 and 4, each interpolated at alpha
toward trained {0.20, 0.275, 0.35}: F1e2a20, F1e2a275,
F1e2a35, F1e4a20, F1e4a275, F1e4a35, and the same six for F2.
Twelve candidates total. No other epochs, alphas, losses,
decode changes, or crop variants. Anything else is post-hoc,
flagged, and not adoptable in this iteration.

## Selection data, and only selection data

1. Fresh held-out synthetic selection set, seed0 1210900,
   700 boards, variants id and auto_jitter (paired rows),
   slices clean/mild 0.7 and train/mild 0.3, themes
   TEST_THEMES x10 plus REAL_BOARD_THEMES plus
   HARD_PAIR_THEMES plus MALTA_OSLO_THEMES, original position
   sampler (both-bar boards occur naturally). This seed was
   not used for v8 to v11 training or selection, and differs
   from the iteration 11 selection seed0 1110900 and confirm
   seed0 1111900.
2. Expanded94 auto and manual corners, read from the
   iteration 11 expanded94 cache (point probs and bar feats
   only, read-only). Expanded94 is partly development-set;
   every expanded94 number is flagged development-set. The
   honest bar recall proxy is expanded94 macro and
   leave-one-source-out (LOSO) only: per-source macro bar
   strip accuracy, macro corrections, and LOSO ranges for bar
   nonzero recall, empty FP, and corrections.
3. Fresh synthetic confirmation set, seed0 1211900, same
   construction as the selection set, evaluated once, only
   for the baseline and candidates that pass every selection
   guardrail below, with the candidate list fixed before it
   runs.

Pristine, unseen, and additions rows are never evaluated,
tuned on, or used for selection by this worker. Honest cells
are not spent. The expanded94 cache contains only expanded94
rows, so no other real rows enter any metric here.

## Guardrails: all must pass on selection data

Versus the reproduced baseline, a candidate is adoptable
only if every item holds:

Synthetic selection, pooled id plus auto_jitter:
- Empty FP count at most the baseline count. No FP return,
  strict, count and rate both.
- Bar nonzero recall not down, and either nonzero recall up
  at least 1.0 point or signed bar accuracy up at least
  0.75 points.
- Signed bar accuracy down at most 0.3 points.
- Exact rate down at most 0.5 points.
- Mean corrections worse by at most 0.02.

Expanded94, partly development-set, both modes:
- Auto exact at least 10/94. Manual exact at least 10/94.
- Auto bar nonzero at least baseline plus 1 strip (at least
  10/19 if baseline reproduces at 9/19). Manual bar nonzero
  at least baseline (at least 8/19).
- Auto empty FP at most baseline (at most 1). Manual empty
  FP at most 1.
- Macro bar strip accuracy not down in either mode.
- LOSO bar nonzero recall lower bound not down in either
  mode. LOSO corrections upper bound worse by at most 0.05
  in either mode.
- Mean corrections worse by at most 0.05 in either mode.
- Decline rate not down and confident-wrong not up in
  either mode.

Confirmation, fresh synthetic seed0 1211900, pooled:
- Empty FP count at most the baseline count on that seed.
- Bar nonzero recall at least baseline.
- Signed bar accuracy down at most 0.3 points.
- Exact count down at most 7 boards of 1400 rows.
- Mean corrections worse by at most 0.02.

## Selection score and adoption rule

Among candidates passing every guardrail including
confirmation, rank by the iteration 11 selection score on
the selection seed: mean synthetic signed accuracy (id,
jitter) plus 0.5 times pooled synthetic nonzero recall minus
pooled synthetic empty FP rate plus 0.5 times expanded94
auto macro bar strip accuracy (development-set term).
Adopt the top candidate provisionally, pending coordinator
honest-cell evaluation, which this worker does not run. If
no candidate passes, reject all and keep plain v10 plus bar
DP. No post-hoc rescue, no alpha outside the grid, no decode
retuning.

## Diagnostics, not selection

Raw signed argmax slices by absolute signed height (0, 1, 2,
3, 4, 5 or more) on the selection synthetic, baseline versus
the adopted candidate or, if none, the highest-scoring
candidate, to check whether the empty and tall regressions
from iteration 11 are fixed. Diagnostic only; it cannot
change adoption.

## Outputs

RESULTS-bar-iter12.md, metrics-bar-iter12.json (plus per-stage
metrics json), and, only if a candidate is adopted,
candidate-config.json and the adopted model file. All
candidate model files are kept for audit with point weights
verified byte-equal to v10. Synthetic caches stay in
iter12-bar.
