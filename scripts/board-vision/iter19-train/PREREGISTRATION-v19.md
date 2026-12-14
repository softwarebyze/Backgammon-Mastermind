# V19 pre-registration (iteration 19 train, written before any candidate evaluation in this iteration)

Context: candidate v14 is point head G36e1a10
(iter14-train/model_v14_candidateG36e1a10.npz) plus bar head
F2e2a275 frozen byte-equal plus bar DP gamma 2.0 plus bar margin
tau 0.55, decline 0.6, temperature 1.12. Coordinator cells (not
re-evaluated here): all221 auto exact 21/221, per-point 76.6
percent, corrections 5.79, occupied 62.4 percent, bar nonzero
17/50, bar FP 6, decline 100 percent, confident-wrong 0.
Expanded94 is a development-set; every expanded94 number in this
worker is a development-set number and is flagged as such.
Expanded94 auto for v14 (development-set): exact 11/94, per-point
78.4 percent, occupied 65.7 percent. Iterations 15 to 17
warm-start fine-tuning and iteration 18 from-scratch larger CNN
(B, C1, C2) and whole-board model were all rejected, mainly on
expanded94 exact fragility (development-set). Iteration 18 C2
still beat v14 on matched synthetic hard pooled occupied (67.7
versus 65.2) and shadow occupied (69.0 versus 65.2) while far
behind overall, and its loss was still falling steeply at the
budget stop. Renderer guidance from iteration 18: cap hard themes
at 15 to 18 percent of rows. No push, no merge, no checkpoint,
label, or manifest edits. Work only in iter19-train. Downloaded
frames are local evaluation data only, never committed. No real
labels in training. Mandatory human review retained. Synthetic
numbers are not real-photo accuracy. No em dashes.

## Experiment, fixed now (two distinct levers, both pre-registered)

Lever 1, probability ensemble anchored on v14: arithmetic
weighted average of untempered point-head probabilities (strips
0 to 23 and tray 26 to 27) from existing same-strip-input models,
plus one geometric (weighted log-probability) variant. Bar strips
24 to 25 always come from the single frozen F2e2a275 bar head,
byte-equal, never averaged. Temperature 1.12 is applied after
averaging, then bar DP gamma 2.0 and tau 0.55 decline gate and
decline 0.6 exactly as in v14 evaluation. Members: v14 (small),
X = iter17 X36e1a02 (small, kept expanded94 exact 11/94
development-set in iter17), H = iter17 H72e1a05 (small, best
iter17 score), B, C1, C2 = iter18 larger snapshots, and D2, D4,
D_EMA from lever 2. Rationale: v14 anchors exact boards, C2/D
carry hard and shadow synthetic strength, X/H are near-v14
diversity at small size. No weight search: only the weights below
are evaluated.

Lever 2, continue training C2: warm start point weights from
iter18 model_v18_candidateC2.npz, fresh Adam state (optimizer
state was not saved in iter18, stated plainly), fresh synthetic
boards only, hard17 plus hard18 themes capped at 16 percent of
the theme list (within the 15 to 18 percent guidance), main mix
and position sampler from iter18 phase B (not the hard phase C
mix or low-stack sampler), no teacher replay, sustained learning
rate. Snapshots D2, D4, and D_EMA are saved to disk immediately
when reached, before any selection evaluation, so a restart
cannot lose them as in iter18.

## Continued training recipe, fixed now

Architecture unchanged from C2: point C1 32, C2 48, C3 48, cw3b
48, hidden 192, 294,817 point parameters. Bar head frozen
byte-equal from F2e2a275 in every saved candidate, verified per
array and by array hash. CPU only, render workers 2, BLAS threads
capped at 2, batch 20 rows. Loss retained from iter18: label
smoothing 0.02, sign lambda 0.9, empty lambda 0.3, focal 0.5,
dropout 0.10, Adam (0.9, 0.999), height weights and tall jitter
boost as iter18, lambda_geo 36. Class weights computed from chunk
A labels by the copied class_weights_for, reused for chunk B.
Order and dropout rng seed 19191, same stream across chunks. EMA
of point weights, decay 0.995 per optimizer step from the C2
start weights, across all four epochs, saved as D_EMA at the end.

Themes per chunk, 200 total, hard17 plus hard18 = 32 of 200 =
16 percent: classic 16, augmented 16, saturated 16, real-board
40, hard pairs 16, Malta/Oslo 8, close-pair 24 (4 per family),
Gibraltar-like 8, London-like 12, shadow 12, hard17 16, hard18
16. Chunk A theme seeds: augmented 1918181, saturated 1928282,
real/hard-pairs rng 19101, close 191001, Gibraltar 191002,
London 191003, shadow 191004, hard17 191005, hard18 191006.
Chunk B theme seeds are chunk A seeds plus 1000 for generators
and rng 19201. Japan sign-ambiguous family excluded, as before.

Data and schedule: chunk A 1,500 fresh boards (1,000 id plus
auto_jitter seed0 991000, 500 auto_jitter only seed0 992000;
2,500 rows), MIX_MAIN from iter18, position sampler
sample_position_v18 (40 percent original, 60 percent
height-balanced), 2 epochs lr 0.0009 then 0.00065, snapshot D2.
Chunk B 1,500 fresh boards (1,000 id plus auto_jitter seed0
993000, 500 auto_jitter only seed0 994000; 2,500 rows), same mix
and sampler, 2 epochs lr 0.0005 then 0.00035, snapshot D4 and
D_EMA. Total 3,000 unique fresh boards, 5,000 rows, 10,000
row-passes on top of C2. No other epochs, snapshots, seeds, or
learning rates will be evaluated for selection.

## Candidates, fixed now (13 total, no others)

Standalone: D2, D4, D_EMA.
Arithmetic probability ensembles (weights sum to 1):
- E1: 0.70 v14 + 0.30 C2
- E2: 0.55 v14 + 0.45 C2
- E3: 0.70 v14 + 0.30 D4
- E4: 0.55 v14 + 0.45 D4
- E5: 0.50 v14 + 0.25 C2 + 0.25 D4
- E6: 0.60 v14 + 0.20 X + 0.20 D4
- E7: 0.50 v14 + 0.20 H + 0.30 D4
- E8: 0.65 v14 + 0.35 D_EMA
- E9: 0.70 v14 + 0.10 B + 0.10 C1 + 0.10 C2
Geometric ensemble (weighted log-probability, renormalized):
- E10: 0.60 v14 + 0.40 D4
Baseline v14 is measured on identical sets in this run. Anything
else is post-hoc and flagged as such, never adoptable here.

## Selection, fixed now

ONLY held-out synthetic with fresh seeds plus expanded94 macro
and leave-one-source-out (LOSO). Expanded94 is a development-set
and every expanded94 number is flagged development-set. Honest,
pristine, unseen, and all221 cells are NOT spent by this worker:
never evaluated, tuned on, or used for selection here. Synthetic
sets, original position sampler, id and auto_jitter variants,
same sizes and mixes as iter18 selection, fresh board seed0s
1910900 (general 400), 1911900 plus 1000 per family (close-pair
240), 1912900 (shadow 160), 1913900 (Gibraltar 80), 1914900
(London 80), 1915900 (hard17 160), 1916900 (hard18 160); targeted
pooled is shadow plus Gibraltar plus London (320), hard pooled
is hard17 plus hard18 (320). Theme seeds disjoint from training
and from iter18 selection: close 946003, shadow 946102,
Gibraltar 946103, London 946104, hard17 946105, hard18 946106;
general themes as iter18 (held-out classic plus real, hard,
Malta/Oslo). Synthetic reporting as iter18: raw per-point, empty,
occupied, positive and negative occupied, sign flips,
occupied-to-empty, raw board exact, raw mean point corrections,
synthetic confident-wrong (raw board not exact and minimum chosen
point probability after temperature 1.12 at least 0.6), pooled
over general, close-pair, targeted, hard17, hard18, both
variants. Expanded94 auto and manual evaluated with the iter18
eval code path (same corners, DP, decline), development-set.

## Adoption guardrails, fixed now

All versus the v14 baseline measured on the same selection sets
in this run unless stated. A candidate is adoptable in principle
only if every guardrail passes:
- Expanded94 auto exact at least 11/94 (development-set).
- Expanded94 manual exact at least 10/94 (development-set).
- Decline 100 percent and confident-wrong 0 on expanded94 auto
  and manual (development-set).
- Synthetic confident-wrong pooled at most same-set v14 baseline
  plus 2 (relative cap).
- Bar head frozen byte-equal to F2e2a275, verified per array and
  hash; ensembles use that single bar head unchanged.
- No major synthetic regression bands (auto_jitter): general
  per-point at least baseline minus 0.003, shadow occupied at
  least baseline minus 0.005, close-pair occupied at least
  baseline minus 0.005, targeted per-point at least baseline
  minus 0.003, hard pooled occupied at least baseline minus
  0.002, general empty at least baseline minus 0.005.
- Synthetic exact bands (auto_jitter): general raw exact at
  least baseline minus 3; close-pair, shadow, hard17, hard18
  each at least baseline minus 2.
- Expanded94 auto macro per-point and macro occupied at least
  baseline minus 0.002 (development-set); expanded94 auto
  occupied at least baseline minus 0.002 and empty at least 90.6
  percent (development-set).

Ranking score, same formula as iter17/iter18: 0.25 times
expanded94 auto macro occupied (development-set) plus 0.15 times
expanded94 auto macro per-point (development-set) plus 0.20
times synthetic hard pooled auto_jitter occupied plus 0.15 times
synthetic shadow auto_jitter occupied plus 0.10 times synthetic
general auto_jitter per-point plus 0.15 times synthetic
close-pair auto_jitter occupied. Recommend adopting in principle
the best ranked guardrail-passing candidate only if its score
exceeds v14 by at least 0.0015. Otherwise reject all and keep
v14, stated plainly. If an ensemble is adopted in principle, the
report must state integration cost (number of models, parameter
and float16 size estimate, measured forward latency estimate)
and that the coordinator must honest-check all221 before any
adoption. A development-set or synthetic gain alone is not a
real-photo accuracy claim.

A smoke test on reduced board counts is permitted before the
registered run to check code paths; smoke outputs are deleted,
no design choice may change after smoke except bug fixes that
restore the registered design, and smoke numbers play no part in
selection.
