# Iteration 4: tray-aware automatic corner detection

Standalone work in `iter4-corners/`. No repo clone touched, no training
on real labels, frames local only and never committed. Detector:
`corner_detect_v4.py` (numpy + PIL only, no OpenCV in this environment).
Evaluation: `eval_corners.py` (corner error vs manual corners) and
`eval_downstream.py` (v3 inference, iter3 warp and decoding).
Labels: 73 labeled frames, 11 sources, manual corners from
`board_corners_px` where present and the iter3 per-source fallback
otherwise, exactly as the iter3 harness resolves them.

Honesty note: score weights and template geometry were chosen while
measuring on these same 73 frames. These are development-set numbers,
not held-out generalization. Manual corners are approximate round
numbers and are inconsistent across sources about tray and rail
inclusion (see Failure modes), which bounds the corner error any
consistent inner-field detector can reach against them.

## Method

1. Candidate rectangles from long-edge projection peaks, the same
   family as iter3, but keeping the top 200 diverse candidates by
   edge score instead of only the best. Outer tray edges, inner
   field edges, and overlay panel edges all appear as candidates.
2. Each candidate is reranked with a board-grid score iter3 lacked:
   a point-triangle template (12 columns, alternating colors, top
   and bottom mirrored, bar column blank) correlated with the
   candidate patch in RGB. Score terms are template R2 and capped
   explained standard deviation. A rectangle that includes a tray
   on one side, or an overlay panel, misaligns the triangle
   periodicity and scores far lower than the inner field rectangle,
   even when its sides are stronger long edges. That was the iter3
   failure: outer tray and rail edges are the strongest lines in
   the frame, so pure edge support picks them.
3. Combined score adds side edge support, bar-center vertical edge
   support, bar strip contrast and uniformity, left-right symmetry,
   class-residual closeness, a base-row alternating pattern term
   (column centers just inside the top and bottom edges, penalized
   just outside), inside-versus-outside side contrast, and weak
   geometry priors (aspect, height fraction, width fraction). Bar
   and symmetry terms reject periodic template locks shifted by
   several columns onto overlay panels, which template correlation
   alone accepts. Edge and geometry terms counter the template
   tendency to shrink onto a uniform subregion.
4. The top 10 diverse candidates are refined by pattern search over
   the four sides (steps 24 down to 2 px at 720 px working width,
   plus joint shift and scale moves) on the same combined score.

Two template geometry choices mattered more than any weight:

- Column spacing fraction 0.078, first center 0.041, right half
  starting 0.569. An earlier template with 0.0725 spacing
  systematically stretched the rectangle by about one column on
  each side to match real point spacing, because template
  correlation is sign invariant and a one-column shift flips both
  point colors. Mean corner error was 63.0 px with that template,
  worse than the iter3 baseline on the same 73 frames.
- Triangle length tied to rectangle width (0.42 of width), not to
  height. A height-tied tip fraction let the rectangle shrink
  vertically onto the triangle midsections.

## Corner metrics vs manual corners, 73 frames

| Detector | Mean px | Median px | Within 10 px | Within 20 px | Within 40 px | Frames mean err within 20 px |
|---|---|---|---|---|---|---|
| iter3 edge search | 59.1 | 35.7 | 6.2% | 19.5% | 52.4% | 16.4% |
| iter4 tray-aware grid | 40.6 | 31.8 | 2.4% | 26.7% | 62.3% | 13.7% |

Against the stated iter3 baseline on 61 frames (mean 49.2 px,
within 20 px 22.1%), iter4 on the larger 73-frame set is mean
40.6 px and within 20 px 26.7%. On the identical 73 frames the
improvement is 59.1 to 40.6 px mean and 19.5% to 26.7% within
20 px. Detected a rectangle on 73/73 frames, same as iter3.

Within 10 px got worse (6.2% to 2.4%). That is systematic, not
noise: iter4 finds a consistent inner-field grid rectangle, while
manual corners sit on rail or tray edges 20 to 90 px outside the
field on many sources, so iter4 sides land a consistent offset
from manual sides instead of occasionally landing on the same
rail edge iter3 picked. Two calibration variants that chase the
manual convention were measured and rejected:

- Expanding the rectangle by 2% of width on each side and
  shrinking height by 1% each side: corner mean 40.6 to about
  37.9 px and within 10 px up to about 15% on the pre-final
  detector, but downstream per-point fell from 68.5% to 63.5%.
- Snapping each side to the strongest edge line within plus/minus
  14 working px: corner mean 40.4 to 38.6 px, within 10 px 2.4%
  to 9.6%, within 20 px 26.0% to 26.4%, but downstream per-point
  fell from 68.5% to 66.9%.

Both variants move sides onto rail edges, which is what manual
corners often mark, and away from the grid alignment the strip
model needs. The shipped detector keeps the grid optimum. If a
future product surface needs corners that match the manual
convention for display, apply the expansion as a display-only
transform and keep the grid rectangle for warping.

## Downstream metrics, v3 inference, 73 frames

Warp and decoding are the iter3 harness unchanged: field quad to
(24, 20)-(312, 250) on a 360x270 canvas, exact means all 24 points
and both bar counts correct, decline means min strip confidence
below 0.6. Model is `sim-prototype-v3/model_v3.npz` via
`inference_v3.py`.

| Corners | Decode | Exact | Per-point | Per-strip26 | Mean corrections | Mean abs count err | Decline | Confident-wrong |
|---|---|---|---|---|---|---|---|---|
| manual | raw | 0/73 | 61.4% | 62.0% | 9.89 | 0.873 | 100% | 0 |
| iter3 auto | raw | 0/73 | 63.0% | 64.0% | 9.36 | 0.870 | 100% | 0 |
| iter4 auto | raw | 1/73 | 68.0% | 69.3% | 7.97 | 0.656 | 100% | 0 |
| manual | dp | 0/73 | 61.8% | 63.1% | 9.60 | 0.812 | 100% | 0 |
| iter3 auto | dp | 0/73 | 63.1% | 65.0% | 9.10 | 0.831 | 100% | 0 |
| iter4 auto | dp | 1/73 | 68.6% | 70.1% | 7.78 | 0.626 | 100% | 0 |

Auto corners now beat manual corners downstream by 6.8 per-point
points with DP decoding, and produce the first exact board on
this set. That is evidence the manual corners are a poor warp
(tray-inclusive on several sources) and the grid rectangle is
closer to the geometry the strip model was trained on. It is not
evidence the corner problem is solved: exact is still 1/73 and
decline is still 100%, so mandatory review stays.

A further width shrink of 1% per side plus height shrink of 2%
per side raised downstream to 69.2% dp on a pre-final detector
but pushed corner mean to about 46.6 px. Rejected for the same reason as expansion:
it trades the measured corner objective for model-specific
calibration. A principled version of that calibration, an affine
map from template centers to canonical strip centers, gave
68.7% per-point at 52.3 px corner mean. Also rejected as shipped
behavior, recorded here because a future warp that maps grid
centers directly to strip centers, instead of warping rectangle
corners, is the right place for it.

## Per-source corner and downstream results

Corner mean error in px vs manual, iter4 vs iter3 on the same
frames. Downstream per-point is DP decoding, manual vs iter4 auto.

| Source | n | iter4 mean | iter3 mean | iter4 within 20 px | Mean side error L/T/R/B px | Downstream manual | Downstream auto |
|---|---|---|---|---|---|---|---|
| 41aNoSehfZw | 13 | 32.7 | 22.5 | 25.0% | +13/+9/-26/-11 | 70.8% | 72.8% |
| 6KkgZf582ro | 11 | 26.0 | 86.6 | 63.6% | +30/-8/-6/+12 | 58.3% | 62.1% |
| DZvi938AG-k | 1 | 60.1 | 479.6 | 50.0% | -2/-9/-4/+111 | 45.8% | 45.8% |
| Ow_-WNcpLKo | 10 | 35.1 | 33.0 | 22.5% | +7/-13/-31/+11 | 62.9% | 46.7% |
| PPu38oxZNaE | 5 | 31.5 | 19.3 | 20.0% | +9/+36/-27/0 | 65.0% | 63.3% |
| a-NjHUOIo8w | 6 | 64.4 | 134.0 | 8.3% | +89/+15/+35/-12 | 52.1% | 72.2% |
| b8Ncyz-tht0 | 2 | 46.0 | 121.9 | 0.0% | -13/+4/+55/+31 | 60.4% | 77.1% |
| cKO7bBCb7II | 12 | 47.2 | 43.2 | 22.9% | +27/-14/-59/-1 | 64.2% | 82.6% |
| d6rmNTK5zH8 | 2 | 41.7 | 35.7 | 0.0% | +47/-10/+33/-9 | 43.8% | 70.8% |
| rACn3XKLOMM | 9 | 52.1 | 43.2 | 16.7% | +30/+24/+19/-18 | 56.9% | 76.4% |
| wikimedia-commons | 2 | 44.8 | 70.1 | 37.5% | +18/-2/-51/-3 | 70.8% | 68.8% |

## Remaining failure modes by source

- Manual convention mismatch, not detector error: a-NjHUOIo8w
  manual left edge includes the left tray (auto left is +89 px,
  at the field edge) and downstream jumps 52.1% to 72.2% with
  auto corners. cKO7bBCb7II manual includes both outer rails
  (auto +27/-59 px) and downstream jumps 64.2% to 82.6%.
  b8Ncyz-tht0 and d6rmNTK5zH8 are similar tray-inclusive manual
  corners with large downstream gains. Corner error on these
  sources will not go below roughly 40 px without deliberately
  reproducing each annotator tray choice.
- Shifted grid lock: rACn3XKLOMM 1080p frames lock about 100 px
  right of manual (auto left 536 vs manual 430, right 1552 vs
  1450), including the right tray as the last columns. Downstream
  still improves (56.9% to 76.4%) because the 720p frames and the
  shifted grid both align strips better than manual, but the
  1080p rectangle is not the field rectangle. 41aNoSehfZw has one
  frame at 84 px mean error with left edge 136 px inside.
- Top and bottom anchoring is the weakest axis. PPu38oxZNaE top
  is +36 px (checker row edge beats the field top edge),
  DZvi938AG-k bottom is +111 px (overlay bar below the board),
  Ow_-WNcpLKo bottom varies frame to frame (885 to 976 against
  manual 900) and its downstream per-point drops to 46.7% despite
  a 35.1 px corner mean, the worst downstream regression. The
  base-row pattern term helped Ow and DZ top anchoring in
  isolation but hurt overall mean when weighted strongly, so it
  ships at half weight.
- Sources where iter3 corner mean was already low (41aNoSehfZw
  22.5, PPu38oxZNaE 19.3, Ow_-WNcpLKo 33.0) got slightly worse
  corner mean under iter4 while mostly improving downstream.
  Those manual corners happen to sit on the rail edges iter3
  picks.
- Axis-aligned assumption unchanged from iter3: all 73 manual
  quads are axis-aligned broadcast frames. A tilted phone photo
  will break this detector. No perspective quad fitting yet.
- Runtime is about 1 to 2 seconds of CPU per frame at 720 px
  working width in this environment. Candidate scoring and
  pattern-search refinement dominate.

## Files

- `corner_detect_v4.py`: tray-aware detector, `detect_corners(path)`
  returns TL TR BR BL corners in original image px plus score.
- `eval_corners.py`: corner error vs manual, overall and per
  source, for any detector module with `detect_corners`.
- `eval_downstream.py`: v3 downstream raw and DP metrics, manual
  vs auto corners from a metrics-corners json.
- `metrics-corners-v4.json`, `metrics-downstream-v4.json`: iter4
  numbers above, including per-frame auto corners.
- `metrics-corners-iter3-73.json`,
  `metrics-downstream-iter3-73.json`: iter3 baseline recomputed
  on the same 73 frames for a fair comparison.

## Recommendations for the next iteration

1. Keep the grid rectangle for warping. Do not snap or expand it
   toward manual rail edges; both were measured downstream losses.
2. Replace corner warping with center warping when integrating:
   map detected point-column centers and bar center to canonical
   strip centers with a perspective transform fit to those
   landmarks. The affine center calibration measured here
   (68.7% per-point) is a lower bound for that change.
3. Fix top and bottom anchoring with a checker-stack term:
   checker centers sit at fixed offsets from the base edges, so
   stack periodicity in the vertical direction should anchor
   T and B the way triangle periodicity anchors L and R.
   Ow_-WNcpLKo is the test case.
4. Get a held-out source check before quoting these numbers.
   Weights were tuned on these 73 frames, and per-source behavior
   varies enough that a new broadcast layout could still lock
   onto an overlay panel.
5. Re-annotate manual corners to one convention, inner field
   edges, if corner error is to remain a selection metric.
   Current labels mix field, rail, and tray edges by source.
