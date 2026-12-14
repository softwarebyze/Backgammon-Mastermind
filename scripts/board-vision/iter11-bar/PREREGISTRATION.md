# Iteration 11 worker 2 preregistration: bar nonzero recall

Written before any iteration 11 evaluation or training run.
Baseline to reproduce first: v10 model (point head Be2a35, bar
head frozen from v8) plus single-observation bar DP,
score log q(a-b) minus 2.0 per matched pair, temperature 1.12,
decline 0.6, mandatory review. Known checkpoint targets on
expanded94 (partly development-set): auto exact 11/94, bar
nonzero 9/19, bar empty FP 1; manual exact 11/94, bar nonzero
8/19, bar empty FP 0. If reproduction misses these, stop and
diagnose before variant evaluation.

## Selection data, and only selection data

1. Fresh held-out synthetic, seed0 1110900, 700 boards, variants
   id and auto_jitter (paired rows), slices clean/mild 0.7 and
   train/mild 0.3, themes TEST_THEMES x10 plus REAL_BOARD_THEMES
   plus HARD_PAIR_THEMES plus MALTA_OSLO_THEMES, original
   position sampler (both-bar boards occur naturally). This seed
   was not used for v8/v9/v10 training or selection.
2. Expanded94 auto and manual corners, partly development-set,
   flagged in every report number. Per-source macro bar strip
   accuracy and macro corrections, plus leave-one-source-out
   ranges for bar nonzero recall, empty FP, and corrections.
Pristine, unseen, and additions rows are never evaluated, tuned
on, or used for selection by this worker. No real labels in
training. Point weights frozen; any retrained candidate must
verify point weights byte-equal to v10 and report bar head diff.

## Pre-registered decode-only grid (frozen v10 probs)

Base config: bar_single_obs True, bar_pair_gamma 2.0, all other
terms base. One-factor sweeps around base, plus three combos:
- pair gamma in [0, 0.5, 1.0, 1.5, 2.0, 3.0]
- bar_flat in [-0.6, -0.4, -0.25, -0.15, 0, 0.15]
  (negative flat is a nonzero bonus, signed shaping)
- bar_temp in [0.7, 0.85, 1.0, 1.15, 1.3]
- bar_per in [-0.2, -0.1, 0, 0.1]
  (negative per is a per-checker bonus)
- count-1 shaping: log q(c) plus b1 if abs(c) equals 1,
  b1 in [0.15, 0.3], applied to q before DP, renormalized
- combos: (flat -0.25, temp 0.85), (flat -0.25, gamma 1.0),
  (flat -0.15, temp 0.85, gamma 1.5)

## Pre-registered bar crop context variants (frozen head)

Feature-grid shift test-time averaging on bar crops only,
average raw q over shifts, then temperature as usual:
- C_dx: column shifts [-1, 0, 1] cells (4 px each)
- C_dy: row shifts [-2, 0, 2] cells (8 px each)
- C_cross: [(0,0), (-1,0), (1,0), (0,-2), (0,2)] in (col,row)
Edge handling is edge replication; masked neighbor columns stay
masked in the stored crop, so this tests registration robustness
of the existing crop, not unmasking neighbors.

## Pre-registered bar head retraining variants

Warm start bar head from v10 bar weights. Point weights frozen
and copied byte-equal. One shared synthetic training set:
2600 boards, variants id and auto_jitter, v10 slice mix
(train/mild 0.45, clean/mild 0.25, tilt/mild 0.10, dim/mild
0.05, hand/mild 0.05, overlap/mild 0.05,
clean/registration 0.05), seed0 661100.
- Positions: forced signed bar sampler, other side bar zero
  (single signed label, as the head was trained): signed bar
  0 with p 0.32, plus/minus 1 with p 0.17 each, plus/minus 2
  with p 0.09 each, plus/minus 3 with p 0.05 each, plus/minus
  4 with p 0.02 each, plus/minus 5 with p 0.01 each. Remaining
  checkers per side distributed over points and borne off,
  15 per side, one color per point.
- Themes, 200 slots: classic 18, hue-augmented 18, saturated
  18, real-board 36, hard pairs 45, Malta/Oslo 27, new generic
  close pairs 38 (grey versus brown, pale grey versus white,
  red versus black, mint versus grey, green versus orange,
  cream versus pale yellow, blue versus black-grey; positive
  always the lighter set, no labeled frame copied).
- Bar examples: both vertical crops per board row, signed
  label, class weights inverse sqrt frequency capped 0.3..3.
- T1 loss bar_nonzero 2.0, bar_empty 1.0. T2 loss bar_nonzero
  3.0, bar_empty 1.2. Same data, same order seed. Four epochs,
  lr per epoch [0.0008, 0.0006, 0.00045, 0.0003].
- Snapshots, alpha interpolation toward v10 bar weights:
  T1 e2a50, e2a100, e4a50, e4a75, e4a100;
  T2 e2a100, e4a50, e4a100.
Trained heads are evaluated at baseline DP gamma 2.0, and also
crossed with the single best decode config from the frozen-head
grid by the selection score below (pre-registered cross, one
config only). Crop context variants are evaluated on the frozen
head only, plus crossed onto the best trained head if a trained
head passes guardrails (pre-registered).

## Guardrails and selection score

A candidate is adoptable only if, versus reproduced baseline:
- Synthetic pooled id+jitter: nonzero strip recall up at least
  2 points OR signed accuracy up at least 1.5 points; empty FP
  rate up at most 0.5 points; exact down at most 0.5 points;
  mean corrections worse by at most 0.02.
- Expanded94 auto (development-set): bar nonzero count not
  down, empty FP up at most 1 strip, exact not down, mean
  corrections worse by at most 0.05, macro bar strip accuracy
  not down.
- Expanded94 manual (development-set): bar nonzero down at
  most 1, empty FP up at most 1 strip, exact not down.
- Decline and confident-wrong do not regress on expanded94.
Among adoptable candidates, rank by selection score:
mean synthetic signed accuracy (id, jitter) plus 0.5 times
pooled synthetic nonzero recall minus pooled synthetic empty
FP rate plus 0.5 times expanded94 auto macro bar strip
accuracy. Anything outside the grids above is post-hoc and
will be flagged as such, not used for adoption without a
fresh-seed confirmation.
