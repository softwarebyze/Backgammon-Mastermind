# Iteration 12 combined results (2026-12-12)

Candidate is now v10 point head plus retrained bar head F2e2a275
plus single-observation bar DP gamma 2.0, adopted after the
coordinator honest-cell check on all196. V12 point-head training
candidates were rejected on the pre-registered exact guardrail and
honest cells were not spent on them. Mandatory review retained,
decline 100% at 0.6 on real cells, confident-wrong 0 on real cells.
Expanded94 is partly development-set; every expanded94 number is a
development-set number. Synthetic numbers are not real-photo
accuracy. Base feat/offline-board-import moved to b22a81f (angled
board alignment) during this iteration; not yet evaluated here and
not assumed to solve handheld corners. Our branch head before this
push was 9e621ac.

## Bar head F2e2a275 (adopted)

Fixed mix empty 44.7%, heights 4-5 9.4%, alpha 0.275 toward
trained (0.725 toward frozen v10; preregistration followed iter11
source documents and flagged the alpha-direction reading before
training). Selection synthetic plus expanded94 macro/LOSO only.
Synthetic pooled nonzero 531 to 539/1244, empty FP 56 to 41/1556,
exact 427 to 434/1400; confirmation seed nonzero 526 to 531/1268,
FP 57 to 53/1532. Caveat: synthetic confident-wrong 2 to 5/1400
selection and 0 to 4 confirmation, decline 99.8 to 99.4%.

Coordinator honest check all196 (pristine25 candidate not
evaluated, preserving first-eval honesty): auto exact 17/196 both,
per-point 76.3% both, corrections 5.87 to 5.86, occupied 61.9%
both, bar nonzero 16/46 to 17/46, bar FP 7 to 5; manual exact
16/196 both, per-point 78.7 to 78.6%, corrections 5.33 both, bar
nonzero 15/46 both, FP 10 to 8. Expanded94 auto (development-set)
exact 11/94 both, bar nonzero 9/19 to 10/19, FP 1 to 0. Pristine13
and pristine22 unchanged auto; unseen31 and additions18 auto exact
unchanged with FP same or down. Adopted on synthetic plus honest
bar gains with no exact or confident-wrong regression on real
cells; synthetic confident-wrong rise stays a flagged risk and
mandatory review stays.

## Point-head training (rejected)

Exact-board protection (teacher-exact replay weighting plus anchor
distillation variant) with close-pair mix lowered to 13%: synthetic
exact held or rose, but expanded94 auto exact (development-set)
6-8/94 for all 8 candidates vs v10 11/94, breaching the at least
10/94 guardrail. Best Ee2a50 auto per-point 78.0 vs 77.9,
corrections 5.39 vs 5.41, macro below v10. Tradeoff measured:
iter11 close 30% macro up exact 5-6/94; v12 close 13% plus
protection macro down exact 6-8/94. Next lever is auto-corner
tall-stack height robustness and corner quality, not more of the
same mix. Bar head frozen byte-equal in train candidates.

## Data (merged)

Five new pristine sources, 25 labeled, 27 quarantined: Venice,
France, Gibraltar, Bucharest, London (tilted wide-angle, manual
quad, all reconcile 15/15). Frozen first evaluation v10 plus bar
DP: manual exact 4/25 per-point 78.2% corrections 5.36 occupied
62.1% bar nonzero 1/4 FP 0; auto exact 4/25, 74.0%, 6.44, occupied
56.8%, bar 0/4 FP 1. Honest first-eval cells; training must not use
these sources. Corners worker added 5 quarantined Wikimedia frames,
zero guessed labels. Totals now 221 labeled, 51 sources, 262
quarantined. All221 v10 baseline by combining all196 and
pristine25: auto exact 21/221, manual exact 20/221. Candidate
all221 not computed, to keep pristine25 honest for the next bar or
point candidate check.

## Corners (manual default spec, multi-rotation rejected)

Product flow: landscape, end-on, and diagonal route to manual
corners by default even if the gate accepts; portrait may prefill
with confirm; gate decline routes to neutral inset quad.
Retrospective n=34: 0 catastrophic prefilled, 0 unflagged. Case-board
simulation 96 scenes: diagonal catastrophic 10-12/12, oracle
rectangle also catastrophic, gate accepted 1 catastrophic diagonal
in sim, so gate accept must not override manual default.
Multi-rotation reranker rejected on real held-out diagonal and
end-on. Tilted downstream remains n=7.

## Integration and flags

V10 plus bar DP flag thresholds re-derived LOSO on expanded94
(development-set): auto priority 0.47 needs-check 0.79, manual
0.48/0.77. Honest check-only cells: unseen31 auto combined recall
91.0% residual 0.52/board exact-after-perfect-flagged-correction
21/31; pristine22 recall 97.4% residual 0.14 exact-after 19/22
while reader exact stays 2/22. No safe acceptance, do not display
numeric confidence. Preview not rebuilt because needs-check
unchanged and combined flags identical; phone notes updated with
manual-corner default. Patch proposal updated, still unapplied and
uncompiled, repo execution blocked; rebase check against b22a81f
required before applying.

## Bar status

Target bar not met. Best candidate all196 auto exact 17/196
(8.7%), per-point 76.3%, corrections 5.86, occupied 61.9%, bar
nonzero 17/46, FP 5, decline 100%, confident-wrong 0. Pristine25
first eval auto exact 4/25, per-point 74.0%, corrections 6.44.
Far from 75-90% exact, 98% per-point, at most 1 correction.
