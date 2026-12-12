# Iteration 14 integration and flag thresholds (2026-12-12)

Status: flag thresholds re-derived for candidate v13 (point B1e2a20
plus bar F2e2a275 plus bar DP plus bar margin tau 0.55). Thresholds
changed, so the prototype was rebuilt as preview-iter14.html with
PHONE-TEST-iter14.md. Nothing was integrated into the app, no repo
files were modified, nothing was pushed or merged, checkpoint.json,
labels, manifest, and PR body were not edited, and no downloaded frame
is embedded or committed. Mandatory Board/Photo review is retained
throughout: flags order attention, they never auto-accept a board, and
unflagged never means verified. No numeric confidence is displayed for
any stack. The target bar is not met (exact 21/221 all221 auto and
20/221 manual, per-point 76.4% auto and 78.8% manual, 5.83 and 5.27
corrections, decline 100%, confident-wrong 0, no safe acceptance).

## Headline thresholds: old versus new

| Corners | Priority LOSO median (range) | New priority (iter13) | Needs-check LOSO median (range) | New needs-check (iter13) | Bar escalation cut (iter13) |
|---|---|---|---|---|---|
| auto | 0.493 (0.479 to 0.494) | 0.49 (0.48) | 0.794 (0.751 to 0.836) | 0.79 (0.79) | 0.35 (0.35), median 0.354, range 0.354 to 0.434 |
| manual | 0.516 (0.481 to 0.542) | 0.52 (0.48) | 0.779 (0.750 to 0.819) | 0.78 (0.77) | 0.38 (0.38), median 0.379, range 0.267 to 0.417 |

Manual corners are the handheld default, so the manual pair 0.52 /
0.78 is the product pair for handheld photos. The auto pair 0.49 /
0.79 covers broadcast or upright auto-corner reads. The material
change is manual priority, up 0.04: the priority queue grows by about
1.2 stacks per board on all221 manual (7.42 to 8.57) and priority
recall rises from 62.6% to 68.1% there, at precision 44.5% to 41.9%.
Combined burden barely moves (17.51 to 17.87 flags/board all221
manual, recall 90.9% to 91.2%, residual 0.48 to 0.47). This is queue
reordering inside mandatory review, not a lighter review. Bar
escalation cuts are unchanged in both modes, and their check-only
metrics are identical to the iter13 cuts by construction.

## Method and development-set flag

Same protocol as iterations 7, 10, 12, and 13: leave-one-source-out
(LOSO) on expanded94 only (94 frames, 14 sources), separately per
corner mode. Priority maximizes strip-level F1 for catching wrong
strips (flag when chosen_prob < t); needs-check maximizes precision
subject to recall of wrong strips at least 0.90. Candidates are
unique chosen_prob values; the final threshold is the median of the 14
LOSO fold thresholds rounded to two decimals. Bar escalation uses the
same LOSO shape at board level: cut on the internal decoded-net bar
score q(a-b) maximizing F1 for a wrong bar pair. Both bar halves are
always flagged and always need explicit confirmation at any score.

Expanded94 is a development set: v13 selection used expanded94
macro/LOSO, auto corner weights were tuned on earlier frames, and
these thresholds come from expanded94 by LOSO. Pooled LOSO held-out
metrics remove the held source from threshold selection only; they do
not undo model or corner selection. Quote the check-only cells for
transfer, with their small sizes in mind.

Chosen scores were regenerated with candidate inference at shipped
T=1.12 (v13 point B1e2a20 with bar F2e2a275 frozen in the same npz,
bar DP single signed observation, bar_pair_gamma 2.0), using the
iter11-combined corner maps plus iter12 pristine25 auto corners.
Rows were restricted to the exact all221 frame keys from
iter13-combined per-frame files before any inference, so pristine38
and any new iter14 sources were excluded by construction and never
scored or used for tuning (labels file held 259 rows, 221 used).
Regenerated pred, truth, and bar margin match
`iter13-combined/per-frame-v13-bardp-{auto,manual}-221.jsonl` exactly
on all 221 frames in both modes. Saved as
`per-frame-v13-bardp-{auto,manual}-221-flags.jsonl` (scores and labels
only, no frames). Strips 0 to 25 (24 points plus 2 bar); tray
excluded.

Frozen thresholds were then applied check-only to unseen31,
additions18, pristine14, pristine13, pristine22, tilted4, pristine25,
all196, and all221. None of those cells influenced any threshold,
temperature, tau, decline, or model choice. Pristine25 was evaluated
once with the frozen candidate in iter13, so here it is a check-only
honest subset, not pristine. Pristine13, pristine14, and pristine22
have had reader or flag evaluations before. All196 and all221 mix
development and check-only cells and are bookkeeping only.

## Flag metrics at frozen v13 thresholds, manual corners

Manual is the handheld product path. Manual corners are the
refit/inner-field convention; some manual cells measure corner
convention as much as flags.

| Set | Priority flags/board | Priority P / R | All flags/board | Combined P / R | Residual errors/board | Unflagged correct | Exact after perfect flagged-only correction |
|---|---|---|---|---|---|---|---|
| expanded94 (development set) | 7.60 | 40.2% / 66.3% | 17.69 | 23.5% / 90.1% | 0.46 | 94.5% | 65/94 (orig 11/94) |
| unseen31 (check only) | 10.35 | 38.9% / 74.4% | 19.03 | 26.8% / 94.0% | 0.32 | 95.4% | 25/31 (orig 2/31) |
| additions18 (check only) | 9.44 | 38.2% / 64.4% | 19.33 | 25.9% / 89.1% | 0.61 | 90.8% | 14/18 (orig 1/18) |
| pristine14 (check only) | 9.79 | 51.8% / 68.3% | 18.29 | 35.2% / 86.5% | 1.00 | 87.0% | 7/14 (orig 0/14) |
| pristine13 (check only) | 10.15 | 48.5% / 66.7% | 19.62 | 35.3% / 93.8% | 0.46 | 92.8% | 10/13 (orig 0/13) |
| pristine22 (check only) | 7.68 | 47.3% / 79.2% | 15.05 | 30.2% / 99.0% | 0.05 | 99.6% | 21/22 (orig 3/22) |
| tilted4 (check only, manual corners) | 14.25 | 40.4% / 85.2% | 20.25 | 32.1% / 96.3% | 0.25 | 95.7% | 3/4 (orig 0/4) |
| pristine25 (check only) | 7.76 | 40.2% / 58.2% | 17.00 | 27.5% / 87.3% | 0.68 | 92.4% | 17/25 (orig 3/25) |
| all221 (mixed, bookkeeping only) | 8.57 | 41.9% / 68.1% | 17.87 | 26.9% / 91.2% | 0.47 | 94.3% | 162/221 (orig 20/221) |

Pooled LOSO held-out on expanded94 manual: priority 7.36 flags/board,
P 38.7%, R 61.9%; combined 18.17 flags/board, P 23.0%, R 90.5%;
residual 0.44/board; unflagged 94.4% correct; exact-after 67/94.

Old iter13 manual cuts (0.48 / 0.77) on the same v13 reads, for
comparison: unseen31 priority 9.19/board P 40.7% R 69.0%, combined
18.74/board R 93.5%, residual 0.35, exact-after 24/31; pristine25
priority 6.64/board R 53.7%, combined R 87.3%, residual 0.68;
all221 priority 7.42/board R 62.6%, combined 17.51/board R 90.9%,
residual 0.48, exact-after 160/221. The new manual pair trades about
one extra priority check per board for about 5 points of priority
recall on check-only cells, with combined recall and residual nearly
unchanged. That trade is the LOSO F1 optimum on the development set;
whether it feels better in review is a phone-test question, now asked
explicitly in PHONE-TEST-iter14.md.

Bar escalation check-only, manual cut 0.38 (unchanged): unseen31
escalated 8/31 boards, precision 62.5%, caught 5/6 wrong bar pairs;
pristine22 escalated 2/22, precision 100%, caught 2/3; pristine25
escalated 5/25, precision 20.0%, caught 1/3; expanded94 (development
set) escalated 15/94, precision 60.0%, caught 9/11; all221 escalated
49/221, precision 55.1%, caught 27/38. The pristine25 cell is the
caution: escalation transfer is uneven across source mixes. Treat
escalation as queue ordering only. The standing bar confirm prompt
remains the safeguard, especially with nonzero bar recall only 16/50
manual on all221.

## Flag metrics at frozen v13 thresholds, auto corners

| Set | Priority flags/board | Priority P / R | All flags/board | Combined P / R | Residual errors/board | Unflagged correct | Exact after perfect flagged-only correction |
|---|---|---|---|---|---|---|---|
| expanded94 (development set) | 7.89 | 41.9% / 62.1% | 19.63 | 24.4% / 90.0% | 0.53 | 91.7% | 64/94 (orig 11/94) |
| unseen31 (check only) | 10.03 | 38.3% / 69.2% | 20.10 | 25.0% / 90.7% | 0.52 | 91.3% | 21/31 (orig 1/31) |
| additions18 (check only) | 8.50 | 56.2% / 68.3% | 19.06 | 34.4% / 93.7% | 0.44 | 93.6% | 13/18 (orig 1/18) |
| pristine14 (check only) | 7.57 | 35.8% / 62.3% | 20.86 | 18.2% / 86.9% | 0.57 | 88.9% | 8/14 (orig 2/14) |
| pristine13 (check only) | 11.08 | 54.2% / 70.3% | 19.77 | 40.9% / 94.6% | 0.46 | 92.6% | 10/13 (orig 0/13) |
| pristine22 (check only) | 8.00 | 45.5% / 73.4% | 18.09 | 26.9% / 98.2% | 0.09 | 98.9% | 20/22 (orig 2/22) |
| tilted4 (check only, auto corners) | 14.25 | 49.1% / 57.1% | 22.00 | 47.7% / 85.7% | 1.75 | 56.2% | 2/4 (orig 0/4) |
| pristine25 (check only) | 7.44 | 45.2% / 52.5% | 17.96 | 30.3% / 85.0% | 0.96 | 88.1% | 15/25 (orig 4/25) |
| all221 (mixed, bookkeeping only) | 8.48 | 43.9% / 63.9% | 19.43 | 27.2% / 90.6% | 0.55 | 91.7% | 153/221 (orig 21/221) |

Pooled LOSO held-out on expanded94 auto: priority 7.96 flags/board,
P 40.9%, R 61.1%; combined 19.88 flags/board, P 24.0%, R 89.6%;
residual 0.55/board; unflagged 91.0% correct; exact-after 67/94.
Note pooled combined recall 89.6% sits just under the 90% design
target; the frozen cut on expanded94 itself gives 90.0%.

Bar escalation check-only, auto cut 0.35 (unchanged): unseen31
escalated 4/31, precision 100%, caught 4/7 wrong bar pairs;
pristine22 escalated 1/22, precision 100%, caught 1/3; pristine25
escalated 1/25, precision 0%, caught 0/4; all221 escalated 32/221,
precision 62.5%, caught 20/35.

Tilted4 auto remains the warning case: residual 1.75/board and 56.2%
unflagged correct means flags cannot rescue catastrophic auto
corners. That is the evidence behind manual-by-default routing, not a
flag problem. Combined recall below 90% on pristine14 (86.9% auto,
86.5% manual), pristine25 (85.0% auto, 87.3% manual), and additions18
manual (89.1%) means the needs-check tier does not guarantee 90%
capture on a new source mix. Exact-after assumes perfect fixing of
every flagged stack and touching nothing else; it is an upper bound,
not a workflow promise.

Bar strips: both bar halves are combined-flagged on every board in
every cell (2.00 flags/board), at low precision and 100% recall of
wrong bar strips. Strip flagging alone adds nothing beyond always
confirm the bar; escalation is the only bar-specific ordering signal,
and it is queue order only.

## Tau 0.55 and decline 0.6: confirmed, no change proposed

Decline rule: decline when min strip chosen_prob over strips 0 to 25
is below 0.6, or bar margin (top-two gap of the single signed bar
observation) is below tau 0.55. Both were checked, not re-tuned, on
expanded94 (development set) and the all221 honest subsets.

- Shipped pair (0.6 plus tau 0.55): decline 100% in every cell and
  both corner modes, accepted 0, confident-wrong 0. Same for the 0.6
  cut alone: max min-confidence per board is 0.499 auto and 0.464
  manual on expanded94, 0.499 auto and 0.509 manual on all221, so no
  board is near acceptance.
- Tau alone is not a safe gate: manual bar margin maxes at 0.548 on
  all221, so tau alone declines 100% manual, but auto tau alone
  accepts 4/221 boards and all 4 are wrong (unseen31 auto accepts
  1/31, wrong). Tau must never replace the decline cut.
- Tau as a bar flag has no ordering value on real frames: margin
  below 0.55 fires on 100% of manual boards and 98.2% of auto boards
  on all221. Keep tau as an acceptance gate only, never displayed,
  and keep qnet escalation (cuts 0.38 manual, 0.35 auto) as the bar
  ordering signal. Margin still separates wrong bar pairs in
  aggregate (AUC 0.93 expanded94 manual, 0.88 all221 manual, 0.92
  all221 auto), but at tau 0.55 it flags nearly everything.
- No safe acceptance in the joint sweep: at decline cut 0.4 with tau
  0.35, all221 accepts 5 auto (1 wrong) and 4 manual (1 wrong); at
  cut 0.3 with tau 0.35, 24 auto (17 wrong) and 20 manual (17
  wrong); at cut 0.5 with tau 0.35, all221 manual accepts 1 board
  and it is wrong. Any cell that accepts a meaningful number of
  boards accepts mostly wrong ones. Lowering tau or the decline cut
  is not supported by this evidence.
- Calibration at T=1.12 remains underconfident. Expanded94 manual:
  mean chosen_prob 0.634 against 82.3% strip accuracy, ECE 0.189,
  truth NLL 0.782; sum of (1 minus p) predicts 9.52 corrections/board
  against 4.61 actual wrong strips. Expanded94 auto: mean 0.609
  against 79.5%, ECE 0.193, NLL 0.898. LOSO temperature refit on
  expanded94: median T 0.81 auto, 0.75 manual. Do not change T in
  isolation: thresholds, bar cut, tau, and the decline cut must be
  re-derived jointly, and the gain is calibration cosmetics only
  while no numeric confidence is shown. Never display chosen_prob as
  a chance of correctness.

Conclusion: tau 0.55 and decline 0.6 both hold. No change proposed.
The only threshold changes this iteration are the flag cuts above.

## Prototype: preview-iter14.html

Rebuilt because thresholds changed (manual priority and needs-check,
auto priority). Standalone HTML, no external references, no network,
no embedded photo. Board diagrams are drawn in code from candidate
v13 per-frame outputs. Changes from preview-iter13:

- Manual flag cuts 0.52 / 0.78 in the review mock; bar escalation cut
  0.38 unchanged. Example reads regenerated from v13 manual-corner
  outputs on the same four frames: exact read still declined (18 of
  26 flagged, 5 priority), typical 5-correction read (20 flagged, 9
  priority), bar-missed 2-correction check-only read with bar
  escalation active (25 flagged, both bar halves priority), hard
  10-correction read (21 flagged, 11 priority). Example sources are
  labeled development set or check-only in the selector.
- Honest metrics table updated to candidate v13 all221 with
  development-set versus check-only labels, manual and auto rows,
  pristine25 labeled check-only (evaluated once in iter13), bar
  recall 17/50 auto and 16/50 manual, decline 100% at 0.6 plus tau
  0.55, pristine38 and iter14 sources not used, and the
  target-bar-not-met banner retained.
- Step 1 corner stage unchanged: six scenarios, landscape, diagonal,
  decline, and unavailable route to manual_default with a neutral
  inset quad; warn prefills and blocks Use these corners until each
  corner is dragged or explicitly confirmed; accept prefills with
  confirmation still required. No route skips corner confirmation or
  review. Manual-corner default retained.
- Review mock otherwise retained: queue chips, tap any stack, count
  and color correction, totals and missing-checker warning, mandatory
  confirm naming borne-off counts, on-roll choice, Use disabled until
  valid totals plus confirm plus on-roll, harness-only reveal truth.
  No green, tier never color alone, only check mark is checked-by-you,
  no numeric confidence anywhere.

Verification done here: embedded JavaScript passes `node --check`;
flag counts for the four examples were recomputed from the saved
per-frame scores and match the build script output (combined
18/20/25/21, priority 5/9/10/11); HTML has no external references;
no em dashes in any deliverable. No screenshot was taken: no headless
browser is available in this environment, so phone rendering is
verified by responsive CSS and syntax checks only, not visually.
Zachary opening it on his phone is the visual check. Drag uses
pointer events with touch-action none; loupe magnification and
VoiceOver adjustable handles from the spec are not in this mock and
remain integration requirements.

## Integration blockers, precise

1. Repo execution blocked. The local repo has no node_modules,
   installing would pull huge Expo dependencies and fetch scripts,
   and fresh clones in this loop have repeatedly been flagged by the
   execution-risk check. No deps were installed, no typecheck or
   tests ran, no repo files were modified. The iter13 patch proposal
   (`iter13-integration/patch-proposal-iter13.diff`) remains unapplied
   and uncompiled, and its threshold constants are now superseded:
   manual 0.52 / 0.78, auto 0.49 / 0.79, bar escalation manual 0.38
   and auto 0.35, decline 0.6 plus tau 0.55 as acceptance gate only.
   Any application must update those constants and re-derive again
   for the shipped corner convention and DP variant before use.
2. Rebase onto b22a81f not done. Base feat/offline-board-import is at
   b22a81f1841e60847ac8b89a82644cb0b43780fb (three commits, 21 files
   past 89c8567: stack-scan second pass, strip CNN point reader,
   angled alignment using checker rims and hinge edges). Iter13 base
   assessment: textual rebase risk low (loop changed only added files
   under scripts/board-vision/, base changed 21 files, overlap
   empty), semantic risk medium. Three semantic breaks to reconcile
   before applying: BoardCalibration gained broadcast and rimGrid
   flags, so ReaderInfo.flagsAvailable needs an explicit story for
   geometric, broadcast strip, and rimGrid reads (absent flags must
   never render as a clean read); base reader paths (stack-scan,
   point-read, rimGrid retry) have different score semantics from the
   loop strip reader at T=1.12, so these thresholds do not transfer
   to them without re-derivation; completeRead acceptance in
   locate-board.ts can replace a crop based on a complete 15/15 read
   before review, and must be reconciled so a complete read never
   suppresses flags, bar confirmation, or mandatory review. Rim-grid
   alignment is a candidate/gate feature behind confirmation only,
   rejected as default in iter13; manual-corner default is unchanged.
3. Screen edits are not in the patch proposal. Photo review and
   corner placement screens need their own change with unit tests, a
   Maestro flow for corner placement and review, PR evidence, and
   pnpm check-all green. None of that has run.
4. Accuracy itself: exact 21/221 auto, per-point 76.4%, corrections
   5.83, occupied 62.1%, decline 100%. Flags order attention inside
   mandatory review; they do not make the reader ready to test for
   accuracy.

## Caveats

- Expanded94 is development-set for model selection, corner tuning,
  thresholds, bar cut, and temperature. LOSO removes only the named
  fitted quantity. Check-only cells are small (unseen31 is 8 sources,
  pristine25 and pristine22 are 5 each, pristine13/14 are 4 each,
  tilted4 is 4 frames); per-cell precision and recall move several
  points per source.
- Bar escalation wrong-pair counts are tiny in check-only cells, and
  pristine25 transfer was poor in both modes. Precision 100% on 4
  escalations is not a safety property.
- Combined recall below 90% on pristine14, pristine25, and tilted4
  auto means the needs-check tier is not a 90% guarantee on new
  source mixes or bad corners. Residual corrections remain in every
  cell (0.32 to 1.00 per board manual check-only, 0.52 to 1.75 auto
  outside pristine22).
- Exact-after-flagged-correction is a perfect-user upper bound.
- Flags cover about 19 of 26 stacks per board combined manual on
  unseen31 and about 20 auto. The value is attention ordering inside
  mandatory review, not a lighter review. Unflagged accuracy 95.4%
  manual and 91.3% auto on unseen31 still requires a genuine full
  glance at every unflagged stack.
- Synthetic numbers play no part in this report; all figures are
  real labeled frames, local only, no frames embedded or committed.
  Pristine38 and new iter14 sources were excluded before inference
  and remain unspent for threshold purposes.

## Deliverables in this directory

- `preview-iter14.html`: standalone manual-corner-first prototype,
  rebuilt because thresholds changed.
- `PHONE-TEST-iter14.md`: updated phone notes.
- `eval_flags_iter14.py`: regeneration with assert, LOSO derivation,
  bar escalation derivation, frozen-threshold check-only metrics,
  tau/decline check, calibration, temperature refit. Pristine38 and
  iter14 sources excluded by exact all221 key restriction.
- `build_preview_iter14.py`: reproducible preview rebuild from
  preview-iter13 with v13 examples and new cuts.
- `metrics-integration-iter14.json`: full metrics, folds, sweeps,
  bins, bar uncertainty, escalation, and tau/decline cells.
- `per-frame-v13-bardp-auto-221-flags.jsonl`,
  `per-frame-v13-bardp-manual-221-flags.jsonl`: pred, truth,
  chosen_prob, bar decoded-net score, bar margin per frame,
  pred/truth/margin asserted equal to iter13-combined on all 221.
- `eval-iter14.log`: eval run output.
- This file. No em dashes in any deliverable.
