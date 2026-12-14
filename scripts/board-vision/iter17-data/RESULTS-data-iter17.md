# Iteration 17 DATA results, hard pristine mix

## Honesty flags

- New sources only. Every candidate was filtered against the canonical
  data-manifest.jsonl by search.py, and build_additions.py asserts no
  source id is already in the canonical manifest.
- Labels and corners were frozen before evaluation. Frozen hashes:
  labels-additions.jsonl md5 178c8bfdb7a03fe9ee5386cc0ea9f6ae,
  manifest-additions.jsonl md5 2d7692df6db5239162a4f16e622b0b6f,
  sign-evidence-iter17.json md5 9c0a3e39fa3349681b64b54b86ea3981,
  corners.py md5 b07afaaa0e7a4b59282b0b584a961ecd.
- Frozen candidate v14 was run exactly once on the new 22 labeled frames
  only, manual and auto corners. Model file
  model_v14_candidateG36e1a10.npz md5
  bba41fe595a94d9c34b24257110d19a2, point head G36e1a10, bar head
  F2e2a275 frozen, bar DP, bar margin tau 0.55, decline threshold 0.6.
  This is a first-evaluation honest check only. These sources are
  thereafter honest-check only, never for training, tuning, or selection.
- No canonical files were edited, checkpoint.json was not edited, no
  merge was done, no push was made, and downloaded frames stay local in
  frames-local and were never committed. Mandatory Board and Photo
  review is retained.
- Japan F12tRMaLh6w remains sign ambiguous, excluded from sign-sensitive
  training and selection, and was not flipped. Cyprus d1bnF87b-co sign
  remains verified positive black from iteration 16. Neither source is
  part of this iteration.

## Counts

- Downloaded frames accounted for: 53.
- Labeled: 22 frames from 7 new sources.
- Quarantined: 31 frames, each with a reason in labels-additions.jsonl.
- Manifest additions: 60 rows, 7 source rows and 53 frame rows, each
  with YouTube URL, timestamp for frame rows, and license recorded as
  unknown, local eval only.
- Failed extractions, ffmpeg exit code 8, not recorded as frames:
  Danish xQ9SUC24LW0 at 1200s and German KyK2uDeG8vs at 1200s were
  rejected probes with no frames kept. Within kept sources, failed
  timestamps were Z-xqCWmIwBI 2400 and 3000, ij4Je8qkEcQ 600,
  KkufI2akRvk 600 and 3000, and CjozzNjM-x0 1950.
- Projected canonical totals if the coordinator merges: labeled frames
  341 plus 22 equals 363, labeled sources 73 plus 7 equals 80,
  quarantined frames 398 plus 31 equals 429.

## Sources and difficulty mix

Deliberately harder than the iteration 16 easy high-contrast set. Six of
seven sources are hard by palette, lighting, resolution, perspective, or
board rotation. One medium source is included for difficulty spread.

| Source | Title and channel | Appearance and difficulty | Labeled | Quarantined |
|---|---|---|---:|---:|
| 5MON9RTEP_k | UK Open 2017 Masters Final, The UK Backgammon Federation | hard, dark gray field, black and white points, yellow vs black, glare | 3 | 8 |
| Z-xqCWmIwBI | FINAL Erkul Sen and Jakob Garal, FM Backgammon Organization | hard, dark wood field, orange and pale wood points, cream vs glossy maroon | 4 | 3 |
| ij4Je8qkEcQ | 2018 Cherry Blossom Championship Division Final, USBGF | hard, cream field, red and tan points, cream vs red | 3 | 4 |
| KkufI2akRvk | Backgammon 2018 ABT Final Tampa Florida, Cafe Cafe Backgammon | hard, 640x480 low resolution, gray field, orange and black points, white vs black, tilted perspective | 2 | 4 |
| lZRgRBuHNw0 | 2017 NEBC Championships Final, New England Backgammon Club | hard, 852x480 dim light, cream field, green and dark points, yellow vs green marbled | 4 | 2 |
| CjozzNjM-x0 | Kazan Superjackpot Finals, Timur Azizov | hard, dark green field, red and white points, red vs black, board long axis vertical | 2 | 9 |
| tIwDcw01D_k | Swedish Open FINAL, Backgammon News | medium, navy field, pale blue and cream points, cream vs dark blue glossy, older 720p | 4 | 1 |

## Labeling and quarantine notes

- Exact positions only, 24 points plus bar plus borne off, same schema
  as iteration 16. Every labeled frame totals exactly 15 positive and
  15 negative including points, bar, and borne off, asserted in
  build_additions.py. Every frame file on disk is accounted for exactly
  once as labeled or quarantined, also asserted.
- Borne off inferred by remainder, flagged borne_off_inferred true, only
  where all points and bar were visible: Z-xqCWmIwBI 600 and 2700,
  ij4Je8qkEcQ 900, CjozzNjM-x0 300 and 1050, tIwDcw01D_k 4800.
- Bar checkers labeled where visible: ij4Je8qkEcQ 2400 positive 1,
  KkufI2akRvk 1200 positive 1, lZRgRBuHNw0 3600 negative 1,
  CjozzNjM-x0 300 positive 1.
- Quarantine reasons were mostly hands, arms, or mid-move frames.
  Other reasons: posters occluding the Swedish board at 2400, paper and
  hand at Cherry Blossom 3000, and tall overlapping black stacks with
  ambiguous count at Cafe Cafe 2700. No position, count, bar checker, or
  borne-off count was guessed.

## Corners

- Manual inner-field corners in canonical TL, TR, BR, BL order are in
  corners.py, with per-frame overrides for the Swedish board shift at
  3600 and 4800. Auto corners are in auto-corners-pristine-iter17.json.
- Corner refits from tick overlays: UK vertical span narrowed from
  y 60 to 625 down to y 85 to 615 after sign samples landed on the case;
  Cherry Blossom width narrowed from x 45 to 785 to x 50 to 770; Cafe
  Cafe perspective quad refit and left edge moved right to x 125 and
  115; Kazan canonical quad shifted up a half row to y 130 to 655;
  Swedish per-frame refits at 3600 and 4800 where the board shifted
  right. Tick lines were rechecked after refits.

## Sign verification

Method in sign-evidence-iter17.json: median RGB of a center disk on the
first checker of every occupied point in every labeled frame, bilinear
quad position from manual corners, Rec709 Y. Cross-checked in
sign-verify-iter17.json by sign_verify.py with median and p30 luminance
and redness. No new source is sign ambiguous. No labels were flipped.

| Source | Positive | Median Y | Negative | Median Y | Gap | Verdict |
|---|---|---:|---|---:|---:|---|
| 5MON9RTEP_k | yellow | 128.82 | black | 61.48 | 67.34 | positive lighter verified, keep sign |
| Z-xqCWmIwBI | cream | 173.81 | maroon | 67.97 | 105.84 | positive lighter verified, keep sign |
| ij4Je8qkEcQ | cream | 149.47 | red | 37.58 | 111.89 | positive lighter verified, keep sign |
| KkufI2akRvk | white | 191.41 | black | 39.83 | 151.58 | positive lighter verified, keep sign |
| lZRgRBuHNw0 | yellow | 90.46 | green | 47.22 | 43.24 | positive lighter verified, keep sign |
| CjozzNjM-x0 | red | 50.57 | black | 31.01 | 19.56 | positive lighter verified, keep sign, smallest gap, hue separation clear with median redness 81 vs 3 |
| tIwDcw01D_k | cream | 246.90 | dark blue | 59.11 | 187.79 | positive lighter verified, keep sign |

## First-evaluation frozen v14 metrics, honest check only

Exact means all 24 points plus both bar counts. Decline at tau 0.55,
decline threshold 0.6. Full numbers in
metrics-pristine-iter17-first-eval.json, per-frame predictions in
per-frame-v14-bardp-manual-pristine-iter17.jsonl and
per-frame-v14-bardp-auto-pristine-iter17.jsonl.

Overall, 22 frames:

| Corners | Exact | Per-point | Mean corrections | Empty acc | Occupied acc | Decline | Decline at tau | Confident wrong | Confident wrong at tau |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Manual | 0/22 | 70.8% | 7.23 | 91.6% | 52.0% | 100% | 100% | 0 | 0 |
| Auto | 0/22 | 58.7% | 10.09 | 77.3% | 41.9% | 100% | 100% | 0 | 0 |

Bar: manual nonzero bar found 0/4 with 1 false positive, auto 0/4 with
0 false positives. Accepted exact at tau 0 for both corner sets.

Per source, manual then auto per-point accuracy:

| Source | Frames | Manual exact | Manual per-point | Manual corrections | Manual occupied | Auto exact | Auto per-point | Auto corrections | Auto occupied |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 5MON9RTEP_k | 3 | 0/3 | 66.7% | 8.00 | 46.5% | 0/3 | 52.8% | 11.33 | 39.5% |
| CjozzNjM-x0 | 2 | 0/2 | 47.9% | 13.50 | 11.5% | 0/2 | 22.9% | 19.00 | 3.8% |
| KkufI2akRvk | 2 | 0/2 | 52.1% | 12.00 | 34.6% | 0/2 | 33.3% | 16.50 | 11.5% |
| Z-xqCWmIwBI | 4 | 0/4 | 82.3% | 4.25 | 83.0% | 0/4 | 78.1% | 5.25 | 76.6% |
| ij4Je8qkEcQ | 3 | 0/3 | 80.6% | 5.00 | 60.0% | 0/3 | 76.4% | 6.00 | 51.4% |
| lZRgRBuHNw0 | 4 | 0/4 | 62.5% | 9.25 | 30.0% | 0/4 | 31.2% | 16.75 | 2.0% |
| tIwDcw01D_k | 4 | 0/4 | 84.4% | 3.75 | 74.0% | 0/4 | 88.5% | 2.75 | 80.0% |

Context only, not a tuning signal: this hard mix at 70.8% manual
per-point sits between pristine32 hard at about 60% and pristine20
iteration 16 easy at 91.5%, which confirms the set is materially harder
than iteration 16. Weak themes observed only, with no tuning on these
sources: red vs black on a rotated board and low-resolution tilted or
dim boards are weakest, occupied accuracy lags empty accuracy by a wide
margin, auto corners lose about 12 points of per-point accuracy overall
and fail hardest on the rotated, low-resolution, and dim sources, and
the decline logic declines everything at tau with zero confident wrong.

## Files

- labels-additions.jsonl, 53 rows, 22 labeled and 31 quarantined.
- manifest-additions.jsonl, 60 rows with provenance URL, timestamp, and
  license unknown, local eval only.
- corners.py, manual corners and per-frame overrides.
- sign-evidence-iter17.json and sign-verify-iter17.json.
- auto-corners-pristine-iter17.json.
- metrics-pristine-iter17-first-eval.json.
- per-frame-v14-bardp-manual-pristine-iter17.jsonl and
  per-frame-v14-bardp-auto-pristine-iter17.jsonl.
- Scripts: search.py, fetch.py, contact.py, ticks.py, crops.py,
  build_additions.py, sign_verify.py, eval_pristine_iter17.py.
- Frames local only in frames-local, overlays local only in overlays.
  Neither should be committed.

## Coordinator merge decision

Ready for coordinator merge as additions only. No canonical file,
checkpoint, or label merge was done in this iteration.
