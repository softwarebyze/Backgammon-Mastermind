# Iteration 13 data: new pristine sources and first evaluation

## Honesty flags

- Labels and manual corners were frozen by `build_additions.py` before the first evaluation. Labels file MD5: `1e55f920f7d7066d619119f6070952ab`.
- This was the first evaluation of the current candidate on these sources. The sources are thereafter honest-check only. They must not be used for training, tuning, or selection.
- Candidate: v10 point head plus bar head F2e2a275 plus bar DP. One first evaluation only, manual and auto corner cells.
- Pristine25 was not re-evaluated. Expanded94 is partly development-set and was excluded; no expanded94 number is quoted here as held-out accuracy.
- Split is by source. Labels came from the physical board only; digital insets, clocks, score, pip counts, and analysis panels were not used.
- Uncertain frames were quarantined, never guessed. Every labeled frame reconciles to 15 and 15 including bar and borne off.
- Downloaded frames stay local in `iter13-data/frames-local/`. They must never be committed or redistributed. License is unknown, local eval only, for every source.
- Mandatory Board/Photo human review is retained. Decline threshold 0.6; exact means all 24 points plus both bar counts.
- Canonical labels, manifest, checkpoint, and PR body were not edited. These are proposed additions for coordinator merge.

## Sources

| Source | Video | Board | Colors (positive / negative) | Labeled | Quarantined |
|---|---|---|---|---:|---:|
| Turkish TTB 2024 Super Final | INBl6hpapu0, Tavla TV | tan field, red and black points, sunlight shadow diagonal | blue / black | 9 | 5 |
| Newcastle NEBA club night | JaPAxKShNsg, Kingstar1875 | green field, orange and white points, genuinely tilted diagonal club camera, manual quad | white / black | 6 | 10 |
| Greek Grand Prix | NSeAeVS31kQ, Mochy Backgammon | cream field, mauve and gold points, analysis panel ignored | cream / purple | 8 | 6 |
| FM Super Final 2019 | xfa81hCeKRM, FM Backgammon Organization | dark wood field, white and black points | white / blue | 9 | 6 |
| Wisconsin Championship 2026 | k2zW4A00C2c, U.S. Backgammon Federation - USBGF | purple field, white and black points | cream / pink | 6 | 1 |
| NY Metropolitan | IE3kj5dPiOw, Mochy Backgammon | grey field, red and black points, red vs black checkers, strong glare | red / black, sign ambiguous | 0 | 10 |
| Sochi Cup | NwB5IsCA8Cw, Russian sports nardy league channel | black field, tilted room camera, board long axis vertical, 480p | red / green, not labeled | 0 | 6 |

Totals: 38 labeled frames from 5 new labeled sources, 44 quarantined frames, 7 proposed manifest sources (5 labeled plus 2 quarantined-only). All 82 fetched frame files are accounted for exactly once. Failed frame extractions with no file are not counted as quarantined.

Projected totals if the coordinator merges the additions: 259 labeled frames (221 plus 38), 56 labeled sources (51 plus 5), 306 quarantined frames (262 plus 44).

## Quarantine decisions worth noting

- NY Metropolitan red-on-grey was the direct target for the Gibraltar weak theme. Two frames reconciled exactly by totals, but the red vs black median luminance gap was negative (red median Y709 49.9 vs black 51.5) and glare whitens some far home checkers, so the sign is ambiguous under the positive-is-lighter convention. All 10 NY frames are quarantined rather than labeled with an arbitrary sign. This is evidence about the theme, not a labeled source.
- Sochi Cup: 480p tilted room view, exact stack counts and bar or borne-off splits could not be reconciled without guessing, and the channel suggests nardy, so variant structure was not assumed. All 6 frames quarantined.
- FM 1750s: white totals did not reconcile uniquely, quarantined instead of guessing a home stack count.
- Newcastle 900s: ambiguous overlapping white count at point 13, quarantined.
- Remaining quarantines are hand, arm, cup, or sign occlusion, mostly mid-move.

## Corners, bar, borne off

- Manual inner field corners from tick grid overlays for every labeled source. Newcastle uses a genuine quad: [[175,70],[700,125],[685,590],[165,635]] at 872x720, verified with a homography tick overlay so column lines pass through checker centers. Column labels were re-derived from that overlay before freezing.
- Corner accuracy is roughly 10 to 20 px for the overhead broadcast sources and somewhat worse for Newcastle under perspective. Corners are estimates, not exact.
- Bar coverage: 8 labeled frames have a nonzero bar. Turkish 2, Greek 2, FM 2, Wisconsin 2. Newcastle labeled frames have empty bars.
- Borne off inferred by remainder in 6 labeled frames: FM 1050, 1100, 1150, 1850, 2050 and Wisconsin 3600. Greek 2100 and FM 1200 borne off counts are visible in the tray and not inferred.

## Sign evidence

Method: median RGB of a center disk on the first checker of every occupied point in every labeled frame, bilinear quad position, Rec709 Y. Positive is the higher luminance set in every labeled source.

| Source | Positive median Y709 (n) | Negative median Y709 (n) | Gap |
|---|---|---|---:|
| INBl6hpapu0 blue vs black | 79.9 | 8.7 | 71.2 |
| JaPAxKShNsg white vs black | 124.5 | 96.9 | 27.5 |
| NSeAeVS31kQ cream vs purple | 188.0 | 40.4 | 147.6 |
| xfa81hCeKRM white vs blue | 224.5 | 125.7 | 98.8 |
| k2zW4A00C2c cream vs pink | 174.9 | 72.2 | 102.7 |

Sample ranges are wide where disks catch shadow, rims, or field (Turkish sunlight shadow, Newcastle marbled checkers, FM blue highlights). Medians separate cleanly in all five labeled sources. Full per-frame samples are in `sign-evidence-iter13.json`. NY failed this check and was quarantined, see above.

## First evaluation results

Candidate v10 point head plus bar F2e2a275 plus bar DP, 38 frames, 5 sources.

| Cell | Exact | Per-point | Mean corrections | Empty acc | Occupied acc | Bar nonzero | Bar false pos | Decline | Confident wrong |
|---|---|---|---|---|---|---|---|---|---|
| Manual corners | 1/38 | 69.4% | 7.55 | 89.2% | 50.5% | 2/8 | 2 | 100% | 0 |
| Auto corners | 0/38 | 68.1% | 7.79 | 87.6% | 49.5% | 4/8 | 1 | 100% | 0 |

Macro per-point: manual 70.7%, auto 67.8%. LOSO macro per-point range manual 67.5% to 74.8%, auto 64.1% to 73.6%.

Per source, manual then auto per-point and occupied accuracy:

| Source | Manual pp / occ | Auto pp / occ | Note |
|---|---|---|---|
| INBl6hpapu0 Turkish | 63.9% / 36.3% | 65.7% / 38.1% | sunlight shadow, blue vs black, occupied accuracy is the weak spot |
| JaPAxKShNsg Newcastle tilt | 70.1% / 69.2% | 44.4% / 35.9% | manual quad works, auto corner detector fails on the diagonal club board |
| NSeAeVS31kQ Greek | 81.8% / 64.3% | 82.3% / 65.3% | cream on cream field still reads comparatively well |
| k2zW4A00C2c Wisconsin | 83.3% / 66.7% | 81.9% / 65.3% | purple field, cream vs pink, only exact frame is here, manual |
| xfa81hCeKRM FM wood | 54.2% / 28.3% | 64.4% / 46.2% | dark wood field, white vs blue, weakest manual cell; auto corners beat manual here, so manual corner placement may be part of the gap |

## Weak themes

- Tilt: Newcastle manual occupied 69.2% shows the model can read a genuinely tilted board with a good quad, but auto corners collapse to 44.4% per-point. Corner detection on diagonal club boards is the bottleneck, consistent with the London tilt theme.
- Low contrast and shadow: Turkish blue vs black under a sunlight shadow diagonal has occupied accuracy 36.3% manual, and FM white vs blue on dark wood has 28.3% manual. Occupied stacks, not empty points, drive the errors. Sign flips total 67 of 912 point cells manual.
- Red-on-grey: NY could not be labeled honestly because red and black luminance medians overlap under glare. The Gibraltar red-on-grey weakness likely includes a sign ambiguity component, not only stack counting.
- Bar: 2 of 8 nonzero bars correct manual, 4 of 8 auto. Bar remains weak on new boards.
- Decline rate is 100% at threshold 0.6 in both cells, with zero confident-wrong. The candidate is honest about uncertainty on these boards but not yet accurate enough to accept.

## Schema match

Verified programmatically: every additions row key set, in order, exists in the canonical files. Labeled rows (38), quarantined rows (44), manifest source rows (7), and manifest frame rows (82) all match canonical key sets exactly. Iteration field is 13. Board type distinguishes broadcast, club handheld, and room view tilted in the existing `board_type` field.

## Files

- `labels-additions-iter13.jsonl` (82 rows: 38 labeled, 44 quarantined)
- `manifest-additions-iter13.jsonl` (89 rows: 7 sources, 82 frames, URL, timestamp, license, board type)
- `sign-evidence-iter13.json`
- `metrics-pristine-iter13-first-eval.json`
- `per-frame-barF2-bardp-manual-pristine-iter13.jsonl`
- `per-frame-barF2-bardp-auto-pristine-iter13.jsonl`
- `auto-corners-pristine-iter13.json`
- `build_additions.py`, `eval_pristine_iter13.py`, plus search, fetch, contact, ticks, and crops helpers
- `frames-local/` and `overlays/` stay local only, never committed

## Coordinator decisions needed

- Merge or hold the proposed additions. If merged, keep all 5 labeled sources held out as honest-check only.
- Decide whether the 2 quarantined-only sources (NY, Sochi) belong in the canonical manifest as provenance, or stay held out. They carry no labels either way.
- FM manual corners may deserve a refit pass in a future iteration, but not tuned against these first-eval predictions.
