# Phone test instructions, iteration 12 notes

The preview itself is unchanged from iteration 11
(`../iter11-integration/preview-iter11.html`), on purpose. Iteration 12
re-derived flag thresholds for v10 plus bar DP: auto priority 0.49 to
0.47, needs-check unchanged at 0.79; manual priority 0.52 to 0.48,
needs-check unchanged at 0.77. Because the needs-check cut did not
move, combined flags per board, residual errors, and exact-after
perfect flagged-only correction are identical to the old thresholds on
every measured cell. Only about 0.6 to 0.8 stacks per board move from
the priority queue into the needs-check band. That is not a material
change to review burden or safety, and swapping thresholds in the
preview without also swapping its v9 example reads would make flags
and reads mismatch. So judge the same preview; the new thresholds are
recorded for integration, not for a new phone build.

This tests the review flow only. It does not test reader accuracy, and
the target bar is not met: exact 17/196 on all196 auto, per-point
76.3%, about 5.87 corrections per board, decline 100% at 0.6,
confident-wrong 0, no safe acceptance. Mandatory Board/Photo review
stays in every path.

## Corner default to judge

Manual corners are the default for landscape or diagonal handheld
photos. Auto corners there are decline or warn only: handheld corner
detection was catastrophic on 23/34 enlarged corner frames, and on
the tilted4 labeled cell auto corners gave 51.0% per-point with flag
residual 1.75 errors per board and only 53.3% of unflagged stacks
correct, against manual corners at 75.0% per-point, residual 0.25,
unflagged 95.8% correct. When you test capture flow thinking, assume:
broadcast or upright board, auto corners may propose; landscape or
diagonal handheld board, the app asks you to place or confirm the
four corners first, and never silently reads from auto corners.
Flag thresholds do not rescue bad corners.

## Open and work one board

1. Open `preview-iter11.html` from `iter11-integration/` on your
   phone. One self-contained file: no network, no login, no photo
   embedded, nothing uploaded. It should fit the screen width with
   no sideways scroll.
2. Read the red target-bar box and metrics table first. Development-set
   and honest cells are labeled differently, and decline 100% is
   stated plainly. Note the preview headline is all170; all196 is
   17/196 exact, 76.3% per-point, 5.87 corrections, same conclusion.
3. The page starts on the typical example, 5 corrections. Confirm the
   decline banner offers Recrop, Retake, and Hand-correct, and that
   nothing says the board was accepted. For a landscape or diagonal
   photo, Recrop should mean manual corner placement by default.
4. Priority stacks have a solid coral ring and an exclamation badge.
   Needs-check stacks have a dashed amber ring and a question badge.
   No green, no percentage or confidence number anywhere.
5. Tap a queue chip, tap points on the board, tap each bar half.
   Every stack, including unflagged ones, is tappable and editable.
   Both bar halves always need explicit confirmation; nonzero bar
   recall is only 16/46 on all196 auto, so an empty bar read is not
   trusted.
6. Correct counts and colors. Totals and the missing-checker warning
   update, and editing unchecks the confirmation box.
7. Walk the queue with Looks right, mark checked. Finishing the queue
   must not check the confirmation box or enable Use this position.
8. The confirmation line names borne-off counts for both sides. Use
   enables only after valid totals plus confirm plus on-roll choice,
   and then reports mock only. Dice and cube are set by you, never
   from the photo.
9. Only after reviewing, tap Reveal truth. Note any wrong stack that
   was unflagged. At the iteration 12 thresholds, check-only unseen31
   auto still had about 1 in 12 unflagged stacks wrong (91.4%
   unflagged accuracy, residual 0.52 per board). Unflagged never
   means verified.

## Other examples

10. Exact read, still declined: even a perfect read declines and
    needs full review. Current behavior, not a bug.
11. Bar missed, 1 correction: the dark bar reads empty and is wrong.
    The standing bar prompt is the safeguard.
12. Hard read, 10 corrections: about 20 of 26 stacks flagged combined
    is typical (19.97 per board on unseen31 auto at the new
    thresholds). Judge whether that burden feels honest.

## What to report back

- Phone model, browser, fit without sideways scroll, tap targets,
  clipped text, states you could not tell apart without color.
- Whether priority queue plus needs-check scan makes sense, or one
  queue is better.
- Whether manual-corner-first for landscape or diagonal photos feels
  acceptable, and what corner placement help you would want.
- Whether checked marks should clear after mirror, rotate, or swap
  colors. The proposal clears them.
- Whether a declined board should offer hand-correct immediately or
  push retake or manual recrop first.
- Anything that implied unflagged means correct. That is a fail.

## Limits

- Diagrams only. No photo tab, crop editing, camera, or on-device
  reader. Example reads are v9 with v9 flags so they match; headline
  metrics and iteration 12 thresholds are v10 plus bar DP.
- Top and bottom rows are reader strip order, not final point
  numbering. The app mapping must be unit tested before integration.
- Nothing here is integrated into the app, and no accuracy claim is
  made. Repo execution remains blocked (no node_modules; huge deps
  not installed).
