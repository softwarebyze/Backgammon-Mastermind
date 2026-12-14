# Iteration 21 integration (2026-12-13)

Candidate unchanged: v14 G36e1a10 point head plus bar head F2e2a275
frozen plus bar DP plus bar margin tau 0.55. Mandatory Board/Photo
review retained in everything below. Decline 100% and
confident-wrong 0 on all measured cells; target bar far from met
(all221 auto exact 21/221, per-point 76.6%, corrections 5.79 from
the iteration 20 checkpoint). Nothing was pushed, merged, or applied
to the repo; no repo working tree files, checkpoint, manifest,
labels, or other iteration directories were touched. No cloned repo
tooling was run. No em dashes.

## Verdicts

1. Part A, manual-corners prefill: iter19 proposal refined into a
   concrete spec (spec-prefill-iter21.md) plus a standalone
   pure-logic prototype (prefill_logic.py) validated by 53
   synthetic checks, 53 pass and 0 fail, including a 4,000-trial
   random event sweep proving review is unreachable without an
   explicit corner confirmation and done is unreachable without
   both confirmations, and a 4,000-quad gate fuzz. Auto corners
   only prefill handle positions; catastrophic detector quads
   decline to a neutral manual default and are never prefilled;
   borderline quads warn and block confirm until every corner is
   dragged or confirmed one by one; there is no auto-accept path.
   Unapplied and uncompiled in the repo; no app integration is
   claimed. Repo execution blocked, Hermes and device timing owed.
2. Part B, PR #397 base merge assessment: recommend merging
   feat/offline-board-import into feat/board-vision-sim-loop only,
   coordinator executes, never into the base, never merge PR #408.
   Verified via ghapi reads (custom.github2) on 2026-12-13: PR #397
   head 62f8729ac9b24e15b3a6636cbf5b324a61e8ea0f is a direct
   descendant of loop base 66dff2f8c8c035234d704252d919cbfc4b130d0e
   (7 ahead, 0 behind, merge base is the loop base itself); PR #408
   head is unchanged at 3abf3ceabe0b208d61fcb6d43bc1d7ba14d2da59,
   open and draft, mergeable clean against its reported base. The
   base delta is 23 files; the loop delta is 561 added files plus
   2 modified (.gitignore, scripts/board-vision/README.md) and 0
   deleted, tree level, neither tree truncated. File overlap
   between the two deltas is zero, so conflict risk is minimal.
   I did not perform the merge or any push.

## Part A: prefill spec and prototype

Spec: spec-prefill-iter21.md. Shape, refining iter19:

- Three routes only: accept_prefill (gate-clean detector quad
  prefills handles, explicit confirm tap still required),
  warn_prefill (borderline quad prefills, confirm blocked until
  all four corners dragged or confirmed one by one),
  manual_default (detector decline or unavailable, catastrophic
  gate failure, or forced-manual landscape, diagonal, and end-on
  routes; neutral 8% inset quad, detector quad discarded).
- Catastrophic gate on normalized coordinates. Decline to
  manual_default, never prefill: unparseable or non-finite quad,
  corner outside image, duplicate corners, non-convex or
  self-intersecting, area below 0.08 or above 0.98, shortest edge
  below 0.05, edge ratio above 6.0, smallest interior angle below
  25 degrees. Warn: area below 0.15 or above 0.92 (possible tray
  swallow, the GiYJ kind), edge ratio above 3.5, angle below 45
  degrees, aspect outside 1/2.2 to 2.2. Thresholds are proposal
  values needing on-device validation, not measured constants.
  Gate reasons are internal only; the UI gets route plus plain
  copy, never a number.
- State machine corners to review to done, exhaustive transitions:
  confirm_corners() is the only way into review (blocked while the
  quad is invalid or, on warn, while any corner is unengaged);
  confirm_review() is the only way to done; declined and
  non-declined reads both land in mandatory review, preserving
  decline and confident-wrong safety; dragging a corner in review
  discards the read and returns to corners, so stale counts never
  show against new corners; back-to-corners keeps the quad and
  discards the read. No timer, no confidence shortcut, no
  cross-photo confirmation reuse.
- Flag-cut provenance per iter19: untouched accept_prefill uses
  auto cuts (0.50 / 0.81, bar 0.35, development-set derived); any
  drag, warn, or manual_default uses manual cuts (0.53 / 0.79,
  bar 0.38, development-set derived). Proposal to verify, not a
  measured result.
- Corner identity caveat found by the tests: geometry cannot
  detect rotated corner order (8 of 24 orderings of a good quad
  are geometrically valid, 4 rotations times 2 windings; the other
  16 decline). Corner order (top-left, top-right, bottom-right,
  bottom-left) is the detector contract; mandatory user
  confirmation is the backstop.

Prototype validation (test_prefill_logic.py, output in
test-output.txt): 53 checks pass, 0 fail. Coverage: 18 gate
classification cases (good square and trapezoid, reversed winding,
tiny, whole-frame, bowtie, concave, duplicate, outside-image, NaN,
infinite, missing, three-point, sliver, tray-swallow warn, small
warn, sharp-angle warn); catastrophic and forced-manual routes
never carry the detector quad; warn blocks at 3 of 4 corners
engaged and unblocks at 4 of 4; invalid user quad blocks confirm
and is never silently replaced; drag after read discards the read;
flag-cut provenance for all routes; 4,000-trial random event sweep
with zero auto-accept violations; 4,000-quad gate fuzz with zero
invalid routes, zero catastrophic prefills, zero warn sessions
confirmable at start; permutation check 8 geometric and 16 decline.

Honest limits: this validates logic invariants on synthetic corner
cases only. It says nothing about detector quality, drag usability,
gate threshold fit on real photos, Hermes timing, or read accuracy.
All of those remain owed before landing (spec section 7).

## Part B: PR #397 base merge assessment

Method: read-only ghapi GETs via the dynamic_credentials pattern
from ~/workspace/push-via-api.py with credential slot
custom.github2 (the slot LOOP.md and the iter15 results name; the
iter15 raw evidence files were the model for this check). Script:
ghapi_base_assessment.py. Raw evidence: base-assessment.json,
pr397.json, pr408.json, compare-loopbase-to-pr397head.json,
compare-pr397head-to-loophead.json, ghapi-output.json. No writes,
no merge, no push were performed.

Verified state, 2026-12-13:

- PR #397: open, draft, head feat/offline-board-import at
  62f8729ac9b24e15b3a6636cbf5b324a61e8ea0f (branch tip re-read
  separately, same SHA), base main at
  ced8b02afc98e30e35ff7a6a338e263ab9341e34. Head matches the
  iteration 20 checkpoint note (62f8729); the base has not moved
  again since iter20 recorded it, as of this read.
- PR #408: open, draft, head feat/board-vision-sim-loop at
  3abf3ceabe0b208d61fcb6d43bc1d7ba14d2da59 (matches expected,
  branch tip re-read, same SHA), base feat/offline-board-import,
  reported base SHA 66dff2f8c8c035234d704252d919cbfc4b130d0e (the
  loop base; the base branch tip has since moved to 62f8729),
  mergeable true, mergeable_state clean.
- Ancestry: compare 66dff2f...62f8729 is status ahead, 7 ahead,
  0 behind, merge base 66dff2f8c8c035234d704252d919cbfc4b130d0e.
  So the current PR #397 head is a direct descendant of the loop
  base; no rebase or history rewrite on the base side.
- The 7 base commits since the loop base: 06920da (recover rail
  and bar checkers in tournament screenshots), a575836 (photo
  review swipes inside Android modal test), 640a77a (align tilted
  replay boards, glare), cc006e1 (reject overlapping replay
  detections), be644e0 (recheck skewed replay rails after JPEG),
  f1526c9 (board-first photo review refactor), 62f8729 (offline
  hint results on small screens). This is the parallel reader and
  review track; it touches locate-board, point-read, recognize,
  rim-grid, a new rail-check.ts, and the photo review UI.
- Base delta files: 23 (20 modified, 3 added:
  .maestro/utils/photo-scroll.yaml, src/lib/board-vision/
  point-read.test.ts, src/lib/board-vision/rail-check.ts). Full list in
  base-assessment.json. Only one is under scripts/board-vision/:
  scripts/board-vision/broadcasts.md (modified, +8 lines).
- Loop delta since the same base, tree level (compare API file
  list caps at 300, so trees are authoritative, as in iter15):
  loop head tree 2,509 blobs, loop base tree 1,948 blobs, PR #397
  head tree 1,951 blobs, none truncated. Loop added 561 files,
  modified exactly 2 (.gitignore, scripts/board-vision/README.md),
  deleted 0. Loop head is 31 commits ahead of the loop base.
- Overlap: zero. No file changed on the base side since 66dff2f
  was added or modified on the loop side, and broadcasts.md is
  untouched by the loop delta. A merge of 62f8729 into
  feat/board-vision-sim-loop should therefore be a clean union:
  base tree at 62f8729 plus the 561 loop additions plus the 2 loop
  modifications, same shape as the iter15 merge of b22a81f.
- Divergence framing: compare 62f8729...3abf3ce is diverged,
  31 ahead and 7 behind from the loop side, merge base 66dff2f.
  That behind-7 is exactly what this merge removes.

Recommendation: coordinator merges feat/offline-board-import at
62f8729ac9b24e15b3a6636cbf5b324a61e8ea0f into
feat/board-vision-sim-loop only, via ghapi, preserving loop SHAs,
no force push, draft PR #408 stays draft, nothing merges into the
base branch and PR #408 itself never merges. Rationale: descendant
ancestry plus zero file overlap makes conflict risk minimal, and
staying 7 commits behind an actively moving reader track only
grows the eventual delta (the iter14 to iter15 precedent). Two
cautions: re-verify both head SHAs immediately before merging
because the base track is active and may move again, and after
merging, re-run the iter15 style tree-identity check (merged tree
equals 62f8729 tree plus loop additions and the 2 modifications,
shared-path blob differences zero outside those). Note for
coordination, not a blocker: the base delta changes reader and
review behavior (rail-check, point-read, photo review), so any
future loop numbers quoted against base behavior should name which
base SHA they were measured against; candidate v14 standalone
numbers are unaffected.

## Files (all in iter21-integration)

- RESULTS-integration-iter21.md: this file.
- spec-prefill-iter21.md: implementable prefill spec, unapplied.
- prefill_logic.py: standalone pure-logic prototype.
- test_prefill_logic.py and test-output.txt: 53 checks, 53 pass.
- ghapi_base_assessment.py: read-only ghapi assessment script.
- base-assessment.json, pr397.json, pr408.json,
  compare-loopbase-to-pr397head.json,
  compare-pr397head-to-loophead.json, ghapi-output.json: raw
  evidence. ghapi-error.txt is empty.
- metrics-integration-iter21.json: both parts, SHAs, verdicts.

## Exact commands used

```sh
cd ~/workspace/board-vision-sim-loop/iter21-integration
python3 test_prefill_logic.py 2>&1 | tee test-output.txt
python3 ghapi_base_assessment.py > ghapi-output.json 2>ghapi-error.txt
```

## Blockers and owed checks

- Repo execution blocked (execution-risk flag on cloned repo
  tooling, no node_modules): prefill port, compile, and typecheck
  all owed. Nothing here was compiled in the repo.
- Hermes and device timing owed since iter18; Metro asset config
  for the float16 .bin unverified since iter18.
- Gate thresholds and flag-cut provenance are proposals needing
  on-device and honest-set validation; expanded94 is a
  development set and pristine22 numbers are diagnostic, neither
  is expected user-photo accuracy.
- Base merge decision and execution belong to the coordinator;
  re-verify head SHAs at merge time, base track is active.
- Candidate accuracy unchanged and far from the target bar;
  prefill and the base merge improve the review starting point and
  branch hygiene, not read quality claims.
