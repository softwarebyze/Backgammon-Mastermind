# Board vision v11 training results (iteration 11, worker 1)

Close color-pair sign-aware hard mining, warm started from adopted
v10 (Be2a35), bar head frozen byte-equal from v10 in every
candidate (verified below). Mandatory human review retained,
decline threshold 0.6, temperature 1.12, single-observation bar DP
with matched-pair gamma 2.0 at evaluation. Downloaded frames are
local evaluation data only, never committed. No real labels used
in training.

Selection protocol, stated plainly: the candidate grid, score,
and guardrails were pre-registered in PREREGISTRATION-v11.md
before candidate training or evaluation. Selection used ONLY
held-out synthetic (general 500 boards, fresh seed 1110900, id and
auto_jitter; close-pair 360 boards, 60 per family, fresh seed
1111900, theme seed 222002 disjoint from training theme seed
111001) plus expanded94 per-source macro and leave-one-source-out
(LOSO) macro range. Expanded94 is partly development-set and every
expanded94 number below is a development-set number. Pristine13,
pristine14, unseen31, and additions18 were never evaluated, tuned
on, or used for selection by this worker. One post-hoc low-alpha
diagnostic is flagged as post-hoc below and was not used for
selection or adoption.

## Verdict first

Reject all v11 candidates and keep v10. The sign-aware training
works directionally on the targeted failure (sign flips fall,
green/orange and red/black occupied rise, empty accuracy rises,
manual exact rises), but every pre-registered candidate breaches
the pre-registered expanded94 auto exact guardrail: exact falls
from 11/94 for v10 to 5-6/94 for all eight candidates, even as
auto per-point, macro, and LOSO all improve. That is the same
error-spreading pattern seen at full alpha in v9 and v10: gains
spread across boards while a few previously exact auto boards pick
up a wrong-height error. Per the pre-registration, no candidate
is adoptable, and the coordinator should not spend honest cells
on these candidates as an adoption check. Se1a35 is the best
scoring candidate and the right starting point for the next
iteration design, not an adopted model.

- Best score Se1a35 versus v10: score 0.6984 versus 0.6851
  (plus 0.0133, above the 0.003 bar), synthetic close-pair jitter
  sign flips 1228 versus 1247, all guardrails pass except
  expanded auto exact 6/94 versus the required at least 10/94.
- Expanded94 auto (development-set), Se1a35 versus v10: exact
  6/94 versus 11/94, per-point 78.5 versus 77.9 percent,
  corrections 5.27 versus 5.41, empty 92.1 versus 91.6, occupied
  65.5 versus 64.8, macro per-point 75.5 versus 74.1, macro
  occupied 61.0 versus 58.9, LOSO macro per-point 73.9-77.0
  versus 72.4-75.4, sign flips 60 versus 68, occupied-to-empty
  149 versus 157, wrong height same sign 188 versus 180, bar
  nonzero 9/19 both, bar empty FP 1 both, decline 100 percent
  both, confident-wrong 0 both.
- Expanded94 manual (development-set), Se1a35 versus v10: exact
  12/94 versus 11/94, per-point 81.2 both, corrections 4.61
  versus 4.64, empty 95.7 versus 96.2, occupied 67.4 versus 66.8,
  macro 78.3/63.9 versus 77.8/62.5, LOSO 76.9-79.7 versus
  76.4-79.2, sign flips 67 versus 73, bar nonzero 9/19 versus
  8/19, bar FP 0 both.
- Held-out synthetic general jitter, Se1a35 versus v10:
  per-point 88.2 versus 87.8, occupied 81.7 versus 81.3, empty
  95.1 versus 94.8, sign flips 549 versus 560. Close-pair pooled
  jitter: per-point 78.9 versus 78.2, occupied 65.6 versus 64.9,
  empty 93.2 versus 92.6, sign flips 1228 versus 1247,
  to-empty 104 versus 101. Synthetic numbers are not real-photo
  accuracy.

Honest caveats: exact on 94 frames is a small-count statistic and
5 frames is within the range where a handful of boards flip, but
the drop is consistent across all eight candidates, both loss
variants, both epochs, and even the post-hoc alpha 0.15
diagnostic, so it is a real continuation-training effect on auto
corners, not one unlucky snapshot. Manual corners move the other
way (exact up to 13/94 at Se2a50), which points at interaction
with auto-corner registration error: the new weights read color
sign better but tolerate the auto warp slightly worse on tall
stacks (auto height 4+ accuracy 51.4 at Se1a35 and 47.9 at Se2a50
versus 52.8 for v10, wrong-height errors up). Rejecting is the
pre-registered call; the direction is worth another iteration
with exact-board protection, listed at the end.

## Baseline reproduced exactly first

V10 model_v10.npz sha256
7398d99dd90f06c67d62dadc17f20012dbc1f68b806e04b3d3c3428943598be0,
expanded94 with single-observation bar DP: auto exact 11/94,
per-point 77.9, corrections 5.41, empty 91.6, occupied 64.8,
macro 74.1/58.9, LOSO 72.4-75.4, bar nonzero 9/19, bar FP 1;
manual exact 11/94, per-point 81.2, corrections 4.64, empty 96.2,
occupied 66.8, bar nonzero 8/19, bar FP 0; decline 100 percent,
confident-wrong 0. This matches the iter10 combined report
exactly, before any v11 training.

## Diagnosis that drove the design

Expanded94 (development-set), v10 auto: occupied errors 405 of
1152 split to-empty 157, sign flips 68, wrong height same sign
180; empty-to-occupied 93. Heights 1-2 (n=769, 67.0 percent):
to-empty 131, sign flips 52, wrong height 71. Height 4+ (n=142,
52.8 percent): to-empty 11, sign flips 4, wrong height 52. So
heights 1-2 fail by to-empty and sign flip, tall stacks by wrong
height. Color pairs auto occupied: red/black 33.2 percent
(n=229, to-empty 66, flips 21, wrong height 66), green/orange
with green positive 48.3 (n=29, flips 13, to-empty 2), white/gray
40.0 (n=50, flips 6, to-empty 12), mint/gray 30.8 (n=13, flips
5), red/brown 37.5 (n=8, flips 2), white/black 75.6 (n=587).
Manual corners do not fix sign flips (73 manual versus 68 auto),
so sign confusion is color representation, not only registration.
Expanded94 contains no Belgrade, Malta, Oslo, or Africa pristine
source; those pairs are taught synthetically only.

Held-out synthetic close-pair diagnosis, v10 auto_jitter, pooled
occupied 64.9 percent, empty 92.6, sign flips 1247 versus
to-empty 101 and wrong height 230: on close pairs the dominant
failure is sign, by an order of magnitude. By family occupied and
flips: mint/grey 50.4 percent and 300 flips, pale grey 57.5 and
270, green/orange 59.6 and 257, grey/brown 64.1 and 205,
red-on-red 76.8 and 114, red/black 80.1 and 101. Positive
occupied 76.1 versus negative 53.7 on close pairs: the darker set
is read as the lighter set, consistent with absolute-luminance
bands in the old augmented themes (positive 98-252, negative
15-95, gap at least 50) teaching a hue and absolute-brightness
shortcut instead of relative ordering within the board.

## V11 changes

Code in sim-prototype-v11/ (prototype_v11.py, inference_v11.py,
train_v11.py copied from iter10-train/sim-prototype-v10 and
modified there), eval_v11.py and bar_dp.py in iter11-train/.
One shared training set, 2000 boards x2 variants (id, auto_jitter
with measured auto-corner affine), v10 slice mix, 50 percent
original plus 50 percent height-balanced sampler retained (train
height share of occupied: h1 40.8, h2 28.4, h3 15.8, h4 6.1, h5+
8.9 percent; empty fraction 48.5 percent, so empty points did not
vanish). Render 411s for training boards under parallel load,
workers 2, threads capped at 2, RAM checked before the run
(about 1.3 GiB available, feats about 113 MB).

- Close-pair themes (new make_close_pair_themes in
  prototype_v11.py): 54 of 180 themes, 9 each grey/brown,
  red-on-red, pale grey, green/orange, red/black, mint/grey.
  Luminance gap 14-72 instead of at least 50 with wide absolute
  bands. Hue-to-sign mapping deliberately broken: green positive
  and lighter in 65 percent of green/orange themes (Africa
  corrected sign) and orange positive in the rest; grey/brown,
  red/grey, and pale grey in both luminance orders, so red is not
  always positive and grey is not always negative. Point triangles
  equal a checker color in about 65 percent of close themes.
  Remaining themes: classic 18, hue-augmented 18, saturated 18,
  real-board 36, hard pairs 27, Malta/Oslo 9. Total hard-theme
  share is not raised above v10, to avoid the v7 collapse.
- Variant C (control): v10 height-aware loss with empty guardrail
  (empty 1.0, h1 2.2, h2 3.0, h3 3.0, h4+ 3.6, tray 1.5).
  Variant S (sign-aware): same weights plus auxiliary sign-group
  loss lambda 0.7 on occupied point strips (minus log of total
  probability mass on the correct sign, penalizing opposite-sign
  mass directly) and empty-group loss lambda 0.3 on empty strips
  as the empty-collapse guardrail. Same data, same order seed,
  lr 0.0003 epoch 1, 0.00018 epoch 2, snapshots epoch1 alpha 0.35
  and epoch2 alpha 0.25/0.35/0.5 toward v10 point weights.
  Architecture unchanged, bar strips excluded from point training.
- Empty collapse check: empty accuracy rises in every candidate
  on synthetic general, synthetic close, and expanded auto. The
  guardrails worked; the failure mode is exact-board spreading
  under auto corners, not empty collapse.
- Recovery note: a runtime restart interrupted training after
  Se2a25 was saved. Se2a35 and Se2a50 were reconstructed
  algebraically from Se2a25 and v10 (same trained weights, alpha
  interpolation), synthetic sets regenerated with identical seeds
  and verified exact against recorded v10 and Ce2a50 metrics
  (recover_v11.py, recover-v11.log). Candidate grid unchanged.

## Selection table, expanded94 auto (development-set)

Decline is 100 percent and confident-wrong is 0 in every row.
Bar nonzero is 9/19 and bar empty FP is 1 in every row. Every
candidate fails only the auto exact guardrail (at least 10/94);
all other guardrails pass for all candidates.

| Candidate | Exact | Per-point | Corr | Empty | Occupied | Macro pp | Macro occ | LOSO pp | Flips | Score |
|---|---|---|---|---|---|---|---|---|---|---|
| v10 | 11/94 | 77.9% | 5.41 | 91.6% | 64.8% | 74.1% | 58.9% | 72.4-75.4 | 68 | 0.6851 |
| Se1a35 | 6/94 | 78.5% | 5.27 | 92.1% | 65.5% | 75.5% | 61.0% | 73.9-77.0 | 60 | 0.6984 |
| Se2a50 | 5/94 | 78.5% | 5.29 | 92.4% | 65.1% | 75.2% | 60.3% | 73.6-76.7 | 60 | 0.6961 |
| Se2a35 | 6/94 | 78.2% | 5.35 | 92.0% | 64.9% | 75.0% | 60.3% | 73.4-76.6 | 59 | 0.6949 |
| Ce2a50 | 5/94 | 78.2% | 5.35 | 92.7% | 64.3% | 75.2% | 59.8% | 73.6-76.8 | 60 | 0.6936 |
| Ce1a35 | 6/94 | 78.4% | 5.31 | 92.5% | 64.8% | 75.0% | 59.9% | 73.4-76.5 | 61 | 0.6930 |
| Ce2a35 | 5/94 | 78.0% | 5.39 | 92.4% | 64.2% | 74.6% | 59.2% | 72.9-76.0 | 62 | 0.6897 |
| Se2a25 | 6/94 | 78.0% | 5.39 | 91.9% | 64.7% | 74.4% | 59.3% | 72.7-75.9 | 64 | 0.6890 |
| Ce2a25 | 6/94 | 77.9% | 5.43 | 91.8% | 64.6% | 74.3% | 59.2% | 72.6-75.7 | 64 | 0.6879 |

Manual expanded94 (development-set): exact 11/94 v10, 11-12/94
control, 12-13/94 sign-aware (Se2a50 best: exact 13/94,
per-point 82.3, corrections 4.36, occupied 69.4, macro
80.3/67.8, LOSO 79.1-81.9, flips 57 versus 73, bar nonzero 9/19
versus 8/19, bar FP 0 both). Full tables with height, color-pair,
per-source, and synthetic family slices are in metrics-v11.json.

Reading the table: sign-aware S beats control C at matched
snapshots on score, macro occupied, and sign flips (Se1a35 versus
Ce1a35, Se2a35 versus Ce2a35, Se2a50 versus Ce2a50), so the
auxiliary sign loss adds a small real gain on identical data, on
top of the close-pair themes both variants share. Epoch 1 alpha
0.35 is the best snapshot; epoch 2 keeps improving manual and
synthetic but auto exact stays collapsed. The targeted slices
move: expanded auto green/orange occupied 48.3 to 65.5 percent
(Se1a35 and Se2a50, flips 13 to 8), red/black 33.2 to 37.1-40.2
(flips 21 to 19-20, to-empty 66 to 56-60), mint/gray 30.8 to
38.5 at Se1a35. White/gray does not move (40.0 to 38.0 auto) and
white/black slips (75.6 to 74.6), the cost side of the trade.
Synthetic close families jitter, Se2a50 versus v10 occupied:
mint/grey 50.4 to 52.5, pale grey 57.5 to 58.7, green/orange
59.6 to 60.6, grey/brown 64.1 to 64.5, red-on-red 76.8 to 77.1,
red/black 80.1 to 81.7; flips fall in every family except
grey/brown (205 both). Gains are real but small: one short
continuation run at low lr and alpha at most 0.5 does not close
a 1247-flip synthetic gap, it trims it by 19-41 flips.

Post-hoc diagnostic, flagged, not used for selection: alpha 0.15
interpolations Se1a15, Se2a15, Ce1a15 evaluated on expanded94
only (metrics-v11-posthoc-alpha15.json). Auto exact 7, 8, 7 of 94
versus 11 for v10, with macro and per-point near v10. Even a
small step toward the new weights breaks auto exact boards, so
lower alpha alone is not the fix; the next iteration needs
exact-board protection during training, not just interpolation.

## Bar head frozen verification

Bar array hash (sha256 over PARAM_KEYS names and array bytes)
c9151d2d18f283f6af98bdac283e2d10c01e7dc8872512346d605f437268dfd2
for v10 and for all eight candidates and three post-hoc files.
Independent check after training: every bar array byte-equal to
v10 (np.array_equal per key) in every saved candidate file.
Candidate sha256: Ce1a35 7c49eb8e, Ce2a25 26c1bcfd, Ce2a35
8c4b9967, Ce2a50 fb6dacc9, Se1a35 6932aa01, Se2a25 8ef0c3f5,
Se2a35 8af009ea, Se2a50 9f32c08d (prefixes; full hashes in the
worker report). Bar behavior confirms the freeze: bar nonzero
9/19 auto and bar FP 1 auto for every candidate, same as v10;
manual bar nonzero 9/19 versus 8/19 for v10 comes from point
totals coupling in the DP, not bar weights.

## Target bar status and next levers

Not met, by a wide margin. Best cells remain v10 expanded auto
exact 11/94 and Se2a50 manual exact 13/94 (development-set),
per-point at most 82.3, corrections at least 4.36, decline 100
percent, against targets of 75-90 percent exact, 98 percent
per-point, at most 1.0 corrections. Mandatory review remains
essential. Next levers, in order: (1) exact-board protection,
for example DP-aware or board-level loss, replay of boards the
current model reads exactly under auto jitter, or a penalty on
changing high-confidence strips, since per-point gains keep
spreading errors onto previously exact boards; (2) stronger
close-pair training once exact is protected, more boards and
epochs at the sign-aware loss, since family gains are consistent
but small and mint/grey plus pale grey remain near 52-59 percent
synthetic occupied; (3) tall-stack wrong-height under auto
corners (height 4+ auto accuracy fell in every candidate), more
auto-jitter tall-stack examples or registration-robust height
features; (4) white/gray did not improve, check whether pale
grey themes need lighter negative sets closer to white than the
current gap floor allows. Keep v10 as the adopted model.

## Files

- RESULTS-v11-train.md, PREREGISTRATION-v11.md, metrics-v11.json
  (combined synthetic plus expanded94 selection),
  metrics-v11-v10-baseline.json,
  metrics-v11-selection-candidates.json,
  metrics-v11-posthoc-alpha15.json (post-hoc, flagged),
  train-v11-info.json, train-v11.log, recover-v11.log
- model_v11_candidate{Ce1a35,Ce2a25,Ce2a35,Ce2a50,Se1a35,Se2a25,
  Se2a35,Se2a50}.npz, model_v11_posthoc{Ce1a15,Se1a15,Se2a15}.npz
  (post-hoc diagnostic only, do not adopt)
- sim-prototype-v11/prototype_v11.py (close-pair themes),
  inference_v11.py, train_v11.py; eval_v11.py, select_v11.py,
  recover_v11.py, bar_dp.py (copy of iter10 candidate DP)
