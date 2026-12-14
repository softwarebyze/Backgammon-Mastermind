# Manual-corners prefill spec, iteration 21 (implementable, unapplied)

Status: proposal plus standalone prototype only. Nothing here was
applied to, compiled in, or run from the repo. Repo execution remains
blocked (execution-risk flag on cloned repo tooling, no node_modules),
Hermes and device timing remain owed, and no app integration is
claimed. Candidate v14 is unchanged, mandatory Board/Photo review is
retained end to end, decline is 100% and confident-wrong is 0 on all
measured cells, and the target bar remains far from met. This spec
refines patch-proposal-iter19-prefill.md into a concrete state
machine with a catastrophic-geometry gate. No em dashes. No numeric
confidence, score, or margin reaches the UI at any point.

Prototype: prefill_logic.py in this directory is the pure-logic
reference implementation of sections 2 to 5 (no repo imports, no
UI). test_prefill_logic.py validates it standalone: 53 checks pass,
0 fail, including a 4,000-trial random event sweep and a 4,000-quad
gate fuzz. Porting it to TypeScript is a mechanical translation once
repo execution unblocks; the invariants below are the contract the
port must keep, and the test cases port with it.

## 1. Product shape in one paragraph

The detector, when it runs at all, only prefills the positions of
four manual corner handles over the photo. It never accepts corners,
never runs the read, and never skips review. The user always
confirms corners explicitly, the read runs only on confirmed
corners, and Board/Photo review is always mandatory afterward,
whether the read declined or not. Prefill value is saved effort and
catching gross corner errors (iter19 evidence: manual corners beat
auto by 3.0 points per-point on expanded94, development set; one bad
human quad cost about 30 points on one diagnostic source, n=3).
Prefill makes no accuracy claim.

## 2. Routes into the corner stage

Exactly three routes, decided before the corner stage renders:

1. accept_prefill: detector quad passes the catastrophic gate
   clean (section 3). Handles start at the detector quad. The
   confirm button ("Use these corners") is enabled, but only an
   explicit tap confirms. Dragging is allowed and does not confirm.
2. warn_prefill: detector quad is borderline per the gate. Handles
   start at the detector quad, but confirm stays blocked until
   every one of the four corners has been either dragged or
   explicitly confirmed one by one (tap the handle, or a per-corner
   check affordance). Copy: "Check each corner. Drag any corner
   that is off." No score shown.
3. manual_default: detector declined, detector unavailable, gate
   catastrophic failure, or a forced-manual photo route (landscape,
   diagonal, end-on, where detector behavior is rejected per
   iter14 to iter17). Handles start at a neutral inset quad
   (8% inset in the prototype). Same handles, same confirm
   requirement. The detector quad, if one existed, is discarded,
   never shown.

There is no fourth route and no skip. In particular there is no
route from photo selection to a read, and none from a read to an
accepted position, without the two explicit user confirmations in
section 4.

## 3. Catastrophic gate (detector quad, normalized coordinates)

Runs on the detector quad before prefill. Corner order contract:
top-left, top-right, bottom-right, bottom-left, normalized to
[0, 1] image coordinates. Geometry alone cannot detect a rotated
corner identity (8 of 24 orderings of a good quad are geometrically
valid: 4 rotations times 2 windings, verified in the prototype
tests), so corner identity is the detector's contract and mandatory
user confirmation is the backstop. The gate classifies:

Catastrophic, decline to manual_default, quad never prefilled:
- unparseable, wrong corner count, NaN or infinite coordinate
- any corner outside the image
- duplicate corners
- non-convex or self-intersecting (bowtie, concave spike)
- area below 0.08 or above 0.98 of the frame
- shortest edge below 0.05, or longest-to-shortest edge ratio
  above 6.0
- smallest interior angle below 25 degrees

Warn, prefill with per-corner engagement required:
- area below 0.15, or above 0.92 (possible tray swallow, the GiYJ
  failure kind)
- edge ratio above 3.5
- smallest interior angle below 45 degrees
- mean horizontal to mean vertical edge aspect outside 1/2.2 to 2.2

Otherwise accept_prefill. All thresholds are proposal values, not
measured product constants. They are deliberately conservative
(decline and warn are cheap because manual corners plus review are
the product shape anyway) and they need validation on device with
real photos, including tray-in-quad and cut-off-column cases,
before landing. Gate reasons are internal diagnostics only; the UI
gets the route and plain copy, never a number.

User-edited quads use the same catastrophic floor differently:
confirm is blocked while the quad is invalid, with plain copy ("The
corners need to form a four-sided board outline inside the photo"),
and the user's quad is never silently replaced or snapped. Handles
snap to nothing.

## 4. State machine (the safety contract)

Stages: corners, review, done. Transitions, exhaustively:

- corners to review: only confirm_corners(), an explicit user tap,
  allowed only when the quad is confirmable (section 3 floor) and,
  on the warn route, all four corners are engaged. This runs the
  read on the confirmed quad. Decline state does not change
  routing: declined and non-declined reads both land in review.
- review to done: only confirm_review(), an explicit user action
  in Board/Photo review. No read is accepted without it. This is
  where decline-100% and confident-wrong-0 safety is preserved:
  the model proposes, the user disposes, always.
- review to corners: back-to-corners action, quad intact, read
  discarded.
- Dragging any corner while in review: read discarded, stage
  returns to corners. Stale counts are never shown against new
  corners; re-confirming reruns the read on the new quad.
- No other transitions exist. In particular: no timer, no
  detector-confidence shortcut, no "looks good" auto-advance, no
  remembering a previous photo's confirmation for a new photo.

The prototype enforces this by construction (confirm_corners and
confirm_review are the only stage-advancing methods) and the random
event sweep checks that review is unreachable without a corner
confirmation and done is unreachable without both confirmations,
over 4,000 random event sequences mixing drags, per-corner
confirms, confirms, backs, and review confirms on all routes.

## 5. Review stage and flag-cut provenance

- Board/Photo review shows the confirmed quad overlay on the photo
  next to the board, so a corner that swallowed a tray or cut off
  a column is visible while correcting counts. One-tap
  back-to-corners returns with the quad intact.
- Flag tiers, bar escalation, decline routing, and the
  always-confirm bar prompt behave as iter16/iter17 specify. Cut
  provenance follows iter19: untouched accept_prefill uses auto
  cuts (priority 0.50, needs-check 0.81, bar 0.35, development-set
  derived); any drag, the warn route, or manual_default uses
  manual cuts (0.53, 0.79, 0.38, development-set derived). This
  remains a proposal to verify, not a measured result; either
  choice keeps decline at 100% on current evidence.
- Copy never claims the prefill is correct. Corner stage:
  "We guessed the board corners. Drag any corner that is off,
  then confirm." Warn route adds the check-each-corner line.
  Review keeps check-every-stack framing. No percentages, no
  confidence numbers, no green verified state; the only check
  mark is checked-by-you.

## 6. What this does not do

- Does not raise any accuracy claim, change the model, weights
  format (float16 cleared iter19, development set), flag cuts,
  decline threshold, or tau.
- Does not apply detector prefill to diagonal or end-on photos
  beyond manual_default.
- Does not add telemetry. If telemetry is ever added, route taken
  and dragged-or-not only, never the photo. Out of scope here.

## 7. Landing checklist (all owed, none done here)

1. Port prefill_logic.py and its 53 checks to TypeScript in the
   repo; repo compile and typecheck (blocked here).
2. On-device corner-drag usability with real photos, including
   tray-in-quad (GiYJ kind) and cut-off-column cases, and gate
   threshold sanity on the lowest-end target.
3. Hermes timing for weights load plus decode and per-board
   inference (owed since iter18), plus Metro asset config for the
   float16 .bin (unverified since iter18).
4. Fresh honest check of the full flow on new sources before any
   accuracy language changes. Expanded94 (development set) and
   pristine22 (diagnostic) numbers must not be quoted as expected
   user-photo accuracy.
