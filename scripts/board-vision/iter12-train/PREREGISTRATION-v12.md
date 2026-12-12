# V12 pre-registration (iteration 12, worker 1, written before candidate training or evaluation)

Context: v10 plus single-observation bar DP is the adopted
candidate. All eight iter11 close-pair candidates were rejected:
expanded94 auto exact fell to 5-6/94 versus 11/94 for v10
(development-set), despite synthetic, macro, and occupied gains.
Se1a35 (sign-aware loss, epoch 1, alpha 0.35 toward v10) is the
design starting point only, not an adopted model. All196 auto for
v10 plus bar DP: exact 17/196, per-point 76.3 percent, mean
corrections 5.87, occupied 61.9 percent, bar nonzero 16/46, bar
empty false positives 7, decline 100 percent, confident-wrong 0.
Mandatory human review is retained in every configuration.
Decline threshold 0.6, temperature 1.12, single-observation bar
DP with matched-pair gamma 2.0 at evaluation. Downloaded frames
are local evaluation data only, never committed. No real labels
are used in training. No push, no checkpoint, label, or manifest
edits by this worker.

Question: can exact-board protection during continuation training
keep the sign-aware close-pair gains without spreading errors
onto previously exact auto-corner boards?

Design, fixed now. Warm start point head from v10, bar head
frozen byte-equal from v10 in every candidate, verified by array
equality and hash in the saved files. One shared synthetic
training set, 1600 boards x2 variants (id, auto_jitter with
measured auto-corner affine), v10 slice mix, 50 percent original
plus 50 percent height-balanced position sampler retained, train
seed0 771000, order seed 12190, lr 0.0003 epoch 1 and 0.00018
epoch 2, workers 2, threads capped at 2. Bounded CPU run.

Themes of 180, close-pair share lowered from iter11: classic 30,
hue-augmented 18, saturated 18, real-board 54, hard pairs 27,
Malta/Oslo 9, close-pair 24 (4 each grey/brown, red-on-red, pale
grey, green/orange, red/black, mint/grey; training theme seed
121001). Close-pair share is 24/180 (13.3 percent), down from
54/180 (30 percent) in iter11, with the freed share moved to
classic and real-board anchor themes. Close-pair theme
construction is unchanged from iter11 (small luminance gaps,
both luminance orders, green positive and lighter in 65 percent
of green/orange themes).

Exact-board protection, two mechanisms, both computed from the
v10 teacher on the synthetic training variants only, before
training, with no real data involved:

1. Exact-board replay weighting (board-level). For each training
variant row, count point strips (24) where the v10 teacher raw
argmax is correct. Rows the teacher reads exactly (24/24) get a
strip loss factor of 3.0, near-exact rows (23/24) get 1.5, all
other rows get 1.0. This is weighted replay of exact-board
synthetic cases: gradient mass is concentrated on keeping whole
boards exact, not only on average per-point loss.
2. Teacher anchor distillation (DP-margin protection). On point
strips where the teacher is correct and teacher probability on
the true class is at least 0.70, add an auxiliary gradient
lambda_anchor times (p minus p_teacher), lambda_anchor 0.5,
added to the main gradient before the same per-strip weight
normalization as the sign loss. This penalizes moving the full
output distribution, including runner-up mass that the totals
DP reads, on strips the teacher already reads confidently and
correctly. Tray strips are excluded from the anchor.

Candidate grid, fixed now: two variants on identical data and
order seed, both with the iter11 sign-aware loss (height-aware
weights empty 1.0, h1 2.2, h2 3.0, h3 3.0, h4+ 3.6, tray 1.5;
auxiliary sign-group lambda 0.7 on occupied point strips;
empty-group lambda 0.3 on empty strips) and both with exact
replay weighting. Variant R is replay only, no anchor. Variant
E is replay plus anchor, the full protection. Snapshots per
variant: epoch1 alpha 0.35 and 0.5, epoch2 alpha 0.35 and 0.5,
interpolated toward v10 point weights. Eight candidates total:
Re1a35, Re1a50, Re2a35, Re2a50, Ee1a35, Ee1a50, Ee2a35, Ee2a50.
No other alphas, epochs, lambdas, or variants will be evaluated
for selection; anything else is post-hoc and flagged as such.

Selection, fixed now: ONLY held-out synthetic with fresh seeds
plus expanded94 macro and leave-one-source-out (LOSO).
Expanded94 is partly development-set and every expanded94
number is a development-set number, flagged wherever reported.
Synthetic general set 400 boards, fresh seed 1210900, original
sampler, held-out classic plus real, hard, and Malta/Oslo
themes, id and auto_jitter. Synthetic close-pair set 300 boards
(50 per family), fresh seed 1211900, close-pair themes drawn
with seed 333003 so exact colors are disjoint from training
themes, original sampler, id and auto_jitter, reported per
family and pooled. Synthetic reporting adds raw board exact
(all 24 point argmax correct) and raw mean point corrections
per board, so exact-board behavior is visible synthetically as
well as on expanded94. Pristine, unseen, additions, tilted, and
any new data are never evaluated, tuned on, or used for
selection by this worker. Honest cells are not spent by this
worker under any outcome.

Guardrails for adoption, fixed now, all versus v10 measured on
the same selection sets in this run: decline 100 percent and
confident-wrong 0 on expanded94 auto and manual; expanded94
auto exact at least 10/94 (hard guardrail, development-set),
with at least 11/94 preferred (see ranking rule); expanded94
manual exact at least 9/94; expanded94 auto empty accuracy at
least 90.6 percent; synthetic general auto_jitter per-point no
more than 0.3 points below v10 and empty no more than 0.5
points below v10; synthetic general auto_jitter raw board
exact count no more than 3 boards below v10 on the same 400
boards. Ranking score among candidates passing all guardrails,
same formula as iter11: 0.35 times expanded auto macro occupied
plus 0.25 times expanded auto macro per-point plus 0.25 times
synthetic close-pair auto_jitter occupied plus 0.15 times
synthetic general auto_jitter per-point. Preference rule: if
any guardrail-passing candidate has expanded94 auto exact at
least 11/94, ranking is restricted to those candidates;
candidates at exactly 10/94 are considered only if none reach
11/94, and that shortfall against the preference is flagged in
the report. Recommend adopting the best ranked candidate only
if its score exceeds the v10 score by at least 0.003, synthetic
close-pair sign flips fall versus v10 in auto_jitter, and no
guardrail is breached. Otherwise recommend rejecting all and
keeping v10. If a candidate is adopted, its model npz and
config are saved clearly in this directory for the coordinator;
the coordinator honest cells remain the final adoption check,
and a development-set gain alone is not a real-photo accuracy
claim.
