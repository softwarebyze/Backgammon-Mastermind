# Iteration 19 DATA results, varied difficulty pristine mix

## Honesty flags

- New sources only. Candidates were filtered against the canonical
  data-manifest.jsonl by search.py, and build_additions.py asserts no
  source id is already in the canonical manifest. Canonical state at
  start was verified from files as 385 labeled, 87 labeled sources,
  459 quarantined.
- Labels and corners were frozen before evaluation. Frozen hashes:
  labels-additions.jsonl md5 4bfbd58be323625f3827d0c16921d953,
  manifest-additions.jsonl md5 285163224d57e0f22275c66eb43869e6,
  sign-evidence-iter19.json md5 c64c8a7842c3767f1c463a4c309d9460,
  sign-verify-iter19.json md5 967bb7ff1ff0923de48771c800a21d23,
  corners.py md5 f94e968c51875fa79e3532ca50c30dcc.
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

## Counts

- Downloaded frames accounted for: 47.
- Labeled: 22 frames from 6 new sources.
- Quarantined: 25 frames, each with a reason in labels-additions.jsonl.
- Manifest additions: 53 rows, 6 source rows and 47 frame rows, each
  with YouTube URL, timestamp for frame rows, and license recorded as
  unknown, local eval only.
- Failed extraction, ffmpeg exit code 8, not recorded as a frame:
  AXm7pL3y2vQ at 4800. A seventh candidate with a leading dash in its
  id was not fetched and is not recorded.
- Projected canonical totals if the coordinator merges: labeled frames
  385 plus 22 equals 407, labeled sources 87 plus 6 equals 93,
  quarantined frames 459 plus 25 equals 484.

## Sources and difficulty mix

Varied difficulty as requested: 2 clear separated, 2 clear medium,
2 hard.

| Source | Title and channel | Appearance and difficulty | Labeled | Quarantined |
|---|---|---|---:|---:|
| 4UruOwdoyu8 | Main Event Final, Backgammon World Championship 2026, Backgammon Galaxy | clear separated, white field, blue and black points, blue-gray vs black | 4 | 4 |
| A134UobahAw | Final, Backgammon World Championship 2021, Mochy Backgammon | clear separated, navy field, white and blue points, white vs black, analysis inset ignored | 4 | 4 |
| FT_HXViJxqE | California State Backgammon Championship Main Event, USBGF | clear medium, navy field, white and blue points, white vs blue | 4 | 4 |
| w2iF-lNTzMs | 2019 Michigan Summer Backgammon Open Finals, USBGF | clear medium, blue field, white and blue points, white vs red | 4 | 4 |
| bG-n41zS19g | Panhellenic Championship Final 2025, Greek broadcast | hard, 854x480 low resolution, pale glare field, cream patterned vs black patterned | 4 | 4 |
| AXm7pL3y2vQ | Mochy vs Konstantino Mitrelis, 6th Cyprus Open, Mochy Backgammon | hard, tilted perspective, cream field, red and black points, white vs black | 2 | 5 |

## Labeling and quarantine notes

- Exact positions only, 24 points plus bar plus borne off, same schema
  as iteration 18. Every labeled frame totals exactly 15 positive and
  15 negative including points, bar, and borne off, asserted in
  build_additions.py. Every frame file on disk is accounted for exactly
  once as labeled or quarantined, also asserted. Totals assertions
  caught and quarantined w2iF-lNTzMs 4800, off by one red checker in
  overlapping bottom stacks, and corrected two stack counts on
  A134UobahAw from the crops before freezing.
- Borne off inferred by remainder, flagged borne_off_inferred true, only
  where all points and bar were visible: 4UruOwdoyu8 1500 borne 0 and
  10, A134UobahAw 1500 borne 2 and 7, bG-n41zS19g 3600 borne 0 and 8,
  bG-n41zS19g 6000 borne 0 and 2.
- Bar checkers labeled where visible: 4UruOwdoyu8 3600 negative 1,
  A134UobahAw 3000 positive 1, FT_HXViJxqE 2400 and 3600 positive 1,
  FT_HXViJxqE 7800 negative 1, bG-n41zS19g 2400 negative 1,
  bG-n41zS19g 6000 positive 1 and negative 1, AXm7pL3y2vQ 3000
  negative 1.
- Quarantine reasons were mostly hands, arms, or mid-move frames.
  Other reasons: on-break sign at FT_HXViJxqE 4800, dice in motion at
  FT_HXViJxqE 1500, overlapping stack counts ambiguous at
  bG-n41zS19g 900 and 1500 and AXm7pL3y2vQ 600, 900 and 4200, and a
  pale bar checker ambiguous at bG-n41zS19g 7800. No position, count,
  bar checker, or borne-off count was guessed. Digital insets,
  analysis, clocks, score, and pip counts were not used for labels.

## Corners

- Manual inner-field corners in canonical TL, TR, BR, BL order are in
  corners.py. Auto corners are in auto-corners-pristine-iter19.json.
  Post-evaluation comparison is in auto-corner-refits-iter19.json. No
  corners were changed after evaluation and evaluation was not rerun.
- Corner refits from tick overlays: first guesses for 4UruOwdoyu8,
  FT_HXViJxqE, w2iF-lNTzMs and bG-n41zS19g included the trays and were
  narrowed to the physical inner field, and the AXm7pL3y2vQ quad was
  tilted to match the perspective board. Corners stay on the physical
  inner field rather than being stretched to force canonical tick
  alignment.
- Auto-corner failures: both AXm7pL3y2vQ auto quads are far from the
  manual tilted quad, one extending past the right frame edge and one
  shifted left into the table, consistent with auto occupied accuracy
  of 4.8 percent on that source. Auto right edges sit inside the manual
  right edge on A134UobahAw and FT_HXViJxqE, yet FT auto per-point
  accuracy is the best cell in this set.

## Sign verification

Method in sign-evidence-iter19.json: median RGB of a center disk on the
first checker of every occupied point in every labeled frame, bilinear
quad position at physical column centers (12 columns plus one bar
column), Rec709 Y. Cross-checked in sign-verify-iter19.json by
sign_verify.py with median and p30 luminance and redness. No new source
is sign ambiguous and no labels were flipped. Positive is the lighter
set on every source. AXm7pL3y2vQ has the smallest gap and several
samples land off checker on the tilted board, so its median gap is
flagged here, but the white vs black sets are visually unambiguous and
the sign was kept, not flipped or guessed.

| Source | Positive | Median Y | Negative | Median Y | Gap | Verdict |
|---|---|---:|---|---:|---:|---|
| 4UruOwdoyu8 | blue-gray | 113.44 | black | 39.61 | 73.83 | positive lighter verified, keep sign |
| A134UobahAw | white | 241.57 | black | 133.61 | 107.96 | positive lighter verified, keep sign |
| FT_HXViJxqE | white | 251.95 | blue | 147.98 | 103.97 | positive lighter verified, keep sign |
| w2iF-lNTzMs | white | 194.56 | red | 32.61 | 161.95 | positive lighter verified, keep sign |
| bG-n41zS19g | cream | 151.63 | black | 59.08 | 92.55 | positive lighter verified, keep sign |
| AXm7pL3y2vQ | white | 39.50 | black | 27.28 | 12.22 | positive lighter verified, keep sign, smallest gap flagged |

Cross-check gaps in sign-verify-iter19.json agree in sign and rough
size on every source, from 13.58 on AXm7pL3y2vQ to 162.18 on
w2iF-lNTzMs. Some individual samples land off checker on the tilted
and low-resolution boards, so medians, not ranges, carry the verdict.

## First-evaluation frozen v14 metrics, honest check only

Exact means all 24 points plus both bar counts. Decline at tau 0.55,
decline threshold 0.6. Full numbers in
metrics-pristine-iter19-first-eval.json, per-frame predictions in
per-frame-v14-bardp-manual-pristine-iter19.jsonl and
per-frame-v14-bardp-auto-pristine-iter19.jsonl.

Overall, 22 frames:

| Corners | Exact | Per-point | Mean corrections | Empty acc | Occupied acc | Decline | Decline at tau | Confident wrong | Confident wrong at tau |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Manual | 0/22 | 66.9% | 8.23 | 91.6% | 42.3% | 100% | 100% | 0 | 0 |
| Auto | 0/22 | 68.6% | 7.86 | 91.3% | 46.0% | 100% | 100% | 0 | 0 |

Bar: manual nonzero bar found 3/9 with 0 false positives, auto 2/9
with 0 false positives. Accepted exact at tau 0 for both corner sets.

Per source, manual then auto per-point accuracy:

| Source | Frames | Manual exact | Manual per-point | Manual corrections | Manual occupied | Auto exact | Auto per-point | Auto corrections | Auto occupied |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4UruOwdoyu8 | 4 | 0/4 | 56.2% | 10.75 | 14.3% | 0/4 | 58.3% | 10.25 | 18.4% |
| A134UobahAw | 4 | 0/4 | 75.0% | 6.25 | 64.0% | 0/4 | 72.9% | 6.75 | 62.0% |
| FT_HXViJxqE | 4 | 0/4 | 82.3% | 4.50 | 66.0% | 0/4 | 89.6% | 2.75 | 80.9% |
| w2iF-lNTzMs | 4 | 0/4 | 65.6% | 8.25 | 37.7% | 0/4 | 72.9% | 6.50 | 50.9% |
| bG-n41zS19g | 4 | 0/4 | 58.3% | 10.50 | 28.9% | 0/4 | 56.2% | 11.25 | 35.6% |
| AXm7pL3y2vQ | 2 | 0/2 | 60.4% | 10.00 | 42.9% | 0/2 | 54.2% | 11.50 | 4.8% |

Context only, not a tuning signal: FT_HXViJxqE white vs blue reads
best at 82.3 percent manual and 89.6 percent auto per-point, while the
clear separated blue-gray vs black 4UruOwdoyu8 board is weakest on
occupied accuracy at 14.3 percent manual despite 100 percent empty
accuracy, and the hard Greek glare and Cyprus tilted boards remain
weak. Occupied accuracy lags empty accuracy by a wide margin, and
decline logic declines everything at tau with zero confident wrong.
No tuning was done on these sources.

## Files

- labels-additions.jsonl, 47 rows, 22 labeled and 25 quarantined.
- manifest-additions.jsonl, 53 rows with provenance URL, timestamp, and
  license unknown, local eval only.
- corners.py, manual corners.
- sign-evidence-iter19.json and sign-verify-iter19.json.
- auto-corners-pristine-iter19.json and auto-corner-refits-iter19.json.
- metrics-pristine-iter19-first-eval.json.
- per-frame-v14-bardp-manual-pristine-iter19.jsonl and
  per-frame-v14-bardp-auto-pristine-iter19.jsonl.
- Scripts: search.py, fetch.py, contact.py, ticks.py, crops.py,
  build_additions.py, sign_verify.py, eval_pristine_iter19.py.
- Frames local only in frames-local, overlays local only in overlays.
  Neither should be committed.

## Coordinator merge decision

Ready for coordinator merge as additions only. No canonical file,
checkpoint, or label merge was done in this iteration.
