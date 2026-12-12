# Iteration 13 integration and flag thresholds (2026-12-12)

Status: manual-corner-default prototype rebuilt, flag thresholds
re-derived for candidate v10 point head plus bar F2e2a275 plus bar DP,
patch proposal updated. Nothing was integrated into the app, no repo
files were modified, nothing was pushed or merged, checkpoint.json,
labels, manifest, and PR body were not edited, and no downloaded frame
is embedded or committed. Mandatory Board/Photo review is retained
throughout: flags order attention, they never auto-accept a board, and
unflagged never means verified. No numeric confidence is displayed for
any stack. The target bar is not met (exact 17/196 all196 auto and
16/196 manual, per-point 76.3% auto and 78.6% manual, 5.86 and 5.33
corrections, decline 100%, confident-wrong 0, no safe acceptance).

## Headline thresholds

| Corners | Priority LOSO median (range) | Final priority | Needs-check LOSO median (range) | Final needs-check | Iter12 v10 pair |
|---|---|---|---|---|---|
| auto | 0.478 (0.468 to 0.523) | 0.48 | 0.789 (0.757 to 0.830) | 0.79 | 0.47 / 0.79 |
| manual | 0.484 (0.484 to 0.542) | 0.48 | 0.766 (0.752 to 0.814) | 0.77 | 0.48 / 0.77 |

Manual corners are the handheld default, so the manual pair 0.48 /
0.77 is the product pair for handheld photos. The auto pair 0.48 /
0.79 covers broadcast or upright auto-corner reads. Against iter12,
only the auto priority cut moved, by 0.01. Needs-check did not move in
either mode, so combined burden, combined recall, residual, and
exact-after are essentially unchanged. The bar head change did not
change the review burden shape.

Bar escalation cut, new this iteration: when the internal decoded-net
bar score q(a-b) from the single signed bar observation falls below
the cut, both bar halves move to the priority queue. LOSO on
expanded94, development set: manual cut 0.38 (median 0.379, range
0.267 to 0.417), auto cut 0.35 (median 0.354, range 0.354 to 0.434).
Both bar halves are always flagged and always need explicit
confirmation at any score; escalation only orders attention, and no
bar number is ever displayed. Diagnostic support: mean decoded-net
score was 0.53 on correct bar pairs against 0.31 on wrong pairs,
all196 auto, AUC 0.93 for wrong-pair detection. That AUC is
descriptive, not a fitted guarantee, and bar-pair wrong counts are
small (31 of 196 auto, 35 of 196 manual).

## Method and development-set flag

Same protocol as iterations 7, 10, and 12: leave-one-source-out
(LOSO) on expanded94 only (94 frames, 14 sources), separately per
corner mode. Priority maximizes strip-level F1 for catching wrong
strips (flag when chosen_prob < t); needs-check maximizes precision
subject to recall of wrong strips at least 0.90. Candidates are
unique chosen_prob values; the final threshold is the median of the
14 LOSO fold thresholds rounded to two decimals. Bar escalation uses
the same LOSO shape at board level: cut maximizes F1 for a wrong bar
pair.

Expanded94 is a development set: v10 and bar selection used
expanded94 macro/LOSO, auto corner weights were tuned on earlier
frames, and these thresholds come from expanded94 by LOSO. Pooled
LOSO held-out metrics remove the held source from threshold selection
only; they do not undo model or corner selection. Quote the
check-only cells for transfer, with their small sizes in mind.

Chosen scores were regenerated with candidate inference at shipped
T=1.12 (v10 point head frozen, bar head F2e2a275 from iter12-bar,
bar DP single signed observation, bar_pair_gamma 2.0), using the
iter11-combined corner maps. Regenerated pred/truth match
`iter12-combined/per-frame-barF2-bardp-{auto,manual}-196.jsonl`
exactly on all 196 frames in both modes. Pristine25 sources were
excluded by source id before any inference, so pristine25 was not
spent and no candidate score exists on those frames. Saved as
`per-frame-barF2-bardp-{auto,manual}-196-flags.jsonl` (scores and
labels only, no frames). Strips 0 to 25 (24 points plus 2 bar); tray
excluded.

Frozen thresholds were then applied check-only to unseen31,
additions18, pristine14, pristine13, pristine22, and tilted4. None
of those cells influenced any threshold, temperature, or model
choice. Pristine13, pristine14, and pristine22 have had reader or
flag evaluations before, so they are honest transfer checks, not
pristine in the strongest sense. All196 mixes development and
check-only cells and is bookkeeping only.

## Flag metrics at frozen candidate thresholds, manual corners

Manual is the handheld product path. Manual corners are the
refit/inner-field convention; some manual cells measure corner
convention as much as flags.

| Set | Priority flags/board | Priority P / R | All flags/board | Combined P / R | Residual errors/board | Unflagged correct | Exact after perfect flagged-only correction |
|---|---|---|---|---|---|---|---|
| expanded94 (development set) | 6.38 | 43.5% / 59.9% | 17.27 | 24.2% / 90.1% | 0.46 | 94.8% | 64/94 (orig 11/94) |
| unseen31 (check only) | 9.10 | 42.6% / 70.6% | 18.55 | 27.7% / 93.5% | 0.35 | 95.2% | 24/31 (orig 2/31) |
| additions18 (check only) | 7.89 | 40.8% / 56.9% | 18.72 | 27.0% / 89.2% | 0.61 | 91.6% | 14/18 (orig 1/18) |
| pristine14 (check only) | 8.79 | 58.5% / 66.7% | 17.79 | 37.3% / 86.1% | 1.07 | 87.0% | 7/14 (orig 0/14) |
| pristine13 (check only) | 9.08 | 49.2% / 61.7% | 19.31 | 35.1% / 93.6% | 0.46 | 93.1% | 10/13 (orig 0/13) |
| pristine22 (check only) | 6.73 | 50.0% / 69.2% | 14.32 | 33.7% / 99.1% | 0.05 | 99.6% | 21/22 (orig 2/22) |
| tilted4 (check only, manual corners) | 13.25 | 41.5% / 81.5% | 20.00 | 32.5% / 96.3% | 0.25 | 95.8% | 3/4 (orig 0/4) |
| all196 (mixed, bookkeeping only) | 7.48 | 45.4% / 63.7% | 17.50 | 27.9% / 91.6% | 0.45 | 94.7% | 143/196 (orig 16/196) |

Pooled LOSO held-out on expanded94 manual: priority 7.26 flags/board,
P 39.7%, R 62.2%; combined 17.61 flags/board, P 23.8%, R 90.4%;
residual 0.45/board; unflagged 94.7% correct; exact-after 65/94.

Bar escalation check-only, manual cut 0.38: unseen31 escalated 8/31
boards, precision 62.5%, caught 5/6 wrong bar pairs; pristine22
escalated 2/22, precision 100%, caught 2/3; expanded94 (development
set) escalated 15/94, precision 60.0%, caught 9/11; all196 escalated
44/196, precision 59.1%, caught 26/35. Small wrong-pair counts: one
board moves recall by 17 to 33 points in the check-only cells. Treat
escalation as queue ordering with encouraging transfer, not as a
bar-safety claim. The standing bar confirm prompt remains the
safeguard, especially with nonzero bar recall only 15/46 manual.

## Flag metrics at frozen candidate thresholds, auto corners

| Set | Priority flags/board | Priority P / R | All flags/board | Combined P / R | Residual errors/board | Unflagged correct | Exact after perfect flagged-only correction |
|---|---|---|---|---|---|---|---|
| expanded94 (development set) | 7.64 | 42.8% / 60.6% | 19.54 | 24.9% / 90.1% | 0.53 | 91.8% | 64/94 (orig 11/94) |
| unseen31 (check only) | 9.81 | 40.8% / 69.7% | 19.97 | 26.2% / 91.0% | 0.52 | 91.4% | 21/31 (orig 1/31) |
| additions18 (check only) | 8.50 | 55.6% / 67.5% | 18.78 | 34.9% / 93.7% | 0.44 | 93.8% | 13/18 (orig 1/18) |
| pristine14 (check only) | 7.36 | 35.0% / 59.0% | 20.86 | 18.2% / 86.9% | 0.57 | 88.9% | 9/14 (orig 2/14) |
| pristine13 (check only) | 10.69 | 56.1% / 69.6% | 19.54 | 41.7% / 94.6% | 0.46 | 92.9% | 10/13 (orig 0/13) |
| pristine22 (check only) | 7.73 | 50.0% / 73.3% | 18.00 | 28.5% / 97.4% | 0.14 | 98.3% | 19/22 (orig 2/22) |
| tilted4 (check only, auto corners) | 13.25 | 49.1% / 54.2% | 22.25 | 46.1% / 85.4% | 1.75 | 53.3% | 2/4 (orig 0/4) |
| all196 (mixed, bookkeeping only) | 8.37 | 45.2% / 64.5% | 19.52 | 27.5% / 91.5% | 0.50 | 92.3% | 138/196 (orig 17/196) |

Pooled LOSO held-out on expanded94 auto: priority 7.72 flags/board,
P 41.6%, R 59.6%; combined 19.80 flags/board, P 24.6%, R 90.1%;
residual 0.53/board; unflagged 91.4% correct; exact-after 67/94.

Bar escalation check-only, auto cut 0.35: unseen31 escalated 4/31,
precision 100%, caught 4/7 wrong bar pairs; pristine22 escalated
1/22, precision 100%, caught 1/3; all196 escalated 31/196, precision
64.5%, caught 20/31.

Tilted4 auto remains the warning case: residual 1.75/board and 53.3%
unflagged correct means flags cannot rescue catastrophic auto
corners. That is the evidence behind manual-by-default routing, not a
flag problem. Pristine14 combined recall below 90% in both modes
(86.9% auto, 86.1% manual) means the needs-check tier does not
guarantee 90% capture on a new source mix. Exact-after assumes
perfect fixing of every flagged stack and touching nothing else; it
is an upper bound, not a workflow promise.

Bar strips: both bar halves are combined-flagged on every board in
every cell (2.00 flags/board; max bar chosen_prob 0.756 auto and
0.672 manual across all196, below both needs-check cuts), at 8.7%
precision auto and 9.9% manual, 100% recall. Strip flagging alone
adds nothing beyond always confirm the bar; escalation is the only
bar-specific ordering signal, and it is queue order only.

## Decline and calibration for the candidate

Decline rule unchanged: decline when min strip chosen_prob over
strips 0 to 25 is below 0.6. Decline is 100% in every cell and both
corner modes, confident-wrong is 0 everywhere, and the strict rule
(mean at least 0.90 and min at least 0.75, board wrong) is also 0.
Max min-confidence per board: expanded94 0.506 auto / 0.469 manual;
unseen31 0.365 / 0.308; pristine22 0.285 / 0.319. No board is near
acceptance. There is still no safe acceptance rule.

Calibration at T=1.12 remains underconfident. Expanded94 auto: mean
chosen_prob 0.610 against 79.3% strip accuracy, ECE 0.190, truth NLL
0.902. Sum of (1 minus p) predicts 10.15 corrections/board against
5.39 actual wrong strips. Never display chosen_prob as a chance of
correctness and never display sum(1 minus p) as expected corrections.
LOSO temperature refit on expanded94: median T 0.81 auto, 0.76
manual. Do not change T in isolation: thresholds, bar cut, and the
decline cut must be re-derived jointly, and the gain is calibration
cosmetics only while no numeric confidence is shown.

## Prototype: preview-iter13.html

Standalone HTML, no external references, no network, no embedded
photo. Board diagrams are drawn in code from candidate per-frame
outputs. Changes from preview-iter11:

- Step 1 corner stage implementing the iter12 routing spec as an
  interaction: six scenarios (landscape handheld, diagonal or
  end-on, portrait gate decline, portrait gate warn, portrait gate
  accept, detector unavailable). Landscape, diagonal, decline, and
  unavailable route to manual_default with a neutral inset quad
  (10% width, 12% height); the declined pick is never shown. Warn
  prefills a rough quad with banner and blocks Use these corners
  until each corner is dragged or explicitly confirmed. Accept
  prefills with confirmation still required. Draggable 48px handles
  on a synthetic board diagram, live validity (convex, area 12% to
  98%) with specific messages and disabled primary button, undo,
  reset, rotate assignment, retake note. No route skips corner
  confirmation or review.
- Step 2 review with matched candidate manual-corner example reads
  and manual flag cuts 0.48 / 0.77: exact read still declined (17 of
  26 flagged), typical 5-correction read (20 flagged), bar-missed
  2-correction read from a check-only cell with bar escalation active
  (25 flagged, both bar halves priority), hard 10-correction read
  (21 flagged). Example sources are labeled development set or
  check-only in the selector.
- Bar uncertainty display: when escalation fires, both bar halves
  carry the priority ring and badge, sit at the front of the queue,
  and the bar editor says bar uncertainty is high on this read. No
  number is shown. When it does not fire, the standing always-confirm
  bar prompt still applies.
- Honest metrics table updated to the candidate with development-set
  versus check-only labels, manual and auto rows, bar recall 17/46
  auto and 15/46 manual, decline 100%, pristine25 not spent, and the
  target-bar-not-met banner retained.
- Decline banner now offers Place corners myself (scrolls to Step 1),
  Retake, and Hand-correct. Review mock otherwise retained: queue
  chips, tap any stack, count and color correction, totals and
  missing-checker warning, mandatory confirm naming borne-off counts,
  on-roll choice, Use disabled until valid totals plus confirm plus
  on-roll, harness-only reveal truth. No green, tier never color
  alone, only check mark is checked-by-you.

Verification done here: embedded JavaScript passes `node --check`;
a node DOM-stub harness exercised the real script and passed 15
assertions (default landscape manual route, neutral quad, warn
blocking until 4 corner confirms, decline using neutral quad, crossed
quad invalid with message and disabled button, example flag counts
20/25, bar escalation tiers, exact example still declining); flag
counts for the four examples were recomputed from the saved per-frame
scores; HTML has no external references; no em dashes in any
deliverable. No screenshot was taken: no headless browser is
available in this environment (no chromium, firefox, or playwright),
so phone rendering is verified by responsive CSS, syntax checks, and
the DOM-stub harness only, not visually. Zachary opening it on his
phone is the visual check. Drag uses pointer events with touch-action
none; loupe magnification and VoiceOver adjustable handles from the
spec are not in this mock and remain integration requirements.

## Patch proposal and base b22a81f dependency

`patch-proposal-iter13.diff` updates the iteration 12 proposal:
candidate thresholds by corner mode (manual 0.48 / 0.77 primary, auto
0.48 / 0.79), bar escalation in `assignReviewFlags` with cuts manual
0.38 and auto 0.35, bar halves always flagged, corner route types in
`types.ts`, and a new pure `corner-routing.ts` implementing the
routing table (landscape, diagonal, decline, unavailable to
manual_default neutral inset; portrait warn to prefilled-flagged;
portrait accept to prefilled with confirm) plus test sketches for
both modules. It remains unapplied and uncompiled. Repo execution is
still blocked: the local repo has no node_modules, installing would
pull huge Expo dependencies and fetch scripts, and fresh clones in
this loop have repeatedly been flagged by the execution-risk check.
No deps were installed, no typecheck or tests ran, no repo files were
modified.

Files it would touch, after the rebase check: 
`src/lib/board-vision/types.ts`, new
`src/lib/board-vision/review-flags.ts`, new
`src/lib/board-vision/corner-routing.ts`, new test sketches for both,
and the photo review and corner placement screens under the contract
in comments (screen edits are not in the diff and need their own
change). No other files.

Base dependency, unresolved: feat/offline-board-import moved to
b22a81f (angled alignment using checker rims and hinge edges). Another
worker is assessing the rebase in iteration 13; this proposal does
not assume that assessment and notes the dependency only. A rebase
check against b22a81f is required before applying, in particular for
BoardObservation, conflicts, mirror/rotate/swap transforms, the
shipped corner convention, and whether b22a81f alignment can emit
gate-style features or is warp-time only. Until held-out evidence
supports it, b22a81f alignment is another initialization candidate
behind the same manual-default routing and mandatory review, never an
auto-accept. When implemented, repo definition of done applies: unit
tests, a Maestro flow for corner placement and review, PR evidence,
and pnpm check-all green. None of that has run.

## Caveats

- Expanded94 is development-set for model selection, corner tuning,
  thresholds, bar cut, and temperature. LOSO removes only the named
  fitted quantity. Check-only cells are small (unseen31 is 8 sources,
  pristine22 is 5, pristine13/14 are 4 each, tilted4 is 4 frames);
  per-cell precision and recall move several points per source.
- Bar escalation wrong-pair counts are tiny in check-only cells.
  Precision 100% on 4 escalations is not a safety property.
- Combined recall below 90% on pristine14 and tilted4 auto means
  the needs-check tier is not a 90% guarantee on new source mixes or
  bad corners.
- Exact-after-flagged-correction is a perfect-user upper bound.
- Flags cover about 18 of 26 stacks per board combined manual on
  unseen31 and about 20 auto. The value is attention ordering inside
  mandatory review, not a lighter review. Unflagged accuracy 95.2%
  manual and 91.4% auto on unseen31 still requires a genuine full
  glance at every unflagged stack.
- Synthetic numbers play no part in this report; all figures are
  real labeled frames, local only, no frames embedded or committed.
  Pristine25 was excluded before inference and remains unspent for
  this candidate.

## Deliverables in this directory

- `preview-iter13.html`: standalone manual-corner-first prototype.
- `eval_flags_iter13.py`: regeneration with assert, LOSO derivation,
  bar escalation derivation, frozen-threshold check-only metrics,
  calibration, temperature refit. Pristine25 excluded by source id.
- `metrics-integration-iter13.json`: full metrics, folds, sweeps,
  bins, bar uncertainty and escalation cells.
- `per-frame-barF2-bardp-auto-196-flags.jsonl`,
  `per-frame-barF2-bardp-manual-196-flags.jsonl`: pred, truth,
  chosen_prob, bar decoded-net score per frame, pred/truth asserted
  equal to iter12-combined on all 196.
- `patch-proposal-iter13.diff`: unapplied, uncompiled proposal,
  manual-default routing plus flag channel, b22a81f dependency noted.
- `PHONE-TEST-iter13.md`: updated phone notes.
- `eval-iter13.log`: eval run output.
- This file. No em dashes in any deliverable.
