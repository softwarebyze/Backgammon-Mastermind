# Board vision v13 training results (iteration 13, train worker)

Occupied accuracy with exact protection, warm started from v10
point head, bar head frozen byte-equal from F2e2a275 in every
candidate (verified below), single-observation bar DP with
matched-pair gamma 2.0 at evaluation. Mandatory human review
retained, decline threshold 0.6, temperature 1.12. Downloaded
frames are local evaluation data only, never committed. No real
labels used in training. No push, no checkpoint, label,
manifest, or PR body edits by this worker. Synthetic numbers
are not real-photo accuracy.

Selection protocol, stated plainly: candidate grid, guardrails,
score, and exact preference rule were pre-registered in
PREREGISTRATION-v13.md before candidate training or evaluation
on the registered sets. Selection used ONLY held-out synthetic
with fresh seeds (general 400 boards seed0 1310900, close-pair
240 boards seed0 1311900, targeted Gibraltar-like 80 and
London-like 80 boards seed0 1312900 and 1313900, theme seeds
disjoint from training) plus expanded94 per-source macro and
leave-one-source-out (LOSO) macro range. Expanded94 is partly
development-set and every expanded94 number below is a
development-set number. Pristine25, unseen, additions, tilted,
all196, and new data were never evaluated, tuned on, or used
for selection by this worker; pristine25 sources stayed out of
training, and Gibraltar-like and London-like input was generic
synthetic themes only. Honest cells were not spent. No
post-hoc candidates were evaluated. The training code was
smoke-tested once on reduced board counts before the
registered run; smoke outputs were deleted, no hyperparameter
or design choice changed after the smoke test, and smoke
numbers played no part in selection.

## Verdict first

Recommend provisional adoption of B1e2a20 (board-level loss
lambda 1.5, epoch 2, alpha 0.2 toward trained), pending the
coordinator honest-cell check. It is the only adoptable
candidate at the preferred expanded94 auto exact level, and it
passes every pre-registered guardrail. This is the first
continuation-training run in three iterations that does not
break the exact guardrail, and occupied accuracy rises at the
same time. Gains are small and partly development-set, so this
is not a real-photo accuracy claim.

- Expanded94 auto (development-set), B1e2a20 versus baseline
  v10 point plus F2e2a275 bar: exact 11/94 both (guardrail at
  least 10/94, preference at least 11/94, both met),
  per-point 78.2 versus 77.9 percent, corrections 5.33 versus
  5.39, empty 91.6 both, occupied 65.4 versus 64.8, macro
  per-point 74.4 versus 74.1, macro occupied 59.4 versus
  58.9, LOSO macro per-point 72.8-75.8 versus 72.4-75.4,
  LOSO macro occupied 56.6-62.1 versus 56.0-61.2, sign flips
  66 versus 68, occupied-to-empty 153 versus 157, wrong-height
  same-sign 180 both, bar nonzero 10/19 both, bar empty false
  positives 0 both, decline 100 percent both,
  confident-wrong 0 both.
- Expanded94 manual (development-set), B1e2a20 versus
  baseline: exact 11/94 both, per-point 81.3 versus 81.2,
  corrections 4.61 versus 4.64, empty 96.1 versus 96.2,
  occupied 67.1 versus 66.8, macro 77.9/63.0 versus
  77.8/62.6, LOSO per-point 76.6-79.4 versus 76.4-79.2, bar
  nonzero 8/19 both, bar false positives 0 both, decline
  100 percent, confident-wrong 0.
- Synthetic auto_jitter, B1e2a20 versus v10: general per-point
  87.8 versus 87.7, occupied 82.0 versus 81.8, empty 93.8
  both, raw exact 95/400 both, flips 434 versus 438;
  close-pair per-point 77.0 versus 76.9, occupied 61.6 versus
  61.3, raw exact 11/240 both, flips 863 versus 865;
  targeted pooled per-point 79.3 versus 79.1, occupied 66.8
  versus 66.3, raw exact 18/160 both, flips 407 versus 413.
  Gibraltar-like jitter occupied 61.6 versus 61.4, London-like
  jitter occupied 71.6 versus 71.0. Synthetic confident-wrong
  pooled over all sets and variants 30 versus 32 for v10
  (guardrail not above baseline, met). Synthetic exact not
  below baseline on general and close-pair jitter, met
  exactly at baseline counts.
- Score 0.6821 versus 0.6783 baseline, plus 0.0038, above the
  pre-registered plus 0.0015 adoption bar, with expanded94
  auto occupied above baseline (development-set) and targeted
  jitter occupied above baseline, as required.

Why B1e2a20 and not the higher scorers: B1e1a30 and B2e1a30
score 0.6839 and pass all hard guardrails, but expanded94
auto exact is 10/94 (development-set), one board below
baseline. The pre-registered preference rule restricts ranking
to adoptable candidates at 11/94 or better when any exist;
B1e2a20 is the only one. B1e1a20 also holds exact at 11/94
with a higher score (0.6833) but fails the synthetic
confident-wrong guardrail (35 versus 32 pooled), so it is not
adoptable under the registration. That failure is a small
count on a synthetic definition (raw board wrong with minimum
chosen probability at least 0.6 after temperature), but the
guardrail was fixed in advance and is applied as written.

## Guardrail pass/fail, all 20 candidates

Hard guardrails: expanded94 auto exact at least 10/94 and
manual at least 9/94 (development-set), decline 100 percent
and confident-wrong 0 on expanded94 (development-set),
synthetic general and close-pair jitter raw exact not below
v10, synthetic confident-wrong pooled not above v10, LOSO
macro per-point and occupied not below v10 (development-set),
empty floors. Eight candidates pass all hard guardrails:
B1e1a10, B2e1a10, B1e1a30, B2e1a30, B1e2a10, B2e2a10,
B1e2a20, B2e2a20. Four are adoptable (score and occupied
conditions also met): B1e1a30, B2e1a30, B1e2a20, B2e2a20.
Alpha 0.1 candidates pass guardrails but score only plus
0.0010 to 0.0014, below the adoption bar. Every alpha 0.4
and 0.5 candidate fails the expanded94 auto exact guardrail
(8-9/94, development-set), repeating the iter11/iter12
pattern at larger step size. Epoch 2 alpha 0.3 candidates
fail synthetic close exact and/or synthetic confident-wrong.

| Candidate | Score | Guard | Exp auto exact (dev) | Exp auto pp/occ (dev) | Macro pp/occ (dev) | Syn gen/close exact | Syn conf-wrong |
|---|---|---|---|---|---|---|---|
| v10F2 base | 0.6783 | base | 11/94 | 77.9/64.8 | 74.1/58.9 | 95/400, 11/240 | 32 |
| B1e1a10 | 0.6797 | pass | 11/94 | 78.0/65.0 | 74.1/59.0 | 97/400, 11/240 | 32 |
| B1e1a20 | 0.6833 | fail conf-wrong | 11/94 | 78.1/65.3 | 74.5/59.6 | 95/400, 12/240 | 35 |
| B1e1a30 | 0.6839 | pass, adoptable | 10/94 | 78.1/65.3 | 74.4/59.5 | 95/400, 12/240 | 31 |
| B1e1a40 | 0.6821 | fail exact, LOSO macro | 9/94 | 78.1/65.1 | 74.2/58.7 | 96/400, 12/240 | 26 |
| B1e1a50 | 0.6825 | fail exact, LOSO macro | 8/94 | 78.0/64.9 | 74.2/58.7 | 98/400, 12/240 | 24 |
| B1e2a10 | 0.6794 | pass | 11/94 | 78.0/64.9 | 74.1/58.9 | 95/400, 11/240 | 31 |
| B1e2a20 | 0.6821 | pass, adoptable, chosen | 11/94 | 78.2/65.4 | 74.4/59.4 | 95/400, 11/240 | 30 |
| B1e2a30 | 0.6812 | fail close exact, conf-wrong | 10/94 | 78.1/65.2 | 74.2/59.0 | 95/400, 10/240 | 33 |
| B1e2a40 | 0.6823 | fail exact, syn exact | 8/94 | 78.2/65.4 | 74.3/59.1 | 94/400, 9/240 | 30 |
| B1e2a50 | 0.6806 | fail exact, close, LOSO | 8/94 | 78.1/65.2 | 74.0/58.4 | 96/400, 9/240 | 29 |
| B2e1a10 | 0.6797 | pass | 11/94 | 78.0/65.0 | 74.1/59.0 | 97/400, 11/240 | 32 |
| B2e1a20 | 0.6833 | fail conf-wrong | 11/94 | 78.1/65.3 | 74.5/59.6 | 95/400, 12/240 | 35 |
| B2e1a30 | 0.6839 | pass, adoptable | 10/94 | 78.1/65.3 | 74.4/59.5 | 95/400, 12/240 | 31 |
| B2e1a40 | 0.6819 | fail exact, LOSO macro | 9/94 | 78.1/65.1 | 74.2/58.7 | 96/400, 12/240 | 28 |
| B2e1a50 | 0.6825 | fail exact, LOSO macro | 8/94 | 78.0/64.9 | 74.2/58.7 | 98/400, 12/240 | 24 |
| B2e2a10 | 0.6794 | pass | 11/94 | 78.0/64.9 | 74.1/58.9 | 95/400, 11/240 | 31 |
| B2e2a20 | 0.6812 | pass, adoptable | 10/94 | 78.1/65.2 | 74.4/59.2 | 95/400, 11/240 | 30 |
| B2e2a30 | 0.6812 | fail conf-wrong | 10/94 | 78.1/65.1 | 74.2/58.9 | 95/400, 11/240 | 33 |
| B2e2a40 | 0.6821 | fail exact, syn exact | 8/94 | 78.2/65.3 | 74.3/59.0 | 94/400, 10/240 | 31 |
| B2e2a50 | 0.6804 | fail exact, close, LOSO | 8/94 | 78.1/65.1 | 73.9/58.4 | 96/400, 9/240 | 29 |

Decline is 100 percent and confident-wrong is 0 on expanded94
auto and manual for every candidate and baseline
(development-set). Bar nonzero is 10/19 auto and 8/19 manual
with 0 bar false positives for baseline and chosen candidate
(development-set); a few epoch 2 alpha 0.3+ candidates read
9/19 auto, consistent with point-head movement changing DP
totals, not bar-head change.

## What the levers did, honestly

- Much lower learning rate plus finer alpha is the lever that
  visibly worked. Iter12 at lr 0.0003 alpha 0.35 lost exact
  to 6-7/94; here lr 0.00012/0.00008 with alpha 0.1-0.2
  holds exact at 11/94 while occupied and macro rise
  (development-set). The exact cliff is still there, between
  alpha 0.3 (10/94) and alpha 0.4 (8-9/94), so step size, not
  direction, was the binding constraint in iter11/iter12.
- Board-level loss dose made almost no difference: B1
  (lambda 1.5) and B2 (lambda 4.0) are near identical at
  every snapshot. Mean soft-exact P on training rows was
  about 0.007, so the board gradient lambda times P is tiny
  next to per-strip cross-entropy except on teacher-exact
  rows. As registered, the term is close to inert; a future
  board term needs a different scale, for example geometric
  mean p_true or lambda in the tens, pre-registered as such.
  No credit for the gain is claimed for the board term at
  this dose.
- Teacher-exact replay weighted to jitter rows (211 exact
  and 180 near-exact jitter rows of 1550, factor 6.0/2.5) and
  tall-stack jitter factors cannot be isolated from the
  lower lr in this design; there is no ablation arm. Height
  slices on expanded94 auto (development-set) for B1e2a20
  versus baseline: h1 66.9 versus 67.3, h2 68.1 versus 66.8,
  h3 65.6 versus 65.1, h4 56.2 both, h5+ 46.8 versus 48.4,
  h4+ 52.1 versus 52.8. Tall-stack height on real auto
  corners did not improve; synthetic general jitter h4+
  rose 81.7 to 82.0. The occupied gain is mostly h2/h3 and
  fewer occupied-to-empty reads.
- Gibraltar-like and London-like themes: targeted synthetic
  occupied rose modestly (Gibraltar-like jitter 61.4 to
  61.6, London-like jitter 71.0 to 71.6 at the chosen
  snapshot; larger at alpha 0.3, 62.0 and 72.5). Whether
  this transfers to the pristine25 Gibraltar and London
  sources is exactly what the coordinator honest check must
  measure; this worker did not touch those frames or labels.

## Baseline reproduced

Baseline v10 point plus F2e2a275 bar plus bar DP gamma 2,
expanded94 auto (development-set): exact 11/94, per-point
77.9, corrections 5.39, empty 91.6, occupied 64.8, macro
74.1/58.9, LOSO 72.4-75.4, bar nonzero 10/19, bar false
positives 0, decline 100 percent, confident-wrong 0. This
matches the iter12 coordinator expanded94 cells for the same
candidate. Context all196 auto (coordinator cells, not
re-evaluated here): exact 17/196, per-point 76.3, corrections
5.86, occupied 61.9, bar 17/46, false positives 5, decline
100 percent, confident-wrong 0. Pristine25 first eval of v10
(coordinator): auto exact 4/25, per-point 74.0, corrections
6.44; candidate not evaluated there by this worker.

## V13 changes

Code in sim-prototype-v13/ (prototype_v13.py with
make_gibraltar_themes and make_london_themes added,
inference_v13.py, train_v13.py), eval_v13.py, select_v13.py,
bar_dp.py copied from iter12-train. Training rows 2650
(1100 main boards id plus auto_jitter, plus 150 each
Gibraltar, London tilt, and tall-stack auto_jitter-only
chunks), workers 2, threads capped at 2, train wall 1375s
under parallel load, render 121s for training chunks.
Unique-board height share of occupied: h1 38.6, h2 28.4,
h3 16.0, h4 6.5, h5 5.3, h6 2.4, h7 2.7 percent; empty
fraction 50.3 percent. Themes of 180 as registered, close-pair
share down to 18/180, Gibraltar-like 18, London-like 9.
Corner jitter is the existing measured auto-corner affine
distribution, unchanged. Empty accuracy holds everywhere
(expanded94 auto empty 91.6 percent at the chosen snapshot,
development-set), so the occupied gain is not an empty
collapse trade.

## Bar head frozen verification

Bar array hash (sha256 over PARAM_KEYS names and array bytes)
287be1e4b0c501f96bf4adbc2fb5dba2b0cbb83b00ed7a8d5de9b3307a99c52c
for F2e2a275 and for all twenty candidates. Independent check
after training: every bar array byte-equal to F2e2a275
(np.array_equal per key) in every saved candidate file.
Chosen candidate model_v13_candidateB1e2a20.npz sha256
a34fbb7cfe68b66d4c9f07adc319780f85a11c73a7eea8dda73df5478ac07676.
Config saved in candidate-config-v13.json.

## Target bar status and next levers

Not met, by a wide margin. Best cells remain exact 11/94
expanded94 auto and 12/94 manual at alpha 0.5 (development-set,
guardrail-failing on auto), per-point at most 81.9 manual,
corrections at least 4.46, decline 100 percent, against
targets of 75-90 percent exact, 98 percent per-point, at most
1.0 corrections. Mandatory review remains essential. Next
levers, in order: (1) coordinator honest-cell check of
B1e2a20 on pristine25 and all196 before any adoption claim,
since every gain here is synthetic or development-set;
(2) board-level term at a scale that can actually act
(geometric-mean soft exact or lambda in the tens), with the
low-lr plus alpha 0.2 recipe held fixed so the comparison is
clean; (3) alpha between 0.2 and 0.3 at epoch 2 only if
pre-registered, since exact falls off a cliff after 0.3 and
synthetic confident-wrong, not exact, blocked the epoch 1
alpha 0.2 snapshot; (4) tall-stack height under real auto
warp remains unimproved (h5+ down on expanded94 auto,
development-set), so corner quality and warp-matched height
training are still open.

## Files

- RESULTS-v13-train.md, PREREGISTRATION-v13.md,
  metrics-v13.json (combined synthetic plus expanded94
  selection, development-set flagged),
  metrics-v13-expanded94.json, train-v13-info.json,
  train-v13.log, eval-v13.log, candidate-config-v13.json
- model_v13_candidate{B1,B2}e{1,2}a{10,20,30,40,50}.npz
  (20 candidates; B1e2a20 recommended provisional, pending
  coordinator honest-cell check)
- sim-prototype-v13/prototype_v13.py, inference_v13.py,
  train_v13.py; eval_v13.py, select_v13.py, bar_dp.py
