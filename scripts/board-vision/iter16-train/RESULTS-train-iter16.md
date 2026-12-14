# Board vision v16 training results (iteration 16, train worker)

Milder shadow training without the cast-shadow style change, plus
auto-corner strip distribution matching, warm started from v14
point head G36e1a10, bar head frozen byte-equal from F2e2a275 in
every candidate (verified below), single-observation bar DP
gamma 2.0 and bar margin tau 0.55 decline gate at evaluation.
Mandatory human review retained, decline threshold 0.6,
temperature 1.12. Downloaded frames are local evaluation data
only, never committed. No real labels used in training. No push,
no merge, no checkpoint, label, or manifest edits by this worker.
Synthetic numbers are not real-photo accuracy. No em dashes.

Selection protocol, stated plainly: candidate grid, guardrails,
score, and adoption bar were pre-registered in
PREREGISTRATION-v16.md before candidate training or evaluation on
the registered sets. Selection used ONLY held-out synthetic with
fresh seeds (general 400 boards seed0 1610900, close-pair 240
boards seed0 1611900, shadow 160 boards seed0 1612900,
Gibraltar-like 80 and London-like 80 boards seed0 1613900 and
1614900, theme seeds disjoint from training) plus expanded94
per-source macro and leave-one-source-out (LOSO) macro range.
Expanded94 is a development-set and every expanded94 number below
is a development-set number. Pristine32, pristine38, new sources,
and all221 were never evaluated, tuned on, or used for selection
by this worker. Honest cells were not spent. No post-hoc
candidates were evaluated. The training code was smoke-tested once
on reduced board counts before the registered run (smoke-v16.log,
hit its 280 second cap after the A36 arm both epochs, smoke
outputs deleted, no design change). The first expanded94
evaluation attempt was killed by a runtime restart during
C36e1a10 auto (eval-v16-attempt1-killed.log); the evaluation was
rerun unchanged and reproduced attempt 1 numbers where they
overlap. Attempt 1 partial numbers played no part in selection
beyond that reproducibility check.

## Verdict first

Reject all 18 candidates, keep v14 G36e1a10. No candidate passes
the pre-registered adoption bar, and no coordinator honest-cell
check is warranted for any v16 candidate. No per-frame prediction
files are saved for adoption, since none is adopted; the
expanded94 per-frame dumps written during evaluation were
deleted.

Three separate reasons, any one of which rejects all:

- Exact guardrail: only 7 of 18 candidates keep expanded94 auto
  exact 11/94 (development-set); the other 11 fall to 9 or 10/94
  (development-set). In the auto-matched A arms exact 11/94
  (development-set) survives only at epoch 1 alpha 0.02 in both
  arms; alpha 0.05 already costs one exact board and alpha 0.10
  costs two (development-set). The control C36 arm keeps exact
  11/94 (development-set) in 5 of 6 snapshots, so auto-corner
  strip matching did not protect exact boards in this run; if
  anything the control retained exact better, on counts of one or
  two boards.
- Score bar: best candidate by pre-registered score is A36e1a10
  at 0.6917 versus 0.6906 baseline, plus 0.0012, below the plus
  0.0015 adoption bar, and it fails exact at 9/94
  (development-set) anyway.
- Synthetic confident-wrong cap: every candidate is 28 to 30,
  above the absolute cap of 22. Calibration note, stated plainly:
  the v14 baseline itself is 28 on these fresh selection sets, so
  the cap carried over from iteration 14 selection sets is not
  calibrated to this distribution and no candidate near v14 could
  pass it. The verdict does not hinge on the cap alone: every
  candidate also fails at least one other guardrail, and the best
  score gain is below the score bar. A future pre-registration
  should set this cap relative to the same-set baseline; it was
  not changed retroactively here.

Baseline v14 reproduced, expanded94 auto (development-set):
exact 11/94, per-point 78.4 percent, corrections 5.28, empty
91.7, occupied 65.7, macro per-point 74.8, macro occupied 60.0,
LOSO macro per-point 73.1 to 76.2, LOSO macro occupied 57.2 to
62.4, sign flips 65, bar nonzero 10/19, bar empty false positives
0, decline 100 percent, confident-wrong 0. Expanded94 manual
(development-set): exact 11/94, per-point 81.4, corrections 4.57,
empty 96.0, occupied 67.4, macro 78.3/63.7, bar nonzero 8/19,
decline 100 percent, confident-wrong 0. This matches the iter14
and iter15 expanded94 cells for the same candidate
(development-set).

Closest candidates: A36e1a02 and A72e1a02 and C36e2a02 keep exact
11/94 auto and manual (development-set), macro and occupied at
baseline (development-set), decline 100 percent and
confident-wrong 0 (development-set), and fail only the synthetic
general per-point strict gain (87.9 percent, not strictly above
the 87.92 percent baseline at full precision) and the
confident-wrong cap (28 or 29 versus cap 22, baseline 28). Their
score gains are plus 0.0002 to plus 0.0003, far below the score
bar. There is no near-miss adoption here; the movement at alpha
0.02 is essentially v14 with noise-level synthetic change.

Manual corners again move slightly the other way: every candidate
keeps expanded94 manual exact 11/94 (development-set) and manual
per-point reaches 81.5 and manual occupied 67.6 versus 81.4 and
67.4 for v14 (development-set), while auto per-point stays 78.3
to 78.4 and auto occupied 65.5 to 65.7 versus 78.4 and 65.7
(development-set). The milder shadow distribution removes the
larger iteration 15 auto regression in per-point and occupied
(iteration 15 auto occupied fell to 64.8 to 65.5,
development-set), but exact boards still fall as alpha grows.
Decline is 100 percent and confident-wrong is 0 on expanded94
auto and manual for baseline and every candidate
(development-set). Bar nonzero is 10/19 auto and 8/19 manual with
0 bar false positives for baseline and every candidate
(development-set).

## Guardrail pass/fail, all 18 candidates

Hard guardrails, pre-registered: expanded94 auto exact at least
11/94 and manual at least 10/94 (development-set), decline 100
percent and confident-wrong 0 on expanded94 (development-set),
synthetic general jitter per-point above v14, shadow jitter
occupied above v14, close jitter occupied at least v14, targeted
jitter per-point above v14, synthetic general and close jitter
exact not below v14, shadow jitter exact at least baseline minus
2, synthetic confident-wrong pooled at most 22, LOSO macro
per-point and occupied not below v14 (development-set),
expanded94 auto occupied at least v14 and empty at least 90.6
percent (development-set), synthetic general jitter empty within
0.5 points, bar head frozen byte-equal. Failure counts over 18
candidates: synthetic confident-wrong cap 18 (baseline itself 28
on these sets, see calibration note above), expanded auto exact
11 (development-set), macro 11 (development-set), synthetic
general per-point strict gain 10, expanded auto occupied 9
(development-set), synthetic general exact 3, synthetic shadow
occupied 2. Every other guardrail passes for every candidate,
including manual exact 11/94 for all (development-set), decline
100 percent and confident-wrong 0 (development-set), close and
targeted synthetic gains, and bar byte-equality. Adoptable
candidates: none.

| Candidate | Score | Exp auto exact (dev) | Exp auto pp/occ (dev) | Macro pp/occ (dev) | Exp man exact (dev) | Syn gen/close/shadow exact | Shadow occ | Syn conf-wrong | Failed guardrails |
|---|---|---|---|---|---|---|---|---|---|
| v14 | 0.6906 | 11/94 | 78.4/65.7 | 74.8/60.0 | 11/94 | 83/400, 17/240, 14/160 | 66.8 | 28 | syn_gen_pp,syn_shadow_occ,syn_targeted_pp,syn_conf_wrong |
| A36e1a10 | 0.6917 | 9/94 | 78.4/65.7 | 74.8/60.1 | 11/94 | 85/400, 17/240, 14/160 | 66.8 | 30 | exp_exact,syn_conf_wrong |
| A72e2a10 | 0.6916 | 9/94 | 78.4/65.6 | 74.7/60.0 | 11/94 | 84/400, 17/240, 14/160 | 67.0 | 30 | exp_exact,syn_conf_wrong,macro,exp_occupied |
| A72e2a05 | 0.6911 | 9/94 | 78.4/65.6 | 74.7/60.0 | 11/94 | 83/400, 17/240, 14/160 | 66.9 | 29 | exp_exact,syn_conf_wrong,macro,exp_occupied |
| A36e1a05 | 0.6910 | 10/94 | 78.4/65.7 | 74.8/60.0 | 11/94 | 82/400, 17/240, 14/160 | 66.8 | 29 | exp_exact,syn_gen_pp,syn_gen_exact,syn_conf_wrong |
| A72e1a05 | 0.6910 | 10/94 | 78.4/65.7 | 74.8/60.0 | 11/94 | 82/400, 17/240, 14/160 | 66.8 | 29 | exp_exact,syn_gen_exact,syn_conf_wrong |
| A72e1a10 | 0.6910 | 9/94 | 78.3/65.5 | 74.7/59.9 | 11/94 | 84/400, 17/240, 14/160 | 66.9 | 30 | exp_exact,syn_conf_wrong,macro,exp_occupied |
| A72e1a02 | 0.6909 | 11/94 | 78.4/65.7 | 74.8/60.0 | 11/94 | 83/400, 17/240, 14/160 | 66.9 | 29 | syn_gen_pp,syn_conf_wrong |
| A36e2a05 | 0.6909 | 9/94 | 78.3/65.5 | 74.7/60.0 | 11/94 | 82/400, 17/240, 14/160 | 66.9 | 29 | exp_exact,syn_gen_pp,syn_gen_exact,syn_conf_wrong,macro,exp_occupied |
| C36e2a05 | 0.6909 | 11/94 | 78.4/65.7 | 74.7/59.9 | 11/94 | 83/400, 17/240, 14/160 | 66.9 | 29 | syn_gen_pp,syn_conf_wrong,macro |
| C36e2a02 | 0.6908 | 11/94 | 78.4/65.7 | 74.8/60.0 | 11/94 | 83/400, 17/240, 14/160 | 66.8 | 28 | syn_gen_pp,syn_conf_wrong |
| C36e1a02 | 0.6908 | 11/94 | 78.4/65.7 | 74.8/60.0 | 11/94 | 83/400, 17/240, 14/160 | 66.8 | 29 | syn_gen_pp,syn_shadow_occ,syn_conf_wrong |
| A36e1a02 | 0.6908 | 11/94 | 78.4/65.7 | 74.8/60.0 | 11/94 | 83/400, 17/240, 14/160 | 66.8 | 28 | syn_gen_pp,syn_conf_wrong |
| A36e2a02 | 0.6908 | 10/94 | 78.4/65.6 | 74.7/60.0 | 11/94 | 83/400, 17/240, 14/160 | 66.9 | 28 | exp_exact,syn_gen_pp,syn_conf_wrong,macro,exp_occupied |
| C36e1a05 | 0.6907 | 11/94 | 78.4/65.7 | 74.7/59.9 | 11/94 | 83/400, 17/240, 14/160 | 66.9 | 29 | syn_gen_pp,syn_conf_wrong,macro |
| A72e2a02 | 0.6907 | 10/94 | 78.4/65.6 | 74.7/60.0 | 11/94 | 83/400, 17/240, 14/160 | 66.9 | 29 | exp_exact,syn_gen_pp,syn_conf_wrong,macro,exp_occupied |
| C36e1a10 | 0.6907 | 11/94 | 78.4/65.6 | 74.7/59.9 | 11/94 | 86/400, 17/240, 14/160 | 66.8 | 28 | syn_shadow_occ,syn_conf_wrong,macro,exp_occupied |
| C36e2a10 | 0.6906 | 9/94 | 78.3/65.5 | 74.6/59.8 | 11/94 | 84/400, 17/240, 14/160 | 67.0 | 29 | exp_exact,syn_conf_wrong,macro,exp_occupied |
| A36e2a10 | 0.6906 | 9/94 | 78.3/65.5 | 74.7/59.9 | 11/94 | 84/400, 17/240, 14/160 | 66.8 | 30 | exp_exact,syn_conf_wrong,macro,exp_occupied |

Baseline row guardrail failures are the strict synthetic gain
conditions against itself plus the confident-wrong cap, which the
baseline itself exceeds on these sets (28 versus cap 22).
Decline is 100 percent and confident-wrong is 0 on expanded94
auto and manual for every candidate and baseline
(development-set).

## What the levers did, honestly

- Milder shadow without cast: synthetic gains are now tiny.
  General jitter per-point 87.92 baseline to at most 87.98,
  general exact 83/400 to at most 86/400 (C36e1a10), close
  occupied 63.7 to at most 64.2, shadow occupied 66.8 to at most
  67.0, shadow exact flat at 14/160 for baseline and every
  candidate, targeted per-point 78.0 to at most 78.2. The mild
  no-cast shadow selection distribution is much easier than the
  iteration 15 strong shadow distribution (baseline shadow
  per-point 77.6 and occupied 66.8 here versus 66.4 and 59.0 in
  iteration 15), so counts are not comparable across iterations.
  On the development-set, auto per-point and occupied are
  essentially flat instead of regressing as in iteration 15
  (development-set), but exact still falls with alpha in the A
  arms (development-set). Milder shadow fixed the occupied
  regression, not the exact fragility, and bought almost no
  synthetic gain.
- Auto-corner strip matching: the A versus C contrast does not
  support the lever as implemented. Exact 11/94 (development-set)
  in 2 of 12 A snapshots versus 5 of 6 C snapshots. At epoch 1
  alpha 0.10, A36 macro is slightly better (74.8/60.1 versus
  C36 74.7/59.9, development-set) but exact is 9/94 versus 11/94
  (development-set). Training on 2650 of 2650 auto-jitter rows
  instead of 1550 of 2650 did not make the head more robust to
  real auto corners on the development-set; the measured affine
  warp distribution may already be saturated in v14 training, or
  the residual auto error is not affine-shaped. Counts are one
  or two boards, so this is directional, not proof.
- Alpha: the cliff is between 0.02 and 0.05 in the A arms at
  epoch 1 (exact 11 to 10 to 9 across alpha 0.02, 0.05, 0.10,
  development-set) and epoch 2 is worse than epoch 1 at matched
  alpha in A arms. In the control arm exact survives to alpha
  0.10 at epoch 1 and alpha 0.05 at epoch 2 (development-set).
  Very small alpha preserves exact but gains nothing measurable;
  the score gain at alpha 0.02 is plus 0.0002 to plus 0.0003.
- Board loss lambda 72 versus 36 in the A arms: indistinguishable
  on exact (development-set), slightly better synthetic shadow
  at epoch 2 alpha 0.10 (shadow occupied 67.0, targeted exact
  35/320), epoch loss lower (A36 epoch 1 0.6476, A72 0.6415;
  epoch 2 0.6385 versus 0.6307). No adoption credit.

## Context cells (not re-evaluated here)

All221 auto for v14 (coordinator cells): exact 21/221,
per-point 76.6 percent, corrections 5.79, occupied 62.4 percent,
decline 100 percent, confident-wrong 0. Expanded94 is a
development-set (exact 11/94 for v14, development-set).
Pristine32 and pristine38 were not touched by this worker.

## V16 changes

Code in sim-prototype-v16/ (prototype_v16.py copied from v15 with
shadow_mild mode only: cast strength exactly 0, shadow_len 3 to
7, shadow_alpha 70 to 120, stack_shade 0.15 to 0.35, contrast
compression 0.85 to 0.97, brightness 0.85 to 1.00; inference_v16.py;
train_v16.py), eval_v16.py, select_v16.py, bar_dp.py copied from
iter15-train. Training rows 2650 per dataset (main 1100 boards x2
variants, shadow 150, tall 150, targeted 150 auto_jitter-only
chunks; no close chunk). A dataset jitter rows 2650 of 2650, C
dataset 1550 of 2650. Workers 2, threads capped at 2. Train wall
3924 seconds under shared CPU contention (load average about 4
during rendering; user time 22 minutes 31 seconds), train render
433 seconds, selection render 331 seconds, expanded94 evaluation
rerun 275 seconds. The registered design is smaller than
iteration 15 (2650 rows, 3 arms x 2 epochs, 18 snapshots versus
3000 rows, 3 arms x 3 epochs, 36 snapshots); the longer wall time
is contention, not design size. Unique-board height share of
occupied: h1 37.4, h2 30.1, h3 16.9, h4 6.2, h5 4.5, h6 2.4,
h7 2.5 percent; empty fraction 49.7 percent. Themes of 180 as
registered: classic 18, aug 12, sat 12, real 45, hard 21,
Malta/Oslo 9, close 18, Gibraltar 9, London 12, shadow 24.
Corner jitter is the existing measured auto-corner affine
distribution, unchanged; only its share of training rows changed
in the A arms.

## Bar head frozen verification

Bar array hash (sha256 over PARAM_KEYS names and array bytes)
287be1e4b0c501f96bf4adbc2fb5dba2b0cbb83b00ed7a8d5de9b3307a99c52c
for F2e2a275 and for all eighteen candidates. Independent check
after training: every bar array byte-equal to F2e2a275
(np.array_equal per key) in every saved candidate file, 18 of
18. No candidate is adopted, so no chosen weights path or hash is
issued; v14 model_v14_candidateG36e1a10.npz (sha256
844adc8fbd7deb070057cfb89ba2bd1274d3023075b5b019d65628d2c23884a3)
remains the candidate point head.

## Target bar status and next levers

Not met, and unchanged by this iteration: best cells remain v14
exact 11/94 expanded94 auto and manual (development-set), all221
auto exact 21/221, per-point 76.6, corrections 5.79, decline 100
percent, against targets of 75 to 90 percent exact, 98 percent
per-point, at most 1.0 corrections. Mandatory review remains
essential. Next levers, in order: (1) exact boards are fragile to
any point-head movement at alpha 0.05 and above in auto-matched
training and at epoch 2 generally, while alpha 0.02 gains
nothing, so further warm-start fine-tuning of this head looks
like a dead end unless an exact-preserving constraint or a much
lower learning rate with a real synthetic gain appears;
(2) recalibrate the synthetic confident-wrong cap relative to the
same-set baseline in the next pre-registration, since the
absolute cap of 22 is below the v14 baseline of 28 on current
selection sets; (3) auto-corner quality itself (diagonal corner
detection, separate worker), since strip distribution matching
did not transfer; (4) coordinator honest cells stay unspent for
v16, since no candidate passed the development-set guardrail.

## Reproduction commands

Run from ~/workspace/board-vision-sim-loop/iter16-train.
Pure numpy, system python3, no torch, CPU only, workers 2.

    cd sim-prototype-v16 && python3 train_v16.py --workers 2 > ../train-v16.log 2>&1
    cd ..
    MODELS="v14=v14"; for v in A36 A72 C36; do for e in 1 2; do for a in 02 05 10; do MODELS="$MODELS,${v}e${e}a${a}=model_v16_candidate${v}e${e}a${a}.npz"; done; done; done
    python3 eval_v16.py --models "$MODELS" > eval-v16.log 2>&1
    python3 select_v16.py > select-v16.log 2>&1

## Files

- RESULTS-train-iter16.md, PREREGISTRATION-v16.md,
  metrics-v16.json (combined synthetic plus expanded94 selection,
  development-set flagged), metrics-v16-expanded94.json,
  train-v16-info.json, train-v16.log, smoke-v16.log, eval-v16.log,
  eval-v16-attempt1-killed.log, select-v16.log
- model_v16_candidate{A36,A72,C36}e{1,2}a{02,05,10}.npz
  (18 candidates; none adopted, keep v14)
- sim-prototype-v16/prototype_v16.py, inference_v16.py,
  train_v16.py; eval_v16.py, select_v16.py, bar_dp.py
