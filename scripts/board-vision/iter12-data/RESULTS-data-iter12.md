# Iteration 12 data: 5 new pristine sources, 25 labeled, honest first evaluation

Worker 4, iteration 12. Canonical checkpoint, labels, manifest and PR were
not edited. Proposed additions are separate files for coordinator merge.
Downloaded frames are local only under `data/` and must never be committed
or redistributed. Mandatory Board/Photo human review is retained. Never merge.

## Honesty flags, read first

- This is an honest first evaluation. Labels and manual corners for the 5
  new sources were frozen by `build_additions.py` before
  `eval_pristine25.py` was run. Labels file MD5
  `85a1a2d5184f52a37a7a9bc7c81a5488` is recorded in the metrics JSON and
  matches the frozen file. No training, tuning, threshold choice or model
  selection used these frames.
- Training workers must not use these 5 sources, for training, tuning or
  selection, until the coordinator decides their held-out status is spent.
  They are the newest pristine sources.
- Expanded94 is a development set in part. It is not part of this first
  evaluation and its numbers must not be quoted as held-out accuracy.
- Split held out by source video, board and session, never by frame.
- Labels were read from the physical board only. Digital insets, analysis
  panels, move lists, clocks, score and pip counts were not used.
  Uncertain frames were quarantined, never guessed.
- Venice was the iter11 probed unlabeled reserve. One probe frame at 2400s
  had been viewed in iter11 with no labels made. It is labeled here as part
  of this batch, still before any evaluation of it.

## New pristine sources

All 5 boards, color pairs and venues are absent from the current 46 labeled
sources. One stream per event was used, same-event alternate streams were
not counted as independent sources.

| Source | Event and provenance | Board appearance | Positive vs negative | Labeled | Quarantined |
|---|---|---|---|---:|---:|
| `T-_1xpVOXms` | World Team Championship Venice 2022 final, Italy vs Japan, 8389s | cream field, red and black points, silver rimmed checkers | white vs black | 6 | 2 |
| `VjDNadO2Xgk` | 28e Championnat de France, day 3 semifinal and final, Federation Francaise de Backgammon, 23976s | teal green field, white and black points, Backgammon.com logos | pearl white vs dark marbled grey black | 3 | 12 |
| `OT5imaZYvG8` | Gibraltar Backgammon Championship 2020, semifinals and final, 29908s | grey field, red and black points, Gibraltar logos | pearl white vs red marbled | 5 | 6 |
| `R5xksjxx0GY` | Bucharest Backgammon Open 2026, BG Academy, 3595s | tan field, red and brown points, crocodile texture frame | pearl white vs dark brown | 5 | 5 |
| `3ghuL-KgeJY` | London Tournament Players Championship 2025 final, UK Backgammon Federation, 4626s | dark green black field, cream points, wide angle tilted overhead with barrel distortion | white vs black, pale rims | 6 | 2 |
| Total | 5 sources |  |  | 25 | 27 |

London is the tilted labeling case in this batch. The camera is a wide
angle tilted overhead with visible barrel distortion, manual corners are a
quad, and every labeled position reconciles to 15 and 15 including bar.
Tick lines through checker centers in `overlays/` are approximate under
barrel distortion, corner accuracy is worse than the rectilinear sources,
about 10 to 25 px.

Probed but not adopted, one frame each viewed, no labels made, none in the
proposed manifest additions: Irish Open `WOYtX4dX1hA`, Polish Championship
`o57zB8ZAxpo`, Canada Championship `y2rgL9gv3mI` and Helsinki monthly
`bakBguDBVm0` are digital boards, not physical. Athens `bG-n41zS19g` is a
Greek portes variant with messy stacks. Sofia `GaGrd79meic` probe frame was
a room shot. Austrian Open `ZWW9wjDFaFY`, Belgian `HCH34vhIeNQ` and Georgian
`nLaGKHM4nsg` extraction failed with ffmpeg errors, as did Venice 600s,
London 900s, France 4500s and Bucharest 2700s. Failed extractions are not
quarantined frames and are not in the additions.

## Labels, corners, bar and borne off

Exact labels cover all 24 points plus both bar counts. Every labeled row
asserts 15 positive and 15 negative including bar and borne off in
`build_additions.py`. Manual inner-field corners, TL TR BR BL, from tick
grid overlays in `overlays/`, tick lines through checker and point centers
and the green line on the bar spine:

- Venice `T-_1xpVOXms`: [[318,42],[1328,42],[1328,990],[318,990]]
- France `VjDNadO2Xgk`: [[300,118],[1262,118],[1262,958],[300,958]]
- Gibraltar `OT5imaZYvG8` semifinal segment: [[315,185],[1150,185],[1150,885],[315,885]];
  final segment frames 18000s and 27000s: [[318,158],[1142,158],[1142,842],[318,842]]
- Bucharest `R5xksjxx0GY`: [[295,105],[875,105],[875,665],[295,665]]
- London `3ghuL-KgeJY` tilted quad: [[272,100],[882,90],[888,645],[258,638]]

Corner accuracy is about 5 to 15 px by tick alignment on the rectilinear
sources, worse on London as noted above. Framing was fixed within each
adopted stream segment. Break cards, room shots, title cards and hand
occluded frames were quarantined with reasons in the proposed labels file.
France 8100s has a paper sheet over the board center, but all stacks are
visible and the position totals exactly 15 and 15 with bar empty, so no
checker can be hidden under the paper. France 9000s was quarantined
because the same paper makes the bar and borne off split ambiguous there.

Bar coverage: 4 of 25 labeled frames have a nonzero bar, Venice 1200s and
6600s negative 1 each, London 1800s and 3600s positive 2 each. No frame
has both sides on the bar.

Borne off inferred by remainder, bar visibly accounted for, in 4 frames:
Venice 7800s negative 5, Gibraltar 1800s positive 13 and negative 10 in a
bearoff race, Gibraltar 9000s positive 1, Gibraltar 27000s negative 3.
All other labeled frames total 15 and 15 on points plus bar with borne
off 0 and 0.

If the coordinator merges the additions: 221 labeled real frames, 51
labeled sources, 257 quarantined frames. That projection is arithmetic
only, canonical files were not touched here.

## Sign verification, pixel luminance evidence

Convention `positive_is_lighter` in every row. Method in
`build_additions.py`: median RGB of a center disk, radius 10 px at 1080p
and 7 px at 720p, on the first checker of every occupied point in every
labeled frame, bilinear quad position so London is sampled on its tilted
quad, Rec709 Y, center sampling avoids rims and printed logos. Full
per-frame samples are in `sign-evidence-iter12.json`.

| Source | Positive median Y709 (n) | Negative median Y709 (n) | Gap |
|---|---|---|---:|
| Venice white vs black | 185.58 (40) | 15.14 (37) | 170.44 |
| France pearl white vs dark marbled | 245.79 (13) | 81.33 (12) | 164.46 |
| Gibraltar pearl white vs red | 229.69 (28) | 79.54 (31) | 150.15 |
| Bucharest pearl white vs dark brown | 141.70 (31) | 16.84 (33) | 124.86 |
| London white vs black | 141.51 (37) | 19.91 (39) | 121.60 |

No close pair in this batch. Every median gap is above 120 Y709 points.
Sample ranges overlap at the extremes on Gibraltar and London from
specular red highlights, pale rims and barrel distortion sampling near
stack edges, but medians are far apart and sign is unambiguous. Positive
color name white is also in the harness light set, and the eval takes
sign from verified `positive_is_lighter` regardless.

## Frozen first evaluation, v10 plus bar DP

Model `iter10-train/model_v10.npz`, inference
`iter10-train/sim-prototype-v10/inference_v10.py`, candidate bar DP single
observation, gamma 2.0, optional slack off, decline threshold 0.6, exact
means all 24 points plus both bar counts. Model and labels MD5 are recorded
in the metrics JSON. Auto corners from `iter4-corners/corner_detect_v4.py`,
saved in `auto-corners-pristine-iter12.json`.

| Cell | Exact | Per-point | Corrections | Empty | Occupied | Bar nonzero | Bar FP | Decline | Confident-wrong |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Manual corners | 4/25 | 78.2% | 5.36 | 94.3% | 62.1% | 1/4 | 0 | 100% | 0 |
| Auto corners | 4/25 | 74.0% | 6.44 | 91.3% | 56.8% | 0/4 | 1 | 100% | 0 |

Macro per-point is 79.1% manual and 75.1% auto. Leave-one-source-out macro
per-point ranges 74.3% to 82.2% manual and 72.3% to 78.8% auto. Sign flips
are 23 manual and 26 auto across 25 frames.

Per source, manual then auto:

| Source | Manual exact, per-point, corrections, occupied | Auto exact, per-point, corrections, occupied |
|---|---|---|
| Venice | 0/6, 78.5%, 5.50, 61.0% | 0/6, 80.6%, 5.00, 63.6% |
| France | 0/3, 84.7%, 3.67, 56.0% | 0/3, 84.7%, 3.67, 64.0% |
| Gibraltar | 0/5, 66.7%, 8.00, 39.0% | 0/5, 63.3%, 8.80, 33.9% |
| Bucharest | 4/5, 98.3%, 0.40, 96.9% | 4/5, 86.7%, 3.20, 81.2% |
| London tilted | 0/6, 67.4%, 8.00, 53.9% | 0/6, 60.4%, 10.00, 44.7% |

Reading, without tuning on these frames. All 4 exact boards in both cells
are Bucharest, which is near perfect under manual corners at 98.3%
per-point and 0.40 corrections, and auto corners cost it 11.6 points of
per-point accuracy while keeping the same exact count. No other source
lands an exact board. Gibraltar is the weakest occupied reader at 39.0%
manual, red marbled checkers on a grey field with red points, and London
tilted wide angle is next at 67.4% manual and 60.4% auto, so tilt and
barrel distortion still cost heavily even with manual quad corners. Venice
auto corners slightly beat manual, France is flat, and overall auto loses
4.2 points of per-point accuracy and adds the only bar false positive.
Bar nonzero is 1/4 manual, one London positive 2 frame, and 0/4 auto, with
both Venice negative bar checkers missed in both cells. Decline is still
100% and confident-wrong is 0. Nothing here supports relaxing mandatory
review or the decline rule. Against pristine22 iter11 auto at 2/22, 78.6%
per-point and 5.27 corrections, this batch is harder in aggregate, driven
by Gibraltar and tilted London, while Bucharest shows the same model can
be near exact on a clean tan board with manual corners.

## Files

- `RESULTS-data-iter12.md`, this report.
- `labels-additions-iter12.jsonl`, 25 labeled and 27 quarantined proposed rows.
- `manifest-additions-iter12.jsonl`, 5 source rows and 52 frame rows.
- `sign-evidence-iter12.json`, per-checker luminance evidence.
- `metrics-v10-pristine25-first-eval.json`, frozen first evaluation metrics.
- `per-frame-v10-bardp-manual-pristine25.jsonl` and
  `per-frame-v10-bardp-auto-pristine25.jsonl`, predictions against truth.
- `auto-corners-pristine-iter12.json`, detector corners used in the auto cell.
- `build_additions.py`, label freeze, totals asserts and sign evidence.
- `eval_pristine25.py`, frozen first evaluation runner.
- `fetch.py`, `make_crops.py`, `london_crops.py`, `contact.py`, `overlays/`,
  extraction and tick grid crops.

## Coordinator decisions needed

1. Merge or hold the proposed label and manifest additions. If merged,
   totals become 221 labeled, 51 sources, 257 quarantined.
2. Keep these 5 sources held out. Training workers must not use them until
   their held-out status is explicitly spent. This includes Venice, whose
   reserve status is now spent into this pristine batch, not into training.
3. Note Gibraltar red on grey and London tilted as the two failure modes
   this batch adds. Any fix must be selected without using these frames.
