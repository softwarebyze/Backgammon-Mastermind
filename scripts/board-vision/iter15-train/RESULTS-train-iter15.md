# Board vision v15 training results (iteration 15, train worker)

Occupied, shadow, and low-contrast training improvement attempt
with exact guardrail, warm started from v14 point head G36e1a10,
bar head frozen byte-equal from F2e2a275 in every candidate
(verified below), single-observation bar DP gamma 2.0 and bar
margin tau 0.55 decline gate at evaluation. Mandatory human
review retained, decline threshold 0.6, temperature 1.12.
Downloaded frames are local evaluation data only, never
committed. No real labels used in training. No push, no merge,
no checkpoint, label, or manifest edits by this worker.
Synthetic numbers are not real-photo accuracy. No em dashes.

Selection protocol, stated plainly: candidate grid, guardrails,
score, and adoption bar were pre-registered in
PREREGISTRATION-v15.md before candidate training or evaluation
on the registered sets. Selection used ONLY held-out synthetic
with fresh seeds (general 400 boards seed0 1510900, close-pair
240 boards seed0 1511900, shadow 160 boards seed0 1512900,
Gibraltar-like 80 and London-like 80 boards seed0 1513900 and
1514900, theme seeds disjoint from training) plus expanded94
per-source macro and leave-one-source-out (LOSO) macro range.
Expanded94 is a development-set and every expanded94 number
below is a development-set number. Pristine30, pristine38, new
sources, and all221 were never evaluated, tuned on, or used
for selection by this worker. Honest cells were not spent. No
post-hoc candidates were evaluated. The training code was
smoke-tested once on reduced board counts before the registered
run (smoke-v15.log, hit its 280 second cap, smoke outputs
deleted, one import bug fix only). The first registered run
was killed by a runtime restart during R36 epoch 2 after 28 of
36 snapshots (train-v15-attempt1-killed.log, partial outputs
deleted); the registered run was then rerun unchanged with the
same seeds and completed in 1909 seconds, reproducing attempt 1
numbers where they overlap, as expected from fixed seeds.
Attempt 1 partial numbers played no part in selection.

## Verdict first

Reject all 36 candidates, keep v14 G36e1a10. No candidate
passes the pre-registered adoption bar. The binding failures
are development-set: every candidate loses expanded94 auto
exact boards (best 10/94 versus v14 11/94, development-set),
every candidate is below v14 on expanded94 auto macro
per-point and macro occupied (development-set), and every
candidate is below v14 on expanded94 auto occupied
(development-set). Synthetic gains are real on the held-out
synthetic sets but do not transfer to the development-set auto
corners in this run, so under the pre-registered bar there is
nothing to adopt and no coordinator honest-cell check is
warranted for any v15 candidate. No per-frame prediction files
are saved for adoption, since none is adopted; the expanded94
per-frame dumps written during evaluation were deleted.

- Baseline v14 reproduced, expanded94 auto (development-set):
  exact 11/94, per-point 78.4 percent, corrections 5.28, empty
  91.7, occupied 65.7, macro per-point 74.8, macro occupied
  60.0, LOSO macro per-point 73.1 to 76.2, LOSO macro occupied
  57.2 to 62.4, sign flips 65, bar nonzero 10/19, bar empty
  false positives 0, decline 100 percent, confident-wrong 0.
  Expanded94 manual (development-set): exact 11/94, per-point
  81.4, corrections 4.57, empty 96.0, occupied 67.4, macro
  78.3/63.7, bar nonzero 8/19, decline 100 percent,
  confident-wrong 0. This matches the iter14 expanded94 cells
  for the same candidate.
- Best candidate by pre-registered score, G72e2a20, score
  0.6776 versus 0.6749 baseline, plus 0.0027, above the plus
  0.0015 score bar, but it fails four guardrails: expanded94
  auto exact 7/94 (development-set), macro and occupied below
  baseline (development-set), and synthetic confident-wrong
  pooled 23, above the absolute bar of 22 (v14 pooled count
  from iter14 selection; v14 on these same synthetic sets is
  18). Its synthetic auto_jitter numbers are the strongest
  shadow slice in the grid: general per-point 88.8 versus 88.7,
  exact 99/400 versus 95/400; close-pair occupied 63.4 versus
  62.8, exact 18/240 versus 16/240; targeted per-point 75.0
  versus 73.9; shadow per-point 68.6 versus 66.4, occupied
  60.1 versus 59.0, exact 7/160 versus 5/160. The synthetic
  improvement and the development-set regression coexist; the
  guardrail, not the score, decides.
- Closest to the exact guardrail: eight candidates reach
  expanded94 auto exact 10/94 (development-set), all at alpha
  0.05 or 0.10 or R36/G72 epoch 1 alpha 0.15, with per-point
  78.2 to 78.3 and occupied 65.4 to 65.5 (development-set),
  still below v14 on exact, macro, and occupied. Even alpha
  0.05 toward trained loses one exact board and a little
  macro occupied in every arm, so the step-size cliff iter14
  saw at alpha 0.2 has moved to below alpha 0.05 for this
  stronger-shadow distribution, or the distribution shift
  itself costs auto-corner exact boards at any step size
  tried.
- Manual corners move the other way: every candidate keeps
  expanded94 manual exact 11/94 (development-set) and most
  improve manual per-point to 81.5 or 81.6 and manual occupied
  to 67.5 to 67.9 versus 81.4 and 67.4 (development-set). The
  regression is specific to auto corners, consistent with the
  stronger shadow style and heavier shadow and close theme
  share shifting the point head away from the auto-corner
  strip distribution while helping clean manual strips and
  synthetic jitter strips.
- Synthetic confident-wrong pooled: v14 18 on these sets,
  candidates 17 to 24. Only G72e2a20 (23) and R36e2a20 (24)
  break the absolute bar of 22. Decline is 100 percent and
  confident-wrong is 0 on expanded94 auto and manual for
  baseline and every candidate (development-set). Bar nonzero
  is 10/19 auto and 8/19 manual with 0 bar false positives for
  baseline and every candidate (development-set).

## Guardrail pass/fail, all 36 candidates

Hard guardrails, pre-registered: expanded94 auto exact at
least 11/94 and manual at least 10/94 (development-set),
decline 100 percent and confident-wrong 0 on expanded94
(development-set), synthetic general jitter per-point above
v14, shadow jitter occupied above v14, close jitter occupied
at least v14, targeted jitter per-point above v14, synthetic
general and close jitter exact not below v14, shadow jitter
exact at least baseline minus 2, synthetic confident-wrong
pooled at most 22, LOSO macro per-point and occupied not
below v14 (development-set), expanded94 auto occupied at
least v14 and empty at least 90.6 percent (development-set),
synthetic general jitter empty within 0.5 points, bar head
frozen byte-equal. Failure counts over 36 candidates:
expanded auto exact 36, macro 36, expanded auto occupied 36,
synthetic confident-wrong 2, synthetic general exact 1
(G36e1a05, 94/400 versus 95/400), synthetic shadow occupied
1 (R36e2a05, not strictly above baseline). Every other
guardrail passes for every candidate, including all synthetic
per-point and occupied gain conditions except the one shadow
case, and manual exact 11/94 for all (development-set).
Adoptable candidates: none. Score gain alone does not adopt.

| Candidate | Score | Exp auto exact (dev) | Exp auto pp/occ (dev) | Macro pp/occ (dev) | Exp man exact (dev) | Syn gen/close/shadow exact | Shadow occ | Syn conf-wrong | Failed guardrails |
|---|---|---|---|---|---|---|---|---|---|
| v14 | 0.6749 | 11/94 | 78.4/65.7 | 74.8/60.0 | 11/94 | 95/400, 16/240, 5/160 | 59.0 | 18 | syn_general_jitter_pp_above_v14,syn_shadow_jitter_occupied_above_v14,syn_targeted_jitter_pp_above_v14 |
| G72e2a20 | 0.6776 | 7/94 | 78.0/64.9 | 74.7/59.9 | 11/94 | 99/400, 18/240, 7/160 | 60.1 | 23 | exp_exact_at_least_11,syn_confident_wrong_pooled_at_most_22,macro,exp_occupied_at_least_v14 |
| G72e3a20 | 0.6774 | 8/94 | 78.0/64.9 | 74.7/59.9 | 11/94 | 99/400, 18/240, 7/160 | 60.0 | 21 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| G72e2a15 | 0.6770 | 8/94 | 78.0/64.9 | 74.7/59.9 | 11/94 | 99/400, 19/240, 5/160 | 59.9 | 20 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| R36e2a20 | 0.6767 | 7/94 | 78.0/64.8 | 74.7/59.8 | 11/94 | 99/400, 18/240, 7/160 | 59.9 | 24 | exp_exact_at_least_11,syn_confident_wrong_pooled_at_most_22,macro,exp_occupied_at_least_v14 |
| R36e3a20 | 0.6758 | 8/94 | 78.0/64.9 | 74.4/59.5 | 11/94 | 100/400, 18/240, 7/160 | 60.1 | 22 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| R36e1a20 | 0.6756 | 9/94 | 78.2/65.3 | 74.6/59.7 | 11/94 | 98/400, 18/240, 7/160 | 59.7 | 19 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| R36e3a15 | 0.6754 | 9/94 | 78.1/65.2 | 74.5/59.7 | 11/94 | 100/400, 19/240, 5/160 | 59.7 | 21 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| R36e1a15 | 0.6753 | 10/94 | 78.2/65.4 | 74.5/59.7 | 11/94 | 97/400, 18/240, 5/160 | 59.6 | 18 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| G72e1a15 | 0.6753 | 10/94 | 78.1/65.3 | 74.5/59.7 | 11/94 | 98/400, 18/240, 5/160 | 59.7 | 18 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| G72e1a20 | 0.6752 | 8/94 | 78.1/65.1 | 74.6/59.6 | 11/94 | 98/400, 18/240, 6/160 | 59.7 | 18 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| R36e3a10 | 0.6751 | 9/94 | 78.2/65.3 | 74.6/59.7 | 11/94 | 98/400, 18/240, 5/160 | 59.4 | 19 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| R36e3a05 | 0.6750 | 9/94 | 78.3/65.5 | 74.7/59.9 | 11/94 | 97/400, 17/240, 5/160 | 59.0 | 18 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| G36e3a20 | 0.6748 | 8/94 | 78.0/64.8 | 74.4/59.4 | 11/94 | 97/400, 18/240, 6/160 | 59.9 | 19 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| G36e2a15 | 0.6748 | 8/94 | 78.0/64.8 | 74.4/59.4 | 11/94 | 99/400, 19/240, 5/160 | 59.9 | 19 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| R36e1a05 | 0.6748 | 10/94 | 78.3/65.5 | 74.7/59.9 | 11/94 | 97/400, 18/240, 5/160 | 59.0 | 18 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| R36e2a15 | 0.6747 | 9/94 | 78.0/64.9 | 74.4/59.4 | 11/94 | 99/400, 19/240, 6/160 | 59.9 | 21 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| G36e2a20 | 0.6747 | 8/94 | 78.0/64.8 | 74.4/59.1 | 11/94 | 98/400, 18/240, 7/160 | 60.1 | 20 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| R36e1a10 | 0.6747 | 10/94 | 78.2/65.4 | 74.6/59.8 | 11/94 | 97/400, 18/240, 5/160 | 59.2 | 18 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| G36e3a05 | 0.6747 | 9/94 | 78.3/65.5 | 74.6/59.8 | 11/94 | 96/400, 18/240, 5/160 | 59.1 | 18 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| G36e1a10 | 0.6747 | 10/94 | 78.3/65.5 | 74.7/59.8 | 11/94 | 97/400, 18/240, 5/160 | 59.0 | 18 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| G36e3a15 | 0.6746 | 9/94 | 78.0/65.0 | 74.4/59.5 | 11/94 | 99/400, 19/240, 5/160 | 59.7 | 18 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| G36e1a20 | 0.6745 | 8/94 | 78.1/65.0 | 74.4/59.5 | 11/94 | 97/400, 17/240, 6/160 | 59.8 | 17 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| G72e1a10 | 0.6745 | 10/94 | 78.2/65.4 | 74.6/59.8 | 11/94 | 97/400, 18/240, 5/160 | 59.1 | 18 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| G72e3a15 | 0.6744 | 9/94 | 78.0/64.9 | 74.4/59.4 | 11/94 | 99/400, 19/240, 5/160 | 59.7 | 18 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| G72e3a05 | 0.6744 | 9/94 | 78.2/65.4 | 74.6/59.7 | 11/94 | 97/400, 18/240, 5/160 | 59.1 | 18 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| G36e1a05 | 0.6744 | 10/94 | 78.3/65.5 | 74.6/59.8 | 11/94 | 94/400, 18/240, 5/160 | 59.1 | 17 | exp_exact_at_least_11,syn_general_jitter_exact_not_below_v14,macro,exp_occupied_at_least_v14 |
| G36e1a15 | 0.6744 | 9/94 | 78.1/65.1 | 74.4/59.5 | 11/94 | 98/400, 18/240, 5/160 | 59.6 | 18 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| G72e2a05 | 0.6744 | 9/94 | 78.2/65.4 | 74.6/59.7 | 11/94 | 97/400, 18/240, 5/160 | 59.1 | 18 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| G72e1a05 | 0.6743 | 10/94 | 78.2/65.4 | 74.6/59.7 | 11/94 | 95/400, 18/240, 5/160 | 59.1 | 17 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| G36e3a10 | 0.6743 | 9/94 | 78.1/65.2 | 74.5/59.6 | 11/94 | 98/400, 18/240, 5/160 | 59.4 | 18 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| R36e2a05 | 0.6742 | 9/94 | 78.2/65.4 | 74.6/59.7 | 11/94 | 98/400, 18/240, 5/160 | 59.0 | 18 | exp_exact_at_least_11,syn_shadow_jitter_occupied_above_v14,macro,exp_occupied_at_least_v14 |
| G36e2a10 | 0.6742 | 9/94 | 78.1/65.1 | 74.5/59.5 | 11/94 | 97/400, 18/240, 5/160 | 59.5 | 19 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| R36e2a10 | 0.6742 | 9/94 | 78.1/65.1 | 74.5/59.5 | 11/94 | 98/400, 18/240, 5/160 | 59.4 | 19 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| G72e2a10 | 0.6741 | 9/94 | 78.1/65.1 | 74.5/59.5 | 11/94 | 98/400, 18/240, 5/160 | 59.4 | 19 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| G36e2a05 | 0.6741 | 9/94 | 78.2/65.3 | 74.6/59.6 | 11/94 | 96/400, 18/240, 5/160 | 59.1 | 18 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |
| G72e3a10 | 0.6740 | 9/94 | 78.1/65.1 | 74.5/59.5 | 11/94 | 98/400, 18/240, 5/160 | 59.4 | 18 | exp_exact_at_least_11,macro,exp_occupied_at_least_v14 |

Baseline row guardrail failures are the strict synthetic gain
conditions against itself and are not candidate failures.
Decline is 100 percent and confident-wrong is 0 on expanded94
auto and manual for every candidate and baseline
(development-set).

## What the levers did, honestly

- Stronger shadow style, heavier shadow themes (57/180 in
  main plus a 250-board shadow chunk), close-pair emphasis
  (30/180 in main plus a 250-board close chunk), and the
  longer 3-epoch lower-rate schedule together improve every
  held-out synthetic slice at alpha 0.15 to 0.20: general
  exact 95/400 to as high as 100/400, close exact 16/240 to
  18 or 19/240, shadow occupied 59.0 to as high as 60.1,
  targeted per-point 73.9 to as high as 75.1. That is the
  clearest synthetic shadow and close-pair gain in the loop
  so far. It does not transfer to expanded94 auto corners
  (development-set), where exact, macro, and occupied all
  fall at every alpha including 0.05. Either the strengthened
  shadow distribution is now off-distribution for real auto
  strips, or v14 already sits at a local optimum for the
  development-set auto distribution and any further movement
  along this direction trades real exact boards for synthetic
  ones. This worker cannot distinguish those without spending
  honest cells, and the pre-registered bar says not to.
- Board loss lambda 72 (G72) ranks at or above lambda 36
  (G36) at matched snapshots on score, and epoch loss falls
  faster with lambda (epoch 1 loss G36 0.6716, G72 0.6651,
  R36 0.6669; mean geometric-mean G 0.5586, 0.5637, 0.5649;
  epoch 3 loss 0.6358, 0.6287, 0.6325). The top three scores
  are all G72. But G72 also carries one of the two synthetic
  confident-wrong failures, and its development-set exact
  loss is the same as G36 at matched alpha. No adoption
  credit; the dose response is consistent with a small real
  synthetic effect that does not survive the exact guardrail.
- Doubled exact replay (R36) is indistinguishable from G36 on
  development-set exact at matched snapshots and slightly
  better on synthetic targeted exact (38 or 39/320 at alpha
  0.20 versus 36 or 37/320), with the worst synthetic
  confident-wrong count in the grid at R36e2a20 (24). Exact
  replay at double weight does not protect real exact boards
  here.
- Longer schedule: epoch 2 and 3 snapshots score higher than
  epoch 1 on synthetic shadow, but development-set auto exact
  is 7 to 10/94 at every epoch (development-set) with no
  epoch recovering 11/94. More epochs at lower rate do not
  fix the transfer gap; alpha, not epoch count, was the
  binding axis, and even alpha 0.05 fails.

## Context cells (not re-evaluated here)

All221 auto for v14 (coordinator cells): exact 21/221,
per-point 76.6 percent, corrections 5.79, occupied 62.4
percent, bar nonzero 17/50, bar empty false positives 6,
decline 100 percent, confident-wrong 0. Expanded94 is a
development-set (exact 11/94 for v14). Pristine30 and
pristine38 were not touched by this worker.

## V15 changes

Code in sim-prototype-v15/ (prototype_v15.py copied from v14
with stronger shadow style only: shadow_len 7 to 14,
shadow_alpha 130 to 190, stack_shade 0.30 to 0.50, cast
strength 0.35 to 0.65, contrast compression 0.55 to 0.80,
brightness 0.62 to 0.90; inference_v15.py; train_v15.py),
eval_v15.py, select_v15.py, bar_dp.py copied from
iter14-train. Training rows 3000 (1100 main boards id plus
auto_jitter, 250 shadow, 250 close, 150 tall, 150 targeted
auto_jitter-only chunks), workers 2, threads capped at 2,
train wall 1909 seconds on the rerun, train render 105
seconds, selection render 95 seconds. Unique-board height
share of occupied: h1 37.3, h2 30.2, h3 16.6, h4 6.4, h5 4.7,
h6 2.3, h7 2.4 percent; empty fraction 49.7 percent. Themes
of 180 as registered: classic 12, hue-augmented 9, saturated
9, real 27, hard 12, Malta/Oslo 6, close 30, Gibraltar 9,
London 9, shadow 57. Corner jitter is the existing measured
auto-corner affine distribution, unchanged.

## Bar head frozen verification

Bar array hash (sha256 over PARAM_KEYS names and array bytes)
287be1e4b0c501f96bf4adbc2fb5dba2b0cbb83b00ed7a8d5de9b3307a99c52c
for F2e2a275 and for all thirty-six candidates. Independent
check after training: every bar array byte-equal to F2e2a275
(np.array_equal per key) in every saved candidate file, 36 of
36. There was no synthetic reason to move the bar head; this
worker changes point-strip appearance only. No candidate is
adopted, so no chosen weights path or hash is issued; v14
model_v14_candidateG36e1a10.npz (sha256
844adc8fbd7deb070057cfb89ba2bd1274d3023075b5b019d65628d2c23884a3)
remains the candidate point head.

## Target bar status and next levers

Not met, by a wide margin, and unchanged by this iteration:
best cells remain v14 exact 11/94 expanded94 auto and manual
(development-set), all221 auto exact 21/221, per-point 76.6,
corrections 5.79, decline 100 percent, against targets of
75 to 90 percent exact, 98 percent per-point, at most 1.0
corrections. Mandatory review remains essential. Next
levers, in order: (1) do not push shadow strength further in
this direction; the synthetic gain with development-set auto
regression at alpha 0.05 says the distribution, not the step
size, is now the problem, so a future arm should test milder
shadow than v14 or shadow themes without the cast-shadow
style change, pre-registered the same way; (2) auto-corner
strip distribution itself, since manual corners improve while
auto corners regress under the same weights, which points at
corner quality or auto-strip registration rather than point
appearance; (3) diagonal corner detection (separate worker);
(4) coordinator honest cells stay unspent for v15, since no
candidate passed the development-set guardrail.

## Reproduction commands

Run from ~/workspace/board-vision-sim-loop/iter15-train.
Pure numpy, system python3, no torch, CPU only, workers 2.

    cd sim-prototype-v15 && python3 train_v15.py --workers 2 > ../train-v15.log 2>&1
    cd ..
    MODELS="v14=v14"; for v in G36 G72 R36; do for e in 1 2 3; do for a in 05 10 15 20; do MODELS="$MODELS,${v}e${e}a${a}=model_v15_candidate${v}e${e}a${a}.npz"; done; done; done
    python3 eval_v15.py --models "$MODELS" > eval-v15.log 2>&1
    python3 select_v15.py > select-v15.log 2>&1

## Files

- RESULTS-train-iter15.md, PREREGISTRATION-v15.md,
  metrics-v15.json (combined synthetic plus expanded94
  selection, development-set flagged),
  metrics-v15-expanded94.json, train-v15-info.json,
  train-v15.log, train-v15-attempt1-killed.log, smoke-v15.log,
  eval-v15.log, select-v15.log
- model_v15_candidate{G36,G72,R36}e{1,2,3}a{05,10,15,20}.npz
  (36 candidates; none adopted, keep v14)
- sim-prototype-v15/prototype_v15.py, inference_v15.py,
  train_v15.py; eval_v15.py, select_v15.py, bar_dp.py
