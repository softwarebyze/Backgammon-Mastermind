# Iteration 19 combined results (2026-12-12)

Candidate remains v14 G36e1a10 point head plus bar head F2e2a275
frozen plus bar DP plus bar margin tau 0.55. The E10 ensemble
passed every pre-registered synthetic and expanded94
development-set guardrail but was NOT adopted: coordinator
honest check on the same all221 set showed auto exact
20/221 versus v14 21/221, an exact regression, even though
per-point, corrections, and occupied improved and manual
exact rose. Mandatory review retained, decline 100% on every
real cell measured, confident-wrong 0. Expanded94 numbers are
development-set numbers. Synthetic numbers are not real-photo
accuracy. Pristine22 remains development-set for the parallel
reader track. Japan remains sign-ambiguous and excluded from
sign-sensitive training and selection.

## Ensemble training (E10 not adopted, v14 kept)

Pre-registered before candidate evaluation: geometric ensemble
candidates of v14 with continued larger models, hard17 plus
hard18 themes capped at 16% for continuation training,
expanded94 auto exact at least 11/94 development-set to adopt
in principle, synthetic confident-wrong relative cap, bar head
frozen byte-equal, selection held-out synthetic plus expanded94
macro/LOSO development-set only. Iter18 C2 was continued 4
more epochs on 3,000 fresh synthetic boards (D4, 10,000
row-passes). Standalone D4 expanded94 auto exact 8/94
development-set, still far below guardrail. E10, geometric
0.60 v14 plus 0.40 D4, passed all guardrails with score gain
plus 0.0117: expanded94 auto exact 11/94 both development-set,
per-point 78.4 to 79.6% development-set, corrections 5.28 to
5.00 development-set, occupied 65.7 to 66.3% development-set,
manual exact 11 to 12/94 development-set. Held-out synthetic
hard pooled occupied 63.1 to 64.9%, exact 18 to 28 of 320,
confident-wrong pooled 46 to 29, no synthetic slice regressed.
Synthetic is not real accuracy. E6 also passed all guardrails
at lower score and was not honest-checked, to avoid spending
another honest cell in the same iteration.

Coordinator honest check, same all221 frame set as iteration
14, run once, v14 reproduction gate passed (auto exact
21/221, per-point 76.6%; manual exact 21/221): E10 auto exact
20/221, per-point 77.8%, corrections 5.50, occupied 63.7%,
empty 92.5%, bar nonzero 17/50 FP 6, decline 100%,
confident-wrong 0, macro per-point 72.8% versus v14 71.7%.
E10 manual exact 22/221 versus v14 21/221, per-point 79.4
versus 79.0%, corrections 5.12 versus 5.24, occupied 64.5
versus 63.7%, bar 17/50 FP 5 versus 16/50 FP 7, decline
100%, confident-wrong 0. Decision: do not adopt. Auto exact
regression breaks the exact-protection rule that has bound
every iteration, and E10 costs about 2.48x float16 bundle
(about 988 KB estimated) and 2.3x forward time, with flag
thresholds and float16 parity still to re-derive. The
per-point and corrections gains show ensemble diversity is a
real lever; a future pre-registered variant must protect auto
exact on development-set and synthetic selection only, never
tuned on all221, which is now spent for E10 comparison.

## Data (merged, honest-check only)

Six new pristine sources, no manifest overlap, varied
difficulty. Added 22 labeled, 25 quarantined, merged by
coordinator with iter18 backups of checkpoint, manifest, and
labels. Totals now 407 labeled, 93 labeled sources, 484
quarantined, frames local only. Sign verified positive
lighter on all 6, none flipped. Frozen v14 first evaluation
on new 22 only: manual exact 0/22, per-point 66.9%,
corrections 8.23, occupied 42.3%, bar nonzero 3/9 FP 0;
auto exact 0/22, per-point 68.6%, corrections 7.86, occupied
46.0%, bar nonzero 2/9 FP 0; decline 100%,
confident-wrong 0. Weakest occupied 14.3% manual on a clear
separated blue-gray versus black source despite 100% empty,
and one tilted source auto corners catastrophic. Honest-check
only, never training or selection.

## Integration and corners (owed checks cleared)

Float16 expanded94 chosen-prob check PASS, all expanded94
numbers development-set: float32 reproduction gate auto exact
11/94, per-point 78.41% development-set. Float16 counts
identical 94/94 auto and 94/94 manual boards development-set,
chosen-prob max abs diff 0.00270 auto and 0.00255 manual
development-set, flag tier flips 3 auto plus 1 manual in
4,888 strip cells development-set, all within 0.0006 of a
cut, decline 100% and confident-wrong 0 both precisions
development-set. Flag cuts stand, no re-derivation; fixture
guidance refined to near-exact tiers. Hermes and device
timing still owed, no hermes binary on this VM and repo
compile still blocked.

GiYJP2DM2yc corner refit CONFIRMED as second, diagnostic
evaluation only (n=3, not selection or training): manual
exact 0/3, per-point 66.7%, corrections 8.00; auto 0/3,
93.1%, 1.67; single suggested refit quad 1/3, 97.2%, 0.67,
occupied 95.1%. All cells decline 100%, confident-wrong 0.
Manual-corners-with-prefill spec written, unapplied: detector
prefills a draggable quad, confirmation always required, read
only on confirmed corners, quad overlay in Board/Photo
review, no numeric confidence, mandatory review retained.
Expanded94 development-set manual beats auto by 3.01 points
per-point and 0.70 corrections, exact tied, so confirmed
manual corners remain the better default when the quad is
right, and prefill is a starting point only.

## Same-221 evaluation

Candidate unchanged, so all221 v14 metrics carry and were
reproduced in the E10 honest check: auto exact 21/221,
per-point 76.6%, corrections 5.79, occupied 62.4%, bar
nonzero 17/50 FP 6, decline 100%, confident-wrong 0. Manual
exact 21/221, per-point 79.0%, corrections 5.24.

Target bar far from met: 90% clear and 75% overall exact,
98% per-point, at most 1 correction, versus 21/221 exact,
76.6% per-point, 5.79 corrections. Mandatory review
essential. Details: iter19-train, iter19-data,
iter19-integration, iter19-combined under scripts/board-vision/.
