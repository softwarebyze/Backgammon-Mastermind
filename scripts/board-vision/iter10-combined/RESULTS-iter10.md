# Iteration 10 combined results (2026-12-12)

V10 candidate Be2a35 adopted provisionally, with single-observation bar DP. Height-balanced sampler, moderate hard themes (hard pairs 30%, Malta/Oslo 15%), height-aware loss with empty guardrail, alpha 0.35 toward v9, bar head frozen. Selection only on held-out synthetic plus expanded94 macro and LOSO; never pristine, unseen31, or additions18. Expanded94 partly development-set. Honest cells are mixed at noise level, see below.

Bar DP: the old totals DP scored the bar pair as log q(a) + log q(-b) from one signed bar distribution, reading sign uncertainty as both sides present. Candidate scores log q(a-b) minus 2.0 per matched pair. Synthetic fresh held-out exact 202 to 227/700 id, 140 to 163/700 jitter, empty FP 154 to 24 and 172 to 34 per 767. Real all170 auto bar empty FP 13 to 6, bar nonzero 17/42 to 15/42. Decode only, no retraining.

Data: Africa Open sign refuted and corrected. qmzJObOuKb4 iter9 labels were sign inverted; green is the lighter set (median Y709 158-168 vs orange 93-110 across both Africa streams), points flipped, 2 frames replaced. Iter9 pristine14 pooled metrics including qmzJObOuKb4 are superseded. Four new pristine sources, 13 labeled, 18 quarantined; first evaluation frozen v9 manual exact 1/13 per-point 70.2% corrections 7.62, auto 0/13 64.7% 8.77, bar nonzero 2/5 manual 3/5 auto. Belgrade grey/brown close pair mass sign flips, Arabian weak, Cyprus strong. Labeled set now 170 frames, 37 sources, 194 quarantined, frames local only.

Corners: all quad refinement variants rejected; keep iter9 reranker rectangle plus side-snap for portrait handheld review initialization only. Catastrophic gate adopted as decline/warn only (margin, predicted error, consensus, dispersion); never auto-accept. Corner set enlarged n=10 to n=14, reranker mean 137.9px median 130.2, 8/14 catastrophic, gate declined all 8 catastrophic and all 4 new landscape tilted frames. Rect vs quad gate still unvalidated on real tilt beyond n=3.

Flags: v9 thresholds re-derived LOSO on expanded94 only (development-set): auto priority 0.49, needs-check 0.79; manual 0.52/0.77. Frozen transfer unseen31 combined recall 91.5%, residual 0.48/board, exact-after-flagged-correction 21/31. No safe acceptance rule; decline 100% at 0.6, confident-wrong 0. V9 underconfident at T=1.12; do not display numeric confidence; T change only bundled with threshold re-derivation.

Combined, decline 0.6, decline 100% and confident-wrong 0 everywhere. V10 plus bar DP vs v9 old DP:
- Expanded94 auto exact 11/94 vs 10/94, per-point 77.9% vs 77.8%, corrections 5.41 vs 5.45, occupied 64.8% vs 64.5%, empty 91.6% vs 91.8%, bar nonzero 9/19 vs 10/19, bar FP 1 vs 3. Manual exact 11/94 both, per-point 81.2% vs 80.7%, corrections 4.64 vs 4.78, occupied 66.8% vs 65.7%, bar FP 0 vs 2.
- Unseen31 auto exact 1/31 vs 2/31, per-point 77.2% vs 77.6%, corrections 5.74 vs 5.68, bar FP 2 vs 3. Manual exact 2/31 both, per-point 78.4% vs 78.1%.
- Additions18 auto exact 1/18 vs 0/18, per-point 72.2% vs 72.7%, corrections 7.06 vs 7.11, bar FP 2 vs 5. Manual exact 1/18 both, per-point 77.5% vs 75.0%, corrections 5.67 vs 6.28.
- Pristine14 iter9 corrected auto exact 2/14 both, per-point 82.7% both, corrections 4.36 both, bar nonzero 0/3. Manual exact 0/14, per-point 69.0% vs 68.5%.
- Pristine13 iter10 auto exact 0/13 both, per-point 65.4% vs 64.7%, corrections 8.62 vs 8.77, bar nonzero 2/5 vs 3/5, bar FP 1 vs 2. Manual exact 0/13 vs 1/13, per-point 71.8% vs 70.2%, corrections 7.31 vs 7.62.
- All170 auto exact 15/170 vs 14/170, per-point 76.6% both, corrections 5.81 vs 5.83, occupied 63.1% both, bar nonzero 15/42 vs 17/42, bar FP 6 vs 13. Manual exact 14/170 vs 15/170, per-point 78.6% vs 77.8%, corrections 5.35 vs 5.55, occupied 63.1% vs 61.9%, bar FP 7 vs 11.

Target bar far from met. Occupied accuracy, close color pairs (Belgrade grey/brown, red/black), handheld corners, and bar nonzero recall remain the blockers. Mandatory review essential. Synthetic numbers are not real-photo accuracy.
