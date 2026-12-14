# Iteration 5 full label recheck (worker B)

Date: 2026-12-12. Inputs read only: hidden_files/LOOP.md, checkpoint.json,
real-eval-labels.jsonl (159 lines: 1 convention row, 77 labeled, 81 quarantined),
iter4-labels/report.md. Original labels file untouched. Coordinator merges
corrected-labels.jsonl after review, since other workers are evaluating against
current labels in parallel. Frames stayed local, nothing committed.

## Method

Convention: points[0] is point 1 at bottom right, points 1 to 12 run right to
left along the bottom, point 13 is top left, points 13 to 24 run left to right
along the top. Positive counts are positive_color, negative counts are
negative_color; bar and borne_off use positive/negative keys.

Iter4 had already fully audited 21 of the 77 labeled rows (2 suspected shifts,
a 15 row sample, 4 quarantine promotions), documented stack by stack in
iter4-labels/report.md. Those 21 were carried as ok on that documentation and
not re-viewed. The remaining 56 rows were each checked visually in this pass:
for every row a composite was generated in /tmp with the frame (board crop where
board_corners_px exist, with the corner rectangle drawn in magenta) beside a
schematic of the label (top row 13 to 24, bottom row 12 to 1, bar and borne off
counts), and every stack was compared for column, color and count. Any row that
did not obviously match was re-examined in an enlarged PIL crop of the original
frame before a verdict (PPu38oxZNaE 450 bottom half, rACn3XKLOMM 2340 bottom
right, 41aNoSehfZw 16800 bottom right). Fixes were only made with clear visual
evidence and only where the corrected row reconciles 15/15.

## Results

- Rows checked in this pass: 56 of 56 remaining. No rows left unchecked.
- Verdicts: 55 ok, 1 fix, 0 uncertain, 0 quarantine recommendations.
- Error rate in this pass: 1 of 56 rows wrong (1.8 percent).
- Combined with iter4: all 77 labeled rows have now been audited at least once.
  After the 5 iter4 fixes, exactly 1 further wrong row was found in the other
  56, so the post iter4 label set was 76 of 77 correct (98.7 percent) and
  corrected-labels.jsonl should now be clean, subject to the overlapping stack
  caveat below. The iter4 sample error rate of 20 percent did not hold across
  the rest of the set; it appears to have been an unlucky or harder sample.
  Exact board rate on this set can now be trusted as a label quality matter
  (model error is a separate question).

Per source, rows checked in this pass and fixes found:

| source | labeled total | checked iter5 | fixes |
|---|---|---|---|
| cKO7bBCb7II | 13 | 10 | 0 |
| 41aNoSehfZw | 13 | 11 | 0 |
| 6KkgZf582ro | 11 | 9 | 0 |
| Ow_-WNcpLKo | 11 | 9 | 0 |
| rACn3XKLOMM | 9 | 7 | 0 |
| a-NjHUOIo8w | 7 | 4 | 0 |
| PPu38oxZNaE | 6 | 3 | 1 |
| wikimedia-commons | 2 | 1 | 0 |
| d6rmNTK5zH8 | 2 | 1 | 0 |
| b8Ncyz-tht0 | 2 | 1 | 0 |
| DZvi938AG-k | 1 | 0 (iter4) | 0 |
| total | 77 | 56 | 1 |

## The one fix: PPu38oxZNaE 450s (1080p)

Old points: [-1,0,0,0,-2,-3,-3,-4,-2,0,2,0, 2,2,2,3,2,2, 0,0,0,0,0,0]
New points: [0,0,-1,0,0,-2,-3,-3,-4,-2,0,2, 2,2,2,3,2,2, 0,0,0,0,0,0]

Evidence from the enlarged bottom half crop: every bottom stack sits one point
higher than labeled, anchored on its triangle. The white pair is on the white
point 12 triangle, not point 11. Blue stacks are on point 10 (2, white
triangle), point 9 (4, blue triangle), point 8 (3, white triangle), point 7
(3, blue triangle), point 6 (2, white triangle, first column right of the bar)
and a single blue on point 3 (blue triangle). The label had blue at 9=2, 8=4,
7=3, 6=3, 5=2, 1=1; points 5, 2 and 1 are visibly empty. Top white 13 to 18 =
2,2,2,3,2,2 verified unchanged. Totals: white 13 on top plus 2 on point 12 =
15; blue 2+4+3+3+2+1 = 15; bar and borne off stay 0, borne_off_inferred stays
false. This is the same one column shift error class as the iter4 fixes, here
applied to the whole bottom row. Note this row is a 1080p extract while the
other PPu38oxZNaE rows checked (300, 660, 900) are 720p and were correct.

Near misses that checked out ok after enlargement: rACn3XKLOMM 2340 bottom
right, where glare makes one black checker on point 2 look white (label
correct: black 2=2, white 1=3); 41aNoSehfZw 16800 bottom right black singles
(label correct: 5=1, 4=1, 3 empty, 2=1, 1=2).

Caveat on overlapping stacks: a few ok verdicts rest on counting rims in a
partly overlapping column where an off by one could hide inside inferred borne
off, notably Ow_-WNcpLKo 1800 white point 12 = 6 (borne off white 2 inferred),
Ow_-WNcpLKo 7200 white point 24 = 6, and Ow_-WNcpLKo 7800 black point 17 = 6.
Rim counts matched the labels in each case, so no change, but these three are
the least certain ok rows in the set.

## Corner flags (separate from position labels)

Corners are identical reused rectangles per source, so flags are per source.
48 of 77 labeled rows carry board_corners_px; 29 rows have no corners at all
(cKO7bBCb7II 8, 6KkgZf582ro 7, rACn3XKLOMM 6, PPu38oxZNaE 4, a-NjHUOIo8w 2,
wikimedia-commons 2), which hurts any manual corner eval on those rows.

Flagged as wrong enough to hurt eval, judged by the magenta rectangle against
the playing surface in the composites:

- a-NjHUOIo8w (5 rows, corners [700,95] to [1590,985]): rectangle is shifted
  left. The left edge runs through the left tray and score area, and the right
  edge cuts through the point 1 / point 24 column. Strip registration from
  these corners will be systematically off by roughly a checker radius or more.
- rACn3XKLOMM (3 rows, [430,60] to [1450,1020]): same pattern. Left edge
  includes the name tray, right edge cuts the point 1 / point 24 column.
- b8Ncyz-tht0 (2 rows, [330,180] to [1050,900]): rectangle is too narrow and
  too high. Left edge cuts the point 12 / 13 column, right edge cuts the
  point 1 / 24 column, top edge sits above the board.
- d6rmNTK5zH8 (2 rows, [630,70] to [1640,1020]): left tray sliver included,
  right edge cuts the point 24 column, top above the playing surface.

Minor, probably tolerable but not tight:

- Ow_-WNcpLKo (11 rows, [340,185] to [1140,900]): top edge roughly 30 to 40 px
  above the playing surface, left edge includes a tray sliver, right and bottom
  near the frame. Aspect is slightly off; worth tightening.
- 6KkgZf582ro (4 rows, [380,40] to [1420,1040]): left tray sliver included and
  top edge clips the tops of top row checkers.
- cKO7bBCb7II (5 rows, [400,60] to [1650,1020]): rectangle includes the wooden
  frame around the playing surface, roughly symmetric.

Good: 41aNoSehfZw (13 rows) and PPu38oxZNaE 450 corners align with the playing
surface. DZvi938AG-k single row was audited in iter4 and not re-viewed here, so
its corners are unflagged either way.

Recommendation: refit corners per source for a-NjHUOIo8w, rACn3XKLOMM,
b8Ncyz-tht0 and d6rmNTK5zH8 before using manual corner metrics per source, and
add corners to the 29 rows that lack them. This may be part of why manual
corners underperformed auto corners in iter4.

## Outputs in iter5-labels/

- report.md: this file.
- label-fixes-iter5.jsonl: 9 rows, one per changed field, all for
  PPu38oxZNaE 450 (points 1, 2, 3, 5, 6, 9, 10, 11, 12), each with old, new
  and evidence.
- recheck-verdicts.jsonl: all 77 labeled rows with verdict ok or fix and
  whether checked in iter5 or carried from the iter4 audit.
- corrected-labels.jsonl: full copy of real-eval-labels.jsonl (159 lines,
  same format, quarantined rows unchanged) with the one fix applied, a note
  appended to that row, and its iteration set to 5. All labeled rows verified
  to reconcile 15/15 after the fix.
