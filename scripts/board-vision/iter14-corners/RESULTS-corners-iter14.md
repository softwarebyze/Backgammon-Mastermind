# Iteration 14 worker: diagonal corner detection and gate

No em dashes. Nothing pushed, nothing merged, checkpoint, labels,
manifest and PR body untouched. Work only in iter14-corners.
Downloaded frames read locally, never copied or committed.
Manual-corner default routing unchanged. Mandatory Board/Photo
review and per-corner confirmation retained in every
recommendation. Pristine38 and new iter14 sources were not read,
not tuned on, and not evaluated. Synthetic numbers are not real
accuracy. Real numbers below are development-set and flagged.

## Recommendation

Reject the gate as an accept or prefill mechanism. Keep the
iter12 routing exactly: landscape, diagonal, and end-on route to
manual corners by default, gate decline routes to a neutral inset
quad, portrait prefill rules unchanged. Rim-grid and quad template
score may be logged and used to rank candidates behind per-corner
confirmation, but neither is safe to accept a diagonal quad. The
pre-registered adoption bar failed on three counts: held-out sim
catastrophic false accepts, accept rate, and downstream gap.

Headline numbers, frozen gate selected on sim dev only:
- Held-out sim diagonal plus club: accepted 1/40, that one at
  4.6 px, catastrophic accepted 0 in that slice, declined 39/40.
- Held-out sim harm controls: accepted 2/16, both catastrophic
  false accepts, endon seed 1560003 at 298.9 px and lowangle
  seed 1570007 at 121.9 px, both line-pair quads. Explicit false
  accepts: 2. A gate that accepts catastrophic quads on harm
  controls is not safe to adopt as an accept gate.
- Real diagonal development-set: accepted 0/8, declined 8/8,
  catastrophic accepted 0. Safe, and useless for diagonal prefill.
- Downstream embedded-board sim: gated route per-point 68.0%,
  occupied 51.8%, exact 1/16, corrections 8.44, versus manual
  truth quad 77.1%, 67.0%, 1/16, 6.12. Accepted-only scenes:
  gated 40.8% per-point versus manual 70.0% on the same 5 scenes,
  because 2 of 5 accepts were catastrophic club quads at 343.8
  and 153.6 px. Decline rate 100% and confident wrong 0 in every
  downstream method, so mandatory review still catches this, but
  the prefill would anchor the user on a wrong outline.

## Protocol

Preregistration in PREREGISTRATION-corners-iter14.md, written
before any iter14 run, with two disclosed amendments before the
full run: quad template features added after a 3-scene dev smoke
test showed rim counts too low for a rim-only hard gate in
simulation, and scope reduced for shared-CPU timing (n=8 per
variant per split, rotations -30, 0, 30, line quads top 2, no
second rim pass). No held-out, real, pristine, or iter14 source
data informed either amendment.

Simulation: iter9 case-board renderer with iter14 target quads.
Variants diag15, diag28, diag42, diag_small, club_persp
(board-filling tilted perspective, far edge 0.68 to 0.85 of near,
rotation 4 to 10 degrees, the Newcastle-style geometry without
touching pristine Newcastle frames), sideon control, endon and
lowangle harm controls. Dev seeds 1400000+, held-out seeds
1500000+ with diagonal rotation bases shifted plus 3 degrees,
n=8 per variant per split, 128 scenes. Corner error is mean
per-corner px minimized over perimeter rotations, matching
iter11 to iter13; ordered error and rotation offset are in the
per-scene file. Catastrophic is over 100 px, good is under 50 px.

Candidate pool per scene or frame, frozen: iter9 reranker picks
at rotations -30, 0, 30 degrees; Hough line-pair quad fits, top
2 by perimeter edge support, orientation-aligned voting; rim-grid
refinement from each rotation pick and line quad, iter13
standalone port of base b22a81f with thresholds unchanged and the
hinge-axis loop vectorized with identical math, verified
identical to the port on 9 smoke inits; quad template features
for every candidate by warping its quad to the canonical field
and computing iter9 candidate_features, primary score old_score.

Gate families, both selected on sim dev only, objective zero
catastrophic dev accepts first, then highest dev diagonal plus
club accept rate, then lowest accepted mean error:
1. Rim-only: rim refinement returns, displacement at most D in
   15, 25, 40, 60, hinge axis at least A in 28, 35, 45.
2. Quad-score: highest quad old_score candidate, accept if score
   at least T in 25, 35, 45, 55, margin over best spatially
   distinct candidate at least M in 0, 5, 10, 20, and rim
   condition in none, rims at least 12 or returned, rim-verified
   at D 40 A 28. Rim-grid is one feature in this family.
Selected and frozen in gate-config-iter14.json before held-out,
real, or downstream evaluation: quad-score T 25, M 20, rim
condition none. Dev: accepted 3/64, diagonal plus club 2/40 at
mean 33.8 px, catastrophic accepted 0. The rim condition variants
accepted less on dev, so the objective did not select rim
evidence. That is itself a finding: at the safe margin, rim
evidence added no dev accept value.

Adoption bar, stated in advance: zero catastrophic accepts on
held-out sim including harm controls; held-out diagonal plus club
accept at least 25% with accepted mean under 50 px; no
catastrophic accept on real diagonal development-set; downstream
gated per-point within 3 points of manual. Result: failed
counts 1, 2, and 4; passed count 3 by declining everything.

## Candidate generation, sim

Mean px, catastrophic count, within 50 count. Dev n=8 per
variant, held-out n=8 per variant.

| variant | split | base | multirot pred-err | quad top ungated | line best | oracle pool |
|---|---|---|---|---|---|---|
| diag15 | dev | 95.9, 3, 0 | 108.7, 5, 1 | 190.7, 6, 0 | 197.0, 7, 0 | 74.7, 0, 1 |
| diag15 | held | 97.6, 3, 0 | 89.4, 1, 0 | 177.6, 5, 0 | 247.4, 8, 0 | 79.2, 0, 0 |
| diag28 | dev | 130.3, 8, 0 | 91.0, 4, 2 | 105.7, 3, 3 | 153.3, 6, 1 | 48.5, 1, 4 |
| diag28 | held | 148.4, 8, 0 | 105.0, 4, 1 | 165.5, 5, 1 | 205.6, 7, 0 | 76.5, 0, 1 |
| diag42 | dev | 163.1, 8, 0 | 77.8, 2, 1 | 154.4, 5, 1 | 225.1, 8, 0 | 66.0, 1, 1 |
| diag42 | held | 172.7, 8, 0 | 119.1, 4, 0 | 121.2, 4, 2 | 168.3, 6, 1 | 64.4, 0, 2 |
| diag_small | dev | 150.6, 8, 0 | 84.9, 3, 1 | 116.5, 5, 2 | 211.9, 7, 0 | 68.9, 1, 2 |
| diag_small | held | 128.1, 8, 0 | 114.0, 6, 0 | 109.4, 6, 0 | 151.9, 6, 0 | 92.2, 3, 0 |
| club_persp | dev | 69.5, 1, 4 | 69.5, 1, 4 | 141.3, 4, 2 | 189.7, 6, 0 | 67.9, 1, 4 |
| club_persp | held | 75.5, 1, 1 | 85.9, 2, 1 | 108.3, 3, 1 | 191.4, 6, 1 | 69.0, 1, 2 |
| sideon | dev | 81.9, 4, 3 | 81.9, 4, 3 | 127.0, 4, 4 | 259.1, 7, 0 | 64.4, 3, 4 |
| sideon | held | 60.1, 1, 6 | 60.1, 1, 6 | 164.6, 4, 4 | 208.2, 7, 0 | 60.1, 1, 6 |
| endon | dev | 57.4, 1, 3 | 103.5, 5, 1 | 139.8, 6, 2 | 209.3, 6, 1 | 51.4, 1, 4 |
| endon | held | 72.0, 1, 1 | 90.7, 4, 0 | 225.0, 8, 0 | 240.4, 8, 0 | 72.0, 1, 1 |
| lowangle | dev | 92.6, 2, 0 | 95.1, 2, 0 | 145.1, 4, 0 | 258.4, 8, 0 | 92.6, 2, 0 |
| lowangle | held | 103.9, 4, 0 | 103.9, 4, 0 | 109.4, 5, 0 | 238.2, 8, 0 | 103.9, 4, 0 |
| diag+club | dev | 121.9, 28/40, 4 | 86.4, 15/40, 9 | 141.7, 23/40, 8 | 195.4, 34/40, 1 | 65.2, 4/40, 12 |
| diag+club | held | 124.5, 28/40, 1 | 102.7, 17/40, 2 | 136.4, 23/40, 4 | 192.9, 33/40, 2 | 76.2, 4/40, 5 |

Reading of the table:
- The pool itself is the bottleneck. Oracle pool selection on
  held-out diagonal plus club is still 76.2 px mean, 4/40
  catastrophic, only 5/40 within 50 px. No gate or reranker over
  this pool can produce a good diagonal prefill at useful rate.
  This matches iter12 oracle rotation means of 51.1 and 53.5 px
  on diagonal25/45 and iter11 real diagonal oracle behavior.
- Rotation candidates help generation, selection still fails.
  Multi-rotation by predicted error cuts held-out diagonal plus
  club mean 124.5 to 102.7 px and catastrophic 28/40 to 17/40,
  consistent with iter12 sim gain, but endon harm repeats:
  72.0 to 90.7 px, catastrophic 1/8 to 4/8 held-out. Iter12
  already rejected this selector on real frames; nothing here
  re-adopts it.
- Quad template old_score is a bad cross-kind selector. Ungated
  quad top is worse than base on every held-out variant except
  diag_small. Line quads win the quad score often and are usually
  catastrophic: held-out quad top was a line quad in 36/64 scenes,
  31 of those catastrophic; dev 37/64, 28 catastrophic. Warping a
  false quad can manufacture template evidence. Any future quad
  scorer must be trained and selected on simulation with line
  candidates included as negatives, and must not compare raw
  old_score across candidate kinds. That is a next-iteration
  hypothesis, not a result, and it was not tuned here after
  seeing held-out.
- Line-pair quads as generated here are not useful candidates:
  held-out line best 206.4 px mean overall, 56/64 catastrophic,
  2/64 within 50. One real portrait diagonal frame had a line
  quad at 41.8 px, development-set, n=1, not evidence.
- Club perspective is the least bad diagonal-adjacent geometry:
  base 69.5 dev and 75.5 held-out mean, catastrophic 1/8 each,
  within 50 4/8 dev and 1/8 held-out. Still not prefill grade,
  and the gate accepted only 1/8 held-out club scenes.
- Old iter10 gate on the base pick, for comparison: held-out
  accept 11/64, warn 7/64, decline 46/64, catastrophic accepted
  4, including diag42 2 and harm controls 2. Iter12 sim had the
  same failure shape, 1 diagonal45 and 1 lowangle catastrophic
  accept. The old gate remains decline routing only, never an
  accept override for landscape, diagonal, or end-on.

## Rim-grid as candidate and gate feature

Rim refinement returned almost never from pool inits: dev 2/318
inits, held-out 1/320, real diagonal development-set 0/38. Median
rim count 5 in sim inits and 2 on real diagonal inits, against
the 18 to 32 requirement. Rejections are overwhelmingly rim
count: dev 293/318, held-out 296/320, real diagonal 37/38. This
extends iter13: there, rim-grid from manual and perturbed inits
returned 9/80 real runs and mostly on board-filling side-on; here,
from detector inits on diagonal geometry, it essentially always
declines, which is safe but provides no candidate.

Worse, when it did return in dev, both refined quads were
catastrophic, so the rim-only gate family accepted 2/64 dev
scenes, both catastrophic, at every D and A in the grid. Rim
verification from a bad init is not verification. The iter13
recommendation stands and is strengthened: rim-grid as a logged
candidate or feature behind per-corner confirmation for
board-filling side-on only, never as a diagonal accept signal,
never as a default. A future rim feature needs a good init first,
which is the unsolved problem.

## Gate behavior

Frozen quad-score gate, T 25, margin 20, rim condition none:
- Sim dev: accept 3/64, diagonal plus club 2/40, harm 0/16,
  catastrophic accepted 0, accepted mean 24.5 px.
- Sim held-out: accept 3/64, diagonal plus club 1/40 at 4.6 px,
  harm 2/16 both catastrophic false accepts listed above,
  accepted mean 141.8 px driven by the false accepts.
- Real development-set n=20: accept 1/20, a landscape side-on
  rim-refined quad at 12.8 px on wiki-001, diagonal 0/8, end-on
  0/7, catastrophic accepted 0.
- Downstream sim: accept 5/16, 2 catastrophic, see below.
Margin is doing all the safety work and it is not enough across
renderer shift: dev margin 20 separated good accepts, held-out
and downstream false accepts also cleared margin 20. Looser dev
margins were much worse on dev itself, for example T 25 margin 10
accepted 14/64 with 4 catastrophic, margin 0 accepted 27/64 with
12 catastrophic. There is no safe operating point in this grid.

## Real diagonal frames, development-set

Iter11 corner-labeled frames, all used in iter11 to iter13, so
development-set sanity only, never tuning data. Diagonal n=8
(7 landscape, 1 portrait), end-on and side-on as harm controls.
Manual corners are approximate, roughly 15 to 40 px.

| set | base | multirot | quad top | line best | oracle pool | gate |
|---|---|---|---|---|---|---|
| diagonal n=8 | 304.8, 8 cat | 282.4, 8 cat | 345.3, 8 cat | 330.2, 5/7 cat | 207.9, 6 cat, 1 within 50 | accept 0/8 |
| endon n=7 | 216.8, 6 cat | 233.9, 6 cat | 270.3, 7 cat | 247.2, 6 cat | 162.1, 5 cat | accept 0/7 |
| sideon n=4 | 62.4, 1 cat | 146.0, 2 cat | 152.7, 2 cat | 476.8, 2/2 cat | 55.4, 1 cat | accept 1/4 at 12.8 px |
| all n=20 | 214.6, 15 cat | 228.3, 16 cat | 269.5, 18 cat | 298.9, 13/17 cat | 155.3, 12 cat | accept 1/20, 0 cat |

Versus iter11: diagonal base was 319.5 px mean, 8/8 catastrophic;
here 304.8, 8/8. Versus iter12 multi-rotation real check:
diagonal held-out worsened 223.7 to 244.6 px there; here
multi-rotation diagonal mean improves slightly but stays 8/8
catastrophic, and side-on and end-on worsen, confirming the
rejection. Old gate declined 19/20 here with 1 warn, 0 accept,
matching iter11 decline 20/20 on new frames. No candidate
generation idea in this pool moves real diagonal boards, which
are mostly small street boards, not board-filling club views.
That gap between sim diagonal and real diagonal remains the
central data problem from iter11 and iter12.

Downstream per-point on diagonal real frames cannot be measured:
the 8 diagonal frames are position-quarantined in iter11, and
guessing labels is prohibited. Newcastle diagonal club frames are
pristine38 and were not used. This is a blocker, reported plainly:
there is still no position-labeled diagonal real set outside
pristine data. Tilted position-labeled downstream remains the
iter11 n=7 set, manual 76.2% per-point versus reranker 63.7%,
unchanged by this iteration.

## Downstream simulation

Embedded-board sim, seeds 1600000+, diag28 and club_persp n=8
each. Labeled rectified boards from the iter13 prototype renderer
warped into diagonal scenes; candidate v13 point B1e2a20 plus bar
F2e2a275 plus bar DP plus tau 0.55. Reader trained on this
renderer family, so absolute numbers are inflated synthetic; the
auto versus manual gap is the signal. Gated route uses the
accepted quad, or manual truth quad on decline, matching product
routing to manual placement.

| method | exact | per-point | occupied | empty | corrections |
|---|---|---|---|---|---|
| manual truth | 1/16 | 77.1% | 67.0% | 87.7% | 6.12 |
| base reranker | 0/16 | 33.6% | 16.2% | 51.9% | 17.06 |
| multirot pred-err | 0/16 | 37.8% | 16.8% | 59.9% | 16.00 |
| quad top ungated | 0/16 | 33.6% | 15.2% | 52.9% | 17.06 |
| gated route | 1/16 | 68.0% | 51.8% | 85.0% | 8.44 |
| oracle pool | 0/16 | 38.3% | 18.3% | 59.4% | 15.81 |

By variant, gated route diag28 74.0% per-point, occupied 60.2%,
versus manual 79.2% and 71.0%; club_persp gated 62.0% and 44.2%
versus manual 75.0% and 63.5%. Gate accepted 5/16 overall, 3/8
diag28 at 53.5, 63.8, 33.8 px and 2/8 club at 343.8 and 153.6 px
catastrophic. Even the non-catastrophic accepts at 34 to 64 px
cost downstream accuracy: accepted-only gated 40.8% per-point
versus manual 70.0% on those scenes. Corner error in the 30 to
65 px range at this scale is already too much for the strip
reader. Prefill needs accepted error well under 50 px, ideally
under 25 px, at useful accept rate. Nothing here is close.

## Versus iter13 state

- Candidate v13 all221 auto exact 21/221, per-point 76.4%,
  occupied 62.1% is unchanged; this worker did not touch the
  reader, bar, or tau.
- Diagonal club auto collapse remains: sim club base catastrophic
  1/8 each split with mean about 70 px, real diagonal 8/8
  catastrophic development-set, downstream base per-point 33.6%
  versus manual 77.1% in embedded sim. Newcastle pristine numbers
  were not re-measured.
- Rim-grid assessment from iter13 is confirmed and narrowed:
  candidate or logged feature behind confirmation for side-on,
  reject as default, and now also reject as diagonal verification
  from detector inits, with dev rim-only false accepts 2/2.
- Manual-corner default routing is unchanged and remains the
  correct product decision for diagonal, landscape, and end-on.

## Adopt or reject

Adopt: nothing as an accept gate. Adopt the sim variant suite
(diag15/28/42, diag_small, club_persp, harm controls, dev and
held-out seed split) and the candidate pool records as the
failure-mode benchmark for the next detector attempt. Adopt
logging of rim diagnostics and quad template features behind
per-corner confirmation if integration wants candidate ranking
telemetry, with no accept authority.
Reject: quad-score gate at every grid point as prefill, rim-only
gate, line-pair quads in current form as candidates, quad
old_score as a cross-kind selector, multi-rotation predicted-error
selection (already rejected iter12, confirmed), any gate override
of manual default.

## Next steps

1. Candidate generation is the bottleneck, not gating. Oracle
   pool held-out diagonal plus club is 76.2 px mean. A detector
   trained on simulation that includes diagonal, small street,
   and club perspective geometry, predicting quad corners
   directly, is the iter11 and iter12 next step and remains so.
   Classical line fits and rotation of an axis-aligned reranker
   are exhausted.
2. If a quad scorer is tried again, train it on sim candidates
   with line and false quads as negatives, select on sim dev,
   and require zero catastrophic accepts on held-out harm
   controls before any real look. Do not compare raw old_score
   across candidate kinds.
3. Position-labeled diagonal real data outside pristine sets is
   still missing. Board-filling club photos with exact positions,
   split by source before any detector run, are needed for a
   downstream diagonal verdict. Street diagonal corner-only
   frames cannot measure reading accuracy.
4. Rim-grid evaluation on new held-out board-filling side-on
   sources, per the iter13 plan, remains open and separate from
   diagonal work.

## Files

- PREREGISTRATION-corners-iter14.md: protocol and amendments.
- gen_candidates_iter14.py: sim variants, candidate pool, line
  quads, rim verification, quad template features.
- gate_common_iter14.py: gate families and summaries.
- select_gate_iter14.py: dev-only gate selection, frozen config.
- eval_gate_iter14.py: held-out sim and real development-set eval.
- downstream_sim_iter14.py: embedded-board downstream sim.
- build_metrics_iter14.py: merges downstream and adoption.
- gate-config-iter14.json: frozen gate config.
- metrics-corners-iter14.json: all metrics, false accepts explicit.
- metrics-gate-selection-iter14.json: full dev grid.
- metrics-downstream-iter14.json: downstream metrics.
- per-scene-candidates-iter14.jsonl: 128 sim scenes with pools.
- per-frame-candidates-iter14.jsonl: 20 real frames, development-set.
- per-scene-downstream-iter14.jsonl: 16 downstream scenes.
- gen-sim-iter14.log, gen-real-iter14.log, downstream-iter14.log,
  eval-gate-iter14.log: run logs.
