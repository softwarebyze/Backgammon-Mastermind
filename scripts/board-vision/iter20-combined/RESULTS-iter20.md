# Iteration 20 combined results (2026-12-12)

Candidate remains v14 G36e1a10 point head plus bar head F2e2a275
frozen byte-equal plus bar DP gamma 2.0 plus bar margin tau 0.55.
All 9 pre-registered exact-protecting ensemble candidates were
rejected on selection guardrails, so no candidate was honest
checked and v14 is kept. Mandatory review retained, decline
100% on every real cell measured, confident-wrong 0. Expanded94
numbers are development-set numbers. Synthetic numbers are not
real-photo accuracy. All221 was not re-scored for any candidate
and remains spent for the iter19 E10 comparison. Japan remains
sign-ambiguous and excluded from sign-sensitive training and
selection; no Japan source was touched in iter20 data.

## Ensemble (all 9 rejected, v14 kept)

Pre-registered before any iter20 scoring in
iter20-coord/PREREGISTRATION-iter20.md: geometric ensembles of
v14 with iter19 D4 at D4 weights 0.15, 0.25, 0.35 (below E10
weight 0.40), plus exact-protection gates that let the ensemble
replace v14 per strip only when untempered v14 top-class
probability is below 0.85 or below 0.70. Selection only on
fresh-seed held-out synthetic (seed0s 2010900 family, disjoint
from iter19) plus expanded94 macro and LOSO (development-set).
Guardrails included expanded94 auto exact at least 11/94
(development-set), synthetic confident-wrong pooled at most
same-set v14 baseline (stricter than iter19), bar byte-equal,
decline 100% retained.

Every candidate gained score over same-run v14 (best G35g70
plus 0.0094, G35 and G35g85 plus 0.0091) and kept expanded94
auto exact 11/94 (development-set), but every candidate failed
at least one guardrail: G35 and G35g85 failed only synthetic
general empty (drop 0.0060 versus allowed 0.0050); G35g70 also
failed synthetic confident-wrong pooled 48 versus v14 46;
G25 family failed macro and occupied bands (development-set);
G15 family failed macro band only (development-set, macro
occupied drop 0.0030 versus allowed 0.0020). Gating at 0.85
changed no synthetic argmax metric; gating at 0.70 raised
synthetic confident-wrong at every weight. Per the
pre-registration, reject all, keep v14, spend no honest cell.
Ensemble diversity still helps per-point and synthetic slices
(G35 expanded94 auto per-point 79.3 versus 78.4 development-set,
corrections 5.07 versus 5.28 development-set), but at 2.48x
float16 bundle it has now failed exact or guardrail discipline
in two consecutive pre-registered attempts. Bar arrays verified
byte-equal, sha256
287be1e4b0c501f96bf4adbc2fb5dba2b0cbb83b00ed7a8d5de9b3307a99c52c.

## Data (merged, honest-check only)

Six new labeled pristine sources plus one fully quarantined
source, no manifest overlap. Added 24 labeled, 23 quarantined,
merged by coordinator with iter19 backups of checkpoint,
manifest, and labels. Totals now 431 labeled, 99 labeled
sources, 507 quarantined, frames local only. Sign verified
positive lighter on all 6 labeled sources, none flipped, none
ambiguous; the quarantined Istanbul source sign was not
asserted. Frozen v14 scored exactly once on the new 24,
manual and auto corners, after labels froze (md5
83f2e1abee26febdca100efa5a09dbc6): manual exact 3/24,
per-point 81.8%, corrections 4.58, occupied 66.6%, empty
96.9%, bar nonzero 3/6 FP 2; auto exact 2/24, per-point
80.6%, corrections 4.96, occupied 70.0%, empty 91.0%, bar
nonzero 3/6 FP 4; decline 100%, confident-wrong 0 both.
This set skews clearer than iter17 to iter19 pristine sets
(two sources above 94% per-point manual), so do not read it as
a candidate improvement; candidate is unchanged. Honest-check
only, now spent for candidate comparison, never training or
selection. No ensemble candidate was scored on it.

## Diagnosis: blue-gray vs black collapse

Descriptive re-aggregation of existing v14 per-frame files plus
synthetic luminance sweep, no new real scoring. On
4UruOwdoyu8 blue-gray/black manual: occupied 7/49 (14.3%),
empty 47/47, positive blue-gray 4/29, negative black 3/20,
occupied-to-empty 36/49, sign flips 0/49. Both sets vanish
into empty and DP dumps mass to borne-off; it is not sign
confusion and not corners (auto similar). It replicates on
iter18 light blue-gray/black (occupied 5/39); blue-gray family
pooled occupied 12/88. Positive luminance is the lever:
pooled pristine positive Y below 130 occupied 26.7% versus
61 to 63% at higher Y; synthetic sweep positive accuracy rises
26.7% at Y85 to 50.7% at Y113 to 96.0% at Y220, direction
reproduced, magnitude not (synthetic Y113 occupied 61.4%
versus real 14.3%). Root cause candidate: the renderer
checker-pair sampler enforces positive Y 98 to 252, gap at
least 50, and rejects checker colors near point colors,
systematically excluding point-matched mid-luminance positives.
Proposed future fix, pre-register before use: a
midlum_positive_dark_pair renderer family inside the existing
15 to 18% hard cap at 4 to 6% of rows, positive Y 75 to 140,
negative Y 15 to 60, point colors matching checker sets in
half of rows, with fresh-seed family-slice and expanded94
exact guardrails (development-set). Details in
iter20-diagnosis.

## Same-221 evaluation

Candidate unchanged and all221 not re-run in iter20. Carried
v14 cells: auto exact 21/221, per-point 76.6%, corrections
5.79, occupied 62.4%, bar nonzero 17/50 FP 6, decline 100%,
confident-wrong 0; manual exact 21/221, per-point 79.0%.

Target bar far from met: 90% clear and 75% overall exact, 98%
per-point, at most 1 correction, versus 21/221 exact, 76.6%
per-point, 5.79 corrections on all221. Mandatory review
essential. Details: iter20-coord, iter20-ensemble, iter20-data,
iter20-diagnosis, iter20-combined under scripts/board-vision/.
