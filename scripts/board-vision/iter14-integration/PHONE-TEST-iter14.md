# Phone test instructions, iteration 14

Open `preview-iter14.html` from this directory on your phone. One
self-contained file: no network, no login, no photo embedded, nothing
uploaded. It should fit the screen width with no sideways scroll.

This tests the capture routing and review flow only. It does not test
reader accuracy, and the target bar is not met: exact 21/221 on
all221 auto and 20/221 manual corners, per-point 76.4% auto and
78.8% manual, about 5.8 and 5.3 corrections per board, decline 100%,
confident-wrong 0, no safe acceptance. Mandatory Board/Photo review
stays in every path. Nothing here is integrated into the app.

## What changed since iteration 13

- Example reads and metrics are now candidate v13 (point B1e2a20 plus
  bar F2e2a275 plus bar DP plus bar margin tau 0.55), manual corners,
  so flags and reads match.
- Flag cuts re-derived leave-one-source-out on expanded94
  (development set, labeled in the preview): manual priority 0.52,
  needs-check 0.78 (was 0.48 / 0.77); auto priority 0.49,
  needs-check 0.79 (was 0.48 / 0.79). The manual priority queue is
  bigger than in iteration 13: on check-only unseen31 it holds about
  10.4 stacks per board instead of 9.2, and catches 74.4% of wrong
  stacks instead of 69.0%. Judge whether that extra queue length
  feels worth it.
- Bar escalation cuts did not change (manual 0.38, auto 0.35). Both
  bar halves always need confirmation either way; nonzero bar recall
  is only 17/50 auto and 16/50 manual on all221, so an empty bar read
  is not trusted.
- Decline 0.6 and bar margin tau 0.55 were checked, not changed:
  decline is still 100% in both corner modes, and lowering either
  gate accepts mostly wrong boards on check-only cells. There is
  still no safe acceptance, and no numeric confidence is shown.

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
   separate, pristine25 is labeled check-only (evaluated once in
   iteration 13), and decline 100% is stated plainly.
9. The page starts on the typical example, 5 corrections, 20 of 26
   stacks flagged combined, 9 in the priority queue. Confirm the
   decline banner offers Place corners myself, Retake, and
   Hand-correct, and nothing says the board was accepted.
10. Priority stacks have a solid coral ring and an exclamation badge.
    Needs-check stacks have a dashed amber ring and a question badge.
    No green, no percentage or confidence number anywhere.
11. Switch to Bar missed. Both bar halves should be priority with the
    bar uncertainty note in the editor, 25 of 26 stacks flagged. The
    dark bar reads empty and is wrong. Judge whether escalation puts
    your eyes there first. Note the honest limit in the metrics:
    escalation caught only 1 of 3 wrong bar pairs on pristine25
    manual, so it is ordering help, not a bar guarantee.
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
    was unflagged. At the iteration 14 manual thresholds, check-only
    unseen31 still had about 1 in 22 unflagged stacks wrong (95.4%
    unflagged accuracy, residual 0.32 per board; auto corners 91.3%,
    residual 0.52). On pristine25 manual, combined recall was only
    87.3% with residual 0.68 per board. Unflagged never means
    verified.
16. Exact read, still declined: even a perfect read declines, with 18
    of 26 stacks flagged, and needs full review. Current behavior,
    not a bug. Hard read, 10 corrections: 21 of 26 stacks flagged
    combined, 11 priority. Judge whether that burden feels honest.

## What to report back

- Phone model, browser, fit without sideways scroll, tap targets,
  clipped text, states you could not tell apart without color.
- Whether manual-corner-first for landscape or diagonal photos feels
  acceptable, and what corner placement help you would want (loupe,
  warped preview, edge labels).
- Whether warn-route confirm-each-corner feels like safety or
  friction, and whether accept-route single confirm is enough.
- Whether the bigger manual priority queue (0.52 cut) feels like
  better ordering or just more queue, and whether priority queue
  plus needs-check scan makes sense, or one queue is better. Whether
  bar escalation is noticeable and useful.
- Whether checked marks should clear after mirror, rotate, or swap
  colors. The proposal clears them.
- Whether a declined board should offer hand-correct immediately or
  push retake or manual corners first.
- Anything that implied unflagged means correct. That is a fail.

## Limits

- Diagrams only. No photo tab, crop editing on a real photo, camera,
  or on-device reader. Example reads are candidate v13 manual-corner
  reads with matching flags; headline metrics are the same candidate.
- Top and bottom rows are reader strip order, not final point
  numbering. The app mapping must be unit tested before integration.
- The patch proposal behind this flow (iteration 13, thresholds now
  superseded by the iteration 14 cuts above) is unapplied and
  uncompiled, repo execution remains blocked, and the base branch
  moved to b22a81f angled alignment, which needs a rebase check
  before any of this lands. That alignment is not assumed to solve
  handheld corners.
- No accuracy claim is made. The target bar is not met.
