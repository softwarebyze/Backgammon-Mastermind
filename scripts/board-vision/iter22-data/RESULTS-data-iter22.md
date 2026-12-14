# Iteration 22 DATA results, new pristine sources, labels frozen, v14 first eval done once

## Honesty flags

- New sources only. Candidates were filtered against the canonical
  data-manifest.jsonl by search.py, source ids were also checked
  against real-eval-labels.jsonl read only, and build_additions.py
  asserts no source id is already in the canonical manifest.
  Canonical state at start was 455 labeled frames, 105 labeled
  sources, 533 quarantined, 989 label rows, and 1154 manifest rows.
  F12tRMaLh6w was not used or forced.
- Labels and corners were frozen before the single v14 evaluation and
  were not altered after it. Frozen hashes:
  labels-additions.jsonl md5 afaeeb521b7e2d1a276bf42d0931686a,
  manifest-additions.jsonl md5 9dd1545d0e67eabf132add3a9bef0937,
  sign-evidence-iter22.json md5 75cc5509fb121ca941c27cd895d0fc86,
  sign-verify-iter22.json md5 dec6465da93392fc8891c3651c998f1d,
  corners.py md5 4daa8d444c314119a1918f34690eae75.
- Frozen v14 only (point head G36e1a10, model md5
  bba41fe595a94d9c34b24257110d19a2, plus bar head F2e2a275, bar DP,
  tau 0.55) was run exactly once, manual and auto corners, as an
  honest check. No iter22 candidate was scored, nothing was tuned on
  this set, and no other pristine set was scored. The coordinator may
  run one honest check of a candidate on this same frozen set later.
  These sources are thereafter honest-check only.
- Clearer-set caveat: this is mostly a clear separated overhead
  broadcast set, similar to iter20 and iter21, not a representative
  hard set. 5PO2LqCYwUQ contributes 6 of 21 labeled frames and
  hATV3x6dm9s contributes 5, so pooled numbers are source-weighted.
  Manual corners on hATV3x6dm9s, 6jwxF4zf03Y, and MTHtPeLo6PI use
  inner-field geometry where the physical bar is narrower or wider
  than a point column, or the layout shifts between games, so equal
  column strip geometry cannot align every column at once. That is
  visible in the manual versus auto split below and in sign sample
  ranges. Per-source numbers are in the metrics file.
- No canonical files were edited, checkpoint, labels, manifest, and
  pr-body were not touched, no merge was done, no push was made, and
  downloaded frames stay local in frames-local and were never
  committed. Mandatory Board and Photo review is retained.

## Counts

- Downloaded frames accounted for: 54, each exactly once as labeled
  or quarantined, asserted in build_additions.py against files on
  disk.
- Labeled: 21 frames from 6 new sources.
- Quarantined: 33 frames, each with a reason in
  labels-additions.jsonl.
- Manifest additions: 62 rows, 8 source rows and 54 frame rows, each
  with YouTube URL, timestamp for frame rows, and license recorded
  as unknown, local eval only.
- Failed extractions, not recorded as frames: hATV3x6dm9s at 3600,
  ILJNCyUr1g0 at 6000, 6jwxF4zf03Y at 2400, GffZVwuYlW4 at 300, and
  5PO2LqCYwUQ at 8100 (ffmpeg exit code 8 in each case).
- Projected canonical totals if the coordinator merges: labeled
  frames 455 plus 21 equals 476, labeled sources 105 plus 6 equals
  111, quarantined frames 533 plus 33 equals 566, label rows 989
  plus 54 equals 1043, manifest rows 1154 plus 62 equals 1216.
  DYeMddkyGOw and ILJNCyUr1g0 add manifest sources with no labeled
  frames, so they do not add to the labeled source count.

## Sources and difficulty mix

| Source | Title and channel | Appearance and difficulty | Labeled | Quarantined |
|---|---|---|---:|---:|
| 5PO2LqCYwUQ | 53rd Backgammon World Championship Main Pregame Show and Final, Backgammon Galaxy | clear separated, green field, orange and cream points, white vs black marbled, narrow bar | 6 | 3 |
| -aKMAhjf-jE | Women's Backgammon World Championship 2026 FINAL, Backgammon Galaxy | clear separated, purple field, pink and yellow points, white vs black, narrow bar | 2 | 7 |
| MTHtPeLo6PI | Backgammon Nordic Open 2016 XGM final, Steen Grønbech | clear separated, grey field, orange and yellow points, gold vs red metallic, layout shifts between games | 3 | 3 |
| hATV3x6dm9s | Final Masayuki Mochizuki vs Marc Olsen, FM Backgammon Organization | clear separated, blue field, pale blue points, white vs dark blue, narrow bar, 1280x720 | 5 | 2 |
| 6jwxF4zf03Y | FINALS Stream 2 40th Chicago Open, Ace Point Backgammon | clear separated, blue field, navy and white points, yellow vs red translucent, wide bar | 2 | 6 |
| GffZVwuYlW4 | İbrahim Karaca vs Vasily Chemokhonenko UBC Contender 2026 Istanbul, Ibrahim Karaca | clear separated, green field, pale and dark green points, white vs black, narrow bar | 3 | 1 |
| DYeMddkyGOw | Slavia Open 2025, Gianlazzaro Sanna | digital online board, not physical, excluded | 0 | 6 |
| ILJNCyUr1g0 | 2022 New York Metro ABT Championship Finals, USBGF | small board, red vs blue, top clipped by banner, break signs | 0 | 5 |

## Labeling and quarantine notes

- Exact positions only, 24 points plus bar plus borne off, same
  schema as iteration 21, iteration field 22. Every labeled frame
  totals exactly 15 positive and 15 negative including points, bar,
  and borne off, asserted in build_additions.py.
- Borne off inferred by remainder, flagged borne_off_inferred true,
  only where all points and bar were visible: 5PO2LqCYwUQ 7200
  borne 1 and 0, 9900 borne 0 and 1, 10800 borne 9 and 8,
  -aKMAhjf-jE 3600 borne 5 and 2, GffZVwuYlW4 2100 borne 0 and 6.
- Bar checkers labeled where visible: -aKMAhjf-jE 4200 negative 1,
  MTHtPeLo6PI 3600 positive 2, hATV3x6dm9s 4800 negative 3 and 5700
  positive 1, 6jwxF4zf03Y 4800 negative 1, GffZVwuYlW4 2700
  positive 1. Bar nonzero truth is 6 sides in the metrics
  bar_nonzero denominator.
- Quarantine reasons were mostly hands, arms, mid-move frames,
  break, commentary, title, and standings shots with no board, one
  physically piled stack with uncertain count on MTHtPeLo6PI 600,
  all six DYeMddkyGOw frames (digital board or title, sign not
  asserted), and all five ILJNCyUr1g0 frames (title, top clipped by
  banner, break signs, hand, sign not asserted). No label was
  guessed.
- Digital insets, analysis, clocks, score, and pip counts were not
  used for labels.

## Corners

- Manual inner-field corners in canonical TL, TR, BR, BL order are
  in corners.py, refit from tick overlays in overlays. A per-frame
  override is recorded for MTHtPeLo6PI 1500 (layout shifted right
  for that game).
- Several sources have bars narrower or wider than a point column,
  so equal-column strip geometry cannot align every column at once;
  inner-field corners were kept as the convention and the sign
  sampler shows the expected outliers on those sources, most
  visibly hATV3x6dm9s and 6jwxF4zf03Y.
- Auto corners were computed inside eval_pristine_iter22.py by the
  prior corner detector during the single evaluation and are in
  auto-corners-pristine-iter22.json.

## Sign verification

Method in sign-evidence-iter22.json: median RGB of a center disk on
the first checker of every occupied point in every labeled frame,
bilinear quad position at physical column centers (12 columns plus
one bar column), Rec709 Y. Cross-checked in sign-verify-iter22.json
by sign_verify.py with median and p30 luminance and redness. No
labeled source is sign ambiguous (smallest median gap 22.53 on
6jwxF4zf03Y, above the 10 unit ambiguity threshold) and no labels
were flipped. Positive is the lighter set on every labeled source,
including MTHtPeLo6PI gold over red and 6jwxF4zf03Y yellow over red.
DYeMddkyGOw and ILJNCyUr1g0 have no labeled frames, so their signs
are not asserted. Sample ranges on narrow and wide bar sources
include outliers from the geometry noted above; medians and the
cross-check agree in sign on every labeled source.

| Source | Positive | Median Y | Negative | Median Y | Gap | Verdict |
|---|---|---:|---|---:|---:|---|
| 5PO2LqCYwUQ | white | 254.22 | black | 67.08 | 187.14 | positive lighter verified, keep sign |
| -aKMAhjf-jE | white | 253.13 | black | 33.28 | 219.85 | positive lighter verified, keep sign |
| MTHtPeLo6PI | gold | 125.68 | red | 60.89 | 64.79 | positive lighter verified, keep sign |
| hATV3x6dm9s | white | 55.25 | blue | 20.00 | 35.25 | positive lighter verified, keep sign |
| 6jwxF4zf03Y | yellow | 27.46 | red | 4.93 | 22.53 | positive lighter verified, keep sign |
| GffZVwuYlW4 | white | 173.01 | black | 22.42 | 150.59 | positive lighter verified, keep sign |
| DYeMddkyGOw | white | n/a | red | n/a | n/a | no labeled frames, sign not asserted |
| ILJNCyUr1g0 | red | n/a | blue | n/a | n/a | no labeled frames, sign not asserted |

Cross-check gaps in sign-verify-iter22.json agree in sign on every
labeled source, from 21.01 on 6jwxF4zf03Y to 220.21 on -aKMAhjf-jE.

## Frozen v14 first evaluation (once, honest check only)

Exact means all 24 points plus both bar counts. Decline is min
chosen probability under 0.6 or bar margin under tau 0.55.

| Corners | Exact | Per-point | Mean corrections | Occupied | Empty | Bar nonzero | Bar FP | Decline tau | Confident wrong tau |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| manual | 0/21 | 71.2% | 7.10 | 55.4% | 87.8% | 2/6 | 0 | 100% | 0 |
| auto | 2/21 | 80.0% | 4.90 | 74.4% | 85.8% | 4/6 | 0 | 100% | 0 |

Per source, manual exact: all sources 0, per-point -aKMAhjf-jE
91.7%, 5PO2LqCYwUQ 88.9%, GffZVwuYlW4 87.5%, MTHtPeLo6PI 63.9%,
6jwxF4zf03Y 62.5%, hATV3x6dm9s 40.0% (occupied 27.5%). Auto exact:
hATV3x6dm9s 2/5 (94.2% per-point), all other sources 0, per-point
-aKMAhjf-jE 91.7%, GffZVwuYlW4 86.1%, 5PO2LqCYwUQ 70.8%,
6jwxF4zf03Y 70.8%, MTHtPeLo6PI 66.7%. The manual versus auto
reversal on hATV3x6dm9s and 5PO2LqCYwUQ is a corner geometry
effect on this frozen set, recorded as is with no rerun and no
tuning. Full per-source and macro numbers are in
metrics-pristine-iter22-first-eval.json, per-frame predictions in
per-frame-v14-bardp-manual-pristine-iter22.jsonl and
per-frame-v14-bardp-auto-pristine-iter22.jsonl, console log in
eval-pristine-iter22.log. Clearer-set caveat above applies; do not
compare pooled numbers across pristine sets without the source mix.

## Files

- labels-additions.jsonl, 54 rows, 21 labeled and 33 quarantined.
- manifest-additions.jsonl, 62 rows with provenance URL, timestamp,
  and license unknown, local eval only.
- corners.py, manual corners including per-frame override.
- sign-evidence-iter22.json and sign-verify-iter22.json.
- metrics-pristine-iter22-first-eval.json,
  per-frame-v14-bardp-manual-pristine-iter22.jsonl,
  per-frame-v14-bardp-auto-pristine-iter22.jsonl,
  auto-corners-pristine-iter22.json, eval-pristine-iter22.log.
- Scripts: search.py, fetch.py, contact.py, ticks.py, crops.py,
  build_additions.py, sign_verify.py, eval_pristine_iter22.py.
- Frames local only in frames-local, overlays local only in
  overlays. Neither should be committed.

## Reproduce commands

Run from ~/workspace/board-vision-sim-loop/iter22-data. Fetching is
shown for provenance; frames are already local and the evaluation
must not be rerun on this set except for the one coordinator
candidate honest check on the same frozen labels.

    python3 search.py "Monte Carlo backgammon championship final live" "Copenhagen backgammon open final stream" "German backgammon championship final live board" "Bulgarian backgammon open final live" "Cyprus backgammon championship final stream" "backgammon world championship final live stream board" "Istanbul backgammon open final live" "Spanish backgammon championship final live"
    python3 fetch.py 5PO2LqCYwUQ 1800 3600 4500 5400 6300 7200 9000 9900 10800
    python3 fetch.py -aKMAhjf-jE 900 1800 2400 3000 3600 4200 5400 6000 6600
    python3 fetch.py MTHtPeLo6PI 600 1500 2400 3600 4800 6000
    python3 fetch.py DYeMddkyGOw 600 1500 2400 3600 4800 5700
    python3 fetch.py hATV3x6dm9s 600 1500 2400 3300 4800 5700 6600
    python3 fetch.py ILJNCyUr1g0 600 1500 2400 3600 4800
    python3 fetch.py 6jwxF4zf03Y 600 1500 2700 3600 4200 4800 5700 6600
    python3 fetch.py GffZVwuYlW4 900 1500 2100 2700
    python3 contact.py 5PO2LqCYwUQ -aKMAhjf-jE MTHtPeLo6PI DYeMddkyGOw hATV3x6dm9s ILJNCyUr1g0 6jwxF4zf03Y GffZVwuYlW4
    python3 ticks.py 5PO2LqCYwUQ -aKMAhjf-jE MTHtPeLo6PI hATV3x6dm9s ILJNCyUr1g0 6jwxF4zf03Y GffZVwuYlW4
    python3 crops.py 5PO2LqCYwUQ -aKMAhjf-jE MTHtPeLo6PI hATV3x6dm9s ILJNCyUr1g0 6jwxF4zf03Y GffZVwuYlW4
    python3 build_additions.py
    python3 sign_verify.py
    python3 eval_pristine_iter22.py

## Coordinator merge decision

Ready for coordinator merge as additions only. The v14 first
evaluation above is spent; a candidate may get one honest check on
this same frozen set if training passes guardrails. No canonical
file, checkpoint, or label merge was done in this iteration.
