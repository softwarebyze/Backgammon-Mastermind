# Iteration 8 data: worker C report, more pristine sources

Date: 2026-12-12. Read first: hidden_files/LOOP.md, checkpoint.json,
iter7-data/orientation-convention.md, iter7-data/report.md.
Canonical labels, manifest, checkpoint, and PR were read only and not
edited. Nothing was pushed, nothing merged, ~/workspace/bmm was not
touched. Downloaded frames are local only under
~/workspace/board-vision-sim-loop/data/, never committed. No em dashes
in outputs. Mandatory Board/Photo review retained. Decline threshold
0.6, totals DP, exact means all 24 points and both bar counts correct.

First-evaluation honesty: the 16 new labeled frames are pristine.
They were not used for training, tuning, or selection by worker C.
Labeling and manual corners were frozen, then one first-evaluation
pass with v6 phase A was run, manual and auto corners, reported
separately below as unseen/pristine. These numbers are not pooled
with expanded93. Nobody should use these sources for training,
tuning, or selection this iteration.

## 1. New sources

Result: 16 new labeled frames from 5 new labeled sources, all
reconciling 15/15, plus 19 quarantined frames. If merged, the labeled
set grows from 124 to 140 frames and 22 to 27 labeled sources;
quarantined grows from 123 to 142. Labels were read from the physical
board only. Digital insets and analysis panels were not used,
including the Montreal and Charlemagne insets that show point
numbers. Provenance for every extracted frame is in
manifest-additions.jsonl (42 rows: 7 source rows, 35 frame rows).
License unknown for all sources, local evaluation only. Extraction
reused the iter7 method: yt-dlp 2 second download sections plus
ffmpeg frame at plus 1 second, bounded volume. Source ids were
checked absent from the canonical manifest in build_additions.py,
which asserts no overlap. Three section downloads failed with an
ffmpeg error and were not retried at the same timestamp: Chicago
3000s and 4200s, Montreal 120s. No frame rows exist for frames that
do not exist.

New labeled sources:

1. l3U55eS9pEQ, 2026 Players Cup Chicago, Dmitriy Obukhov channel,
   1920x1080. Taupe grey field, white and dark grey points, white vs
   black marbled checkers, wood frame. 4 labeled (600, 1800, 2400,
   4800s), including a white bar position. 2 quarantined for hand
   and arm occlusion.
2. gn9oUGvVEsY, Charlemagne Open final, Bredahl Backgammon,
   1920x1080. Cream field, mauve and tan points, cream vs dark
   burgundy checkers. This is the closest match to the Danish
   failure appearance: low contrast cream checkers on a cream and
   tan field. 4 labeled (600, 1200, 2400, 4200s), including cream
   and burgundy bar positions. 3 quarantined for a result popup,
   between-games setup, and hand occlusion.
3. 96FZeke9LRs, Malta Open Championship final, Malta Backgammon,
   1920x1080. Light grey field, red and grey points, cream pearl vs
   red translucent checkers, red clock in the right tray. Red
   checkers on red points are the hard color case here. 2 labeled
   (22800, 25800s), both races with borne off by remainder. 8
   quarantined, mostly hand occlusion, plus a break screen and an
   ambiguous end-of-game bar stack. This source has the lowest
   label yield of the five.
4. r-RLAnoyrU4, Montreal Backgammon Club final, 1280x720. Tan cork
   field, red and cream points, yellow vs red translucent checkers.
   Second Danish-like tan field, with a yellow positive set that no
   prior source has. 2 labeled (600, 1100s). 4 quarantined for arm
   and hand occlusion.
5. Px6LVB4CtFE, Oslo Grandmaster Challenge 2026, Norges
   Backgammonforbund, 1920x1080. Pale blue grey field, navy and
   white points, white vs grey marbled checkers, red BMAB logos
   printed on the field. 4 labeled (3600, 7200, 10800, 18000s),
   including bar positions both ways. 0 quarantined.

Two further sources were probed and not pursued, 1 quarantined frame
each, with provenance in the manifest: 2K5AOIGpjZ8, Kimon
Papachristopoulos vs Abe Mosseri, Backgammon News, purple field at
848x480, probe only to keep five labeled sources; and 5hf-122Iw54,
SHB Big Bucks 2026, Backgammon Galaxy, probe frame was an
advertisement screen with no board.

Labeling notes: every labeled frame was counted stack by stack at
full frame, with zoom crops for ambiguous stacks (Chicago top and
bottom halves, Charlemagne board crops, Malta 25800 board crop,
Oslo 10800 and 18000 board crops). Borne off by remainder is used
only where the bar state is visible and the board count is certain,
flagged borne_off_inferred true: Chicago 2400s and 4800s, Charlemagne
1200s, Malta both frames, Oslo 10800s. Oslo 10800s has a silver
checker on the bar counted as grey bar 1; white already totals 15 on
points, so it cannot be white, and its color matches the grey stack.
Manual corners are inner playing field corners per source, TL TR BR
BL, estimated from the fixed camera geometry and checked with a
13-column grid overlay (6 points, bar, 6 points), approximate within
roughly 10 to 25 px. The iter7 board_orientation field is carried on
every row: overhead broadcast, tilt estimate 5 degrees, rotation 0.

## 2. Sign mapping flag for the coordinator

inference_v6 canonical ordering is positive equals the higher
luminance checker set, and the caller must map the lighter cluster
to positive. Every iter8 row labels the higher luminance set as
positive, including cream (Charlemagne, Malta) and yellow
(Montreal). The shared harness sign_for_row only treats white, red,
and green as light, so it would flip cream and yellow positive rows
contrary to the model convention. The same flip applies to the iter6
Danish cream rows, which is a candidate explanation for the Danish
source sitting near 51 percent per-point under every corner set:
empty points stay correct and occupied points swap sign. Worker C did
not re-evaluate Danish or any prior set. The iter8 evaluation script
patches sign to +1 for these rows only, records the patch in the
metrics file, and tunes nothing. Coordinator decision needed: fix
LIGHT_POSITIVE or the sign rule in the shared harness before merging
these labels, or later evaluations of cream and yellow rows will
silently flip.

## 3. First evaluation, v6 phase A, unseen/pristine only

Model: iter6-train/model_v6.npz, md5
a6e66b4af5e9d8cfa176cb3639e2540c, identical to model_v6_phaseA.npz.
Auto corners from iter4-corners/corner_detect_v4.py, unchanged.
Decline is 100 percent and confident-wrong is 0 in every cell.

Overall, iter8 pristine 16:

| Corners | Exact | Per-point | Mean corrections | Decline | Confident-wrong |
|---|---|---|---|---|---|
| auto | 0/16 | 75.0% | 6.38 | 100% | 0 |
| manual inner-field | 0/16 | 53.1% | 12.12 | 100% | 0 |

Per source, exact / per-point / mean corrections:

| Source | n | Auto | Manual inner-field |
|---|---|---|---|
| l3U55eS9pEQ Chicago | 4 | 0/4, 81.2%, 4.75 | 0/4, 66.7%, 8.25 |
| gn9oUGvVEsY Charlemagne | 4 | 0/4, 81.2%, 5.00 | 0/4, 59.4%, 11.50 |
| 96FZeke9LRs Malta | 2 | 0/2, 56.2%, 11.00 | 0/2, 45.8%, 14.00 |
| r-RLAnoyrU4 Montreal | 2 | 0/2, 81.2%, 4.50 | 0/2, 43.8%, 13.50 |
| Px6LVB4CtFE Oslo | 4 | 0/4, 68.8%, 8.00 | 0/4, 41.7%, 15.00 |

Reading, without tuning on these frames: auto-corner per-point
75.0% on this pristine 16 is in line with the iter7 unseen31 auto
73.1% and corrections 6.94, and exact is still 0 here against 1/31
there. The Danish-like sources are not the failure this time under
correct sign mapping: Charlemagne and Montreal both read 81.2%
per-point with auto corners. The weak sources are Malta at 56.2%
(n=2, red translucent checkers on red points, race positions) and
Oslo at 68.8% (pale field, grey marbled checkers, printed logos).
Manual inner-field corners are far worse than auto on every source,
the same pattern as iter7 new16 manual 61.2% vs auto 75.3%. Mean
auto corner distance to manual is 58.0 px overall (Chicago 58.9,
Charlemagne 61.4, Malta 41.1, Montreal 36.6, Oslo 72.8), with auto
rectangles systematically narrower and shorter than the inner field.
That gap measures registration convention mismatch, not label error;
corners were not refit against downstream output, which would tune
on pristine data. Decline remains 100 percent, so nothing here is
accepted or confident-wrong, and exact-board rate is still far from
the target bar.

## 4. Files

All under ~/workspace/board-vision-sim-loop/iter8-data/:

- RESULTS-data-iter8.md, this report.
- labels-additions.jsonl, 35 rows: 16 labeled, 19 quarantined, same
  schema as iter7 additions including board_orientation.
- manifest-additions.jsonl, 42 rows: 7 source rows, 35 frame rows.
- build_additions.py, builds both files and asserts 15/15 totals and
  no source id overlap with the canonical manifest.
- eval_first_pristine.py, the single first-evaluation pass.
- metrics-first-eval-pristine-iter8.json, overall and per source.
- per-frame-pristine-iter8-v6-auto.jsonl and
  per-frame-pristine-iter8-v6-manual_inner_field.jsonl.
- auto-corners-pristine-iter8.json.
- fetch.py, frame extraction, copied from iter7-data.

Frames are local only in ~/workspace/board-vision-sim-loop/data/
under each source id directory, never committed.

## 5. Blockers and coordinator decisions

1. Sign rule: fix harness LIGHT_POSITIVE or sign_for_row for cream
   and yellow positive rows before merging, and consider re-measuring
   the Danish pristine source under correct sign. Worker C did not
   re-evaluate any prior set.
2. Exact is 0/16 and decline 100 percent on this pristine set; the
   target bar is not met. Malta red-on-red and Oslo pale grey are
   the weakest appearances here.
3. Manual inner-field corners underperform auto by about 22 points
   per-point on pristine data, as in iter7. The corner convention
   question stays open; refitting manual corners on these frames
   would contaminate them.
4. Malta label yield is low (2 of 10 frames) due to hand occlusion;
   more timestamps from that final would likely add labeled frames,
   but they would be a second look at a now-evaluated source.
5. No labeled real tilted phone frame was added; all five new
   sources are overhead broadcast. That gap remains open.
