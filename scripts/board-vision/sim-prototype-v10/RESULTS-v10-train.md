# Board vision v10 training results (iteration 10, worker 1)

Occupied-accuracy training warm started from adopted v9
(Be1a50), bar head frozen byte-equal from v9/v8 in every
candidate (verified). Mandatory human review retained, decline
threshold 0.6, temperature 1.12, totals DP, sign by
positive_is_lighter. Downloaded frames are local evaluation
data only, never committed. No real labels used in training.

Selection protocol, stated plainly: candidates were selected
ONLY on held-out synthetic (700 boards, new seed 1010900, id and
auto_jitter variants, held-out classic plus real, hard, and
Malta/Oslo themes, original position sampler) plus expanded94
per-source macro and leave-one-source-out (LOSO) macro range.
Expanded94 is partly development-set and every expanded94
number below is a development-set number. Pristine14, unseen31,
and additions18 were never evaluated, tuned on, or used for
selection by this worker; the coordinator may report them for
the chosen candidate as honest cells. One post-hoc alpha check
(a20/a25/a42 around the pre-registered grid winner) is flagged
as post-hoc below and was not used to change the pick.

## Verdict first

Recommend adopting v10 candidate Be2a35 over v9, provisionally
on the coordinator honest-cell evaluation, as model_v10.npz
(sha256 7398d99dd90f06c67d62dadc17f20012dbc1f68b806e04b3d3c3428943598be0).
The gain is small on expanded94 auto and clear on synthetic
and manual corners, with no empty collapse and no
confident-wrong regression:

- Expanded94 auto (development-set): exact 10/94 to 11/94,
  per-point 77.8 to 77.9 percent, corrections 5.45 to 5.43,
  empty 91.8 to 91.6 percent, occupied 64.5 to 64.8 percent,
  macro per-point 73.9 to 74.1, macro occupied 57.7 to 58.9,
  LOSO macro per-point range 72.2-75.3 to 72.4-75.4, bar
  nonzero 10/19 both, bar empty FP 3 both, decline 100 percent
  both, confident-wrong 0 both.
- Expanded94 manual (development-set): exact 11/94 both,
  per-point 80.7 to 81.2, corrections 4.78 to 4.65, empty
  96.3 to 96.2, occupied 65.7 to 66.8, macro per-point 77.6
  to 77.8, macro occupied 62.0 to 62.5, bar nonzero 8/19
  both, bar empty FP 2 to 1.
- Held-out synthetic raw per-point: id 91.9 to 92.5 percent
  (empty 96.6 to 97.0, occupied 87.4 to 88.3), auto_jitter
  86.6 to 87.6 (empty 93.4 to 94.2, occupied 80.2 to 81.3).
  Synthetic numbers are not real-photo accuracy.

Honest caveats: exact plus one frame on 94 is noise-level, and
auto per-point plus 0.1 is tiny. The adopt case rests on the
combination, not any single number: synthetic empty and
occupied both up in both variants, expanded macro occupied up
1.2 points auto and 0.5 manual, LOSO range shifted up, manual
occupied up 1.1, exact not down in either corner mode, and a
flat alpha plateau (post-hoc a20/a25/a42 auto exact 10-11/94,
macro occupied 58.6-59.0) rather than a knife-edge spike. If
the coordinator honest cells regress, reject and keep v9; the
expanded94 evidence alone would not justify a confident claim.

## Diagnosis that drove the design (expanded94, development-set)

V9 auto slices, reproduced exactly by eval_v10.py before
training: heights 1-2 are 769 of 1152 occupied points (67
percent) at 66.3 percent accuracy and account for 132 of 161
occupied-to-empty errors; height 4+ is 142 points at 52.1
percent (5+ alone 46.8). Occupied errors split roughly in
thirds: to-empty 161, sign flips 67, wrong height same sign
181. By label color, red occupied is 37.3 percent (n=118),
black 57.8 (n=393), white 79.5 (n=449); positive occupied
69.4 versus negative 59.3. Renderer diagnosis: the original
position sampler makes height 1 about 50 percent of occupied
points and heights 2/3 only about 21/11 percent, the reverse
of where exact-count errors concentrate.

## V10 changes

Code in sim-prototype-v10/ (prototype_v10.py and
inference_v10.py copied from v9, train_v10.py new). One shared
training set, 3000 boards x2 variants (id, auto_jitter with
measured auto-corner affine), v9 slice mix exactly, so the two
loss variants are comparable. Render 498s, total train wall
2325s under parallel load, workers 2, threads capped at 2.

- Themes, moderate hard increase, not the v7 jump: of 180,
  classic 18, hue-augmented 18, saturated 18, real-board 45,
  hard pairs 54 (30 percent; v9 22.8, v7 40), Malta/Oslo 27
  (15 percent; v9 10). Positive always the lighter set.
- Positions: 50 percent original sampler, 50 percent
  height-balanced sampler (15 per side, tall stack seeded on
  about 40 percent of sides, increments favoring 1-to-2 and
  2-to-3). Resulting train height share of occupied: h1 40.3
  percent (original about 49.9), h2 28.8 (21.1), h3 15.8
  (11.4), h4 5.9, h5+ 9.2 (about 10.8, slightly down in share,
  compensated by loss weights in variant B). Occupied points
  per board 12.31, empty fraction 48.7 percent, so empty
  points did not vanish.
- Variant A: v9 loss weights (empty 0.8, occupied 2.2, tall
  3.0). Variant B: height-aware loss with empty guardrail
  (empty 1.0, h1 2.2, h2 3.0, h3 3.0, h4+ 3.6, tray occupied
  1.5). Same data, same order seed, lr 0.0004 epoch 1,
  0.00025 epoch 2, snapshots at alpha 0.35/0.5/0.75/1.0
  interpolated toward v9 point weights. Bar strips excluded
  from point training, bar head frozen.
- Architecture unchanged. A strip-context change would break
  warm start and inference compatibility and was not attempted
  within CPU limits; the v6 zoned neighbor context stays.
- Confounding, stated plainly: themes, positions, and
  continuation training changed together versus v9, so A/B
  versus v9 does not attribute the gain to one ingredient.
  B versus A does isolate the loss change on identical data.

## Selection table, expanded94 auto (development-set)

Decline is 100 percent and confident-wrong is 0 in every row.
Bar nonzero is 10/19 and bar empty FP is 3 unless noted.

| Candidate | Exact | Per-point | Corr | Empty | Occupied | Macro pp | Macro occ | LOSO pp |
|---|---|---|---|---|---|---|---|---|
| v9 | 10/94 | 77.8% | 5.45 | 91.8% | 64.5% | 73.9% | 57.7% | 72.2-75.3 |
| Ae1a35 | 10/94 | 77.3% | 5.56 | 91.7% | 63.6% | 73.2% | 57.1% | 71.4-74.5 |
| Ae1a100 | 5/94 | 77.0% | 5.67 | 92.2% | 62.4% | 72.2% | 55.2% | 70.6-74.0 |
| Ae2a35 | 10/94 | 77.7% | 5.49 | 91.6% | 64.3% | 73.8% | 58.2% | 72.1-75.1 |
| Ae2a75 | 7/94 | 78.0% | 5.40 | 91.8% | 64.8% | 73.9% | 58.6% | 72.3-75.2 |
| Ae2a100 | 4/94 | 77.9% | 5.44 | 92.1% | 64.2% | 73.4% | 57.3% | 71.9-74.7 |
| Be1a35 | 10/94 | 77.3% | 5.56 | 91.7% | 63.6% | 73.1% | 57.1% | 71.4-74.5 |
| Be1a100 | 5/94 | 77.4% | 5.57 | 93.1% | 62.3% | 72.6% | 55.0% | 70.9-74.3 |
| Be2a35 chosen | 11/94 | 77.9% | 5.43 | 91.6% | 64.8% | 74.1% | 58.9% | 72.4-75.4 |
| Be2a50 | 7/94 | 77.9% | 5.44 | 91.9% | 64.4% | 74.1% | 58.7% | 72.4-75.5 |
| Be2a75 | 6/94 | 78.2% | 5.36 | 92.3% | 64.7% | 74.0% | 58.3% | 72.4-75.3 |
| Be2a100 | 6/94 | 78.4% | 5.31 | 92.6% | 64.8% | 74.0% | 58.4% | 72.5-75.4 |
| Be2a20 post-hoc | 10/94 | 77.8% | 5.45 | 91.4% | 64.8% | 74.2% | 59.0% | 72.5-75.5 |
| Be2a25 post-hoc | 11/94 | 77.9% | 5.44 | 91.6% | 64.8% | 74.2% | 58.9% | 72.5-75.6 |
| Be2a42 post-hoc | 10/94 | 77.7% | 5.48 | 91.6% | 64.4% | 73.9% | 58.6% | 72.2-75.3 |

Full 19-candidate table with manual rows, height and color
slices, and per-source macro is in metrics-v10.json.

Reading the table: epoch 1 candidates all regress on
expanded94 auto despite synthetic gains, reject. Epoch 2 is
where manual corners jump (Be2a100 manual per-point 81.5,
occupied 67.6, macro 78.6/64.6) and synthetic keeps rising
with alpha (Be2a100 jitter per-point 88.3, occupied 82.0,
empty 95.0), but auto exact collapses at alpha 0.5 and above
(7, 6, 6 of 94) even as auto per-point rises, the same
error-spreading pattern as full-alpha v9. Alpha 0.35 toward
the trained weights is the guardrail that keeps exact while
retaining most macro gain. B beats A at epoch 2 alpha 0.35 on
macro occupied (58.9 versus 58.2), exact (11 versus 10), and
manual occupied (66.8 versus 66.1), so the height-aware loss
with empty guardrail is the better of the two loss variants
on identical data. Empty accuracy never collapses: worst
chosen-candidate empty change is minus 0.2 auto, and B
full-alpha empty actually rises to 92.6 auto and 97.5
synthetic id, the guardrail working as intended.

## Slices, chosen Be2a35 versus v9, expanded94 auto

Heights: h0 91.8 to 91.6 percent, h1 67.7 to 67.3, h2 65.6
to 66.8, h3 66.0 to 65.1, h4 56.2 both, h5+ 46.8 to 48.4,
h1-2 combined 66.3 to 67.0, h4+ 52.1 to 52.8. The targeted
h2 and tall slices move the right way, h1 and h3 slightly
down, net occupied plus 0.3. Colors: positive occupied 69.4
to 69.9, negative 59.3 to 59.5, red 37.3 to 39.0 (n=118),
black 57.8 to 57.3 (n=393), white 79.5 both, blue 63.0 to
67.4 (n=46). Red and black remain the dominant occupied
weakness by volume. Error split: occupied-to-empty 161 to
157, sign flips 67 to 68, wrong height same sign 181 to 180,
empty-to-occupied 91 to 93.

Synthetic height slices, auto_jitter, v9 to Be2a35: h1 80.3
to 81.1, h2 81.7 to 82.9, h3 78.8 to 80.7, h4 77.9 to 79.0,
h5+ 79.3 to 80.6, positive occupied 85.2 to 85.9, negative
75.3 to 76.7. Every synthetic slice improves; the real
development-set transfer is much smaller, which is the
remaining domain gap, not a training-set failure.

## Target bar status

Not met, by a wide margin. Best cell is v10 expanded94 manual
exact 11/94, per-point 81.2 percent, corrections 4.65,
decline 100 percent, against targets of 75 to 90 percent
exact, 98 percent per-point, at most 1.0 corrections.
Mandatory review remains essential. Next levers, in order:
coordinator honest-cell check of Be2a35 before adoption;
red/black occupied color gap (39/57 percent auto) is now the
largest named weakness and needs renderer realism for dark
sets on dark points, not just theme share, since raising hard
share plus continuation already plateaued; exact-count
fragility at higher alpha suggests probability calibration or
DP-aware training rather than more epochs; heights 1 and 3
slipped slightly and should be watched if the balanced
sampler share rises.

## Files

- RESULTS-v10-train.md, metrics-v10.json (combined synthetic
  plus expanded94 selection), metrics-v10-v9-baseline.json,
  metrics-v10-selection-Ae1/Ae2/Be1/Be2.json,
  metrics-v10-selection-Be2-alpha-posthoc.json, eval_v10.py
  (expanded94 only)
- model_v10.npz (Be2a35, recommended; sha256 7398d99d...),
  sim-prototype-v10/model_v10.npz (same),
  sim-prototype-v10/model_v10_candidate{A,B}e{1,2}a{35,50,75,100}.npz,
  plus post-hoc Be2a20/a25/a42
- sim-prototype-v10/prototype_v10.py, inference_v10.py,
  train_v10.py, train-v10.log, train-v10-info.json
