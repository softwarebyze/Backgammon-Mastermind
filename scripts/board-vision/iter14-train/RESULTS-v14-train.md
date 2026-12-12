# Board vision v14 training results (iteration 14, train worker)

Shadow and low-contrast themes plus cast-shadow style,
occupied-height emphasis, and board-level loss at geometric-mean
scale, warm started from v13 point head B1e2a20, bar head frozen
byte-equal from F2e2a275 in every candidate (verified below),
single-observation bar DP gamma 2.0 and bar margin tau 0.55
decline gate at evaluation. Mandatory human review retained,
decline threshold 0.6, temperature 1.12. Downloaded frames are
local evaluation data only, never committed. No real labels used
in training. No push, no checkpoint, label, manifest, or PR body
edits by this worker. Synthetic numbers are not real-photo
accuracy.

Selection protocol, stated plainly: candidate grid, guardrails,
score, and exact preference rule were pre-registered in
PREREGISTRATION-v14.md before candidate training or evaluation
on the registered sets. Selection used ONLY held-out synthetic
with fresh seeds (general 400 boards seed0 1410900, close-pair
240 boards seed0 1411900, shadow 160 boards seed0 1412900,
Gibraltar-like 80 and London-like 80 boards seed0 1413900 and
1414900, theme seeds disjoint from training) plus expanded94
per-source macro and leave-one-source-out (LOSO) macro range.
Expanded94 is partly development-set and every expanded94
number below is a development-set number. Pristine38, unseen,
additions, tilted, all221, and new iter14 sources were never
evaluated, tuned on, or used for selection by this worker.
Honest cells were not spent. No post-hoc candidates were
evaluated. The training code was smoke-tested once on reduced
board counts before the registered run; the smoke run hit its
600 second cap under CPU contention, smoke outputs were
deleted, and no design choice changed after it except removing
duplicate synthetic forward passes (probs computed once per set,
numbers identical by construction). The first registered run
was killed by SIGTERM at 1548 seconds during S0 epoch 2
(train-v14-attempt1-killed.log, partial outputs deleted); the
registered run was then rerun unchanged with the same seeds
and completed in 1235 seconds. Attempt 1 partial numbers played
no part in selection; the rerun reproduces them where they
overlap, as expected from fixed seeds.

## Verdict first

Recommend provisional adoption of G36e1a10 (geometric-mean board
loss lambda_geo 36, epoch 1, alpha 0.1 toward trained from v13),
pending the coordinator honest-cell check. It passes every
pre-registered guardrail at the preferred expanded94 auto exact
level and is the top-ranked adoptable candidate. Gains are
small and partly development-set, so this is not a real-photo
accuracy claim. The higher-scoring alpha 0.2 and 0.3 snapshots
all fail the synthetic close-pair exact guardrail, so the
guardrail, not the score, decides the step size again.

- Expanded94 auto (development-set), G36e1a10 versus v13:
  exact 11/94 both (hard guardrail at least 10/94, preference
  at least 11/94, both met), per-point 78.4 versus 78.2
  percent, corrections 5.28 versus 5.33, empty 91.7 versus
  91.6, occupied 65.7 versus 65.4, macro per-point 74.8 versus
  74.4, macro occupied 60.0 versus 59.4, LOSO macro per-point
  73.1-76.2 versus 72.8-75.8, LOSO macro occupied 57.2-62.4
  versus 56.6-62.1, sign flips 65 versus 66, occupied-to-empty
  151 versus 153, wrong-height same-sign 179 versus 180, bar
  nonzero 10/19 both, bar empty false positives 0 both, decline
  100 percent both, confident-wrong 0 both.
- Expanded94 manual (development-set), G36e1a10 versus v13:
  exact 11/94 both, per-point 81.4 versus 81.3, corrections
  4.57 versus 4.61, empty 96.0 versus 96.1, occupied 67.4
  versus 67.1, macro 78.3/63.7 versus 77.9/63.0, LOSO
  per-point 76.9-79.7 versus 76.6-79.4, bar nonzero 8/19 both,
  bar false positives 0 both, decline 100 percent,
  confident-wrong 0.
- Synthetic auto_jitter, G36e1a10 versus v13: general
  per-point 87.6 versus 87.7, occupied 81.2 both, empty 94.3
  versus 94.4, raw exact 98/400 both, flips 463 versus 461;
  close-pair per-point 79.6 versus 79.5, occupied 66.1 versus
  66.0, raw exact 23/240 both, flips 783 versus 787; targeted
  pooled per-point 77.0 versus 76.6, occupied 69.5 versus 69.3,
  raw exact 30/320 versus 29/320, flips 716 versus 725.
  Shadow jitter per-point 72.0 versus 71.5, occupied 66.2
  versus 66.1, empty 77.7 versus 76.8, raw exact 4/160 both.
  Gibraltar-like jitter occupied 73.0 versus 72.8, exact 12/80
  versus 11/80. London-like jitter occupied 72.6 versus 72.3,
  exact 14/80 both. Synthetic id: general exact 154/400 versus
  151/400, close exact 35/240 versus 33/240, targeted exact
  45/320 both. Synthetic confident-wrong pooled over all sets
  and variants 22 versus 22 for v13 (guardrail not above
  baseline, met exactly).
- Score 0.6927 versus 0.6898 baseline, plus 0.0028, above the
  pre-registered plus 0.0015 adoption bar, with expanded94
  auto occupied above baseline (development-set) and shadow
  jitter occupied above baseline, as required.

Why G36e1a10 and not the higher scorers: S0e1a30, G36e1a30, and
G12e1a30 score 0.6943 to 0.6946 with expanded94 auto exact
11/94 (development-set) and better macro occupied, but
synthetic close-pair jitter raw exact falls to 21/240 versus
23/240 for v13, failing the pre-registered exact guardrail.
Every alpha 0.2 and 0.3 snapshot except G36e2a20 fails that
same guardrail; epoch 2 snapshots also drop expanded94 auto
exact to 10/94 (development-set) in most cases. Three
candidates are adoptable, all epoch 1 alpha 0.1: G36e1a10,
G12e1a10, S0e1a10, in that score order. The differences among
them are tiny (score spread 0.0007).

## Guardrail pass/fail, all 18 candidates

Hard guardrails: expanded94 auto exact at least 10/94 and
manual at least 9/94 (development-set), decline 100 percent
and confident-wrong 0 on expanded94 (development-set),
synthetic general and close-pair jitter raw exact not below
v13, shadow jitter raw exact at least baseline minus 2,
synthetic confident-wrong pooled not above v13, LOSO macro
per-point and occupied not below v13 (development-set), empty
floors. Four candidates pass all hard guardrails: G36e1a10,
G12e1a10, S0e1a10, G36e2a10. The first three are adoptable
(score and occupied conditions also met, exact 11/94
development-set); G36e2a10 passes guardrails at exact 10/94
(development-set) but scores only plus 0.0014, below the
adoption bar. No candidate breaks the expanded94 auto exact
hard guardrail; the binding constraint this iteration is
synthetic close-pair exact at alpha 0.2 and above.

| Candidate | Score | Guard | Exp auto exact (dev) | Exp auto pp/occ (dev) | Macro pp/occ (dev) | Exp man exact (dev) | Syn gen/close/shadow exact | Shadow occ | Syn conf-wrong |
|---|---|---|---|---|---|---|---|---|---|
| v13 | 0.6898 | base | 11/94 | 78.2/65.4 | 74.4/59.4 | 11/94 | 98/400, 23/240, 4/160 | 66.1 | 22 |
| S0e1a30 | 0.6946 | fail close_jitter_exact | 11/94 | 78.5/66.0 | 75.0/60.6 | 11/94 | 102/400, 21/240, 4/160 | 66.5 | 17 |
| G36e1a30 | 0.6943 | fail close_jitter_exact, confident_wrong | 11/94 | 78.4/65.7 | 75.0/60.5 | 11/94 | 102/400, 21/240, 4/160 | 66.5 | 24 |
| G12e1a30 | 0.6943 | fail close_jitter_exact | 11/94 | 78.4/65.9 | 74.9/60.5 | 11/94 | 101/400, 21/240, 4/160 | 66.5 | 21 |
| G36e1a10 | 0.6927 | pass, adoptable, chosen | 11/94 | 78.4/65.7 | 74.8/60.0 | 11/94 | 98/400, 23/240, 4/160 | 66.2 | 22 |
| S0e1a20 | 0.6927 | fail close_jitter_exact | 11/94 | 78.4/65.8 | 74.7/60.1 | 11/94 | 100/400, 21/240, 4/160 | 66.6 | 18 |
| G12e1a10 | 0.6926 | pass, adoptable | 11/94 | 78.4/65.7 | 74.8/60.0 | 11/94 | 98/400, 23/240, 4/160 | 66.2 | 21 |
| G36e1a20 | 0.6924 | fail close_jitter_exact | 11/94 | 78.4/65.6 | 74.7/60.0 | 11/94 | 100/400, 21/240, 4/160 | 66.5 | 22 |
| G12e1a20 | 0.6921 | fail close_jitter_exact | 11/94 | 78.3/65.6 | 74.6/59.9 | 11/94 | 100/400, 21/240, 4/160 | 66.6 | 21 |
| S0e1a10 | 0.6920 | pass, adoptable | 11/94 | 78.3/65.6 | 74.6/59.9 | 11/94 | 98/400, 23/240, 4/160 | 66.3 | 21 |
| S0e2a20 | 0.6917 | fail close_jitter_exact | 10/94 | 78.2/65.4 | 74.5/59.6 | 11/94 | 100/400, 21/240, 4/160 | 66.7 | 20 |
| G12e2a20 | 0.6917 | fail close_jitter_exact | 10/94 | 78.2/65.4 | 74.5/59.6 | 11/94 | 100/400, 22/240, 4/160 | 66.7 | 22 |
| S0e2a10 | 0.6914 | fail general_jitter_exact | 10/94 | 78.3/65.5 | 74.6/59.8 | 11/94 | 97/400, 23/240, 4/160 | 66.1 | 21 |
| G12e2a10 | 0.6913 | fail general_jitter_exact | 11/94 | 78.3/65.5 | 74.6/59.8 | 11/94 | 97/400, 23/240, 4/160 | 66.1 | 22 |
| G36e2a10 | 0.6913 | pass | 10/94 | 78.3/65.5 | 74.6/59.8 | 11/94 | 98/400, 23/240, 4/160 | 66.1 | 22 |
| S0e2a30 | 0.6912 | fail close_jitter_exact | 10/94 | 78.2/65.4 | 74.6/59.7 | 11/94 | 101/400, 21/240, 4/160 | 66.4 | 18 |
| G36e2a30 | 0.6912 | fail close_jitter_exact, confident_wrong | 10/94 | 78.2/65.4 | 74.6/59.7 | 11/94 | 102/400, 21/240, 4/160 | 66.3 | 24 |
| G36e2a20 | 0.6912 | fail confident_wrong | 10/94 | 78.2/65.3 | 74.5/59.5 | 11/94 | 100/400, 23/240, 4/160 | 66.5 | 25 |
| G12e2a30 | 0.6911 | fail close_jitter_exact | 10/94 | 78.2/65.4 | 74.6/59.7 | 11/94 | 101/400, 21/240, 4/160 | 66.4 | 21 |

Decline is 100 percent and confident-wrong is 0 on expanded94
auto and manual for every candidate and baseline
(development-set). Bar nonzero is 10/19 auto and 8/19 manual
with 0 bar false positives for baseline and every candidate
(development-set).

## What the levers did, honestly

- Shadow themes plus cast-shadow style plus occupied-height
  emphasis (the S0 ablation arm) already captures most of the
  gain: S0e1a10 is adoptable at score plus 0.0021, and S0
  alpha 0.3 has the best score and best expanded94 macro
  occupied (60.6 versus 59.4, development-set) but fails the
  close-pair exact guardrail. Shadow jitter occupied rises
  only slightly at the chosen snapshot (66.1 to 66.2) and more
  at alpha 0.2 to 0.3 (66.5 to 66.7); shadow jitter empty
  rises 76.8 to 77.7 at the chosen snapshot, so part of the
  shadow gain is fewer empty-to-occupied reads under cast
  shadow, not occupied height reading. Whether any of this
  transfers to the Turkish and FM sources is exactly what the
  coordinator honest check must measure; this worker did not
  touch those frames or labels.
- Board-level loss at geometric-mean scale is now active, not
  inert: mean G on training rows is 0.59 to 0.61 (versus mean
  soft-exact P about 0.007 in v13), and epoch loss falls
  faster with lambda (epoch 1 loss 0.6197 S0, 0.6123 G12,
  0.6039 G36; epoch 2 0.6003, 0.5928, 0.5839). At matched
  snapshots G36 ranks at or above G12 at or above S0 on score
  in epoch 1, which is consistent with a small real effect,
  but the adoptable-snapshot differences are within noise
  (G36e1a10 versus S0e1a10 score spread 0.0007) and G36 also
  carries the synthetic confident-wrong failures at alpha 0.3
  epoch 1 and alpha 0.2 to 0.3 epoch 2 (24 to 25 versus 22
  baseline). No strong credit is claimed; the dose response in
  training loss is the clearest evidence the term acts at this
  scale.
- Occupied-height emphasis cannot be isolated from shadow
  themes in this design; S0 bundles both. Height slices on
  expanded94 auto (development-set) for G36e1a10 versus v13:
  h1 66.9 both, h2 68.5 versus 68.1, h3 66.0 versus 65.6, h4
  56.2 both, h5+ 48.4 versus 46.8, h4+ 52.8 versus 52.1.
  Tall-stack height on real auto corners improves slightly
  here, unlike v13. Synthetic general jitter h4+ is flat to
  down (h4 80.0 versus 79.7, h5+ 78.0 versus 78.4). Empty
  accuracy holds everywhere (expanded94 auto empty 91.7
  percent at the chosen snapshot, development-set), so the
  occupied gain is not an empty collapse trade.
- Step size remains the binding constraint. Epoch 1 alpha 0.1
  is the only adoptable region; alpha 0.2 to 0.3 gains score
  and macro occupied but loses 2 synthetic close-pair exact
  boards, and epoch 2 loses expanded94 auto exact
  (development-set) at most snapshots. A future run could
  pre-register alpha 0.15 epoch 1 only, or a close-pair exact
  replay term, but neither was registered here and neither is
  evaluated post-hoc.

## Baseline reproduced

Baseline v13 point B1e2a20 plus F2e2a275 bar plus bar DP gamma
2, expanded94 auto (development-set): exact 11/94, per-point
78.2, corrections 5.33, empty 91.6, occupied 65.4, macro
74.4/59.4, LOSO per-point 72.8-75.8, bar nonzero 10/19, bar
false positives 0, decline 100 percent, confident-wrong 0.
This matches the iter13 expanded94 cells for the same
candidate. Context all221 auto (coordinator cells, not
re-evaluated here): exact 21/221, per-point 76.4, corrections
5.83, occupied 62.1, bar 17/50, false positives 6, decline 100
percent, confident-wrong 0. Pristine38 first eval of the prior
candidate (coordinator): manual exact 1/38, per-point 69.4,
occupied 50.5; auto exact 0/38, per-point 68.1; candidate not
evaluated there by this worker.

## V14 changes

Code in sim-prototype-v14/ (prototype_v14.py copied from v13
with make_shadow_themes, shadow style mode with cast-shadow
band, contrast compression, stronger drop shadows;
inference_v14.py; train_v14.py), eval_v14.py, select_v14.py,
bar_dp.py copied from iter13-train. Training rows 2650 (1100
main boards id plus auto_jitter, plus 150 each shadow,
tall-stack, and Gibraltar/London targeted auto_jitter-only
chunks), workers 2, threads capped at 2, train wall 1235
seconds, render 90 seconds for training chunks. Unique-board
height share of occupied: h1 36.7, h2 30.1, h3 16.7, h4 6.8,
h5 4.8, h6 2.3, h7 2.5 percent; empty fraction 50.2 percent.
Themes of 180 as registered, shadow share 39/180 in main plus
the shadow chunk. Corner jitter is the existing measured
auto-corner affine distribution, unchanged.

## Bar head frozen verification

Bar array hash (sha256 over PARAM_KEYS names and array bytes)
287be1e4b0c501f96bf4adbc2fb5dba2b0cbb83b00ed7a8d5de9b3307a99c52c
for F2e2a275 and for all eighteen candidates. Independent
check after training: every bar array byte-equal to F2e2a275
(np.array_equal per key) in every saved candidate file. There
was no synthetic reason to move the bar head; this worker
changes point-strip appearance only. Chosen candidate
model_v14_candidateG36e1a10.npz sha256
844adc8fbd7deb070057cfb89ba2bd1274d3023075b5b019d65628d2c23884a3.
Config saved in candidate-config-v14.json.

## Target bar status and next levers

Not met, by a wide margin. Best cells remain exact 11/94
expanded94 auto and manual (development-set), per-point at
most 81.7 manual, corrections at least 4.50, decline 100
percent, against targets of 75-90 percent exact, 98 percent
per-point, at most 1.0 corrections. Mandatory review remains
essential. Next levers, in order: (1) coordinator honest-cell
check of G36e1a10 on pristine38 and all221 before any adoption
claim, since every gain here is synthetic or development-set;
(2) pre-registered alpha 0.15 epoch 1 or close-pair exact
replay, since alpha 0.2 to 0.3 gains macro occupied but loses
synthetic close-pair exact boards; (3) diagonal corner
detection (separate worker), which training-side jitter does
not address; (4) shadow occupied accuracy itself barely moved
at the adoptable snapshot, so stronger or better-targeted
shadow training, checked against honest Turkish/FM cells by
the coordinator, remains open.

## Files

- RESULTS-v14-train.md, PREREGISTRATION-v14.md,
  metrics-v14.json (combined synthetic plus expanded94
  selection, development-set flagged),
  metrics-v14-expanded94.json, train-v14-info.json,
  train-v14.log, train-v14-attempt1-killed.log, eval-v14.log,
  select-v14.log, candidate-config-v14.json
- model_v14_candidate{S0,G12,G36}e{1,2}a{10,20,30}.npz
  (18 candidates; G36e1a10 recommended provisional, pending
  coordinator honest-cell check)
- sim-prototype-v14/prototype_v14.py, inference_v14.py,
  train_v14.py; eval_v14.py, select_v14.py, bar_dp.py
