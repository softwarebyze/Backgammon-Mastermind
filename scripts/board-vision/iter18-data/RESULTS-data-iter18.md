# Iteration 18 DATA results, varied difficulty pristine mix

## Honesty flags

- New sources only. Every candidate was filtered against the canonical
  data-manifest.jsonl by search.py, and build_additions.py asserts no
  source id is already in the canonical manifest. Canonical state at
  start was confirmed as 363 labeled, 80 labeled sources, 429
  quarantined.
- Labels and corners were frozen before evaluation. Frozen hashes:
  labels-additions.jsonl md5 ac3e8cdf6778aef3779368fd080880dc,
  manifest-additions.jsonl md5 53a6047f38da97aa60c44a24c348d17e,
  sign-evidence-iter18.json md5 7d69dc5f1870bad2fd309be2213d2042,
  corners.py md5 aad7311f8e2316898fcb87e83544ae56.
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

- Downloaded frames accounted for: 52.
- Labeled: 22 frames from 7 new sources.
- Quarantined: 30 frames, each with a reason in labels-additions.jsonl.
- Manifest additions: 59 rows, 7 source rows and 52 frame rows, each
  with YouTube URL, timestamp for frame rows, and license recorded as
  unknown, local eval only.
- Rejected probes, frames deleted and not recorded as additions:
  hzDEHGnCUAk was a digital board on a monitor and 88air4vNxmU was an
  online board, neither is a physical board photo source.
- Failed extractions, ffmpeg exit code 8, not recorded as frames:
  UVARmSFits0 at 4800 and 2100, nd1jVdIdUsw at 4200.
- Projected canonical totals if the coordinator merges: labeled frames
  363 plus 22 equals 385, labeled sources 80 plus 7 equals 87,
  quarantined frames 429 plus 30 equals 459.

## Sources and difficulty mix

Varied difficulty as requested, not only hard: 2 clear separated, 3
clear medium, 2 hard.

| Source | Title and channel | Appearance and difficulty | Labeled | Quarantined |
|---|---|---|---:|---:|
| PWIJ3yP0Mog | Backgammon World Championship 2024 Intermediate Final, Backgammon Galaxy | clear separated, bright blue field, pale blue points, white vs dark blue | 3 | 6 |
| 2_2fALW1wLM | Las Vegas Open Finals, Backgammon Galaxy | clear separated, sage green field, pale points, white vs black marbled | 4 | 3 |
| GiYJP2DM2yc | Nordic Open 2024 Backgammon Semifinals, Backgammon Odyssey | clear medium, black field, yellow and white points, white vs black, XG inset ignored | 3 | 5 |
| TZJjUApU6UY | Finale Orlowski and Rattinger, Deutscher Backgammon-Verband | clear medium, cream field, navy and tan points, white vs black, green overlay panel | 3 | 5 |
| nd1jVdIdUsw | 2024 Dubai Oasis Masters Final, Backgammon Galaxy | clear medium, gray field, white and blue points, white vs brown, XG inset ignored | 3 | 3 |
| B7O7UitabM0 | 2016 WC Championship Main Final, USBGF | hard, 640x360 low resolution, cream field, blue and black points, light blue-gray vs black, camera shadow | 3 | 4 |
| UVARmSFits0 | Havmoller vs Feher Nordic Open 2017, Backgammon News | hard, fisheye barrel distortion, gray field, white and black points, cream marbled vs red marbled | 3 | 4 |

## Labeling and quarantine notes

- Exact positions only, 24 points plus bar plus borne off, same schema
  as iteration 17. Every labeled frame totals exactly 15 positive and
  15 negative including points, bar, and borne off, asserted in
  build_additions.py. Every frame file on disk is accounted for exactly
  once as labeled or quarantined, also asserted. Totals assertions
  caught and quarantined two frames that first looked labelable:
  GiYJP2DM2yc 2400 and B7O7UitabM0 900, each off by one checker.
- Borne off inferred by remainder, flagged borne_off_inferred true, only
  where all points and bar were visible: PWIJ3yP0Mog 7200 borne 9 and 8,
  TZJjUApU6UY 6000 borne 0 and 2, B7O7UitabM0 4200 borne 0 and 1,
  B7O7UitabM0 9600 borne 2 and 0.
- Bar checkers labeled where visible: GiYJP2DM2yc 1500 positive 1,
  TZJjUApU6UY 5100 negative 1, UVARmSFits0 2400 positive 1,
  nd1jVdIdUsw 5400 positive 1.
- Quarantine reasons were mostly hands, arms, or mid-move frames.
  Other reasons: pregame and on-break shots with no board at
  PWIJ3yP0Mog 900 and 6000, dice cup occluding points at
  2_2fALW1wLM 4200, tray checker ambiguous against totals at
  2_2fALW1wLM 9600 and B7O7UitabM0 6000, and overlapping stack counts
  ambiguous in totals at GiYJP2DM2yc 2400 and 3300. No position, count,
  bar checker, or borne-off count was guessed. Digital insets, XG
  analysis, clocks, score, and pip counts were not used for labels.

## Corners

- Manual inner-field corners in canonical TL, TR, BR, BL order are in
  corners.py. Auto corners are in auto-corners-pristine-iter18.json.
  Post-evaluation comparison and refit suggestions are in
  auto-corner-refits-iter18.json. No corners were changed after
  evaluation and evaluation was not rerun.
- Corner refits from tick overlays and sign samples: first guesses for
  GiYJP2DM2yc, B7O7UitabM0, and UVARmSFits0 were shifted left and too
  narrow, TZJjUApU6UY first guess included the green overlay panel,
  Las Vegas and PWIJ right edges were widened to include the last
  column, B7O7UitabM0 left edge moved right to x146 after sign samples
  landed on the tray, and vertical edges on the Galaxy-layout boards
  (PWIJ3yP0Mog, 2_2fALW1wLM, GiYJP2DM2yc, nd1jVdIdUsw) were refit
  shorter and lower after sign samples landed on table and frame.
  Corners stay on the physical inner field rather than being stretched
  to force canonical tick alignment, since tick lines use a wide-bar
  strip layout and sit left of checker centers on narrow-bar boards.
- Auto-corner failures: 2_2fALW1wLM 2400 auto left edge x64 includes
  the left tray, and TZJjUApU6UY 5100 auto quad is too narrow. Manual
  quads are the refits for both. The reverse also occurred:
  GiYJP2DM2yc manual right edge x1173 likely extends into the tray and
  the auto quad right edge x1088 is the suggested coordinator refit,
  supported by manual per-point 66.7 percent versus auto 93.1 percent
  on that source. If the coordinator applies that refit, any rerun is
  a second evaluation, not a first evaluation.

## Sign verification

Method in sign-evidence-iter18.json: median RGB of a center disk on the
first checker of every occupied point in every labeled frame, bilinear
quad position at physical column centers (12 columns plus one bar
column), Rec709 Y. Cross-checked in sign-verify-iter18.json by
sign_verify.py with median and p30 luminance and redness. No new source
is sign ambiguous. No labels were flipped. Positive is the lighter set
on every source.

| Source | Positive | Median Y | Negative | Median Y | Gap | Verdict |
|---|---|---:|---|---:|---:|---|
| PWIJ3yP0Mog | white | 234.96 | dark blue | 13.07 | 221.89 | positive lighter verified, keep sign |
| 2_2fALW1wLM | white | 85.35 | black | 12.37 | 72.98 | positive lighter verified, keep sign |
| GiYJP2DM2yc | white | 254.71 | black | 33.55 | 221.16 | positive lighter verified, keep sign |
| TZJjUApU6UY | white | 208.87 | black | 35.34 | 173.53 | positive lighter verified, keep sign |
| B7O7UitabM0 | light blue-gray | 92.36 | black | 62.15 | 30.21 | positive lighter verified, keep sign, smallest gap |
| UVARmSFits0 | cream | 118.57 | red | 74.23 | 44.34 | positive lighter verified, keep sign |
| nd1jVdIdUsw | white | 204.98 | brown | 54.16 | 150.82 | positive lighter verified, keep sign |

Cross-check gaps in sign-verify-iter18.json agree in sign and rough
size on every source, from 41.5 on UVARmSFits0 to 221.75 on
PWIJ3yP0Mog. Some individual samples land off checker on the fisheye
and low-resolution boards, so medians, not ranges, carry the verdict.

## First-evaluation frozen v14 metrics, honest check only

Exact means all 24 points plus both bar counts. Decline at tau 0.55,
decline threshold 0.6. Full numbers in
metrics-pristine-iter18-first-eval.json, per-frame predictions in
per-frame-v14-bardp-manual-pristine-iter18.jsonl and
per-frame-v14-bardp-auto-pristine-iter18.jsonl.

Overall, 22 frames:

| Corners | Exact | Per-point | Mean corrections | Empty acc | Occupied acc | Decline | Decline at tau | Confident wrong | Confident wrong at tau |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Manual | 2/22 | 69.3% | 7.41 | 89.5% | 50.0% | 100% | 100% | 0 | 0 |
| Auto | 1/22 | 74.4% | 6.18 | 91.1% | 58.5% | 100% | 100% | 0 | 0 |

Bar: manual nonzero bar found 3/4 with 0 false positives, auto 3/4
with 0 false positives. The missed bar frame is UVARmSFits0 2400 under
both corner sets. Accepted exact at tau 0 for both corner sets.

Per source, manual then auto per-point accuracy:

| Source | Frames | Manual exact | Manual per-point | Manual corrections | Manual occupied | Auto exact | Auto per-point | Auto corrections | Auto occupied |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| PWIJ3yP0Mog | 3 | 1/3 | 94.4% | 1.33 | 91.9% | 1/3 | 93.1% | 1.67 | 89.2% |
| 2_2fALW1wLM | 4 | 1/4 | 83.3% | 4.00 | 73.8% | 0/4 | 69.8% | 7.25 | 64.3% |
| GiYJP2DM2yc | 3 | 0/3 | 66.7% | 8.00 | 56.1% | 0/3 | 93.1% | 1.67 | 87.8% |
| TZJjUApU6UY | 3 | 0/3 | 63.9% | 8.67 | 23.5% | 0/3 | 68.1% | 7.67 | 35.3% |
| nd1jVdIdUsw | 3 | 0/3 | 79.2% | 5.00 | 72.5% | 0/3 | 83.3% | 4.00 | 77.5% |
| B7O7UitabM0 | 3 | 0/3 | 50.0% | 12.00 | 12.8% | 0/3 | 56.9% | 10.33 | 23.1% |
| UVARmSFits0 | 3 | 0/3 | 43.1% | 14.00 | 13.5% | 0/3 | 58.3% | 10.33 | 27.0% |

Context only, not a tuning signal: the clear separated PWIJ3yP0Mog
board reads at 94.4 percent manual per-point with an exact frame, and
Las Vegas clear at 83.3 percent with an exact frame, while the hard
fisheye and low-resolution boards remain weakest at 43.1 and 50.0
percent manual. Auto corners beat manual overall here, driven by the
GiYJP2DM2yc manual quad issue noted above, and lose most on Las Vegas
where one auto quad included the tray. Occupied accuracy lags empty
accuracy by a wide margin, and decline logic declines everything at
tau with zero confident wrong. No tuning was done on these sources.

## Files

- labels-additions.jsonl, 52 rows, 22 labeled and 30 quarantined.
- manifest-additions.jsonl, 59 rows with provenance URL, timestamp, and
  license unknown, local eval only.
- corners.py, manual corners.
- sign-evidence-iter18.json and sign-verify-iter18.json.
- auto-corners-pristine-iter18.json and auto-corner-refits-iter18.json.
- metrics-pristine-iter18-first-eval.json.
- per-frame-v14-bardp-manual-pristine-iter18.jsonl and
  per-frame-v14-bardp-auto-pristine-iter18.jsonl.
- Scripts: search.py, fetch.py, contact.py, ticks.py, crops.py,
  build_additions.py, sign_verify.py, eval_pristine_iter18.py.
- Frames local only in frames-local, overlays local only in overlays.
  Neither should be committed.

## Coordinator merge decision

Ready for coordinator merge as additions only, with the GiYJP2DM2yc
manual corner refit question noted above. No canonical file,
checkpoint, or label merge was done in this iteration.
