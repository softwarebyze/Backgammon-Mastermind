# Iteration 11 combined results (2026-12-12)

No model change adopted. V10 plus single-observation bar DP remains the
candidate. V11 close-pair training candidates were rejected on the
pre-registered expanded94 auto exact guardrail and honest cells were
not spent on them. Bar C_dy shift averaging was not adopted after the
coordinator honest-cell check: auto gains were tiny and pristine13
auto regressed. Mandatory review retained, decline 100%,
confident-wrong 0 everywhere. Expanded94 is partly development-set;
every expanded94 number is a development-set number. Synthetic
numbers are not real-photo accuracy.

## Training (worker 1, rejected)

Sign-aware close-pair themes (Belgrade grey/brown, Malta red-on-red,
Oslo pale grey, Africa green/orange green positive, red/black,
mint/grey) plus auxiliary sign loss. Best Se1a35 vs v10: synthetic
general jitter per-point 88.2 vs 87.8, close-pair jitter 78.9 vs
78.2, flips down, empty up everywhere, expanded94 auto per-point
78.5 vs 77.9, occupied 65.5 vs 64.8, macro occupied 61.0 vs 58.9,
green/orange occupied 48.3 to 65.5. But expanded94 auto exact
6/94 vs 11/94, all 8 candidates 5-6/94, guardrail at least 10
failed. Manual exact improved 12/94 vs 11/94. Post-hoc alpha 0.15
still 7-8/94. Next: exact-board protection (DP-aware or board-level
loss, exact-board replay) before stronger close-pair training.
Bar head frozen byte-equal in all candidates.

## Bar (worker 2, C_dy not adopted)

C_dy averages raw signed bar q over both crops and feature-grid row
shifts -2/0/+2. Selection synthetic plus expanded94 macro/LOSO:
expanded94 auto bar nonzero 9/19 to 10/19 FP 1 to 0, manual 8/19
to 10/19 FP 0, synthetic nonzero 551 to 558/1210 FP 59 to 58/1590.
Below pre-registered gain threshold. Coordinator honest check:
all170 auto exact 15/170 both, per-point 76.6 both, corrections
5.81 both, bar nonzero 15/42 to 16/42, FP 6 both; all196 auto
exact 17/196 both, 76.3 both, 5.87 both, bar nonzero 16/46 to
17/46, FP 7 both. But pristine13 auto bar nonzero 2/5 to 1/5,
FP 1 to 3, corrections 8.62 to 8.92, and manual all196 FP 10 to
12. Mixed at noise level with an honest-cell FP return, so not
adopted as default. Trained bar heads rejected: large expanded94
development gains but synthetic empty FP returned in every
candidate. Next: fix bar training mix (empty about 45%, more
height 4-5, empty guardrail, alpha 0.2-0.35 pre-registered).

## Data (worker 4, merged)

Five new pristine sources, 22 labeled, 20 quarantined: Atlanta,
Cherry Blossom, Boston, Oasis, Merit. Sign verified by luminance,
no close pair. Frozen first evaluation v10 plus bar DP: manual
exact 2/22 per-point 80.3 corrections 4.86 occupied 61.8 bar
nonzero 1/4 FP 0; auto 2/22, 78.6, 5.27, occupied 58.5, bar 1/4
FP 0. Honest first-eval cells. No corner refits or label
corrections proposed; Belgrade/Arabian corners sound, weakness is
color/height reading.

## Corners (worker 3, gate confirmed decline-only)

20 new tilted/handheld corner-labeled frames, distinct sources,
10 dev 10 held-out split by source before detector runs; enlarged
corner set n=34; 4 new exact position labels, tilted downstream
n=7. Reranker catastrophic 15/20 new, 8/10 held-out; diagonal
8/8 catastrophic. Frozen gate declined 20/20 new including all
catastrophic; enlarged catastrophic declined 23/23, none accepted.
Downstream tilted n=7 per-point manual 76.2, reranker 63.7, quad
64.3, rect-quad gate 64.9, exact 1/7 reranker only. Quad
refinement and rect-quad gate change rejected again, now with
held-out evidence. Manual corners by default for landscape,
end-on, and diagonal; reranker portrait initialization only.

## Integration and preview (worker 5)

Standalone phone preview harness built in iter11-integration:
preview-iter11.html, self-contained, honest metrics labeled
development-set vs honest, decline 100% and target-not-met
warnings, tap-to-correct review mock with priority/needs-check
flags, missing-checker warning, mandatory confirm and on-roll
gate, no numeric confidence. Patch proposal for BoardObservation
confidence channel and review-flags.ts is unapplied and uncompiled;
repo execution still blocked (no node_modules, install pulls Expo
deps and bgsage preinstall). Thresholds must be re-derived for
v10 plus bar DP before app use. Not ready to test for accuracy;
preview is for review-flow feedback only.

## Combined metrics, v10 plus bar DP, decline 0.6

Exact all 24 points plus both bar. Decline 100% and
confident-wrong 0 in every cell.
- Expanded94 (development-set) auto exact 11/94, per-point 77.9,
  corrections 5.41, occupied 64.8, empty 91.6, bar nonzero 9/19,
  FP 1. Manual 11/94, 81.2, 4.64, occupied 66.8, bar 8/19, FP 0.
- Unseen31 auto 1/31, 77.2, 5.74, bar 2/8, FP 2. Manual 2/31,
  78.4, 5.45, bar 2/8, FP 2.
- Additions18 auto 1/18, 72.2, 7.06, bar 2/7, FP 2. Manual 1/18,
  77.5, 5.67, bar 3/7, FP 1.
- Pristine14 corrected auto 2/14, 82.7, 4.36, bar 0/3, FP 0.
- Pristine13 iter10 auto 0/13, 65.4, 8.62, occupied 44.4, bar
  2/5, FP 1. Manual 0/13, 71.8, 7.31, bar 1/5, FP 3.
- Pristine22 iter11 first eval auto 2/22, 78.6, 5.27, occupied
  58.5, bar 1/4, FP 0. Manual 2/22, 80.3, 4.86, bar 1/4, FP 0.
- Tilted4 iter11 manual 0/4, 75.0, 6.75, bar FP 3; auto corners
  0/4, 51.0, 12.00. Auto corners catastrophic on tilted photos,
  gate must route to manual corners.
- All170 old auto 15/170, 76.6, 5.81, occupied 63.1, bar 15/42,
  FP 6. Manual 14/170, 78.6, 5.35, bar 14/42, FP 7.
- All196 auto 17/196, 76.3, 5.87, occupied 61.9, empty 91.3, bar
  nonzero 16/46, FP 7. Manual 16/196, 78.7, 5.33, occupied 62.8,
  bar 15/46, FP 10.

Labeled set now 196 frames, 46 sources, 230 quarantined, frames
local only, never committed. Target bar far from met: exact,
per-point, corrections, occupied, bar recall, and handheld
corners all remain blockers. Mandatory review essential.
