# Board vision v6 results (iteration 6, worker A training)

Wider strips with neighbor-column context, hard color-pair themes,
occupied and tall-stack loss upweighting, partial warm start from v5.
Mandatory human review retained, decline threshold 0.6 unchanged,
confident-wrong must stay 0 and did. Downloaded frames are local
evaluation data only, never committed. No synthetic number below is a
real-accuracy claim. Model selection between phase A and phase B used
the original 77 frames only, which is development-set selection and
is flagged as such. The newest 13 frames from 3 new sources were not
used for training, tuning, or selection; they are reported separately.

## V5 diagnosis summary (diagnosis-v5.md, 93 frames, auto corners)

- By height: empty 94.9% accurate (1088 points), height 1 62.1%,
  height 2 58.2%, height 3 62.3%, height 4 46.2%, height 5+ 48.3%.
  Mean absolute count error rises from 0.45 at height 1 to 2.22 at
  height 5+. Occupied-to-empty is 166 of 1144 occupied points,
  concentrated at height 1 (73/248) and height 2 (63/519).
  Undercounts 178, sign flips 92, empty-to-occupied 56.
- By color pair (theme proxy, confounded with source): red versus
  black occupied accuracy 17.9%, red stacks 17.8% accurate, black
  stacks 48.1%, white stacks 79.8%, white versus gray occupied 30.0%,
  mint versus gray occupied 0.0%, green versus orange occupied 44.8%
  with many sign flips. White versus black occupied 72.5%, white
  versus dark translucent 87.9%.
- By region: bar-adjacent columns worst at 69.6% per-point, column 5
  at 65.6% and column 7 at 67.2% (columns numbered left to right
  0..11). Right-block occupied accuracy trails left-block. Top and
  bottom rows are similar overall, bottom has more occupied-to-empty.
- Bar: nonzero bar correct 1/19 under auto corners, 17 occupied bar
  strips predicted empty and 17 empty bar strips predicted occupied.
- Manual corners are worse across the board, occupied-to-empty 306,
  so registration error still converts occupied points to empty.

## V6 changes

Architecture, in sim-prototype-v6/inference_v6.py and
prototype_v6.py, geometry unchanged from v5 (left centers 38+22i,
right 188+22i, bar 168, field x24..312 y20..250):

- Strip width 24 to 48 px, feature grid 6x28 to 12x28, so both
  neighbor point centers at plus/minus 22 px are inside the strip.
- First conv 3x3 stride (1,2) as in v5, output width 6. Width pooling
  is zoned: left neighbor zone and right neighbor zone max-pooled,
  center zone max plus mean pooled, concatenated as [max_left,
  max_center, mean_center, max_right] (80 channels). Neighbor stacks
  are visible but position-tagged.
- Partial warm start from v5 phase C: cw1, cb1, cb2, cw3, cb3, w4,
  b4, w5, b5 copy exactly. cw2 grows from 120 to 240 input rows;
  center-zone blocks copy v5 max and mean blocks, neighbor-zone
  blocks start at zero. Full warm start was not possible because the
  pooled channel count changed.
- Parameters 99529, versus v5 96169.

Training, in sim-prototype-v6/train_v6.py, no real labels used:

- Mild registration only, phase C level: style mode mild (pitch
  0.95..1.02, block offsets plus/minus 3, dx plus/minus 4, dy
  plus/minus 3, base inset 0..5, anisotropy 0.92..1.12) plus
  reg_mild extraction, with the phase C recipe 10 percent broad
  registration slice retained. Mix: train/mild 45%, clean/mild 20%,
  tilt/mild 10%, dim/mild 5%, hand/mild 5%, overlap/mild 5%,
  clean/registration 10%. Variants id plus reg_mild per board.
- Themes: classic 15%, hue-randomized 15%, saturated 15%, real-board
  30%, new hard color-pair themes 25% (red positive versus black with
  checker equal to a point color, white versus mid-luminance gray,
  mint versus gray, green versus orange in both luminance orders, red
  versus brown, bright red versus blue). Positive is always the
  higher-luminance set.
- Loss: occupied points x2.2 (was x1.5), height 4+ x3.0, empty points
  x0.8, nonzero bar x5.0 (was x3.0), empty bar x1.0, occupied tray
  x1.5, plus focal-ish detached weighting (1 - p_true)^0.5 and the
  existing sqrt inverse-frequency class weights clipped 0.3..5.
- Sampling: bar weight up (x3.0 non-endgame, x2.0 endgame), tall-stack
  forcing probability 0.35 to 0.55, checker diameter mostly 21..27 px.
- Size: phase A 4200 boards x2 variants, 2 epochs, lr 0.0016; phase B
  fresh 2400 boards x2 variants, 2 epochs, lr 0.0009. Total 6600
  boards and 26400 variant-epochs, versus v5 5700 boards and 24000
  variant-epochs across its three phases. Sized from measured render
  and train throughput on the shared VM. Render workers 2, BLAS and
  OMP threads capped at 2.
- Wall time 1513s total (25.2 min): phase A render 343s, train 735s,
  loss 0.7509 to 0.6836; phase B render 111s, train 324s, loss
  0.6911 to 0.6546.
- Temperature carried over from v5 at 1.12, not refit on v6 outputs.

Model selection, development-set: phase B regressed on the original
77 (manual exact 3/77, per-point 72.7%; auto exact 4/77, per-point
76.1%) versus phase A (manual 7/77, 74.8%; auto 9/77, 77.1%), so
phase A is the final v6 model. model_v6.npz is byte-identical to
model_v6_phaseA.npz, sha256 8ae9fe67e0d5eccce. Phase B weights are
kept as model_v6_phaseB.npz. More training at lr 0.0009 on fresh
boards hurt here, which suggests the wider model is near its useful
training budget at this recipe or the extra phase overfits the
synthetic distribution.

## Real frames, totals DP, decline 0.6

Exact means all 24 points and both bar counts correct. Corrections
means wrong strips among 26 per frame. Auto corners are the iter5
file auto-corners-93.json; auto metrics on orig77 and expanded93 are
development-set because corner weights were tuned on the original 77.
Decline is 100% and confident-wrong is 0 in every cell below.

| Subset | Model | Corners | Exact | Per-point | Corrections | Occupied acc | Occupied-to-empty | Empty acc | Sign flips | Under | Over | Bar acc | Bar nonzero |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| orig77 | v5 | manual | 3/77 | 73.0% | 7.06 | 53.5% | 238 | 93.1% | 72 | 92 | 34 | 70.8% | 0/17 |
| orig77 | v6 | manual | 7/77 | 74.8% | 6.55 | 57.5% | 192 | 92.6% | 71 | 84 | 52 | 75.3% | 1/17 |
| orig77 | v5 | auto | 7/77 | 78.0% | 5.66 | 60.0% | 129 | 96.5% | 77 | 148 | 21 | 81.2% | 1/17 |
| orig77 | v6 | auto | 9/77 | 77.1% | 5.77 | 62.3% | 131 | 92.3% | 61 | 126 | 36 | 87.0% | 2/17 |
| expanded93 | v5 | manual | 3/93 | 71.2% | 7.52 | 52.2% | 306 | 91.2% | 96 | 105 | 40 | 69.9% | 1/19 |
| expanded93 | v6 | manual | 7/93 | 72.7% | 7.09 | 55.7% | 253 | 90.5% | 87 | 105 | 62 | 73.7% | 2/19 |
| expanded93 | v5 | auto | 7/93 | 76.3% | 6.08 | 58.6% | 166 | 94.9% | 92 | 178 | 38 | 81.2% | 1/19 |
| expanded93 | v6 | auto | 9/93 | 75.6% | 6.11 | 61.5% | 169 | 90.4% | 70 | 151 | 50 | 87.1% | 2/19 |
| newsources13 | v5 | manual | 0/13 | 59.6% | 10.38 | 42.1% | 64 | 79.1% | 19 | 9 | 3 | 65.4% | 1/2 |
| newsources13 | v6 | manual | 0/13 | 59.3% | 10.54 | 43.3% | 57 | 77.0% | 15 | 15 | 6 | 61.5% | 1/2 |
| newsources13 | v5 | auto | 0/13 | 65.7% | 8.62 | 46.3% | 34 | 87.2% | 14 | 25 | 15 | 80.8% | 0/2 |
| newsources13 | v6 | auto | 0/13 | 66.7% | 8.31 | 53.0% | 33 | 81.8% | 9 | 23 | 12 | 84.6% | 0/2 |

New 16 additions only, for completeness: v6 auto exact 0/16,
per-point 68.8%, corrections 7.75, versus v5 auto 0/16, 68.0%, 8.06.
V6 manual new16 is identical to v5 manual at 62.5% and 9.69.

Per-source auto corners, expanded93, per-point v5 to v6: 41aNoSehfZw
89.6 to 92.0 (exact 2 to 4 of 14), cKO7bBCb7II 94.2 to 92.6 (exact
2 to 3 of 13), Ow_-WNcpLKo 81.6 to 68.8 (exact 1 to 0 of 12, the one
large regression), a-NjHUOIo8w 58.3 to 66.7, 6KkgZf582ro 54.5 to
57.2, PPu38oxZNaE 75.0 to 72.0, rACn3XKLOMM 83.8 to 84.3, spW1KHxS2lU
61.5 to 64.6, 7KmvYPa0kus 53.1 flat, 5iOq4qCi-mM 79.2 flat,
wikimedia-commons 64.6 to 60.4, b8Ncyz-tht0 93.8 flat, d6rmNTK5zH8
64.6 to 66.7, DZvi938AG-k 45.8 to 50.0. Full per-source tables are in
metrics-v6.json.

## Diagnosis after, v6 versus v5 (diagnosis-v5-vs-v6.md)

- Height, auto 93: height 1 accuracy 62.1 to 67.3%, height 2 58.2 to
  61.3%, height 3 flat 62.3%, height 4 46.2 to 55.0% with mean
  absolute error 1.70 to 1.03, height 5+ 48.3 to 44.8% but mean
  absolute error 2.22 to 1.59. Empty accuracy fell 94.9 to 90.4%:
  the occupied upweighting traded empty-to-occupied errors for
  occupied accuracy, net per-point roughly flat under auto corners.
- Color pairs, auto 93: red versus black per-point 56.0 to 60.9%,
  occupied 17.9 to 26.6%; white versus gray occupied 30.0 to 34.0%
  with per-point flat at 53.1%; mint versus gray occupied 0.0 to
  7.7%; green versus orange occupied 44.8 to 48.3%. White versus
  black per-point fell 82.5 to 80.2% while occupied rose 72.5 to
  75.3%. Hard themes helped the targeted pairs and cost some
  white-versus-black empty accuracy.
- Region, auto 93: bar-adjacent columns improved 69.6 to 72.0%,
  consistent with neighbor context helping next to the bar. Interior
  and outer edge slipped about 1 point each.
- Bar accuracy rose, auto 81.2 to 87.1%, but nonzero bar is still
  only 2/19 correct. The bar strip remains a weak point; wider strips
  put adjacent point stacks in the bar strip neighbor zones.
- Manual corners improved more than auto: occupied-to-empty 306 to
  253, exact 3 to 7 of 93. The wider strip is more tolerant of the
  manual-corner registration error. Under auto corners, where
  registration is already better, the gain is mostly exact-board
  count, not per-point.

## Synthetic sanity slices, v6 only

Fresh seeds, 40 boards per slice, v6 renderer and extraction.
Synthetic only, not real accuracy, and not directly comparable to v5
synthetic slices because extraction changed. Wrong-confident 0 on
every slice. Decline at 0.6 is 100% except registration 97.5% and
legacy_clean 55.0%.

| Slice | Exact | Totals-DP exact | Per-point | Mean corrections |
|---|---|---|---|---|
| mild | 10.0% | 42.5% | 84.6% | 4.30 |
| clean | 0.0% | 15.0% | 72.5% | 7.47 |
| tilt | 5.0% | 5.0% | 70.8% | 8.07 |
| dim | 5.0% | 17.5% | 75.0% | 6.67 |
| overlap | 0.0% | 0.0% | 65.5% | 9.07 |
| hand | 2.5% | 10.0% | 74.3% | 7.12 |
| overlay | 0.0% | 10.0% | 75.1% | 6.95 |
| corner | 5.0% | 15.0% | 68.5% | 8.65 |
| realism | 0.0% | 5.0% | 68.4% | 8.88 |
| heldout | 0.0% | 2.5% | 68.2% | 8.78 |
| real_theme | 2.5% | 22.5% | 71.7% | 7.97 |
| hard_theme | 0.0% | 40.0% | 85.3% | 4.22 |
| registration | 2.5% | 5.0% | 70.3% | 8.32 |
| legacy_clean | 75.0% | 90.0% | 99.4% | 0.33 |

## Verdict

Improvement is partially verified, not clean. Exact-board count rose
in both corner modes on 93 frames (auto 7 to 9, manual 3 to 7),
manual per-point and corrections improved, targeted color pairs and
bar-adjacent columns improved, and new-source auto per-point rose
65.7 to 66.7% with corrections 8.62 to 8.31. Against that, auto
per-point on 93 slipped 76.3 to 75.6%, auto corrections were flat,
empty accuracy fell about 4 points, Ow_-WNcpLKo regressed sharply
under auto corners, and phase B training regressed, so phase A was
selected on the development set. Decline stays 100% and
confident-wrong stays 0 everywhere. The target bar is not met: best
exact is 9/93, per-point 75.6% auto, corrections 6.11, versus targets
of 75 to 90% exact, 98% per-point, at most 1.0 corrections.
Mandatory review remains essential.

Next levers suggested by this run: rebalance empty versus occupied
loss to recover empty accuracy without losing occupied gains,
investigate the Ow_-WNcpLKo auto-corner regression before trusting
the wider strip there, a dedicated bar treatment, and more diverse
labeled sources. Do not tune on newsources13.

## Files

- diagnosis-v5.md, diagnosis-v5.json, diagnose_v5.py
- diagnosis-v5-vs-v6.md, diagnosis-v5-vs-v6.json, diagnose_compare.py
- RESULTS-v6.md, metrics-v6.json, metrics-orig77-selection.json,
  metrics-phaseA-orig77.json, eval_v6.py
- per-frame-v6-auto-93.jsonl, per-frame-v6-manual-93.jsonl,
  per-frame-v5-auto-93.jsonl, per-frame-v5-manual-93.jsonl, each with
  label-space probs_label
- model_v6.npz (phase A, final), sim-prototype-v6/model_v6.npz,
  sim-prototype-v6/model_v6_phaseA.npz,
  sim-prototype-v6/model_v6_phaseB.npz
- sim-prototype-v6/prototype_v6.py, inference_v6.py, train_v6.py,
  apply_v6_edits.py, train-v6.log, train-v6-info.json
