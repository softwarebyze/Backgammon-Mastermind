# Iteration 13 combined results (2026-12-12)

Candidate is now v13 B1e2a20 point head plus bar head F2e2a275 plus
single-observation bar DP gamma 2.0 plus bar margin decline tau
0.55, adopted after the coordinator honest-cell check. Mandatory
review retained, decline 100% on every real cell, confident-wrong 0
on real cells. Expanded94 is partly development-set; every
expanded94 number is a development-set number. Synthetic numbers
are not real-photo accuracy. Base feat/offline-board-import is at
b22a81f; loop branch was 13 ahead and 3 behind at iteration start.
No rebase done.

## Point head B1e2a20 (adopted)

Board-level soft-exact loss lambda 1.5, teacher-exact replay,
lower LR, alpha 0.2, tall-stack jitter robustness, Gibraltar-like
red-on-grey and London-like tilt synthetic themes. Selection
held-out synthetic plus expanded94 macro/LOSO only. Guardrail
expanded94 auto exact at least 10/94 (development-set) passed at
11/94, synthetic confident-wrong pooled 30 vs 32. Coordinator
honest check: all196 auto exact 17/196 both, per-point 76.3 to
76.7%, corrections 5.86 to 5.76, occupied 61.9 to 62.7%, bar
17/46 FP 5 both; manual exact 16 to 17/196, per-point 78.6 to
78.9%, corrections 5.33 to 5.26. Pristine25 frozen candidate,
evaluated once per iter12 plan: auto exact 4/25 both, per-point
74.0 to 74.2%, corrections 6.44 to 6.40; manual exact 4 to 3/25,
per-point 78.2% both. All221 auto exact 21/221 both, per-point
76.1 to 76.4%, corrections 5.92 to 5.83. Gains are small; target
bar still far away.

## Bar margin tau 0.55 (adopted, coordinator waiver recorded)

Synthetic confident-wrong selection 5 to 1/1400, confirmation 4 to
0/1400, exact, nonzero recall and FP unchanged, decline 99.36 to
99.93% selection and 98.64 to 100% confirmation. The bar worker
preregistration also had a self-imposed accepted-exact floor that
no confident-wrong fix could pass and that exceeded the v10
baseline itself; coordinator waived that floor because mandatory
review is retained and real decline is already 100%. Tau is an
acceptance gate only, bar-flag rate near universal, not a review
prioritization signal and not an accuracy improvement. Decoded
boards identical by construction; real exact, bar and FP unchanged
in the honest check above.

## Base b22a81f angled alignment (adopt as candidate, not default)

Base moved three commits, 21 files, not one: stack-scan, strip CNN
point reader, then rim-grid angled alignment for square or
portrait-ish side-on boards only. Synthetic tilt exact claim 228 to
339/1008 is a development-set regression suite, synthetic not real
accuracy; incorrect drafts still 554. Standalone port check on real
corner set returned 9/80 runs with no gain claimed; synthetic
landscape side-on returns improved 12.4 vs 23.1 px, synthetic only.
Keep manual-default routing for landscape, diagonal and end-on.
RimGrid is a candidate and gate feature behind per-corner
confirmation, never auto-accept, complete-read acceptance must
never skip review or bar confirmation. Rebase textual risk low
(zero file overlap, loop added 300 files under scripts/board-vision
only), semantic risk medium from reader and calibration drift. No
rebase done; patch proposal still applies conceptually, thresholds
must be re-derived for new base reader paths.

## Data (merged)

Five new pristine sources, 38 labeled, 44 quarantined, plus two
quarantined-only sources (NY red-on-grey sign ambiguous, Sochi
tilted unreconcilable). Totals now 259 labeled, 56 sources, 306
quarantined. Frozen first evaluation with prior candidate v10 plus
bar F2: manual exact 1/38, per-point 69.4%, corrections 7.55,
occupied 50.5%, bar 2/8 FP 2; auto exact 0/38, 68.1%, 7.79,
occupied 49.5%, bar 4/8 FP 1, decline 100%, confident-wrong 0.
New sources are honest-check only, not training or selection;
candidate was not re-evaluated on pristine38. Newcastle tilt manual
occupied 69.2% vs auto per-point collapse 44.4% shows corner
detection on diagonal club boards is the bottleneck. Turkish
shadow and FM dark wood occupied accuracy 36.3% and 28.3% manual.

## Integration and flags

Manual-by-default corner stage prototype with six routing
scenarios, draggable handles, validity checks, warn blocking until
confirmed, bar escalation note with no numeric confidence. Flag
thresholds re-derived LOSO expanded94 (development-set): auto
priority 0.48 needs-check 0.79, manual 0.48/0.77; bar escalation
cut manual 0.38 auto 0.35 (development-set). Honest check-only
unseen31 manual combined recall 93.5% residual 0.35/board
exact-after 24/31; pristine22 manual recall 99.1% residual 0.05
exact-after 21/22. No safe acceptance. Preview verified by JS
check and DOM-stub harness, no screenshot available. Patch
proposal unapplied and uncompiled, b22a81f dependency noted.

## Bar status

Target bar not met. Candidate all221 auto exact 21/221 (9.5%),
per-point 76.4%, corrections 5.83, occupied 62.1%, bar 17/50,
FP 6, decline 100%, confident-wrong 0. Pristine38 first eval auto
exact 0/38, per-point 68.1%, corrections 7.79. Far from 75-90%
exact, 98% per-point, at most 1 correction.
