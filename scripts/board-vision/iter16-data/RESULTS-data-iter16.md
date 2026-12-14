# Iteration 16 data workstream results

## Honesty flags

- Five new pristine sources, none in the canonical manifest before this run. Checked against `hidden_files/data-manifest.jsonl` in `search.py` and `build_additions.py`.
- Labels read stack by stack from the physical board only, on tick grid crops. Digital insets, clocks, score, pip counts, analysis panels and move lists were not used.
- Exact positions only when certain: 24 points plus bar plus borne off, totals forced to 15 and 15. Uncertain frames quarantined, never guessed. One totals miscount was caught by the totals assertion and fixed before freezing, before any evaluation.
- Labels and corners frozen by `build_additions.py` before evaluation. Labels MD5 `ae66e6f7f15d91245664807019a850b3`, manifest MD5 `1002af3fcc7e8be24438fe4fd69125db`, sign evidence MD5 `eb310c940653a0d6ef9a4d439580e655`, corners MD5 `93981a72a60b78d99b90e139b1407178`. No label or corner changed after seeing evaluation results.
- New sources are honest-check only. Never used for training, selection or tuning. The frozen v14 run below is their first evaluation, flagged first-evaluation honest. Pristine32 from iteration 15 was not re-evaluated.
- Frames are local only under `frames-local/`, provenance in `manifest-additions.jsonl`, license unknown, local eval only. Do not commit downloaded frames or photos anywhere. Canonical files and `checkpoint.json` were not edited. No push, no merge.
- Mandatory Board/Photo human review is retained. No real-photo accuracy is claimed from synthetic numbers.

## Counts

- Downloaded frames accounted for: 32. Labeled 20, quarantined 12, sources 5.
- Failed extractions with no file, not counted: UH2PD4jrNbw 900 and 7200, Bgz6XBoNRcQ 1800 first attempt, later fetched at 3600. Rejected probe GohL9JskHRs, oblique room camera with players occluding the board, deleted and not recorded as a source.
- If coordinator merges additions: labeled frames 321 to 341, labeled sources 68 to 73, quarantined 386 to 398, label rows 708 to 740, manifest rows 833 to 870.

## Sign verification, Cyprus and Japan

Full evidence in `sign-verification-iter16.json`, script `sign_verify.py`. Method: iter15 local frames and tick crops re-examined, per occupied point first checker center disk, plus diffuse estimators, p25 and p30 luminance and median of pixels below the 70th percentile luminance in the disk to drop specular highlight, redness R-(G+B)/2, saturation, per frame paired median gaps. Color identity from checker hue and the Cyprus title naming Black vs Red. Score and clock not used for labels.

### Cyprus d1bnF87b-co, verdict verified, keep positive black

- Black checkers are neutral gray, median RGB 78, 79, 83, diffuse RGB 69, 69, 72. Maroon checkers are strongly red, median RGB 151, 50, 77.5, diffuse RGB 140.5, 40.8, 63.5.
- Luminance gap is small but consistent in diffuse estimators: median Y gap 3.5, p30 gap 3.3, diffuse median gap 6.4, black lighter in 3 of 5 frames by median and 4 of 5 by diffuse.
- Hue separation is perfect: redness median -2.0 vs 85.3, best redness threshold accuracy 100 percent, saturation 0.09 vs 0.65.
- Color identity and counts are certain, sign assignment is correct under positive is lighter, but luminance only logic will flip often because the gap is about 3 to 6 Y units with overlapping ranges.
- Recommendation: keep labels and positive black, flag sign_ambiguous_luminance in checkpoint or loop notes, do not use as evidence for luminance sign flip logic. Hue based separation is reliable for this source.

### Japan F12tRMaLh6w, verdict still ambiguous, do not flip on luminance

- Black and red glossy checkers. Center disk median Y gap 8.3 favoring black, replicating iter15, but diffuse estimators reverse it: p30 gap -3.1 and diffuse median gap -1.1, red slightly lighter once highlights are dropped. Diffuse RGB black 21, 10, 15 vs red 60, 9, 10.5.
- Per frame median gap ranges -18.1 to 45.0 and diffuse gap -10.6 to 35.5. Sign depends on frame and checker position. Bottom left black checkers show gray reflective rings in crops.
- Redness median 5.5 vs 43.5 but threshold accuracy only 76 percent because glossy reflections contaminate center disks.
- Color identity by eye in crops is clear enough for counts, luminance ordering is not a stable property of this source.
- Recommendation: do not guess a flip. Keep counts, add sign flag sign_ambiguous true and positive_is_lighter uncertain. Exclude from sign flip logic and from any future training or selection that assumes positive is lighter, or quarantine the 5 labeled frames from sign sensitive uses. Keep as honest check only with the flag noted. If a binary positive_is_lighter is forced, neither assignment is supported by more than about 1 to 3 diffuse Y units.

## New pristine sources

| source_id | title | channel | board appearance | labeled | quarantined |
|---|---|---|---|---:|---:|
| UH2PD4jrNbw | 2023 BGWC World Championship Main Undefeated Final, Frank Frigo vs Victor Ashkenazi | Ace Point Backgammon | Green field, orange and cream points, white marble vs black marble. Digital inset and pip counts ignored. | 4 | 1 |
| x5gqgs94pfI | NY Metropolitan Backgammon Championship, Mochy vs Dirk Schiemann | Mochy Backgammon | Pale blue field, brown and white points, white vs gray. Side panels ignored. | 4 | 2 |
| PEae5vcHUVQ | D5 S1 California State Backgammon Championship Finals | U.S. Backgammon Federation - USBGF | Dark navy field, blue and white points, white vs bright blue. Two matches, same board and framing. Side panels ignored. | 3 | 4 |
| SmsumI_BMJg | Backgammon World Championship 2024 High Roller FINAL | Backgammon Galaxy | Bright blue field, pale blue points, white vs dark blue. Side panels ignored. | 6 | 1 |
| Bgz6XBoNRcQ | Womens World Championship 2024 CHAMPIONSHIP FINAL | Backgammon Galaxy | Black field, green and yellow points, cream vs red marble. Digital inset and analysis ignored. | 3 | 4 |

Quarantine notes: hands, arms and mid-move frames in every source. PEae5vcHUVQ 900 is a title card with no board. PEae5vcHUVQ 5400 hand occludes bar and bottom center so borne off is not forced. SmsumI_BMJg 3600 and Bgz6XBoNRcQ 1800 tall overlapping stacks, count ambiguous. Borne off by remainder, flagged `borne_off_inferred: true`, only where all points and bar were visible and forced: x5gqgs94pfI 900 and 1800, Bgz6XBoNRcQ 4500.

Corners: manual inner-field corners in canonical TL, TR, BR, BL order, original image pixels, verified with tick grid crops, tick lines through point centers first try for all five sources, no refit needed. All boards landscape, fixed camera per source. Corners in `corners.py`.

Sign evidence for new sources, same center disk method, positive is higher luminance set in every source: UH2PD4jrNbw white 249.9 vs black 30.9, gap 218.9. x5gqgs94pfI white 240.2 vs gray 122.3, gap 117.9. PEae5vcHUVQ white 252.0 vs blue 137.4, gap 114.6. SmsumI_BMJg white 242.7 vs dark blue 18.5, gap 224.3. Bgz6XBoNRcQ cream 132.8 vs red 105.7, gap 27.1, median understated because bottom row cream samples sit in edge shading at about 125 Y while top cream samples are 237 to 251 Y. Full evidence in `sign-evidence-iter16.json`. Note these five sources are all high contrast white or cream versus dark sets, easier sign conditions than the iteration 15 set.

## First evaluation, frozen v14, honest

Candidate v14, point head G36e1a10, bar head F2e2a275 frozen, bar DP, bar margin tau 0.55, decline threshold 0.6. Exact means all 24 points plus both bar counts. Model MD5 `bba41fe595a94d9c34b24257110d19a2`. Script `eval_pristine_iter16.py`, metrics `metrics-pristine-iter16-first-eval.json`, per-frame predictions and auto corners alongside. Run once on the new 20 frames only.

| cell | exact | per-point | mean corrections | empty acc | occupied acc | decline tau | confident wrong tau | accepted exact tau | bar nonzero | bar false pos | macro pp | LOSO macro pp |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---|
| manual corners | 4/20 | 91.5% | 2.20 | 98.7% | 84.7% | 100% | 0 | 0 | 2/4 | 1 | 90.9% | 89.7% to 91.5% |
| auto corners | 2/20 | 88.1% | 2.95 | 93.5% | 83.1% | 100% | 0 | 0 | 2/4 | 0 | 87.8% | 86.2% to 89.7% |

Per source, manual then auto per-point and corrections:

| source_id | n | manual exact | manual pp | manual corr | manual occ | auto exact | auto pp | auto corr | auto occ |
|---|---:|---|---:|---:|---:|---|---:|---:|---:|
| SmsumI_BMJg | 6 | 2/6 | 95.8% | 1.00 | 92.2% | 0/6 | 90.3% | 2.33 | 83.1% |
| Bgz6XBoNRcQ | 3 | 0/3 | 91.7% | 2.00 | 87.1% | 1/3 | 80.6% | 4.67 | 90.3% |
| x5gqgs94pfI | 4 | 0/4 | 89.6% | 2.50 | 76.2% | 0/4 | 86.5% | 3.25 | 69.0% |
| PEae5vcHUVQ | 3 | 2/3 | 88.9% | 2.67 | 82.5% | 1/3 | 94.4% | 1.33 | 92.5% |
| UH2PD4jrNbw | 4 | 0/4 | 88.5% | 3.50 | 81.0% | 0/4 | 87.5% | 3.50 | 82.8% |

Weak themes, observed only, no tuning on these sources: this set is much easier than pristine32 because every source is high contrast white or cream versus a dark set with a large luminance gap, so do not compare the 91.5 percent manual per-point against the iteration 15 59.5 percent as a model change, it is a source difficulty change. Decline is still 100 percent at tau 0.55 in both cells, nothing accepted, no confident-wrong frames. Bar nonzero 2/4 in both cells, both misses are the UH2PD4jrNbw black bar checkers. Auto corners are worse overall here, 88.1 percent vs 91.5 percent per-point, driven by Bgz6XBoNRcQ empty accuracy 73.2 percent auto.

## Schema and files

- Label row key sets match the canonical labeled and quarantined shapes. Manifest source and frame key sets match canonical shapes. Iteration field 16 on all new rows. Every frame file on disk accounted for exactly once, asserted in `build_additions.py`. No em dashes in additions, scripts or this file.
- `labels-additions.jsonl`, 32 rows. `manifest-additions.jsonl`, 37 rows, 5 source plus 32 frame.
- `sign-verification-iter16.json`, `sign_verify.py`, `sign-verify-raw.json`, `sign-evidence-iter16.json`, `corners.py`, `build_additions.py`, `eval_pristine_iter16.py`, `metrics-pristine-iter16-first-eval.json`, `per-frame-v14-bardp-manual-pristine-iter16.jsonl`, `per-frame-v14-bardp-auto-pristine-iter16.jsonl`, `auto-corners-pristine-iter16.json`.
- Frames under `frames-local/`, contact sheets and tick crops under `overlays/`. Helper scripts `search.py`, `fetch.py`, `contact.py`, `ticks.py`, `crops.py` copied and adapted from iteration 15.

## Coordinator decisions needed

- Merge additions into `hidden_files` or not, with totals above. This workstream did not merge.
- Cyprus: keep positive black, flag sign_ambiguous_luminance. Japan: flag sign_ambiguous with positive_is_lighter uncertain, exclude from sign flip logic and sign sensitive training or selection, or quarantine its 5 labeled frames from those uses. No label flip recommended for either.
- These 20 frames are now spent as a first-evaluation honest check for v14. Honest-check only from here.
