# Iteration 11 integration and phone preview (worker 5, 2026-12-12)

Status: standalone preview plus patch proposal only. Nothing was integrated
into the app, no repo files were modified, nothing was pushed or merged,
checkpoint.json was not edited, and no downloaded frame is embedded or
committed. Mandatory Board/Photo review is retained in every part of this
design. The target bar is not met and this is not ready to test for
accuracy. It is ready only for Zachary to judge the review flow and flag
burden on his phone.

## Repo execution check

Repo execution did not work and was not forced. The local repo at
`~/workspace/board-vision-sim-loop/repo` has no `node_modules`. Installing
would pull huge Expo dependencies and the package preinstall hook fetches
the bgsage engine, and fresh clones in this loop have repeatedly been
flagged by the execution-risk check. Per task rules I did not install huge
deps, did not run typecheck or tests, and did not modify repo files.
Repo files were read as plain text only (`types.ts`, `AGENTS.md`, plus the
iter9 integration map of PR #397). So the code deliverable is a patch
proposal diff, not an applied and tested change. When it is implemented,
repo definition of done applies: unit tests, a Maestro flow for the review
screen, PR evidence, and `pnpm check-all` green. None of that has run.

## What was built

1. `preview-iter11.html`: one self-contained HTML file, no external
   references, no network, no embedded photo. Board diagrams are drawn in
   code from existing per-frame outputs. It contains:
   - Honest metrics table for v10 plus bar DP with development-set versus
     honest-cell labels: expanded94 auto 11/94 exact, 77.9% per point,
     5.41 corrections (development set); unseen31 auto 1/31, 77.2%, 5.74
     (honest); pristine13 auto 0/13, 65.4%, 8.62 (honest); all170 auto
     15/170, 76.6%, 5.81, occupied 63.1%, bar nonzero 15/42, bar false
     positives 6 (mixed bookkeeping); all170 manual 14/170, 78.6%, 5.35.
   - Decline 100% at 0.6, confident-wrong 0, no safe acceptance, and a
     plain target-bar-not-met banner at the top.
   - Four example reads from `iter10-flags/per-frame-v9-auto-157-flags.jsonl`
     so reads and flags come from the same reader: exact read still
     declined (18 of 26 flagged), typical 5-correction read (24 flagged),
     bar-missed 1-correction read (23 flagged, dark bar read empty against
     truth 2), hard 10-correction read (21 flagged, 5 wrong stacks
     unflagged). Flag counts were recomputed from the embedded scores.
   - Working review mock: tap any point or bar half to select, count
     stepper, Light/Dark/Empty color correction, queue chips in correction
     order, mark checked and advance, next flagged, progress, totals,
     missing-checker warning, mandatory confirm naming borne-off counts,
     on-roll choice, and a Use button that stays disabled until valid
     totals plus confirm plus on-roll, then reports mock only.
   - Harness-only reveal-truth scoring, labeled not in the app, which
     outlines remaining wrong stacks and names unflagged-and-wrong ones.
2. `patch-proposal-iter11.diff`: unapplied proposal against repo
   board-vision files. It adds the confidence channel to
   `BoardObservation` in `types.ts` (review flags with tier and queue rank,
   reader id, declined boolean, flags-available boolean, standing bar
   review), a new pure `review-flags.ts` (tier assignment, decline cut,
   missing-checker computation, flow contract in comments), and a test
   sketch. Raw scores stay internal and never render.
3. `PHONE-TEST-iter11.md`: step-by-step phone instructions, what to check,
   what to report, and the limits of the preview.
4. This file.

Validation done here: embedded JavaScript passes `node --check`, flag
counts and totals for the four examples were recomputed in node, the HTML
has no external references, and no em dashes appear in any deliverable.
No screenshot was taken; no headless browser was available in this
environment, so phone rendering is verified by responsive CSS and syntax
checks only, not visually. Zachary opening it is the visual check.

## Design decisions

- Confidence channel: tier plus queue rank cross into the UI. Numeric
  confidence does not. Scores at T=1.12 are underconfident (mean chosen
  score 0.60 against 79% strip accuracy on expanded94 auto), so a number
  would mislead, and sum(1 minus p) overpredicts corrections roughly
  twofold. If a calibrated score is ever validated, it gets its own name
  and its own derivation.
- Per-point flags: priority below 0.49, needs-check below 0.79, the v9
  auto pair from leave-one-source-out on expanded94 (development set).
  Frozen transfer on unseen31: combined recall 91.5%, residual 0.48
  errors per board, exact after perfect flagged-only correction 21/31,
  about 1 in 12 unflagged stacks still wrong. These thresholds must be
  re-derived for v10 plus bar DP, the shipped corner convention, and the
  shipped DP variant before app use. The preview uses v9 examples so the
  flags shown are the flags measured.
- Decline routing: decline is a routing state inside mandatory review,
  with recrop, retake, or hand-correct offered in place. It never blocks
  review, never imports, and is never a user error. Only a truly empty
  read keeps the current no-checkers error. At 100% decline this banner
  is the normal path today, and the copy says so honestly.
- Missing-checker warning: totals below 15 per side produce an explicit
  warning, and missing checkers become borne off only through the confirm
  line naming both counts. Overfull sides block confirm. A photo never
  establishes borne-off counts on its own.
- Bar uncertainty: both bar halves are tappable, always carry the standing
  confirm prompt, and stay in the queue even when unflagged. Bar flags
  fire on both halves on essentially every board, and nonzero bar recall
  is only 15/42 on all170 auto, so an empty bar read is explicitly not
  trusted. The bar-missed example demonstrates exactly this failure.
- Burden honesty: about 20 of 26 stacks flagged per board combined.
  Priority is a queue, needs-check is a highlighted scan, queue completion
  never checks the confirm box or enables Use, there is no green anywhere,
  tier is never color alone (solid ring plus exclamation, dashed ring plus
  question mark), and the only check mark is checked-by-you. Unflagged
  copy states the measured residual risk instead of implying verified.
- Flags absent versus empty: geometric and overhead readers cannot flag.
  Absent flags must render check-every-stack copy with no queue, never a
  clean-looking board.
- Transforms: mirror and rotate remap flag targets like conflicts,
  swap-colors swaps bar targets, and any transform clears checked marks.
  This remains a product call for Zachary, with clearing recommended.

## Honest limits

- Accuracy is the blocker, not plumbing. Exact 15/170 auto against a 75 to
  90% target, per-point 76.6% against 98%, corrections 5.81 against at
  most 1.0, occupied accuracy 63.1%, bar nonzero 15/42, decline 100%.
  Integrating now would ship a heavy review queue, which is why this is a
  preview and proposal, not an integration.
- Example boards are v9 reads because v10 per-frame outputs carry no
  chosen scores for flags. Headline metrics are v10 plus bar DP and are
  labeled as such in the preview. Mixing v10 reads with v9 flags would
  have been dishonest.
- Top and bottom rows in the preview are reader strip order. Strip index
  is not point number plus one. The app strip-to-point mapping must be
  written and unit tested during real integration.
- No photo tab overlay, crop flow, camera, or on-device reader exists in
  this preview. Photo-tab flag rings through boardProjection remain
  designed, not prototyped against a real photo.
- The patch proposal is uncompiled and untested. Type names follow the
  current `types.ts` read as plain text. Implementation still needs the
  strip reader itself, weights bundling with a parity test, canonical
  rectify geometry, sign decision by measured luminance, threshold
  re-derivation, translations, Maestro flow, and check-all.
- Open product calls for Zachary: one queue versus priority queue plus
  needs-check scan, checked marks clearing on transform, and whether
  decline offers hand-correct immediately or pushes retake first.

## Deliverables in this directory

- `preview-iter11.html`: standalone phone preview harness.
- `PHONE-TEST-iter11.md`: phone test instructions.
- `patch-proposal-iter11.diff`: unapplied code patch proposal.
- `RESULTS-integration-iter11.md`: this file.
