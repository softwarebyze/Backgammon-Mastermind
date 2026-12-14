# Board vision v5 results (iteration 5, worker A)

Geometry fix plus registration-robust retrain, warm-started
from v4. Mandatory human review retained; decline threshold
0.6 unchanged. Downloaded frames are local evaluation data
only, never committed. No synthetic number below is a
real-accuracy claim, and no real number is a synthetic one.

## Geometry change

Field rect from the real-frame warp is unchanged:
x 24..312, y 20..250, center x 168. Strip centers changed
consistently in renderer, inference extraction, and eval:

- Old (v1 to v4): left `35 + 22*i` (35..145), right
  `197 + 22*i` (197..307), bar 174. Left margin 11 px,
  right margin 5 px, block midpoint 171, bar 6 px right of
  field center.
- New (v5): left `38 + 22*i` (38..148), right `188 + 22*i`
  (188..298), bar 168. Both outer margins 14 px, bar 20 px
  from each adjacent point center, bar at field center.
- Tray center stays 326 (panel 312..340, outside field).

Why: a symmetric board warped onto the field rect puts its
centers at the v5 coordinates. The old geometry taught the
model stacks up to 9 px right of where real boards put
them, worst at the right edge, matching the iteration 4
diagnosis (occupied predicted empty 401/670 errors, right
half occupied accuracy collapsing toward column 11).

## Training changes

- Systematic per-board registration randomization: pitch
  scale about 0.90..1.04 about field center, tray/rail-
  inclusive corner modes correlating pitch shrink with
  global dx, independent left/right block offsets
  plus/minus 6 px, global dx plus/minus 8 and dy
  plus/minus 6, stack base inset 0..8 px per row, wider
  field inset variation, warp anisotropy sx/sy about
  0.80..1.25 plus keystone asymmetry jitter. A reg_mix
  extraction variant adds the same systematic offsets at
  crop time on top of mirror flip and photometric jitter.
- Real-board themes at 40 percent of training themes: dark
  saturated fields (navy, green, purple, grey, teal),
  points white/cream versus red/black/blue/orange, checker
  color equal to one point color on 19 of 20 real themes,
  small luminance-gap pairs (red/black gap about 57,
  green/orange about 29, mint/gray about 80) with sign by
  luminance ordering.
- Checker diameter mostly 20..26 px; stack spacing mostly
  0.75..1.15 times diameter (separated stacks).
- Bar upweighted: position sampling weight up about 3.6x,
  loss factor x3 for nonzero bar, x1.2 empty bar, x1.5
  occupied points.
- Bounded CPU run: phase A 2800 boards x2 variants, 2 epochs, lr 0.0022; phase B 1100 boards x2 plus replay, 2 epochs, lr 0.0011. Render plus train wall 1031s total script time (phase A render 278s, train 402s; phase B render 50s, train 136s). Reduced from
  the v4 run (8000 + 3200 boards) to fit the time box
  on a shared 4 CPU VM; see caveats.
- Phase C mild-registration fine-tune: 1800 boards x2 variants (id + reg_mild), 2 epochs, lr 0.0012, wall 251s. Broad
  phase A/B registration compounding made synthetic
  slices very hard; phase C is a curriculum step at
  moderate registration error. Choosing between phase
  B and C on these 77 frames is development-set
  selection, flagged as such.

## Real frames, 77 labeled, totals DP, decline 0.6

Labels: snapshot at worker start, sha256 `73bd8a9fc4108b3c...`, 77 labeled rows. A parallel worker is
rechecking labels; these numbers use the snapshot as-is.
Auto corners are the iteration 4 detector, whose weights
were tuned on these frames, so auto-corner rows are
development-set metrics. Temperature and acceptance
thresholds below are also development-set. Exact means
all 24 points and both bar counts correct.

| Model | Corners | Exact | Per-point | Mean corrections | Decline | Confident-wrong | Occupied acc | Occupied-to-empty | Empty acc | Bar acc |
|---|---|---|---|---|---|---|---|---|---|---|
| v4 | manual | 0/77 | 64.6% | 9.01 | 100.0% | 0 | 39.0% | 353/938 | 91.0% | 74.0% |
| v4 | auto | 2/77 | 71.5% | 7.13 | 100.0% | 0 | 50.0% | 243/938 | 93.6% | 85.7% |
| v4 weights, v5 geometry | manual | 0/77 | 71.9% | 7.25 | 100.0% | 0 | 50.3% | 257/938 | 94.1% | 75.3% |
| v4 weights, v5 geometry | auto | 3/77 | 76.6% | 6.03 | 100.0% | 0 | 59.0% | 155/938 | 94.7% | 79.9% |
| v5 phase A | manual | 0/77 | 69.9% | 7.74 | 100.0% | 0 | 49.7% | 269/938 | 90.7% | 74.7% |
| v5 phase A | auto | 4/77 | 77.9% | 5.68 | 100.0% | 0 | 59.7% | 145/938 | 96.6% | 81.8% |
| v5 phase B | manual | 2/77 | 69.9% | 7.73 | 100.0% | 0 | 48.6% | 265/938 | 91.8% | 75.3% |
| v5 phase B | auto | 4/77 | 76.9% | 5.87 | 100.0% | 0 | 57.6% | 155/938 | 96.8% | 83.8% |
| v5 phase C mild | manual | 3/77 | 72.6% | 7.16 | 100.0% | 0 | 53.0% | 240/938 | 92.9% | 70.8% |
| v5 phase C mild | auto | 7/77 | 77.5% | 5.77 | 100.0% | 0 | 59.5% | 132/938 | 96.2% | 81.2% |
| v5 final | manual | 3/77 | 72.6% | 7.16 | 100.0% | 0 | 53.0% | 240/938 | 92.9% | 70.8% |
| v5 final | auto | 7/77 | 77.5% | 5.77 | 100.0% | 0 | 59.5% | 132/938 | 96.2% | 81.2% |

Per-source per-point, v5 final manual corners:

- 41aNoSehfZw (13): v4 74.4% to v5 92.0%, exact 2/13
- 6KkgZf582ro (11): v4 62.5% to v5 56.8%, exact 0/11
- DZvi938AG-k (1): v4 45.8% to v5 50.0%, exact 0/1
- Ow_-WNcpLKo (11): v4 71.6% to v5 87.1%, exact 1/11
- PPu38oxZNaE (6): v4 64.6% to v5 77.1%, exact 0/6
- a-NjHUOIo8w (7): v4 50.6% to v5 40.5%, exact 0/7
- b8Ncyz-tht0 (2): v4 79.2% to v5 66.7%, exact 0/2
- cKO7bBCb7II (13): v4 63.1% to v5 82.4%, exact 0/13
- d6rmNTK5zH8 (2): v4 47.9% to v5 35.4%, exact 0/2
- rACn3XKLOMM (9): v4 57.4% to v5 65.3%, exact 0/9
- wikimedia-commons (2): v4 77.1% to v5 77.1%, exact 0/2

## Temperature refit (LOSO, development-set)

inference_v5.py TEMPERATURE = 1.12. Decline threshold
stays 0.6 and confident-wrong must stay 0 at that
temperature; see the table above.

- manual: LOSO fitted T median 1.12, range 1.04..1.20; pooled LOSO NLL 1.0511, ECE 0.0225. Global fit on all 77 (development-set) T = 1.12, NLL 1.0314, ECE 0.0217. At T = 1.46: NLL 1.0825, ECE 0.1154. At T = 1: NLL 1.0413, ECE 0.0405.
- auto: LOSO fitted T median 1.02, range 0.96..1.06; pooled LOSO NLL 0.8732, ECE 0.0378. Global fit on all 77 (development-set) T = 1.00, NLL 0.8601, ECE 0.0276. At T = 1.46: NLL 0.9496, ECE 0.1571. At T = 1: NLL 0.8601, ECE 0.0276.

## Acceptance precision at high confidence

Accepting only boards whose minimum strip confidence
clears a threshold at or above the 0.6 decline bar.
The bar is not weakened; thresholds only go up.

v5 manual corners (max min-confidence 0.507, median 0.183, max mean confidence 0.869):

| Rule | Accepted | Exact among accepted | Per-point among accepted | Wrong accepted |
|---|---|---|---|---|
| min_conf>=0.6 | 0 | n/a | n/a | 0 |
| min_conf>=0.7 | 0 | n/a | n/a | 0 |
| min_conf>=0.8 | 0 | n/a | n/a | 0 |
| min_conf>=0.85 | 0 | n/a | n/a | 0 |
| min_conf>=0.9 | 0 | n/a | n/a | 0 |
| min_conf>=0.95 | 0 | n/a | n/a | 0 |
| mean_conf>=0.85_and_min>=0.6 | 0 | n/a | n/a | 0 |
| mean_conf>=0.9_and_min>=0.6 | 0 | n/a | n/a | 0 |
| mean_conf>=0.95_and_min>=0.6 | 0 | n/a | n/a | 0 |

v5 auto corners (max min-confidence 0.533, median 0.192, max mean confidence 0.882):

| Rule | Accepted | Exact among accepted | Per-point among accepted | Wrong accepted |
|---|---|---|---|---|
| min_conf>=0.6 | 0 | n/a | n/a | 0 |
| min_conf>=0.7 | 0 | n/a | n/a | 0 |
| min_conf>=0.8 | 0 | n/a | n/a | 0 |
| min_conf>=0.85 | 0 | n/a | n/a | 0 |
| min_conf>=0.9 | 0 | n/a | n/a | 0 |
| min_conf>=0.95 | 0 | n/a | n/a | 0 |
| mean_conf>=0.85_and_min>=0.6 | 0 | n/a | n/a | 0 |
| mean_conf>=0.9_and_min>=0.6 | 0 | n/a | n/a | 0 |
| mean_conf>=0.95_and_min>=0.6 | 0 | n/a | n/a | 0 |

## Synthetic held-out sanity slices (v5 renderer)

Fresh seeds disjoint from training, 60 boards per slice. Synthetic
only; the v5 renderer includes registration
randomization, so slices are harder than v4 slices and
not directly comparable to v4 synthetic numbers. Table
is the final phase C model on the same slice seeds as
phase A/B (metrics-v5.json after_phase_c). Full
phase A/B table in RESULTS-v5-synthetic.md.

| Slice | Exact | Totals-DP exact | Per-point | Mean corrections | Wrong-confident | Decline 0.6 |
|---|---|---|---|---|---|---|
| clean | 6.7% | 20.0% | 79.3% | 5.78 | 0 | 100.0% |
| tilt | 8.3% | 23.3% | 78.5% | 6.02 | 0 | 100.0% |
| dim | 5.0% | 15.0% | 71.2% | 8.08 | 0 | 100.0% |
| overlap | 0.0% | 0.0% | 67.4% | 8.80 | 0 | 100.0% |
| hand | 0.0% | 1.7% | 75.4% | 6.95 | 0 | 100.0% |
| overlay | 3.3% | 11.7% | 72.8% | 7.55 | 0 | 100.0% |
| corner | 5.0% | 5.0% | 65.7% | 9.60 | 0 | 100.0% |
| realism | 6.7% | 20.0% | 72.7% | 7.42 | 0 | 100.0% |
| heldout | 0.0% | 6.7% | 68.1% | 8.65 | 0 | 100.0% |
| real_theme | 0.0% | 8.3% | 69.4% | 8.40 | 0 | 100.0% |
| registration | 0.0% | 8.3% | 69.4% | 8.45 | 0 | 100.0% |
| legacy_clean | 88.3% | 96.7% | 99.9% | 0.12 | 0 | 55.0% |

## Caveats

- 77 frames, 11 sources, correlated within source; label
  recheck in parallel may move these numbers. Snapshot
  labels are the fixed reference here.
- Auto-corner weights, temperature, and acceptance
  thresholds are tuned or selected on these frames:
  development-set metrics, not held-out claims.
- Bounded training run, smaller than v4, on shared CPU;
  the model is likely still undertrained. More boards and
  epochs at the v5 geometry are the obvious next step if
  the direction is right.
- Sign convention still comes from the eval color-name
  rule; small luminance-gap pairs can flip sign there
  regardless of the model.
- Exact-board rate remains far from the target bar unless
  the table above says otherwise; mandatory review and
  the 0.6 decline bar stay in place either way.

## Files

- prototype_v5.py, inference_v5.py, eval_v5.py, train_phase_c.py
- model_v5.npz (phase C), model_v5_phaseA.npz,
  model_v5_phaseB.npz, model_v5_phaseC.npz, phase-c.json
- metrics-v5.json, RESULTS-v5-synthetic.md (synthetic)
- metrics-real-v5.json, per-frame-v5-manual.jsonl,
  per-frame-v5-auto.jsonl, per-frame-v4-manual.jsonl,
  per-frame-v4-auto.jsonl (with label-space probs)
- labels-snapshot-iter5-start.jsonl, auto-corners-77.json

