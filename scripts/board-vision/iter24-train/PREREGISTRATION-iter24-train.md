# Iteration 24 train pre-registration (written before any iter24 scoring or training results)

Date: 2026-12-13. Worker scope: only
~/workspace/board-vision-sim-loop/iter24-train/. No repo, checkpoint,
manifest, label, PR, or other iteration directory edits. Never touch
~/workspace/bmm. No push to GitHub (coordinator pushes). Standalone
code only, copied from iter23-train into sim-prototype-v24 and edited
only in the copy. Mandatory human review retained. Decline flagging
retained (decline threshold 0.6, bar margin tau 0.55 as decline gate).
Synthetic numbers are not real-photo accuracy and are labeled
synthetic everywhere. Expanded94 is a development set and every
expanded94 number is flagged development-set. No em dashes.

Candidate entering: v14 = point head G36e1a10
(iter14-train/model_v14_candidateG36e1a10.npz) plus bar head
F2e2a275 frozen byte-equal (array sha256 prefix 287be1e4) plus bar
DP gamma 2.0 plus bar margin tau 0.55, decline threshold 0.6,
temperature 1.12. Known cells, not re-scored here: all221 auto
exact 21/221, per-point 76.6 percent, corrections 5.79, occupied
62.4 percent, decline 100 percent, confident-wrong 0 (spent
honest-check, never tune on it). Expanded94 development-set v14
auto exact 11/94. All221, pristine, and unseen sets are
honest-check only and spent or reserved; they are never scored,
tuned on, or selected on in this worker. Blue-gray sources
4UruOwdoyu8 and B7O7UitabM0 are honest-check only and are never
trained on or used to pick the mix. No real labels in training.

## What iter23 showed, and the near miss this follows up

Iter23 tested the occupied-to-empty penalty beta * p_empty on truly
occupied point strips at beta 1.0 (P1) and 3.0 (P3), epoch 1/2,
alpha toward trained 0.05/0.10/0.20, 12 candidates, all rejected.
Mechanism passed 12/12: synthetic pooled auto_jitter
occupied-to-empty rate 2.989 to 3.215 percent (synthetic) versus
v14 3.296 percent (synthetic). The cost was the mirror failure:
synthetic pooled empty accuracy fell in all 12 (92.690 to 93.266
percent synthetic versus v14 93.333 percent synthetic), expanded94
auto exact fell to 10/94 in 7/12 (development-set, floor 11/94),
synthetic confident-wrong pooled rose in 4/12 (43 versus 42
synthetic). Best guardrail-passing gain was +0.0009, below the
+0.0015 threshold. Best scores were +0.0031 at exact 10/94
(development-set). Kill criterion was not triggered.

Nearest miss, identified from RESULTS-train-iter23.md: P1e1a10
(beta 1.0, epoch 1, alpha 0.10). It kept expanded94 auto exact
11/94 (development-set), gained +0.001502 score (just above the
+0.0015 threshold), and failed exactly one guardrail: synthetic
confident-wrong pooled 43 versus v14 42 (synthetic). The alpha
sweep below is centered on its alpha 0.10, epoch 1 snapshot, and
the empty-protecting arm holds its beta 1.0 dose fixed.

## Design: one change at a time versus the iter23 P1 design

Three arms, each differing from the iter23 P1 design (beta 1.0,
gamma 0, same recipe) in exactly one respect, so each effect is
attributable inside the run:

- L2: beta 0.25, gamma 0. Only change versus P1: beta lowered to
  one quarter. Tests whether a much gentler dose keeps enough
  mechanism and score gain while no longer paying in exact boards,
  empty accuracy, and confident-wrong.
- L5: beta 0.5, gamma 0. Only change versus P1: beta halved.
  Together L2 and L5 give the lower-beta dose response below the
  near-miss dose. Iter23 registered betas below 1.0 as expected
  inside warm-start noise; iter23 results contradict that prior at
  alpha 0.10 to 0.20 (score gains +0.0015 to +0.0031 at beta 1.0),
  so the sub-1.0 range is now the interesting region, and the
  finer alpha grid below compensates dose in the other direction.
- E1: beta 1.0, gamma 0.5 empty-protecting term (defined below).
  Only change versus P1: the empty-protecting term is added, at
  the exact beta dose of the near miss. Tests whether directly
  pricing the mirror error in the loss removes the empty and
  confident-wrong cost without giving up the occupied gain.

No combined low-beta plus gamma arm is run: that would change two
things versus P1 at once and attribution would be lost. If a lower
beta and the gamma term each help separately, combining them is a
later iteration under its own pre-registration. Alpha blending and
epoch snapshots are the standard warm-start snapshot axes, not a
second lever. Guardrail bands are identical to iter23, none
loosened and none tightened, so pass/fail counts are comparable;
the empty-protecting change is in the loss (E1), paired with the
retained synthetic empty-accuracy floor guardrails that price the
mirror failure in selection for every arm.

## Penalty and empty-protecting term, fixed now

Occupied-to-empty penalty, unchanged from iter23: for point strips
only (24 point strips; tray strips 26 and 27 excluded, bar strips
never in point training), true label nonzero, add beta * p_empty
to the per-strip loss, gradient beta * p_empty * (e_empty - p),
added before the same per-strip weight normalization as every
other term. p_empty is the softmax probability of the empty class
(class index LABEL_OFFSET).

Empty-protecting term (E1 only, gamma 0.5): for point strips only,
true label empty, add gamma * (1 - p_empty) to the per-strip loss.
Gradient with respect to the strip logits, added before the same
per-strip weight normalization:

  -gamma * p_empty * (e_empty - p)
  = gamma * p_empty * (p - e_empty)

This is the exact gradient of gamma * (1 - p_empty). It is the
mirror image of the occupied penalty: bounded by gamma in
magnitude, proportional to p_empty, and it pushes mass back onto
the empty class exactly on strips the model is drifting away from
empty. The linear form is chosen for the same reason as in iter23:
bounded gradient, no explosion on confident strips. Scale
reasoning, fixed now: the existing empty-group auxiliary already
contributes EMPTY_LAMBDA 0.3 times (p - e_empty) on truly empty
point strips, so gamma 0.5 at p_empty near 0.9 adds about 0.45 in
the same direction, roughly doubling the empty-protecting push on
confident-empty strips and adding little on strips already read as
occupied (small p_empty), where cross-entropy already dominates.
Gamma above 0.5 risks re-creating occupied-to-empty errors by
over-protecting empty; gamma below 0.5 is likely inside the noise
that produced a one-count confident-wrong failure. One gamma only.
All other loss terms unchanged from iter23: sign-group lambda 0.9,
empty-group lambda 0.3, focal factor (1 minus p_true) to the 0.5,
label smoothing 0.02, dropout 0.10, lambda_geo 36, standard
teacher replay (jitter exact 6.0, near 2.5; id exact 3.0, near
1.5). Mean p_empty on truly occupied point strips and on truly
empty point strips per epoch are logged as training diagnostics
(synthetic); they play no part in selection. Both penalty
gradients are verified against finite differences before the
registered run.

## Training plan, fixed now

Identical to iter23 except the three arms, the alpha grid, and
fresh seeds. Warm start point head from v14 G36e1a10, teacher for
exact replay is v14, bar head frozen byte-equal from F2e2a275 in
every candidate, verified per array and by array hash in saved
files. Architecture unchanged. Bar strips excluded from point
training. CPU only, render workers 2, BLAS threads capped at 2.
Height weights empty 1.0, h1 3.4, h2 4.0, h3 4.2, h4 and above
4.4, tray occupied 1.5, auto_jitter tall boost 2.0 for height at
least 4 and 1.5 for height 3, position sampler 40 percent
original plus 60 percent height-balanced, tall chunk tall-stack
sampler. Schedule 2 epochs, learning rates epoch 1 0.00008,
epoch 2 0.00005. Order seed 24190, same for all arms. Control
strip mix only: main id plus auto_jitter, chunks auto_jitter only.

Total 2000 rows nominal per arm, identical rendered data for all
three arms (gen_mix rounding may realize 2002 rows as in iter21 to
iter23; realized count is reported). Composition is the iter23
composition (pre-midlum iter21 base, zero midlum family rows),
fresh board seed0s disjoint from iter21 training (981000 to
985000), iter22 training (1081000 to 1085000), iter23 training
(1181000 to 1185000), and all selection seed0s below:
- Main 750 boards id plus auto_jitter, 1500 rows nominal,
  seed0 1281000. Main themes 180 as iter23, same theme seeds
  (classic 12, hue-augmented 12 seed 2118181, saturated 12
  seed 2128282, real-board 36, hard pairs 18, Malta/Oslo 9 rng
  seed 21100, close-pair 18 seed 211001, Gibraltar-like 9 seed
  211002, London-like 12 seed 211003, shadow 12 seed 211004,
  hard17 30 seed 211005), same main slice mix as iter23.
- Hard chunk 200 auto_jitter rows, slices clean/mild 0.5,
  train/mild 0.3, dim/shadow_mild 0.2: pooled hard17/hard18 themes
  (24 plus 24 themes, seeds 211104 and 211106) 120 rows seed0
  1282000, hue_close_lum palette themes (24 themes, seed 211107)
  40 rows seed0 1282100, low_contrast_low_stacks palette themes
  (24 themes, seed 211108) 40 rows seed0 1282200. Midlum rows 0.
- Shadow chunk 100 auto_jitter rows, shadow themes seed 211105,
  seed0 1283000, same slice mix as iter23.
- Tall chunk 100 auto_jitter rows, main themes, seed0 1284000,
  same slice mix as iter23.
- Targeted chunk 100 auto_jitter rows, Gibraltar-like seed 211102
  plus London-like seed 211103, seed0 1285000, same mix as iter23.

Candidates: 24 total. Three arms (L2, L5, E1) crossed with epoch
snapshots 1 and 2 crossed with alpha toward trained 0.05, 0.075,
0.10, 0.125 (named a050, a075, a100, a125). The grid brackets the
near-miss alpha 0.10 with a half-step below (0.075) and above
(0.125) and retains the 0.05 anchor where iter23 guardrail-passing
candidates sat; alpha 0.20 is dropped because it lost an
expanded94 auto exact board in 4 of 4 iter23 candidates at beta
1.0 and 3.0 (development-set) and the question now is the region
around 0.10, not higher dose. Baseline v14 measured on identical
selection sets in the same run; v14 baseline reproduction is
verified and reported before any candidate is judged against it.
Anything else evaluated is diagnostic only and flagged as such,
never adoptable here. No other betas, gammas, alphas, lambdas,
learning rates, or variants are adoptable.

## Selection sets, fixed now

Selection ONLY on fresh-seed held-out synthetic plus expanded94
macro and leave-one-source-out (LOSO), development-set. No all221,
pristine, unseen, or honest-check cell is scored during selection.
Synthetic sets, original position sampler, id and auto_jitter
variants, sizes and mixes as iter23 selection, fresh board seed0s
disjoint from iter21 selection (2110900 to 2118000), iter22
selection (2210900 to 2218000), iter23 selection (2310900 to
2318000), and all iter24 training seed0s above:
- General: 400 boards, seed0 2410900, held-out classic plus real,
  hard, Malta/Oslo themes, clean/mild 0.7, train/mild 0.3.
- Close-pair: 240 boards (40 per family), seed0 2411900 plus 1000
  per family index, close themes seed 2420003, clean/mild 0.7,
  train/mild 0.3.
- Shadow: 160 boards, seed0 2412900, shadow themes seed 2420102,
  dim/shadow_mild 0.5, train/shadow_mild 0.3, clean/shadow_mild
  0.2.
- Gibraltar-like: 80 boards, seed0 2413900, themes seed 2420103,
  clean/mild 0.6, train/mild 0.4. London-like: 80 boards, seed0
  2414900, themes seed 2420104, tilt/mild 0.7,
  tilt/registration 0.3. Targeted pooled is shadow plus Gibraltar
  plus London (320 boards).
- Hard17: 160 boards, seed0 2415900, hard17 themes seed 2420105,
  clean/mild 0.5, train/mild 0.3, dim/shadow_mild 0.2. Hard18:
  160 boards, seed0 2416900, hard18 themes seed 2420106, same mix.
  Hard pooled is hard17 plus hard18 (320).
- Midlum family held-out: 240 boards, family themes seed 2420107
  (48 themes, disjoint from training theme pools), slices
  clean/mild 0.40, train/mild 0.40, broadcast/mild 0.20, id and
  auto_jitter, main-variant seed0 2417900 plus subvariant seed0
  2418000 in 70/30 board proportion. Retained for comparability of
  the synthetic confident-wrong pool and as a synthetic diagnostic
  only; not a guardrail, since no midlum training rows are used.
Expanded94 auto and manual corners with macro and LOSO,
development-set, iter23 eval code path copied standalone.
Synthetic reporting as iter23: raw per-point, empty, occupied,
positive and negative occupied, sign flips, occupied-to-empty
count and rate, empty-to-occupied count and rate, wrong-height
same-sign, height slices, raw board exact count, raw mean point
corrections, synthetic confident-wrong count (raw board not exact
and minimum chosen point probability after temperature 1.12 at
least 0.6). Occupied and empty denominators reported per set so
pooled rates are exact. Mean predicted borne-off on synthetic
boards with true borne-off 0 reported as iter23 (DP decode, bar DP
gamma 2.0, temperature 1.12, frozen bar head, synthetic general
plus midlum auto_jitter rows), reported, not a guardrail.

## Guardrails, fixed now (all versus same-run v14 baseline)

Identical to iter23, no band loosened or tightened. A candidate is
eligible only if every guardrail passes:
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
  strictly below same-run v14.
- Anti-collapse, synthetic empty floor: pooled empty accuracy
  (auto_jitter, same pool) at least baseline minus 0.005, and
  pooled occupied accuracy (auto_jitter, same pool) at least
  baseline minus 0.002. Occupied-to-empty gains bought by
  empty-to-occupied losses beyond these bands are rejected.

## Selection and adoption rule, fixed now

Ranking score, same formula as iter21 to iter23: 0.25 times
expanded94 auto macro occupied (development-set) plus 0.15 times
expanded94 auto macro per-point (development-set) plus 0.20 times
synthetic hard pooled auto_jitter occupied plus 0.15 times
synthetic shadow auto_jitter occupied plus 0.10 times synthetic
general auto_jitter per-point plus 0.15 times synthetic close-pair
auto_jitter occupied. Pick at most ONE candidate: the highest
ranked guardrail-passing candidate, only if its score exceeds
same-run v14 by at least 0.0015. If none pass, reject all, keep
v14, and spend no honest cell. If one passes, this worker does not
adopt it and does not score all221 or any honest-check set; it
flags the candidate clearly to the coordinator, and the
coordinator decides the honest check. Reject on exact loss even if
occupied-to-empty falls. A development-set or synthetic gain alone
is not a real-photo accuracy claim. Kill criterion, registered in
advance: if no candidate passes all guardrails with gain at least
0.0015, and either the mechanism guardrail or the expanded94
development-set exact floor fails for at least 20 of 24 candidates,
the occupied-to-empty penalty family inside this warm-start recipe
is dead and should not be retried without a different mechanism.
If instead candidates pass guardrails but all gains stay below
0.0015, that is reported as a dose ceiling result, not a kill.

A smoke test on reduced board counts is permitted before the
registered run to check code paths; smoke outputs are deleted, no
hyperparameter or design choice may change after the smoke test
except bug fixes that restore the registered design, and smoke
numbers play no part in selection. CPU budget: about 60 to 90
minutes maximum for the registered run plus evaluation.
