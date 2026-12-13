# Iteration 21 DATA results, new pristine sources, labels frozen, v14 first eval done once

## Honesty flags

- New sources only. Candidates were filtered against the canonical
  data-manifest.jsonl by search.py, and build_additions.py asserts no
  source id is already in the canonical manifest. Canonical state at
  start was verified from files as 431 labeled frames, 99 labeled
  sources, 507 quarantined, 939 label rows including the convention
  row, and 1096 manifest rows.
- Labels and corners were frozen before the single v14 evaluation and
  were not altered after it. Frozen hashes:
  labels-additions.jsonl md5 1358191bc48bec57388fbf203efd6106,
  manifest-additions.jsonl md5 4bc6f19bf83fa216a0377ad497fe2ce0,
  sign-evidence-iter21.json md5 92a4c60cbd45abc57886de6088ae56e1,
  sign-verify-iter21.json md5 d83148e089fa072fbdb3c8513ccd2822,
  corners.py md5 6c6891e790747714df2a07a3f8a9dbd0.
- Frozen v14 only (point head G36e1a10, model md5
  bba41fe595a94d9c34b24257110d19a2, plus bar head F2e2a275, bar DP,
  tau 0.55) was run exactly once, manual and auto corners, as an
  honest check. No iter21 candidate was scored, nothing was tuned on
  this set, and no other pristine set was scored. The coordinator may
  run one honest check of a candidate on this same frozen set later.
  These sources are thereafter honest-check only.
- Clearer-set caveat: this is mostly a clear separated overhead
  broadcast set, similar to iter20, not a representative hard set.
  One source (b0bZRmVwQUg, green vs amber) contributes 7 of 24 labeled
  frames, and ZspaFFwzS2Y is very clear, so pooled numbers are
  source-weighted. Per-source numbers are in the metrics file.
- No canonical files were edited, checkpoint, labels, manifest, and
  pr-body were not touched, no merge was done, no push was made, and
  downloaded frames stay local in frames-local and were never
  committed. Mandatory Board and Photo review is retained.

## Counts

- Downloaded frames accounted for: 50, each exactly once as labeled
  or quarantined, asserted in build_additions.py against files on
  disk.
- Labeled: 24 frames from 6 new sources.
- Quarantined: 26 frames, each with a reason in
  labels-additions.jsonl.
- Manifest additions: 58 rows, 8 source rows and 50 frame rows, each
  with YouTube URL, timestamp for frame rows, and license recorded
  as unknown, local eval only.
- Failed extractions, not recorded as frames: TwCD4bjke_U at 600,
  ZspaFFwzS2Y at 4800, -HpKo6AZWHg at 2100, and eR_qoST-J44 at
  15000 (ffmpeg exit code 8 in each case).
- Projected canonical totals if the coordinator merges: labeled
  frames 431 plus 24 equals 455, labeled sources 99 plus 6 equals
  105, quarantined frames 507 plus 26 equals 533, label rows 939
  plus 50 equals 989, manifest rows 1096 plus 58 equals 1154.
  bcUo4gYl16Y and TwCD4bjke_U add manifest sources with no labeled
  frames, so they do not add to the labeled source count.

## Sources and difficulty mix

| Source | Title and channel | Appearance and difficulty | Labeled | Quarantined |
|---|---|---|---:|---:|
| YVlkvxYUnGw | Nordic Open 2025 - DAY 1, Backgammon Galaxy | clear separated, cream field, orange and black points, white vs black marbled, layout shifts between rounds | 4 | 3 |
| -HpKo6AZWHg | Nordic Open 2017 Championship Final Part 2, Danish Backgammon Federation | clear separated, red field, white and navy points, white vs red, narrow bar | 3 | 6 |
| b0bZRmVwQUg | Doubles Final - Africa Open 2026 Stream 1, South African Backgammon Association - SABGA | clear separated, maroon field, coral and cream points, green vs amber translucent | 7 | 0 |
| eR_qoST-J44 | 3rd Greek Grand Prix - Finals, Greek Backgammon Grand Prix | clear separated, cream field, slate and tan points, cream vs black, narrow bar | 2 | 7 |
| DX-5jC-cIpY | 2023 Chicago Open Open Main Rnd 13 Final, Ace Point Backgammon | clear separated, blue field, yellow and black points, yellow vs black | 3 | 4 |
| ZspaFFwzS2Y | 2026 Las Vegas Masters Final, U.S. Backgammon Federation - USBGF | clear separated, black field, red and cream points, yellow vs brown | 5 | 1 |
| bcUo4gYl16Y | GBC16 Championship Final, Hammonds Gibraltar (HammondsTV) | hard, 854x480, tilted board with glare, yellow vs red, stack counts uncertain | 0 | 3 |
| TwCD4bjke_U | UK Backgammon Federation Livestream UBC Galaxy UK FINALS, The UK Backgammon Federation | digital online board, not physical, excluded | 0 | 2 |

## Labeling and quarantine notes

- Exact positions only, 24 points plus bar plus borne off, same
  schema as iteration 20, iteration field 21. Every labeled frame
  totals exactly 15 positive and 15 negative including points, bar,
  and borne off, asserted in build_additions.py.
- Borne off inferred by remainder, flagged borne_off_inferred true,
  only where all points and bar were visible: YVlkvxYUnGw 18000
  borne 1 and 0, b0bZRmVwQUg 6600 borne 0 and 2, ZspaFFwzS2Y 9000
  borne 0 and 5.
- Bar checkers labeled where visible: YVlkvxYUnGw 5400 negative 2,
  -HpKo6AZWHg 1500 positive 1, 2400 negative 1, 2700 negative 3,
  b0bZRmVwQUg 1800 and 3000 negative 1, eR_qoST-J44 13500 negative
  1, ZspaFFwzS2Y 900, 1800, and 9000 negative 1. Bar nonzero truth
  is 10 of 24 labeled frames (counting each side separately in the
  metrics bar_nonzero denominator).
- Quarantine reasons were mostly hands, arms, cups, or mid-move
  frames, plus break, commentary, and outdoor shots with no board,
  all three bcUo4gYl16Y frames (tilted glare board at low
  resolution, totals cannot verify, sign not asserted), and both
  TwCD4bjke_U frames (digital board, not physical, sign not
  asserted). No label was guessed.
- Digital insets, analysis, clocks, score, and pip counts were not
  used for labels.

## Corners

- Manual inner-field corners in canonical TL, TR, BR, BL order are
  in corners.py, refit from tick overlays in overlays. Per-frame
  corners are recorded for YVlkvxYUnGw 12600, 15000, and 18000
  (round 2 layout, board shifted right). Only 18000 of those is
  labeled.
- -HpKo6AZWHg and eR_qoST-J44 have bars narrower than a point
  column, so equal-column strip geometry cannot align every column
  at once; inner-field corners were kept as the convention and the
  sign sampler shows the expected outliers on those sources.
- Auto corners were computed inside eval_pristine_iter21.py by the
  prior corner detector during the single evaluation and are in
  auto-corners-pristine-iter21.json.

## Sign verification

Method in sign-evidence-iter21.json: median RGB of a center disk on
the first checker of every occupied point in every labeled frame,
bilinear quad position at physical column centers (12 columns plus
one bar column), Rec709 Y. Cross-checked in sign-verify-iter21.json
by sign_verify.py with median and p30 luminance and redness. No
labeled source is sign ambiguous (smallest median gap 40.59 on
b0bZRmVwQUg, above the 10 unit ambiguity threshold) and no labels
were flipped. Positive is the lighter set on every labeled source.
bcUo4gYl16Y and TwCD4bjke_U have no labeled frames, so their signs
are not asserted. Sample ranges on -HpKo6AZWHg and eR_qoST-J44
include outliers from the narrow-bar geometry noted above; medians
and the cross-check agree in sign on every labeled source.

| Source | Positive | Median Y | Negative | Median Y | Gap | Verdict |
|---|---|---:|---|---:|---:|---|
| YVlkvxYUnGw | white | 229.86 | black | 51.64 | 178.22 | positive lighter verified, keep sign |
| -HpKo6AZWHg | white | 212.01 | red | 91.24 | 120.77 | positive lighter verified, keep sign |
| b0bZRmVwQUg | green | 140.79 | amber | 100.20 | 40.59 | positive lighter verified, keep sign |
| eR_qoST-J44 | cream | 82.59 | black | 13.78 | 68.81 | positive lighter verified, keep sign |
| DX-5jC-cIpY | yellow | 177.23 | black | 21.37 | 155.86 | positive lighter verified, keep sign |
| ZspaFFwzS2Y | yellow | 212.34 | brown | 69.20 | 143.14 | positive lighter verified, keep sign |
| bcUo4gYl16Y | yellow | n/a | red | n/a | n/a | no labeled frames, sign not asserted |
| TwCD4bjke_U | white | n/a | blue | n/a | n/a | no labeled frames, sign not asserted |

Cross-check gaps in sign-verify-iter21.json agree in sign on every
labeled source, from 39.82 on b0bZRmVwQUg to 177.20 on YVlkvxYUnGw.

## Frozen v14 first evaluation (once, honest check only)

Exact means all 24 points plus both bar counts. Decline is min
chosen probability under 0.6 or bar margin under tau 0.55.

| Corners | Exact | Per-point | Mean corrections | Occupied | Empty | Bar nonzero | Bar FP | Decline tau | Confident wrong tau |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| manual | 5/24 | 80.4% | 4.96 | 64.7% | 96.8% | 4/10 | 0 | 100% | 0 |
| auto | 2/24 | 79.5% | 5.12 | 63.7% | 96.1% | 5/10 | 0 | 100% | 0 |

Per source, manual exact: ZspaFFwzS2Y 4/5 (100.0% per-point),
YVlkvxYUnGw 1/4 (83.3%), DX-5jC-cIpY 0/3 (80.6%), eR_qoST-J44 0/2
(77.1%), b0bZRmVwQUg 0/7 (72.6%, occupied 46.4%), -HpKo6AZWHg 0/3
(63.9%, occupied 38.2%). Auto exact: ZspaFFwzS2Y 2/5, all other
sources 0. Full per-source and macro numbers are in
metrics-pristine-iter21-first-eval.json, per-frame predictions in
per-frame-v14-bardp-manual-pristine-iter21.jsonl and
per-frame-v14-bardp-auto-pristine-iter21.jsonl, console log in
eval-pristine-iter21.log. Clearer-set caveat above applies; do not
compare pooled numbers across pristine sets without the source mix.

## Files

- labels-additions.jsonl, 50 rows, 24 labeled and 26 quarantined.
- manifest-additions.jsonl, 58 rows with provenance URL, timestamp,
  and license unknown, local eval only.
- corners.py, manual corners including per-frame overrides.
- sign-evidence-iter21.json and sign-verify-iter21.json.
- metrics-pristine-iter21-first-eval.json,
  per-frame-v14-bardp-manual-pristine-iter21.jsonl,
  per-frame-v14-bardp-auto-pristine-iter21.jsonl,
  auto-corners-pristine-iter21.json, eval-pristine-iter21.log.
- Scripts: search.py, fetch.py, contact.py, ticks.py, crops.py,
  build_additions.py, sign_verify.py, eval_pristine_iter21.py.
- Frames local only in frames-local, overlays local only in
  overlays. Neither should be committed.

## Reproduce commands

Run from ~/workspace/board-vision-sim-loop/iter21-data. Fetching is
shown for provenance; frames are already local and the evaluation
must not be rerun on this set except for the one coordinator
candidate honest check on the same frozen labels.

    python3 search.py "Nordic backgammon open final live" "Danish backgammon championship final stream" "German backgammon championship final live board" "Greek backgammon championship final live" "Monte Carlo backgammon championship final video" "Las Vegas backgammon tournament final stream" "Chicago backgammon open final live" "British backgammon championship final stream"
    python3 fetch.py YVlkvxYUnGw 1800 3600 5400 9000 12600 15000 18000
    python3 fetch.py -HpKo6AZWHg 300 600 900 1200 1500 1800 2400 2700 3000
    python3 fetch.py bcUo4gYl16Y 1200 3000 4800
    python3 fetch.py TwCD4bjke_U 1400 2200
    python3 fetch.py b0bZRmVwQUg 900 1800 3000 4200 5400 6600 7500
    python3 fetch.py eR_qoST-J44 3000 6000 9000 13500 18000 19500 21000 22500 24000
    python3 fetch.py DX-5jC-cIpY 300 900 1500 2400 3300 3900 4500
    python3 fetch.py ZspaFFwzS2Y 900 1800 3000 6000 7800 9000
    python3 contact.py YVlkvxYUnGw -HpKo6AZWHg bcUo4gYl16Y TwCD4bjke_U b0bZRmVwQUg eR_qoST-J44 DX-5jC-cIpY ZspaFFwzS2Y
    python3 ticks.py YVlkvxYUnGw -HpKo6AZWHg b0bZRmVwQUg eR_qoST-J44 DX-5jC-cIpY ZspaFFwzS2Y bcUo4gYl16Y TwCD4bjke_U
    python3 crops.py YVlkvxYUnGw -HpKo6AZWHg b0bZRmVwQUg eR_qoST-J44 DX-5jC-cIpY ZspaFFwzS2Y bcUo4gYl16Y
    python3 build_additions.py
    python3 sign_verify.py
    python3 eval_pristine_iter21.py

## Coordinator merge decision

Ready for coordinator merge as additions only. The v14 first
evaluation above is spent; a candidate may get one honest check on
this same frozen set if training passes guardrails. No canonical
file, checkpoint, or label merge was done in this iteration.
