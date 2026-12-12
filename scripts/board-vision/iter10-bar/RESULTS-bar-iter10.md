# Iteration 10 worker 2: bar DP coupling (2026-12-12)

## Verdict first

Adopt the single-observation bar DP score in bar_dp.py
(CANDIDATE_CONFIG: bar_single_obs=True, bar_pair_gamma=2.0, all
other terms at base values). It is a decode-only change, no model
retraining, drop-in for the harness decode_totals_dp.

Expanded94 is partly development-set, flagged in every number
below. Synthetic is a fresh held-out set (seed0 1010900, 700 boards
per variant, v9 selection theme mix, never trained on and not the
v9 selection seeds). Pristine, unseen, and additions rows were
filtered out of the per-frame files and never evaluated or tuned
on in this worker; the coordinator should run the candidate once
on those held-out sets as the honest check.

Effect of the candidate versus the v9 base DP:

| Subset | Exact | Per-point | Corrections | Bar nonzero | Bar empty FP | Bar signed acc |
|---|---|---|---|---|---|---|
| expanded94 auto base | 10/94 | 77.8% | 5.447 | 10/19 | 3/169 (1.8%) | 87.2% |
| expanded94 auto candidate | 10/94 | 77.8% | 5.436 | 9/19 | 1/169 (0.6%) | 89.4% |
| expanded94 manual base | 11/94 | 80.7% | 4.777 | 8/19 | 2/169 (1.2%) | 86.2% |
| expanded94 manual candidate | 11/94 | 80.8% | 4.734 | 8/19 | 0/169 | 88.3% |
| synthetic id base | 202/700 | 93.9% | 2.081 | 349/633 | 154/767 (20.1%) | 51.1% |
| synthetic id candidate | 227/700 | 94.2% | 1.920 | 284/633 | 24/767 (3.1%) | 60.7% |
| synthetic jitter base | 140/700 | 89.2% | 3.251 | 341/633 | 172/767 (22.4%) | 49.1% |
| synthetic jitter candidate | 163/700 | 89.4% | 3.111 | 271/633 | 34/767 (4.4%) | 59.6% |

Decline stays 100% and confident-wrong stays 0 on expanded94 in
both corner modes. Synthetic decline 99.4% id, 99.9% jitter,
confident-wrong 1 board id and 0 jitter, unchanged from base.
Macro corrections on expanded94 improve auto 6.360 to 6.347 and
manual 5.515 to 5.482. Nested leave-one-source-out on expanded94
(selecting the pair gamma on the other 13 sources, every fold
chose the single-observation family) reproduces the candidate
numbers exactly in both corner modes, so the gain is not one
source carrying the selection.

The honest cost: bar nonzero recall falls where the base DP was
getting a true side right as part of a both-sides prediction
(expanded94 auto 10/19 to 9/19; synthetic nonzero counts fall
more because the renderer puts both sides on the bar in 148/700
boards, a rate no real subset shows; expanded94 truth has 0
both-bar frames in 94). Net corrections, exact, per-point, empty
FP, and signed accuracy all improve or hold everywhere measured,
which is why this is an adopt despite the recall trade. A finite
both_bar_gamma=4 in the old pseudo-likelihood score is the
fallback if the coordinator's held-out run shows real both-bar
frames matter: identical expanded94 numbers, synthetic exact
227/700 and 163/700, corrections 1.921 and 3.104, FP 34 and 39,
nonzero 295/633 and 280/633. It keeps a both-bar escape hatch
when bar evidence is overwhelming, at a small FP cost.

## Diagnosis: the FP are phantom opposite sides, not empty reads

The v8 bar head predicts one signed distribution q per crop
(positive count light set, negative count dark set, zero empty),
trained on synthetic boards with both-bar boards excluded, and
inference assigns the same q to both bar strips. The totals DP
then scores a bar pair (a, b) with the pseudo-likelihood
log q(a) + log q(-b). That reads sign uncertainty as both sides
present: when q splits mass between +1 and -1 and q(0) is small,
the both-sides score beats either single side. Example shape:
q(+1)=q(-1)=0.45, q(0)=0.10 gives both-sides a log margin of
about 3.0 over empty versus 1.5 for one side.

Measured consequences:

- Expanded94 auto: all 3 empty-bar FP strips sit on the 3
  both-sides-predicted frames, opposite a true nonzero bar.
  Zero FP on the 75 truth-empty-bar frames. Manual: both FP are
  the same phantom pattern, 0 FP on truth-empty frames.
- Synthetic id: 143 of 154 FP strips are on both-predicted
  frames, 148 opposite a true nonzero, only 6 on truth-empty
  frames. Both-sides predicted on 273/700 boards versus 148/700
  truth. Jitter is the same shape (156 of 172 FP on
  both-predicted frames).
- Raw signed argmax of q has 0 empty FP on expanded94 auto and
  manual (raw nonzero correct 8/19 auto, 7/19 manual). The DP
  creates the FP; the head alone does not.
- Coupling channel for the v8 to v9 FP rise: on the expanded93
  intersection, bar probabilities are identical between the v8
  and v9 per-frame files except one DZvi938AG-k frame (mint sign
  convention change between files, max diff 0.059), bar
  predictions changed on 0 frames, FP held at 3 auto and 2
  manual. So on expanded frames there was no rise to explain;
  the reported rise on additions and all143 auto must enter
  through point probabilities changing the totals cost of the
  phantom both-sides read (slack room and point-drop cost). The
  single-observation score removes that channel entirely: a
  phantom opposite side can no longer be bought with slack.
  This worker did not inspect additions frames to confirm, per
  the tuning rule; the mechanism predicts the candidate removes
  those FP too, and the coordinator held-out run will verify.

## Calibration: real, but a penalty is the wrong fix

The bar head is badly calibrated as a probability. On expanded94
auto, mean predicted P(signed nonzero) is 0.55 against an
empirical signed-nonzero rate of 0.20; frames with predicted
P(nonzero) in 0.25 to 0.50 (50 frames) are empirically 0%
nonzero, and 0.50 to 0.75 (32 frames) are 22% nonzero. Mean
p0 is 0.51 on truth-empty and 0.22 on truth-nonzero frames. The
renderer prior explains the direction: sample_position gives
signed-nonzero 60.1% and strip-nonzero 43.6% (both-bar 20.6%),
bar training examples were 55.5% nonzero signed with nonzero
loss x2, against expanded94 signed-nonzero 20.2% and
strip-nonzero 10.1%.

But the naive prior correction (flat log penalty on nonzero bar,
theoretical lambda about 1.6 from prior odds) is rejected
empirically. FP log margins over empty on expanded94 auto are
0.14, 0.50, 0.68, while true nonzero margins have median about
0.18 and 9 of 19 are negative; any flat penalty that removes FP
removes more true reads. Sweep: flat 0.25 already drops auto
nonzero 10/19 to 8/19 for FP 3 to 2 and worsens corrections and
macro corrections; flat 0.75 gives FP 0 but nonzero 6/19; flat
1.5 gives nonzero 1/19. Nested LOSO for the flat family chose
lambda 0 in every auto fold. Per-checker penalty, bar cap below
4, and bar-plus-borne-off gamma show the same or worse trade and
are rejected. Bar temperature above 1 helps synthetic but is
dominated by the structural fix and costs manual nonzero at
temp 2; rejected as a standalone.

The reason calibration does not bite at argmax: nonzero mass is
split across counts and signs, so p0 remains the plurality class
on empty frames even while total nonzero mass is overpredicted.
Only the DP pseudo-likelihood sums the split mass into a
both-sides read. Fix the score, not the prior.

## The candidate score

bar_dp.py decode_batch / decode_totals_dp_bar. Point strips keep
the exact harness DP (summed log prob, each side at most 15,
borne off as slack); base config reproduces stored v9 predictions
on all 94 expanded frames in both corner modes, verified in
finalize_bar.py. The bar pair (a, b) is scored jointly with point
totals as one signed observation:

  score(a, b) = log q(a - b) - bar_pair_gamma * min(a, b)

with bar_pair_gamma=2.0. Net signed count is what the head was
trained to predict; matched pairs on top of the net count are
penalized, so both-sides predictions effectively require the
pair penalty to be overcome and in practice do not occur in any
measured subset (both-predicted frames 0 everywhere under the
candidate). Bar counts still count toward each side total, so
totals coupling to points is preserved. Optional terms remain
available in the config for coordinator experiments: bar_flat,
bar_per, bar_temp, bar_cap, both_bar_gamma, slack_mu,
slack_quad, bar_off_gamma, all defaulting to base behavior.

## Slack prior: promising, separate decision, default off

Penalizing borne-off slack (slack_mu>0, a prior against borne
off, equivalently a small bonus per checker on the board) is the
one total-constraint term that helped expanded94: candidate plus
slack_mu=0.1 gives auto exact 10/94, per-point 77.9%,
corrections 5.404, nonzero 10/19, FP 1/169; manual exact 11/94,
per-point 81.6%, corrections 4.543, nonzero 8/19, FP 1/169
(FP rises from 0 manual). Synthetic corrections worsen slightly
(1.920 to 1.931 id, 3.111 to 3.123 jitter) with exact holding or
rising by one. Nested LOSO chose slack_mu at the grid top (0.3)
in most folds, which reads as expanded94 development-set pull
rather than a settled value, and manual exact falls at
slack_mu>=0.15. Recommendation: do not bundle it into the bar
fix. If the coordinator wants it, validate slack_mu=0.1 as its
own change on held-out sets, since it moves point reads, not
just bar reads.

## Bar metrics separately, per subset

Candidate versus base, from metrics-bar-iter10-final.json.
Nonzero recall is exact-count correct over nonzero strips; empty
FP rate is over empty strips; signed accuracy is predicted
signed bar sum equals truth signed sum per frame.

- Expanded94 auto (development-set): recall 10/19 to 9/19,
  nonzero-to-empty 8 to 9, FP rate 1.8% to 0.6%, strip accuracy
  93.6% to 94.1%, signed accuracy 87.2% to 89.4%. Truth-empty
  frames 75: bar pair exact 100% both. Truth-single frames 19:
  pair exact 36.8% to 47.4%.
- Expanded94 manual (development-set): recall 8/19 to 8/19,
  nonzero-to-empty 10 to 10, FP rate 1.2% to 0%, strip accuracy
  93.1% to 94.1%, signed accuracy 86.2% to 88.3%. Truth-single
  pair exact 31.6% to 42.1%.
- Synthetic id: recall 349/633 to 284/633 (both-bar truth
  148/700 boards drives this; on truth-single frames nonzero
  correct 201/310 to 198/310 and pair exact 26.7% to 64.5%),
  FP rate 20.1% to 3.1%, strip accuracy 68.7% to about 74%,
  signed accuracy 51.1% to 60.7%. Truth-empty pair exact 97.7%
  both. Truth-both pair exact 27.0% to 0% by construction.
- Synthetic jitter: recall 341/633 to 271/633, truth-single
  nonzero correct 205/310 to 192/310, pair exact 25.4% to
  62.5%, FP rate 22.4% to 4.4%, signed accuracy 49.1% to 59.6%.

Remaining bar error is mostly nonzero-to-empty and wrong count
on true single-bar frames, which is head representation, not DP
coupling. That needs training-side work (more bar positions,
both-bar training labels with a two-sided head), not another
decode penalty.

## Files

- bar_dp.py: candidate DP patch, CANDIDATE_CONFIG, drop-in
  decode_totals_dp_bar, batched decode_batch with point-DP cache.
- candidate-config.json: adopted config plus optional slack note.
- analyze_bar.py, analyze_bar2.py, analyze_bar3.py,
  finalize_bar.py: diagnosis, sweeps, nested LOSO, final table.
- metrics-bar-iter10.json, metrics-bar-iter10-part2.json,
  metrics-bar-iter10-part3.json, metrics-bar-iter10-final.json.
- synthetic-probs-iter10.npz: cached fresh synthetic probs and
  labels (seed0 1010900) so sweeps do not re-render.
- analyze.log, analyze2.log, analyze3.log.

No checkpoint or label edits, no push, nothing outside
iter10-bar was modified. Mandatory human review retained;
decline threshold and temperature unchanged.
