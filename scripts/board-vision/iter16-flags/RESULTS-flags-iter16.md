# Iteration 16 flags and preview results (2026-12-12)

Candidate v14 G36e1a10 point head plus bar head F2e2a275 frozen plus
bar DP plus bar margin tau 0.55, decline 0.6, mandatory review.
Flag thresholds re-derived for v14; preview rebuilt with v14
examples because preview-iter14 still showed v13 reads. Nothing was
pushed or merged, checkpoint, labels, and manifest were not edited,
and Zachary was not messaged. Coordinator decides adoption and push.
No em dashes in any deliverable.

## Verdict

Recommend changing the flag cuts to the v14 LOSO pair: manual
priority 0.53, needs-check 0.79 (was 0.52 / 0.78); auto priority
0.50, needs-check 0.81 (was 0.49 / 0.79). Bar escalation cuts are
unchanged (manual 0.38, auto 0.35). Tau 0.55 and decline 0.6 are
unchanged. No safe acceptance exists. Mandatory review retained;
flags order attention only and unflagged never means verified. No
numeric confidence is displayed anywhere.

The change is small and protocol-consistent, not a breakthrough:
v14 scores shifted slightly up, so the old cuts under-flag v14
(combined recall on expanded94, development set, falls to 89.8%
manual and 89.5% auto, below the 90% design target). The new cuts
restore 90.2% and 90.5% there and improve recall and residual on
nearly every check-only cell, at a cost of about 0.2 to 1.0 extra
combined flags per board. That trade is the LOSO optimum under the
standing protocol and the check-only cells do not contradict it.

## Headline thresholds: current versus re-derived

| Corners | Priority LOSO median (range) | New priority (current) | Needs-check LOSO median (range) | New needs-check (current) | Bar escalation cut (current) |
|---|---|---|---|---|---|
| manual | 0.527 (0.484 to 0.533) | 0.53 (0.52) | 0.789 (0.763 to 0.826) | 0.79 (0.78) | 0.38 (0.38), median 0.379, range 0.267 to 0.417 |
| auto | 0.499 (0.472 to 0.502) | 0.50 (0.49) | 0.805 (0.757 to 0.836) | 0.81 (0.79) | 0.35 (0.35), median 0.354, range 0.354 to 0.434 |

Manual corners are the handheld default, so manual 0.53 / 0.79 is
the product pair for handheld photos. Auto 0.50 / 0.81 covers
broadcast or upright auto-corner reads. The auto needs-check move
of 0.02 is the largest single change; its fold range is wide
(0.757 to 0.836), so treat the second decimal as soft.

## Method and development-set flag

Same protocol as iterations 7, 10, 12, 13, and 14:
leave-one-source-out (LOSO) on expanded94 only (94 frames, 14
sources), separately per corner mode. Priority maximizes
strip-level F1 for catching wrong strips (flag when chosen_prob
below t); needs-check maximizes precision subject to recall of
wrong strips at least 0.90. Candidates are unique chosen_prob
values; the final threshold is the median of the 14 LOSO fold
thresholds rounded to two decimals. Bar escalation uses the same
LOSO shape at board level: cut on the internal decoded-net bar
score q(a-b) maximizing F1 for a wrong bar pair. Both bar halves
are always flagged and always need explicit confirmation at any
score.

Expanded94 is a development set: v14 selection used expanded94
macro/LOSO, auto corner weights were tuned on earlier frames, and
these thresholds come from expanded94 by LOSO. Every expanded94
number below is a development-set number. Pooled LOSO held-out
metrics remove the held source from threshold selection only; they
do not undo model or corner selection. All221 is partly
development-influenced and is bookkeeping only. Quote the
check-only cells for transfer, with their small sizes in mind.

The iter14-combined per-frame v14 files carry pred, truth, and bar
margin but no chosen_prob, so scores were regenerated with
candidate inference at shipped T=1.12 (v14 point G36e1a10 with bar
F2e2a275 frozen in the same npz, bar DP single signed observation,
bar_pair_gamma 2.0), using the iter11-combined corner maps plus
iter12 pristine25 auto corners, exactly as in iter14. Rows were
restricted to the exact all221 frame keys from the iter14-combined
per-frame files before any inference, so pristine38 and any
iter14, iter15, or iter16 sources were excluded by construction
and never scored or used for tuning (labels file held 321 rows,
221 used). Regenerated pred, truth, and bar margin match
iter14-combined per-frame-v14-bardp-{auto,manual}-221.jsonl
exactly on all 221 frames in both modes (asserted in the script).
Saved as per-frame-v14-bardp-{auto,manual}-221-flags.jsonl (scores
and labels only, no frames). Strips 0 to 25 (24 points plus 2
bar); tray excluded.

Frozen new thresholds were then applied check-only to unseen31,
additions18, pristine14, pristine13, pristine22, tilted4,
pristine25, all196, and all221. None of those cells influenced
any threshold, temperature, tau, decline, or model choice.
Pristine25 was evaluated once with a frozen candidate in iter13,
so here it is a check-only honest subset, not pristine. The
current cuts were scored on the same v14 reads for comparison;
that comparison did not feed threshold selection.

## Flag metrics at new v14 thresholds, manual corners

Manual is the handheld product path. Flagged fraction is combined
flags per board divided by 26 strips. Exact-after assumes perfect
fixing of every flagged stack and touching nothing else; it is an
upper bound, not a workflow promise.

| Set | Priority flags/board | Priority P / R | All flags/board (fraction) | Combined P / R | Residual errors/board | Unflagged correct | Exact after perfect flagged-only correction |
|---|---|---|---|---|---|---|---|
| expanded94 (development set) | 7.68 | 40.0% / 67.2% | 17.86 (69%) | 23.1% / 90.2% | 0.45 | 94.5% | 66/94 (orig 11/94) |
| unseen31 (check only) | 10.42 | 39.3% / 75.6% | 19.10 (73%) | 26.7% / 94.0% | 0.32 | 95.3% | 25/31 (orig 2/31) |
| additions18 (check only) | 9.72 | 37.1% / 65.7% | 19.67 (76%) | 25.4% / 90.9% | 0.50 | 92.1% | 14/18 (orig 1/18) |
| pristine14 (check only) | 9.79 | 52.6% / 69.2% | 18.36 (71%) | 35.0% / 86.5% | 1.00 | 86.9% | 7/14 (orig 0/14) |
| pristine13 (check only) | 10.31 | 50.0% / 69.8% | 19.85 (76%) | 35.3% / 94.8% | 0.38 | 93.8% | 10/13 (orig 0/13) |
| pristine22 (check only) | 7.91 | 46.6% / 81.0% | 15.05 (58%) | 29.9% / 99.0% | 0.05 | 99.6% | 21/22 (orig 3/22) |
| tilted4 (check only, manual corners) | 14.25 | 40.4% / 85.2% | 20.25 (78%) | 32.1% / 96.3% | 0.25 | 95.7% | 3/4 (orig 0/4) |
| pristine25 (check only) | 7.88 | 39.6% / 58.6% | 17.24 (66%) | 27.1% / 88.0% | 0.64 | 92.7% | 17/25 (orig 4/25) |
| all221 (mixed, bookkeeping only) | 8.68 | 41.8% / 69.3% | 18.02 (69%) | 26.6% / 91.5% | 0.44 | 94.4% | 163/221 (orig 21/221) |

Pooled LOSO held-out on expanded94 manual (development set):
priority 7.37 flags/board, P 38.7%, R 62.3%; combined 18.22
flags/board (70%), P 22.7%, R 90.5%; residual 0.44/board;
unflagged 94.4% correct; exact-after 67/94.

Current manual cuts (0.52 / 0.78) on the same v14 reads, for
comparison: expanded94 (development set) combined 17.47/board
(67%), R 89.8%, residual 0.47, exact-after 64/94; unseen31
priority 10.23/board R 74.4%, combined 18.81/board (72%),
R 93.5%, residual 0.35, exact-after 24/31; additions18 combined
R 88.9%, residual 0.61; pristine25 combined R 87.2%, residual
0.68; all221 priority 8.43/board R 67.6%, combined 17.67/board
(68%), R 90.9%, residual 0.48, exact-after 160/221. The new pair
adds about 0.3 combined flags per board on all221 manual for
about 0.6 points of combined recall and 0.04 fewer residual
errors per board. Small, consistently in the right direction on
check-only cells, never worse on residual in any cell.

Bar escalation check-only, manual cut 0.38 (unchanged): unseen31
escalated 8/31 boards, precision 62.5%, caught 5/6 wrong bar
pairs; pristine22 escalated 2/22, precision 100%, caught 2/3;
pristine25 escalated 5/25, precision 20.0%, caught 1/3;
expanded94 (development set) escalated 15/94, precision 60.0%,
caught 9/11; all221 escalated 49/221, precision 55.1%, caught
27/38. Identical to iter14 because the bar head is frozen and the
decoded bar nets on these frames did not change. The pristine25
cell is the caution: escalation transfer is uneven across source
mixes. Treat escalation as queue ordering only. The standing bar
confirm prompt remains the safeguard, especially with nonzero bar
recall only 16/50 manual on all221.

## Flag metrics at new v14 thresholds, auto corners

| Set | Priority flags/board | Priority P / R | All flags/board (fraction) | Combined P / R | Residual errors/board | Unflagged correct | Exact after perfect flagged-only correction |
|---|---|---|---|---|---|---|---|
| expanded94 (development set) | 8.14 | 40.9% / 63.1% | 20.30 (78%) | 23.5% / 90.5% | 0.50 | 91.2% | 66/94 (orig 11/94) |
| unseen31 (check only) | 10.16 | 37.8% / 70.0% | 20.65 (79%) | 24.4% / 91.8% | 0.45 | 91.6% | 21/31 (orig 1/31) |
| additions18 (check only) | 8.61 | 54.8% / 68.0% | 19.44 (75%) | 33.4% / 93.6% | 0.44 | 93.2% | 13/18 (orig 1/18) |
| pristine14 (check only) | 7.79 | 34.9% / 62.3% | 21.21 (82%) | 18.5% / 90.2% | 0.43 | 91.0% | 10/14 (orig 2/14) |
| pristine13 (check only) | 11.31 | 53.1% / 71.6% | 20.15 (78%) | 40.1% / 96.3% | 0.31 | 94.7% | 10/13 (orig 0/13) |
| pristine22 (check only) | 8.14 | 45.8% / 75.2% | 18.36 (71%) | 26.7% / 99.1% | 0.05 | 99.4% | 21/22 (orig 2/22) |
| tilted4 (check only, auto corners) | 14.50 | 48.3% / 57.1% | 23.00 (88%) | 46.7% / 87.8% | 1.50 | 50.0% | 2/4 (orig 0/4) |
| pristine25 (check only) | 7.56 | 45.0% / 53.1% | 18.60 (72%) | 30.1% / 87.5% | 0.80 | 89.2% | 17/25 (orig 4/25) |
| all221 (mixed, bookkeeping only) | 8.67 | 43.2% / 64.7% | 19.99 (77%) | 26.6% / 91.7% | 0.48 | 92.0% | 160/221 (orig 21/221) |

Pooled LOSO held-out on expanded94 auto (development set):
priority 8.02 flags/board, P 40.3%, R 61.3%; combined 20.12
flags/board (77%), P 23.5%, R 89.5%; residual 0.55/board;
unflagged 90.6% correct; exact-after 67/94. Note pooled combined
recall 89.5% sits just under the 90% design target; the frozen
cut on expanded94 itself gives 90.5%. Needs-check is not a 90%
guarantee.

Current auto cuts (0.49 / 0.79) on the same v14 reads, for
comparison: expanded94 (development set) combined 19.35/board
(74%), R 89.5%, residual 0.55, exact-after 64/94; unseen31
combined 19.68/board (76%), R 90.0%, residual 0.55,
exact-after 21/31; pristine14 combined R 85.2%, residual 0.64,
exact-after 8/14; pristine25 combined R 84.4%, residual 1.00,
exact-after 14/25; all221 priority 8.32/board R 63.4%, combined
19.14/board (74%), R 90.1%, residual 0.57, exact-after 152/221.
The new auto pair adds about 0.85 combined flags per board on
all221 for 1.6 points of combined recall, 0.09 fewer residual
errors per board, and 8 more exact-after boards. That is the
clearest gain in this re-derivation and it holds on check-only
cells, not only the development set.

Bar escalation check-only, auto cut 0.35 (unchanged): unseen31
escalated 4/31, precision 100%, caught 4/7 wrong bar pairs;
pristine22 escalated 1/22, precision 100%, caught 1/3;
pristine25 escalated 1/25, precision 0%, caught 0/4; all221
escalated 32/221, precision 62.5%, caught 20/35.

Tilted4 auto remains the warning case: residual 1.50/board and
50.0% unflagged correct means flags cannot rescue catastrophic
auto corners. That is the evidence behind manual-by-default
routing, not a flag problem. Combined recall below 90% on
pristine14 manual (86.5%), pristine25 (88.0% manual, 87.5%
auto), and tilted4 auto (87.8%) means the needs-check tier does
not guarantee 90% capture on a new source mix or bad corners.
Exact-after assumes perfect fixing of every flagged stack and
touching nothing else; it is an upper bound, not a workflow
promise.

Bar strips: both bar halves are combined-flagged on every board
in every cell (2.00 flags/board), at low precision and 100%
recall of wrong bar strips. Strip flagging alone adds nothing
beyond always confirm the bar; escalation is the only
bar-specific ordering signal, and it is queue order only.

## Tau 0.55 and decline 0.6: confirmed, no change proposed

Decline rule: decline when min strip chosen_prob over strips 0
to 25 is below 0.6, or bar margin (top-two gap of the single
signed bar observation) is below tau 0.55. Both were checked, not
re-tuned, on expanded94 (development set) and the all221 honest
subsets. Evidence is not overwhelming for any change; it points
the other way.

- Shipped pair (0.6 plus tau 0.55): decline 100% in every cell
  and both corner modes, accepted 0, confident-wrong 0. Same for
  the 0.6 cut alone: max min-confidence per board is 0.508 auto
  and 0.472 manual on expanded94 (development set), 0.508 auto
  and 0.524 manual on all221, so no board is near acceptance.
- Tau alone is not a safe gate: manual bar margin maxes at 0.548
  on all221, so tau alone declines 100% manual, but auto tau
  alone accepts 4/221 boards and all 4 are wrong (unseen31 auto
  accepts 1/31, wrong). Tau must never replace the decline cut.
- Tau as a bar flag has no ordering value on real frames: margin
  below 0.55 fires on 100% of manual boards and 98.2% of auto
  boards on all221. Keep tau as an acceptance gate only, never
  displayed, and keep qnet escalation (cuts 0.38 manual, 0.35
  auto) as the bar ordering signal.
- No safe acceptance in the joint sweep: at decline cut 0.4 with
  tau 0.35, all221 accepts 4 auto (1 wrong) and 6 manual
  (3 wrong); at cut 0.3 with tau 0.35, 28 auto (20 wrong) and 20
  manual (17 wrong); at cut 0.5, all221 manual accepts 1 board
  and it is wrong, auto accepts 1 and it is exact, which is one
  board and proves nothing. Any cell that accepts a meaningful
  number of boards accepts mostly wrong ones. Lowering tau or
  the decline cut is not supported by this evidence.
- Calibration at T=1.12 remains underconfident. Expanded94
  manual (development set): mean chosen_prob 0.639 against 82.4%
  strip accuracy, ECE 0.185, truth NLL 0.774; sum of (1 minus p)
  predicts 9.39 corrections/board against 4.57 actual wrong
  strips. Expanded94 auto (development set): mean 0.614 against
  79.7%, ECE 0.191, NLL 0.891. LOSO temperature refit on
  expanded94: median T 0.81 auto, 0.76 manual. Do not change T
  in isolation: thresholds, bar cut, tau, and the decline cut
  must be re-derived jointly, and the gain is calibration
  cosmetics only while no numeric confidence is shown. Never
  display chosen_prob as a chance of correctness.

Conclusion: tau 0.55 and decline 0.6 both hold. No change
proposed. The only threshold changes recommended this iteration
are the flag cuts above.

## Preview: preview-iter16.html

Rebuilt because thresholds changed and because preview-iter14
still showed candidate v13 examples. Standalone HTML, 35,663
bytes, no external references, no network, no embedded photo.
Board diagrams are drawn in code from candidate v14 per-frame
outputs. Changes from preview-iter14:

- Manual flag cuts 0.53 / 0.79 in the review mock; bar escalation
  cut 0.38 unchanged. Example reads regenerated from v14
  manual-corner outputs on the same four frames, which keep the
  same correction counts under v14: exact read still declined
  (18 of 26 flagged, 5 priority), typical 5-correction read
  (20 flagged, 9 priority), bar-missed 2-correction check-only
  read with bar escalation active (25 flagged, 10 priority, both
  bar halves priority), hard 10-correction read (21 flagged,
  12 priority). Example sources are labeled development set or
  check-only in the selector.
- Honest metrics table updated to candidate v14: expanded94
  development-set rows (auto exact 11/94, per-point 78.4%,
  corrections 5.28; manual 11/94, 81.4%, 4.57), check-only
  unseen31, pristine22, pristine25 rows, all221 mixed rows
  (auto exact 21/221, per-point 76.6%, corrections 5.79,
  occupied 62.4%; manual 21/221, 79.0%, 5.24), bar recall
  17/50 auto and 16/50 manual, decline 100% at 0.6 plus tau
  0.55, confident-wrong 0, pristine38 and iter14 to 16 sources
  not used, flag cuts labeled development-set derived and
  adoption proposed not yet integrated, and the
  target-bar-not-met banner retained.
- Step 1 corner stage unchanged: six scenarios, landscape,
  diagonal, decline, and unavailable route to manual_default
  with a neutral inset quad; warn prefills and blocks Use these
  corners until each corner is dragged or explicitly confirmed;
  accept prefills with confirmation still required. No route
  skips corner confirmation or review. Manual-corner default
  retained.
- Review mock otherwise retained: queue chips, tap any stack,
  count and color correction, totals and missing-checker
  warning, mandatory confirm naming borne-off counts, on-roll
  choice, Use disabled until valid totals plus confirm plus
  on-roll, harness-only reveal truth. No green, tier never color
  alone, only check mark is checked-by-you, no numeric
  confidence anywhere.

Verification done here: embedded JavaScript passes node --check;
flag counts for the four examples were recomputed from the saved
per-frame scores and match the build script output (combined
18/20/25/21, priority 5/9/10/12); HTML has no external
references (no http, link, img, src, import, or url); HTML parses
with no unclosed or stray tags; headless Chromium rendered the
page at 420px width and the screenshot shows the iteration 16
header, target-bar banner, and v14 metrics table correctly, with
the rendered DOM containing the v14 examples. No em dashes in
any deliverable, and no v13 example data remains in the preview.
Phone rendering is verified by responsive CSS, syntax checks,
and the headless render, not on a physical phone. Drag uses
pointer events with touch-action none; loupe magnification and
VoiceOver adjustable handles from the spec are not in this mock
and remain integration requirements.

## Caveats

- Expanded94 is development-set for model selection, corner
  tuning, thresholds, bar cut, and temperature. LOSO removes
  only the named fitted quantity. Check-only cells are small
  (unseen31 is 8 sources, pristine25 and pristine22 are 5 each,
  pristine13/14 are 4 each, tilted4 is 4 frames); per-cell
  precision and recall move several points per source. The
  recommended cut changes are 0.01 to 0.02, inside that noise;
  they are justified by protocol consistency plus check-only
  cells not contradicting them, not by a large measured gain.
- Bar escalation wrong-pair counts are tiny in check-only cells,
  and pristine25 transfer was poor in both modes. Precision 100%
  on 4 escalations is not a safety property.
- Combined recall below 90% on pristine14 manual, pristine25,
  and tilted4 auto, and pooled LOSO auto recall 89.5% on the
  development set, mean the needs-check tier is not a 90%
  guarantee on new source mixes or bad corners. Residual
  corrections remain in every cell (0.32 to 1.00 per board
  manual check-only, 0.43 to 1.50 auto outside pristine22).
- Exact-after-flagged-correction is a perfect-user upper bound.
- Flags cover about 19 of 26 stacks per board combined manual
  on unseen31 and about 21 auto. The value is attention ordering
  inside mandatory review, not a lighter review. Unflagged
  accuracy 95.3% manual and 91.6% auto on unseen31 still
  requires a genuine full glance at every unflagged stack.
- Synthetic numbers play no part in this report; all figures are
  real labeled frames, local only, no frames embedded or
  committed. Pristine38 and iter14 to 16 sources were excluded
  before inference and remain unspent for threshold purposes.
- Thresholds are candidate-only and do not transfer to base
  reader paths; any integration must re-derive per reader path
  and update the threshold constants to manual 0.53 / 0.79,
  auto 0.50 / 0.81, bar escalation manual 0.38 and auto 0.35,
  decline 0.6 plus tau 0.55 as acceptance gate only, if the
  coordinator adopts this recommendation.

Target bar far from met: all221 auto exact 21/221, per-point
76.6%, corrections 5.79, occupied 62.4%, decline 100%,
confident-wrong 0. Mandatory review essential.

## Deliverables in this directory

- preview-iter16.html: standalone manual-corner-first prototype,
  rebuilt with v14 examples and new cuts. Local only.
- eval_flags_iter16.py: regeneration with assert, LOSO
  derivation, bar escalation derivation, frozen-threshold
  check-only metrics, current-cut comparison, tau/decline check,
  calibration, temperature refit. Pristine38 and iter14 to 16
  sources excluded by exact all221 key restriction.
- build_preview_iter16.py: reproducible preview rebuild from
  preview-iter14 with v14 examples and new cuts.
- metrics-flags-iter16.json: full metrics, folds, sweeps, bins,
  bar uncertainty, escalation, and tau/decline cells.
- per-frame-v14-bardp-auto-221-flags.jsonl,
  per-frame-v14-bardp-manual-221-flags.jsonl: pred, truth,
  chosen_prob, bar decoded-net score, bar margin per frame,
  pred/truth/margin asserted equal to iter14-combined on all 221.
- eval-iter16.log: eval run output.
- This file. No em dashes in any deliverable.
