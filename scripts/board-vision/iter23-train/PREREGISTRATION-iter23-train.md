# Iteration 23 train pre-registration (written before any iter23 scoring or training results)

Date: 2026-12-13. Worker scope: only
~/workspace/board-vision-sim-loop/iter23-train/. No repo, checkpoint,
manifest, label, PR, or other iteration directory edits. Never touch
~/workspace/bmm. Standalone code only, copied from iter22-train into
sim-prototype-v23 and edited only in the copy. Mandatory human
review retained. Decline flagging retained (decline threshold 0.6,
bar margin tau 0.55 as decline gate). Synthetic numbers are not
real-photo accuracy and are labeled synthetic everywhere.
Expanded94 is a development set and every expanded94 number is
flagged development-set. No em dashes.

Candidate entering: v14 = point head G36e1a10
(iter14-train/model_v14_candidateG36e1a10.npz) plus bar head
F2e2a275 frozen byte-equal (array sha256 prefix 287be1e4) plus bar
DP gamma 2.0 plus bar margin tau 0.55, decline threshold 0.6,
temperature 1.12. Known cells, not re-scored here: all221 auto
exact 21/221, per-point 76.6 percent, corrections 5.79, occupied
62.4 percent, bar nonzero 17/50 FP 6, decline 100 percent,
confident-wrong 0 (spent honest-check). Expanded94 development-set
v14 auto exact 11/94. All221 and pristine sets are honest-check
only and spent; they are never scored, tuned on, or selected on in
this worker. Blue-gray sources 4UruOwdoyu8 and B7O7UitabM0 are
honest-check only and are never trained on or used to pick the mix.
No real labels in training.

## The one lever chosen, and why

Exactly one lever: an occupied-to-empty penalty term in the point
head loss, warm-starting from v14. This is lever (b), explicitly
left untested by iter21 and iter22. The midlum dose lever is dead
per the iter21 and iter22 kill criterion (synthetic midlum positive
strictly above v14 failed 12 of 12 in iter21 and 6 of 6 in iter22,
expanded94 auto exact at least 11/94 development-set failed 9 of
12 and 6 of 6) and is not retried here: no midlum family training
rows, no family share or alpha dose change as the mechanism. The
training data composition reverts to the pre-midlum iter21 base
composition (see below), so the penalty term is the only change
relative to that base recipe. Alpha blending and epoch snapshots
are the standard warm-start snapshot axes used in every iteration
since v14, not a second lever.

Justification: occupied-to-empty is a dominant named failure mode
in the loop record (pristine32 diagnosis in iter17: occupied 26.2
percent, occupied-to-empty 42.0 percent of occupied, sign flips
21.4 percent; expanded94 development-set v14 occupied 65.7
percent versus empty 91.7 percent). The current loss already
penalizes empty mass on occupied strips indirectly through the
sign-group auxiliary (lambda 0.9), but nothing in the loss prices
the specific occupied-read-as-empty error above a wrong-height or
sign-flip error of equal cross-entropy. A direct penalty on the
empty-class probability mass for truly occupied point strips
targets exactly that asymmetry. The known risk, registered in
advance, is the mirror failure: pushing mass off the empty class
on occupied strips can generalize to empty strips and raise
empty-to-occupied false positives, hurting empty accuracy and
exact boards. The guardrails below price that risk explicitly
(expanded94 development-set empty floor, synthetic empty bands,
synthetic confident-wrong cap, exact floor), and a candidate that
trades occupied-to-empty for empty-to-occupied at equal score is
rejected by those bands, not adopted.

## Penalty definition, fixed now

For point strips only (the 24 point strips; tray strips 26 and 27
are excluded, bar strips are never in point training), with true
label nonzero, add to the per-strip loss:

  beta * p_empty

where p_empty is the softmax probability of the empty class
(class index LABEL_OFFSET) for that strip. Gradient with respect
to the strip logits, added to the existing gradient before the
same per-strip weight normalization used by every other term:

  beta * p_empty * (e_empty - p)

where e_empty is the empty-class one-hot vector and p is the full
softmax vector. This is the exact gradient of beta * p_empty. The
linear-in-p_empty form is chosen over a log form such as
-beta * log(1 - p_empty) because its gradient is bounded by beta
in magnitude and cannot explode on strips the model already reads
as empty with high confidence; it is the smooth analogue of extra
weight on occupied-to-empty errors, with weight proportional to
how empty the model currently believes the strip is. The penalty
inherits the existing per-strip weighting (class weights, height
weights, tall boost, teacher replay, focal factor, and the batch
w-over-sum-w normalization) exactly as the cross-entropy, sign
auxiliary, empty auxiliary, and geometric-mean terms do; no
separate weighting path is introduced. All other loss terms are
unchanged: sign-group lambda 0.9, empty-group lambda 0.3, focal
factor (1 minus p_true) to the 0.5, label smoothing 0.02, dropout
0.10, lambda_geo 36, standard teacher replay (jitter exact 6.0,
near 2.5; id exact 3.0, near 1.5). Mean p_empty on truly occupied
point strips per epoch is logged as a training diagnostic
(synthetic); it plays no part in selection.

Scale reasoning, fixed now: the sign auxiliary already contributes
an empty-logit gradient of 0.9 * p_empty on occupied strips, so
beta 1.0 roughly doubles the empty-mass push and beta 3.0 roughly
quadruples it, before strip weighting. Betas below 1.0 are
expected to be inside warm-start noise at the alphas below; betas
above 3.0 risk the empty-collapse mirror failure at any alpha that
moves occupied reads at all. Two arms only:

- P1: beta 1.0.
- P3: beta 3.0.

Both arms train on identical rendered training data with identical
order seed, identical initialization (v14 point weights), and
identical schedule; beta is the only difference between arms, so
the beta dose response is readable inside the run. There is no
beta 0 control arm, consistent with iter21 and iter22 having no
zero-dose arm; the comparator for every guardrail is same-run v14,
and attribution beyond that is not claimed.

## Training plan, fixed now

Warm start point head from v14 G36e1a10, teacher for exact replay
is v14, bar head frozen byte-equal from F2e2a275 in every
candidate, verified per array and by array hash in saved files.
Architecture unchanged. Bar strips excluded from point training.
CPU only, render workers 2, BLAS threads capped at 2. Height
weights empty 1.0, h1 3.4, h2 4.0, h3 4.2, h4 and above 4.4, tray
occupied 1.5, auto_jitter tall boost 2.0 for height at least 4 and
1.5 for height 3, position sampler 40 percent original plus 60
percent height-balanced, tall chunk tall-stack sampler. Schedule
2 epochs, learning rates epoch 1 0.00008, epoch 2 0.00005. Order
seed 23190, same for both arms. Control strip mix only: main id
plus auto_jitter, chunks auto_jitter only.

Total 2000 rows nominal per arm, identical data for both arms
(gen_mix rounding may realize 2002 rows as in iter21 and iter22;
realized count is reported). Composition is the iter21 base
composition with no midlum family rows, fresh board seed0s
disjoint from iter21 training (981000 to 985000), iter22 training
(1081000 to 1085000), and all selection seed0s below:
- Main 750 boards id plus auto_jitter, 1500 rows nominal,
  seed0 1181000. Main themes 180 as iter21 and iter22, same theme
  seeds (classic 12, hue-augmented 12 seed 2118181, saturated 12
  seed 2128282, real-board 36, hard pairs 18, Malta/Oslo 9 rng
  seed 21100, close-pair 18 seed 211001, Gibraltar-like 9 seed
  211002, London-like 12 seed 211003, shadow 12 seed 211004,
  hard17 30 seed 211005), same main slice mix as iter21 (train/mild
  0.40, clean/mild 0.15, tilt/mild 0.15, dim/shadow_mild 0.06,
  clean/shadow_mild 0.04, hand/mild 0.05, overlap/mild 0.05,
  clean/registration 0.05, tilt/registration 0.05).
- Hard chunk 200 auto_jitter rows, slices clean/mild 0.5,
  train/mild 0.3, dim/shadow_mild 0.2: pooled hard17/hard18 themes
  (24 plus 24 themes, seeds 211104 and 211106) 120 rows seed0
  1182000, hue_close_lum palette themes (24 themes, seed 211107,
  mild style) 40 rows seed0 1182100, low_contrast_low_stacks
  palette themes (24 themes, seed 211108, mild style) 40 rows
  seed0 1182200. Midlum family rows 0.
- Shadow chunk 100 auto_jitter rows, shadow themes seed 211105,
  dim/shadow_mild 0.5, train/shadow_mild 0.3, clean/shadow_mild
  0.2, seed0 1183000.
- Tall chunk 100 auto_jitter rows, main themes, train/mild 0.5,
  clean/mild 0.3, tilt/mild 0.2, seed0 1184000.
- Targeted chunk 100 auto_jitter rows, Gibraltar-like seed 211102
  plus London-like seed 211103, clean/mild 0.5, tilt/mild 0.5,
  seed0 1185000.

Candidates: 12 total. Two arms (P1, P3) crossed with epoch
snapshots 1 and 2 crossed with alpha blending toward v14 point
weights, alpha toward trained 0.05, 0.10, 0.20: P1e1a05, P1e1a10,
P1e1a20, P1e2a05, P1e2a10, P1e2a20, P3e1a05, P3e1a10, P3e1a20,
P3e2a05, P3e2a10, P3e2a20. Alpha 0.10 is the v14 lineage blend
(G36e1a10); 0.05 and 0.20 bracket it. Alpha 0.35 is not tested:
in iter22 it cost the most expanded94 development-set exact
boards, and the penalty dose axis is beta, not alpha. Baseline v14
measured on identical selection sets in the same run; v14 baseline
reproduction on the selection sets is verified and reported
(expanded94 development-set exact and synthetic cells) before any
candidate is judged against it. Anything else evaluated is
diagnostic only and flagged as such, never adoptable here. No
other betas, alphas, lambdas, learning rates, or variants are
adoptable.

## Selection sets, fixed now

Selection ONLY on fresh-seed held-out synthetic plus expanded94
macro and leave-one-source-out (LOSO), development-set. No
all221, pristine, unseen, or honest-check cell is scored during
selection. Synthetic sets, original position sampler, id and
auto_jitter variants, sizes and mixes as iter21 and iter22
selection, fresh board seed0s disjoint from iter21 selection
(2110900 to 2118000), iter22 selection (2210900 to 2218000), and
all iter23 training seed0s above:
- General: 400 boards, seed0 2310900, held-out classic plus real,
  hard, Malta/Oslo themes, clean/mild 0.7, train/mild 0.3.
- Close-pair: 240 boards (40 per family), seed0 2311900 plus 1000
  per family index, close themes seed 2320003, clean/mild 0.7,
  train/mild 0.3.
- Shadow: 160 boards, seed0 2312900, shadow themes seed 2320102,
  dim/shadow_mild 0.5, train/shadow_mild 0.3, clean/shadow_mild
  0.2.
- Gibraltar-like: 80 boards, seed0 2313900, themes seed 2320103,
  clean/mild 0.6, train/mild 0.4. London-like: 80 boards, seed0
  2314900, themes seed 2320104, tilt/mild 0.7,
  tilt/registration 0.3. Targeted pooled is shadow plus Gibraltar
  plus London (320 boards).
- Hard17: 160 boards, seed0 2315900, hard17 themes seed 2320105,
  clean/mild 0.5, train/mild 0.3, dim/shadow_mild 0.2. Hard18:
  160 boards, seed0 2316900, hard18 themes seed 2320106, same mix.
  Hard pooled is hard17 plus hard18 (320).
- Midlum family held-out: 240 boards, family themes seed 2320107
  (48 themes, disjoint from the iter21 and iter22 training theme
  pool seed 211109), slices clean/mild 0.40, train/mild 0.40,
  broadcast/mild 0.20, id and auto_jitter, generated as
  main-variant theme subset boards seed0 2317900 plus subvariant
  theme subset boards seed0 2318000 in 70/30 board proportion (168
  plus 72 at full size). This slice is retained for comparability
  of the synthetic confident-wrong pool and as a synthetic
  diagnostic only; it is not a guardrail in this iteration, since
  no midlum training rows are used and the family lever is dead.
Expanded94 auto and manual corners with macro and LOSO,
development-set, iter22 eval code path copied standalone.
Synthetic reporting as before: raw per-point, empty, occupied,
positive and negative occupied, sign flips, occupied-to-empty
count and rate, empty-to-occupied count and rate, wrong-height
same-sign, height slices, raw board exact count, raw mean point
corrections, synthetic confident-wrong count (raw board not exact
and minimum chosen point probability after temperature 1.12 at
least 0.6). Occupied and empty denominators are reported per set
so pooled rates are exact. Mean predicted borne-off on synthetic
boards with true borne-off 0 is reported as a named metric for v14
and every candidate: DP decode (bar DP gamma 2.0, temperature
1.12, frozen bar head) on synthetic general plus midlum
auto_jitter rows, mean absolute predicted tray count over sides
whose true tray count is 0, with denominators. It is reported,
not a guardrail.

## Guardrails, fixed now (all versus same-run v14 baseline)

Iter21 and iter22 guardrail discipline, with the midlum
strictly-above guardrails replaced by mechanism guardrails for
this lever. No band loosened. A candidate is eligible only if
every guardrail passes:
- Expanded94 auto exact at least 11/94 (development-set).
- Expanded94 manual exact at least 10/94 (development-set).
- Decline 100 percent and confident-wrong 0 on expanded94 auto
  and manual (development-set).
- Synthetic confident-wrong pooled at most same-set v14 baseline,
  pooled over general, close-pair, targeted, hard17, hard18, and
  midlum family sets, both variants.
- Bar head byte-equal to F2e2a275, verified per array and by array
  hash (sha256 prefix 287be1e4) in every saved candidate.
- Expanded94 auto macro per-point and macro occupied at least
  baseline minus 0.002 (development-set); expanded94 auto occupied
  at least baseline minus 0.002 and empty at least 90.6 percent
  (development-set).
- Synthetic no-major-regression bands (auto_jitter): general
  per-point at least baseline minus 0.003, shadow occupied at
  least baseline minus 0.005, close-pair occupied at least
  baseline minus 0.005, targeted per-point at least baseline
  minus 0.003, hard pooled occupied at least baseline minus
  0.002, general empty at least baseline minus 0.005.
- Synthetic exact bands (auto_jitter raw exact): general at least
  baseline minus 3; close-pair, shadow, hard17, hard18 each at
  least baseline minus 2.
- Mechanism, synthetic: pooled occupied-to-empty rate
  (auto_jitter, pooled over general, close-pair, targeted, hard17,
  hard18, and midlum sets, counts over occupied denominators)
  strictly below same-run v14. A penalty candidate that does not
  move its own target error on fresh synthetic seeds has failed
  its mechanism test regardless of score.
- Anti-collapse, synthetic: pooled empty accuracy (auto_jitter,
  same pool) at least baseline minus 0.005, and pooled occupied
  accuracy (auto_jitter, same pool) at least baseline minus
  0.002. Occupied-to-empty gains bought by empty-to-occupied
  losses beyond these bands are rejected.

## Selection and adoption rule, fixed now

Ranking score, same formula as iter21 and iter22: 0.25 times
expanded94 auto macro occupied (development-set) plus 0.15 times
expanded94 auto macro per-point (development-set) plus 0.20 times
synthetic hard pooled auto_jitter occupied plus 0.15 times
synthetic shadow auto_jitter occupied plus 0.10 times synthetic
general auto_jitter per-point plus 0.15 times synthetic close-pair
auto_jitter occupied. Pick at most ONE candidate: the highest
ranked guardrail-passing candidate, only if its score exceeds
same-run v14 by at least 0.0015. If none pass, reject all, keep
v14, and spend no honest cell. If one passes, this worker does
not adopt it and does not score all221 or any honest-check set; it
flags the candidate clearly to the coordinator, and the
coordinator decides the honest check. Reject on exact loss even if
occupied-to-empty falls, per iter15 to iter22 lesson. A
development-set or synthetic gain alone is not a real-photo
accuracy claim. Kill criterion, registered in advance: if no
candidate passes all guardrails and the mechanism guardrail or
the expanded94 development-set exact floor fails for at least 10
of 12 candidates, the occupied-to-empty penalty at beta 1.0 to 3.0
inside this warm-start recipe is dead and should not be retried
at other betas without a different mechanism.

A smoke test on reduced board counts is permitted before the
registered run to check code paths; smoke outputs are deleted, no
hyperparameter or design choice may change after the smoke test
except bug fixes that restore the registered design, and smoke
numbers play no part in selection.
