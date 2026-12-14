# Iteration 7 two-tier review flags (worker C, 2026-12-12)

Mandatory Board/Photo review is retained. Flags order attention
inside that review; they never auto-accept a board and unflagged
never means verified. No app code was modified, nothing was
pushed, frames stayed local.

## Verdict

Two-tier flags on v6 chosen probability are useful for ordering
review, and the priority pass is genuinely efficient, but they do
not make review light and they do not certify the unflagged
remainder. On expanded93 auto corners, checking the 9.4 priority
strips per board captures 66.0% of wrong strips at 43.1%
precision. Extending to the needs-check tier means checking 19.0
of 26 strips per board to capture 90.7% of wrong strips, leaving
0.57 residual errors per board in unflagged strips, which are
91.9% correct. On pristine15 auto corners with thresholds fixed,
transfer is weaker: combined recall falls to 83.2%, residual
errors rise to 1.27 per board, and unflagged strips are only
83.8% correct. Perfect correction of flagged strips only would
make 61/93 expanded boards exact (65.6%) but only 5/15 pristine
boards exact (33.3%). The user must still review the whole board;
flags tell them where to look first.

The iteration 6 v5 thresholds do not transfer to v6. Applied to v6
expanded93 they flag 24.0 of 26 strips per board auto and 24.7
manual, which is no triage at all. V6 chosen probabilities run far
lower than v5, so thresholds had to be re-derived, and must be
re-derived again whenever the model or its temperature changes.

## Inputs and method

Inputs are iter6-combined/per-frame-v6-auto-108.jsonl and
per-frame-v6-manual_refit-108.jsonl. Fields: source_id, frame,
corners_origin, decode, pred[28], truth[28], chosen_prob[28],
wrong_strips26. There is no probs_label in these files; the flag
score is chosen_prob, the probability of the totals-DP chosen
label. Strips 0 to 23 are points, 24 to 25 are bar, 26 to 27 are
tray with chosen_prob 1.0 and are excluded, leaving 26 strips.
Wrong strips were verified as pred != truth on strips 0 to 25,
matching wrong_strips26 on all 216 rows. Labels are the iter6
labels in real-eval-labels.jsonl as carried in the per-frame
truth field. Pristine15 is the 4 iter6 sources n4vUXc_UE6k,
QpmQhMLfMMA, GmqfY2a1qjU, bPJNa7LZCIc (15 frames); expanded93 is
the other 93 frames, 14 sources.

Threshold protocol matches iteration 6 calibration, re-derived by
leave-one-source-out (LOSO) on expanded93 only, separately per
corner mode, strips26:

- Priority tier: threshold maximizing strip-level F1 for catching
  wrong strips, flagging when chosen_prob < t.
- Needs-check tier: threshold maximizing precision subject to
  recall of wrong strips at least 0.90.
- Candidate thresholds are unique chosen_prob values. Final
  threshold is the median of the 14 LOSO fold thresholds, rounded
  to two decimals. Pristine15 was evaluated once with thresholds
  fixed and was not used for any threshold choice.

Development-set flags: expanded93 is development-set. V6 phase
selection and auto corner weights used original77, and flag
thresholds come from expanded93 by LOSO. Pooled LOSO held-out
metrics below remove the held source from threshold selection
only; they do not undo model or corner selection. Pristine15 auto
is the cleanest transfer test. Pristine15 manual corners are
rough per-source estimates, so pristine manual flag numbers (in
the metrics json) measure corner quality as much as flags and are
not a headline result.

## Final thresholds

| Corners | Priority LOSO median (range) | Final priority | Needs-check LOSO median (range) | Final needs-check |
|---|---|---|---|---|
| auto | 0.491 (0.468 to 0.492) | 0.49 | 0.737 (0.709 to 0.745) | 0.74 |
| manual_refit | 0.521 (0.465 to 0.530) | 0.52 | 0.753 (0.717 to 0.789) | 0.75 |

Auto thresholds are the product defaults in flags.py (auto corners
are the app path); manual_refit thresholds are the diagnostic
variant. Rounding the medians to two decimals changes expanded93
combined recall by at most 0.2 points against the raw medians.
For comparison, iteration 6 v5 thresholds were priority 0.62
auto / 0.71 manual and needs-check 0.88 auto / 0.91 manual. On v6
expanded93 those flag 24.0 (auto) and 24.7 (manual) strips per
board at combined recall 95.8% and 97.6%: recall bought by
flagging nearly everything.

## Flag precision, recall, residual errors

Precision is the fraction of flagged strips that are actually
wrong. Recall is the fraction of wrong strips flagged. The
needs-check row is the exclusive band between the two thresholds;
its cumulative columns are the combined flagged set. Exact after
correction assumes the user perfectly fixes every flagged strip
and touches nothing else, so it is an upper bound on what
flag-focused review can deliver, not a workflow promise.

Expanded93, auto corners, final thresholds 0.49 / 0.74
(93 boards, 568 wrong strips, base rate 23.5%, 6.11 corrections
per board, exact originally 9/93, AUC of low chosen_prob for
wrong strips 0.737):

| Tier | Strips | Wrong caught | Precision | Recall | Flags per board |
|---|---|---|---|---|---|
| priority-check | 871 | 375 | 43.1% | 66.0% | 9.37 |
| needs-check band | 893 | 140 | 15.7% | 24.6% added | 9.60 |
| combined flagged | 1764 | 515 | 29.2% | 90.7% | 18.97 |
| unflagged | 654 | 53 residual | 91.9% correct | 9.3% missed | 7.03 not queued |

Exact after perfect correction: priority only 24/93 (25.8%),
combined 61/93 (65.6%). Residual distribution after combined
correction: 61 boards clean, 20 with 1 residual error, 8 with 2,
2 with 3, 1 with 5, 1 with 6. So 32/93 boards still contain an
error the flags never pointed at.

Expanded93, manual refit corners, final thresholds 0.52 / 0.75
(93 boards, 468 wrong strips, base rate 19.4%, 5.03 corrections
per board, exact originally 9/93, AUC 0.758):

| Tier | Strips | Wrong caught | Precision | Recall | Flags per board |
|---|---|---|---|---|---|
| priority-check | 799 | 323 | 40.4% | 69.0% | 8.59 |
| needs-check band | 865 | 99 | 11.4% | 21.2% added | 9.30 |
| combined flagged | 1664 | 422 | 25.4% | 90.2% | 17.89 |
| unflagged | 754 | 46 residual | 93.9% correct | 9.8% missed | 8.11 not queued |

Exact after perfect correction: priority only 30/93 (32.3%),
combined 65/93 (69.9%). Residual: 65 boards clean, 28 boards with
at least one unflagged error, 0.49 residual errors per board.

Pooled LOSO held-out on expanded93 (each source scored with
thresholds chosen without it) is close to the final-threshold
numbers for auto (priority 42.8% precision, 65.5% recall;
combined 29.6% precision, 90.5% recall, 18.68 flags per board,
0.58 residual per board, exact after combined correction 63/93)
and a little weaker for manual priority (38.5% precision, 63.2%
recall, against 40.4% and 69.0% at final thresholds), because a
few manual folds pick lower priority thresholds. Combined manual
LOSO: 25.4% precision, 90.6% recall, 17.98 flags per board, 0.47
residual per board, exact after 66/93. Treat pooled LOSO as the
honest expanded93 estimate and the final-threshold expanded93
rows as slightly optimistic.

Source-cluster bootstrap 95% intervals on expanded93 (2000
resamples of 14 sources, descriptive): auto combined precision
20.1% to 40.3%, combined recall 85.6% to 94.5%, residual 0.31 to
0.98 per board, flags 17.2 to 21.0 per board. Manual combined
precision 17.3% to 36.6%, recall 85.5% to 93.8%, residual 0.27
to 0.83 per board. Source heterogeneity is large; pooled point
estimates hide it, see per-source below.

Pristine15, auto corners, thresholds fixed at 0.49 / 0.74
(15 boards, 4 sources, 113 wrong strips, base rate 29.0%, 7.53
corrections per board, exact originally 0/15, AUC 0.671):

| Tier | Strips | Wrong caught | Precision | Recall | Flags per board |
|---|---|---|---|---|---|
| priority-check | 141 | 63 | 44.7% | 55.8% | 9.40 |
| needs-check band | 132 | 31 | 23.5% | 27.4% added | 8.80 |
| combined flagged | 273 | 94 | 34.4% | 83.2% | 18.20 |
| unflagged | 117 | 19 residual | 83.8% correct | 16.8% missed | 7.80 not queued |

Exact after perfect correction: priority only 4/15 (26.7%),
combined 5/15 (33.3%). Residual 1.27 errors per board; 10/15
boards keep at least one unflagged error. Priority precision
transfers (44.7% against 43.1% expanded) but recall does not:
the same flag count catches a smaller share of a larger error
pool, and confident-wrong strips are more common on new sources.
This is the number to quote for expected flag quality on unseen
boards, not the expanded93 rows.

All108 at final thresholds, for bookkeeping only (mixes
development and pristine): auto combined 29.9% precision, 89.4%
recall, 18.86 flags per board, 0.67 residual per board, exact
after combined correction 66/108 (61.1%), priority 43.3%
precision and 64.3% recall at 9.37 flags per board. Manual
combined 28.5% precision, 90.5% recall, 18.20 flags per board,
0.55 residual per board, exact after 71/108 (65.7%), priority
43.7% precision and 70.0% recall at 9.20 flags per board.

Points versus bar, combined tier: bar strips are flagged almost
always (1.97 of 2 per board expanded93 auto, 1.73 pristine auto)
at low precision (12.6% expanded auto, 26.9% pristine auto),
because the bar is usually correctly empty but its chosen_prob is
low. Bar recall is high (95.8% expanded auto). Flags add little
information on the bar beyond "always check it", which the review
screen should do anyway. Point strips carry the signal: expanded
auto point precision 31.1%, recall 90.4%, 17.0 flags per board.

One calibration warning: sum of (1 - chosen_prob) over strips is
not an expected-corrections estimate for v6. It averages 10.94
against 6.11 actual wrong strips expanded93 auto, and 11.15
against 7.53 pristine auto. V6 probabilities are underconfident
in aggregate. flags.py exposes the sum as a ranking aid only; do
not display it as an expected correction count without
recalibration.

## Review burden simulation

Mean strips to check per board, expanded93 auto (manual refit in
parentheses), against checking all 26:

| Pass | Checks per board | Corrections captured per board | Cumulative recall | Checks per correction captured |
|---|---|---|---|---|
| Pass 1 priority | 9.37 (8.59) | 4.03 (3.47) | 66.0% (69.0%) | 2.32 (2.47) |
| Pass 2 needs-check band | +9.60 (+9.30) | +1.51 (+1.06) | 90.7% (90.2%) | 6.38 (8.74) for the band |
| Combined queue | 18.97 (17.89) | 5.54 (4.54) | 90.7% (90.2%) | 3.43 (3.94) |
| Check all 26 | 26.00 | 6.11 (5.03) | 100% | 4.26 (5.17) |

Median combined queue is 19 strips auto (18 manual), p90 is 24
(22). The queue saves only about 7 checks per board against
checking everything, and the second pass is poor value on its
own: the needs-check band costs 6.4 checks per correction found
auto, worse than the 4.3 average for checking all 26, because
the band is mostly correct strips. The efficient workflow is
pass 1 first (about 2.3 checks per correction, two thirds of
errors), then a full-board visual scan in Board/Photo review
with needs-check strips highlighted, rather than a strip-by-strip
march through the whole needs-check band. On pristine15 auto the
same shape holds with worse yield: pass 1 is 9.40 checks
capturing 4.20 corrections per board (55.8% recall), the band
adds 8.80 checks for 2.07 more, combined 18.20 checks capturing
6.27 of 7.53 corrections, leaving 1.27 per board unflagged.

Illustrative time only, not measured: at an assumed 2 seconds to
glance at one strip against the photo, expanded93 auto pass 1 is
about 19 seconds of checking, the combined queue about 38
seconds, all 26 about 52 seconds, before time spent actually
making corrections. The saving from flags is attention ordering
and earlier error discovery, not a large time cut, until model
accuracy improves enough that flag counts fall.

## Per-source breakdown, auto corners, all108

Final thresholds 0.49 / 0.74. Manual refit per-source numbers are
in metrics-flags-iter7.json. Small sources (1 to 4 boards) are
noisy; read them as failure spotting, not ranking.

| Source | Split | Boards | Corr/board | Priority prec/rec | Combined prec/rec | Flags/board | Residual/board | Unflagged acc | Exact after |
|---|---|---|---|---|---|---|---|---|---|
| 41aNoSehfZw | expanded | 14 | 2.14 | 25.4% / 60.0% | 10.2% / 90.0% | 19.0 | 0.21 | 96.9% | 13/14 |
| 5iOq4qCi-mM | expanded | 5 | 5.40 | 38.3% / 85.2% | 23.9% / 96.3% | 21.8 | 0.20 | 95.2% | 4/5 |
| 6KkgZf582ro | expanded | 11 | 10.55 | 67.3% / 60.3% | 56.7% / 94.8% | 17.6 | 0.55 | 93.5% | 6/11 |
| 7KmvYPa0kus | expanded | 4 | 11.50 | 57.9% / 47.8% | 43.6% / 73.9% | 19.5 | 3.00 | 53.8% | 0/4 |
| DZvi938AG-k | expanded | 1 | 12.00 | 66.7% / 83.3% | 54.5% / 100% | 22.0 | 0.00 | 100% | 1/1 |
| Ow_-WNcpLKo | expanded | 12 | 7.67 | 40.4% / 82.6% | 30.9% / 96.7% | 24.0 | 0.25 | 87.5% | 9/12 |
| PPu38oxZNaE | expanded | 7 | 6.86 | 32.9% / 52.1% | 27.5% / 79.2% | 19.7 | 1.43 | 77.3% | 3/7 |
| a-NjHUOIo8w | expanded | 7 | 8.29 | 60.4% / 55.2% | 54.9% / 86.2% | 13.0 | 1.14 | 91.2% | 1/7 |
| b8Ncyz-tht0 | expanded | 2 | 2.00 | 20.0% / 75.0% | 10.5% / 100% | 19.0 | 0.00 | 100% | 2/2 |
| cKO7bBCb7II | expanded | 13 | 2.00 | 20.2% / 65.4% | 11.0% / 92.3% | 16.8 | 0.15 | 98.3% | 11/13 |
| d6rmNTK5zH8 | expanded | 2 | 9.50 | 50.0% / 84.2% | 39.6% / 100% | 24.0 | 0.00 | 100% | 2/2 |
| rACn3XKLOMM | expanded | 9 | 3.78 | 29.0% / 58.8% | 20.0% / 85.3% | 16.1 | 0.56 | 94.4% | 5/9 |
| spW1KHxS2lU | expanded | 4 | 8.75 | 68.3% / 80.0% | 42.0% / 97.1% | 20.2 | 0.25 | 95.7% | 3/4 |
| wikimedia-commons | expanded | 2 | 10.50 | 60.0% / 71.4% | 40.4% / 90.5% | 23.5 | 1.00 | 60.0% | 1/2 |
| GmqfY2a1qjU | pristine | 4 | 6.25 | 35.4% / 68.0% | 27.1% / 92.0% | 21.2 | 0.50 | 89.5% | 2/4 |
| QpmQhMLfMMA | pristine | 4 | 3.50 | 27.7% / 92.9% | 15.1% / 92.9% | 21.5 | 0.25 | 94.4% | 3/4 |
| bPJNa7LZCIc | pristine | 3 | 8.33 | 54.2% / 52.0% | 46.8% / 88.0% | 15.7 | 1.00 | 90.3% | 0/3 |
| n4vUXc_UE6k | pristine | 4 | 12.25 | 90.9% / 40.8% | 65.5% / 73.5% | 13.8 | 3.25 | 73.5% | 0/4 |

Where flags fail, auto corners:

- Confident-wrong sources: 7KmvYPa0kus (combined recall 73.9%,
  3.00 residual per board, unflagged accuracy 53.8%, AUC 0.541,
  flags barely rank errors at all) and pristine n4vUXc_UE6k
  (73.5% recall, 3.25 residual per board, priority precision
  90.9% but priority recall only 40.8%: when it flags it is
  right, it just does not flag enough). PPu38oxZNaE is the same
  pattern milder (79.2% recall, 1.43 residual per board).
  a-NjHUOIo8w flags only 13.0 strips per board yet leaves 1.14
  residual per board and 1/7 exact after correction.
- Wasted-flag sources: easy boards still collect near-full
  queues. 41aNoSehfZw (2.14 corrections per board) gets 19.0
  flags per board at 10.2% combined precision; cKO7bBCb7II and
  b8Ncyz-tht0 are the same. Flag count barely adapts to board
  difficulty, so clean boards pay almost the same review queue
  as hard boards. A board-level difficulty signal that shrinks
  the queue on confident boards is the obvious next lever, but
  iteration 6 showed board-level scores cannot certify boards,
  so any shrink must stay inside mandatory review.
- Ow_-WNcpLKo and d6rmNTK5zH8 flag 24.0 of 26 strips per board:
  recall is high (96.7%, 100%) but there is no triage left.

Manual refit per-source failures are similar in kind:
7KmvYPa0kus combined recall 74.4% with 2.50 residual per board,
DZvi938AG-k 72.7% recall on its single board, and easy sources
41aNoSehfZw / cKO7bBCb7II at about 10% to 13% combined precision
with 16.5 to 18.9 flags per board.

## Integration point for the PR #397 review screen

No app code was changed. When the v6 reader is integrated behind
the PR #397 Board/Photo review, flags.py is the drop-in piece:

1. After decode, pass the 26 chosen probabilities (or full label
   distributions plus DP-chosen labels) to flag_strips with
   corner_mode "auto". It returns per-strip tier, a correction
   queue (priority first, each tier by ascending chosen_prob),
   and counts per tier.
2. Highlight priority-check strips strongly on both the board
   view and the photo overlay, needs-check strips lightly, and
   give unflagged strips no success styling: no green, no
   checkmark, label them "not yet checked" if a label is needed.
   Every strip stays tappable and editable.
3. Offer next-in-queue navigation in correction_queue order with
   progress counts (for example "priority 3 of 9"), then fall
   through to the normal full-board review confirmation. Do not
   end review when the queue empties: expanded93 auto still has
   0.57 unflagged errors per board after the queue, pristine
   1.27.
4. Always show the bar counts for explicit confirmation; flags
   flag the bar almost always and add little there.
5. Map strip_index to a board location through the reader
   geometry that cut the strips. Strip index is not point number
   plus one; flags.py deliberately does not name points.
6. Do not display chosen_prob as a literal chance of correctness
   and do not display sum of (1 - p) as expected corrections;
   both are miscalibrated for v6 (see calibration warning).
   Tier names and queue order carry the information.
7. Re-derive thresholds on held-out sources after any model,
   temperature, or corner change before shipping new defaults.
   The v5 to v6 threshold shift (needs-check 0.88 to 0.74 auto)
   shows how badly stale thresholds behave.

## Caveats

- Expanded93 numbers are development-set (see method). Pristine15
  auto is the honest transfer estimate and is materially worse.
- Exact-after-correction assumes perfect user correction of
  flagged strips and no new errors introduced in review. Real
  review will do worse.
- Flags use chosen_prob only because per-frame files carry no
  full distributions. Iteration 6 found marginal probability and
  entropy rank wrong points about as well (AUC within about 0.02),
  so a richer score is unlikely to change the picture much, but
  it was not retested on v6.
- Thresholds are per corner mode. If corner origin is not tracked
  in the app, use the auto pair; the manual pair differs by only
  0.03 / 0.01 and auto is the product path.
- Burden time figures use an assumed 2 seconds per strip glance
  and are illustrative only.

## Files

- flags.py: reusable two-tier flagging (flag_strips,
  flag_label_probs, FlagThresholds, per-corner-mode defaults),
  with self-test: python3 flags.py --self-test.
- eval_flags.py: LOSO threshold derivation and all metrics;
  fails loudly if flags.py defaults drift from the LOSO medians.
- metrics-flags-iter7.json: thresholds, fold details, all split
  and tier metrics, burden, bootstrap intervals, per-source
  tables for both corner modes.
- per-frame-flags-iter7.jsonl: 216 rows (108 frames, both corner
  modes) with per-strip tier, queue order, summary, truth, and
  wrong markers.
- RESULTS-flags-iter7.md: this file.

No push was made, checkpoint.json was not edited, and
~/workspace/bmm was not touched.
