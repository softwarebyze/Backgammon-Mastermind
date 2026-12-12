# Iteration 12 worker 2: bar head fixed mix (2026-12-12)

## Verdict first

Provisionally adopt F2e2a275, pending the coordinator
honest-cell check, which this worker did not run. It is the
top-ranked candidate under the pre-registered selection score
among five candidates that passed every pre-registered
guardrail on selection data and on a fresh-seed confirmation.
Unlike iteration 11, the synthetic empty FP did not return:
it fell on both fresh synthetic seeds. Mandatory review and
decline 0.6 stay. No C_dy. Point weights verified byte-equal
to v10 for every candidate, including an independent recheck
of the adopted file.

F2e2a275 means: bar head warm-started from v10, trained
2 epochs on the fixed mix with loss bar_nonzero 2.2 and
bar_empty 1.8, then interpolated alpha 0.275 toward trained
and 0.725 toward the frozen v10 bar head. Model file
model_bar_F2e2a275.npz, sha256
b0c25cbb2d397f9dc4b653f180ac4d7ea3f8bf1bc828e4bf25ae54445b7e9db2,
bar head diff versus v10 total L2 0.792, RMS 0.00251.
Config is in candidate-config.json. Decode is unchanged:
single-observation bar DP, log q(a-b) minus 2.0 per matched
pair, temperature 1.12.

Alpha wording note, flagged in PREREGISTRATION.md before
training: the task text said alpha 0.2 to 0.35 toward the
frozen v10 bar head, but the iteration 11 source documents
recommend 0.2 to 0.35 toward trained, because 0.5 toward
trained already returned synthetic FP. This iteration
followed the source documents: alpha toward trained in
{0.20, 0.275, 0.35}, frozen weight 0.65 to 0.80. If the
coordinator intended the literal reading, that grid puts
0.65 to 0.8 weight on trained heads and was not run.

Selection used only fresh synthetic seed0 1210900 (700
boards, id and auto_jitter) plus expanded94 macro and LOSO.
Expanded94 is partly development-set; every expanded94
number below is a development-set number. Confirmation used
fresh synthetic seed0 1211900, run once for the baseline and
the five selection passers only. Pristine, unseen, and
additions were never evaluated, tuned on, or used for
selection. Honest cells were not spent. No real labels were
used in training. Synthetic numbers are not real-photo
accuracy.

## Fixed mix, as trained

3200 boards x2 variants (id, auto_jitter), seed0 662200,
same slice mix and 200 theme slots as iteration 11 including
the generic close pairs. Forced signed bar sampler: empty
45 percent target, realized 2858/6400 rows (44.7 percent);
heights 4 to 5 target 10 percent, realized 604/6400
(9.4 percent), versus iteration 11 empty 32 percent and
heights 4 to 5 total 6 percent. Signed row counts: 0: 2858,
plus/minus 1: 678/768, 2: 458/494, 3: 294/246, 4: 172/210,
5: 100/122. Empty loss guardrail: F1 bar_nonzero 1.6 and
bar_empty 1.6; F2 bar_nonzero 2.2 and bar_empty 1.8
(iteration 11 was 2.0 to 3.0 against 1.0 to 1.2). Class
weights inverse sqrt frequency capped 0.6 to 2.0; in
practice every trained class hit the 0.6 floor, so class
weights were effectively uniform over trained classes, which
is part of why the empty class was no longer downweighted.
Twelve bounded candidates: F1/F2, epochs 2 and 4, alpha
toward trained 0.20, 0.275, 0.35.

## Baseline reproduction

V10 plus bar DP reproduced the checkpoint exactly on
expanded94 (development-set): auto exact 11/94, bar nonzero
9/19, empty FP 1, corrections 5.415, macro bar strip
95.7 percent; manual exact 11/94, bar nonzero 8/19, FP 0,
corrections 4.638, macro bar strip 94.4 percent; decline
100 percent and confident-wrong 0 in both modes
(development-set). Fresh synthetic selection seed0 1210900:
signed accuracy id 60.1 percent, jitter 57.7 percent;
pooled bar nonzero 531/1244 (42.7 percent), empty FP
56/1556 (3.60 percent), exact 256/700 id and 171/700
jitter, pooled corrections 2.341. Signed accuracy includes
both-bar truth boards (144/700), which caps it under the
single-observation score. Raw signed argmax excluding
both-bar, id: signed 73.2 percent, nonzero 195/331, empty
FP 13/225.

## Adopted candidate versus baseline

Selection synthetic seed0 1210900:

| Variant | Exact id/jit | Signed id/jit | Nonzero pooled | Empty FP pooled | Corrections pooled |
|---|---|---|---|---|---|
| Baseline | 256, 171 /700 | 60.1%, 57.7% | 531/1244 | 56/1556 | 2.341 |
| F2e2a275 | 260, 174 /700 | 61.1%, 58.7% | 539/1244 | 41/1556 | 2.318 |

Pooled signed accuracy 58.9 to 59.9 percent (up 1.0 point,
clears the 0.75 point gain threshold; nonzero recall up
0.6 points). Empty FP rate 3.60 to 2.63 percent. Raw signed
argmax id, both-bar excluded: signed 73.2 to 74.6 percent,
nonzero 195/331 to 200/331, empty FP 13/225 to 10/225.

Expanded94, partly development-set:

| Variant | Auto exact, nonzero, FP | Manual exact, nonzero, FP | Macro bar auto/manual |
|---|---|---|---|
| Baseline | 11/94, 9/19, 1 | 11/94, 8/19, 0 | 95.7%, 94.4% |
| F2e2a275 | 11/94, 10/19, 0 | 11/94, 8/19, 0 | 96.7%, 94.4% |

All expanded94 numbers in this table are development-set.
Auto exact 11/94 clears the at least 10/94 guardrail.
Corrections improve auto 5.415 to 5.394 (development-set),
manual flat 4.638 (development-set). LOSO on expanded94
(development-set): auto nonzero recall range 40.0 to
56.2 percent baseline to 46.7 to 58.8 percent F2e2a275, FP
range 0 to 1 to 0 to 0; manual nonzero recall range 33.3 to
50.0 percent both, FP 0 to 0 both. Decline stays 100
percent, confident-wrong stays 0 (development-set).

Confirmation, fresh synthetic seed0 1211900, candidates
fixed before running: baseline pooled nonzero 526/1268,
FP 57/1532, exact 449/1400, signed 58.3 percent,
corrections 2.266. F2e2a275 pooled nonzero 531/1268,
FP 53/1532, exact 453/1400, signed 58.7 percent,
corrections 2.259. All five selection passers also passed
every confirmation guardrail (FP at most baseline, recall
at least baseline, signed down at most 0.3 points, exact
down at most 7, corrections worse by at most 0.02).
Adoption ranking is by the pre-registered selection score,
where F2e2a275 scored 1.2733, ahead of F2e4a275 at 1.2729;
F2e4a275 was marginally stronger on the confirmation seed,
but re-ranking on confirmation was not pre-registered, so
it was not done.

Disclosure, not a guardrail: synthetic decline fell from
99.8 percent pooled baseline to 99.4 percent for F2e2a275
on the selection seed, and synthetic confident-wrong rose
from 2 to 5 of 1400 rows; on the confirmation seed decline
99.9 to 98.6 percent, confident-wrong 0 to 4. Expanded94
decline and confident-wrong did not regress
(development-set). The pre-registration guarded decline and
confident-wrong on expanded94 only. Mandatory review stays,
and the coordinator honest check should watch
confident-wrong; if it regresses there, reject.

## All twelve candidates, selection data

Synthetic pooled nonzero / FP, expanded94 auto nonzero / FP
(development-set), selection score, guardrail outcome.
Every candidate held synthetic FP at or below baseline;
none returned FP. The binding failures were the expanded94
auto nonzero and macro guardrails (development-set) at
higher alpha, where one source flips the auto nonzero count
from 10/19 back to 9/19 and macro bar strip from 96.7 to
95.0 percent (development-set).

| Candidate | Synth nz | Synth FP | Exp94 auto nz/FP (dev) | Score | Outcome |
|---|---|---|---|---|---|
| F1e2a20 | 537/1244 | 43/1556 | 10/19, 0 | 1.2690 | pass |
| F1e2a275 | 538/1244 | 40/1556 | 9/19, 0 | 1.2653 | fail dev macro/nonzero |
| F1e2a35 | 538/1244 | 39/1556 | 9/19, 0 | 1.2645 | fail dev macro/nonzero |
| F1e4a20 | 539/1244 | 43/1556 | 10/19, 0 | 1.2705 | pass |
| F1e4a275 | 543/1244 | 40/1556 | 9/19, 0 | 1.2673 | fail dev macro/nonzero |
| F1e4a35 | 541/1244 | 38/1556 | 9/19, 0 | 1.2685 | fail dev macro/nonzero |
| F2e2a20 | 538/1244 | 44/1556 | 10/19, 0 | 1.2681 | fail synthetic gain threshold |
| F2e2a275 | 539/1244 | 41/1556 | 10/19, 0 | 1.2733 | pass, adopted |
| F2e2a35 | 540/1244 | 41/1556 | 9/19, 0 | 1.2647 | fail dev macro/nonzero |
| F2e4a20 | 539/1244 | 45/1556 | 10/19, 0 | 1.2693 | pass |
| F2e4a275 | 543/1244 | 44/1556 | 10/19, 0 | 1.2729 | pass |
| F2e4a35 | 543/1244 | 40/1556 | 9/19, 0 | 1.2687 | fail dev macro/nonzero |

Exact was 11/94 auto and 11/94 manual for every candidate
(development-set), clearing the at least 10/94 guardrail.
Manual nonzero was 8/19 and manual FP 0 for every candidate
(development-set).

## Diagnostic height slices, not selection

Raw signed argmax accuracy by absolute signed height,
selection synthetic pooled, both-bar excluded, baseline to
F2e2a275: height 0 (n 450) 92.0 to 94.2 percent; height 1
(n 306) 53.6 to 53.6 percent; height 2 (n 148) 47.3 to
51.4 percent; height 3 (n 72) 48.6 to 52.8 percent;
height 4 (n 136) 79.4 to 77.9 percent; no height 5 or more
single-bar frames in this selection set. The iteration 11
empty regression is fixed and heights 2 to 3 improved;
height 1 is flat and height 4 dipped slightly. The fixed
mix did what it was designed to do on synthetic; the
expanded94 gain is one strip (development-set), so the
real-frame effect size is still unknown until the
coordinator honest check.

## Recommendation and next steps

1. Provisionally adopt F2e2a275 plus bar DP gamma 2.0,
   subject to coordinator honest-cell evaluation on
   pristine, unseen, and additions, including a
   confident-wrong watch. Expected effect if it transfers:
   bar nonzero up about 1 of 19 on expanded-like frames
   (development-set estimate), FP flat to down, exact
   unchanged. It does not move the target bar materially;
   occupied accuracy remains the blocker.
2. If honest cells regress, reject and keep plain v10 plus
   bar DP. Do not fall back to another candidate based on
   honest cells; that would spend them on selection.
3. The alpha pattern is informative: synthetic metrics keep
   improving to alpha 0.35, but the expanded94 auto proxy
   (development-set) flips down past alpha 0.275 in F2 and
   past 0.20 in F1. A future iteration could pre-register
   alpha 0.20 to 0.30 with more training boards to see
   whether the flip is one-strip noise; do not tune that on
   expanded94 alone.
4. Height 1 raw accuracy is flat at 53.6 percent and is now
   the weakest slice; both-bar boards (144/700 synthetic)
   still cap signed accuracy under the single-observation
   score. A two-sided bar head remains the structural fix.

## Files

- PREREGISTRATION.md: fixed mix, grid, guardrails, written
  before training, including the alpha wording note.
- candidate-config.json: adopted F2e2a275 config and caveats.
- model_bar_F2e2a275.npz: adopted model, point weights
  byte-equal to v10. model_bar_F*.npz: all twelve candidates
  for audit, point weights byte-equal to v10.
- bar_common.py, train_bar.py, finalize.py: code.
- metrics-bar-iter12.json: summary with confirmation and
  diagnostics. metrics-train-bar-iter12.json: full selection
  metrics for baseline and all twelve candidates.
- Caches: bar-train-cache.npz, synthetic-selection-cache.npz
  (seed0 1210900), synthetic-confirm-cache.npz (seed0
  1211900). Expanded94 point probs and bar feats were read
  read-only from the iteration 11 cache. Frames stayed
  local; nothing outside iter12-bar was modified; no
  checkpoint, labels, or PR edits; no push; mandatory
  review retained.
