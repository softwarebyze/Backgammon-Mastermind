# Iteration 24 DATA results, new pristine sources, labels frozen, v14 first eval done once, not merged

## Honesty flags

- New sources only. Candidates were filtered against both canonical
  data-manifest.jsonl and real-eval-labels.jsonl by search.py,
  build_additions.py asserts no source id is in either canonical
  file, and F12tRMaLh6w was excluded and not used. Canonical state
  at start was 512 labeled frames, 120 labeled sources, and 584
  quarantined. Nothing was appended to shared files; the
  coordinator merges.
- Two digital probe frames (E9xLL2nFVk4, GXaNx0vLOUE) were
  identified as digital boards, excluded before the set was built,
  and their probe files were deleted from iter24-data. They are
  not in labels or manifest additions.
- Labels, corners, and sign evidence were frozen before the single
  v14 evaluation and were not altered after it. Frozen hashes:
  labels-additions.jsonl md5 208c7c6bed7e42d3eec7ca65db356d93,
  manifest-additions.jsonl md5 31e7a44db948f495b34158b807127c4f,
  sign-evidence-iter24.json md5 6d1e033492b667eb47ab3fa9482189aa,
  sign-verify-iter24.json md5 8421b44fef13e8575c65c46cafb1484e,
  corners.py md5 34b42fa4bca1937e3f9b0566cb04096b.
- Frozen v14 only (point head G36e1a10, model md5
  bba41fe595a94d9c34b24257110d19a2, plus bar head F2e2a275, bar DP,
  tau 0.55) was run exactly once, manual and auto corners, as an
  honest check. No iter24 candidate was scored, nothing was tuned
  on this set, and no other pristine set was scored. This pristine
  33 set is spent first-eval and thereafter honest-check only; the
  coordinator may run one honest check of a candidate on this same
  frozen set later.
- Clearer-set caveat: this is mostly a clear separated overhead
  broadcast set, similar to iter20 to iter23, not a representative
  hard set. It is source-weighted: _bjr17uopq8, ZHwE6VrR_EY, and
  CoS-dcGcL0g contribute 5 labeled frames each, GFAzPH3uZ8g only 1
  (hands in 8 of 9 sampled frames). CoS-dcGcL0g blue grey versus
  red and iWKmgMGLuTI white versus red on grey are visibly harder
  for the reader than the rest, and ci8tvxUDmWw has mild fisheye.
  Per-source numbers are in the metrics file. Do not compare
  pooled numbers across pristine sets without the source mix and
  this caveat.
- Downloaded frames stay local in frames-local and were never
  committed. No push was made, Zachary was not messaged, and
  mandatory Board and Photo review is retained.

## Counts

- Downloaded frames accounted for: 55, each exactly once as labeled
  or quarantined, asserted in build_additions.py against files on
  disk.
- Labeled: 33 frames from 9 new sources.
- Quarantined: 22 frames, each with a reason in
  labels-additions.jsonl.
- Manifest additions: 64 rows, 9 source rows and 55 frame rows,
  each with YouTube URL, timestamp for frame rows, and license
  recorded as unknown, local eval only.
- Failed extractions, not recorded as frames: CoS-dcGcL0g at 3300
  and GFAzPH3uZ8g at 4800 and 5400 (ffmpeg exit code 8 or bot
  check), iWKmgMGLuTI at 1500 and Ro6fS7-VPs8 at 2100 on first
  attempt (bot check; Ro6fS7-VPs8 2100 succeeded on retry and is
  quarantined for a hand). Parallel fetching triggered bot checks;
  sequential retries mostly succeeded.
- Coordinator merge, if done as in iter23, would give: labeled
  frames 512 plus 33 equals 545, labeled sources 120 plus 9
  equals 129, quarantined 584 plus 22 equals 606. This track did
  not merge.

## Sources and difficulty mix

| Source | Title and channel | Appearance and difficulty | Labeled | Quarantined |
|---|---|---|---:|---:|
| 9Haf-_vPBUQ | 7500 High Roller Final, BGWC 2026, Backgammon Galaxy | clear separated, purple field, yellow and pink points, white vs black, narrow hinge bar | 3 | 3 |
| _bjr17uopq8 | Dubai Oasis 2025 Mega Jackpot Final, Mochy Backgammon | clear separated, purple field, pink points, white vs red translucent | 5 | 1 |
| iWKmgMGLuTI | Cyprus Open 25th Round 6, Ibrahim Karaca | clear separated, grey field, navy and white points, white vs red | 4 | 1 |
| JqpDiRX31-E | Sofia Jubilant June Finals, Sofia Backgammon | clear separated, blue field, white vs black marbled | 3 | 3 |
| ci8tvxUDmWw | Masters 2019 Finale, Austrian Backgammon Association | clear separated, green field, clear white vs black, mild fisheye | 4 | 2 |
| ZHwE6VrR_EY | Deutsche Meisterschaft 2017 Double I, DBGV | clear separated, cream field, light grey vs black | 5 | 1 |
| CoS-dcGcL0g | Open Finals 2017, Voice of Backgammon | clear separated, green field, blue grey vs red marbled, wide bar | 5 | 1 |
| GFAzPH3uZ8g | Las Vegas Open Consolation Final, Ace Point Backgammon | clear separated, grey field, grey vs black, hands in most frames | 1 | 8 |
| Ro6fS7-VPs8 | Merit Fighters Final, Merit Backgammon Tournament | clear separated, cream field, navy and gold points, cream vs black, wide bar, 854x480 | 3 | 2 |

## Labeling and quarantine notes

- Exact positions only, 24 points plus bar plus borne off, same
  schema as iteration 23, iteration field 24. Every labeled frame
  totals exactly 15 positive and 15 negative including points, bar,
  and borne off, asserted in build_additions.py.
- Borne off inferred by remainder, flagged borne_off_inferred true,
  only where all points and bar were visible: 9Haf-_vPBUQ 3600
  borne 1 and 0, iWKmgMGLuTI 3300 borne 12 and 7, JqpDiRX31-E
  1500 borne 5 and 0, ci8tvxUDmWw 900 borne 2 and 0, GFAzPH3uZ8g
  4200 borne 0 and 8, Ro6fS7-VPs8 300 borne 0 and 2, 900 borne 0
  and 1.
- Bar checkers labeled where visible: _bjr17uopq8 600 positive 1,
  iWKmgMGLuTI 300 negative 2, ZHwE6VrR_EY 300 negative 1 and 3900
  positive 3, CoS-dcGcL0g 1500 and 3900 negative 1 each,
  Ro6fS7-VPs8 900 and 1500 negative 1 each. Bar nonzero truth is
  8 sides in the metrics bar_nonzero denominator.
- Quarantine reasons were hands and arms mid move, a dice cup
  occluding points, and a break screen with no board. No label was
  guessed.
- Digital insets, analysis, clocks, score, and pip counts were not
  used for labels.

## Corners

- Manual inner-field corners in canonical TL, TR, BR, BL order are
  in corners.py, refit from tick overlays in overlays.
  ci8tvxUDmWw initial rectangle was refit left and right for the
  fisheye board, Ro6fS7-VPs8 bottom edge was refit down so bottom
  checkers sit inside the field, and JqpDiRX31-E has per-frame
  corner refits at 2100 and 3600 for camera shift. Manual corners
  are the frozen inner-field convention recorded in each label row.
- Several sources have a narrow hinge bar, so equal-column strip
  geometry cannot align every column at once; that is recorded as
  is, with no rerun and no tuning.
- Auto corners were computed inside eval_pristine_iter24.py by the
  prior corner detector during the single evaluation and are in
  auto-corners-pristine-iter24.json. Manual is better pooled on
  this set, driven by ZHwE6VrR_EY and _bjr17uopq8.

## Sign verification

Method in sign-evidence-iter24.json: median RGB of a center disk on
the first checker of every occupied point in every labeled frame,
at tick overlay column centers from the manual corners, Rec709 Y.
Cross-checked in sign-verify-iter24.json by sign_verify.py with
median and p30 luminance and redness at the same centers. No
labeled source is sign ambiguous (smallest median gap 44.37 on
CoS-dcGcL0g, above the 10 unit ambiguity threshold) and no labels
were flipped. Positive is the lighter set on every labeled source,
including CoS-dcGcL0g blue grey over red and ZHwE6VrR_EY light grey
over black. Sample ranges include outliers where a clear or
translucent checker center sample lands on a dark point; medians
and the cross-check agree in sign on every labeled source.

| Source | Positive | Median Y | Negative | Median Y | Gap | Verdict |
|---|---|---:|---|---:|---:|---|
| 9Haf-_vPBUQ | white | 253.92 | black | 49.43 | 204.49 | positive lighter verified, keep sign |
| _bjr17uopq8 | white | 210.31 | red | 60.56 | 149.75 | positive lighter verified, keep sign |
| iWKmgMGLuTI | white | 227.85 | red | 71.45 | 156.40 | positive lighter verified, keep sign |
| JqpDiRX31-E | white | 205.67 | black | 69.53 | 136.14 | positive lighter verified, keep sign |
| ci8tvxUDmWw | clear white | 186.56 | black | 6.15 | 180.41 | positive lighter verified, keep sign |
| ZHwE6VrR_EY | light grey | 124.45 | black | 12.44 | 112.01 | positive lighter verified, keep sign |
| CoS-dcGcL0g | blue grey | 118.06 | red | 73.69 | 44.37 | positive lighter verified, keep sign |
| GFAzPH3uZ8g | grey | 129.46 | black | 20.91 | 108.55 | positive lighter verified, keep sign |
| Ro6fS7-VPs8 | cream | 169.65 | black | 29.28 | 140.37 | positive lighter verified, keep sign |

## Frozen v14 first evaluation (once, honest check only, spent)

Exact means all 24 points plus both bar counts. Decline is min
chosen probability under 0.6 or bar margin under tau 0.55.
Clearer-set caveat above applies to every number in this section.

| Corners | Exact | Per-point | Mean corrections | Occupied | Empty | Bar nonzero | Bar FP | Decline tau | Confident wrong tau |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| manual | 5/33 | 79.2% | 5.45 | 63.3% | 97.5% | 2/8 | 9 | 100% | 0 |
| auto | 2/33 | 74.9% | 6.39 | 58.1% | 94.3% | 2/8 | 6 | 100% | 0 |

Per source, manual exact: _bjr17uopq8 4/5, ZHwE6VrR_EY 1/5, all
other sources 0, per-point _bjr17uopq8 96.7%, 9Haf-_vPBUQ 94.4%,
ZHwE6VrR_EY 88.3%, GFAzPH3uZ8g 87.5%, JqpDiRX31-E 86.1%,
ci8tvxUDmWw 76.0%, Ro6fS7-VPs8 72.2%, iWKmgMGLuTI 66.7%,
CoS-dcGcL0g 54.2%. Auto exact: _bjr17uopq8 2/5, all other sources
0, per-point _bjr17uopq8 92.5%, 9Haf-_vPBUQ 88.9%, JqpDiRX31-E
86.1%, GFAzPH3uZ8g 83.3%, Ro6fS7-VPs8 77.8%, iWKmgMGLuTI 70.8%,
ci8tvxUDmWw 69.8%, ZHwE6VrR_EY 67.5%, CoS-dcGcL0g 53.3%. Bar
false positives are concentrated in ci8tvxUDmWw manual (4) and
CoS-dcGcL0g (3 both modes). Full per-source and macro numbers are
in metrics-pristine-iter24-first-eval.json, per-frame predictions
in per-frame-v14-bardp-manual-pristine-iter24.jsonl and
per-frame-v14-bardp-auto-pristine-iter24.jsonl, console log in
eval-pristine-iter24.log.

## Files

- labels-additions.jsonl, 55 rows, 33 labeled and 22 quarantined.
- manifest-additions.jsonl, 64 rows with provenance URL, timestamp,
  and license unknown, local eval only.
- corners.py, manual corners including per-frame refits.
- sign-evidence-iter24.json and sign-verify-iter24.json.
- metrics-pristine-iter24-first-eval.json,
  per-frame-v14-bardp-manual-pristine-iter24.jsonl,
  per-frame-v14-bardp-auto-pristine-iter24.jsonl,
  auto-corners-pristine-iter24.json, eval-pristine-iter24.log.
- Scripts: search.py, fetch.py, contact.py, ticks.py, crops.py,
  build_additions.py, sign_verify.py, eval_pristine_iter24.py.
  Search log search1.log, fetch logs fetch1.log to fetch4.log.
- Frames local only in frames-local, overlays local only in
  overlays. Neither should be committed.

## Reproduce commands

Run from ~/workspace/board-vision-sim-loop/iter24-data. Fetching is
shown for provenance; frames are already local and the evaluation
must not be rerun on this set except for the one coordinator
candidate honest check on the same frozen labels.

    python3 search.py "Monte Carlo backgammon world championship final live board" "Dubai backgammon open final live stream" "Cyprus backgammon championship final live" "Bulgarian backgammon championship final stream" "Polish backgammon championship final live" "Czech backgammon open final live stream" "Austrian backgammon open final live" "Swiss backgammon championship final stream"
    python3 fetch.py 9Haf-_vPBUQ 600 1200 2400 3600 4800 6000
    python3 fetch.py _bjr17uopq8 600 1200 2400 3600 4800 6000
    python3 fetch.py iWKmgMGLuTI 300 900 2100 2700 3300
    python3 fetch.py JqpDiRX31-E 300 900 1500 2100 2700 3600
    python3 fetch.py ci8tvxUDmWw 300 900 1500 2100 3000 3900
    python3 fetch.py ZHwE6VrR_EY 300 900 1500 2100 3000 3900
    python3 fetch.py CoS-dcGcL0g 300 900 1500 2400 3900 4500
    python3 fetch.py GFAzPH3uZ8g 600 900 1200 1800 2400 3000 3600 4200 5100
    python3 fetch.py Ro6fS7-VPs8 300 900 1500 2100 2700
    python3 build_additions.py
    python3 sign_verify.py
    python3 eval_pristine_iter24.py

## Coordinator merge decision

Not merged by this track, per task instructions. The v14 first
evaluation is spent; a candidate may get one honest check on this
same frozen set if training passes guardrails. Checkpoint and
pr-body were not touched by this track.
