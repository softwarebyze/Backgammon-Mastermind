# Product flow spec: manual corners by default, iter12

No em dashes. Mandatory Board/Photo review retained in every
route. This spec is for the integration worker and coordinator.
It changes no code, labels, checkpoint, or manifest.

## Evidence this spec encodes

- Enlarged handheld corner set n=34: reranker catastrophic
  (mean corner error over 100 px) on 23/34. Landscape 19/24
  catastrophic, diagonal 8/8, side-on 3/7, portrait 4/10
  (iter11 RESULTS).
- Frozen iter10 catastrophic gate declined 20/20 new frames
  and 23/23 catastrophic picks in n=34, with 0 warn and
  0 accept on new frames. It also declined the 3 good picks
  under 50 px. The gate is a routing signal to manual
  corners, never an acceptance signal.
- Quad refinement and the rect versus quad gate (threshold
  0.009) are rejected with held-out evidence. Do not ship
  either, and do not re-tune the gate margin on real frames:
  real margin median was about 5 to 6 px against a warn
  threshold of 15, and lowering it on these frames would be
  tuning on the validation set.
- Failure shape on real frames: diagonal and landscape
  end-on picks had median area about 3.0x and 3.6x the true
  field area, with median center offset 227 px and 176 px.
  The detector expands to the scene on those geometries; it
  does not miss by a small margin. Side-on and portrait
  median area ratio was about 0.95. This is why declined
  picks must not initialize the manual quad.
- Tilted downstream (n=7, frozen v10 plus bar DP): manual
  corners 76.2% per-point, reranker 63.7%, quad 64.3%.
  Held-out new tilted (n=2): manual 66.7%, reranker 52.1%.
  Exact was 1/7 at best and decline was 7/7, so even manual
  corners do not make tilted reads trustworthy yet. The flow
  below is about getting a correctable starting point, not
  about promising an exact read.
- Base branch feat/offline-board-import moved to b22a81f,
  "fix: align angled board photos using checker rims and
  hinge edges" (PR #397 side). Note it, do not assume it
  solves handheld corners. Treat that alignment as another
  initialization candidate behind the same routing and
  review, and evaluate it on the held-out split by source
  before any default changes. It was not evaluated in iter12.

## Routing decision (normative)

Inputs at capture or import time: image size and orientation,
EXIF orientation applied, reranker pick plus gate features if
the detector ran, and user-selected source (camera, library).

Route in this order. First matching row wins.

| # | Condition | Route | Corner initialization |
|---|---|---|---|
| 1 | Image is landscape (width over height after EXIF) | manual_default | Neutral inset quad, see below. Detector pick is not shown. |
| 2 | Board long axis is diagonal or end-on, when known from user choice or a future validated classifier | manual_default | Neutral inset quad rotated to the chosen orientation. |
| 3 | Gate tier is decline | manual_default | Neutral inset quad. |
| 4 | Gate tier is warn | manual_prefilled_flagged | Reranker plus side-snap pick, banner shown, user must move or confirm each corner. |
| 5 | Gate tier is accept | manual_prefilled | Reranker plus side-snap pick, user confirms or drags. |
| 6 | Detector unavailable, error, or timeout | manual_default | Neutral inset quad. Never block import on the detector. |

Rules:

- Landscape, end-on, and diagonal are manual by default even
  if the gate would accept. On current evidence the gate
  never accepted a new landscape frame, and diagonal was
  8/8 catastrophic, so an accept there is unvalidated.
- Portrait is the only route where a detector pick may
  prefill corners, and only at warn or accept tier. Portrait
  catastrophic was still 4/10, so prefill is initialization
  for review, never a silent pass.
- No route skips corner confirmation. No route skips
  Board/Photo review of the read position.
- The user can always choose "Place corners myself" and
  "Retake photo" from every screen. Manual placement is a
  first-class path, not an error state. Copy must not frame
  it as a failure.
- Do not show numeric confidence, predicted error, or margin
  to the user. Gate reasons are for telemetry only.

Orientation choice: before corner placement, ask one tap
question only when orientation is ambiguous for the warp:
"Which edge is closest to you?" with four edge choices, or
equivalently let the user rotate the quad with a Rotate
button that cycles corner assignment by 90 degrees. Default
from image orientation: portrait defaults to near short edge
at bottom, landscape defaults to near long edge at bottom.
The chosen near edge sets canonical corner order for the
warp (TL, TR, BR, BL in board space). Getting this wrong
mirrors the position, so the review screen must show the
warped board next to the photo and a one-tap "Flip board"
that rotates assignment 180 degrees and re-reads.

Retrospective check of this table on the n=34 enlarged set
(iter11 per-frame records, reranker method): 24/34 route
manual_default by landscape or diagonal, 9/34 manual_default
by gate decline on portrait, 1/34 manual_prefilled_flagged
(portrait warn, corner error 34.4 px), 0/34 manual_prefilled.
No catastrophic pick would have been prefilled. The cost is
real: 6 picks under 50 px route to neutral-quad manual
placement. That cost is accepted until a detector earns
prefill on held-out sources, because the alternative on
current evidence prefills catastrophic outlines on most
landscape and diagonal photos. Guided capture is how the
product earns better routes over time, by moving users to
portrait, board-filling photos, not by loosening the gate.

## Guided capture prompts

Show these before capture and as retake hints. They are
guidance, not gates: the user may capture anyway, and import
from library skips capture prompts entirely.

Pre-capture overlay and copy:

- Frame guide: a board outline inset 6% from the short edges
  of the screen, long axis aligned with the phone long axis.
  Copy: "Hold the phone upright, above the near end of the
  board. Fill the outline with the playing field, not the
  case trays."
- "All four field corners inside the frame. Trays and the
  case rim can stay outside the outline."
- "Move hands, dice cups, and the clock off the field."
- "Avoid glare on the checkers. Tilt the phone slightly if
  a bright spot covers a point."
- "Steady for a second. A blurry photo is the hardest to
  read."

Live hints, only if the platform can compute them cheaply,
each dismissible and never blocking capture. Thresholds
below are starting values for usability testing, not
validated accuracy thresholds. Log hint shown versus route
and corner outcome so they can be calibrated later on dev
sources, not on held-out sources.

- Board too small: detector candidate width under 45% of
  frame width, or no candidate at all. Hint: "Move closer
  so the board fills the outline."
- Board cropped: candidate touches a frame edge. Hint:
  "Step back. A corner is outside the frame."
- Diagonal: candidate long axis over 15 degrees from screen
  long axis, if axis estimation exists. Hint: "Turn the
  phone so the board runs top to bottom." If the user
  captures diagonal anyway, route is manual_default.
- Blur: Laplacian variance below a device-calibrated floor.
  Hint: "Hold steady, or tap to focus on the board."
- Glare: saturated pixel fraction over 3% inside the
  candidate. Hint: "Glare on the board. Change angle
  slightly."

Retake hint after a decline route, shown once on the manual
corner screen, not as a modal: "Corners are yours to place
on this photo. A straighter, closer photo may place them
for you next time." Buttons: "Place corners" (primary),
"Retake" (secondary). Never loop the user: after one retake
that still declines, go straight to manual placement without
the hint.

## Manual corner screen

Layout: photo full-bleed with letterboxing, quad overlay,
four draggable corner handles, warped preview thumbnail that
updates on drag end (or throttled during drag), primary
button "Use these corners", secondary "Reset", "Rotate",
"Retake" or "Choose another photo".

Initialization:

- manual_default neutral quad: inset 10% of width and 12%
  of height from each edge, axis aligned, in canonical order
  for the chosen near edge. Do not initialize from a declined
  detector pick: a catastrophic pick anchors the user on the
  wrong board outline, which is worse than a neutral quad.
  This is a deliberate product decision; if integration
  wants to A/B declined-pick initialization, it needs its
  own user test, not a silent change.
- manual_prefilled: reranker plus side-snap pick (existing
  portrait initialization). Warn tier adds banner: "Check
  each corner. This outline is a rough guess."

Interaction requirements:

- Handles at least 44 pt touch targets, drawn offset from
  the fingertip with a magnifier loupe showing the corner
  area at 2x while dragging. The corner point itself must
  stay visible, not hidden under the finger.
- Dragging one corner moves only that corner. No rectangle
  constraint, no quad refinement snap, no edge snapping:
  perspective quads are the point of manual placement, and
  automatic refinement is rejected on current evidence.
- Live validity, checked on every move: quad is convex, no
  self-intersection, each edge at least 8% of the shorter
  image dimension, quad area between 12% and 98% of image
  area, opposite edge length ratio under 3.0. Invalid state
  tints the quad and disables "Use these corners" with a
  specific message, for example "Corners cross. Drag the
  highlighted corner back." Validity is geometry sanity
  only; it must not reject legitimate strong perspective.
  The manual rectangle approximation of true tilted quads
  erred 27.7 px mean, so nonrectangularity is expected and
  is never a validity failure.
- Corner labels in board space (near-left, near-right,
  far-right, far-left relative to the chosen near edge) so
  the user can sanity check orientation. Copy on screen:
  "Drag each handle to a corner of the playing field. Put
  handles inside the case rim, where the points start, not
  on the trays."
- Field versus case: the single most likely manual error is
  placing handles on the outer case or tray outline instead
  of the field. The warped preview mitigates this: if trays
  are inside the quad, the preview shows tray slots at the
  ends. Add preview caption: "Preview should show only the
  24 points and the bar. If you see trays, pull the end
  handles inward."
- Undo: one-step undo of the last drag, plus Reset to the
  initialization quad. No other history needed.
- Accessibility: handles reachable and adjustable with
  VoiceOver increment and decrement actions in 2 px steps
  (image px at display scale), each handle named by its
  board-space label.

After "Use these corners": warp, run the reader, go to
Board/Photo review. Review shows photo with final quad,
warped board, read position, flagged points, and per-point
correction. Mandatory review copy: "Check every point
against the photo. Fix anything that looks wrong before
saving." Decline state from the reader (min chosen prob
under 0.6 in current terms) shows as "This read needs your
check" with flagged points, never as an error and never
with a numeric confidence.

## Integration interface

Types the integration worker can implement directly. Names
are suggestions; semantics are the spec.

```ts
type CornerRoute =
  | "manual_default"
  | "manual_prefilled_flagged"
  | "manual_prefilled";

type GateTier = "accept" | "warn" | "decline" | "unavailable";

interface CornerRoutingInput {
  imageWidth: number;        // after EXIF orientation
  imageHeight: number;
  source: "camera" | "library";
  gateTier: GateTier;        // frozen iter10 gate, or unavailable
  detectorQuad?: Quad;       // canonical TL TR BR BL, image px
  userNearEdge?: "bottom" | "top" | "left" | "right";
}

interface CornerRoutingDecision {
  route: CornerRoute;
  initialQuad: Quad;         // neutral inset or detector pick
  showRoughGuessBanner: boolean;
  showRetakeHint: boolean;   // once, decline route only
  telemetry: {
    routeReason:
      | "landscape" | "diagonal_or_endon" | "gate_decline"
      | "gate_warn" | "gate_accept" | "detector_unavailable"
      | "user_chose_manual";
    gateTier: GateTier;
    gateReasons: string[];   // telemetry only, never displayed
  };
}

interface CornerPlacementResult {
  quad: Quad;                // canonical order, image px
  route: CornerRoute;
  userMovedCorners: boolean[];  // per corner, drag distance over 4 px
  dragDistancePx: number[];     // per corner, init to final
  nearEdge: "bottom" | "top" | "left" | "right";
  timeOnScreenMs: number;
}
```

Routing function is pure and unit-testable from the table
above. The detector and gate run off the critical path: if
they have not finished within 1.5 s of capture, route
manual_default with gateTier unavailable rather than making
the user wait. On library import of a landscape image, skip
the detector entirely and route manual_default immediately;
that saves latency and matches the evidence.

Telemetry to log (no image content): route, routeReason,
gateTier, gateReasons, image aspect, source, per-corner drag
distance, time on corner screen, retake count, review
corrections count, reader decline flag. Drag distance on
prefilled routes is the field measure of detector quality;
a rising median drag distance on portrait warn or accept
routes is the signal to demote prefill. Do not log photos
or quads tied to identity without a separate consent flow.

## Acceptance tests for integration

1. Landscape library import: manual_default, neutral quad,
   detector not run, no rough-guess banner.
2. Portrait capture, gate decline: manual_default, neutral
   quad (not the declined pick), retake hint shown once.
3. Portrait capture, gate warn: prefilled quad, banner
   shown, "Use these corners" enabled only after the user
   drags or explicitly confirms each corner.
4. Portrait capture, gate accept: prefilled quad, no
   banner, confirmation still required.
5. Detector throws or times out: manual_default, import
   still completes.
6. Dragging a corner across the opposite edge: invalid
   state, specific message, primary button disabled, undo
   restores validity.
7. Strong perspective quad (far edge 55% of near edge):
   valid, warp runs, review reachable.
8. Rotate cycles near edge, quad corner assignment rotates,
   warped preview updates, read re-runs on confirm.
9. No screen in the flow displays a numeric confidence,
   predicted error, or margin.
10. Every route ends in Board/Photo review before save.
    There is no save path that skips review.

## What not to build

- No quad refinement, rect versus quad selection, or margin
  threshold change. All rejected or unvalidated; see
  evidence above. New evidence means a detector idea
  selected on dev sources or simulation and validated once
  on held-out sources split by source.
- No auto-accept of corners on any route, including a
  future b22a81f alignment candidate, until held-out
  catastrophic rate and downstream per-point support it.
- No silent mirroring fix: orientation flips are user
  visible actions on the review screen.
- No capture blocking on hints. Guidance only.

## Open questions for coordinator

- Does b22a81f alignment run on device in the PR #397 flow,
  and can it emit gate-style features, or is it a warp-time
  adjustment only? That decides whether it can ever prefill.
- Portrait prefill drag-distance telemetry needs a demotion
  threshold agreed before launch, suggested: median drag
  over 60 px at 1280 px image width on accept route over
  200 sessions demotes accept to warn behavior.
- Guided capture hints need device calibration for blur and
  glare floors; treat as usability work, not accuracy work.
