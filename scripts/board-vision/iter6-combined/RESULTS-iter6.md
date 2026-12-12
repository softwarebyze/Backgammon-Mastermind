# Iteration 6 combined results (2026-12-12)

Coordinator merge of four parallel workers. Mandatory Board/Photo review
retained. Decline threshold 0.6, totals DP decoding, exact means all 24
points and both bar counts correct. Frames are local only, never
committed. Decline 100% and confident-wrong 0 in every cell below.

## What changed

1. V6 training (iter6-train/RESULTS-v6.md): strip width 24 to 48 px with
   neighbor-column context and zoned pooling, partial warm start from v5,
   mild registration only, hard color-pair themes at 25 percent, loss
   reweighting for occupied points, tall stacks, and nonzero bar. Phase A
   (4200 boards) selected over phase B on original 77, development-set.
   Diagnosis: occupied-to-empty concentrated at heights 1 and 2, red
   versus black occupied accuracy 17.9 percent, nonzero bar 1/19 correct
   for v5. V6 occupied accuracy rose and sign flips fell, but empty
   accuracy fell and one source regressed under auto corners, so the
   improvement is not cleanly verified on auto corners.
2. Manual corner refits (iter6-corners/RESULTS-corners-iter6.md): all 93
   prior rows now carry inner-field refit corners in one convention,
   including the 29 rows that had none. Much of the iter5 manual versus
   auto gap was bad manual corners. Quad candidate generation (Hough
   proposals plus rect-init) beats auto rect under synthetic tilt by 7 to
   8 per-point points but hurts untilted broadcast frames, so auto rect
   stays for untilted frames. Proposal recall is the main tilt limit.
3. Data growth (iter6-data/report.md): 15 new labeled frames from 4 new
   pristine sources (Danish Championship 2026, Primo Invitational Miami,
   Turkish Super Final 2019, Nordic Open 2017), all 15/15 verified, plus
   26 quarantined. Labeled set now 108 frames, 18 sources, 104
   quarantined. New sources were not used for training or tuning and were
   evaluated once here after models were fixed. Tilted phone photo gap
   remains open; a handheld tavla source was quarantined.
4. Calibration (iter6-calib/RESULTS-calib-iter6.md): no acceptance rule
   is safe to add. Every rule conjoined with min-confidence at least 0.6
   accepts 0/93; standalone diagnostic rules do not rescue coverage under
   leave-one-source-out. Keep single temperature 1.12 and decline 0.6.
   Two-tier strip flags for review: priority below about 0.62 to 0.71
   (precision about 48 to 49 percent, recall 68 to 70 percent) and
   needs-check below about 0.88 to 0.91 (recall 90 percent, 15 to 17
   flags per board). Unflagged is not verified.

## Combined metrics (eval_combined.py, metrics-combined-iter6.json)

Manual corners here are the iter6 inner-field refits for the 93 prior
frames and per-source estimates for pristine15. Auto corner weights were
tuned on original 77, so auto on orig77 and expanded93 is
development-set; pristine15 auto is a clean corner test. V6 phase
selection on orig77 is development-set.

Original 77, 11 sources:
- v5 refit manual: exact 6/77, per-point 79.3%, corrections 5.34
- v5 auto: exact 7/77, per-point 78.0%, corrections 5.66
- v6 refit manual: exact 9/77, per-point 81.4%, corrections 4.77
- v6 auto: exact 9/77, per-point 77.1%, corrections 5.77

Expanded 93, 14 sources:
- v5 refit manual: exact 6/93, per-point 78.3%, corrections 5.58
  (old manual was 3/93, 71.2%, 7.52)
- v5 auto: exact 7/93, per-point 76.3%, corrections 6.08
- v6 refit manual: exact 9/93, per-point 80.3%, corrections 5.03
- v6 auto: exact 9/93, per-point 75.6%, corrections 6.11

Pristine 15, 4 new sources, first evaluation:
- v5 manual estimate: exact 0/15, per-point 59.7%, corrections 10.27
- v5 auto: exact 0/15, per-point 70.6%, corrections 7.47
- v6 manual estimate: exact 0/15, per-point 60.0%, corrections 10.13
- v6 auto: exact 0/15, per-point 70.8%, corrections 7.53

All 108, 18 sources:
- v5 refit manual: exact 6/108, per-point 75.7%, corrections 6.23
- v5 auto: exact 7/108, per-point 75.5%, corrections 6.27
- v6 refit manual: exact 9/108, per-point 77.5%, corrections 5.74
- v6 auto: exact 9/108, per-point 75.0%, corrections 6.31

Pristine manual corners are rough per-source estimates and underperform
auto corners badly; refitting them in the inner-field convention is a
next step, and until then pristine manual numbers measure corner quality
more than model quality. Pristine auto per-point 70.6 to 70.8 percent is
the honest generalization signal and is well below development-set
numbers.

## Caveats

Auto corner weights and v6 phase selection used original 77 frames, so
those cells are development-set. Corner refits were not fit to
downstream output, but auto rectangles were visible in the first overlay
pass. Quad parameters were adjusted once after a 3-frame diagnostic, so
quad numbers are development-set. Synthetic numbers are not real-photo
accuracy. Candidate not integrated into the app reader, no phone preview
yet. PR #397 reader still not rerun locally.

## Target bar status

Not met. Best cell exact 9/93 (9.7%) vs 75 to 90 percent target,
per-point 80.3% vs 98%, corrections 5.03 vs at most 1.0, decline 100%.
Pristine sources exact 0/15. Next levers: empty versus occupied loss
rebalance, auto-corner regression on Ow_-WNcpLKo, dedicated bar
treatment, pristine corner refits, more diverse labeled sources
including tilted phone photos, quad top/bottom anchoring checked
leave-one-source-out.
