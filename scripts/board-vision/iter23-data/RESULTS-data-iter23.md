# Iteration 23 DATA results, new pristine sources, labels frozen, v14 first eval done once, canonical merged

## Honesty flags

- New sources only. Candidates were filtered against both canonical
  data-manifest.jsonl and real-eval-labels.jsonl by search.py,
  build_additions.py asserts no source id is in either canonical
  file, and F12tRMaLh6w was excluded and not used. Canonical state
  at start was 476 labeled frames, 111 labeled sources, 566
  quarantined, 1043 label rows, and 1216 manifest rows.
- Labels, corners, and sign evidence were frozen before the single
  v14 evaluation and were not altered after it. Frozen hashes:
  labels-additions.jsonl md5 79f8f16dd118473e6d45044f1265c15d,
  manifest-additions.jsonl md5 00ff89ecb66ef132d86146dba9ed7a24,
  sign-evidence-iter23.json md5 da77f694154348cded082419efe25027,
  sign-verify-iter23.json md5 709d2bb1491720233433f313606b1378,
  corners.py md5 a4925c17f59738ad91a9a46db38a0c62.
- Frozen v14 only (point head G36e1a10, model md5
  bba41fe595a94d9c34b24257110d19a2, plus bar head F2e2a275, bar DP,
  tau 0.55) was run exactly once, manual and auto corners, as an
  honest check. No iter23 candidate was scored, nothing was tuned
  on this set, and no other pristine set was scored. This pristine
  36 set is spent first-eval and thereafter honest-check only; the
  coordinator may run one honest check of a candidate on this same
  frozen set later.
- Clearer-set caveat: this is mostly a clear separated overhead
  broadcast set, similar to iter20 to iter22, not a representative
  hard set. It is source-weighted: 16lsMW4pZnI contributes 6 of 36
  labeled frames and pCYNx71Fibg and tUsR6JB8V1U contribute 5 each.
  Several boards have a thin or narrow bar, so equal column strip
  geometry cannot align every column at once, and 16lsMW4pZnI is a
  tilted board with a quad manual corner set. That geometry effect
  is visible in the manual versus auto split and in sign sample
  ranges. Per-source numbers are in the metrics file. Do not
  compare pooled numbers across pristine sets without the source
  mix and this caveat.
- Downloaded frames stay local in frames-local and were never
  committed. No push was made, Zachary was not messaged, and
  mandatory Board and Photo review is retained.

## Counts

- Downloaded frames accounted for: 54, each exactly once as labeled
  or quarantined, asserted in build_additions.py against files on
  disk.
- Labeled: 36 frames from 9 new sources.
- Quarantined: 18 frames, each with a reason in
  labels-additions.jsonl.
- Manifest additions: 64 rows, 10 source rows and 54 frame rows,
  each with YouTube URL, timestamp for frame rows, and license
  recorded as unknown, local eval only.
- Failed extractions, not recorded as frames: pCYNx71Fibg at 1500,
  G8qS99EQJE8 at 7800, iQutJCLMeA8 at 600, and yFFFaYlc2NU at 1500
  and 3300 (ffmpeg exit code 8 in each case).
- Canonical merge done after evaluation: backups
  real-eval-labels.jsonl.iter22-backup and
  data-manifest.jsonl.iter22-backup were created first (neither
  existed; the iter21 backups were checked and not overwritten),
  then additions were appended and verified. New canonical totals:
  labeled frames 476 plus 36 equals 512, labeled sources 111 plus
  9 equals 120, quarantined frames 566 plus 18 equals 584, label
  rows 1043 plus 54 equals 1097, manifest rows 1216 plus 64 equals
  1280. yFFFaYlc2NU adds a manifest source with no labeled frames,
  so it does not add to the labeled source count. Addition keys
  were verified present exactly once after the merge.

## Sources and difficulty mix

| Source | Title and channel | Appearance and difficulty | Labeled | Quarantined |
|---|---|---|---:|---:|
| kBUd8sV7Wfc | Las Vegas Open Main Event, Mochy vs Ryan O'Sullivan, Mochy Backgammon | clear separated, dark field, red and cream points, yellow vs blue translucent | 3 | 3 |
| pCYNx71Fibg | 2019 Michigan Summer Championships Open Final, USBGF | clear separated, blue field, blue and cream points, white vs red, narrow bar | 5 | 0 |
| G8qS99EQJE8 | 2018 Texas Championships Championship Division Final, USBGF | clear separated, cream field, brown and black points, cream vs brown, wide trays | 4 | 2 |
| 16lsMW4pZnI | Queen City Cup, Victor Ashkenazi vs Steve Sax, USBGF | clear separated, cream field, yellow and dark green points, gold vs green, thin bar, tilted board | 6 | 0 |
| tUsR6JB8V1U | Sunny Florida Championship Final, USBGF | clear separated, blue field, blue and cream points, white vs red | 5 | 1 |
| GBpNytwp8Mw | 28e Championnat de France Journee 1 Super Jackpot, Federation Francaise de Backgammon | clear separated, teal field, white and black points, white vs red, later game white vs black | 3 | 3 |
| iQutJCLMeA8 | 4th Greek Grand Prix Master 2nd Chance Semi Final, Greek Backgammon Grand Prix | clear separated, grey field, black and cream points, cream vs dark red | 4 | 0 |
| J-A0izBS-tk | Nordic Open 2023 day 4 Finals, Backgammon News | clear separated, black field, gold and cream points, white vs black | 3 | 3 |
| sdhkKlHtx5Y | 1st Armenian Grand Prix Main, Mochy Backgammon | clear separated, cream field, red and blue points, white vs turquoise, wide bar | 3 | 2 |
| yFFFaYlc2NU | Romania Cup 2022 quarter final, Life in Moldova | digital online board, not physical, excluded | 0 | 4 |

## Labeling and quarantine notes

- Exact positions only, 24 points plus bar plus borne off, same
  schema as iteration 22, iteration field 23. Every labeled frame
  totals exactly 15 positive and 15 negative including points, bar,
  and borne off, asserted in build_additions.py.
- Borne off inferred by remainder, flagged borne_off_inferred true,
  only where all points and bar were visible: G8qS99EQJE8 1800
  borne 0 and 1, 16lsMW4pZnI 1500 borne 2 and 0, 3300 borne 0 and
  2, 4200 borne 0 and 2, tUsR6JB8V1U 1500 borne 2 and 0,
  GBpNytwp8Mw 9000 borne 6 and 0, iQutJCLMeA8 1500 borne 13 and
  12, 2400 borne 0 and 2, J-A0izBS-tk 900 borne 0 and 2, 5400 borne
  2 and 2, sdhkKlHtx5Y 5400 borne 1 and 0.
- Bar checkers labeled where visible: kBUd8sV7Wfc 1500 positive 1,
  G8qS99EQJE8 3000 negative 1 and 9000 positive 2, 16lsMW4pZnI 600
  positive 1 and 3300 negative 1, iQutJCLMeA8 4200 negative 1,
  J-A0izBS-tk 5400 negative 1. Bar nonzero truth is 7 sides in the
  metrics bar_nonzero denominator.
- Quarantine reasons were hands and arms mid move, championship
  and break signs on the board, a promotional screen, break and
  finals start screens with no board, and all four yFFFaYlc2NU
  frames (digital board, sign not asserted). No label was guessed.
- Digital insets, analysis, clocks, score, and pip counts were not
  used for labels.

## Corners

- Manual inner-field corners in canonical TL, TR, BR, BL order are
  in corners.py, refit from tick overlays in overlays. Initial
  rectangle guesses for pCYNx71Fibg, tUsR6JB8V1U, iQutJCLMeA8,
  G8qS99EQJE8, J-A0izBS-tk, sdhkKlHtx5Y, GBpNytwp8Mw, and
  16lsMW4pZnI were refit where tick lines drifted across columns;
  16lsMW4pZnI manual corners are a tilted quad, not a rectangle.
  Manual corners are the frozen inner-field convention recorded in
  each label row.
- Several sources have a thin or narrow bar, so equal-column strip
  geometry cannot align every column at once; that is recorded as
  is, with no rerun and no tuning.
- Auto corners were computed inside eval_pristine_iter23.py by the
  prior corner detector during the single evaluation and are in
  auto-corners-pristine-iter23.json. Manual versus auto is reported
  below; auto is better pooled on this set, driven by the
  narrow-bar and tilted sources.

## Sign verification

Method in sign-evidence-iter23.json: median RGB of a center disk on
the first checker of every occupied point in every labeled frame,
at physical column centers read from tick overlays (sign_x, sign_y,
and for the tilted 16lsMW4pZnI sign_x_top and sign_x_bottom in
build_additions.py, used because several boards have a bar narrower
or wider than a point column so equal column model centers drift),
Rec709 Y. Cross-checked in sign-verify-iter23.json by
sign_verify.py with median and p30 luminance and redness at the
same physical centers. No labeled source is sign ambiguous
(smallest median gap 55.69 on J-A0izBS-tk, above the 10 unit
ambiguity threshold) and no labels were flipped. Positive is the
lighter set on every labeled source, including 16lsMW4pZnI gold
over green and sdhkKlHtx5Y white over turquoise. yFFFaYlc2NU has
no labeled frames, so its sign is not asserted. Sample ranges
include outliers on narrow-bar and tilted sources; medians and the
cross-check agree in sign on every labeled source.

| Source | Positive | Median Y | Negative | Median Y | Gap | Verdict |
|---|---|---:|---|---:|---:|---|
| kBUd8sV7Wfc | yellow | 210.73 | blue | 105.34 | 105.39 | positive lighter verified, keep sign |
| pCYNx71Fibg | white | 186.72 | red | 26.14 | 160.58 | positive lighter verified, keep sign |
| G8qS99EQJE8 | cream | 142.47 | brown | 26.47 | 116.00 | positive lighter verified, keep sign |
| 16lsMW4pZnI | gold | 128.58 | green | 67.27 | 61.31 | positive lighter verified, keep sign |
| tUsR6JB8V1U | white | 248.90 | red | 72.09 | 176.81 | positive lighter verified, keep sign |
| GBpNytwp8Mw | white | 197.45 | red | 49.35 | 148.10 | positive lighter verified, keep sign |
| iQutJCLMeA8 | cream | 205.85 | dark red | 54.50 | 151.35 | positive lighter verified, keep sign |
| J-A0izBS-tk | white | 157.31 | black | 101.62 | 55.69 | positive lighter verified, keep sign |
| sdhkKlHtx5Y | white | 194.18 | turquoise | 130.82 | 63.36 | positive lighter verified, keep sign |
| yFFFaYlc2NU | white | n/a | black | n/a | n/a | no labeled frames, sign not asserted |

## Frozen v14 first evaluation (once, honest check only, spent)

Exact means all 24 points plus both bar counts. Decline is min
chosen probability under 0.6 or bar margin under tau 0.55.
Clearer-set caveat above applies to every number in this section.

| Corners | Exact | Per-point | Mean corrections | Occupied | Empty | Bar nonzero | Bar FP | Decline tau | Confident wrong tau |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| manual | 2/36 | 64.9% | 8.61 | 40.2% | 90.6% | 1/7 | 1 | 100% | 0 |
| auto | 2/36 | 70.5% | 7.25 | 46.6% | 95.3% | 1/7 | 0 | 100% | 0 |

Per source, manual exact: kBUd8sV7Wfc 2/3, all other sources 0,
per-point kBUd8sV7Wfc 97.2%, GBpNytwp8Mw 79.2%, G8qS99EQJE8
68.8%, pCYNx71Fibg 67.5%, J-A0izBS-tk 66.7%, 16lsMW4pZnI 57.6%,
tUsR6JB8V1U 57.5%, iQutJCLMeA8 53.1%, sdhkKlHtx5Y 50.0%. Auto
exact: kBUd8sV7Wfc 2/3, all other sources 0, per-point
kBUd8sV7Wfc 97.2%, J-A0izBS-tk 83.3%, pCYNx71Fibg 77.5%,
GBpNytwp8Mw 76.4%, iQutJCLMeA8 74.0%, G8qS99EQJE8 72.9%,
tUsR6JB8V1U 59.2%, sdhkKlHtx5Y 55.6%, 16lsMW4pZnI 54.9%. Full
per-source and macro numbers are in
metrics-pristine-iter23-first-eval.json, per-frame predictions in
per-frame-v14-bardp-manual-pristine-iter23.jsonl and
per-frame-v14-bardp-auto-pristine-iter23.jsonl, console log in
eval-pristine-iter23.log.

## Files

- labels-additions.jsonl, 54 rows, 36 labeled and 18 quarantined.
- manifest-additions.jsonl, 64 rows with provenance URL, timestamp,
  and license unknown, local eval only.
- corners.py, manual corners including the tilted quad refit.
- sign-evidence-iter23.json and sign-verify-iter23.json.
- metrics-pristine-iter23-first-eval.json,
  per-frame-v14-bardp-manual-pristine-iter23.jsonl,
  per-frame-v14-bardp-auto-pristine-iter23.jsonl,
  auto-corners-pristine-iter23.json, eval-pristine-iter23.log.
- Scripts: search.py, fetch.py, contact.py, ticks.py, crops.py,
  build_additions.py, sign_verify.py, eval_pristine_iter23.py.
  Search logs search1.log and search2.log.
- Frames local only in frames-local, overlays local only in
  overlays. Neither should be committed.

## Reproduce commands

Run from ~/workspace/board-vision-sim-loop/iter23-data. Fetching is
shown for provenance; frames are already local and the evaluation
must not be rerun on this set except for the one coordinator
candidate honest check on the same frozen labels.

    python3 search.py "Las Vegas backgammon open final live stream" "Michigan backgammon championships final live" "Texas backgammon championships final stream" "Carolina backgammon invitational final live" "Florida state backgammon championship final" "Dutch backgammon championship final live stream" "French backgammon championship final live" "Greek backgammon championship final stream"
    python3 search.py "Scandinavian backgammon open final live" "Romanian backgammon championship final live" "Israeli backgammon championship final stream" "Armenian backgammon championship final live"
    python3 fetch.py kBUd8sV7Wfc 600 1500 2400 3300 4200 5100
    python3 fetch.py pCYNx71Fibg 600 1500 2400 3300 4200 5700
    python3 fetch.py G8qS99EQJE8 600 1800 3000 4200 6000 7800 9000
    python3 fetch.py 16lsMW4pZnI 600 1500 2400 3300 4200 5100
    python3 fetch.py tUsR6JB8V1U 600 1500 2400 3300 4200 5700
    python3 fetch.py GBpNytwp8Mw 1800 3600 5400 7200 9000 10800
    python3 fetch.py iQutJCLMeA8 600 1500 2400 3300 4200
    python3 fetch.py J-A0izBS-tk 900 2400 3900 5400 6900 8100
    python3 fetch.py yFFFaYlc2NU 600 1500 2400 3300 4200 5700
    python3 fetch.py sdhkKlHtx5Y 600 1800 3000 4200 5400
    python3 build_additions.py
    python3 sign_verify.py
    python3 eval_pristine_iter23.py

## Coordinator merge decision

Merged by this track after the frozen evaluation, with iter22
backups created first and verification counts above. The v14 first
evaluation is spent; a candidate may get one honest check on this
same frozen set if training passes guardrails. Checkpoint and
pr-body were not touched by this track.
