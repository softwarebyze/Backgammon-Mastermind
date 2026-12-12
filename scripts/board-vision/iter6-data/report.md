# Iteration 6 data: diverse pristine held out sources (worker B)

Date: 2026-12-12. Inputs read only: hidden_files/LOOP.md, checkpoint.json, real-eval-labels.jsonl (93 labeled, 78 quarantined, 14 sources), data-manifest.jsonl (224 rows), iter5-data/report.md. No checkpoint, labels file, manifest, or repo files were edited. Nothing was pushed. Downloaded frames are local only under ~/workspace/board-vision-sim-loop/data/, never committed or redistributed. Convention: point 1 bottom right, points 1 to 12 right to left along the bottom, point 13 top left, points 13 to 24 left to right along the top. These frames are pristine held out: no model was evaluated on them and no model predictions on them were viewed.

## Result

15 new labeled frames from 4 new sources, all reconciling 15/15, all with board corners, image size, tray note, and per row evidence notes, plus 26 quarantined frames with reasons. If the coordinator merges these, the labeled set grows from 93 to 108 frames and from 14 to 18 labeled sources.

- n4vUXc_UE6k: 4 labeled (4000s, 8000s, 12000s, 18000s)
- QpmQhMLfMMA: 4 labeled (4000s, 8000s, 10000s, 14000s)
- GmqfY2a1qjU: 4 labeled (300s, 600s, 1200s, 2400s)
- bPJNa7LZCIc: 3 labeled (1000s, 2000s, 3000s)

## New sources

Checked against the manifest first; none of these video ids appear in it. Frames were extracted with yt-dlp download-sections (2 second sections) plus ffmpeg (frame at plus 1 second), reusing the iter5 method, bounded volume: 41 frames obtained across 8 probed sources. Three section downloads failed in ffmpeg (j7k3t_ns6Rk 200s, bPJNa7LZCIc 5000s, QpmQhMLfMMA 16000s) and one probe failed (g6Na3GAthJo 1500s, Cafe Cafe Backgammon); none were retried and no manifest rows were made for frames that do not exist. License unknown for all sources, local evaluation only. Provenance for every extracted frame, labeled or quarantined, is in manifest-additions.jsonl (49 rows: 8 source rows, 41 frame rows).

1. n4vUXc_UE6k, Danish Backgammon Championship 2026 Day 2 Finals, Danish Backgammon Federation channel, 1920x1080. Tan field, cream and black points, cream vs black marbled checkers, dark frame, clock in the right tray, cube in the left tray. The broadcast overlay on the right carries a player inset and an analysis panel; labels were read from the physical board only and the panel was not used. 4 labeled, including two cream bar positions (4000s, 12000s), an opening setup (18000s), and one race with inferred cream borne off 2 (8000s). 5 quarantined: 3 hand occlusions, a schedule screen, a break screen.
2. QpmQhMLfMMA, Primo Invitational Backgammon Championship 2026 grand finals session, Ace Point Backgammon channel, 1920x1080, Eden Roc Miami Beach. Green felt field, red and white points, white pearl vs emerald marbled checkers, light wood frame and trays, player insets left, clock right of the board. This is the most distinct checker color pairing in the set: emerald green checkers on a green field is a camouflage case the existing sources do not have. 4 labeled, including a green bar position (4000s) and a dice cup occlusion frame (8000s, cup over the tops of points 14 to 16, but all 30 checkers visible elsewhere and reconciling, so the hidden area provably holds no checker). 4 quarantined: hand, arm, and 2 venue wide shots with no readable board.
3. GmqfY2a1qjU, Turkish Super Final 2019, FM Backgammon Organization channel, 1280x720. Dark wood field, black and white points, white vs blue checkers, wood trays, baffle box over the right tray, clock and score cards at left, tea glasses and water bottles at the frame edges. 4 labeled, including a blue bar position (600s). 4 quarantined for arm or hand occlusion, one of them mid move with an isolated checker.
4. bPJNa7LZCIc, Nordic Open 2017 Championship Final Part 1, Danish Backgammon Federation channel, 1280x720. Red field, white and navy points, white vs red checkers, black case frame with side trays, player insets left. The red field with red checkers is another camouflage pairing, and the 2017 stream is visibly softer than the 2026 broadcasts. 3 labeled, including two white bar positions (2000s, 3000s) and one inferred white borne off 1 (2000s). 5 quarantined: break screen, 3 hand or arm occlusions, and an endgame frame (8000s) where a dice cup occludes the top of the red stack on point 14 so the stack count and borne off split are uncertain.

Attempted and rejected or fully quarantined, still recorded in the manifest so the provenance is complete:

5. j7k3t_ns6Rk, Istanbul Grand Bazaar casual game, Backgammon Galaxy channel, 1920x1080. Handheld tilted views of a dark inlaid wood tavla board, light vs dark checkers. This was the phone style diversity attempt. All 5 extracted frames are quarantined: the board is small, tilted, or partly occluded by players, and the closest frame (1000s) has the board rotated 90 degrees with the top edge cropped and edge rows that may be borne off storage, so point assignment would be guessing. Zero labeled frames from this source.
6. -rIJCgCmAZM, UKBGF Women's Championship 2026 final: probe frame is a digital board screen capture, not a physical board. Rejected.
7. 7vuym0tIWCU, UKBGF Intermediate Doubles final: probe frame is an online meeting screen with no board. Rejected.
8. CJJ_aQEBufE, UBC 2026 Contender Istanbul final: probe frame is a player camera with a small digital position inset, physical board not readable. Rejected at the probe timestamp; other segments of this long broadcast may show the board, but that was not pursued once 4 clean sources were in hand.

## Diversity notes

New board and color combinations against the existing 14 sources: emerald checkers on a green felt field with red and white points (Primo), red checkers on a red field with navy and white points at 2017 stream quality (Nordic), blue checkers on a dark wood field with a baffle box and score cards (Turkish 2019), and cream vs black marbled checkers on a tan field with a clock inside the tray (Danish). Venues and federations are also new: Denmark, Miami Beach, Turkey, and a 2017 Nordic final. Position diversity includes 5 bar positions across 4 sources, an opening setup, and 2 inferred borne off rows. What this batch does not add is a labeled tilted or phone photo frame: the one casual handheld source could not be labeled without guessing, and that gap remains open for a future iteration.

## Labeling confidence and method

Every candidate was counted stack by stack at full frame or enlarged crop. Bottom right stack groups on the Danish board got dedicated zoom checks after a first pass miscounted a column there; the corrected counts are what is in labels-additions.jsonl, and the working notes file records the corrections. A frame was labeled only when every checker column and count was certain and the totals reconciled 15/15, with borne off by remainder only when the bar state was visible and the board count was certain (2 rows, flagged borne_off_inferred true: n4vUXc_UE6k 8000s cream 2, bPJNa7LZCIc 2000s white 1). The Primo 8000s cup frame is the one judgment call: it is included because all 30 checkers are visible outside the occluded area, and the note on the row says so explicitly, so the coordinator can drop it from a strict clean subset if desired. Corners are playing field corners estimated per source from the fixed camera geometry and reused across that source frames, approximate within roughly 10 to 20 px, matching the iter5 convention.

## Verification

Script output saved in verify-output.txt. Every labeled addition reconciles 15/15, every frame path exists, no addition duplicates a source and timestamp already labeled, all 8 probed source ids are absent from the existing manifest, and neither additions file contains an em dash:

```
labeled 15 sources ['GmqfY2a1qjU', 'QpmQhMLfMMA', 'bPJNa7LZCIc', 'n4vUXc_UE6k']
quarantined 26 sources ['-rIJCgCmAZM', '7vuym0tIWCU', 'CJJ_aQEBufE', 'GmqfY2a1qjU', 'QpmQhMLfMMA', 'bPJNa7LZCIc', 'j7k3t_ns6Rk', 'n4vUXc_UE6k']
manifest rows 49 Counter({'frame': 41, 'source': 8})
borne_off_inferred rows [('n4vUXc_UE6k', 8000), ('bPJNa7LZCIc', 2000)]
ALL RECONCILE 15/15
```

## Blockers and schema questions for the coordinator

- labels-additions.jsonl contains both labeled rows (15, same schema as real-eval-labels.jsonl labeled rows, iteration 6) and quarantined rows (26, same schema as existing quarantined rows: status, source_id, frame_path, timestamp_in_video_s, reason). Iter5 additions were labeled only, so flagging this shape change: split or merge as preferred. Quarantine reasons are also duplicated into manifest-additions.jsonl frame notes.
- The Istanbul frame raises an orientation schema question for future tilted data: the board is rotated 90 degrees in image space, and the current convention (point 1 at image bottom right, axis aligned corners) has no field for board rotation. It is quarantined rather than forced into the schema. If rotated phone photos are wanted later, decide whether board_corners_px may be given in canonical board order (rotated quad) or whether an orientation field should be added.
- Corners are per source estimates, not per frame fits. All 4 labeled sources have fixed overhead cameras, so this matches iter5 practice, but a corner refit pass could tighten them.
- No labeled tilted or phone photo frames were obtained. The casual handheld source found was not labelable at the sampled timestamps. A future data pass could sample that video more densely for a closeup segment, or look for CC licensed still photos of casual games.
- Two labeled rows have inferred borne off and one has a dice cup occlusion with proof by totals. All three are flagged in their notes or borne_off_inferred so a strict headline subset can exclude them.

## Outputs

- labels-additions.jsonl: 41 rows, 15 labeled and 26 quarantined, iteration 6.
- manifest-additions.jsonl: 49 rows, 8 new source rows and 41 frame rows with URL, timestamp, license, board description, extraction method, resolution, and labeled or quarantined status.
- report.md: this file.
- verify-output.txt: full verification script output.
- build_additions.py and fetch.py: the extraction and additions build scripts, kept for reproducibility. working-notes.txt: raw counting notes including corrections.
- New frames local only in data/n4vUXc_UE6k/, data/QpmQhMLfMMA/, data/GmqfY2a1qjU/, data/bPJNa7LZCIc/, data/j7k3t_ns6Rk/, data/-rIJCgCmAZM/, data/7vuym0tIWCU/, data/CJJ_aQEBufE/. Nothing pushed, nothing committed.
