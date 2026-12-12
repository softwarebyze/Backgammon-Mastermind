# Iteration 15 data workstream results

## Honesty flags

- Six new pristine sources, none in the canonical manifest before this run. Checked against `hidden_files/data-manifest.jsonl` in `build_additions.py`.
- Labels read stack by stack from the physical board only, on tick grid crops. Digital insets, clocks, score, pip counts, analysis panels and move lists were not used. Two digital board candidates found in search were rejected and their probe frames deleted, not recorded as sources.
- Exact positions only when certain: 24 points plus bar plus borne off, totals forced to 15 and 15. Uncertain frames quarantined, never guessed.
- Labels and corners frozen by `build_additions.py` before evaluation. Labels MD5 `f88fea2fe2a97e37b393c7cf019f6b2d`, manifest MD5 `e649896d38c64b70ae85eda93a1bbcd3`, sign evidence MD5 `904ecc0176dd7ff7cfcfa98bd310a1a2`, corners MD5 `a743c6387d54cea253323b8cfdfe41f2`. No label or corner changed after seeing evaluation results. Two totals miscounts and one column shift were caught and fixed by the totals assertion and zoom re-reads before freezing, before any evaluation.
- New sources are honest-check only. Never used for training, selection or tuning. The frozen v14 run below is their first evaluation, flagged first-evaluation honest.
- Pristine38 and pristine30 were not evaluated here. They remain spent for candidate comparison, honest-check only.
- Frames are local only under `frames-local/`, provenance in `manifest-additions.jsonl`, license unknown, local eval only. Do not commit downloaded frames or photos anywhere. Canonical files and `checkpoint.json` were not edited. No push. PR #408 untouched.
- Mandatory Board/Photo human review is retained. No real-photo accuracy is claimed from synthetic numbers.

## Counts

- Downloaded frames accounted for: 55. Labeled 32, quarantined 23, sources 6.
- Failed extractions with no file, not counted: Australian 5400 and 7200, Venice 3600, 8100 and 9000, Cyprus 1500, Skopje 1200, Austrian 6300. Plus rejected digital probes E9xLL2nFVk4 and yFFFaYlc2NU, deleted.
- If coordinator merges additions: labeled frames 289 to 321, labeled sources 62 to 68, quarantined 363 to 386, label rows 653 to 708, manifest rows 772 to 833.

## Sources

| source_id | title | channel | board appearance | labeled | quarantined |
|---|---|---|---|---:|---:|
| RgpswdJGf6E | Australian Backgammon Championships 2026, FINAL DAY | ANZBGF | Two boards in one video. Black field, green and yellow points, white vs red in Last Chance and Open Final. Light field, red and black points, cream vs red in Masters Final. Room inset and score ignored. | 7 | 3 |
| NEJlUrEfXFE | WBGF Individual Championship 2022 Final, Granstedt vs Didisheim | gls_backgammon | Cream field, red and black points, red case, white vs red. Side panel ignored. | 6 | 3 |
| d1bnF87b-co | 21st Cyprus Open, Erdak (Black) vs Zizkova (Red) | Ibrahim Karaca | Dark charcoal field, red and white points, black vs maroon. Luminance near tie, see sign note. | 5 | 3 |
| F12tRMaLh6w | 44th Japan Championship Final, Dyett vs Swaffield vol.2 | Japan Backgammon Society | Tan field, red and black points, black vs red glossy checkers, 1280x720. | 5 | 6 |
| cjcjOWva6dg | Talbot vs Angelov, 2023 Skopje Quarter-finals 13pts | Cafe Cafe Backgammon | Cream field, blue and tan points, red vs black. | 4 | 3 |
| IwP7BbEWhzA | WBF Master Final of the Austrian Backgammon Open 2019 | WBF WBF | Dark field, red and teal points, wood case, cream vs red, 854x480, slight perspective. | 5 | 5 |

## Quarantine decisions worth noting

- Hands, arms, cups and mid-move frames quarantined in every source.
- Japan 3600 and Austrian 2700 and 9000: one checker short in totals with no bar or borne-off checker forced, quarantined rather than guessed.
- Japan 4500: tall overlapping red stack count ambiguous. Japan 9900: bar checker count ambiguous.
- Venice 6300: dice cups occluding stacks, one white checker position ambiguous.
- Borne off by remainder, flagged `borne_off_inferred: true`, only where all points and bar were visible and forced: Australian 12600, Venice 1800 and 10200, Skopje 3600 and 5400, Austrian 4500.

## Corners and refits

Manual inner-field corners in canonical TL, TR, BR, BL order, original image pixels, verified with tick grid overlays and crops. All boards landscape, no portrait rotation needed.

- Australian: two boards and framings in one video, per-segment corners. Green board `[[240,195],[1092,195],[1092,975],[240,975]]`, Masters board override at 9000, 10800, 12600, 14400 `[[245,210],[1090,210],[1090,950],[245,950]]`. First fit put the top edge on the case, sign samples landed above the top checkers, refit to the inner field before freezing.
- Venice: `[[158,72],[1118,72],[1118,982],[158,982]]`, tick lines through point centers first try.
- Cyprus: `[[500,18],[1552,18],[1552,1032],[500,1032]]`, tick lines through point centers first try.
- Japan: first tick overlay offset by about one column, refit from point centers to `[[240,88],[965,88],[965,668],[240,668]]`.
- Skopje: first tick overlay offset, refit from point centers to `[[600,92],[1612,92],[1612,962],[600,962]]`.
- Austrian: slight perspective, quad refit from point centers to `[[245,70],[670,78],[690,435],[228,440]]`. Residual tick offset up to about 7 px at 854 width, noted.

## Sign verification

Method: median RGB of a center disk, radius 10 px at 1920 width and 7 px below, on the first checker of every occupied point in every labeled frame, bilinear quad position, Rec709 Y. Full evidence in `sign-evidence-iter15.json`. Positive is the higher median luminance set in every source, `positive_is_lighter: true` throughout.

| source_id | positive | median Y709 | range | negative | median Y709 | range | gap |
|---|---|---:|---|---|---:|---|---:|
| RgpswdJGf6E | white | 191.3 | 34.7 to 253.6 | red | 33.5 | 8.1 to 97.9 | 157.8 |
| NEJlUrEfXFE | white | 216.8 | 41.4 to 231.7 | red | 49.4 | 32.3 to 73.9 | 167.4 |
| d1bnF87b-co | black | 78.2 | 37.4 to 87.4 | maroon | 76.6 | 38.6 to 90.9 | 1.6 |
| F12tRMaLh6w | black | 28.5 | 5.4 to 133.2 | red | 20.5 | 8.6 to 137.9 | 8.0 |
| cjcjOWva6dg | red | 55.3 | 21.9 to 72.3 | black | 26.0 | 10.7 to 116.0 | 29.3 |
| IwP7BbEWhzA | cream | 234.5 | 48.7 to 252.4 | red | 94.8 | 33.1 to 251.6 | 139.6 |

Sign caution, recorded before evaluation: Cyprus black vs maroon is a luminance near tie, gap 1.6 with fully overlapping ranges, color not luminance separates the sets. Japan black vs red glossy checkers, gap 8.0, black highlights raise the median. For both, positive was set to black, the higher median luminance set, to keep the positive-is-lighter convention. Ranges overlap in every source because some center disks catch highlights, shadows or point tips, medians are the decision statistic. Coordinator may want to note these two sources as sign-ambiguous for any future sign-flip logic. Labels were not changed after evaluation.

## First evaluation, frozen v14, honest

Candidate v14, point head G36e1a10, bar head F2e2a275 frozen, bar DP, bar margin tau 0.55, decline threshold 0.6. Exact means all 24 points plus both bar counts. Model MD5 `bba41fe595a94d9c34b24257110d19a2`. Script `eval_pristine_iter15.py`, metrics `metrics-pristine-iter15-first-eval.json`, per-frame predictions and auto corners alongside.

| cell | exact | per-point | mean corrections | empty acc | occupied acc | decline tau | confident wrong tau | accepted exact tau | bar nonzero | bar false pos | macro pp | LOSO macro pp |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---|
| manual corners | 0/32 | 59.5% | 9.94 | 91.1% | 26.2% | 100% | 0 | 0 | 0/3 | 4 | 57.8% | 53.7% to 60.7% |
| auto corners | 0/32 | 60.7% | 9.59 | 91.1% | 28.6% | 100% | 0 | 0 | 0/3 | 2 | 59.6% | 57.2% to 61.7% |

Per source, manual then auto per-point and corrections:

| source_id | n | manual pp | manual corr | manual occ | auto pp | auto corr | auto occ |
|---|---:|---:|---:|---:|---:|---:|---:|
| RgpswdJGf6E | 7 | 78.6% | 5.57 | 50.8% | 71.4% | 7.00 | 46.2% |
| NEJlUrEfXFE | 6 | 70.8% | 7.33 | 41.2% | 71.5% | 7.17 | 44.1% |
| cjcjOWva6dg | 4 | 58.3% | 10.00 | 18.4% | 61.5% | 9.25 | 26.5% |
| IwP7BbEWhzA | 5 | 50.0% | 12.00 | 25.8% | 49.2% | 12.40 | 27.4% |
| F12tRMaLh6w | 5 | 45.8% | 13.00 | 4.8% | 53.3% | 11.20 | 14.3% |
| d1bnF87b-co | 5 | 43.3% | 14.00 | 13.4% | 50.8% | 12.00 | 11.9% |

Weak themes, observed only, no tuning on these sources: occupied-point accuracy is the blocker, 26.2% manual, while empty accuracy stays 91.1%. Sign flips are heavy on the two sign-ambiguous sources, Cyprus 41 of 67 occupied points manual and Japan occupied accuracy 4.8% manual, consistent with the pre-eval sign caution. Low resolution Austrian and dark-field Cyprus and Japan boards are the weakest. Auto corners are not worse than manual overall here, 60.7% vs 59.5% per-point, but both cells decline 100% at tau 0.55, so nothing is accepted and there are no confident-wrong frames. Bar nonzero 0/3 in both cells.

## Schema and files

- Label row key sets match the canonical labeled and quarantined shapes. Manifest source and frame key sets match canonical shapes. Iteration field 15 on all new rows. Every frame file on disk accounted for exactly once, asserted in `build_additions.py`. No em dashes in additions, scripts or this file.
- `labels-additions.jsonl`, 55 rows. `manifest-additions.jsonl`, 61 rows, 6 source plus 55 frame.
- `sign-evidence-iter15.json`, `corners.py`, `build_additions.py`, `eval_pristine_iter15.py`, `metrics-pristine-iter15-first-eval.json`, `per-frame-v14-bardp-manual-pristine-iter15.jsonl`, `per-frame-v14-bardp-auto-pristine-iter15.jsonl`, `auto-corners-pristine-iter15.json`.
- Frames under `frames-local/`, contact sheets, tick crops and grid probes under `overlays/`. Helper scripts `search.py`, `fetch.py`, `contact.py`, `ticks.py`, `crops.py` copied and adapted from iteration 14.

## Coordinator decisions needed

- Merge additions into `hidden_files` or not, with totals above. This workstream did not merge.
- Note Cyprus and Japan as sign-ambiguous sources in checkpoint or loop notes if merged.
- These 32 frames are now spent as a first-evaluation honest check for v14. Honest-check only from here.
