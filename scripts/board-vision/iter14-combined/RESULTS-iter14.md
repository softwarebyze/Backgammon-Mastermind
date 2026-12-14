# Iteration 14 combined results (2026-12-12)

Candidate is now v14 G36e1a10 point head plus bar head F2e2a275
frozen plus bar DP plus bar margin tau 0.55, adopted after the
coordinator honest-cell check. Mandatory review retained, decline
100% on every real cell, confident-wrong 0. Expanded94 is partly
development-set; every expanded94 number is a development-set
number. Synthetic numbers are not real-photo accuracy. Base
feat/offline-board-import tip b22a81f, merge base 89c8567, loop
branch 14 ahead and 3 behind at iteration start. No rebase done.

## Point head G36e1a10 (adopted)

Shadow and low-contrast renderer themes (Turkish blue-black, FM
dark wood, grey-brown, red-black), cast-shadow style mode,
occupied-height emphasis, geometric-mean board loss lambda_geo 36
at proper scale, epoch 1, alpha 0.1 toward trained from v13.
Selection held-out synthetic plus expanded94 macro/LOSO only,
pre-registered exact guardrail passed at the preferred level:
expanded94 auto exact 11/94 both (development-set), per-point
78.2 to 78.4%, corrections 5.33 to 5.28, occupied 65.4 to 65.7%;
manual exact 11/94 both, per-point 81.3 to 81.4%. Synthetic
shadow per-point 71.5 to 72.0%, targeted pooled exact 29 to
30/320, confident-wrong pooled 22 both. Higher alpha candidates
failed the synthetic close-pair exact guardrail, so shadow and
height emphasis captures most of the gain and board-loss credit
is weak.

Coordinator honest check, v14 vs v13: all221 auto exact 21/221
both, per-point 76.4 to 76.6%, corrections 5.83 to 5.79,
occupied 62.1 to 62.4%, bar nonzero 17/50 FP 6 both; manual
exact 20 to 21/221, per-point 78.8 to 79.0%, corrections 5.27
to 5.24, occupied 63.4 to 63.7%. All196 auto exact 17/196 both,
per-point 76.7 to 76.9%. Unseen31, pristine22, pristine25 cells
flat to slightly up, no exact regression anywhere.

Pristine38 check-only, frozen candidate v14 evaluated once,
baseline v13 not evaluated on pristine38: manual exact 1/38,
per-point 69.3%, corrections 7.58, occupied 51.0%, bar 2/8 FP 2;
auto exact 0/38, per-point 68.8%, corrections 7.63, occupied
51.6%, bar 4/8 FP 1. Prior candidate first eval was manual 1/38
69.4% and auto 0/38 68.1%, so roughly flat. Pristine38 is now
spent as an honest cell for candidate comparison.

## Corners (gate rejected, manual default unchanged)

Diagonal simulation suite, 128 scenes, candidate pool from
reranker rotations, Hough line quads, rim-grid refinement.
Frozen quad-score gate: held-out diagonal plus club accepted
1/40 at 4.6 px, catastrophic accepted 0 in that slice, but harm
controls accepted 2/16, both catastrophic (endon 298.9 px,
lowangle 121.9 px). That fails adoption. Oracle pool held-out
diagonal plus club 76.2 px mean, 4/40 catastrophic, so candidate
generation is the bottleneck and gating cannot fix it. Rim-grid
returned 1/320 held-out inits and 0/38 real diagonal inits; rim
evidence absent at detector inits on diagonal geometry. Real
diagonal development-set gate accepted 0/8. Rim-grid stays a
logged candidate-ranking feature behind per-corner confirmation
for board-filling side-on only, no accept authority. Next step
is a simulation-trained direct quad detector including diagonal,
small, and club geometry.

## Data (merged)

Seven new pristine sources, 87 frames, 30 labeled, 57
quarantined. Totals now 289 labeled, 62 labeled sources, 363
quarantined, frames local only, never committed. Sign verified
by per-checker luminance in all 6 labeled sources; closest pair
World light blue vs pink, light blue positive. Frozen first
evaluation with candidate v13: manual exact 0/30, per-point
79.3%, corrections 5.17, occupied 67.4%, bar 3/9 FP 0; auto
exact 2/30, per-point 67.2%, corrections 8.20, occupied 55.5%,
bar 2/9 FP 3. Auto collapse on German portrait orientation
(per-point 21.7%) and Vancouver fisheye (43.8%). Stockholm
manual per-point 91.1% strongest. New sources are honest-check
only, never training, tuning, or selection.

## Base and rebase plan (no rebase)

Verified via ghapi: base tip b22a81f, loop head 43c6c00 at
iteration start, diverged 14 ahead 3 behind, merge base 89c8567.
Tree-level three-way classification: 21 files changed only on
base side, 346 only on loop side, 0 both, 0 conflicts; commit
replay also conflict-free. Recommendation: merge b22a81f into
the loop branch (one merge commit, preserves loop SHAs and
checkpoint citations, no force push) over true rebase, coordinator
or Zachary decision. Semantic risk medium: four new reader paths,
completeRead acceptance must never suppress flags, bar
confirmation, or mandatory review. Thresholds are candidate-only
and do not transfer to base reader paths; re-derivation plan is
per reader path, LOSO, synthetic plus expanded94 macro/LOSO only
(development-set), never pristine or new sources. Repo execution
still blocked: no node_modules, pnpm absent, install runs scripts
from execution-risk-flagged content.

## Flags and integration (thresholds changed, preview rebuilt)

LOSO on expanded94 (development-set): manual priority 0.48 to
0.52, needs-check 0.77 to 0.78; auto priority 0.48 to 0.49,
needs-check 0.79 unchanged; bar escalation cuts unchanged.
Tau 0.55 and decline 0.6 confirmed, no safe acceptance. Frozen
new cuts check-only: manual unseen31 combined recall 94.0%,
residual 0.32 per board, exact-after 25/31; manual all221
combined recall 91.2%, residual 0.47. Needs-check is not a 90%
guarantee on new mixes. Preview-iter14 and phone test rebuilt,
manual-corner default, mandatory review, no numeric confidence,
honest metrics labeled. Patch proposal still unapplied and
uncompiled, threshold constants in it now superseded.

Target bar far from met: all221 auto exact 21/221, per-point
76.6%, corrections 5.79, occupied 62.4%, bar nonzero 17/50,
decline 100%. Pristine38 auto exact 0/38, new pristine30 manual
exact 0/30. Mandatory review essential.

Details: iter14-train, iter14-corners, iter14-data, iter14-base,
iter14-integration under scripts/board-vision/.
