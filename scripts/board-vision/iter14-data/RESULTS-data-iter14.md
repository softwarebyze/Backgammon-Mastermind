# Iteration 14 data: new pristine sources and first evaluation

## Honesty flags

- 7 new sources checked against canonical data-manifest.jsonl, none present before this iteration. 6 sources labeled, 1 quarantine only.
- 87 frames downloaded locally, 30 labeled, 57 quarantined. Every frame file on disk is accounted for exactly once in labels-additions-iter14.jsonl. Three requested extractions failed with no file and are not counted: Nordic 1800s, Antalya 600s, Vancouver 1950s.
- Labels read stack by stack from the physical board only, using tick grid crops in overlays/, rotated tick crops for the portrait German board. Digital insets, clocks, score, pip counts, analysis panels and move lists were not used.
- Labels and corners frozen by build_additions.py before evaluation. Labels MD5 b6ea2d75d32159f2472972e29c314be2, manifest additions MD5 c2f84ad6bd30a845f24d21eed39a905c, corners.py MD5 0fe0bb53f329970a727fffa9f004d6a9.
- Candidate v13 evaluated once, first evaluation on these sources, manual and auto corners. No tuning, training or selection on these frames. These sources are honest-check only from now on.
- Pristine38 was not evaluated by this worker. Coordinator decides that.
- Downloaded frames are local only under frames-local/, never commit, no redistribution. License unknown, local eval only, recorded per source and frame in manifest-additions-iter14.jsonl with URL and timestamp provenance.
- Canonical checkpoint.json, real-eval-labels.jsonl and data-manifest.jsonl were not edited. Additions files are for coordinator merge.
- Decline threshold 0.6 plus bar margin tau 0.55. Exact means all 24 points plus both bar counts. Mandatory Board/Photo human review retained. No claim of real-photo accuracy from synthetic numbers.

## Sources

| source_id | title | channel | board | labeled | quarantined |
|---|---|---|---|---:|---:|
| TMP3jo_Fu0I | Nordic open 2023 day 4 Finals | Backgammon News | dark charcoal field, gold and white points, white vs black, 1280x720 overhead | 5 | 7 |
| 8ZhSr8R2WO0 | 12th UK Open Final day | The UK Backgammon Federation | teal field, blue points, white vs blue marbled, later frames more saturated blue set | 5 | 7 |
| gxC5xkbN6vA | UBC 2026 Contender FINAL - Stockholm - Match 1 | Backgammon Galaxy | sage green field, coral and cream points, white vs black, analysis panel ignored | 7 | 4 |
| wMPtrQd4XHw | Great Vancouver Tournament Wednesday November 11, 2026 Camera #1 Hossein M. vs  Mehran | Canada Backgammon Association - CBGA | light wood field, white vs black, fisheye club overhead with barrel distortion | 2 | 24 |
| qpiwSFMLCV4 | Mochy vs Alexandra Knupfer 9p (German Championship 2017) 1/2 | Mochy Backgammon | tan field, black and brown points, white vs black, board long axis vertical in image | 5 | 8 |
| 1-hji8Z7stI | Backgammon World Championship Final 2023 (54th Edition) | Backgammon Galaxy | purple field, pink and light blue points, light blue vs pink marbled, digital inset ignored | 6 | 3 |
| d22p-zq6evs | 7. Antalya Tavla Şampiyonası Ana Aktivite İlk Final | Elite Backgammon Events | cream field, red and black points, red vs black, tilted room camera, 638x360, quarantine only | 0 | 4 |

## Quarantine decisions worth noting

- Vancouver is mostly unusable at sampled timestamps: hands, motion blur, ambiguous overlapping stacks, and long between-games setup stretches with checkers in trays. Only 2 of 26 frames had forced readings. The 2 labeled frames are clear fisheye positions with totals reconciling at 15 and 15.
- Antalya all 4 frames quarantined: low resolution tilted room view, hands and arms, stack counts ambiguous. No sign claim made for red vs black there.
- Nordic 4500s white totals reach 14 with no borne off checker visible in trays, quarantined rather than inferring borne off.
- UK break screens at 9000s, 12600s and 18000s, setup at 16200s, hands elsewhere. World commentary and venue shots at 12600s and 16200s.
- German hands, head and arm occlusions, plus 400s where white totals reach 14 under a hand.

## Corners, bar, borne off

- Manual inner field corners per source in corners.py, canonical TL TR BR BL order, verified with tick grid overlays in overlays/ (contact, tick, crop and rotcrop sheets).
- German portrait board: canonical corners are a 90 degree rotation of image order, coordinates in original image pixels, so warp produces a landscape board. Labels read from rotated tick crops. Antalya corners recorded the same way for quarantined rows.
- Nordic corners refit to the inner field edge before freezing, after sign sampling showed the first estimate included the gold frame. Final corners [[560,105],[1055,105],[1055,625],[560,625]] at 1280x720.
- Vancouver corners are a quad approximation on a fisheye image, barrel distortion remains.
- Bar checkers labeled in 9 of 30 frames across Nordic, UK, Stockholm, German and World sources. Borne off inferred by remainder in 2 Stockholm frames, 2100s positive 10 and 2700s negative 2, borne_off_inferred true, all points and bar visible.

## Sign evidence

Positive is the higher luminance checker set in every labeled source. Method: median RGB of center disk, radius 10px at 1920 width and 7px at 1280 width, on the first checker of every occupied point in every labeled frame, bilinear quad position, Rec709 Y. Full per-frame samples in sign-evidence-iter14.json.

| source_id | positive | median Y709 | n | negative | median Y709 | n | gap |
|---|---|---:|---:|---|---:|---:|---:|
| TMP3jo_Fu0I | white | 239.3 | 35 | black | 101.9 | 35 | 137.4 |
| 8ZhSr8R2WO0 | white | 193.1 | 38 | blue | 109.3 | 29 | 83.8 |
| gxC5xkbN6vA | white | 248.4 | 47 | black | 30.0 | 46 | 218.4 |
| wMPtrQd4XHw | white | 90.0 | 10 | black | 34.3 | 8 | 55.7 |
| qpiwSFMLCV4 | white | 173.1 | 34 | black | 21.1 | 31 | 152.0 |
| 1-hji8Z7stI | light blue | 222.5 | 38 | pink | 192.4 | 38 | 30.1 |

World 2023 is the closest sign pair, light blue vs pink, gap 30.1 with overlapping sample ranges, positive light blue ranges 203.7 to 238.3 and pink 176.0 to 216.7. Median separation is clear and consistent with the marbled checker colors, so frames were labeled with light blue positive. Antalya red vs black was not signed, all frames quarantined.

## First evaluation results

Candidate v13 point B1e2a20 plus bar F2e2a275 plus bar DP plus tau 0.55, model iter13-train/model_v13_candidateB1e2a20.npz MD5 2dde6a64196fb16111e8a6be9116c3b7. One run, eval_pristine_iter14.py, metrics in metrics-pristine-iter14-first-eval.json, per-frame predictions in per-frame-v13-bardp-manual-pristine-iter14.jsonl and per-frame-v13-bardp-auto-pristine-iter14.jsonl, auto corners in auto-corners-pristine-iter14.json.

| cell | exact | per-point | mean corrections | empty acc | occupied acc | decline | decline tau | confident wrong tau | bar nonzero | bar false pos |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|
| manual | 0/30 | 79.3% | 5.17 | 93.4% | 67.4% | 100% | 100% | 0 | 3/9 | 0 |
| auto | 2/30 | 67.2% | 8.20 | 81.0% | 55.5% | 100% | 100% | 0 | 2/9 | 3 |

Macro per-point manual 78.7%, auto 63.3%. LOSO macro per-point range manual 76.3% to 80.5%, auto 57.9% to 71.7%. Bar flag rate tau manual 100%, auto 93.3%. Accepted exact tau 0 in both cells because decline is 100%.

Per source, exact, per-point, corrections, occupied accuracy:

| source_id | manual exact | manual pp | manual corr | manual occ | auto exact | auto pp | auto corr | auto occ |
|---|---|---:|---:|---:|---|---:|---:|---:|
| TMP3jo_Fu0I Nordic | 0/5 | 70.0% | 7.20 | 61.4% | 0/5 | 71.7% | 6.80 | 67.1% |
| 8ZhSr8R2WO0 UK | 0/5 | 70.8% | 7.40 | 59.7% | 0/5 | 85.0% | 4.20 | 77.6% |
| gxC5xkbN6vA Stockholm | 0/7 | 91.1% | 2.29 | 83.9% | 2/7 | 90.5% | 2.43 | 83.9% |
| wMPtrQd4XHw Vancouver | 0/2 | 81.2% | 4.50 | 66.7% | 0/2 | 43.8% | 14.50 | 5.6% |
| qpiwSFMLCV4 German | 0/5 | 80.8% | 4.80 | 66.2% | 0/5 | 21.7% | 19.00 | 0.0% |
| 1-hji8Z7stI World | 0/6 | 78.5% | 5.50 | 60.5% | 0/6 | 67.4% | 8.33 | 50.0% |

Auto exact exceeding manual exact is Stockholm only, 2/7 auto vs 0/7 manual at similar per-point, while auto collapses on German portrait and Vancouver fisheye. No label or corner change was made after seeing these results.

## Weak themes

- Auto corners on portrait orientation: German manual 80.8% per-point vs auto 21.7%, occupied 0.0% auto. The detector does not recover the rotated canonical orientation.
- Auto corners on fisheye: Vancouver manual 81.2% vs auto 43.8%, occupied 5.6% auto, bar false positives 2.
- Occupied accuracy is the limiter even with manual corners, 67.4% overall, worst UK 59.7%, World 60.5%, Nordic 61.4%. Empty accuracy manual 93.4%.
- Sign flips manual 27 total, concentrated in World light blue vs pink with 17. Auto sign flips 49.
- Bar nonzero manual 3/9, auto 2/9, with decline tau at 100% in both cells, so nothing is accepted without review. Confident wrong tau 0 is a consequence of full decline, not of exactness.
- Stockholm sage and coral board is the strongest new theme, 91.1% manual per-point, 2.29 corrections, empty 100% manual.

## Schema match

- labels-additions-iter14.jsonl: 87 rows, 30 labeled and 57 quarantined, 2 key sets, both present in canonical real-eval-labels.jsonl.
- manifest-additions-iter14.jsonl: 94 rows, 7 source rows and 87 frame rows, 2 key sets, both present in canonical data-manifest.jsonl.
- Iteration field 14 on all label rows. Totals check 15 and 15 asserted for every labeled frame in build_additions.py.

## Files

- RESULTS-data-iter14.md, this file
- labels-additions-iter14.jsonl
- manifest-additions-iter14.jsonl
- metrics-pristine-iter14-first-eval.json
- per-frame-v13-bardp-manual-pristine-iter14.jsonl
- per-frame-v13-bardp-auto-pristine-iter14.jsonl
- auto-corners-pristine-iter14.json
- sign-evidence-iter14.json
- frames-local/ with 87 frames in 7 source dirs, local only, never commit
- overlays/ contact, tick, crop, rotcrop and probe sheets used for labeling
- scripts: search.py, fetch.py, contact.py, ticks.py, crops.py, rotcrops.py, corners.py, build_additions.py, eval_pristine_iter14.py
- jobs.txt, jobs2.txt fetch lists, labels-draft.txt working readings

## Coordinator decisions needed

- Merge labels-additions-iter14.jsonl and manifest-additions-iter14.jsonl into canonical files, or hold as additions. New totals if merged: 289 labeled frames, 62 labeled sources, 363 quarantined frames, 7 new manifest sources.
- Pristine30 iter14 is honest-check only now. Do not use for training, tuning or selection.
- Decide pristine38 evaluation with candidate v13 separately. This worker did not run it.
- Vancouver labeled n=2 and Antalya quarantine only: decide whether either is worth more sampling in a later data iteration, noting any new frames from these sources are no longer pristine for candidate v13 selection purposes if used after this first evaluation.
- Portrait auto corner orientation and fisheye auto corners are the clearest auto-cell failures for a corners worker.
