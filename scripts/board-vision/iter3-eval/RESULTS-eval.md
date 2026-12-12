# Iteration 3 child B: real-frame eval harness, totals DP, calibration, corners

Standalone work in `iter3-eval/`. No repo clone touched, no training on
real labels, frames local only and never committed. Model under test is
the v2 CNN (`sim-prototype-v2/model_v2.npz` plus `inference.py`).
Labels: 61 labeled held-out frames, 10 sources.

## Corners in the labels file, and how iteration 2 evaluated

Only 34 of the 61 labeled rows carry `board_corners_px`. The other 27
rows were evaluated in iteration 2 with per-source manual corners
hardcoded in `iter2/real_eval.py` (wikimedia keyed by filename). The
new harness copies those fallback corners verbatim and reports which
origin each frame used (34 row, 27 fallback). Warp and sign rule are
identical to iteration 2: field quad warped to rect (24, 20)-(312, 250)
on a 360x270 canvas, tray strips see blank canvas and are not read,
exact means all 24 points and both bar counts correct, decline means
min strip confidence below 0.6, label positive counts as the light set
when `positive_color` is white, red, or green.

Sanity check: the harness reproduces the iteration 2 v2 numbers
exactly. Exact 0/61, per-point 60.2 percent, mean corrections 10.25,
decline 100 percent, confident-wrong 0, and per-source per-point
matches the checkpoint for all 10 sources.

## 1. Reusable harness: eval_real.py

`eval_real.py` takes `--inference` (module path), `--model` (weights
path), `--labels`, `--decode raw|dp|dp28`, `--decline-threshold`,
`--out`, and `--per-frame`. The model contract is the v2 interface:
`load_params(path)` then `predict_probs(rectified_270x360, params)`
returning (28, 17) probabilities, so a v3 model with the same interface
drops in unchanged. It reports exact, per-point, per-strip (26),
mean corrections, mean absolute count error, decline rate, exact among
accepted, and confident-wrong, overall and per source.
Confident-wrong uses the iteration 2 real-eval definition (mean strip
confidence at least 0.90 and min at least 0.75 over the 26 strips, and
the board is wrong); a stricter variant that also requires predicted
points+bar totals of exactly 15/15 is reported alongside. Both are 0
for every decoding here. Defaults reproduce the v2 run:

```bash
cd ~/workspace/board-vision-sim-loop/iter3-eval
python3 eval_real.py --decode raw --out metrics-v2-raw.json --per-frame per-frame-v2-raw.jsonl
python3 eval_real.py --decode dp  --out metrics-v2-dp.json  --per-frame per-frame-v2-dp.jsonl
python3 iter3_analysis.py   # full analysis, about 6 minutes, writes metrics-iter3-eval.json
```

## 2. Totals-constrained DP decoding

`dp` decoding maximizes summed log probability over the 24 points and
2 bar strips subject to each side totaling at most 15, with borne off
as free slack (borne off = 15 minus points minus bar per side) and bar
strips restricted to their own sign. This is the correct totals
decoding for this warp because the tray is outside the warped field.

`dp28` is an ablation that also reads the tray strip probabilities and
forces each side to total exactly 15 across all 28 strips. The tray
strips see blank canvas, their argmax is 0 on all 61 frames, so dp28
effectively forces points+bar to exactly 15/15, which is wrong on the
18 frames with checkers borne off. Do not use dp28 for model
selection. It is included to measure the damage.

| Decoding | Exact | Per-point | Per-strip26 | Mean corrections | Mean abs count err | Decline | Confident-wrong |
|---|---|---|---|---|---|---|---|
| raw argmax | 0/61 | 60.2% | 60.6% | 10.25 | 0.840 | 100% | 0 |
| dp (totals, borne-off slack) | 0/61 | 60.5% | 61.5% | 10.02 | 0.791 | 100% | 0 |
| dp28 ablation (reads blank tray) | 0/61 | 58.8% | 59.1% | 10.62 | 0.934 | 100% | 0 |

Raw argmax totals are wildly illegal (positive side up to 27 checkers
on points+bar). DP fixes legality and buys a small real gain:
per-point +0.3 points, mean corrections -0.23, mean absolute count
error -0.05. Per source, DP helps Ow_-WNcpLKo (41.1 to 42.3 percent),
PPu38oxZNaE (63.3 to 65.8), and 41aNoSehfZw (70.8 to 71.2), is flat on
five sources, and costs 0.5 points on cKO7bBCb7II. Keep DP. It is not
the bottleneck; errors are mostly within-totals sign and count swaps
that totals cannot see. Confidence for DP means probability of the
chosen class, so DP decline is still 100 percent and confident-wrong
is still 0.

## 3. Uncertainty calibration, leave-one-source-out only

Strip confidence is badly overconfident on real frames. Mean strip
confidence 0.768 against 60.6 percent strip accuracy. Reliability
bins over the 26 strips (1586 strips, descriptive):

| Confidence bin | n | Mean confidence | Accuracy |
|---|---|---|---|
| 0.00-0.30 | 69 | 0.249 | 17.4% |
| 0.30-0.50 | 234 | 0.410 | 38.0% |
| 0.50-0.60 | 117 | 0.546 | 39.3% |
| 0.60-0.70 | 107 | 0.650 | 44.9% |
| 0.70-0.80 | 150 | 0.752 | 48.7% |
| 0.80-0.90 | 174 | 0.858 | 64.4% |
| 0.90-0.95 | 176 | 0.928 | 64.2% |
| 0.95-1.00 | 559 | 0.976 | 83.7% |

Every bin is overconfident, worst in the middle (0.70-0.80 confidence
is right 48.7 percent of the time). Confidence still ranks correctness
monotonically, so it is useful for flagging, just not as a probability.

LOSO temperature scaling (temperature fitted on 9 sources, evaluated
on the held-out source, pooled): LOSO-derived temperature mean 1.46,
range 1.41 to 1.55 across folds, so the correction is stable across
sources. Held-out NLL improves 1.525 to 1.396, ECE (10 bins) improves
0.162 to 0.042, mean calibrated confidence 0.640 against 60.6 percent
accuracy. If a single temperature must ship before v3, T around 1.45 is
the LOSO-derived value, but it was derived from these labels and
should be re-derived LOSO for v3 rather than carried over as truth.

Decline threshold sweep (descriptive, full set, not used to pick a
threshold): board min strip confidence maxes out at 0.526 across all
61 frames. At threshold 0.50, 1 board is accepted and it is wrong
(confident-wrong among accepted = 1, exact among accepted 0). At 0.55
and above, decline is 100 percent. There is no threshold that accepts
any correct board, because exact is 0/61.

LOSO decline threshold, predeclared rule (smallest grid threshold with
zero wrong boards among accepted on the 9 training sources):
LOSO-derived threshold 0.53 in 9 of 10 folds and 0.47 in the
PPu38oxZNaE fold. Applied to held-out sources it still accepts 1 wrong
board (pooled decline 98.4 percent, confident-wrong 1, exact among
accepted 0). So even the LOSO-derived decline-everything threshold
does not generalize cleanly, because the highest min-confidence board
sits in the held-out source. Recommendation: keep the decline
threshold at 0.6 or higher for v2-level accuracy. Declining everything
is the correct behavior until exact-board rate is nonzero; lowering
the threshold toward the LOSO-derived 0.53 only buys confident-wrong
boards.

Strip-level flagging for review, LOSO: the F1-optimal flag threshold
is stable at LOSO-derived 0.92 in all 10 folds. Flagging strips below
0.92 confidence flags 57.3 percent of strips, catches 80.2 percent of
wrong strips at 55.1 percent precision, and unflagged strips are
81.7 percent correct (flagged strips 44.9 percent). To reach 90
percent accuracy among unflagged strips LOSO, the threshold goes to
0.99 and flags 95.8 percent of strips, which is useless. Confidence
can prioritize review order; it cannot certify strips at v2 accuracy.

## 4. Corner jitter sensitivity

Independent Gaussian noise per corner coordinate, sigma in original
image pixels, 8 seeds per sigma, raw decoding. Mean scale is 0.349
rectified px per original px, so sigma 10 original is about 3.5 px in
the 360x270 rectified canvas.

| Sigma original px | Sigma rectified px | Per-point | Mean corrections | Decline |
|---|---|---|---|---|
| 0 | 0.0 | 60.2% | 10.25 | 100% |
| 2 | 0.7 | 60.2% | 10.30 | 99.8% |
| 5 | 1.7 | 60.3% | 10.28 | 99.8% |
| 10 | 3.5 | 58.9% | 10.62 | 99.8% |
| 15 | 5.2 | 57.1% | 11.06 | 99.8% |
| 20 | 7.0 | 54.4% | 11.73 | 100% |
| 30 | 10.5 | 50.3% | 12.81 | 100% |
| 40 | 14.0 | 45.8% | 13.92 | 100% |

Flat through sigma 5 original (1.7 rectified), then roughly linear
damage: -1.3 points at sigma 10, -3.1 at 15, -5.8 at 20, -14.4 at 40.
Renderer implication: train with corner jitter covering at least
sigma 5 rectified px, and ideally a mix up to sigma 7 rectified px
(sigma 20 original at broadcast scale), because that is where damage
becomes material and where a mediocre automatic corner detector will
live. Jitter below sigma 2 rectified is free and should be always on.
Note exact occasionally becomes nonzero under jitter (1 exact board in
488 frame-reps at sigma 5 to 15); noise sometimes fixes a board the
manual corners got wrong, which hints manual corners are approximate,
not gold.

## 5. Automatic corner detection prototype

`corner_detect.py`, numpy and PIL only (no OpenCV in this
environment). Edge projection-profile rectangle search: candidate
sides from row and column gradient projection peaks, rectangles with
plausible field geometry scored by edge support along the four sides
plus a bar-center bonus minus an aspect-ratio penalty, then each side
refined at full resolution within plus/minus 20 px. Assumes an
axis-aligned field, true for all 61 manual quads here and false for a
tilted phone photo.

Honesty note: the prototype was developed while measuring against
these same 61 frames. These are development-set numbers, not held-out
generalization.

Results against manual corners: detected a rectangle on 61/61 frames.
Mean corner error 49.2 px, median 30.6 px. Corners within 10 px:
7.4 percent. Within 20 px: 22.1 percent. Within 40 px: 59.0 percent.
Frames with mean corner error within 20 px: 19.7 percent. Per-source
mean corner error ranges from 19 px (PPu38oxZNaE) and 23 px
(41aNoSehfZw) to 81 px (6KkgZf582ro), 122 px (b8Ncyz-tht0), and
132 px (a-NjHUOIo8w). The dominant failure is picking outer tray or
rail edges instead of the field edge, so rectangles run too wide,
consistently per source because broadcast cameras are fixed. Variants
tried and rejected on these frames: interior edge-density bonus
(mean error 64 px, attracted overlay panels), stronger aspect-ratio
penalty (55 to 58 px), narrower or no side refinement (53 to 54 px).

Downstream, surprisingly flat: per-point with auto corners 60.8
percent versus 60.2 percent manual, mean corrections 10.07 versus
10.25, exact 0/61 both, decline 100 percent both, confident-wrong 0
both. Mean absolute count error is worse with auto corners (0.888
versus 0.840), and auto plus DP gives per-point 60.8 percent and mean
corrections 9.79, the best mean-corrections number in this report.
Do not read this as auto corners being good. Corner error of 49 px
mean would be expected to cost several per-point points from the
jitter curve, but auto errors are systematic widening, not independent
noise: including trays shrinks the field in the warp and makes
checkers smaller, possibly closer to the training diameter range, and
manual corners are themselves approximate. The +0.6 point difference
is 9 points out of 1464, well within noise at this accuracy level.
What it does show is that at v2 accuracy, corner precision is not the
binding constraint; renderer realism is. A corner detector this weak
(22 percent of corners within 20 px) will become the constraint once
per-point accuracy climbs, and it needs a held-out source check
before any claim.

## Files

- `eval_real.py`: reusable harness plus totals DP decoding.
- `corner_detect.py`: automatic corner prototype.
- `iter3_analysis.py`: calibration LOSO, decline sweep and LOSO
  thresholds, strip flagging LOSO, corner jitter, auto-corner eval.
- `metrics-iter3-eval.json`: all numbers above, machine readable,
  including per-source tables, LOSO folds, and per-frame auto corners.
- `metrics-v2-raw.json`, `metrics-v2-dp.json`, `metrics-v2-dp28.json`
  and matching `per-frame-v2-*.jsonl`: harness outputs per decoding.
- `RESULTS-eval.md`: this file.

## Recommendations for the next iteration

1. Decode with totals DP (borne-off slack) by default. Never read the
   blank tray strips; if the warp later includes real trays, dp28
   needs tray-strip probabilities that mean something and a class cap
   above 8 for borne off.
2. Keep decline threshold at 0.6 or higher until exact is nonzero.
   The LOSO-derived 0.53 still produced a confident-wrong held-out
   board. Use strip confidence only to order review (LOSO-derived
   flag threshold 0.92), not to certify.
3. If probabilities are shown anywhere, temperature-scale them
   (LOSO-derived T about 1.45 for v2) and re-derive LOSO per model.
4. Renderer corner jitter: always on at sigma up to 2 rectified px,
   mix up to sigma 5 to 7 rectified px.
5. Corner detection needs a different signal to separate field edge
   from tray edge (point-triangle periodicity along the top and
   bottom edges is the obvious candidate) and a held-out source
   evaluation. Current prototype is a measured failure on corner
   precision (mean 49 px, 22 percent within 20 px) that happens not
   to hurt downstream yet because the model is the bottleneck.
