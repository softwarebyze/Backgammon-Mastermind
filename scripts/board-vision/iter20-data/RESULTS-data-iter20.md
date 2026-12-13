# Iteration 20 DATA results, new pristine sources, labels frozen, not evaluated

## Honesty flags

- New sources only. Candidates were filtered against the canonical
  data-manifest.jsonl by search.py, and build_additions.py asserts no
  source id is already in the canonical manifest. Canonical state at
  start was verified from files as 407 labeled, 93 labeled sources,
  484 quarantined, 892 label rows including the convention row, and
  1042 manifest rows.
- Labels and corners are frozen. Frozen hashes:
  labels-additions.jsonl md5 83f2e1abee26febdca100efa5a09dbc6,
  manifest-additions.jsonl md5 e91de03b91681c49c397a126091cb2be,
  sign-evidence-iter20.json md5 09c39e411d60f3ecd5fef35f4250e3be,
  sign-verify-iter20.json md5 510270c83a227665dfc5ef57f920fd24,
  corners.py md5 39ef107336e0e97f176421594ce13d8b.
- No candidate was scored on this set. v14 was not run, no ensemble
  was run, and the old all221 and pristine sets were not scored.
  eval_pristine_iter20.py is adapted from the iter19 script for the
  coordinator to run exactly once after this freeze. It defaults to
  frozen v14 and accepts --model, --inference, and --candidate-label,
  so an ensemble candidate can be passed only if it exposes the same
  StripModel interface. Auto corners are computed inside that script
  by the prior corner detector at evaluation time; they were not
  precomputed here, to keep this lane free of any candidate scoring.
- No canonical files were edited, checkpoint, labels, manifest, and
  pr-body were not touched, no merge was done, no push was made, and
  downloaded frames stay local in frames-local and were never
  committed. Mandatory Board and Photo review is retained.
- Japan sign handling: no Japan Open source was touched in this
  iteration, and the earlier Japan sign cases in the canonical
  manifest were not revisited or relabeled. Two new sources involve
  Japanese players (jvE3yXd3bRs, 7K40osQDeAs); their signs were
  verified by luminance evidence below, with no ambiguity and no
  guessed labels.

## Counts

- Downloaded frames accounted for: 47, each exactly once as labeled
  or quarantined, asserted in build_additions.py against files on
  disk.
- Labeled: 24 frames from 6 new sources.
- Quarantined: 23 frames, each with a reason in
  labels-additions.jsonl.
- Manifest additions: 54 rows, 7 source rows and 47 frame rows, each
  with YouTube URL, timestamp for frame rows, and license recorded
  as unknown, local eval only.
- Failed extractions, not recorded as frames: TDgJoBKSiUk at 1200
  and 2400 and WPgCMH-D1Ro at 300 (ffmpeg exit code 8), and
  7K40osQDeAs at 600 (ffmpeg exit code 251).
- Projected canonical totals if the coordinator merges: labeled
  frames 407 plus 24 equals 431, labeled sources 93 plus 6 equals
  99, quarantined frames 484 plus 23 equals 507. WPgCMH-D1Ro adds a
  manifest source with no labeled frames, so it does not add to the
  labeled source count.

## Sources and difficulty mix

| Source | Title and channel | Appearance and difficulty | Labeled | Quarantined |
|---|---|---|---:|---:|
| jvE3yXd3bRs | Marc Olsen vs Kazuki Yokota, Backgammon World Championship 2024 High Roller, FM Backgammon Organization | clear separated, black field, green and yellow points, cream vs red | 5 | 3 |
| 7K40osQDeAs | Backgammon Arabian Grand Prix 2025 Masters Cup, Mochy vs Amir Eshraghi, Mochy Backgammon | clear separated, cream field, red and navy points, white vs cyan | 5 | 2 |
| hdNMIgIpNjE | UBC Stockholm Final, Backgammon News | clear separated, green gray field, coral and cream points, white vs black, layout shifts between segments | 5 | 3 |
| TDgJoBKSiUk | 46th Finnish Backgammon Championship 2021, Simo Huovinen | clear medium, gray field, cream and black points, white vs blue glossy | 3 | 3 |
| w1uBvtINuBU | D5 S2 Miami Open Backgammon Championship, USBGF | clear medium, mustard field, white and gray points, yellow vs maroon, board position shifts between matches | 4 | 3 |
| JxUfONEt3Dc | Swedish Open Backgammon 2013 Rune / Kare Final, SBGFBackgammon | hard, 640x360 low resolution, cream field, orange and black points, white vs teal, clock over right tray | 2 | 4 |
| WPgCMH-D1Ro | Cengiz Ergin vs Kenji Nishizawa, Istanbul Open 2014 Final, GammonTV | hard, 854x478, cream field, red and black points, red vs black, top stacks cropped at frame edge | 0 | 5 |

Note: the Kare spelling in the table drops the diacritic for plain
text safety; the manifest title keeps the source spelling.

## Labeling and quarantine notes

- Exact positions only, 24 points plus bar plus borne off, same
  schema as iteration 19, iteration field 20. Every labeled frame
  totals exactly 15 positive and 15 negative including points, bar,
  and borne off, asserted in build_additions.py. The totals
  assertion caught and corrected one stack count on JxUfONEt3Dc 2400
  and one borne off double count on hdNMIgIpNjE 18000 before
  freezing.
- Borne off inferred by remainder, flagged borne_off_inferred true,
  only where all points and bar were visible: jvE3yXd3bRs 4800 borne
  2 and 0, hdNMIgIpNjE 7200 borne 5 and 4, hdNMIgIpNjE 18000 borne
  11 and 0, hdNMIgIpNjE 25200 borne 4 and 0, w1uBvtINuBU 6000 borne
  1 and 0, w1uBvtINuBU 13200 borne 0 and 5, w1uBvtINuBU 15600 borne
  0 and 1.
- Bar checkers labeled where visible: jvE3yXd3bRs 1200 negative 1,
  7K40osQDeAs 3000 and 6600 positive 1, hdNMIgIpNjE 1200 and 7200
  positive 1, w1uBvtINuBU 3600 positive 1.
- Quarantine reasons were mostly hands, arms, or mid-move frames,
  plus on-break and intermission screens with no board
  (jvE3yXd3bRs 6000, hdNMIgIpNjE 10800), a nearly empty board
  between games (JxUfONEt3Dc 4800), a near duplicate position
  excluded to avoid double counting (7K40osQDeAs 9000, same position
  as 7800), and all five WPgCMH-D1Ro frames, where top row stacks
  are cropped at the frame edge and totals cannot verify, so no
  label was guessed and no sign was asserted for that source.
- Digital insets, analysis, clocks, score, and pip counts were not
  used for labels.

## Corners

- Manual inner-field corners in canonical TL, TR, BR, BL order are
  in corners.py, refit from tick overlays in overlays. Per-frame
  corners are recorded where the broadcast layout shifts:
  hdNMIgIpNjE 14400, 18000, and 25200 (smaller board, analysis panel
  right), and w1uBvtINuBU 6000 and 15600 (board position shifts
  between matches). The w1uBvtINuBU corners were refit after sign
  samples landed on the mustard field; the frozen quad gives a
  clean sign gap below.
- Auto corners are not precomputed in this lane. The coordinator
  eval script computes them with the prior corner detector when it
  runs the single honest check, as in iter19.

## Sign verification

Method in sign-evidence-iter20.json: median RGB of a center disk on
the first checker of every occupied point in every labeled frame,
bilinear quad position at physical column centers (12 columns plus
one bar column), Rec709 Y. Cross-checked in sign-verify-iter20.json
by sign_verify.py with median and p30 luminance and redness. No
labeled source is sign ambiguous and no labels were flipped.
Positive is the lighter set on every labeled source.
WPgCMH-D1Ro has no labeled frames, so its sign is not asserted.

| Source | Positive | Median Y | Negative | Median Y | Gap | Verdict |
|---|---|---:|---|---:|---:|---|
| jvE3yXd3bRs | cream | 235.50 | red | 88.03 | 147.47 | positive lighter verified, keep sign |
| TDgJoBKSiUk | white | 249.96 | blue | 86.25 | 163.71 | positive lighter verified, keep sign |
| JxUfONEt3Dc | white | 146.45 | teal | 55.24 | 91.21 | positive lighter verified, keep sign |
| 7K40osQDeAs | white | 214.92 | cyan | 154.72 | 60.20 | positive lighter verified, keep sign |
| hdNMIgIpNjE | white | 246.73 | black | 26.74 | 219.99 | positive lighter verified, keep sign |
| w1uBvtINuBU | yellow | 161.83 | maroon | 95.48 | 66.35 | positive lighter verified, keep sign |
| WPgCMH-D1Ro | red | n/a | black | n/a | n/a | no labeled frames, sign not asserted |

Cross-check gaps in sign-verify-iter20.json agree in sign and rough
size on every labeled source, from 59.42 on 7K40osQDeAs to 216.80
on hdNMIgIpNjE.

## Files

- labels-additions.jsonl, 47 rows, 24 labeled and 23 quarantined.
- manifest-additions.jsonl, 54 rows with provenance URL, timestamp,
  and license unknown, local eval only.
- corners.py, manual corners including per-frame overrides.
- sign-evidence-iter20.json and sign-verify-iter20.json.
- eval_pristine_iter20.py, coordinator only, not run in this lane.
- Scripts: search.py, fetch.py, contact.py, ticks.py, crops.py,
  build_additions.py, sign_verify.py.
- Frames local only in frames-local, overlays local only in
  overlays. Neither should be committed.

## Coordinator merge decision

Ready for coordinator merge as additions only, then one honest
evaluation run of eval_pristine_iter20.py. No canonical file,
checkpoint, or label merge was done in this iteration.
