# Iteration 9 data: more pristine sources plus corner refit proposals

Date: 2026-12-12. Read first: hidden_files/LOOP.md, checkpoint.json,
iter8-data/RESULTS-data-iter8.md, iter8-corners results. Canonical
labels, manifest, checkpoint, and PR were read only and not edited.
Nothing was pushed, nothing merged, ~/workspace/bmm was not touched.
Downloaded frames are local only under
~/workspace/board-vision-sim-loop/data/, never committed. No em dashes
in outputs. Mandatory Board/Photo review retained. Decline threshold
0.6, totals DP, exact means all 24 points and both bar counts.

First-evaluation honesty: the 14 new labeled frames are pristine.
They were not used for training, tuning, or selection. Labeling and
manual inner-field corners were frozen, then one first-evaluation
pass with frozen v8 was run, auto and manual corners, reported
separately below as unseen/pristine. These numbers are not pooled
with expanded94 or additions18. Nobody should use these sources for
training, tuning, or selection this iteration. Two extra Africa
frames (10800s, 16200s) finished downloading after the freeze; they
were added as unexamined quarantined rows for provenance completeness
only, labeled rows are byte identical before and after that addition
(md5 of labeled rows 3f986c47a39fc7fd025407e86261f903), and the
evaluation was not rerun.

## 1. New sources

Result: 14 new labeled frames from 4 new labeled sources, all
reconciling 15/15, plus 31 quarantined frames from 6 attempted
sources. If merged, the labeled set grows from 143 to 157 frames and
29 to 33 labeled sources; quarantined grows from 145 to 176. Labels
were read from the physical board only. Digital insets, analysis
panels, and pip counts were not used. Provenance for every extracted
frame is in manifest-additions.jsonl (51 rows: 6 source rows, 45
frame rows). License unknown for all sources, local evaluation only.
Extraction reused the iter8 method: yt-dlp 2 second download sections
plus ffmpeg frame at plus 1 second, bounded volume. Source ids were
checked absent from the canonical manifest in build_additions.py,
which asserts no overlap.

New labeled sources:

1. XiqTdC_CG4M, Japan Open final, Mochy Backgammon, 1920x1080.
   https://www.youtube.com/watch?v=XiqTdC_CG4M
   Dark navy field, orange and white points, white vs navy checkers.
   4 labeled (600, 1800, 2400, 4200s), including navy bar and white
   bar positions and one navy borne off by remainder. 5 quarantined
   for hand and arm occlusion.
2. oM9nZr1YBNg, Gammon Geaux New Orleans finals, Backgammon Galaxy,
   1920x1080. https://www.youtube.com/watch?v=oM9nZr1YBNg
   Two board setups in one video at the same camera geometry: blue
   field with white marbled vs brown marbled checkers (1800s), then
   green field with orange and cream points and white marbled vs
   black marbled checkers (3600, 6300, 6600, 7500s). 5 labeled,
   including one white borne off by remainder. 4 quarantined:
   commentator shots and hand occlusion. Coordinator note: this is
   one source_id with two appearances, split by source_id still
   holds, but per-appearance slices would separate blue from green.
3. VX8xf8BKN-w, 2025 Women's World of Backgammon Cup Miami final,
   Cafe Cafe Backgammon, 1920x1080.
   https://www.youtube.com/watch?v=VX8xf8BKN-w
   Pale grey field, navy and white points, printed Miami Open logos,
   silver vs metallic blue checkers. 3 labeled (2700, 3600, 5700s),
   including a blue bar position. 6 quarantined, all hand occlusion.
   Hand occlusion rate is high on this source.
4. qmzJObOuKb4, Africa Open 2026 grand final, South African
   Backgammon Association, 1920x1080.
   https://www.youtube.com/watch?v=qmzJObOuKb4
   Burgundy field, red and cream points, orange translucent vs green
   translucent checkers. 2 labeled (7200, 9000s). 4 quarantined:
   hand occlusion plus the two post-freeze unexamined frames.
   Sign note: orange and green are close in luminance; a pixel
   sample put orange slightly higher (about 112 vs 107), so orange
   is labeled positive with positive_is_lighter true. If the
   coordinator judges green lighter in the warped crop, this is the
   one sign call to revisit before any training use.

Two further sources were probed and yielded no labeled frames, with
provenance in the manifest: 6d7-ky1bROk, Backgammon World
Championship 2024 final, black field with green and orange points
and cream vs red checkers, 9 frames all quarantined (promo segment,
hand or arm occlusion in six, between-games setup, room shot,
interview); and 5Wwgm6ehpWw, 2021 Minnesota Open Masters final,
3 frames quarantined because the board is a digital online
rendering, not a physical board.

Labeling notes: every labeled frame was counted stack by stack with
a canonical tick grid overlay (point centers 38+22i and 188+22i, bar
168, field 24..312) on a board crop. Borne off by remainder is used
only where the bar state is visible and the board count is certain,
flagged borne_off_inferred true: Japan 600s navy 1, New Orleans
6600s white 1. Manual corners are inner playing field corners per
source, TL TR BR BL, from gradient projection peaks, bar spine and
rect center agreement, and tick verification, approximate within
roughly 5 to 15 px. Every labeled row carries positive_is_lighter
true and the iter7 board_orientation field: overhead broadcast, tilt
estimate 5 degrees, rotation 0.

## 2. First evaluation, frozen v8, unseen/pristine only

Model: iter8-train/model_v8.npz, md5
f212e896184044409172039f4ed94dee, with
iter8-train/sim-prototype-v8/inference_v8.py. Auto corners from
iter4-corners/corner_detect_v4.py, unchanged. Sign is +1 for all
rows because positive_is_lighter is true on every row. Decline is
100 percent and confident-wrong is 0 in every cell.

Overall, iter9 pristine 14:

| Corners | Exact | Per-point | Mean corrections | Decline | Confident-wrong | Bar nonzero |
|---|---|---|---|---|---|---|
| auto | 2/14 | 81.2% | 4.71 | 100% | 0 | 0/3 |
| manual inner-field | 0/14 | 68.2% | 8.00 | 100% | 0 | 0/3 |

Per source, exact / per-point / mean corrections / bar nonzero:

| Source | n | Auto | Manual inner-field |
|---|---|---|---|
| XiqTdC_CG4M Japan | 4 | 0/4, 77.1%, 6.00, 0/2 | 0/4, 59.4%, 10.75, 0/2 |
| oM9nZr1YBNg New Orleans | 5 | 2/5, 94.2%, 1.40, 0/0 | 0/5, 85.8%, 3.40, 0/0 |
| VX8xf8BKN-w Miami women | 3 | 0/3, 73.6%, 6.67, 0/1 | 0/3, 50.0%, 12.33, 0/1 |
| qmzJObOuKb4 Africa | 2 | 0/2, 68.8%, 7.50, 0/0 | 0/2, 68.8%, 7.50, 0/0 |

Reading, without tuning on these frames: auto-corner per-point
81.2% and exact 2/14 on this pristine 14 is stronger than the iter8
additions18 v8 auto result (0/18, 69.4%, corrections 7.78), driven
by New Orleans at 94.2% with both exact boards. The weak sources are
Africa at 68.8% (n=2, translucent orange and green on burgundy, the
closest luminance pair in the set) and Miami women at 73.6% (pale
grey field, silver and metallic blue, printed logos, the same family
as the weak Oslo appearance). Japan sits at 77.1%. Bar nonzero is
0/3 in both corner modes, so the v8 bar head still does not read
these bar positions. Manual inner-field corners again underperform
auto on every source except Africa, where they tie, the same pattern
as iter7 new16 and iter8 pristine16. Auto rectangles here are
systematically offset from true inner field (Japan auto is narrower
and shorter, Miami auto is taller, extending above and below the
field), yet read better, which points at model registration
expectations rather than label or corner error. Corners were not
refit against downstream output, which would tune on pristine data.
Decline remains 100 percent, so nothing here is accepted or
confident-wrong, and exact-board rate is still far from the target
bar.

## 3. Corner refit proposals for rough existing rows

Audit: of 143 labeled frames, the only rows with no
corners_refit_iter6/7/8 flag are exactly the 19 iter8 additions
(16 pristine broadcast, 2 portrait tilted shorts, 1 Wikimedia tilted
photo). For the five broadcast sources the rough manual rectangles
systematically include tray, clock, name strip, or rail on at least
one edge, the outer or case convention behind the manual versus auto
gap. Refit is geometry only: representative frame with old rectangle
and canonical ticks, gradient projection peaks, bar spine edges and
rect center agreement, tick verification overlays in overlays/.
No model predictions, label counts, or auto corner values were used
as a target. Proposed only in corners-refit-iter9.json and
labels-patch-proposed-iter9.jsonl (19 rows each); shared labels were
not edited. Coordinator merges.

| group | frames | old rect (x0,y0,x1,y1) | refit rect | mean corner shift px | confidence |
|---|---|---|---|---|---|
| l3U55eS9pEQ Chicago | 4 | 400,45,1520,1040 | 398,60,1456,1015 | 43.7 | high |
| gn9oUGvVEsY Charlemagne | 4 | 335,140,1140,930 | 332,175,1083,930 | 40.5 | high |
| 96FZeke9LRs Malta | 2 | 355,200,1270,1020 | 337,210,1220,1005 | 36.8 | high |
| r-RLAnoyrU4 Montreal | 2 | 125,55,775,665 | 101,60,726,655 | 37.4 | high |
| Px6LVB4CtFE Oslo | 4 | 275,145,1220,960 | 285,160,1142,950 | 47.6 | high |
| wikimedia-commons tilted | 1 | quad | quad, small correction | 5.4 | medium |
| 1s28KuVTDO4 tilted short | 1 | quad | quad, small correction | 6.8 | medium |
| phxA2246R9s tilted short | 1 | quad | quad, small correction | 7.2 | medium |

What was wrong: Chicago old right edge included the name strip and
tray and old bottom included rail; Charlemagne old right included
the clock tray and old top included case rail; Malta old right
included the red clock tray edge and old left cut outer point bases;
Montreal old right included the name tray and old left cut outer
point bases; Oslo old right included tray and cube and old left and
bottom included case edge. In each refit the rect center agrees with
the bar spine center within about 7 px, which the old rectangles did
not. The three tilted quads already use inner-field convention; their
proposals are small inward corrections only. Estimated accuracy
about 5 to 15 original px per broadcast edge, worse for tilted
quads. No downstream re-evaluation of the refit was run by this
worker; that is a coordinator step, and any such number is a
corner-corrected re-evaluation of already evaluated sources, not a
first evaluation.

## 4. Files

All under ~/workspace/board-vision-sim-loop/iter9-data/:

- RESULTS-data-iter9.md, this report.
- labels-additions.jsonl, 45 rows: 14 labeled, 31 quarantined, same
  schema as iter8 additions plus positive_is_lighter on labeled rows.
- manifest-additions.jsonl, 51 rows: 6 source rows, 45 frame rows.
- build_additions.py, builds both files and asserts 15/15 totals and
  no source id overlap with the canonical manifest.
- eval_first_pristine_iter9.py, the single first-evaluation pass.
- metrics-first-eval-pristine-iter9.json, overall and per source.
- per-frame-pristine-iter9-v8-auto.jsonl and
  per-frame-pristine-iter9-v8-manual_inner_field.jsonl.
- auto-corners-pristine-iter9.json.
- refit_corners_iter9.py, corners-refit-iter9.json,
  labels-patch-proposed-iter9.jsonl, the 19 proposed corner refits.
- overlays/, rough and refit tick verification overlays. Local only,
  downloaded frames never committed.
- fetch.py, frame extraction, copied from iter8-data.

Frames are local only in ~/workspace/board-vision-sim-loop/data/
under each source id directory, never committed.

## 5. Blockers and coordinator decisions

1. Exact is 2/14 auto and 0/14 manual, decline 100 percent, bar
   nonzero 0/3 on this pristine set; the target bar is not met.
   Africa translucent orange/green and Miami silver/blue on pale
   grey are the weakest appearances here.
2. Manual inner-field corners underperform auto again (68.2% vs
   81.2% per-point), even with gradient and bar-center verified
   corners on new sources and refit proposals for the iter8 rough
   rows. This looks like a model registration expectation issue,
   not a corner measurement issue. Refitting corners on pristine
   frames against model output would contaminate them.
3. Africa sign call: orange labeled positive by a small luminance
   margin. Confirm before any training use of qmzJObOuKb4.
4. New Orleans oM9nZr1YBNg contains two board appearances under one
   source_id. Keep split by source_id, but slice blue vs green when
   reporting per appearance.
5. The 2024 World Championship final source yielded no clean frame
   in 9 tries due to hand occlusion and non-board segments; more
   timestamps might find clean frames, but yield looks poor.
6. No labeled real tilted phone frame was added; all four new
   labeled sources are overhead broadcast. That gap remains open.
