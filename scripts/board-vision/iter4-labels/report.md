# Iteration 4 label audit

Date: 2026-12-12. Auditor: subagent label audit. Inputs read only: hidden_files/LOOP.md, real-eval-labels.jsonl (159 rows including convention row, 73 labeled, 85 quarantined), data-manifest.jsonl. Frames viewed directly, with PIL board crops enlarged where needed. Convention used throughout: point 1 bottom right, points 1 to 12 right to left along the bottom, point 13 top left, points 13 to 24 left to right along the top. Bottom row left to right is 12, 11, 10, 9, 8, 7, bar, 6, 5, 4, 3, 2, 1. Top row left to right is 13 to 18, bar, 19 to 24. No hidden_files files were edited. Coordinator applies label-fixes.jsonl and additions.jsonl.

## Suspected column shifts: both confirmed, both fixed

### a-NjHUOIo8w 5100s (1080p): FIX, bottom left quadrant shifted one column
Old points: [0,0,0,0,0,0,-3,-2,0,-2,0,0, 0,0,0,2,2,7,0,2,0,1,1,0], black borne off 8 inferred.
Evidence from enlarged board crop: bottom left black stacks are 2 on the cream point 11 triangle, 2 on the cream point 9 triangle, and 3 on the red point 8 triangle. The cream point 7 triangle at the bar edge of that quadrant is empty, and the red point 10 and red point 12 triangles are empty. The label had those stacks at points 10, 8 and 7, one column to the right. Top half verified as labeled: red 16=2, 17=2, 18=7 (stack covers the point 18 triangle), 20=2, 23=1, 24=1, bottom right empty, black borne stacks in the left tray consistent with 8 borne off.
New points: [0,0,0,0,0,0,0,-3,-2,0,-2,0, 0,0,0,2,2,7,0,2,0,1,1,0]. Totals: red 15 on board, black 7 on board plus 8 borne off = 15.

### cKO7bBCb7II 390s (1080p): FIX, one stack shifted one column
Old points: [0,-2,0,0,0,2,3,2,2,0,2,0, 2,-2,-2,-2,-2,-3,-2,0,0,0,0,2].
Evidence from enlarged board crop: the bottom right white pair is centered on the light point 5 triangle, the second column from the bar. The dark point 6 triangle immediately to its left is empty. The label had the pair on point 6. Everything else verified as labeled: white 13=2, dark 14 to 17 = 2 each, dark 18=3, dark 19=2, white 24=2, white 11=2, 9=2, 8=2, 7=3, dark 2=2, bar and borne off empty.
New points: [0,-2,0,0,2,0,3,2,2,0,2,0, 2,-2,-2,-2,-2,-3,-2,0,0,0,0,2]. Totals 15/15 on board.

## Audit sample: 15 other labeled rows across all 11 sources

12 pass unchanged, 3 need fixes. Error pattern matches the suspects: single stack or single quadrant assigned one column off, or a stack count off by one absorbed into inferred borne off. Totals reconciling 15/15 did not catch any of these, because each error preserves the total.

### Fixes from the sample

1. PPu38oxZNaE 300s: FIX. Bottom left blue pair sits on the white point 10 triangle (third column from left), not point 9 as labeled; the blue point 9 triangle is empty. Rest verified: white 12=2, blue 8=3, 7=3, 6=3, 3=2, white 15=2, 16=2, 17=1, 18=3, 19=2, 20=2, 21=1, blue 22=2. New points: [0,0,-2,0,0,-3,-3,-3,0,-2,0,2, 0,0,2,2,1,3,2,2,1,-2,0,0]. Totals 15/15.
2. 6KkgZf582ro 240s: FIX. Red point 20 stack has 3 checkers (two at the top edge, a third below on the black point 20 triangle), not 2. Red is then 15 on board: 3=1, 16=2, 18=2, 19=3, 20=3, 22=2, 23=2, so red borne off drops from 1 inferred to 0, borne_off_inferred false. Black verified 15: 13=1, 21=2, 9=2, 8=2, 7=2, 6=3, 5=3. New points: [0,0,1,0,-3,-3,-2,-2,-2,0,0,0, -1,0,0,2,0,2,3,3,-2,2,2,0]. Totals 15/15.
3. cKO7bBCb7II 990s: FIX. Top right dark stack of 3 is on the dark point 20 triangle (second column from bar), not point 19; the light point 19 triangle is empty. Rest verified: white 13=1, dark 16=2, white 17=2, dark 18=3, white 24=3, bar dark 1, white 11=2, 9=1, 8=3, 7=3, dark 4=3, 1=3. New points: [-3,0,0,-3,0,0,3,3,1,0,2,0, 1,0,0,-2,2,-3,0,-3,0,0,0,3]. Totals 15/15.

### Passes (label matches frame stack by stack)

4. rACn3XKLOMM 240s: PASS. White 13=2, 14=2, 15=2, 17=2, 18=2, black 24=3, white 6=1, black 5=3, white 1=2, black 11=1, 10=3, white 9=2, black 7=5.
5. a-NjHUOIo8w 1500s: PASS. Red 14=2, 16=2, 17=2, 18=3, 19=4, black 12=2, 11=2, 10=2, red 9=2, black 7=3, 6=1, 5=2, 4=3. Same source as the 5100s shift, so the shift is per frame, not a source wide convention error.
6. 41aNoSehfZw 3600s: PASS. White 13=1, 15=2, black 16=2, 18=4, 20=3, white 24=3, bar black 2, white 10=1, 9=2, 8=2, 7=2, 5=1, 4=1, black 1=4.
7. Ow_-WNcpLKo 3000s: PASS. Black 15=2, white 16=2, black 17=2, 18=3, 20=4, white 24=2, white 11=2, 10=3, 9=2, 8=2, 7=2, black 1=4.
8. d6rmNTK5zH8 7200s: PASS. Orange 13=2, green 16=2, orange 17=2, 18=4, 20=3, 21=2, green 24=2, green 10=2, 9=1, 8=2, 7=3, 6=1, 5=1, 4=1, orange 1=2.
9. b8Ncyz-tht0 3600s: PASS. White 17=2, 19=2, 20=2, black 21=2, white 22=2, 23=2, 24=1, white 12=3, black 9=2, 8=2, 7=3, 6=3, 5=3, white 4=1.
10. DZvi938AG-k 18000s: PASS with note. Gray 15=2, 16=2, 17=2, 18=3, 20=1, gray 12=2, 11=3, mint 10=2, 9=2, 8=2, 7=4, 6=3, 5=2. Hand blur covers bottom right points 4 to 1, but mint already totals 15 elsewhere, so those points must be empty; label is consistent. Dice are in motion in this frame, worth knowing for eval difficulty tagging.
11. PPu38oxZNaE 4200s: PASS. White 14=2, 15=1, 16=3, blue 21=1, 23=1, 24=2, white 12=2, 11=4, blue 10=2, white 9=3, blue 8=3, 7=2, 6=2, 5=2.
12. 41aNoSehfZw 4800s: PASS. White 15=3, black 16=2, 17=3, 18=3, 19=2, 20=2, 21=2, 24=1, white 12=2, 11=2, 10=3, 9=5.
13. 6KkgZf582ro 4020s: PASS with note. Black 13=1, red 15=2, black 18=2, red 21=5, black 22=1, red 23=6, 24=2, black 6=2, 5=2, 4=2, 3=2, 2=3. The sixth red checker on point 23 is partly occluded behind the top checker and counted by its rim; that is the one count in the sample that is not fully separated.
14. rACn3XKLOMM 2940s: PASS. White 14=1, 15=1, 16=2, black 10=2, 9=2, 8=3, borne off white 11 and black 8 by remainder, borne_off_inferred already true.
15. wikimedia-commons Tavli_Board_with_slots: PASS. Starting position, red 13=5, brown 17=3, 19=5, red 24=2, brown 12=5, red 8=3, 6=5, brown 1=2. Cream balls in the right tray are not checkers and are correctly ignored.

Sample error rate: 3 of 15 audited labels wrong (20 percent), plus both suspected labels wrong. If that rate holds across the 73 labeled rows, roughly 10 to 15 more labels may carry a one column shift or an off by one stack count. Recommend a full recheck of the remaining labeled rows before using exact board rate on this set as a headline metric, with special attention to (a) isolated stacks next to an empty point, (b) stacks in the quadrant next to the bar, and (c) any row where borne off was inferred, since an inferred borne off can absorb a miscount.

## Quarantined promotions: 4 promoted, 1 attempted and left quarantined

Promoted rows are in additions.jsonl in the labeled schema, iteration 4, each reconciling 15/15 without guessing a column.

1. Ow_-WNcpLKo 9600s: PROMOTE. Was held as a clean candidate. White 16=1, bottom left 12 to 7 two each, 3=1, 2=1, total 15 white on board. Black point 14 stack shows 7 distinct rims (4 separated, 3 overlapping at the base), plus 1 on the bar, black borne off 7 by remainder with borne stacks partly visible in the left tray. Points: [0,1,1,0,0,0,2,2,2,2,2,2, 0,-7,0,1,0,0,0,0,0,0,0,0], bar black 1, off black 7 inferred.
2. cKO7bBCb7II 2190s: PROMOTE. Was held as a clean candidate. Endgame: only white 9=1 and 7=1, dark 13=1, 14=1, 18=1 on the board, bar empty, rest visibly empty. Borne off white 13, dark 12 by remainder. Points: [0,0,0,0,0,0,1,0,1,0,0,0, -1,-1,0,0,0,-1,0,0,0,0,0,0].
3. PPu38oxZNaE 1500s: PROMOTE. Quarantine reason was tray ambiguity, but all 30 checkers are on the board or bar and no borne off is needed. White 18=5, 20=3, 21=1, bar 1, 3=1, 1=4 = 15. Blue 13=1 (the top left single is on point 13, not in the tray), 24=3, 12=2, 7=3, 6=1, 5=5 = 15. Points: [4,0,1,0,-5,-1,-3,0,0,0,0,-2, -1,0,0,0,0,5,0,3,1,0,0,-3], bar white 1.
4. a-NjHUOIo8w 2400s: PROMOTE. Quarantine reason was bottom right column uncertainty, but at full frame the columns anchor cleanly and all 30 checkers are accounted for. Red 14=1, 17=3, 18=4, 20=6, 12=1 = 15. Black 23=1, 24=2, bar 1, 9=2, 8=2, 7=4, 6=1, 5=2 = 15. Points: [0,0,0,0,-2,-1,-4,-2,-2,0,0,1, 0,1,0,0,3,4,0,6,0,0,-1,-2], bar black 1.
5. DZvi938AG-k 7200s: NOT promoted. Gray 16=2, 17=4, 18=5 and a mint column of 4 are clear, but the isolated mint singles in the bottom left cannot be assigned to points 9, 10 and 11 with confidence from the frame, and dice are in motion blur. Left quarantined rather than guess a column, which is exactly the error class found in the labeled set.

Other quarantined rows were not attempted: hand or arm occlusion, break screens, cropped or partial boards, and 720p duplicates of timestamps already labeled from 1080p extracts (promoting those would duplicate positions). The two clean candidates and the two mild reason rows above were the only ones that reconciled without guessing.

## Outputs

- label-fixes.jsonl: 5 fixes (2 suspected plus 3 from the sample), each with exact old row, exact new row, and evidence text. All new rows reconcile 15/15.
- additions.jsonl: 4 newly labeled rows promoted from quarantine, same schema as real-eval-labels.jsonl labeled rows, all reconciling 15/15.
- This report. Hidden files untouched; coordinator applies fixes and additions and should also remove or supersede the 4 quarantined rows that were promoted.
