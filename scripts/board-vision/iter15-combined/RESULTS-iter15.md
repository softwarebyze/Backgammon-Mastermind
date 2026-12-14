# Iteration 15 combined results (2026-12-12)

Candidate remains v14 G36e1a10 point head plus bar head F2e2a275
frozen plus bar DP plus bar margin tau 0.55. No v15 candidate
adopted. Mandatory review retained, decline 100% on every real
cell, confident-wrong 0. Expanded94 numbers are development-set
numbers. Synthetic numbers are not real-photo accuracy.

## Base merge (done, base into loop only)

Merged base tip b22a81f into feat/board-vision-sim-loop via the
GitHub merges API as f44a41346c51b5251d8714ed4308d86b148f55d0,
parents e199de9 and b22a81f. PR #408 remains open and draft,
ahead 16 behind 0, diff 402 added files all under
scripts/board-vision, 0 deletions. Merged tree verified exactly
base plus loop additions; all 21 base-delta files present with
blob SHAs identical to base, including the rim-grid path.
PR #408 was not merged into base.

## Training (all 36 candidates rejected, v14 kept)

Stronger shadow style and themes, close-pair chunk, longer
lower-rate schedule, lambda_geo 36/72 and teacher-exact replay
arms, alpha 0.05 to 0.20. Selection held-out synthetic plus
expanded94 macro/LOSO only (development-set); pristine and
all221 never used. Every candidate fails the pre-registered
expanded94 auto exact guardrail: best 10/94 vs v14 11/94
(development-set), even at alpha 0.05. Synthetic gains do not
transfer; best synthetic scorer has expanded94 auto exact 7/94
(development-set) and synthetic confident-wrong 23 vs bar 22.
Manual corners improve under the same weights, so the
regression is auto-corner specific. Bar head byte-equal in
36/36. Next lever: milder shadow, shadow themes without the
cast-shadow style change, auto-corner strip distribution.

## Corners (direct quad detector rejected as prefill)

Simulation-trained heatmap quad detector, pre-registered bar,
gate frozen on dev. Held-out sim target pooled n=1200: ungated
mean 12.7 eq px, catastrophic 5/1200; gated accept 956/1200,
accepted mean 11.0, accepted catastrophic 0. Harm controls
1/600 false accept (partial board), which fails the exactly-0
harm count, so rejected. Real development-set check-only
n=20: accept 0/20, ungated mean 247.2 eq px, diagonal 8/8
catastrophic. Sim candidate generation is solved; sim-to-real
gap is the blocker. Manual default unchanged.

## Data (merged, honest-check only)

Six new pristine sources, 55 frames local only, 32 labeled,
23 quarantined. Totals now 321 labeled, 68 labeled sources,
386 quarantined. Sign verified all six, Cyprus and Japan
sign-ambiguous by luminance and flagged. Frozen v14 first
evaluation: manual exact 0/32, per-point 59.5%, corrections
9.94, occupied 26.2%, bar 0/3 FP 4; auto exact 0/32,
per-point 60.7%, corrections 9.59, occupied 28.6%, bar 0/3
FP 2. Decline 100%, confident-wrong 0. New sources are
honest-check only, never training, tuning, or selection.

## Thresholds and integration (unchanged)

No threshold changed. Candidate-only decline 0.6, tau 0.55
gate only; flag cuts manual 0.52/0.78, auto 0.49/0.79 are
LOSO expanded94 development-set numbers. Base reader paths
have no loop threshold and no accept authority; rim-grid stays
side-on behind confirmation. Tau check on iter14 per-frame
outputs: expanded94 tau alone accepts 0/94 both modes
(development-set); all221 auto tau alone accepts 4/221, all
wrong. Flag re-derivation for v14 still owed; preview
unchanged and still shows v13 examples. Repo execution,
TypeScript port, and integration remain blocked.

## Same-221 evaluation

Candidate unchanged, so all221 metrics carry from iteration 14
by construction: auto exact 21/221, per-point 76.6%,
corrections 5.79, occupied 62.4%, bar nonzero 17/50 FP 6,
decline 100%, confident-wrong 0. Manual exact 21/221,
per-point 79.0%.

Target bar far from met. Mandatory review essential.
Details: iter15-train, iter15-corners, iter15-data,
iter15-integration under scripts/board-vision/.
