# Phone test instructions, iteration 11 preview

This tests the review flow only. It does not test reader accuracy, and the
target bar is not met: exact 15/170 on all170 auto, per-point 76.6%, about
5.81 corrections per board, decline 100%. Do not judge this as ready to use
for real positions.

## Open it

1. Open `preview-iter11.html` from `iter11-integration/` on your phone.
   It is one self-contained file: no network, no login, no photo embedded,
   nothing uploaded. If it arrives as an attachment or link, open it in the
   phone browser. It should fit the screen width with no sideways scroll.
2. Read the red target-bar box and the metrics table first. Check that the
   development-set row and the honest cells are labeled differently, and
   that decline 100% is stated plainly.

## Work one board

3. The page starts on the typical example, 5 corrections. Confirm the
   decline banner offers Recrop, Retake, and Hand-correct, and that nothing
   says the board was accepted.
4. Look at the board diagram. Priority stacks have a solid coral ring and
   an exclamation badge. Needs-check stacks have a dashed amber ring and a
   question badge. There should be no green and no percentage or confidence
   number anywhere.
5. Tap a queue chip. The editor should open on that stack. Tap a point on
   the board, then each bar half in the middle. Every stack, including
   unflagged ones, should be tappable and editable.
6. Correct a count with plus and minus. Change a color with Light, Dark,
   and Empty. Confirm the totals line and the missing-checker warning
   update, and that editing unchecks the confirmation box.
7. Use Looks right, mark checked to walk the queue. Confirm progress counts
   up, checked badges appear, and finishing the queue does not check the
   confirmation box or enable Use this position by itself.
8. Read the confirmation line. It must name borne-off counts for both
   sides. Check it, choose who is on roll, and confirm Use this position
   only then enables. Tap it and confirm it says mock only, nothing
   imported, and dice and cube are set by you, never from the photo.
9. Only after reviewing, tap Reveal truth and score my board. Wrong stacks
   outline in red. Note whether any wrong stack was unflagged. That
   residual risk is the main thing to judge.

## Try the other examples

10. Exact read, still declined: even a perfect read declines and still
    needs full review. That is current behavior, not a bug in the mock.
11. Bar missed, 1 correction: the dark bar reads empty and is wrong. Check
    that the standing bar confirm prompt would have caught your eye.
12. Hard read, 10 corrections: judge whether the queue burden feels honest
    or overwhelming. About 20 of 26 stacks flagged is typical.

## What to report back

- Phone model, browser, and whether the board fit without sideways scroll.
- Any tap target that felt too small, any text that clipped, any state you
  could not tell apart without color.
- Whether priority as a queue plus needs-check as a scan makes sense, or
  whether you would rather have one queue.
- Whether checked marks should clear after mirror, rotate, or swap colors
  in the real app. The proposal clears them.
- Whether a declined board should offer hand-correct immediately, as here,
  or push retake first.
- Anything that implied unflagged means correct. That is a fail.

## Limits of this preview

- Diagrams only. No photo tab, no crop editing, no camera, no real reader
  running on your photo. Example reads are v9 auto-corner reads with v9
  flags so they match; headline metrics are v10 plus bar DP.
- Top and bottom rows are reader strip order, not final point numbering.
  The app mapping must be unit tested before integration.
- Thresholds must be re-derived for v10 plus bar DP before any app use.
- Nothing here is integrated into the app, and no accuracy claim is made.
