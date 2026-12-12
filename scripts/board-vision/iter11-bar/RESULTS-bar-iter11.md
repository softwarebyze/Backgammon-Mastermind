# Iteration 11 worker 2: bar nonzero recall (2026-12-12)

## Verdict first

Provisionally adopt C_dy vertical shift averaging on the frozen
v10 model, pending the coordinator honest-cell check. No model
weights change. C_dy averages the raw signed bar distribution q
over both bar crops and feature-grid row shifts of -2, 0, and
+2 cells (about -8, 0, +8 px, edge replication), then applies
temperature 1.12 and the iteration 10 single-observation bar DP
(log q(a-b) minus 2.0 per matched pair). Config is in
candidate-config.json. Mandatory review and decline 0.6 stay.

Honest status against my own preregistration: C_dy was a
pre-registered variant and is Pareto-positive on selection and
fresh-seed synthetic, but it does not clear the pre-registered
synthetic gain threshold (nonzero recall up 2 points or signed
accuracy up 1.5 points). No candidate in this iteration cleared
all pre-registered guardrails. So this is a provisional adopt
recommendation for the coordinator to confirm on pristine,
unseen, and additions, which this worker never evaluated, not a
clean guardrail pass. If honest cells regress, reject and keep
plain v10 plus bar DP.

Expanded94 is partly development-set; every expanded94 number
below is a development-set number. Selection used only fresh
synthetic seed0 1110900 (700 boards, id and auto_jitter) plus
expanded94 macro and LOSO. A second fresh synthetic seed0
1111900 was used once to confirm four fixed candidates.
Pristine, unseen, and additions rows were filtered out and
never evaluated, tuned on, or used for selection here. No real
labels were used in training. Point weights were frozen; every
retrained candidate verified point weights byte-equal to v10.

## Baseline reproduction

V10 plus bar DP reproduced the checkpoint exactly on
expanded94 (development-set): auto exact 11/94, bar nonzero
9/19, empty FP 1, corrections 5.415; manual exact 11/94, bar
nonzero 8/19, FP 0, corrections 4.638; decline 100 percent and
confident-wrong 0 in both modes. Fresh synthetic selection set
(seed0 1110900): id exact 252/700, signed accuracy 64.1
percent, bar nonzero 278/605, empty FP 24/795; auto_jitter
exact 182/700, signed 60.4 percent, nonzero 273/605, FP
35/795; pooled nonzero recall 551/1210 (45.5 percent), FP
59/1590 (3.7 percent). Signed accuracy here is DP predicted
signed sum equals truth signed sum, including both-bar truth
boards (136/700), which drags it down. Raw signed argmax
excluding both-bar truth is 75.5 percent id and 70.9 percent
jitter, raw nonzero 203/331 and 189/331, raw empty FP 10/233
and 22/233. Synthetic decline 99.3 to 99.4 percent,
confident-wrong 1 id and 2 jitter, unchanged by C_dy.

## C_dy versus baseline

Selection synthetic seed0 1110900:

| Variant | Exact id/jit | Signed id/jit | Nonzero pooled | Empty FP pooled | Corrections id/jit |
|---|---|---|---|---|---|
| Baseline | 252, 182 /700 | 64.1%, 60.4% | 551/1210 | 59/1590 | 1.743, 2.786 |
| C_dy | 255, 183 /700 | 64.0%, 61.9% | 558/1210 | 58/1590 | 1.720, 2.790 |

Expanded94, partly development-set:

| Variant | Auto exact, nonzero, FP | Manual exact, nonzero, FP | Macro bar auto/manual |
|---|---|---|---|
| Baseline | 11/94, 9/19, 1 | 11/94, 8/19, 0 | 95.7%, 94.4% |
| C_dy | 11/94, 10/19, 0 | 11/94, 10/19, 0 | 96.6%, 96.6% |

Corrections improve auto 5.415 to 5.394 and manual 4.638 to
4.606 (development-set). LOSO on expanded94 (development-set):
auto nonzero recall range 40.0-56.2 percent baseline to
46.7-62.5 percent C_dy, FP range 0-1 to 0-0; manual nonzero
33.3-50.0 to 46.7-62.5, FP 0-0 both. Decline stays 100
percent, confident-wrong stays 0.

Fresh-seed confirmation, seed0 1111900, candidates fixed before
running: baseline pooled nonzero 517/1180, FP 46/1620, exact
444/1400, mean signed 62.7 percent. C_dy pooled nonzero
527/1180, FP 45/1620, exact 445/1400, mean signed 62.9
percent (id signed 64.1 to 63.6, jitter 61.3 to 62.3). It met
all four confirmation criteria stated in confirm_fresh.py.
The gain is small and mostly in the jitter variant, which fits
the mechanism: vertical registration error is the thing shift
averaging should absorb. Raw signed argmax is mixed (selection
id 75.5 to 74.7 percent, jitter 70.9 to 71.6), so the DP
totals coupling is part of where the gain lands.

Implementation note: the tested C_dy shifts the extracted
28x12 feature grid with edge replication, after per-board
standardization and neighbor masking. Implementing it instead
as crop extraction offsets of dy -8, 0, +8 px is not identical
(standardization and masking would move too) and would need
its own evaluation. Bar forward cost triples; point head is
untouched.

## Decode-only grid: no penalty fix

Pre-registered grid in PREREGISTRATION.md, frozen head:

- Pair gamma 0, 0.5, 1.0, 1.5, 2.0, 3.0: identical results
  everywhere. With the single-observation score, matched pairs
  are never bought even at gamma 0, so gamma calibration is a
  dead lever now. Keep 2.0 as insurance for both-bar boards.
- Nonzero bonus (bar_flat negative): flat -0.15 gives expanded94
  nonzero 10/19 auto and 10/19 manual (development-set), FP 1
  and 1, but synthetic FP rises 59 to 71 pooled. Flat -0.25 and
  -0.4 trade worse. This is the FP return the task forbids.
- Flat +0.15 (nonzero penalty): synthetic FP 59 to 45, expanded94
  auto FP 1 to 0 (development-set), but nonzero recall falls
  synthetic 551 to 545 and expanded94 stays 9/19 and 8/19.
  Wrong direction for this task.
- Bar temperature 0.7 to 1.3, per-checker bonus or penalty, and
  count-1 shaping b1 0.15/0.3: all small, none Pareto. The best
  combo, flat -0.15 plus temp 0.85 plus gamma 1.5, reaches
  expanded94 nonzero 10/19 both modes with FP 1 and 1
  (development-set) and synthetic nonzero 561/1210, but FP
  rises to 66/1590. Rejected.
- Crop context: C_dx (column shifts) expanded94 auto nonzero
  10/19 FP 0, manual 8/19 FP 0 (development-set), synthetic FP
  down to 52 but nonzero down to 548. C_cross (both axes)
  synthetic nonzero 558/1210 FP 58/1590, exact 255 and 186/700,
  expanded94 nonzero 10/19 auto and 9/19 manual, FP 0 and 0
  (development-set). C_dy ranked first by the pre-registered
  selection score (1.3061, C_cross 1.3047, baseline 1.2920)
  and was the only context variant improving expanded94 manual
  nonzero to 10/19.

## Bar head retraining: large expanded gain, FP return

One shared synthetic set, 2600 boards x2 variants (id,
auto_jitter), forced signed bar sampler (0: 32 percent,
plus/minus 1: 17 percent each, 2: 9, 3: 5, 4: 2, 5: 1; other
side zero), themes with 19 percent new generic close pairs
(grey versus brown, cream versus pale grey/yellow, red versus
black, mint versus grey, green versus orange, blue versus
black-grey, tan versus brown) on top of hard pairs and
Malta/Oslo. Warm start from v10 bar head, point weights frozen
byte-equal in every candidate (verified). T1 loss nonzero 2.0
empty 1.0, T2 loss nonzero 3.0 empty 1.2, snapshots alpha
toward trained weights.

| Candidate | Synth nonzero pooled | Synth FP pooled | Synth signed mean | Exp94 auto nz/FP (dev) | Exp94 manual nz/FP (dev) |
|---|---|---|---|---|---|
| Baseline | 551/1210 | 59/1590 | 62.3% | 9/19, 1 | 8/19, 0 |
| T1e2a50 | 553/1210 | 77/1590 | 62.2% | 12/19, 1 | 11/19, 0 |
| T1e2a100 | 522/1210 | 94/1590 | 60.3% | 15/19, 0 | 12/19, 1 |
| T1e4a50 | 555/1210 | 72/1590 | 62.7% | 13/19, 0 | 11/19, 0 |
| T1e4a75 | 544/1210 | 73/1590 | 62.0% | 13/19, 0 | 11/19, 1 |
| T1e4a100 | 521/1210 | 82/1590 | 60.8% | 14/19, 0 | 12/19, 1 |
| T2e2a100 | 526/1210 | 105/1590 | 59.9% | 15/19, 0 | 12/19, 1 |
| T2e4a50 | 559/1210 | 74/1590 | 62.8% | 13/19, 0 | 11/19, 0 |
| T2e4a100 | 526/1210 | 98/1590 | 60.1% | 14/19, 0 | 12/19, 2 |

Exact stays 11/94 in both expanded94 modes for every candidate
(development-set); corrections improve slightly. Macro bar
strip accuracy rises to 97.8 percent auto for the a50
snapshots (development-set), LOSO nonzero recall range
60.0-75.0 percent auto versus baseline 40.0-56.2. But every
trained head returns synthetic empty FP, so all fail the
pre-registered guardrails and none is recommended for adoption
now. Bar head diff for T2e4a50 versus v10: total L2 1.681 over
96169 params, RMS 0.00533, sha256 starts 4bf998d7c2d0, point
weights byte-equal.

Diagnosis of the divergence: raw synthetic slices for T2e4a50
versus baseline improve at signed heights 1 to 3 (id height 1
55.9 to 57.1 percent, height 2 52.5 to 57.6, height 3 40.6 to
53.1; jitter similar) but degrade on empty (id 95.7 to 90.6
percent, jitter 90.6 to 87.1) and height 4+ (id 87.3 to 77.2).
The forced sampler made empty only 32 percent and height 4+
only 6 percent of training rows, against a selection set where
empty is 233/564 single-bar frames and height 4+ is common.
Expanded94 bar truth is mostly low counts with strong empty
reads, so it rewards exactly the height 1 to 3 improvement and
does not punish the empty degradation. That is a training
distribution mismatch, fixable next iteration: raise empty
share toward 45 percent, raise height 4 to 5 share, add an
empty guardrail in the loss, and pre-register smaller alphas
(0.2 to 0.35 toward trained). Do not select that fix on
expanded94 alone; it is partly development-set and clearly
pulls toward low-count bar reads.

Crosses (pre-registered): best decode C_dy crossed onto trained
heads, and crop variants onto best trained T2e4a50. T2e4a50
plus C_cross is the strongest trained combination on selection
synthetic (nonzero 565/1210, FP 69/1590, signed 64.3/62.6
percent, expanded94 nonzero 12/19 auto and 11/19 manual, FP 1
and 0, development-set) but on fresh seed0 1111900 its FP is
55/1620 versus baseline 46, failing the confirmation FP
criterion. Rejected for now, same reason.

## Post-hoc alpha interpolation, flagged

After seeing the above, I swept interpolation between v10 bar
head and T2e4a50 (posthoc_alpha.py, not pre-registered).
Interp0.35 plus C_cross: selection synthetic nonzero 559/1210,
FP 57/1590, signed 65.0/61.9 percent, exact 258 and 184/700;
expanded94 nonzero 10/19 both modes, FP 0 and 0
(development-set). Fresh seed0 1111900: nonzero 524/1180, FP
50/1620, exact 444/1400, meeting the confirmation criteria.
Model saved as model_bar_T2e4a50_interp35.npz, sha256
96e71cc7252b35b3ebc5c424d505fde491a7cc931eb3fac37f5eb167cba7d135,
point weights byte-equal, bar diff total L2 0.588. It is not
recommended over C_dy: it is post-hoc, its expanded94 numbers
match C_dy exactly (development-set), and on fresh synthetic
its recall and FP are both slightly worse than C_dy. It is
kept as a candidate file for the coordinator if a trained-head
diagnostic on honest cells is wanted, with the warning that
choosing between candidates based on honest cells would spend
them.

## Recommendation and next steps

1. Provisionally adopt C_dy plus bar DP gamma 2.0 on frozen
   v10, subject to coordinator honest-cell evaluation on
   pristine, unseen, and additions. Expected effect if it
   transfers: bar nonzero up about 1 to 2 of 19 on expanded-like
   frames, FP flat to down, exact unchanged. It does not move
   the target bar materially; occupied accuracy remains the
   blocker.
2. Reject decode penalty changes and trained bar heads from
   this iteration. Gamma is a dead lever; bonuses buy recall
   with FP; trained heads buy expanded94 recall with synthetic
   FP.
3. Next bar training iteration, pre-registered: empty share
   about 45 percent, height 4 to 5 share raised, empty
   guardrail loss, alpha 0.2 to 0.35 snapshots, close-pair
   themes kept, selection synthetic plus expanded94 macro/LOSO
   as here. The height 1 to 3 raw gains say the data direction
   is right; the empty and tall regressions say the mix was
   wrong.
4. Longer term, both-bar boards (136/700 synthetic, 0/94
   expanded94) still cap synthetic signed accuracy under the
   single-observation score. A two-sided bar head trained with
   both-bar labels is the structural fix, separate from this
   recall task.

## Files

- PREREGISTRATION.md: grids, variants, guardrails, written
  before evaluation.
- candidate-config.json: C_dy config and caveats.
- bar_common.py, baseline.py, decode_grid.py, train_bar.py,
  finalize.py, posthoc_alpha.py (post-hoc, flagged),
  confirm_fresh.py: code.
- metrics-bar-iter11.json: summary. metrics-baseline.json,
  metrics-decode-grid.json, metrics-train-bar.json,
  metrics-final-cross.json, metrics-posthoc-alpha.json,
  metrics-confirm-fresh.json: full metrics.
- model_bar_T*.npz: eight trained candidates, point weights
  byte-equal to v10. model_bar_T2e4a50_interp35.npz: post-hoc
  interpolation candidate.
- Caches: synthetic-selection-cache.npz (seed0 1110900),
  synthetic-confirm-cache.npz (seed0 1111900),
  expanded94-cache.npz, bar-train-cache.npz. Frames stayed
  local; nothing outside iter11-bar was modified; no checkpoint
  or PR edits; mandatory review retained.
