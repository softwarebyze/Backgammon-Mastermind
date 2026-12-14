# Iteration 7 combined results (2026-12-12)

Coordinator merge of three parallel workers. Mandatory Board/Photo review
retained. Decline threshold 0.6, totals DP decoding, exact means all 24
points and both bar counts correct. Frames are local only, never
committed. Decline 100% and confident-wrong 0 in every cell below.
Expanded93 is development-set in part (auto corner weights and v6 phase
selection used original 77). Pristine and new-source numbers are reported
separately and were not used for training, tuning, or selection.

## What changed

1. V7 training candidate, not adopted (iter7-train/RESULTS-v7.md).
   Empty versus occupied loss rebalance recovered empty accuracy under
   auto corners (90.4 to 93.0% on expanded93) and hard themes lifted red
   versus black occupied accuracy (26.6 to 31.0%), and the Ow_-WNcpLKo
   auto regression partially repaired (68.8 to 72.2% per-point, still far
   below v5 auto 81.6%). But occupied accuracy fell (61.5 to 59.4%),
   exact-board count fell in every subset and corner mode (expanded93
   auto 9/93 to 6/93, manual 9/93 to 8/93), and bar nonzero fell 2/19
   to 1/19. Verdict: keep v6 phase A as final model. Diagnosis: the Ow
   regression is a model by auto-corner interaction; wider strips plus
   occupied upweighting read neighbor stacks under misregistration as
   occupied. Bar sampling and loss treatment failed; the bar problem
   looks visual and needs a dedicated bar head or masked neighbor zones.
2. Data and corners (iter7-data/report.md). Pristine15 corners refit in
   the inner-field convention: v6 pristine15 manual exact 0/15,
   per-point 71.7%, corrections 7.40, versus old estimate 60.0% and
   auto 70.8%. Sixteen new labeled frames from 4 new pristine sources
   (Swedish Open red versus grey, Grand Pasha, Backgammon News, Monte
   Carlo BGWC), plus 19 quarantined. Labeled set now 124 frames, 22
   sources, 123 quarantined. First evaluation after labeling freeze,
   v6 auto: exact 1/16, per-point 75.3%, corrections 6.38. Orientation
   convention documented with board_orientation on new rows. Real tilted
   handheld frames were found but all quarantined for occlusion; no
   labeled real tilted frame yet. Synthetic tilt: rect wins untilted
   (72.0 vs quad 69.0% per-point), quad wins mild and strong tilt
   (58.3 vs 52.3, 50.0 vs 45.1). LOSO tilt gate 59.6% overall versus
   always rect 56.5 and always quad 59.1; proposed fixed gate is quad
   when nonrectangularity is above 0.009. Synthetic only, needs real
   tilted validation.
3. Two-tier review flags (iter7-flags/RESULTS-flags-iter7.md). Iter6
   thresholds do not transfer to v6. LOSO thresholds on expanded93:
   auto priority below 0.49, needs-check below 0.74. Expanded93 auto
   priority precision 43.1%, recall 66.0%, 9.37 flags per board;
   combined precision 29.2%, recall 90.7%, 18.97 flags per board,
   residual 0.57 errors per board, exact after perfect flagged-only
   correction 61/93. Pristine15 auto with fixed thresholds: priority
   44.7% precision, 55.8% recall; combined 34.4% precision, 83.2%
   recall, residual 1.27 per board, exact after correction 5/15. Quote
   pristine for unseen boards. Recommendation: priority pass first, then
   full-board visual scan with needs-check highlighted; always show bar
   for explicit confirmation; unflagged is not verified.

## Combined metrics (eval_combined.py, metrics-combined-iter7.json)

V6 phase A, final model. Manual corners are inner-field refits for the
93 plus pristine15, rough per-source estimates for new16.

- Expanded93 manual refit: exact 9/93, per-point 80.3%, corrections 5.03
- Expanded93 auto: exact 9/93, per-point 75.6%, corrections 6.11
- Pristine15 manual refit: exact 0/15, per-point 71.7%, corrections 7.40
- Pristine15 auto: exact 0/15, per-point 70.8%, corrections 7.53
- New pristine16 manual: exact 0/16, per-point 61.2%, corrections 9.62
- New pristine16 auto, first evaluation: exact 1/16, per-point 75.3%,
  corrections 6.38
- Unseen31 auto (pristine15 plus new16): exact 1/31, per-point 73.1%,
  corrections 6.94
- All124 manual: exact 9/124, per-point 76.8%, corrections 5.91
- All124 auto: exact 10/124, per-point 75.0%, corrections 6.31

## Caveats

Development-set: expanded93 auto corners, v6 phase selection, v7
candidate selection on original 77, flag thresholds LOSO on expanded93.
Pristine15 corner refits used pristine frames for corner measurement
only, not model tuning. New16 manual corners are rough; one source
appears to bound checker centers rather than field edges. Tilt numbers
are synthetic warps, not real phone photos. Exact after flagged-only
correction assumes perfect user fixes. Candidate not integrated into
the app reader, no phone preview yet.

## Target bar status

Not met. Best exact 9/93 (9.7%) versus 75 to 90 percent target,
per-point 80.3% versus 98%, corrections 5.03 versus at most 1.0,
decline 100%. Unseen sources exact 1/31 auto. Next levers: dedicated
bar head or masked neighbor zones, registration-robust training targeted
at the Ow interaction without occupied loss tradeoff, Danish source
appearance failure, real tilted phone data, integrating review flags
into the PR #397 review screen, phone preview.
