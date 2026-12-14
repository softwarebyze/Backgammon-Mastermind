# Iteration 7 data and corners: worker B report

Date: 2026-12-12. Read first: hidden_files/LOOP.md, checkpoint.json,
iter6-combined/RESULTS-iter6.md, iter6-corners/RESULTS-corners-iter6.md,
iter6-data/report.md. Canonical labels, manifest, and checkpoint were
read only and not edited. Nothing was pushed, nothing merged,
~/workspace/bmm was not touched. Downloaded frames and overlays are
local only under ~/workspace/board-vision-sim-loop/data/ and
iter7-corners/overlays/, never committed. No em dashes in outputs.
Mandatory Board/Photo review retained. Decline threshold 0.6, totals
DP, exact means all 24 points and both bar counts correct.
Confident-wrong is 0 and decline is 100 percent in every model cell
below.

First-evaluation honesty: the 16 new labeled frames in task 2 are
pristine. They were not used for training, tuning, or selection by
worker B. Labeling was frozen, then one first-evaluation pass with
v6 auto corners was run and is reported separately below. Nobody
should use these sources for training, tuning, or selection this
iteration. The pristine15 corner refit in task 1 uses those frames
for corner measurement only, not model tuning or selection.

## 1. Pristine15 corner refits

Method follows iter6-corners/refit_corners.py: one inner-field
rectangle per source, TL TR BR BL in original pixels, edges at the
base of the outer points and roughly tangent to outer checkers,
excluding rail, tray, and overlay panels. Rectangles were read from
grid overlays and verified with point-center tick and bar-line
overlays in iter7-corners/overlays/. They were not fit to downstream
output. Auto corners were visible in one comparison overlay, the
same caveat as the iter6 refits. Broadcast cameras are fixed within
each source, so one rectangle applies to all labeled rows in it.

Refit rectangles (x0, y0, x1, y1):

- n4vUXc_UE6k Danish, 1920x1080: (365, 190, 1145, 972), high.
  Old estimate (358, 150, 1157, 1012) included top and bottom rail.
- QpmQhMLfMMA Primo, 1920x1080: (690, 115, 1610, 1045), high.
  Old estimate (685, 120, 1595, 995) cut the bottom checker row.
- GmqfY2a1qjU Turkish, 1280x720: (330, 50, 1000, 670), high.
  Old estimate (290, 55, 1055, 670) included both side trays.
  Top checker columns sit offset from triangle centers in this
  stream, noted in the confidence field.
- bPJNa7LZCIc Nordic, 1280x720: (495, 10, 1148, 632), medium, top
  edge near frame top and older soft stream. Old estimate
  (495, 35, 1165, 635) cut the top checker row and included tray.

Mean corner shift old estimate to refit: Danish 41.2 px, Primo
31.3 px, Turkish 47.6 px, Nordic 18.9 px. Mean auto corner distance
to refit: Danish 22.5 px, Primo 6.9 px, Turkish 23.6 px, Nordic
26.5 px. The refit is itself a visual estimate, so these measure
agreement with the inner-field convention, not ground truth.

V6 on pristine15, corner measurement only:

| Corners | Exact | Per-point | Mean corrections |
|---|---|---|---|
| refit manual | 0/15 | 71.7% | 7.40 |
| old estimate | 0/15 | 60.0% | 10.13 |
| auto | 0/15 | 70.8% | 7.53 |

Per source per-point, refit / old / auto: Danish 51.0 / 52.1 / 51.0
(n=4), Primo 86.5 / 80.2 / 86.5 (n=4), Turkish 74.0 / 47.9 / 76.0
(n=4), Nordic 76.4 / 59.7 / 69.4 (n=3). Refit manual now roughly
matches auto overall and beats it clearly on Nordic, which confirms
the iter6 reading that pristine manual numbers were measuring bad
corners. Danish stays at 51 percent under every corner set, so that
source is a model or board appearance failure, not registration.
Output: iter7-corners/corners-additions.json maps each of the 15
frame ids (source_id|frame file) to refit corners with old estimate,
confidence, and method. Metrics in
iter7-corners/metrics-pristine15-refit.json, per-frame files beside
it, script eval_pristine_refit.py, rectangles in refit_pristine.py.

## 2. New diverse pristine sources

Result: 16 new labeled frames from 4 new labeled sources, all
reconciling 15/15, plus 19 quarantined frames. If merged, labeled
set grows from 108 to 124 frames and 18 to 22 labeled sources;
quarantined grows from 104 to 123. Labels were read from the
physical board only. Digital inset and analysis panels were not
used, including the Grand Pasha inset that shows point numbers.
Provenance for every extracted frame is in manifest-additions.jsonl
(46 rows: 11 source rows, 35 frame rows). License unknown for all
sources, local evaluation only. Extraction reused the iter6 method:
yt-dlp 2 second download sections plus ffmpeg frame at plus 1
second, bounded volume, 35 frames obtained across 7 probed sources
with frames, plus 4 sources where extraction failed with a YouTube
bot check and was not retried (California 4dq2ajq9JUU, Miami
SaoNTD0Myk0, Turkish FM upgp9I3p_mc, Belgian Rain OD40aez9i6A; no
frame rows for frames that do not exist). Three section downloads
also failed and were not retried at the same timestamp: xzKW7xLlExE
3600s and VQWSsSpcGhs 3600s bot check, VQWSsSpcGhs 2400s ffmpeg
error.

New labeled sources, checked absent from the existing manifest:

1. Fk3RNL2RxSg, 40th Swedish Open Final, Backgammon News, 1280x720.
   Grey felt field, navy and cream points, red vs grey checkers.
   Red checkers on a neutral field are the requested red diversity.
   5 labeled (3600, 5400, 7200, 9000, 10800s), including an opening
   style position and a race. 1 quarantined title screen.
2. xzKW7xLlExE, Grand Pasha Open 5th Final, Ibrahim Karaca channel,
   1920x1080, Nicosia. Dark blue field, cyan and white points, white
   vs dark blue marbled checkers, baffle box in right tray. 4 labeled
   (1200, 1500, 2100, 3900s), three of them races with borne off by
   remainder. 5 quarantined for arm or hand occlusion and an
   advertisement screen.
3. VQWSsSpcGhs, Mertcan Uslu vs Dirk Schiemann, Backgammon News,
   848x480. Light blue field, pale blue points, white vs dark blue
   translucent checkers, lower resolution than most sources. 4
   labeled (600, 2100, 3000, 4800s), including a blue bar position.
   4 quarantined for hand occlusion and an end of game setup frame.
4. zndiQmd15B8, 2025 BGWC Championship Main Quarterfinals and
   Semifinals, Backgammon Galaxy, 1920x1080. Two boards in one
   source: green field with orange and cream points and marbled
   white vs black checkers (3600, 7200s, white bar 2 at 7200s), and
   a purple field with pink and yellow points and solid white vs
   black checkers (10800s, different match, per-frame corners, a
   camera occludes the right tray and midfield only). 3 labeled,
   2 quarantined venue and commentary shots.

Attempted and quarantined: 6mJrZcSXEok Armenian Grand Prix diary
(3 interview frames, no readable board), and the tilted handheld
shorts in task 3. Diversity against the existing 18 sources: red
vs grey on grey felt, white vs dark blue marbled on dark blue with
cyan points, white vs translucent dark blue on light blue at 480p,
and marbled plus solid white/black on green/orange and
purple/pink/yellow in one broadcast. Position diversity includes
two opening style positions, races, a bar position in two sources,
and tall stacks. What this batch does not add is a labeled tilted
phone photo, see task 3.

Labeling confidence: every frame was counted stack by stack on a
board crop. A frame was labeled only when every column count was
certain and totals reconciled 15/15. Borne off by remainder rows are
flagged borne_off_inferred true: xzKW7xLlExE 1200s blue 9, 2100s
white 8 and blue 7, 3900s white 3 and blue 11, zndiQmd15B8 3600s
white 1 and black 2. In each case the board and bar counts are
certain and the bar is visibly empty, so the remainder is forced,
but a strict clean subset can exclude these 4 rows. The zndiQmd15B8
10800s camera occlusion row is flagged in its notes for the same
reason. Corners are inner-field estimates per source checked with
tick overlays, except zndiQmd15B8 10800s per frame. One known corner
problem: VQWSsSpcGhs manual corners (235, 55, 675, 445) appear to
bound checker centers rather than field edges, so its manual-corner
number below measures corner error. This was noticed after the
first evaluation, so the corners were left unchanged to keep the
first evaluation honest. Coordinator should refit VQWSsSpcGhs
corners visually before using its manual corners, and treat that
refit as corner measurement, not tuning.

First evaluation, v6, labeling frozen before the run, reported
separately and not to be used for training, tuning, or selection
this iteration:

| Corners | Exact | Per-point | Mean corrections |
|---|---|---|---|
| auto | 1/16 | 75.3% | 6.38 |
| manual inner field | 0/16 | 61.2% | 9.62 |

Auto per source: Swedish red/grey 0/5, 70.8%, 7.40 corrections;
Grand Pasha blue 1/4, 81.2%, 5.25; Backgammon News light blue 0/4,
71.9%, 7.00; Monte Carlo 0/3, 79.2%, 5.33. Manual per source:
62.5, 81.2, 33.3 (corner problem above), 69.4 percent. The auto
75.3 percent per-point on 16 pristine frames is above the
pristine15 auto 70.8 percent, but n is small, three Grand Pasha
frames are races with many empty points, and exact is still 1/16
with decline 100 percent. This is a generalization signal, not
readiness. Metrics in metrics-first-eval-pristine-iter7.json.

## 3. Tilted phone-photo style data and orientation convention

Convention: iter7-data/orientation-convention.md defines a
board_orientation object for every row: home_board_side,
camera_tilt_deg_est, camera_tilt_source, image_aspect,
board_rotation_deg_est, near_edge, tray_side,
orientation_confidence, notes. Points indexing stays image based.
Corners stay inner-field quad in canonical board order, rotated
under board rotation. Rotated rows near 90 or 180 degrees need
harness rotation support before evaluation and must never be
force-fit into the axis-aligned schema. All 35 iter7 label rows
carry the field. Backfill of existing rows is a coordinator
decision, described in the convention file.

Real tilted attempt: two portrait handheld shorts from Los Angeles
backgammon play, X0esQxd_3vo (Gus vs Maeis, FTH board, light blue
field, cream vs black) and 8AP4o_kt-lM (Steve vs Khachik, Taki
board, grey field, white pearl vs blue), 608x1080, board rotated
about 90 degrees, camera tilt roughly 40 degrees by visual
estimate. All 4 extracted frames are quarantined: arm occlusion,
cropped right edge, scorecard occlusion, and a dark end screen.
They prove the orientation field is needed and give real tilted
examples for quarantine, but no labeled real tilted frame was
obtained without guessing. The Armenian diary attempt also produced
no board. Real tilted labeled photos remain the open measurement.

Synthetic tilt test, clearly synthetic and not real accuracy: one
labeled frame per source, 18 sources (14 prior with iter6 refit
corners, pristine15 sources with iter7 refit corners), warp levels
none, tilt_mild, and tilt_strong using the iter5/iter6 perspective
fractions, warped frames in /tmp only. Quad detection reuses
iter6-corners quad_candidates.py (Hough proposals plus rect-init),
rect is the rectangle detector output in that pipeline. Iter6 quad
caches were reused for prior sources; 12 new quad detections ran at
about 6 to 11 seconds per frame with threads capped at 2. V6
downstream, totals DP, decline 0.6.

| Tilt | Corners | Exact | Per-point | Corrections | Corner mean px |
|---|---|---|---|---|---|
| none | true refit | 2/18 | 76.6% | 6.00 | n/a |
| none | auto rect | 1/18 | 72.0% | 7.00 | 17.5 |
| none | quad | 1/18 | 69.0% | 7.78 | 25.1 |
| mild | true refit | 2/18 | 77.5% | 5.67 | n/a |
| mild | auto rect | 0/18 | 52.3% | 12.06 | 71.9 |
| mild | quad | 0/18 | 58.3% | 10.50 | 65.1 |
| strong | true refit | 2/18 | 76.2% | 6.06 | n/a |
| strong | auto rect | 0/18 | 45.1% | 13.72 | 118.6 |
| strong | quad | 0/18 | 50.0% | 12.44 | 90.3 |

Quad beats rect by 6.0 per-point points under mild tilt and 4.9
under strong tilt, and loses by 3.0 untilted, consistent with
iter6. Both are far from the true-corner ceiling under tilt, so
proposal and scoring limits from iter6 still bind.

Tilt gate: choose quad when an inference-time feature from the
detected quad exceeds a threshold. Features tested: quad
nonrectangularity (mean corner deviation from the axis-aligned
rectangle with same centroid and mean width/height, normalized by
quad width), edge angle, foreshortening, side ratio, and quad vs
rect disagreement. Leave-one-source-out threshold and feature
selection, 18 folds, all tilt levels in training folds:

- LOSO gate overall: exact 1/54, per-point 59.6%, corrections
  10.13. Always rect would be 56.5% per-point overall, always quad
  59.1%.
- LOSO by tilt: none 71.1% (rect 72.0, quad 69.0), mild 58.3%
  (rect 52.3, quad 58.3), strong 49.3% (rect 45.1, quad 50.0).
- Nonrectangularity was the LOSO-chosen feature in 14 of 18 folds,
  threshold about 0.0088 in most folds.

Proposed fixed gate: use quad when nonrectangularity is above
0.009, else auto rect. On this synthetic set that fixed rule gives
none 72.0% (quad chosen 2/18), mild 58.3% (17/18), strong 50.0%
(17/18), matching the best method at each level. The threshold was
identified in-sample and LOSO chose a near-identical threshold in
most folds, which is the validation. It is still synthetic tilt on
broadcast frames with interpolation blur and flat fill, one frame
per source, so the gate needs checking on real tilted photos before
product use. Do not replace rect with quad unconditionally.

## Outputs and merge instructions

- iter7-data/labels-additions.jsonl: 35 rows, 16 labeled, 19
  quarantined, iteration 7, board_orientation on every row.
- iter7-data/manifest-additions.jsonl: 46 rows, 11 sources, 35
  frames, provenance with URL, timestamp, license, board
  description, extraction method, resolution, status.
- iter7-corners/corners-additions.json: 15 pristine15 refit rows.
- iter7-data/orientation-convention.md: convention proposal.
- iter7-data/backups-note.md: canonical files untouched, backup
  before merge, merge steps.
- iter7-data/build_additions.py, fetch.py, eval_first_pristine.py,
  metrics-first-eval-pristine-iter7.json, per-frame files,
  auto-corners-pristine-iter7.json.
- iter7-corners/refit_pristine.py, eval_pristine_refit.py,
  metrics-pristine15-refit.json, per-frame files, overlays/.
- iter7-corners/tilt_gate_eval.py, metrics-tilt-gate-iter7.json,
  quad-corners-tilt-iter7.json.

Verification: all 16 labeled additions reconcile 15/15, every frame
path exists, no labeled addition duplicates an existing source and
timestamp, all 11 probed source ids are absent from the existing
manifest, and additions files contain no em dash. One tool approval
timed out during the tilted-short fetch step; the frames that were
obtained are recorded above, and the unapproved part was not
retried. If coordinator wants more tilted or California/Miami
frames, that still needs approval or a later run.

## Blockers

- Exact rates remain far from target: pristine15 refit 0/15,
  iter7 pristine auto 1/16, synthetic tilt quad 0/18 at both tilt
  levels, decline 100 percent everywhere.
- Danish pristine source at 51 percent per-point under all corners
  needs model-side diagnosis by another worker, without tuning on
  pristine sources this iteration.
- VQWSsSpcGhs manual corners need a visual refit before manual use.
- No labeled real tilted phone photo yet. Orientation convention is
  ready; harness rotation support and real tilted collection are
  next.
- Quad under tilt is still 17 to 26 per-point points below the
  true-corner ceiling. Gate helps choose quad only when tilted, it
  does not fix quad proposal or scoring quality.
