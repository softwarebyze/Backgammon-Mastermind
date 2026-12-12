# Iteration 14 corners preregistration, written before any iter14 run

No em dashes. Manual-corner default routing unchanged. Mandatory
Board/Photo review and per-corner confirmation retained for every
accepted candidate. Nothing here authorizes auto corners as a
default, a merge, a push, or a message to Zachary. Downloaded
frames local only, never committed. Pristine38 and new iter14
sources are not read, not tuned on, and not evaluated here.

## Question

Can diagonal club-style boards get a safe corner candidate, meaning
a candidate quad plus a gate that accepts only when confident and
declines to neutral manual placement otherwise, using rim-grid
diagnostics as one verification feature behind per-corner
confirmation? Prior state: iter11 diagonal real 8/8 catastrophic
for the axis-aligned reranker, gate declined 23/23 catastrophic on
the enlarged real set; iter12 sim diagonal25 10/12 and diagonal45
12/12 catastrophic, gate accepted 1 catastrophic diagonal45 and 1
low-angle scene, multi-rotation selection by predicted error
rejected on real held-out frames; iter13 rim-grid is side-on only,
adopted as candidate or gate feature behind confirmation, rejected
as default, and mostly declined on real landscape frames.

## Simulation set, generated fresh

Renderer: iter9 sim_corners case-board renderer with iter14 target
quads in gen_candidates_iter14.py. Variants: diag15, diag28,
diag42, diag_small (small diagonal street board), club_persp
(board-filling tilted perspective, far edge 0.68 to 0.85 of near,
rotation 4 to 10 degrees), sideon control, endon harm control,
lowangle harm control. Dev split seeds 1400000+, held-out split
seeds 1500000+, disjoint. Held-out diagonal rotation bases are
shifted by plus 3 degrees so held-out is not the identical
parameter grid. n=12 per variant per split, 192 scenes. Synthetic
numbers are not real accuracy. Corner error is mean per-corner px
minimized over perimeter rotations, matching iter11 to iter13,
plus ordered error and best rotation offset because a rotated
assignment would rotate the read position. Catastrophic is
rotation-min error over 100 px at sim scale. Good is under 50 px.

## Candidate generation, frozen

Per scene or frame, the same pool:
1. Reranker picks at image rotations -36, -18, 0, 18, 36 degrees
   (frozen iter9 reranker, corners mapped back). The 0 degree pick
   is the existing detector baseline. Iter12 multi-rotation
   selection by lowest predicted error is a baseline only, already
   rejected on real frames, not re-adopted whatever sim says.
2. Rim-grid refinement (iter13 standalone port of base b22a81f,
   thresholds unchanged) initialized from each rotation pick.
3. Line-pair quad fits: Hough long-line candidates, quads from two
   line pairs, scored by perimeter edge support, top 3 kept.
4. Rim-grid refinement initialized from each line quad.
Every candidate records geometry, reranker predicted error and
gate features where applicable, and rim diagnostics of its own
initialization (rim count, hinge axis score, reject reason,
refined quad, displacement from init to refined). Refined
candidates also get a second rim pass from the refined quad.

## Gate family and selection rule, frozen before running

A candidate init is rim-verified at thresholds (D, A) if rim-grid
refinement from it returns a quad, displacement from init to
refined is at most D px, and hinge axis score is at least A. The
selected quad is the refined quad of the verified init with the
smallest displacement, tie broken by higher axis score. The gate
accepts the selected quad for per-corner confirmation prefill, or
declines to neutral manual placement if no init is verified.
Grid: D in 15, 25, 40, 60 px; A in 28, 35, 45. Selection uses
the sim dev split only. Objective, in order: zero catastrophic
accepts on all dev variants including harm controls; then highest
accept rate on dev diagonal plus club variants; then lowest mean
error of accepted quads. If no grid point accepts anything with
zero catastrophic dev accepts, the gate is decline-all and no
adoption is recommended. Thresholds are then frozen in
gate-config-iter14.json before held-out, real, or downstream
evaluation is computed. No threshold is tuned on held-out sim,
real frames, pristine38, or iter14 sources.

Harm controls and false accepts are reported explicitly: held-out
sim catastrophic accepts by variant, endon and lowangle accepts,
real-frame catastrophic accepts. A gate that accepts any
catastrophic quad on held-out sim is not safe to adopt as an
accept gate, whatever its accept rate; it may still be reported
as a warn or candidate-ranking feature behind confirmation.

## Real frames, development-set

Iter11 corner-labeled frames only: diagonal 8 (5 dev, 3 held-out
at label time), endon and sideon as harm controls. All of these
were used in iter11, iter12, or iter13, so every real number here
is development-set, flagged as such, and is a sanity check only,
never tuning data for this gate. Diagonal real frames have no
position labels (position quarantined in iter11), so downstream
per-point on diagonal real frames cannot be measured without
guessing labels; that gap is reported, not filled. Downstream
real sanity uses the tilted position-labeled set only if the same
pipeline runs there, also development-set.

## Downstream simulation

Separate embedded-board sim, seeds 1600000+, diag28 and club_persp,
n=12 each: a labeled rectified board from the iter13 prototype
renderer is warped into a diagonal scene, the frozen candidate
pipeline and frozen gate run, and candidate v13 point head plus
bar F2e2a275 plus bar DP plus tau 0.55 reads manual truth quad,
base pick, multi-rotation pick, gated route (accepted quad, or
manual quad when the gate declines, matching product routing),
and oracle best candidate. Per-point, occupied, exact, and
corrections are reported. The reader was trained on this renderer
family, so absolute downstream numbers are inflated synthetic
numbers; only the auto versus manual gap is signal.

## Adoption bar, stated in advance

Recommend adopting the gate as a candidate prefill feature behind
per-corner confirmation only if all hold: zero catastrophic
accepts on held-out sim including harm controls; held-out diagonal
plus club accept rate at least 25 percent with accepted mean error
under 50 px; no catastrophic accept on real diagonal
development-set frames; downstream sim gated route per-point
within 3 points of manual route. Otherwise recommend candidate
ranking or warn only, or reject, and keep manual default for
diagonal, landscape, and end-on exactly as iter12 specified.

## Amendment before full run, after dev smoke test only

A 3-scene dev smoke test (diag28, club_persp, endon, seed idx 0)
showed rim counts of 0 to 14 on diagonal sim inits, so a rim-only
hard gate would decline nearly everything in simulation because
flat rendered checker ellipses are not metallic rims, as iter13
already flagged. A 5-scene dev feature sanity check showed the
iter9 template old_score at the truth quad above shrink, shift,
and expand perturbations on all 5 scenes. No held-out, real,
pristine, or iter14 source data was looked at for this amendment.

Amended candidate features: every pool candidate also gets quad
template features by warping its quad to the canonical field and
computing iter9 candidate_features at the field rect, best over
perimeter rotations (orientation is resolved by per-corner
confirmation and near-edge choice in product; best rotation offset
is recorded). Primary quad score is old_score; eta2_best and
other template features are recorded.

Amended gate families, both selected on sim dev only with the
same objective (zero catastrophic dev accepts first, then highest
dev diagonal plus club accept rate, then lowest accepted mean
error), then frozen before held-out, real, or downstream runs:
1. Rim-only family as originally specified, D in 15, 25, 40, 60,
   A in 28, 35, 45.
2. Quad-score family: select the pool candidate with highest
   quad old_score; accept if old_score at least T in 25, 35, 45,
   55, margin over the best spatially distinct candidate (mean
   corner distance over 80 px) at least M in 0, 5, 10, 20, and
   rim condition in {none, rim count at least 12 or rim returned,
   rim-verified at D 40 A 28 from the selected candidate init or
   its parent init}. Rim-grid is thus one gate feature, not the
   only evidence, exactly as the iter13 adoption recommendation
   framed it.
The family with the better dev objective is frozen; ties go to
the rim-only family. Adoption bar unchanged, including zero
catastrophic accepts on held-out sim.

## Scope amendment before full run, timing only

Dev smoke timing under shared load was about 50 s per scene for
the full candidate pool, so n per variant per split is reduced
from 12 to 8 (128 sim scenes) and downstream embedded-board sim
from 12 to 8 per variant (16 scenes). Variants, seeds, candidate
pool, gate grids, objective, and adoption bar are unchanged. No
held-out, real, pristine, or iter14 source data informed this.

## Scope amendment 2 before full run, timing only

First 3 dev scenes took 105 to 122 s each wall under shared CPU
throttling, projecting over an hour for 128 scenes. The run was
stopped before any gate selection and no held-out or real result
was computed. Changes, timing only: candidate rotations reduced
to -30, 0, 30 degrees; line quads top 2 instead of top 3; second
rim pass on refined candidates dropped (no gate family used it);
quad template features computed at perimeter rotations 0 and 2
for reranker and rim candidates and all 4 for line candidates,
whose starting corner is arbitrary. Variants, seeds, n=8 per
variant per split, gate grids, objective, and adoption bar are
unchanged. Rotation residual for diag42 is larger under this
pool, which makes the test harder, not easier.
