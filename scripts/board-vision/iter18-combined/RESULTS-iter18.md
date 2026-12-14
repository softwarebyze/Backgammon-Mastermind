# Iteration 18 combined results (2026-12-12)

Candidate remains v14 G36e1a10 point head plus bar head F2e2a275
frozen plus bar DP plus bar margin tau 0.55. No candidate adopted
from the from-scratch larger strip CNN or the whole-board model.
Mandatory review retained, decline 100% on every real cell,
confident-wrong 0. Expanded94 numbers are development-set numbers.
Synthetic numbers are not real-photo accuracy. Pristine22 remains
development-set for the parallel reader track. Japan remains
sign-ambiguous and excluded from sign-sensitive training and
selection.

## From-scratch larger strip CNN (all rejected, v14 kept)

Pre-registered exact guardrail: expanded94 auto exact at least
11/94 (development-set), synthetic confident-wrong relative cap,
bar head frozen byte-equal, selection held-out synthetic plus
expanded94 macro/LOSO only (development-set), honest cells not
spent. Model about 3.0x v14 point params (294,817 vs 99,529),
curriculum easy to hard, 5,600 fresh synthetic boards, hard
themes targeting dark/negative occupied, sign flips, hue-only
separation, low stacks. Best candidate C2 synthetic hard pooled
occupied 67.7% above v14 65.2%, but expanded94 auto exact 6/94
vs v14 11/94 (development-set); B 4/94 and C1 5/94
(development-set). Guardrail failed for all. Loss still falling
steeply at the CPU budget stop, so capacity versus undertraining
is confounded; a fair retry needs several times the row-passes
or faster training, pre-registered. EMA weights were lost in a
service restart and were not evaluated or adoptable.

## Whole-board context model (rejected, v14 kept)

106,898 params, 76x64 input, shared per-point heads plus 48-dim
global context, bar head, totals auxiliary, decline mechanism,
7,000 synthetic boards. Selected epoch 9 on validation only.
Held-out synthetic test exact 0/600 vs v14 180/600, per-point
63.5% vs 92.9%, corrections 9.62 vs 2.21, decline 100%,
confident-wrong 0. Expanded94 auto exact 0/94 vs v14 11/94
(development-set), per-point 58.9% vs 78.4% (development-set).
Guardrail failed. Global-context ablation helps (per-point drops
to 58.0% zeroed) but nowhere near enough. Severely undertrained
at CPU budget and 4x downsampled input; competitive version
needs far more steps, higher resolution, wider trunk, and
distillation or initialization from v14. Pristine22 and all221
were not scored for this family, no held-out claim made.

## Renderer hard themes (validated directionally, magnitude short)

Palette-only themes did not reproduce the pristine32 diagnosis
because v17 materials always draw strong outlines. New graded
faint-edge matte materials, targeted cast-shadow bands, glossy
specular, low-stack sampler, registration error, and
downscale/blur/noise/JPEG reproduce the direction: pooled hard7
synthetic occupied 57.3%, positive 64.6%, negative 50.1%,
occupied-to-empty 20.5% of occupied, flips 16.7%, decline 100%,
confident-wrong 0. Occupied-to-empty dominates in dark, cream,
cast-shadow, and dim families; flips dominate in hue
close-luminance (44.1%) and glossy maroon, matching diagnosis
mechanisms. Magnitude remains well short of pristine32
(occupied 26.2%, occupied-to-empty 42.0%, negative 13.7%).
Recommended mix: cap hard18 at 15 to 18% of rows replacing the
v17 hard chunk, disjoint seeds, combined_hard as held-out
synthetic stress first. No pristine labels used for training,
tuning, or selection.

## Data (merged, honest-check only)

Seven new pristine sources, no manifest overlap, difficulty mix
2 clear separated, 3 clear medium, 2 hard. Added 22 labeled,
30 quarantined, merged by coordinator with backups. Totals now
385 labeled, 87 labeled sources, 459 quarantined, frames local
only. Sign verified positive lighter on all 7, none ambiguous.
Frozen v14 first evaluation on new 22 only: manual exact 2/22,
per-point 69.3%, corrections 7.41, occupied 50.0%; auto exact
1/22, per-point 74.4%, corrections 6.18, occupied 58.5%;
decline 100%, confident-wrong 0. One manual corner refit flag
(GiYJP2DM2yc right edge likely too wide, auto quad suggested);
no corners changed after evaluation. Honest-check only, never
training or selection.

## Integration (weights bundle decision)

Recommendation: lazy-loaded float16 binary asset, 398,180 bytes,
decoded once on first photo-import use, session-cached; base64
lazy JS module fallback for OTA. Float16 agreement on 53 parity
boards: counts 53/53, flag tiers 0/1378 changed, decline 53/53.
Int8 rejected: saves only 196 KB over float16 but breaks parity
(counts 49/53) and flag derivation. JSON 2.76 MB stays
export/debug only. Inference 20.24 ms CPU per board standalone
on throttled VM; Hermes/device timing still owed. V14 flag cuts
were already re-derived in iteration 16 (LOSO expanded94,
development-set) and reproduced exactly; checkpoint note was
stale. Owed pre-landing check: float16 chosen-prob verification
on expanded94 itself needs local frames rerun. Preview unchanged
because candidate did not change. Patch proposal unapplied and
uncompiled-in-repo, wires behind mandatory Board/Photo review.

## Same-221 evaluation

Candidate unchanged, so all221 metrics carry from iteration 14
by construction: auto exact 21/221, per-point 76.6%,
corrections 5.79, occupied 62.4%, bar nonzero 17/50 FP 6,
decline 100%, confident-wrong 0. Manual exact 21/221,
per-point 79.0%.

Target bar far from met. Mandatory review essential.
Details: iter18-train, iter18-wholeboard, iter18-renderer,
iter18-data, iter18-integration under scripts/board-vision/.
