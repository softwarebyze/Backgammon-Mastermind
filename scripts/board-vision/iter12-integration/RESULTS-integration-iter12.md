# Iteration 12 integration and flag thresholds (worker 5, 2026-12-12)

Status: thresholds re-derived for v10 plus bar DP, preview deliberately
not rebuilt, patch proposal updated but unapplied. Nothing was
integrated into the app, no repo files were modified, nothing was
pushed or merged, checkpoint.json was not edited, and no downloaded
frame is embedded or committed. Mandatory Board/Photo review is
retained throughout: flags order attention, they never auto-accept a
board, and unflagged never means verified. The target bar is not met
(exact 17/196 all196 auto, per-point 76.3%, 5.87 corrections, decline
100% at 0.6, confident-wrong 0, no safe acceptance).

## Headline thresholds

| Corners | Priority LOSO median (range) | Final priority | Needs-check LOSO median (range) | Final needs-check | Iter10 v9 pair |
|---|---|---|---|---|---|
| auto | 0.469 (0.466 to 0.484) | 0.47 | 0.789 (0.757 to 0.830) | 0.79 | 0.49 / 0.79 |
| manual | 0.484 (0.484 to 0.485) | 0.48 | 0.766 (0.752 to 0.814) | 0.77 | 0.52 / 0.77 |

Ship the auto pair 0.47 / 0.79 with v10 plus bar DP at T=1.12 if and
when integration happens; the manual pair 0.48 / 0.77 is the
diagnostic and manual-corner variant. The needs-check cut did not
move in either mode. Only the priority queue shrinks a little.

## Method and development-set flag

Same protocol as iterations 7 and 10: leave-one-source-out (LOSO) on
expanded94 only (94 frames, 14 sources), separately per corner mode.
Priority maximizes strip-level F1 for catching wrong strips (flag
when chosen_prob < t); needs-check maximizes precision subject to
recall of wrong strips at least 0.90. Candidates are unique
chosen_prob values; the final threshold is the median of the 14 LOSO
fold thresholds rounded to two decimals.

Expanded94 is a development set: v10 and bar DP selection used
expanded94 macro/LOSO, auto corner weights were tuned on earlier
frames, and these thresholds come from expanded94 by LOSO. Pooled
LOSO held-out metrics remove the held source from threshold selection
only; they do not undo model or corner selection. Quote the
check-only cells for transfer, with their small sizes in mind.

Existing v10 per-frame outputs carry pred/truth only, no chosen
scores, so chosen_prob was regenerated with v10 inference at shipped
T=1.12 and the bar DP candidate (single signed observation,
bar_pair_gamma 2.0), using the iteration 11 combined corner maps
(including its detector fill for missing auto corners). Regenerated
pred/truth match `iter10-combined/per-frame-v10-bardp-{auto,manual}-170.jsonl`
exactly on all 170 shared frames in both modes, which validates the
extension to all196. Saved as
`per-frame-v10-bardp-{auto,manual}-196-flags.jsonl` (scores and
labels only, no frames). Strips 0 to 25 (24 points plus 2 bar); tray
excluded. Bar chosen_prob is the marginal label probability of the
decoded bar count, not the joint single-observation DP score, kept
for comparability with iteration 10; the standing bar confirm prompt
remains the real safeguard.

Frozen thresholds were then applied check-only to unseen31,
additions18, pristine14, pristine13, pristine22, and tilted4. None of
those cells influenced any threshold, temperature, or model choice.
Pristine22 is a first flag evaluation (first reader evaluation was
iteration 11); pristine13 and pristine14 have had reader evaluations
before, so they are honest transfer checks for flags, not pristine in
the strongest sense. Additions18 was first evaluated in iteration 8
in aggregate. All196 mixes development and check-only cells and is
bookkeeping only.

## Flag metrics at frozen v10 thresholds, auto corners

| Set | Priority flags/board | Priority P / R | All flags/board | Combined P / R | Residual errors/board | Unflagged correct | Exact after perfect flagged-only correction |
|---|---|---|---|---|---|---|---|
| expanded94 (development set) | 7.32 | 43.8% / 59.1% | 19.54 | 25.0% / 90.2% | 0.53 | 91.8% | 64/94 (orig 11/94) |
| unseen31 (check only) | 9.45 | 41.0% / 67.4% | 19.97 | 26.2% / 91.0% | 0.52 | 91.4% | 21/31 (orig 1/31) |
| additions18 (check only) | 8.44 | 55.9% / 66.9% | 18.78 | 35.2% / 93.7% | 0.44 | 93.8% | 13/18 (orig 1/18) |
| pristine14 (check only) | 6.86 | 37.5% / 59.0% | 20.86 | 18.2% / 86.9% | 0.57 | 88.9% | 9/14 (orig 2/14) |
| pristine13 (check only) | 10.69 | 54.7% / 67.9% | 19.54 | 41.7% / 94.6% | 0.46 | 92.9% | 10/13 (orig 0/13) |
| pristine22 (check only, first flag eval) | 7.55 | 48.8% / 69.8% | 18.00 | 28.5% / 97.4% | 0.14 | 98.3% | 19/22 (orig 2/22) |
| tilted4 (check only, auto corners) | 13.75 | 47.3% / 54.2% | 22.25 | 46.1% / 85.4% | 1.75 | 53.3% | 2/4 (orig 0/4) |
| all196 (mixed, bookkeeping only) | 8.11 | 45.6% / 63.0% | 19.52 | 27.5% / 91.5% | 0.50 | 92.3% | 138/196 (orig 17/196) |

Pooled LOSO held-out on expanded94 auto: priority 7.39 flags/board,
P 42.9%, R 58.5%; combined 19.80 flags/board, P 24.7%, R 90.2%;
residual 0.53/board; unflagged 91.4% correct; exact-after 67/94.
Close to the final-threshold development numbers, so threshold
overfitting to expanded94 sources looks small; model and corner
selection on expanded94 remain.

Against the old v9 auto pair 0.49 / 0.79 applied to the same v10
reads: combined flags, combined recall, residual, and exact-after are
identical on every cell, because the needs-check cut is unchanged.
The old pair only puts about 0.6 to 1.1 more stacks per board into
the priority queue (expanded94 8.12 vs 7.32, unseen31 10.06 vs 9.45,
pristine14 7.93 vs 6.86) with priority recall about 2 to 3 points
higher, and those stacks sit in the needs-check band instead under
the new pair. So the re-derivation confirms the burden shape rather
than changing it: about 20 of 26 stacks flagged combined, priority as
a queue, needs-check as a highlighted scan, residual about 0.5 errors
per board on unseen31, about 1 in 12 unflagged stacks still wrong
there. Exact-after assumes perfect fixing of every flagged stack and
touching nothing else; it is an upper bound, not a workflow promise.
Priority-only perfect correction reaches only 11/31 exact on
unseen31 auto, with residual after priority 1.87 per board, so
stopping after the priority pass is not enough.

Pristine22 flag numbers look strong (combined recall 97.4%, residual
0.14) but the reader still only got 2/22 exact at 5.27 corrections,
the cell is 22 frames from 5 sources, and it played no part in
threshold choice. Do not quote it as expected flag performance.
Pristine14 combined recall 86.9% is below the 90% design target, as
in iteration 10, so the needs-check tier does not guarantee 90%
capture on a new source mix. Tilted4 auto is the warning case:
residual 1.75/board and 53.3% unflagged correct means flags cannot
rescue catastrophic auto corners. Manual corners are the default for
landscape or diagonal handheld photos; auto there is decline or warn
only.

Bar strips: both bar halves are combined-flagged on every board in
every cell (2.00 flags/board; max bar chosen_prob 0.742 auto across
all196, below the 0.79 cut), at 9.4% precision and 100% recall on
all196 auto. The flag still adds nothing beyond always confirm the
bar, especially with nonzero bar recall only 16/46 on all196 auto.
The standing bar prompt stands.

## Flag metrics at frozen v10 thresholds, manual corners

Manual corners are the refit/inner-field convention; some manual
cells measure corner convention as much as flags. Auto remains the
broadcast product path, manual is the landscape/diagonal default.

| Set | Priority flags/board | Priority P / R | All flags/board | Combined P / R | Residual errors/board | Unflagged correct | Exact after perfect flagged-only correction |
|---|---|---|---|---|---|---|---|
| expanded94 (development set) | 6.55 | 42.7% / 60.3% | 17.27 | 24.2% / 90.1% | 0.46 | 94.8% | 64/94 (orig 11/94) |
| unseen31 (check only) | 9.13 | 42.4% / 71.0% | 18.52 | 27.5% / 93.5% | 0.35 | 95.3% | 24/31 (orig 2/31) |
| additions18 (check only) | 8.06 | 40.0% / 56.9% | 18.72 | 27.0% / 89.2% | 0.61 | 91.6% | 14/18 (orig 1/18) |
| pristine14 (check only) | 8.79 | 58.5% / 66.7% | 17.79 | 37.3% / 86.1% | 1.07 | 87.0% | 7/14 (orig 0/14) |
| pristine13 (check only) | 9.08 | 50.0% / 62.1% | 19.31 | 35.5% / 93.7% | 0.46 | 93.1% | 10/13 (orig 0/13) |
| pristine22 (check only) | 6.73 | 50.0% / 69.2% | 14.32 | 33.7% / 99.1% | 0.05 | 99.6% | 21/22 (orig 2/22) |
| tilted4 (check only, manual corners) | 13.25 | 41.5% / 81.5% | 20.00 | 32.5% / 96.3% | 0.25 | 95.8% | 3/4 (orig 0/4) |
| all196 (mixed, bookkeeping only) | 7.58 | 45.0% / 64.0% | 17.49 | 27.9% / 91.6% | 0.45 | 94.7% | 143/196 (orig 16/196) |

Pooled LOSO held-out on expanded94 manual: priority 6.74
flags/board, P 42.4%, R 61.7%; combined 17.61 flags/board, P 23.8%,
R 90.4%; residual 0.45/board; unflagged 94.7% correct; exact-after
65/94. The old manual pair 0.52 / 0.77 on the same reads again gives
identical combined results everywhere, with about 0.8 to 1.4 more
priority flags per board. The tilted4 manual row against its auto
row (residual 0.25 vs 1.75, unflagged 95.8% vs 53.3%) is the
cleanest small-cell evidence for manual-corner default on diagonal
handheld photos, alongside the iteration 11 corner result
(catastrophic 23/34 enlarged, gate decline-only).

## Decline and calibration for v10 plus bar DP

Decline rule unchanged: decline when min strip chosen_prob over
strips 0 to 25 is below 0.6. Decline is 100% in every cell and both
corner modes, confident-wrong is 0 everywhere, and the strict rule
(mean at least 0.90 and min at least 0.75, board wrong) is also 0.
Max min-confidence per board: expanded94 0.506 auto / 0.469 manual;
unseen31 0.365 / 0.308; additions18 0.348 / 0.409; pristine14
0.411 / 0.278; pristine13 0.280 / 0.329; pristine22 0.285 / 0.319;
tilted4 0.221 / 0.157. No board is near acceptance.

Acceptance sweep on min-confidence, auto: expanded94 accepts 16
(5 exact) at 0.30 and 1 (1 exact) at 0.40; unseen31 accepts 2
(0 exact) at 0.30 and 0 at 0.40; additions18 accepts 6 (1 exact) at
0.30; pristine22 and tilted4 accept 0 even at 0.30. Any threshold
low enough to accept a useful number of boards accepts mostly wrong
ones. Keep decline at 0.6 and mandatory review; there is still no
safe acceptance rule.

Calibration at T=1.12 remains underconfident, same shape as v9.
Expanded94 auto: mean chosen_prob 0.608 against 79.2% strip
accuracy, chosen-prob ECE 0.191, truth NLL 0.906. Sum of (1 minus p)
predicts 10.20 corrections/board against 5.41 actual wrong strips,
roughly double. Never display chosen_prob as a chance of correctness
and never display sum(1 minus p) as expected corrections. LOSO
temperature refit on expanded94: median T 0.81 auto (range 0.77 to
0.84), 0.76 manual (0.72 to 0.79), matching the v9 refit. As in
iteration 10, do not change T in isolation: a temperature change
rescales every chosen_prob, so thresholds and the decline cut must be
re-derived jointly, and the gain is calibration cosmetics only while
no numeric confidence is shown. Ship v10 as-is at T=1.12 with
0.47 / 0.79 auto and no numeric confidence in the UI.

## Preview decision: not rebuilt

Metrics and thresholds did not materially change. Needs-check is
unchanged in both modes, combined burden and residual are identical
to the old pair on every cell, decline stays 100%, and headline
accuracy moved only by the larger denominator (all170 15/170 to
all196 17/196, same conclusion). Rebuilding the preview would either
swap thresholds under v9 example reads, which would mismatch flags
and reads, or require new example selection for no change in what
Zachary is being asked to judge: review flow, flag burden, bar
prompt, decline routing. So `preview-iter11.html` stands, and
`PHONE-TEST-iter12.md` updates the phone notes: threshold change
explained, all196 headline noted, and manual corners as the default
for landscape or diagonal handheld photos with auto decline/warn
only. If a future iteration moves the needs-check cut, combined
burden, or example reads materially, rebuild the preview then with
matched reads and flags.

## Patch proposal and base b22a81f

`patch-proposal-iter12.diff` updates the iteration 11 proposal:
priority cut 0.49 to 0.47 (manual pair noted), bar recall comment to
16/46 all196 auto, unflagged-risk comment to the v10 unseen31 check
(91.4%), calibration comment to expanded94 v10 numbers, and a base
note. It remains unapplied and uncompiled. Repo execution is still
blocked: the local repo has no node_modules, installing would pull
huge Expo dependencies and fetch scripts, and fresh clones in this
loop have repeatedly been flagged by the execution-risk check. No
deps were installed, no typecheck or tests ran, no repo files were
modified. Repo files were read as plain text only.

Base change impact: feat/offline-board-import moved to b22a81f
(angled alignment) after the proposal was drafted against 89c8567.
The local repo text inspected here is still at 89c8567, where
`types.ts` shows the same BoardObservation shape the proposal patches
(points, bar, checkers, conflicts, reviewRequired literal true), so
no conflict was found in the inspected text. That is not verification
against b22a81f. Angled alignment most likely touches geometry,
locate-board, or decode paths rather than types.ts plus a new
review-flags.ts, so direct textual conflict risk looks low, but a
rebase check against b22a81f is required before applying, in
particular for BoardObservation, conflicts, mirror/rotate/swap
transforms, the shipped corner convention (manual default for
landscape/diagonal), and any new alignment confidence or decline
signal that should merge into review flags. When implemented, repo
definition of done applies: unit tests, a Maestro flow for the review
screen, PR evidence, and pnpm check-all green. None of that has run.

## Caveats

- Expanded94 is development-set for model selection, corner tuning,
  thresholds, and temperature. LOSO removes only the named fitted
  quantity. Check-only cells are small (unseen31 is 8 sources,
  pristine22 is 5, pristine13/14 are 4 each, tilted4 is 4 frames);
  per-cell precision and recall move several points per source.
- Combined recall below 90% on pristine14 (86.9% auto, 86.1%
  manual) and tilted4 auto (85.4%) means the needs-check tier is not
  a 90% guarantee on new source mixes or bad corners.
- Exact-after-flagged-correction is a perfect-user upper bound.
- Flags cover about 20 of 26 strips per board combined auto. The
  value is attention ordering inside mandatory review, not a lighter
  review. Unflagged accuracy 91.4% on unseen31 auto still requires a
  genuine full glance at every unflagged stack.
- Synthetic numbers play no part in this report; all figures are
  real labeled frames, local only, no frames embedded or committed.

## Deliverables in this directory

- `eval_flags_iter12.py`: regeneration with assert, LOSO derivation,
  frozen-threshold check-only metrics, calibration, temperature refit.
- `metrics-integration-iter12.json`: full metrics, folds, sweeps, bins.
- `per-frame-v10-bardp-auto-196-flags.jsonl`,
  `per-frame-v10-bardp-manual-196-flags.jsonl`: pred/truth/chosen_prob
  per frame, pred/truth asserted equal to iter10-combined on 170.
- `patch-proposal-iter12.diff`: unapplied proposal, v10 thresholds,
  base b22a81f note.
- `PHONE-TEST-iter12.md`: updated phone notes, manual-corner default.
- This file. No em dashes in any deliverable.
