# Iteration 5 combined results (2026-12-12)

Coordinator merge of four parallel workers. Mandatory Board/Photo review
retained. Decline threshold 0.6, totals DP decoding, exact means all 24
points and both bar counts correct. Frames are local only, never committed.

## What changed

1. Canonical geometry fix (sim-prototype-v5/RESULTS-v5.md): symmetric strip
   centers in renderer, inference, and eval (left 38+22i, right 188+22i,
   bar 168; was left 35+22i, right 197+22i, bar 174). Systematic registration
   randomization in training (pitch scale, block offsets, dx/dy, base inset,
   tray-inclusive corners, warp anisotropy), real-board themes, warm start
   from v4, mild-registration curriculum phase C selected as final v5.
   Phase C selection on the original 77 frames is development-set.
2. Full label recheck (iter5-labels/report.md): all 77 labeled rows now
   audited at least once. One fix (PPu38oxZNaE 450s bottom row shift),
   1.8 percent error rate in the 56-row pass, so the iter4 20 percent sample
   rate did not hold. Corner quality flags for 4 sources; 29/77 rows have
   no manual corners.
3. Held-out auto corners (iter5-corners/RESULTS-corners-iter5.md):
   leave-one-source-out downstream per-point 70.9 to 71.5 percent vs 71.5
   development-set and 64.6 manual (v4 model, 77 frames). Advantage over
   manual survives source holdout. Checker-stack term rejected. Perspective
   quad prototype helps mild synthetic tilt, blocked on candidate generation.
4. Data growth (iter5-data/report.md): 16 new labeled rows (3 quarantine
   promotions, 13 frames from 3 new sources), all 15/15 verified. Labeled
   set now 93 frames, 14 sources, 78 quarantined.

## Combined metrics (eval_combined.py, metrics-combined-iter5.json)

Corrected original 77 frames, 11 sources:
- v4 manual: exact 0/77, per-point 64.8%, corrections 8.96
- v4 auto: exact 2/77, per-point 71.8%, corrections 7.06
- v5 manual: exact 3/77, per-point 73.0%, corrections 7.06
- v5 auto: exact 7/77, per-point 78.0%, corrections 5.66

Expanded 93 frames, 14 sources:
- v4 manual: exact 0/93, per-point 63.9%, corrections 9.15
- v4 auto: exact 2/93, per-point 69.6%, corrections 7.59
- v5 manual: exact 3/93, per-point 71.2%, corrections 7.52
- v5 auto: exact 7/93, per-point 76.3%, corrections 6.08

New 16 additions only:
- v5 manual: exact 0/16, per-point 62.5%, corrections 9.69
- v5 auto: exact 0/16, per-point 68.0%, corrections 8.06

New sources only, 13 frames, 3 boards never seen in iterations 1-4:
- v5 manual: exact 0/13, per-point 59.6%, corrections 10.38
- v5 auto: exact 0/13, per-point 65.7%, corrections 8.62

Decline 100% and confident-wrong 0 in every cell. LOSO temperature refit
for v5: manual median T 1.12, auto median T 1.02; inference_v5 uses 1.12.
Zero boards accepted at any minimum-confidence threshold 0.6 to 0.95, so
accepted-subset precision is undefined. The bar was not weakened.

## Caveats

Auto corner weights were tuned on the original 77 frames, so auto metrics
on corrected77 and expanded93 are development-set; newsources13 auto is the
closest pristine corner test and is much weaker, which is the honest
generalization signal. Phase C was selected on the original 77. Synthetic
v5 slices are much harder than v4 slices and are not comparable; synthetic
numbers are not real accuracy. Candidate not integrated into the app reader,
no phone preview yet. PR #397 reader still not rerun locally.

## Target bar status

Not met. Best cell exact 7/93 (7.5%) vs 75 to 90 percent target, per-point
76.3% vs 98%, corrections 6.08 vs at most 1.0, decline 100%. Next levers:
more training at v5 geometry with moderate registration, wider strips plus
neighbor context, refit manual corners for flagged sources, quad corner
candidate generation, more diverse labeled sources.
