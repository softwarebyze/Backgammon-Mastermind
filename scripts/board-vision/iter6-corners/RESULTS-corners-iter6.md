# Iteration 6: manual corner refits and quad candidate generation

Worker C, corners. Standalone work in `iter6-corners/`. Labels file
and checkpoint read only, coordinator merges `corners-additions.json`.
Nothing pushed, `~/workspace/bmm` untouched, frames local only and
never committed. Downstream is the v5 model
(`sim-prototype-v5/inference_v5.py`, `model_v5.npz`), totals DP,
decline threshold 0.6. Exact means all 24 points and both bar
counts correct. Mandatory review retained; decline is 100% in
every real-frame row below and confident-wrong is 0 throughout,
so nothing here is close to acceptance.

## Headline numbers, 93 labeled frames, 14 sources

### All 93 (n=93)

| Corners | Exact | Per-point | Mean corrections | Decline | Confident-wrong |
|---|---|---|---|---|---|
| old manual | 3/93 | 71.2% | 7.52 | 100% | 0 |
| refit manual | 6/93 | 78.3% | 5.58 | 100% | 0 |
| auto rect | 7/93 | 76.3% | 6.08 | 100% | 0 |
| quad (Hough plus rect-init) | 5/93 | 73.4% | 6.87 | 100% | 0 |

Development-set flags: auto rect weights were tuned on the
original 77 frames, so auto numbers on all 93 and on the
original 77 are development-set; the 13 new-source frames are
the closest to pristine for those weights. Quad parameters are
fixed for this evaluation, but peak counts and cheap-score
ranking were adjusted once after a 3-frame proposal diagnostic
(corner error against refits, no downstream output), and the
quad score weights are the iter4 defaults, so quad numbers on
the 93 are also development-set. Refit manual corners were
estimated visually and not fit to downstream output, but auto
rectangles were visible in the first overlay pass, so refits
are not fully independent of the auto detector.

## Manual corner refits

Convention, one for all sources: inner playing field rectangle,
TL TR BR BL in original image pixels, edges at the base of the
outer points and roughly tangent to outer and top or bottom
checkers, excluding rail, tray, and overlay panels. This is the
quad `eval_real` warps onto field rect (24, 20) to (312, 250).

Method: one representative labeled frame per source and
resolution directory (20 groups, plus 2 individual Wikimedia
photos) was viewed with old manual or fallback and auto
rectangles overlaid, coordinates were read off the playing
surface, then a verification overlay with the refit rectangle,
the 12 canonical point-center ticks, and the bar center line
was checked for tick alignment. Broadcast cameras are fixed
within a source and resolution, so one rectangle applies to
every labeled row in the group. Estimated accuracy about 5 to
15 original px per edge, worse where an edge is cropped or
occluded (confidence per row in `corners-additions.json`).

All 93 rows get a refit rectangle, including the 29 rows with no row corners. Mean corner shift against the old resolved
corners (row corners or iter2 fallback), by source:

| Source | n | Rows without row corners | Mean shift px |
|---|---|---|---|
| 41aNoSehfZw | 14 | 0 | 7.9 |
| 5iOq4qCi-mM | 5 | 0 | 3.6 |
| 6KkgZf582ro | 11 | 7 | 22.6 |
| 7KmvYPa0kus | 4 | 0 | 90.1 |
| DZvi938AG-k | 1 | 0 | 3.2 |
| Ow_-WNcpLKo | 12 | 0 | 5.2 |
| PPu38oxZNaE | 7 | 4 | 13.5 |
| a-NjHUOIo8w | 7 | 2 | 62.8 |
| b8Ncyz-tht0 | 2 | 0 | 40.0 |
| cKO7bBCb7II | 13 | 8 | 45.5 |
| d6rmNTK5zH8 | 2 | 0 | 43.4 |
| rACn3XKLOMM | 9 | 6 | 46.3 |
| spW1KHxS2lU | 4 | 0 | 96.5 |
| wikimedia-commons | 2 | 2 | 13.7 |

The four flagged sources move a lot, as expected: the old
rectangles included a tray on the left and cut the point 1 and
24 column on the right. Two new sources move even more:
spW1KHxS2lU and 7KmvYPa0kus row corners were shifted roughly
90 px left of the field, which is part of why new-source
manual numbers were poor in iter5. Ow_-WNcpLKo, DZvi938AG-k,
5iOq4qCi-mM, and 41aNoSehfZw old corners were already close to
the inner field and barely move.

Corner error against the refit reference (mean per-corner px,
all 93; the refit is itself an estimate, so this measures
agreement with the inner-field convention, not ground truth):

| Corners | Mean px | Median px | Within 20 px |
|---|---|---|---|
| old manual | 31.5 | 15.1 | 58.1% |
| refit manual | 0.0 | 0.0 | 100.0% |
| auto rect | 21.3 | 15.4 | 57.0% |
| quad (Hough plus rect-init) | 44.2 | 18.6 | 52.7% |

## Subsets

### Original 77 (development-set for auto and quad) (n=77)

| Corners | Exact | Per-point | Mean corrections | Decline | Confident-wrong |
|---|---|---|---|---|---|
| old manual | 3/77 | 73.0% | 7.06 | 100% | 0 |
| refit manual | 6/77 | 79.3% | 5.34 | 100% | 0 |
| auto rect | 7/77 | 78.0% | 5.66 | 100% | 0 |
| quad (Hough plus rect-init) | 5/77 | 74.7% | 6.56 | 100% | 0 |

### New sources 13 (7KmvYPa0kus, spW1KHxS2lU, 5iOq4qCi-mM) (n=13)

| Corners | Exact | Per-point | Mean corrections | Decline | Confident-wrong |
|---|---|---|---|---|---|
| old manual | 0/13 | 59.6% | 10.38 | 100% | 0 |
| refit manual | 0/13 | 72.8% | 7.00 | 100% | 0 |
| auto rect | 0/13 | 65.7% | 8.62 | 100% | 0 |
| quad (Hough plus rect-init) | 0/13 | 65.4% | 8.69 | 100% | 0 |

### Flagged sources (a-NjHUOIo8w, rACn3XKLOMM, b8Ncyz-tht0, d6rmNTK5zH8) (n=20)

| Corners | Exact | Per-point | Mean corrections | Decline | Confident-wrong |
|---|---|---|---|---|---|
| old manual | 0/20 | 53.8% | 12.20 | 100% | 0 |
| refit manual | 1/20 | 73.3% | 6.75 | 100% | 0 |
| auto rect | 2/20 | 74.0% | 6.65 | 100% | 0 |
| quad (Hough plus rect-init) | 2/20 | 73.3% | 6.90 | 100% | 0 |

### Rows without row corners in the labels file (n=29)

| Corners | Exact | Per-point | Mean corrections | Decline | Confident-wrong |
|---|---|---|---|---|---|
| old manual | 0/29 | 72.7% | 7.03 | 100% | 0 |
| refit manual | 2/29 | 74.0% | 6.72 | 100% | 0 |
| auto rect | 2/29 | 74.4% | 6.52 | 100% | 0 |
| quad (Hough plus rect-init) | 2/29 | 76.9% | 6.00 | 100% | 0 |

## Per-source downstream, v5, totals DP, decline 0.6

Per-point percent, with exact count. Small-n sources should
not drive decisions.

| Source | n | Old manual | Refit manual | Auto rect | Quad |
|---|---|---|---|---|---|
| 41aNoSehfZw | 14 | 91.7% (2) | 94.0% (3) | 89.6% (2) | 69.6% (1) |
| 5iOq4qCi-mM | 5 | 88.3% (0) | 88.3% (0) | 79.2% (0) | 75.0% (0) |
| 6KkgZf582ro | 11 | 56.8% (0) | 53.4% (0) | 54.5% (0) | 58.3% (0) |
| 7KmvYPa0kus | 4 | 50.0% (0) | 56.2% (0) | 53.1% (0) | 52.1% (0) |
| DZvi938AG-k | 1 | 50.0% (0) | 50.0% (0) | 45.8% (0) | 54.2% (0) |
| Ow_-WNcpLKo | 12 | 87.5% (1) | 85.1% (1) | 81.6% (1) | 77.8% (0) |
| PPu38oxZNaE | 7 | 76.8% (0) | 77.4% (0) | 75.0% (0) | 78.6% (0) |
| a-NjHUOIo8w | 7 | 40.5% (0) | 57.7% (0) | 58.3% (0) | 57.7% (0) |
| b8Ncyz-tht0 | 2 | 66.7% (0) | 95.8% (0) | 93.8% (1) | 93.8% (1) |
| cKO7bBCb7II | 13 | 82.4% (0) | 92.6% (1) | 94.2% (2) | 94.2% (2) |
| d6rmNTK5zH8 | 2 | 35.4% (0) | 70.8% (0) | 64.6% (0) | 64.6% (0) |
| rACn3XKLOMM | 9 | 65.3% (0) | 81.0% (1) | 83.8% (1) | 82.9% (1) |
| spW1KHxS2lU | 4 | 33.3% (0) | 69.8% (0) | 61.5% (0) | 66.7% (0) |
| wikimedia-commons | 2 | 77.1% (0) | 72.9% (0) | 64.6% (0) | 64.6% (0) |

## Quad candidate generation

`quad_candidates.py` proposes quads independently of the
rectangle detector, which was the iter5 blocker:

1. Gradient edge pixels on the 720 px working image, strongest
   20000 above a fixed floor.
2. Hough accumulator over line normal angle and rho, two
   families: near-horizontal lines (normal 65 to 115 degrees)
   for top and bottom edges, near-vertical lines (normal -25
   to 25 degrees) for left and right edges. 28 peaks per
   family with non-maximum suppression.
3. Top, bottom, left, right line combinations whose
   intersections form a plausible field quad under fixed
   geometry gates. Half the 140 kept candidates rank by raw
   line support, half by support per unit perimeter; each
   ranking alone dropped the true quad on one of three
   diagnostic frames.
4. Rerank with the iter5 quad score (template, bar, symmetry,
   base rows, side edge and contrast), geometry prior weights
   at one quarter of iter4 defaults, fixed a priori because
   foreshortening violates broadcast framing priors.
5. Refine the best 3 diverse Hough seeds and the
   rectangle-initialized quad by coordinate-descent pattern
   search; highest final score wins, so the candidate set is
   a superset of iter5 rect-init refinement.

On the 93 real frames the winning candidate came from Hough proposals on 30 frames and from rect-init on 63 frames.

### Synthetic tilt, one frame per source, 14 sources

Iter5 mild and strong perspective warps applied to real
frames, refit corners transformed by the same homography
as the ceiling. This measures tilt recovery under
interpolation and background fill, not phone-photo
accuracy. `quad Hough only` is the best-scoring refined
Hough candidate without the rect-init fallback; `oracle`
is the refined Hough candidate closest to the true quad,
which separates proposal failure from scoring failure.

#### tilt_mild

| Corners | Corner mean px | Corner median px | Exact | Per-point | Mean corrections | Decline | Confident-wrong |
|---|---|---|---|---|---|---|---|
| refit transformed (ceiling) | n/a | n/a | 0/14 | 75.0% | 6.43 | 100% | 0 |
| auto rect | 82.8 | 39.1 | 0/14 | 51.5% | 12.07 | 100% | 0 |
| quad (Hough plus rect-init) | 74.9 | 26.2 | 1/14 | 59.8% | 10.14 | 100% | 0 |
| quad Hough only, best score | 99.8 | 80.7 | 1/14 | 53.6% | 11.86 | 100% | 0 |
| quad Hough oracle, best error | 94.9 | 80.7 | 1/14 | 57.1% | 11.00 | 100% | 0 |

#### tilt_strong

| Corners | Corner mean px | Corner median px | Exact | Per-point | Mean corrections | Decline | Confident-wrong |
|---|---|---|---|---|---|---|---|
| refit transformed (ceiling) | n/a | n/a | 0/14 | 75.6% | 6.29 | 100% | 0 |
| auto rect | 100.3 | 56.6 | 0/14 | 46.4% | 13.50 | 100% | 0 |
| quad (Hough plus rect-init) | 79.5 | 38.5 | 0/14 | 53.6% | 11.50 | 100% | 0 |
| quad Hough only, best score | 91.0 | 57.8 | 0/14 | 51.2% | 12.29 | 100% | 0 |
| quad Hough oracle, best error | 81.3 | 57.8 | 0/14 | 54.5% | 11.57 | 100% | 0 |

Per-frame tilt corner errors are in
`metrics-corners-iter6.json` under
`synthetic_tilt_per_frame`.

Reading the quad results: on untilted broadcast frames quad
is worse than auto rect downstream and in corner agreement
with refits, driven by sources where a Hough candidate wins
the score but is wrong (41aNoSehfZw per-point drops from
89.6% auto to 69.6% quad). Under synthetic tilt the combined
quad beats auto rect by 8.3 per-point points mild and 7.1
strong, with median corner error roughly halved, but it is
still far from the refit ceiling (75.0% and 75.6%). Hough
only is worse than the combined set, and the oracle among
refined Hough candidates is only slightly better than the
best-scoring Hough candidate, so on tilted frames the main
limit is that none of the refined Hough candidates is close
to the true quad, with scoring failure second. Rect-init
refinement is carrying much of the tilt gain, which means
candidate generation is improved but not solved.

Reading the refit results: refit manual beats auto rect on
all 93 per-point (78.3% vs 76.3%, exact 6 vs 7) and clearly
on new sources (72.8% vs 65.7%). Much of the iter5 gap
between manual and auto corners was bad manual corners, not
auto corner quality. Per source, refits still lose to old
corners on 6KkgZf582ro, Ow_-WNcpLKo, and wikimedia-commons,
and a-NjHUOIo8w stays low under every corner set (about
58%), which points at model or board appearance, not
registration, for that source.

## Blockers and honest limits

- Scoring, not only proposals. On Ow_-WNcpLKo the refit quad
  scores far below a vertically stretched rectangle that
  includes the rail and table below the board (diagnostic:
  refit score 37 vs best wrong seed 50, weakened priors), so
  reranking can reject a correct proposal. The template is
  tied to width and the base-row terms do not punish vertical
  stretch enough. Fixing this needs a score term that anchors
  top and bottom edges to the point bases, validated
  leave-one-source-out, not more proposals.
- Side edges are weak Hough lines on several sources: the
  field side often borders a dark tray with little contrast,
  while overlay panel edges are long and strong. Proposal
  recall for the true quad is therefore uneven by source.
- No real tilted labeled frames exist. Synthetic tilt keeps
  broadcast lighting, overlays, and checker appearance, and
  adds interpolation blur and flat fill. Labeling 20 to 30
  real tilted or phone photos is still the measurement that
  matters.
- Runtime is seconds per frame in this environment under
  shared CPU (see `seconds` in the quad caches), dominated by
  Hough accumulation, 140 quad-score reranks, and 4 pattern-
  search refinements. Fine for offline evaluation, not yet
  for on-device use.
- Refit rectangles assume a fixed camera per source and
  resolution. Any frame where the broadcast crop moved would
  need its own corners; none was spotted in the representative
  overlays, but only representatives were viewed.

## Recommendations

1. Coordinator: merge `corners-additions.json` into the labels
   file so all 93 rows carry inner-field corners in one
   convention, and quote manual-corner metrics from refits
   from here on. Keep old corners in the additions file for
   provenance.
2. Do not replace auto rect with quad on untilted broadcast
   frames unless the all-93 and new-source rows above show a
   clear gain; quad is for tilted input, and its score still
   prefers stretched rectangles on some sources.
3. Next corner work: a top and bottom anchoring term in the
   quad score, checked leave-one-source-out, plus real tilted
   labeled photos. More Hough peaks alone will not fix a
   scoring function that ranks the true quad below a wrong one.

## Files

- `corners-additions.json`: 93 rows, old row corners, old
  resolved corners with origin, new refit corners, confidence,
  method, shift px. Coordinator merges.
- `refit_corners.py`: refit rectangles and convention notes.
- `quad_candidates.py`: Hough proposal, rerank, refinement.
- `corner_detect_v5.py`, `quad_detect.py`: copied from
  iter5-corners (quad_detect pattern-search rounds reduced
  from 3 to 2; quad_candidates uses its own faster refine).
- `eval_iter6.py`: full evaluation, resumable quad caches.
- `metrics-corners-iter6.json`, `per-frame-corners-iter6.jsonl`:
  subset, per-source, corner-error, and tilt metrics.
- `quad-corners-93.json`, `quad-corners-tilt.json`: detected
  quad corners with candidate origins and scores.
- `make_report.py`: regenerates this report from metrics.
