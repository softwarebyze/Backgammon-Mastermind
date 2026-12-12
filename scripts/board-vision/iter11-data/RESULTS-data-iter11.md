# Iteration 11 data: 5 new pristine sources, 22 labeled, honest first evaluation

Worker 4, iteration 11. Canonical checkpoint, labels, manifest and PR were
not edited. Proposed additions are separate files for coordinator merge.
Downloaded frames are local only under `data/` and must never be committed
or redistributed. Mandatory Board/Photo human review is retained. Never merge.

## Honesty flags, read first

- This is an honest first evaluation. Labels and manual corners for the 5
  new sources were frozen by `build_additions.py` before
  `eval_pristine22.py` was run. No training, tuning, threshold choice or
  model selection used these frames.
- Training workers must not use these 5 sources, for training, tuning or
  selection, until the coordinator decides their held-out status is spent.
- Expanded94 is a development set in part. It is not part of this first
  evaluation and its numbers must not be quoted as held-out accuracy.
- Split held out by source video, board and session, never by frame.
- Labels were read from the physical board only. Digital insets, analysis
  panels, move lists, clocks, score and pip counts were not used.
  Uncertain frames were quarantined, never guessed.

## New pristine sources

All 5 boards, color pairs and venues are absent from the current 37 labeled
sources. One stream per event was used, same-event alternate streams were
not counted as independent sources.

| Source | Event and provenance | Board appearance | Positive vs negative | Labeled | Quarantined |
|---|---|---|---|---:|---:|
| `tFaiykSfdDc` | Day 3: 2026 Atlanta Classic, Main Event Finals, U.S. Backgammon Federation, 21275s | black field, red and pale blue points, silver rimmed checkers, light blue trays | white pale cyan vs orange salmon | 4 | 4 |
| `u5WTdp-ocs8` | 2025 Cherry Blossom Championship Finals Day 5, U.S. Backgammon Federation, 20631s | black field, green and yellow points, Gammon Stuff logos | white cream vs red marbled | 5 | 3 |
| `lfNwFaHHJJA` | Boston Open 2026 finals and Open rounds 7 to 9, Backgammon Galaxy, 32501s | black field, orange and teal points | white vs black dark grey | 4 | 4 |
| `VXyb8EFtPTQ` | Oasis 2026 VIP Bonanza final, Mochy Backgammon, 7090s | cream field, rust and grey points, Hard Rock logos | white vs burgundy purple marbled | 5 | 4 |
| `d9osKFbHtVA` | Merit Open 2026, Mochy Backgammon, 11185s | cream field, blue and tan points, Merit Park logos, embossed checkers | red vs black | 4 | 5 |
| Total | 5 sources |  |  | 22 | 20 |

Merit is a new venue and board. It is in Cyprus, and a Cyprus Open source
already exists, but the board appearance is clearly different: cream field
with blue and tan points and red versus black embossed checkers, against
tan wood with yellow versus black in the existing Cyprus source.

Probed but not adopted: Australian Championships `RgpswdJGf6E` at 7200s
(scattered checkers, cups on the field, messy stacks) and Venice World Team
Championship `T-_1xpVOXms` at 2400s (clean board, held in reserve). One
frame each was viewed, no labels were made, and neither is in the proposed
manifest additions. Finnish Championship `u8CpK4xNv2o` extraction failed
twice with an ffmpeg error. Atlanta 18000s and Cherry Blossom 3600s
extraction also failed, the latter with a YouTube bot check. Failed
extractions are not quarantined frames and are not in the additions.

## Labels, corners, bar and borne off

Exact labels cover all 24 points plus both bar counts. Every labeled row
asserts 15 positive and 15 negative including bar and borne off in
`build_additions.py`. Manual inner-field corners, TL TR BR BL, from tick
grid overlays in `overlays/`, tick lines through checker and point centers
and the green line on the bar spine:

- Atlanta `tFaiykSfdDc`: [[188,48],[1192,48],[1192,1042],[188,1042]]
- Cherry Blossom `u5WTdp-ocs8`: [[355,130],[1160,130],[1160,935],[355,935]]
- Boston `lfNwFaHHJJA`: [[640,145],[1655,145],[1655,985],[640,985]]
- Oasis `VXyb8EFtPTQ`: [[695,160],[1615,160],[1615,1015],[695,1015]]
- Merit `d9osKFbHtVA`: [[640,90],[1710,90],[1710,990],[640,990]]

Corner accuracy is about 5 to 15 px by tick alignment. Framing was fixed
within each adopted stream segment. Alternate segments, break cards, room
shots, interviews and hand occluded frames were quarantined with reasons
in the proposed labels file.

Bar coverage: 4 of 22 labeled frames have a nonzero bar, Atlanta 7200s
positive 1, Boston 10800s positive 1, Cherry Blossom 19800s negative 1,
Oasis 3000s negative 1. No frame has both sides on the bar.

Borne off inferred by remainder, bar visibly accounted for, in 3 frames:
Atlanta 19800s positive 10 and negative 3 in a bearoff race, Boston 10800s
negative 2, Merit 6300s positive 1. All other labeled frames total 15 and
15 on points plus bar with borne off 0 and 0.

If the coordinator merges the additions: 192 labeled real frames, 42
labeled sources, 214 quarantined frames. That projection is arithmetic
only, canonical files were not touched here.

## Sign verification, pixel luminance evidence

Convention `positive_is_lighter` in every row. Method in
`build_additions.py`: median RGB of a radius 10 px center disk on the first
checker of every occupied point in every labeled frame, Rec709 Y, center
sampling avoids silver rims, specular edges and printed logos. Full
per-frame samples are in `sign-evidence-iter11.json`.

| Source | Positive median Y709 (n) | Negative median Y709 (n) | Gap |
|---|---|---|---:|
| Atlanta white vs orange | 229.27 (16) | 163.15 (19) | 66.12 |
| Cherry Blossom white vs red | 227.16 (34) | 104.62 (33) | 122.54 |
| Boston white vs black | 253.78 (22) | 73.57 (24) | 180.21 |
| Oasis white vs burgundy | 201.56 (34) | 87.80 (35) | 113.76 |
| Merit red vs black | 90.60 (28) | 44.91 (27) | 45.69 |

No close pair in this batch. The smallest median gap is Merit red versus
black at 45.69 Y709 points, far above the Belgrade grey brown gap of about
5 to 8. Cherry Blossom sample ranges overlap at the extremes from specular
red highlights and shadowed white centers, but medians are 122.54 apart.
Positive color names white and red are also in the harness light set, and
the eval takes sign from verified `positive_is_lighter` regardless.

## Frozen first evaluation, v10 plus bar DP

Model `iter10-train/model_v10.npz`, inference
`iter10-train/sim-prototype-v10/inference_v10.py`, candidate bar DP single
observation, gamma 2.0, optional slack off, decline threshold 0.6, exact
means all 24 points plus both bar counts. Model and labels MD5 are recorded
in the metrics JSON. Auto corners from `iter4-corners/corner_detect_v4.py`,
saved in `auto-corners-pristine-iter11.json`.

| Cell | Exact | Per-point | Corrections | Empty | Occupied | Bar nonzero | Bar FP | Decline | Confident-wrong |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Manual corners | 2/22 | 80.3% | 4.86 | 100.0% | 61.8% | 1/4 | 0 | 100% | 0 |
| Auto corners | 2/22 | 78.6% | 5.27 | 100.0% | 58.5% | 1/4 | 0 | 100% | 0 |

Macro per-point is 80.7% manual and 79.0% auto. Leave-one-source-out macro
per-point ranges 77.2% to 83.6% manual and 75.8% to 83.1% auto. Sign flips
are 17 manual and 18 auto across 22 frames.

Per source, manual then auto:

| Source | Manual exact, per-point, corrections, occupied | Auto exact, per-point, corrections, occupied |
|---|---|---|
| Atlanta | 0/4, 87.5%, 3.25, 65.7% | 2/4, 91.7%, 2.25, 77.1% |
| Cherry Blossom | 0/5, 82.5%, 4.40, 68.7% | 0/5, 80.8%, 4.80, 65.7% |
| Boston | 2/4, 94.8%, 1.25, 89.1% | 0/4, 90.6%, 2.25, 80.4% |
| Oasis | 0/5, 69.2%, 7.60, 46.4% | 0/5, 69.2%, 7.60, 46.4% |
| Merit | 0/4, 69.8%, 7.25, 47.3% | 0/4, 62.5%, 9.00, 34.5% |

Reading, without tuning on these frames. This batch is materially better
than pristine13 iter10 auto at 0/13 and 65.4% per-point, and empty points
are read perfectly in both cells with zero bar false positives and zero
confident-wrong. The failure mode is occupied stacks: 61.8% manual and
58.5% auto, far from the 98% per-point target, and decline is still 100%.
Boston black field with white versus black is near usable. Atlanta auto
corners beat manual here and produced both auto exact boards, while Boston
manual produced both manual exact boards, so corner source swaps which
frames land exact without changing the total. Auto corner distance from
manual is small on Oasis and Merit, about 2 to 18 px, yet those two cream
field logo boards are the weakest, so their errors are color and height
reading, not geometry. Cherry Blossom carries most sign flips, red and
white on green and yellow points. Bar nonzero is 1/4 in both cells, the
Boston positive bar frame, with the other three bar checkers missed and no
false positives. Nothing here supports relaxing mandatory review or the
decline rule.

## Corner refits and label corrections for existing weak sources

No corner refits are proposed and no label corrections are proposed.
Geometry only review in `corner-refit-review-iter11.json`: Belgrade
`qqtPfwSsb0c` and Arabian `XQmuMnjjR90` tick overlays show ticks through
checker and point centers in all 12 columns with the bar line on the spine
center, so their manual corners are geometrically sound and their weakness
is checker color and height reading. Refitting them to chase model score
on labeled frames would contaminate honesty and is not justified. No sign
evidence refuting existing labels was found. The Africa green positive
correction from iter10 stands.

## Files

- `RESULTS-data-iter11.md`, this report.
- `labels-additions-iter11.jsonl`, 22 labeled and 20 quarantined proposed rows.
- `manifest-additions-iter11.jsonl`, 5 source rows and 42 frame rows.
- `sign-evidence-iter11.json`, per-checker luminance evidence.
- `metrics-v10-pristine22-first-eval.json`, frozen first evaluation metrics.
- `per-frame-v10-bardp-manual-pristine22.jsonl` and
  `per-frame-v10-bardp-auto-pristine22.jsonl`, predictions against truth.
- `auto-corners-pristine-iter11.json`, detector corners used in the auto cell.
- `corner-refit-review-iter11.json`, geometry only refit review, no changes.
- `build_additions.py`, label freeze, totals asserts and sign evidence.
- `eval_pristine22.py`, frozen first evaluation runner.
- `fetch.py`, `make_crops.py`, `overlays/`, extraction and tick grid crops.

## Coordinator decisions needed

1. Merge or hold the proposed label and manifest additions. If merged,
   totals become 192 labeled, 42 sources, 214 quarantined.
2. Keep these 5 sources held out. Training workers must not use them until
   their held-out status is explicitly spent.
3. Decide whether Venice `T-_1xpVOXms` stays in reserve as a future
   pristine source. One probe frame was viewed and no labels were made.
