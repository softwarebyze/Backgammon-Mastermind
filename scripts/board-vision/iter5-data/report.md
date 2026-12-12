# Iteration 5 data: grow labeled set (worker D)

Date: 2026-12-12. Inputs read only: hidden_files/LOOP.md, checkpoint.json, real-eval-labels.jsonl (77 labeled, 81 quarantined), data-manifest.jsonl (194 rows), iter4-labels report. No hidden_files files, checkpoint, labels, or PR body were edited. Downloaded frames are local only under ~/workspace/board-vision-sim-loop/data/, never committed or redistributed. Convention: point 1 bottom right, points 1 to 12 right to left along the bottom, point 13 top left, points 13 to 24 left to right along the top.

## Result

16 new labeled rows in additions.jsonl, all reconciling 15/15, all with board corners, image size, tray note, and per row evidence notes:

- 3 promoted from quarantine (existing sources PPu38oxZNaE, 41aNoSehfZw, Ow_-WNcpLKo)
- 13 from 3 new sources not in the manifest: 7KmvYPa0kus (4 frames), spW1KHxS2lU (4 frames), 5iOq4qCi-mM (5 frames)

If the coordinator applies these, the labeled set grows from 77 to 93 frames and from 11 to 14 sources. The 3 promoted quarantined rows should be removed or superseded in the labels file by the coordinator.

## Quarantine mining: 81 reviewed, 3 promoted, 78 remain

All 81 quarantined frames were viewed in contact sheets, and candidates were checked at full frame with grid overlays anchored on the per source corners already in the labeled rows (scaled from 1080p to 720p where needed). Primary reason breakdown for the 81:

- Hand or arm occlusion, or checker mid move: 56
- Duplicate timestamp already labeled from a higher resolution extract: 9
- No board (break, schedule, venue, intro, or advertisement screen): 10, including Ow_-WNcpLKo 13800s 720p, whose stored reason says not counted but whose frame is a venue shot
- Cropped or partial board (Wikimedia photos): 3
- Count or tray ambiguity: 2 (PPu38oxZNaE 3300s and 4500s)
- Commentary arrows over board: 1 (41aNoSehfZw 15600s)

Promoted, and why each is certain:

1. PPu38oxZNaE 3300s: grid overlay confirms every column. All 30 checkers are on the board, white 15 and blue 15, bar and trays empty. The stored reason said counts do not reconcile; with columns anchored on the grid they do, including the white pair on point 2 next to the cube.
2. 41aNoSehfZw 15600s: green commentary arrows cross the board but occlude no checker. All 30 checkers on the board, white 15 and black 15, bar and trays empty.
3. Ow_-WNcpLKo 11400s: hands are at the frame edges and occlude no checker, despite the stored hand reason. All 30 checkers on the board, white 15 and black 15, bar and trays empty.

Remaining 78 stay quarantined for the reasons above after removing the 3 promotions: hand or arm occlusion or mid move 55, duplicate timestamp 9, no board 10, cropped or partial 3, count or setup ambiguity 1 (PPu38oxZNaE 4500s, counts exceed 15 white, likely setup between games). No other quarantined frame reconciled without guessing a column, a stack count, or what a hand hides. In particular the 9 duplicate timestamps must not be promoted, since that would duplicate positions already labeled at higher resolution and leak across a source split.

## New sources

Checked against the manifest first; none of these video ids appear in it. Frames were extracted with yt-dlp download-sections (2 second sections) plus ffmpeg (frame at plus 1 second), bounded volume, 10 timestamps attempted per source, 27 frames obtained (3 section downloads failed with 403 or input errors and were not retried). License unknown for all three, local evaluation only. Provenance for every extracted frame, labeled or not, is in manifest-additions.jsonl (30 rows: 3 source rows, 27 frame rows).

1. 7KmvYPa0kus, 2026 Las Vegas Intermediate Final, USBGF channel, 1920x1080. Slate blue gray field, cream points only (single point color), white vs gray checkers, lamp and score cards occlude the right tray. 4 labeled (700s, 1500s, 2700s, 3100s), 5 quarantined in manifest notes (hand or arm occlusion, one frame whose apparent white count exceeds 15, one finger occlusion, one isolated mid board checker). Borne off inferred on 2700s (2 and 2) and 3100s (gray 2), bar visibly empty in both.
2. spW1KHxS2lU, seniors final, Backgammon News channel, 1280x720. Dim cream field with blue and gold points, white vs black checkers, board smaller in frame, dark surroundings, timestamp overlay. This is the most visually distinct new board and the hardest lighting. 4 labeled (600s, 1200s, 2100s with white bar 2, 3000s), all 30 checkers on board or bar, no inferred borne off. 5 quarantined for hand or arm occlusion.
3. 5iOq4qCi-mM, UBC Final 2026 Day 1 from Prague, Backgammon Galaxy channel, 1920x1080. Sage green field, orange and cream points, white vs black checkers, brown frame and trays. Labels were read from the physical board only; the digital position inset in the broadcast was not used. 5 labeled (5400s, 10800s, 12600s endgame, 14400s, 16200s with white bar 1). Borne off inferred on 12600s (white 7, black 1) and 16200s (white 8), with the white borne stack visible in the right tray in both. 4 quarantined (arm, hand, 2 break screens).

Board and color diversity added: a single point color slate board with gray checkers, a dim cream board with blue and gold points at 720p, and a sage green board with orange points. Checker colors now include gray against white, which the existing set does not have. Position diversity includes two bar positions, one endgame with a large borne off stack, and several race positions with inferred borne off.

## Method notes

- Every candidate was counted stack by stack at full frame or enlarged crop, with a grid overlay where column assignment was in doubt. Isolated stacks next to empty points and stacks next to the bar got extra checks, since iter4 found one column shifts there.
- A frame was labeled only when every checker column and count was certain and the totals reconciled 15/15, with borne off by remainder only when the bar was visibly empty and the board count was certain. Uncertain frames stayed quarantined and are listed with reasons in manifest-additions.jsonl.
- Corners are playing field corners, matching the existing per source convention. For promoted rows they are the existing per source corners scaled to the 720p frame. For new sources they are estimated from the board geometry and reused across that source frames, since the camera is fixed.
- Known limits: corners for new sources are approximate (within roughly 10 to 20 px), and 4 of 16 rows have inferred borne off. Those rows are flagged borne_off_inferred true so the coordinator can exclude them from a strict exact board headline if desired.

## Verification

Script output saved in verify-output.txt. Every addition reconciles 15/15, every frame path exists, and no addition duplicates a source and timestamp already labeled:

```
PPu38oxZNaE 3300s positive=15 negative=15 frame_exists=True duplicate_of_labeled=False
41aNoSehfZw 15600s positive=15 negative=15 frame_exists=True duplicate_of_labeled=False
Ow_-WNcpLKo 11400s positive=15 negative=15 frame_exists=True duplicate_of_labeled=False
7KmvYPa0kus 700s positive=15 negative=15 frame_exists=True duplicate_of_labeled=False
7KmvYPa0kus 1500s positive=15 negative=15 frame_exists=True duplicate_of_labeled=False
7KmvYPa0kus 2700s positive=15 negative=15 frame_exists=True duplicate_of_labeled=False
7KmvYPa0kus 3100s positive=15 negative=15 frame_exists=True duplicate_of_labeled=False
spW1KHxS2lU 600s positive=15 negative=15 frame_exists=True duplicate_of_labeled=False
spW1KHxS2lU 1200s positive=15 negative=15 frame_exists=True duplicate_of_labeled=False
spW1KHxS2lU 2100s positive=15 negative=15 frame_exists=True duplicate_of_labeled=False
spW1KHxS2lU 3000s positive=15 negative=15 frame_exists=True duplicate_of_labeled=False
5iOq4qCi-mM 5400s positive=15 negative=15 frame_exists=True duplicate_of_labeled=False
5iOq4qCi-mM 10800s positive=15 negative=15 frame_exists=True duplicate_of_labeled=False
5iOq4qCi-mM 12600s positive=15 negative=15 frame_exists=True duplicate_of_labeled=False
5iOq4qCi-mM 14400s positive=15 negative=15 frame_exists=True duplicate_of_labeled=False
5iOq4qCi-mM 16200s positive=15 negative=15 frame_exists=True duplicate_of_labeled=False
TOTAL 16 rows, sources ['41aNoSehfZw', '5iOq4qCi-mM', '7KmvYPa0kus', 'Ow_-WNcpLKo', 'PPu38oxZNaE', 'spW1KHxS2lU']
ALL RECONCILE 15/15
```

## Outputs

- additions.jsonl: 16 labeled rows, same schema as real-eval-labels.jsonl labeled rows, iteration 5.
- manifest-additions.jsonl: 30 rows, 3 new source rows and 27 frame rows with URL, timestamp, license, board description, extraction method, and labeled or quarantined status.
- report.md: this file.
- verify-output.txt: full verification script output.
- New frames local only in data/7KmvYPa0kus/, data/spW1KHxS2lU/, data/5iOq4qCi-mM/ (9 frames each). Nothing pushed, nothing committed.
