# Iteration 22 integration (2026-12-13)

Candidate unchanged: v14 G36e1a10 point head plus bar head F2e2a275
frozen plus bar DP plus bar margin tau 0.55. Mandatory Board/Photo
review retained in everything below, decline and uncertainty flagging
retained, no auto-accept path anywhere. Nothing was pushed, merged,
or applied to the repo; no repo working tree files, checkpoint,
manifest, labels, or other iteration directories were touched, and
~/workspace/bmm was not touched. No cloned repo tooling was run. No
em dashes.

## Verdicts

1. GitHub recheck: no movement on either PR since iter21. PR #397
   head is still 62f8729ac9b24e15b3a6636cbf5b324a61e8ea0f, PR #408
   head is still 1807792bc18c220b8f46a4c341ad1c7f11e894e3, both open
   and draft, both mergeable clean. The iter21 base merge is intact:
   merge commit 5bfbaef985218cf2ec67f57249b4138a108a2777 with parents
   3abf3ce (old loop head) and 62f8729 (PR #397 head), and the PR #408
   head's parent is that merge. Compare 62f8729...1807792 is ahead
   33, behind 0, merge base 62f8729, so the PR #397 head is fully
   contained in the loop head and there are zero base-side commits
   not in the loop. Coordinator push implication: parent the iter22
   commit directly on 1807792, no force push, no rebase, no new base
   merge needed. One movement elsewhere: main has advanced 4 commits
   past the PR #397 reported base SHA ced8b02 (main tip now
   79f9972f70e7502b8ce8cc3daefa79047181f4ee). That does not affect
   the PR #408 push, whose base branch feat/offline-board-import is
   unchanged, but it means PR #397 itself is now behind main; that
   is the parallel reader track's call, isolated from this push.
   Re-verify both heads immediately before pushing anyway, because
   that track is active.
2. Standalone advance: review-stage edge-case spec
   (spec-review-iter22.md) plus prototype extension (review_logic.py
   over the iter21 prefill_logic.py, copied unchanged), validated by
   62 new synthetic checks, 62 pass and 0 fail, with the iter21 suite
   re-run unchanged at 53 pass and 0 fail. Covers bar margin tau and
   decline boundaries, catastrophic gate boundaries, the
   sign-ambiguous Japan case, borne-off totals, and undo/correction
   flow. One finding: exact-boundary gate constructions tip
   catastrophic in floating point, safe direction, and the
   TypeScript port should add a 1e-9 epsilon. Unapplied and
   uncompiled in the repo; no app integration is claimed. Repo
   execution blocked, Hermes timing owed.

## Part 1: GitHub recheck

Method: read-only ghapi GETs via the iter21 dynamic_credentials
pattern, credential slot custom.github2 per LOOP.md. Script:
ghapi_recheck_iter22.py. Raw evidence: ghapi-recheck-iter22.json,
pr397.json, pr408.json, compare-pr397head-to-pr408head.json,
ghapi-output.json. No writes, no merge, no push were performed.

Verified state, 2026-12-13:

- PR #397: open, draft, head feat/offline-board-import at
  62f8729ac9b24e15b3a6636cbf5b324a61e8ea0f (branch tip re-read,
  same SHA), base main, reported base SHA
  ced8b02afc98e30e35ff7a6a338e263ab9341e34, mergeable true,
  mergeable_state clean. Head unchanged since iter21.
- PR #408: open, draft, head feat/board-vision-sim-loop at
  1807792bc18c220b8f46a4c341ad1c7f11e894e3 (branch tip re-read, same
  SHA), base feat/offline-board-import, reported base SHA now
  62f8729ac9b24e15b3a6636cbf5b324a61e8ea0f (the base branch tip,
  updated since iter21 when it still reported the old loop base
  66dff2f), mergeable true, mergeable_state clean. Head unchanged
  since the iter21 checkpoint.
- Ancestry: compare 62f8729...1807792 is status ahead, 33 ahead, 0
  behind, merge base 62f8729 itself. Reverse compare has zero
  base-side commits not in the loop. The PR #408 head commit
  ("feat(board-vision): iter21 midlum family rejected, pristine24,
  prefill spec, base merged") has the single parent
  5bfbaef985218cf2ec67f57249b4138a108a2777, whose parents are
  3abf3ceabe0b208d61fcb6d43bc1d7ba14d2da59 and
  62f8729ac9b24e15b3a6636cbf5b324a61e8ea0f, exactly the iter21 merge
  shape the checkpoint records. The earlier iter15 merge ca546cd
  (parents 5e7644a and 66dff2f) is also still in first-parent
  ancestry.
- Main movement: main tip 79f9972f70e7502b8ce8cc3daefa79047181f4ee
  is 4 ahead, 0 behind the PR #397 reported base SHA ced8b02
  (borne-off drawing #389, stats #333, Android preview CI #401, iOS
  simulator CI #403). None of these touch the loop branch or its
  base branch. Isolation note: whether PR #397 should absorb main
  is the parallel reader track's decision; if it does, the loop
  branch would then be behind a moved base and the iter21 zero
  overlap check would need re-running before any further base
  merge. Until then, the coordinator push is a plain fast-forward
  child of 1807792.

## Part 2: review-stage spec and prototype extension

Spec: spec-review-iter22.md, extending spec-prefill-iter21.md past
the corner stage. Shape:

- Decline gate and tau: decline when min strip chosen_prob over
  strips 0 to 25 is below 0.6 or bar margin is below tau 0.55
  (iter16, confirmed, not re-tuned). Strict boundary semantics:
  exactly 0.6 and exactly 0.55 do not decline, epsilon below does.
  Tau is an acceptance gate only, never displayed, never a flag,
  never a substitute for the decline cut. Malformed inputs (wrong
  strip count, non-finite, out of range) decline. Declined and
  non-declined reads face identical mandatory review.
- Bar: both halves always confirmed. Escalation (qnet below 0.38
  manual, below 0.35 auto, development-set derived) is queue order
  only and can never un-flag the bar; malformed escalation input
  escalates.
- Borne-off totals: 15 per side across points plus bar plus borne
  off; borne-off is derived slack, named explicitly in the confirm
  step, never clamped. Over-count blocks the borne-off confirm and
  completion until fixed. Use stays disabled until totals valid,
  bar confirmed, borne-off confirmed, and on-roll chosen.
- Sign ambiguity (Japan F12tRMaLh6w kind): no guessed
  color-to-side assignment. Completion blocks until the user
  explicitly confirms the assignment; swap mirrors every signed
  count and exchanges bar halves and voids prior confirmations. On
  a determined sign the sign action does not exist, so one tap can
  never invert a determined read.
- Undo and correction: every correction undoable and redoable, new
  correction clears redo, empty undo is a no-op, any count change
  resets borne-off and on-roll confirmations (bar changes also
  reset bar confirmation), out-of-range corrections rejected without
  mutation, counts locked after final confirmation.
- Gate boundary finding: exact-boundary constructions tip
  catastrophic in float (area 0.08 computes as 0.07999999999999992,
  edge ratio 6.0 via hypot lands above 6). Safe direction, decline
  to manual, but the TypeScript port should add a 1e-9 epsilon so
  boundary semantics match the spec text.

Prototype validation (test_review_logic.py, output in
test-output-review.txt): 62 checks pass, 0 fail. Coverage: 12 gate
boundary cases (area just inside and outside 0.08 and 0.98, edge
ratio 5.99 warn versus 6.01 manual, ratio 3.5 warn-reason boundary,
corner exactly on image edge versus epsilon outside, angle 24.5
manual versus 25.5 warn); 12 decline and tau cases including exact
boundaries and malformed inputs; 5 bar escalation cut cases; 6
borne-off totals cases; 11 mandatory-review blocker cases; 7 undo
and redo cases; 6 sign-ambiguity cases; prefill-to-review handoff
for declined and non-declined reads; 4,000-trial random review sweep
with zero completions while a blocker stood and zero invalid totals
at done. Iter21 suite re-run: 53 pass, 0 fail
(test-output-prefill.txt).

Honest limits: logic invariants on synthetic cases only. Nothing
here measures read accuracy, detector quality, drag usability, sign
prompt comprehension, gate threshold fit on real photos, or Hermes
timing. Candidate v14 numbers are untouched by this work.

## Files (all in iter22-integration)

- RESULTS-integration-iter22.md: this file.
- spec-review-iter22.md: review-stage edge-case spec, unapplied.
- review_logic.py: standalone review prototype extension.
- prefill_logic.py and test_prefill_logic.py: iter21 files copied
  unchanged so the extension and its suite run standalone here.
- test_review_logic.py, test-output-review.txt (62 pass),
  test-output-prefill.txt (53 pass).
- ghapi_recheck_iter22.py: read-only ghapi recheck script.
- ghapi-recheck-iter22.json, pr397.json, pr408.json,
  compare-pr397head-to-pr408head.json, ghapi-output.json: raw
  evidence. ghapi-error.txt is empty.
- metrics-integration-iter22.json: heads, ancestry, test counts.

## Exact commands used

```sh
cd ~/workspace/board-vision-sim-loop/iter22-integration
python3 ghapi_recheck_iter22.py > ghapi-output.json 2>ghapi-error.txt
python3 test_prefill_logic.py 2>&1 | tee test-output-prefill.txt
python3 test_review_logic.py 2>&1 | tee test-output-review.txt
```

## Blockers and owed checks

- Repo execution blocked: prefill and review port to TypeScript,
  compile, and typecheck all owed. Nothing here was compiled in the
  repo and no integration is claimed.
- Hermes and device timing owed since iter18; Metro asset config
  for the float16 .bin unverified since iter18.
- Coordinator push: parent on 1807792, re-verify both PR heads
  immediately before pushing; if the parallel reader track moves
  feat/offline-board-import (for example absorbing the 4 new main
  commits), re-run the zero-overlap check before any base merge.
- Sign-ambiguous prompt copy and undo affordances need on-device
  checking with real photos before landing.
- Candidate accuracy unchanged and far from the target bar; this
  iteration improves branch hygiene confirmation and review logic
  coverage, not read quality claims.
