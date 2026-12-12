# Board vision v9 results (iteration 9)

Registration-robust point training matched to the measured
auto-corner error distribution, without the v7 tradeoff. Point
head warm started from v6 phase A, v8 bar head frozen byte-equal
in every candidate. Mandatory human review retained, decline
threshold 0.6 unchanged, temperature 1.12 unchanged, totals DP,
sign by the positive_is_lighter label field. Downloaded frames
are local evaluation data only, never committed. Expanded94 is
partly development-set. Selection used held-out synthetic plus
expanded94 per-source macro and leave-one-source-out macro range
only. Unseen31 and additions18 were not used for training,
tuning, or selection in iteration 9 and are reported once below
for the chosen candidate as honest held-out cells. Additions18
was first evaluated in iteration 8 in aggregate, so it is not
pristine; unseen31 remains the cleanest held-out cell.

## Verdict first

Adopt v9 candidate Be1a50 as the new final model, replacing the
v6 point weights inside v8 while keeping the v8 bar head.
Be1a50 is one epoch of jitter plus Malta/Oslo themes training at
lr 0.0005, weight-interpolated 50 percent toward v6. On
expanded94 auto, exact held at 10/94, per-point rose 75.8 to
77.8 percent, corrections fell 5.93 to 5.45, empty accuracy rose
90.3 to 91.8 percent, occupied accuracy rose 62.0 to 64.5
percent, bar nonzero held at 10/19, decline stayed 100 percent,
confident-wrong stayed 0. That is the v7 tradeoff avoided:
empty and occupied both rose. Ow_-WNcpLKo auto per-point rose
68.8 to 76.7 percent with empty accuracy 63.4 to 76.6 percent
and occupied 74.1 to 76.9 percent, still below the v5 Ow auto
81.6 percent and manual 83.3 percent, so Ow is improved, not
solved. Honest held-out cells confirm the direction: unseen31
auto exact 1/31 to 2/31, per-point 75.0 to 77.6 percent,
corrections 6.29 to 5.68, occupied 62.7 to 66.4 percent;
additions18 auto exact 0/18 both, per-point 69.4 to 72.7
percent, corrections 7.78 to 7.11, occupied 52.8 to 57.1
percent, bar empty false positives 3 to 5 through DP coupling
(bar head itself is frozen). Manual exact fell by one frame on
expanded94 (12/94 to 11/94) and all143 (14/143 to 13/143)
while manual per-point and corrections improved; exact count on
94 frames is noisy at one frame per 1.1 points, and the auto
cell, which is the deployment-relevant corner mode for this
task, held exact while improving every other metric.
model_v9.npz is Be1a50, sha256
2b2dcec8fb2c092ecba3ae0d46116d6c42820a4accf5a31f08f8dfc1df72e867.

## Measured jitter distribution (diagnosis-corners-v9.md)

Auto versus manual/refit corners on expanded94, in rectified
strip coordinates. Rotation and shear are zero on every
non-wikimedia frame; the error is anisotropic scale plus
translation. Typical90 quantiles (90 of 94 frames, excluding
detector failures with displacement over 25 px): translation dx
median 1.65 px, q10 minus 0.37, q90 5.10; translation dy median
minus 0.39 px, q10 minus 9.89, q90 3.91; scale_x median 1.005,
q90 1.040; scale_y median 0.996, q10 0.937, q90 1.030. Strip dx
column means rise 0.79 px at column 0 to 3.47 px at column 11.
Abs strip dx over 8 px on only 3.7 percent of strips, over half
pitch on 0 percent, so horizontal neighbor bleed is minor. The
large term is vertical base inset change (stack and triangle
base moving inward from the field edge): over 5 px on 18.3
percent of strips, over 8 px on 14.4 percent, over 12 px on
6.7 percent; under minus 3 px on 22.8 percent. Top and bottom
inset changes correlate at minus 0.39.

Ow diagnosis: empty-to-occupied does not track dx (42.9 percent
at dx under 2 px, 35.2 percent at dx 8 plus) or neighbor
occupancy (37.7 percent with occupied neighbor, 35.5 percent
without; 27 of 53 errors have no occupied neighbor). It tracks
base inset change over about 5 px: top row 32 of 60 empty
points wrong at inset 5 to 12 px, bottom row 17 of 19 at inset
over 12 px, versus 4 of 66 where inset change is under 5 px.
The auto quad includes rail beyond the field edge, the field
compresses vertically, and the shifted point triangle base or
rail boundary reads as a checker. Worst strips: point 21 top
6 of 11 empty wrong, point 23 top 6 of 10, point 13 top 5 of 5,
point 15 top 5 of 6. Full per-strip table in
diagnosis-corners-v9.json.

## V9 changes

Renderer and training in sim-prototype-v9/prototype_v9.py and
train_v9.py. No real labels used in training.

- Auto jitter variant: the second copy of each rendered board is
  warped as a whole image by an affine sampled source-balanced
  from the measured expanded94 tuples (13 sources, wikimedia
  excluded), with small smoothing noise, 20 percent shrink
  toward identity, token rotation plus/minus 0.6 degrees and
  shear plus/minus 0.005. Whole-image warp moves triangles,
  rails, and stacks together, as a real auto-corner warp does.
- Mild style registration halved (pitch, block offsets, base
  inset, anisotropy, corner, rotation, scale, translation, field
  rect) so total jitter matches the measured distribution
  instead of stacking measured jitter on v6 jitter. Broad
  registration slice cut to 5 percent, below v6 10 percent and
  v7 20 percent. Mix otherwise v6-like: train/mild 45,
  clean/mild 25, tilt/mild 10, dim, hand, overlap 5 each.
- Loss weights v6 unchanged: empty 0.8, occupied 2.2, tall 3.0.
  No v7 empty/occupied rebalance. Bar strips excluded from
  point training; bar head frozen. Tray strips still trained.
- Ablation A jitter-only: v6 theme mix exactly (hard pairs 25
  percent). Ablation B jitter plus themes: v6 mix scaled to 90
  percent plus Malta red-on-red and Oslo pale grey themes at 10
  percent, hard pairs 22.8 percent. Malta positive red
  (luminance about 92 to 112) versus dark grey negative on red
  point triangles; Oslo positive white or cream versus pale
  grey negative (luminance about 170 to 187). Positive is always
  the lighter set, matching positive_is_lighter.
- Candidates: 2600 boards x2 variants per ablation, identical
  seeds, epoch 1 lr 0.0005, epoch 2 lr 0.0003, snapshots at
  alpha 1.0 and alpha 0.5 interpolation toward v6. Render 371s
  for A and 255s for B under parallel load, workers 2, threads
  capped at 2. Total train wall 2200s including synthetic test
  render.

Selection on held-out synthetic (700 boards, id and auto_jitter
variants, held-out classic plus real, hard, Malta/Oslo themes)
plus expanded94 macro and LOSO. Synthetic raw per-point:
v6 point 90.7 percent id and 84.9 percent jitter; Ae1 91.7 and
87.0; Be1 91.6 and 86.8; Be2 92.0 and 87.8; Be1a50 91.5 and
86.3, with occupied and empty both above v6 in both variants
for every candidate. Synthetic numbers are not real accuracy.
Expanded94 selection (development-set): full-alpha epoch 1 and
2 candidates improved per-point, empty, occupied, and Ow most
(Ae1 auto 77.6 percent, Ow 78.8; Be2 auto Ow 80.2) but exact
fell to 4 to 8 of 94 auto, errors spreading across near-exact
boards. Alpha 0.5 snapshots restored exact to 10/94 auto for
Ae1a50 and Be1a50 while keeping most of the gain. Be1a50 had
the best expanded94 auto cell (per-point 77.8, macro 73.9,
LOSO macro range 72.2 to 75.3, corrections 5.45, occupied
64.5) with synthetic tied with Ae1a50, so Be1a50 was chosen.
Ae1a50 was the runner-up, better on manual macro (78.5 versus
77.6) and worse on auto macro and Ow.

## Real frames, v8 versus v9 Be1a50, totals DP, decline 0.6

Exact means all 24 points and both bar counts correct.
Corrections means wrong strips among 26 per frame. Decline is
100 percent and confident-wrong is 0 in every cell. Expanded94
is partly development-set. Unseen31 and additions18 are honest
held-out report cells, not selection.

| Subset | Model | Corners | Exact | Per-point | Corrections | Empty acc | Occupied acc | Bar nonzero | Bar empty FP |
|---|---|---|---|---|---|---|---|---|---|
| expanded94 | v8 | manual | 12/94 | 80.4% | 4.84 | 96.6% | 64.9% | 8/19 | 2 |
| expanded94 | v9 | manual | 11/94 | 80.7% | 4.78 | 96.3% | 65.7% | 8/19 | 2 |
| expanded94 | v8 | auto | 10/94 | 75.8% | 5.93 | 90.3% | 62.0% | 10/19 | 3 |
| expanded94 | v9 | auto | 10/94 | 77.8% | 5.45 | 91.8% | 64.5% | 10/19 | 3 |
| unseen31 | v8 | manual | 2/31 | 75.8% | 6.06 | 91.8% | 60.3% | 2/8 | 2 |
| unseen31 | v9 | manual | 2/31 | 78.1% | 5.52 | 92.3% | 64.3% | 2/8 | 2 |
| unseen31 | v8 | auto | 1/31 | 75.0% | 6.29 | 87.7% | 62.7% | 2/8 | 3 |
| unseen31 | v9 | auto | 2/31 | 77.6% | 5.68 | 89.1% | 66.4% | 2/8 | 3 |
| additions18 | v8 | manual | 0/18 | 54.4% | 11.28 | 79.9% | 32.6% | 1/7 | 0 |
| additions18 | v9 | manual | 0/18 | 56.2% | 10.83 | 81.9% | 34.3% | 1/7 | 0 |
| additions18 | v8 | auto | 0/18 | 69.4% | 7.78 | 88.9% | 52.8% | 2/7 | 3 |
| additions18 | v9 | auto | 0/18 | 72.7% | 7.11 | 91.0% | 57.1% | 2/7 | 5 |
| all143 | v8 | manual | 14/143 | 76.1% | 5.92 | 93.5% | 59.7% | 11/34 | 4 |
| all143 | v9 | manual | 13/143 | 77.0% | 5.70 | 93.7% | 61.3% | 11/34 | 4 |
| all143 | v8 | auto | 11/143 | 74.9% | 6.24 | 89.6% | 60.9% | 14/34 | 9 |
| all143 | v9 | auto | 12/143 | 77.1% | 5.71 | 91.1% | 63.9% | 14/34 | 11 |

Ow_-WNcpLKo per-point: v8 manual 83.7 percent, auto 68.8;
v9 manual 83.3, auto 76.7. Ow empty accuracy auto 63.4 to 76.6
percent, occupied auto 74.1 to 76.9 percent. The remaining Ow
gap to manual is still 6.6 points of per-point.

## Target bar status

Not met. Best cell is v9 expanded94 manual exact 11/94 (11.7
percent), per-point 80.7 percent, corrections 4.78, decline 100
percent, against targets of 75 to 90 percent exact, 98 percent
per-point, at most 1.0 corrections. Unseen exact is 2/31 auto.
Mandatory review remains essential. Registration robustness is
no longer trading against occupied accuracy, and the honest
held-out gain (unseen per-point plus 2.6, additions plus 3.3
auto) is larger than the development-set gain (plus 2.0),
which suggests the matched jitter generalizes. Remaining
levers: alpha or epoch tuning is exact-count noisy and should
not be pushed on expanded94 alone; additions manual corners are
still a convention gap (56.2 percent manual versus 72.7 auto);
bar empty false positives rose through DP coupling on
additions and all143 auto despite the frozen bar head, so bar
probabilities still need calibration work; occupied accuracy
near 64 percent auto remains the dominant error.

## Files

- diagnose_corners.py, diagnosis-corners-v9.json,
  diagnosis-corners-v9.md, diagnose-corners.log
- RESULTS-v9.md, metrics-v9.json, metrics-v9-selection.json,
  metrics-v9-selection-A.json, eval_v9.py, eval-selection.log,
  eval-selection-A.log, eval-v9.log
- per-frame-v9-manual-143.jsonl, per-frame-v9-auto-143.jsonl,
  each with label-space probs_label
- model_v9.npz (Be1a50, adopted; sha256 2b2dcec8...),
  sim-prototype-v9/model_v9.npz (same),
  sim-prototype-v9/model_v9_candidateAe1.npz, Ae1a50, Ae2,
  Ae2a50, Be1, Be1a50, Be2, Be2a50
- sim-prototype-v9/prototype_v9.py, inference_v9.py,
  train_v9.py, train-v9.log, train-v9-info.json
