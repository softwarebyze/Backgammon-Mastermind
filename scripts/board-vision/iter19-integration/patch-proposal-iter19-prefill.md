# Patch proposal notes, iteration 19: corner prefill under mandatory review

Status: proposal only, unapplied, uncompiled in repo. Nothing here
was applied to any repo, branch, or PR. This extends the iter16
step-1 corner stage (manual-corner default, warn prefills block Use
these corners until dragged or confirmed, accept prefills still
require confirmation, no route skips corner confirmation or review)
and the iter18 weights-delivery proposal. Mandatory Board/Photo
review retained end to end. No numeric confidence, bar score, or
margin reaches the UI. No em dashes.

## Evidence this rests on

- Expanded94 (development set): manual corners beat auto corners,
  per-point 81.43% versus 78.41% (development set), corrections
  4.57 versus 5.28 (development set), exact tied 11/94
  (development set), decline at tau 100% both (development set).
  Confirmed human corners are worth having.
- Iter18 pristine22 (diagnostic only, already evaluated): auto
  beat manual, per-point 74.4% versus 69.3% (diagnostic),
  corrections 6.18 versus 7.41 (diagnostic), because one
  human-drawn quad (GiYJP2DM2yc, right edge 85 px into the tray)
  was badly wrong. Substituting the suggested refit quad
  (second diagnostic) moves the manual side to 73.5% per-point
  and 6.41 corrections (diagnostic). Human corners are not
  automatically right either.
- Auto failures exist too: an auto quad including the left tray
  and a too-narrow auto quad were recorded in iter18. Detector
  output is a proposal, never an answer.
- Decline is 100% in every cell above. Prefill changes where
  review starts, not whether review happens.

## Spec

1. Corner stage, three routes, unchanged from iter16 in shape:
   - Detector accept: prefill the auto quad as four draggable
     corner handles over the photo, with the inner-field edge
     lines drawn. Use these corners stays enabled only after an
     explicit confirm tap; dragging any handle also counts as
     engagement but confirm is still required.
   - Detector warn: prefill the quad but block Use these corners
     until each corner has been dragged or explicitly confirmed
     one by one. Copy says check each corner, with no numeric
     score shown.
   - Detector decline or unavailable, and landscape, diagonal,
     and end-on routes: manual_default with a neutral inset quad,
     same handles, same confirm requirement.
   No route auto-accepts corners. There is no skip.
2. Handles snap to nothing and constrain to a convex quad inside
   the image; invalid quads (self-intersecting, too small) block
   confirm with plain copy, not a score.
3. The read runs only on confirmed corners. If the user goes back
   and moves a corner after seeing the read, the read is discarded
   and rerun on the new corners; stale counts are never shown
   against new corners.
4. Board/Photo review shows the confirmed quad overlay on the
   photo next to the board, so a corner that swallowed a tray or
   cut off a column is visible while correcting counts. A
   one-tap back-to-corners action returns to stage 1 with the
   quad intact.
5. Flag tiers, bar escalation, decline routing, and the
   always-confirm bar prompt behave exactly as iter16/iter17
   specify, using the flag cuts for the corner mode the confirmed
   quad came from: if the user confirmed the prefill untouched,
   auto cuts (0.50 / 0.81, bar 0.35, development-set derived); if
   the user dragged any corner or started from manual_default,
   manual cuts (0.53 / 0.79, bar 0.38, development-set derived).
   Rationale: the cuts were derived per corner source on
   expanded94 (development set), and a dragged quad is a manual
   quad. This rule is a proposal to verify, not a measured
   result; the difference between cut sets is small and either
   choice keeps decline at 100% on current evidence.
6. Copy never claims the prefill is correct. Suggested stage-1
   copy: "We guessed the board corners. Drag any corner that is
   off, then confirm." Review copy keeps check-every-stack
   framing. No percentages, no confidence numbers, no green
   verified state; the only check mark is checked-by-you.
7. Telemetry, if any is ever added, records route taken and
   whether corners were dragged, never the photo. Out of scope
   for this proposal.

## What this does not do

- Does not raise any accuracy claim. Expected effect is less
  corner-drawing effort and fewer gross corner errors reaching
  the read, of the GiYJ kind, where one bad quad cost about
  30 points of per-point accuracy on that source (diagnostic,
  n=3) and about 1 correction per board across pristine22
  (diagnostic).
- Does not change the model, weights format, flag cuts, decline
  threshold, or tau. Float16 weights are cleared by the iter19
  expanded94 check (development set) in
  RESULTS-integration-iter19.md.
- Does not apply to diagonal or end-on photos beyond the
  manual_default route; detector behavior there remains
  rejected per iter14 to iter17 corner work.

## Verification owed before landing

- Repo compile and typecheck (blocked here, no node_modules).
- On-device corner-drag usability with real photos, including
  tray-in-quad and cut-off-column cases like GiYJ and the iter18
  auto failures.
- Hermes timing for weights load plus decode and per-board
  inference (still owed from iter18).
- A fresh honest check of the full flow on new sources before any
  accuracy language changes; expanded94 (development set) and
  pristine22 (diagnostic) numbers above must not be quoted as
  expected user-photo accuracy.
