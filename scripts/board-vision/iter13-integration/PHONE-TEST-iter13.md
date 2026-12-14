# Phone test instructions, iteration 13

Open `preview-iter13.html` from this directory on your phone. One
self-contained file: no network, no login, no photo embedded, nothing
uploaded. It should fit the screen width with no sideways scroll.

This tests the capture routing and review flow only. It does not test
reader accuracy, and the target bar is not met: exact 17/196 on
all196 auto and 16/196 manual corners, per-point 76.3% auto and
78.6% manual, about 5.9 and 5.3 corrections per board, decline 100%,
confident-wrong 0, no safe acceptance. Mandatory Board/Photo review
stays in every path. Nothing here is integrated into the app.

## What changed since iteration 11

- Step 1 is new: manual corners by default for handheld photos, with
  draggable corner handles on a synthetic board diagram.
- Example reads are now candidate reads (v10 point head plus bar
  F2e2a275 plus bar DP) with manual corners, so flags and reads match.
  Flag cuts re-derived for this candidate: manual priority 0.48,
  needs-check 0.77; auto 0.48 / 0.79. Development-set derived, labeled
  in the preview.
- Bar uncertainty escalation is new: on reads where the internal bar
  score is low, both bar halves jump to the priority queue with a
  plain-language note. No number is shown. Both bar halves always
  need confirmation either way; nonzero bar recall is only 17/46 auto
  and 15/46 manual, so an empty bar read is not trusted.

## Step 1: corner routing to judge

1. The page starts on Landscape handheld. Confirm the route says
   manual corners by default, the outline is a neutral inset, and no
   detector outline is shown. Landscape and diagonal are manual even
   if a detector would accept, because handheld detection was
   catastrophic on 23 of 34 enlarged corner frames, diagonal 8 of 8.
2. Drag each numbered handle. Handles should be easy to grab, the
   outline should follow, and dragging a corner across the opposite
   edge should tint the outline, show a specific message, and disable
   Use these corners. Undo and Reset should recover.
3. Tap Portrait, gate declines. The outline must reset to the neutral
   inset, not a rough detector guess, with the retake hint shown once
   as guidance, not a modal.
4. Tap Portrait, gate warns. A rough outline is prefilled with a
   banner, and Use these corners stays disabled until you drag or
   confirm each of the four corners. Confirm selected corner counts.
5. Tap Portrait, gate accepts, and Detector unavailable. Prefill still
   needs your confirmation; unavailable goes manual and never blocks.
6. Rotate board should rotate the assignment and explain that getting
   orientation wrong mirrors the position. Judge whether the copy
   makes the near edge clear.
7. Tap Use these corners. It should land you in Step 2 review and say
   plainly that nothing was read or imported in the mock.

Known mock limits: no magnifier loupe while dragging, no warped
preview thumbnail, no VoiceOver adjustable handles. Those are in the
integration spec; judge the routing and burden here, and say if the
loupe feels essential before any real build.

## Step 2: review flow to judge

8. Read the red target-bar box and metrics table. Development-set and
   check-only cells are labeled differently, manual and auto rows are
   separate, and decline 100% is stated plainly.
9. The page starts on the typical example, 5 corrections, 20 of 26
   stacks flagged. Confirm the decline banner offers Place corners
   myself, Retake, and Hand-correct, and nothing says the board was
   accepted.
10. Priority stacks have a solid coral ring and an exclamation badge.
    Needs-check stacks have a dashed amber ring and a question badge.
    No green, no percentage or confidence number anywhere.
11. Switch to Bar missed. Both bar halves should be priority with the
    bar uncertainty note in the editor. The dark bar reads empty and
    is wrong. Judge whether escalation puts your eyes there first.
12. Tap queue chips, points, and each bar half. Every stack,
    including unflagged ones, is tappable and editable. Correct
    counts and colors; totals and the missing-checker warning update,
    and editing unchecks the confirmation box.
13. Walk the queue with Looks right, mark checked. Finishing the
    queue must not check the confirmation box or enable Use this
    position.
14. The confirmation line names borne-off counts for both sides. Use
    enables only after valid totals plus confirm plus on-roll choice,
    and then reports mock only. Dice and cube are set by you, never
    from the photo.
15. Only after reviewing, tap Reveal truth. Note any wrong stack that
    was unflagged. At the iteration 13 manual thresholds, check-only
    unseen31 still had about 1 in 21 unflagged stacks wrong (95.2%
    unflagged accuracy, residual 0.35 per board; auto corners 91.4%,
    residual 0.52). Unflagged never means verified.
16. Exact read, still declined: even a perfect read declines and
    needs full review. Current behavior, not a bug. Hard read, 10
    corrections: about 18 to 20 of 26 stacks flagged combined is
    typical. Judge whether that burden feels honest.

## What to report back

- Phone model, browser, fit without sideways scroll, tap targets,
  clipped text, states you could not tell apart without color.
- Whether manual-corner-first for landscape or diagonal photos feels
  acceptable, and what corner placement help you would want (loupe,
  warped preview, edge labels).
- Whether warn-route confirm-each-corner feels like safety or
  friction, and whether accept-route single confirm is enough.
- Whether priority queue plus needs-check scan makes sense, or one
  queue is better. Whether bar escalation is noticeable and useful.
- Whether checked marks should clear after mirror, rotate, or swap
  colors. The proposal clears them.
- Whether a declined board should offer hand-correct immediately or
  push retake or manual corners first.
- Anything that implied unflagged means correct. That is a fail.

## Limits

- Diagrams only. No photo tab, crop editing on a real photo, camera,
  or on-device reader. Example reads are candidate manual-corner
  reads with matching flags; headline metrics are the same candidate.
- Top and bottom rows are reader strip order, not final point
  numbering. The app mapping must be unit tested before integration.
- The patch proposal behind this flow is unapplied and uncompiled,
  repo execution remains blocked, and the base branch moved to
  b22a81f angled alignment, which needs a rebase check before any of
  this lands. That alignment is not assumed to solve handheld
  corners.
- No accuracy claim is made. The target bar is not met.
