# Board vision v12 training results (iteration 12, worker 1)

Exact-board protection training, warm started from adopted v10,
bar head frozen byte-equal from v10 in every candidate (verified
below). Mandatory human review retained, decline threshold 0.6,
temperature 1.12, single-observation bar DP with matched-pair
gamma 2.0 at evaluation. Downloaded frames are local evaluation
data only, never committed. No real labels used in training. No
push, no checkpoint, label, or manifest edits by this worker.

Selection protocol, stated plainly: the candidate grid, score,
exact guardrail (expanded94 auto exact at least 10/94 hard, at
least 11/94 preferred by ranking restriction), and all other
guardrails were pre-registered in PREREGISTRATION-v12.md before
candidate training or evaluation. Selection used ONLY held-out
synthetic with fresh seeds (general 400 boards, seed 1210900;
close-pair 300 boards, 50 per family, seed 1211900, theme seed
333003 disjoint from training theme seed 121001) plus expanded94
per-source macro and leave-one-source-out (LOSO) macro range.
Expanded94 is partly development-set and every expanded94 number
below is a development-set number. Pristine, unseen, additions,
tilted, and new data were never evaluated, tuned on, or used for
selection by this worker. Honest cells were not spent. No
post-hoc candidates were evaluated.

## Verdict first

Reject all v12 candidates and keep v10 plus bar DP. Exact-board
protection worked on synthetic exact boards and failed where it
matters: every candidate breaches the pre-registered expanded94
auto exact guardrail, exact 6-8/94 versus 11/94 for v10
(development-set), and every candidate also scores below v10
(best Ee2a50 score 0.6748 versus 0.6760, short of the required
plus 0.003). All other guardrails pass for all candidates
(decline 100 percent, confident-wrong 0, manual exact 11-12/94,
empty, synthetic per-point, empty, and synthetic raw exact
within tolerance). Per the pre-registration, no candidate is
adoptable and the coordinator should not spend honest cells on
these candidates as an adoption check.

- Synthetic exact protection is real but does not transfer.
  Held-out synthetic general auto_jitter raw board exact: v10
  93/400, candidates 91-96/400 (Ee2a50 and Re2a50 96/400); id
  exact 146/400 for v10, 146-147/400 for candidates. Close-pair
  jitter raw exact 19/300 for v10, 20-22/300 for candidates.
  Synthetic general jitter per-point rises 87.4 to 87.8-87.9,
  occupied 82.0 to 82.3-82.5, empty 93.2 to 93.4-93.6, flips
  421 to 396-405. The model did learn to keep synthetic boards
  exact. Expanded94 auto exact still fell by 3-5 boards, so the
  synthetic teacher-exact distribution is not the real
  auto-corner exact distribution.
- Expanded94 auto (development-set), best candidate Ee2a50
  versus v10: exact 7/94 versus 11/94, per-point 78.0 versus
  77.9 percent, corrections 5.39 versus 5.41, empty 91.9 versus
  91.6, occupied 64.7 versus 64.8, macro per-point 73.8 versus
  74.1, macro occupied 58.3 versus 58.9, LOSO macro per-point
  72.1-75.1 versus 72.4-75.4, sign flips 69 versus 68,
  occupied-to-empty 150 versus 157, wrong height same sign 188
  versus 180, bar nonzero 9/19 both, bar empty FP 1 both,
  decline 100 percent both, confident-wrong 0 both.
- Expanded94 manual (development-set), Ee2a50 versus v10: exact
  12/94 versus 11/94, per-point 81.4 versus 81.2, corrections
  4.57 versus 4.64, occupied 67.3 versus 66.8, macro 78.0/63.1
  versus 77.8/62.5, LOSO 76.6-79.7 versus 76.4-79.2, bar
  nonzero 8/19 both, bar FP 0 both. Manual exact improves while
  auto exact collapses, the same auto-corner registration
  interaction seen in iter11.
- Anchor versus replay-only ablation: E is marginally better
  than R at matched snapshots on score (Ee1a35 0.6694 versus
  Re1a35 0.6690, Ee1a50 0.6731 versus Re1a50 0.6724, Ee2a50
  0.6748 versus Re2a50 0.6746) and on epoch1 auto exact (7/94
  versus 6/94), and equal at epoch2 alpha 0.35 on most cells
  (exact 7/94 versus 8/94 for Re2a35, the single best exact
  count, still below guardrail). The anchor direction is right
  and far too weak at lambda 0.5 to protect real auto boards.
- Lower close-pair mix cost the iter11 gains. Close-pair share
  24/180 (13.3 percent) plus replay dilution left synthetic
  close jitter nearly flat: per-point 76.9 to 77.0-77.2,
  occupied 61.5 to 61.5-62.0, sign flips 1065 to 1063-1075
  (only Re1a50, Ee2a50 fall, by 2 and 1). Expanded macro fell
  below v10 for every candidate, unlike iter11 where macro rose
  while exact fell. The tradeoff curve across iterations is now
  measured at two points: close 30 percent without protection
  gives macro up and auto exact 5-6/94; close 13 percent with
  replay and anchor gives macro down and auto exact 6-8/94.
  Neither point is adoptable.

Honest caveats: exact on 94 frames is a small-count statistic,
but the drop is consistent across all eight candidates, both
variants, both epochs, and both alphas, and it repeats the
iter11 pattern under a different mix and explicit protection,
so it is a real continuation-training effect on auto corners,
not one unlucky snapshot. Wrong-height same-sign errors on
expanded auto rose in every candidate (180 for v10 to 185-202),
while to-empty fell (157 to 150-155): errors are being traded
into tall-stack height under auto warp, which synthetic jitter
replay apparently does not reproduce at the right rate or
geometry. Synthetic numbers are not real-photo accuracy.

## Baseline reproduced exactly

V10 model_v10.npz sha256
7398d99dd90f06c67d62dadc17f20012dbc1f68b806e04b3d3c3428943598be0,
expanded94 with single-observation bar DP: auto exact 11/94,
per-point 77.9, corrections 5.41, empty 91.6, occupied 64.8,
macro 74.1/58.9, LOSO 72.4-75.4, bar nonzero 9/19, bar FP 1;
manual exact 11/94, per-point 81.2, corrections 4.64, empty
96.2, occupied 66.8, bar nonzero 8/19, bar FP 0; decline 100
percent, confident-wrong 0. This matches the iter10 and iter11
reports exactly. Context all196 auto for v10 plus bar DP
(coordinator cells, not re-evaluated here): exact 17/196,
per-point 76.3, corrections 5.87, occupied 61.9, bar 16/46,
FP 7, decline 100 percent, confident-wrong 0.

## V12 changes

Code in sim-prototype-v12/ (prototype_v12.py, inference_v12.py,
train_v12.py copied from iter11-train and modified there),
eval_v12.py, select_v12.py, and bar_dp.py in iter12-train/. One
shared training set, 1600 boards x2 variants (id, auto_jitter),
v10 slice mix, 50 percent original plus 50 percent
height-balanced sampler retained (train height share of
occupied: h1 40.9, h2 28.6, h3 15.5, h4 6.1, h5+ 8.9 percent;
empty fraction 48.6 percent). Render 460s for training boards
and 157s for selection sets under parallel load, workers 2,
threads capped at 2, total wall 1980s. Bounded CPU run.

- Themes of 180: classic 30, hue-augmented 18, saturated 18,
  real-board 54, hard pairs 27, Malta/Oslo 9, close-pair 24
  (4 per family, seed 121001), down from 54/180 in iter11, freed
  share moved to classic and real-board anchors. Close-pair
  construction unchanged from iter11.
- Exact replay weighting (both variants): v10 teacher raw
  argmax on synthetic training variants read 644/3200 rows
  exactly (393/1600 id, 251/1600 jitter) and 510/3200 rows
  near-exactly (23/24). Strip loss factor 3.0 on teacher-exact
  rows, 1.5 on near-exact rows, 1.0 otherwise.
- Teacher anchor distillation (variant E only): auxiliary
  gradient lambda 0.5 times (p minus p_teacher) on point strips
  where the teacher is correct with p_true at least 0.70, which
  covered 51755 strips, 67.4 percent of point strips. Tray
  strips excluded. Variant R is the replay-only ablation.
- Loss otherwise the iter11 Se1a35 sign-aware design:
  height-aware weights (empty 1.0, h1 2.2, h2 3.0, h3 3.0, h4+
  3.6, tray 1.5), sign-group lambda 0.7, empty-group lambda
  0.3, lr 0.0003 epoch 1 and 0.00018 epoch 2, snapshots epoch1
  and epoch2 at alpha 0.35 and 0.5 toward v10. Architecture
  unchanged, bar strips excluded from point training.
- Empty collapse check: empty accuracy rises or holds in every
  candidate on synthetic general, synthetic close, and expanded
  auto. The failure mode remains exact-board loss under auto
  corners, now with macro also down.

## Selection table, expanded94 auto (development-set)

Decline is 100 percent and confident-wrong is 0 in every row.
Bar nonzero is 9/19 and bar empty FP is 1 in every row. Every
candidate fails only the auto exact guardrails (at least 10/94
hard, at least 11/94 preferred); all other guardrails pass.

| Candidate | Exact | Per-point | Corr | Empty | Occupied | Macro pp | Macro occ | LOSO pp | Flips | Score |
|---|---|---|---|---|---|---|---|---|---|---|
| v10 | 11/94 | 77.9% | 5.41 | 91.6% | 64.8% | 74.1% | 58.9% | 72.4-75.4 | 68 | 0.6760 |
| Ee2a50 | 7/94 | 78.0% | 5.39 | 91.9% | 64.7% | 73.8% | 58.3% | 72.1-75.1 | 69 | 0.6748 |
| Re2a50 | 7/94 | 78.0% | 5.40 | 91.9% | 64.6% | 73.8% | 58.3% | 72.1-75.1 | 69 | 0.6746 |
| Ee1a50 | 7/94 | 77.6% | 5.49 | 91.8% | 64.0% | 73.6% | 57.9% | 71.9-75.0 | 65 | 0.6731 |
| Re1a50 | 6/94 | 77.4% | 5.53 | 91.8% | 63.6% | 73.5% | 57.7% | 71.7-74.9 | 65 | 0.6724 |
| Re2a35 | 8/94 | 77.8% | 5.44 | 91.8% | 64.4% | 73.6% | 58.0% | 71.9-75.0 | 70 | 0.6723 |
| Ee2a35 | 7/94 | 77.8% | 5.44 | 91.8% | 64.4% | 73.6% | 58.0% | 71.9-75.0 | 70 | 0.6722 |
| Ee1a35 | 7/94 | 77.6% | 5.50 | 91.8% | 63.9% | 73.3% | 57.2% | 71.5-74.7 | 69 | 0.6694 |
| Re1a35 | 6/94 | 77.5% | 5.52 | 91.8% | 63.7% | 73.2% | 57.1% | 71.5-74.6 | 69 | 0.6690 |

Manual expanded94 (development-set): exact 11/94 v10, 11/94 at
epoch1, 12/94 at epoch2 for both variants (Ee2a50 best manual:
per-point 81.4, corrections 4.57, occupied 67.3, macro
78.0/63.1, LOSO 76.6-79.7, bar nonzero 8/19, bar FP 0). Full
tables with height, color-pair, per-source, and synthetic
family slices are in metrics-v12.json.

Synthetic close families jitter, Ee2a50 versus v10 occupied and
flips: grey/brown 60.6 to 60.9 percent, flips 185 to 184;
red-on-red 67.7 to 68.0, flips 112 to 113; pale grey 57.8 to
60.4, flips 203 to 189; green/orange 47.6 to 47.9, flips 256
to 254; red/black 77.6 to 76.9, flips 94 to 100; mint/grey
56.9 to 56.0, flips 215 to 224. Family movement is noise-level
at this mix, unlike the consistent small gains in iter11.

## Bar head frozen verification

Bar array hash (sha256 over PARAM_KEYS names and array bytes)
c9151d2d18f283f6af98bdac283e2d10c01e7dc8872512346d605f437268dfd2
for v10 and for all eight candidates. Independent check after
training: every bar array byte-equal to v10 (np.array_equal per
key) in every saved candidate file. Candidate sha256 prefixes:
Re1a35 eb10b0c4, Re1a50 2102c61d, Re2a35 055f6453, Re2a50
d1e81ad7, Ee1a35 e7597a80, Ee1a50 5efd1e6c, Ee2a35 1da30c8f,
Ee2a50 633d22a2. Bar behavior confirms the freeze: bar nonzero
9/19 auto, 8/19 manual, bar FP 1 auto and 0 manual for every
candidate, same as v10.

## Target bar status and next levers

Not met, by a wide margin. Best cells remain v10 expanded auto
exact 11/94 and Ee2a50 manual exact 12/94 (development-set),
per-point at most 81.4, corrections at least 4.57, decline 100
percent, against targets of 75-90 percent exact, 98 percent
per-point, at most 1.0 corrections. Mandatory review remains
essential. Keep v10 plus bar DP as the adopted candidate. Next
levers, in order: (1) protection targeted at the actual failure,
auto-corner registration robustness for tall stacks: replay and
anchor restricted to auto_jitter rows at much higher factor,
tall-stack height loss under jitter, or jitter magnitude matched
to measured real auto-corner error per source, since generic
synthetic exact replay protected synthetic exact (93 to 96/400)
without protecting real auto exact; (2) restore close-pair mix
toward iter11 levels once protection actually holds on expanded
auto, because 13 percent close share erased the macro and
family gains; (3) stronger anchor (lambda well above 0.5, or
anchor on all teacher-correct strips regardless of confidence)
as a pre-registered variant, accepting that it may simply freeze
the model near v10, which the score bar will then reject
honestly; (4) corner quality itself, since manual exact rises
in every continuation run while auto exact falls, the warp is
the binding constraint, not color sign alone.

## Files

- RESULTS-v12-train.md, PREREGISTRATION-v12.md, metrics-v12.json
  (combined synthetic plus expanded94 selection),
  metrics-v12-expanded94.json, train-v12-info.json,
  train-v12.log, eval-v12.log
- model_v12_candidate{Re1a35,Re1a50,Re2a35,Re2a50,Ee1a35,
  Ee1a50,Ee2a35,Ee2a50}.npz (all rejected, do not adopt; no
  adopted model config to save)
- sim-prototype-v12/prototype_v12.py, inference_v12.py,
  train_v12.py; eval_v12.py, select_v12.py, bar_dp.py (copy of
  iter10 candidate DP via iter11)
