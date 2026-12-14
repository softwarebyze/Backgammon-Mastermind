# Board vision v7 results (iteration 7, worker A training)

Empty versus occupied loss rebalance, hard color-pair themes raised,
bar sampling and loss raised, broad registration slice raised, full
warm start from v6 phase A. Mandatory human review retained, decline
threshold 0.6 unchanged, temperature 1.12 unchanged, totals DP.
Downloaded frames are local evaluation data only, never committed.
Candidate selection used the original 77 frames only, which is
development-set selection and is flagged as such. Expanded93 is
development-set in part. Pristine15 was reported only after the
candidate was fixed, never used for training, tuning, or selection.
Newsources13 was not tuned on.

## Verdict first

V7 is not adopted. Keep v6 phase A as the final model. The selected
v7 candidate C recovered empty accuracy and partially repaired the
Ow_-WNcpLKo auto-corner regression, and pristine15 auto per-point
rose slightly, but exact-board count fell in every subset and corner
mode (expanded93 auto 9/93 to 6/93, manual 9/93 to 8/93, all108
auto 9/108 to 6/108), occupied accuracy fell, occupied-to-empty
rose, and nonzero bar got worse (2/19 to 1/19 expanded93). That is
not a verified improvement. Decline stayed 100% and confident-wrong
stayed 0 everywhere, so there is no confident-wrong regression, but
exact and occupied regressions are enough to reject v7.
model_v7.npz is candidate C, kept for the record, not the final
model. The final model remains iter6-train/model_v6.npz.

## V6 diagnosis before (diagnosis-v6.md, expanded93)

- Height, auto: empty 90.4% (104 of 1088 to occupied), height 1
  67.3%, height 2 61.3%, height 3 62.3%, height 4 55.0%, height 5+
  44.8%. Manual empty was 96.5%, so the empty loss is mostly an
  auto-corner registration effect, not a manual-corner effect.
- Color pairs, auto: red versus black occupied 26.6% (per-point
  60.9%, empty 99.5%), white versus gray occupied 34.0%, mint versus
  gray occupied 7.7%, green versus orange occupied 48.3%, white
  versus black per-point 80.2% with empty only 85.4%, white versus
  dark translucent 92.6%. Positive stacks 65.1% accurate, negative
  57.8% under auto corners.
- Bar, auto: nonzero bar 2/19 correct, 17 nonzero bar strips
  predicted empty, 7 empty bar strips predicted occupied. Bar
  accuracy 87.1% is mostly empty-bar accuracy.
- Ow_-WNcpLKo (white versus black, 12 frames): v5 auto per-point
  81.6% exact 1/12, v6 auto 68.8% exact 0/12, while manual was flat
  (v5 85.1%, v6 84.4%, exact 1/12 both). Auto empty accuracy fell
  86.9% to 63.4% (53 empty points predicted occupied), occupied was
  nearly flat (76.2% to 74.1%). Same auto corners for both models
  and manual flat, so this is a model by auto-corner interaction,
  not corners alone and not theme alone. Ow auto corners average
  35.5 px from the manual refits, among the larger residuals. The
  wider v6 strip plus occupied upweighting reads neighbor stacks
  under misregistration as occupied center points on this source.

## V7 changes

Architecture unchanged from v6 (48 px strips, zoned neighbor pooling,
99529 parameters), so full warm start from v6 phase A was possible
and used for every candidate. No bar-specific head and no narrower
bar strip; bar treatment was bar-specific loss and sampling only,
to keep the warm start exact and the comparison clean.

Training, in sim-prototype-v7/train_v7.py, no real labels used:

- One shared rendered set for candidates A and B: 3200 boards x2
  variants (id, reg_mild), render 181s. Candidate C re-rendered the
  identical set from the same seeds. Mix: train/mild 40%, clean/mild
  15%, tilt/mild 10%, dim/mild 5%, hand/mild 5%, overlap/mild 5%,
  clean/registration 20% (broad registration raised from 10% for
  auto-corner empty-point robustness).
- Themes: classic 10%, hue-randomized 10%, saturated 10%, real-board
  30%, hard color-pair 40% (raised from 25%; red versus black and
  other low luminance gap pairs).
- Bar sampling weights doubled in sample_position (non-endgame x6,
  endgame x4). Rendered bar strips were 52.4% nonzero, far above
  the real rate near 10%, which likely overshot; see bar results.
- Loss grid, selected only on orig77, development-set:
  - A mild rebalance, 2 epochs lr 0.00085: empty 1.2, occupied 1.8,
    tall 2.5, nonzero bar 7.0, empty bar 1.2. Loss 0.7218 to 0.6840.
  - B strong empty, 2 epochs lr 0.00085: empty 1.7, occupied 1.5,
    tall 2.2, nonzero bar 7.0, empty bar 1.5. Loss 0.6980 to 0.6617.
  - C gentler, added after A and B overcorrected, 1 epoch lr 0.0006:
    empty 1.0, occupied 2.0, tall 2.8, nonzero bar 6.0, empty bar
    1.0. Loss 0.7372. V6 loss was empty 0.8, occupied 2.2, tall 3.0,
    nonzero bar 5.0, empty bar 1.0.
- Wall time: A plus B 1130s including render, C 417s including
  re-render, total training wall about 25.8 minutes. Render workers
  2, BLAS and OMP threads capped at 2.

Orig77 selection, development-set, manual refit and auto:

| Candidate | Manual exact | Manual per-point | Auto exact | Auto per-point | Auto empty | Auto occupied | Auto bar nonzero |
|---|---|---|---|---|---|---|---|
| v6 | 9/77 | 81.4% | 9/77 | 77.1% | 92.3% | 62.3% | 2/17 |
| v7A | 7/77 | 78.7% | 5/77 | 76.5% | 95.9% | 57.6% | 0/17 |
| v7B | 3/77 | 75.6% | 3/77 | 75.3% | 97.0% | 54.3% | 0/17 |
| v7C | 8/77 | 80.5% | 6/77 | 77.5% | 94.9% | 60.6% | 1/17 |

Candidate C selected as v7 by mean manual plus auto per-point among
v7 candidates. Even C trails v6 on that mean (79.0% versus 79.3%)
and on exact count. Empty accuracy recovered monotonically with
empty loss weight, but occupied accuracy fell faster. The empty
versus occupied tradeoff is steep at this model size and training
budget; extra synthetic training also keeps hurting occupied reads,
consistent with the v6 phase B regression.

## Real frames, v6 versus v7 candidate C, totals DP, decline 0.6

Exact means all 24 points and both bar counts correct. Corrections
means wrong strips among 26 per frame. Manual corners are iter6
inner-field refits for expanded93 and per-source estimates for
pristine15. Auto corners are iter6-combined/auto-corners-108.json.
Decline is 100% and confident-wrong is 0 in every cell.

| Subset | Model | Corners | Exact | Per-point | Corrections | Occupied acc | Occupied-to-empty | Empty acc | Empty-to-occ | Sign flips | Under | Over | Bar acc | Bar nonzero |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| orig77 | v6 | manual | 9/77 | 81.4% | 4.77 | 65.5% | 114 | 97.8% | 20 | 57 | 111 | 42 | 85.1% | 2/17 |
| orig77 | v7 | manual | 8/77 | 80.5% | 4.96 | 63.4% | 130 | 98.1% | 17 | 56 | 121 | 36 | 85.7% | 1/17 |
| orig77 | v6 | auto | 9/77 | 77.1% | 5.77 | 62.3% | 131 | 92.3% | 70 | 61 | 126 | 36 | 87.0% | 2/17 |
| orig77 | v7 | auto | 6/77 | 77.5% | 5.65 | 60.6% | 140 | 94.9% | 46 | 58 | 134 | 38 | 87.7% | 1/17 |
| expanded93 | v6 | manual | 9/93 | 80.3% | 5.03 | 64.9% | 145 | 96.5% | 38 | 71 | 133 | 52 | 84.4% | 2/19 |
| expanded93 | v7 | manual | 8/93 | 79.5% | 5.18 | 63.0% | 165 | 96.9% | 34 | 67 | 145 | 46 | 86.6% | 1/19 |
| expanded93 | v6 | auto | 9/93 | 75.6% | 6.11 | 61.5% | 169 | 90.4% | 104 | 70 | 151 | 50 | 87.1% | 2/19 |
| expanded93 | v7 | auto | 6/93 | 75.8% | 6.06 | 59.4% | 178 | 93.0% | 76 | 71 | 162 | 53 | 87.1% | 1/19 |
| pristine15 | v6 | manual | 0/15 | 60.0% | 10.13 | 34.8% | 45 | 86.4% | 24 | 54 | 18 | 3 | 73.3% | 1/6 |
| pristine15 | v7 | manual | 0/15 | 62.5% | 9.60 | 37.5% | 43 | 88.6% | 20 | 58 | 12 | 2 | 70.0% | 0/6 |
| pristine15 | v6 | auto | 0/15 | 70.8% | 7.53 | 52.2% | 24 | 90.3% | 17 | 41 | 22 | 1 | 73.3% | 0/6 |
| pristine15 | v7 | auto | 0/15 | 71.4% | 7.40 | 49.5% | 26 | 94.3% | 10 | 41 | 22 | 4 | 73.3% | 0/6 |
| all108 | v6 | manual | 9/108 | 77.5% | 5.74 | 60.8% | 190 | 95.1% | 62 | 125 | 151 | 55 | 82.9% | 3/25 |
| all108 | v7 | manual | 8/108 | 77.2% | 5.80 | 59.5% | 208 | 95.7% | 54 | 125 | 157 | 48 | 84.3% | 1/25 |
| all108 | v6 | auto | 9/108 | 75.0% | 6.31 | 60.2% | 193 | 90.4% | 121 | 111 | 173 | 51 | 85.2% | 2/25 |
| all108 | v7 | auto | 6/108 | 75.2% | 6.25 | 58.1% | 204 | 93.2% | 86 | 112 | 184 | 57 | 85.2% | 1/25 |

Pristine15 manual corners are rough per-source estimates; pristine
auto is the honest generalization signal. It rose 70.8% to 71.4%
per-point with corrections 7.53 to 7.40, exact still 0/15. That
small gain does not offset exact and occupied regressions on the
larger sets, and pristine was not used for selection.

## Diagnosis after (diagnosis-v6-vs-v7.md, expanded93 auto)

- Height: empty 90.4% to 93.0%, but height 1 fell 67.3% to 62.9%,
  height 2 61.3% to 60.3%, height 3 62.3% to 60.3%, height 4 55.0%
  to 51.2%, height 5+ flat 44.8%. The rebalance bought empty points
  with occupied points at nearly every height.
- Color pairs: red versus black improved, per-point 60.9% to 63.0%,
  occupied 26.6% to 31.0%, consistent with hard themes at 40%.
  White versus dark translucent 92.6% to 93.6%, white versus blue
  72.0% to 73.2%, white versus gray 53.1% to 54.2%. White versus
  black per-point flat 80.2% to 80.0% with empty 85.4% to 90.2% and
  occupied 75.3% to 70.3%. Green versus orange collapsed 66.7% to
  45.8% on only 2 frames, occupied 48.3% to 13.8%; mint versus gray
  fell 50.0% to 45.8% on 1 frame. Small-pair swings are noisy but
  the green versus orange drop is a real warning sign.
- Bar: nonzero bar 2/19 to 1/19 expanded93 both corner modes, bar
  accuracy flat auto at 87.1%. Doubling bar sampling to 52.4%
  nonzero synthetic bar strips plus nonzero loss x6 did not help
  real nonzero bar. The bar strip problem is likely visual (adjacent
  point stacks in neighbor zones, cube and dice clutter, bar width
  variation), not prior or loss weight. A dedicated bar head or
  narrower bar strip with neighbor zones masked remains untested.
- Ow_-WNcpLKo: auto per-point 68.8% to 72.2%, empty 63.4% to 78.6%
  (empty-to-occupied 53 to 31), occupied 74.1% to 65.7%, exact
  still 0/12. Manual 84.4% to 85.1%, exact 1/12 both. Partial
  repair only; still far below v5 auto 81.6% and manual 85.1%.
  Per-frame auto gains concentrated in frame_06000s, frame_07200s,
  frame_07800s, frame_08400s, frame_09600s, with losses on
  frame_11400s and frame_12600s.

## Target bar status

Not met, and v7 does not move toward it on exact count. Best cell
remains v6 expanded93 manual exact 9/93 (9.7%), per-point 80.3%,
corrections 5.03, decline 100%, versus targets of 75 to 90% exact,
98% per-point, at most 1.0 corrections. Pristine exact 0/15.
Mandatory review remains essential.

Next levers suggested by this run: stop trading empty against
occupied through global loss weights, since the frontier here is
steep and exact count is the casualty; try a dedicated bar treatment
that changes what the bar strip sees (masked neighbor zones or a
narrower bar crop) rather than sampling and loss; investigate why
added synthetic training keeps eroding occupied accuracy from a warm
start (capacity, synthetic distribution drift, or dropout and lr);
keep hard themes, which helped red versus black; and get more
diverse labeled sources, since several color pairs rest on 1 to 4
frames. Do not tune on pristine15 or newsources13.

## Files

- diagnosis-v6.md, diagnosis-v6.json, diagnose_v6.py
- diagnosis-v6-vs-v7.md, diagnosis-v6-vs-v7.json,
  diagnose_compare_v7.py
- RESULTS-v7.md, metrics-v7.json, metrics-orig77-selection.json,
  metrics-orig77-candidateC.json, eval_v7.py
- per-frame-v7-auto-108.jsonl, per-frame-v7-manual_refit-108.jsonl,
  each with label-space probs_label
- model_v7.npz (candidate C, selected among v7 candidates, not
  adopted; sha256 4d4e2c3d73a69113), sim-prototype-v7/model_v7.npz
  (same), sim-prototype-v7/model_v7_candidateA.npz,
  model_v7_candidateB.npz, model_v7_candidateC.npz
- sim-prototype-v7/prototype_v7.py, inference_v7.py, train_v7.py,
  train-v7.log, train-v7-candidateC.log, train-v7-info.json,
  train-v7-info-C.json
