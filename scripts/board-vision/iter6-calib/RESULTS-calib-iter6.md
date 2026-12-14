# Iteration 6 calibration and acceptance (worker D)

## Verdict

No acceptance rule is safe to add. Keep the decline threshold at 0.6,
keep mandatory Board/Photo review, and keep the single shipped
temperature T = 1.12. On the expanded 93 frames (14 sources), every
rule that also requires min strip confidence at least 0.6 accepts
0 boards in both corner modes, because max min-confidence is 0.507
manual and 0.533 auto. Standalone rules that would weaken that bar
either accept wrong boards under leave-one-source-out (LOSO)
threshold selection, or accept at most 1 to 2 boards, which is far
too little coverage to bound confident-wrong risk. The useful
output of this iteration is review triage: predicted corrections
and strip flags that order the mandatory review, not acceptance.

Confident-wrong stays 0 at the current bar in both modes. Nothing
below recommends weakening the 0.6 decline threshold, and no
temperature change is recommended.

## Setup and development-set flags

Full strip distributions were recomputed with the iter3 harness,
inference_v5 plus model_v5.npz, manual corners and cached iter4
auto corners, totals DP decoding. Recomputed predictions match
iter5-combined per-frame files exactly, chosen probabilities to
within 5e-05 (their rounding). Raw probabilities are recovered by
inverting the shipped T = 1.12. Exact means all 24 points and both
bar counts correct. Strips 0 to 25 are points plus bar; tray strips
are not read. NLL is mean negative log probability of the truth
class over strips 0 to 25. ECE is 10-bin expected calibration error
of argmax confidence against argmax correctness, unless stated.

Development-set aspects, flagged wherever they apply: v5 phase C
was selected on the original 77 frames; auto corner weights were
tuned on the original 77; shipped T = 1.12 was fitted on 77 manual
frames; fixed-threshold sweeps evaluated on all 93 are
development-set. LOSO removes the held-out source only for the
fitted quantity named in each analysis. It does not undo model or
corner selection on the original 77. The 13 new-source frames
(7KmvYPa0kus, spW1KHxS2lU, 5iOq4qCi-mM) were not used in phase C
selection or corner tuning and are the closest pristine subset;
they have 0 exact boards in both modes.

Baseline on 93, totals DP, decline 0.6: manual exact 3/93,
per-point 71.2%, mean corrections 7.52, decline 100%,
confident-wrong 0. Auto exact 7/93, per-point 76.3%, mean
corrections 6.08, decline 100%, confident-wrong 0.

## 1. LOSO temperature refit on the expanded 93

| Corners | LOSO T median | LOSO T range | LOSO T IQR | Global fit T (all 93, development-set) | Pooled LOSO NLL | Pooled LOSO ECE | NLL / ECE at T = 1 | NLL / ECE at shipped T = 1.12 (development-set) | NLL / ECE at T = 1.46 |
|---|---|---|---|---|---|---|---|---|---|
| manual | 1.188 | 1.129 to 1.258 | 1.171 to 1.203 | 1.189 | 1.1215 | 0.0338 | 1.1276 / 0.0592 | 1.1068 / 0.0266 | 1.1368 / 0.1000 |
| auto | 1.035 | 0.992 to 1.076 | 1.017 to 1.050 | 1.035 | 0.9183 | 0.0366 | 0.9083 / 0.0277 | 0.9116 / 0.0428 | 0.9873 / 0.1496 |

Reading this table honestly: pooled LOSO NLL is worse than the
global-fit and shipped-T pooled NLL, and for auto it is worse than
raw T = 1 (0.9183 against 0.9083). That is not an arithmetic error.
Per-source optimal temperatures are wildly heterogeneous
(source-only optima, descriptive and noisy for small sources:
manual 0.63 to 2.28, auto 0.60 to 1.77).
Leaving out a source whose optimum is low raises the fitted T for
exactly the held-out source that wanted a low T, and vice versa,
so LOSO temperature is anti-correlated with the held-out optimum.
Temperature fitted on other boards does not transfer cleanly to a
new board. ECE improves under LOSO temperature for manual
(0.0592 at T = 1 to 0.0338) and worsens for auto (0.0277 to
0.0366). The old T = 1.46 is clearly too flat now in both modes.

Reliability under LOSO temperature is still imperfect in a
consistent shape: middle bins are underconfident and the top bin
is overconfident. Manual bin 0.9 to 1.0 has mean confidence 0.934
and argmax accuracy 87.9% (513 strips); auto has 0.954 and 92.9%
(846 strips). Bins 0.3 to 0.8 run about 3 to 12 points
underconfident. Full bins are in the metrics json.

New sources only (13 frames): manual NLL 1.7598 at T = 1, 1.6607
at shipped T, 1.6515 at LOSO T, ECE 0.1920, 0.1608, 0.1406.
Auto NLL 1.2285 at T = 1, 1.2041 at shipped T, 1.2374 at LOSO T,
ECE 0.0847, 0.0824, 0.0718. Calibration on genuinely new boards
is much worse than the pooled numbers, which is the honest
generalization signal.

### One temperature or corner-mode-specific temperatures

A single pooled temperature fitted LOSO on both modes together has
median T 1.113, range 1.074 to 1.172,
which is close to the shipped 1.12. Mode-specific LOSO temperatures
against single-T LOSO, pooled held-out strip NLL:

| Corners | Mode-specific T NLL | Single T NLL | Delta (mode minus single) | Cluster bootstrap 95% CI for delta | Cross-mode T NLL | ECE mode-specific / single / cross |
|---|---|---|---|---|---|---|
| manual | 1.1215 | 1.1213 | +0.0002 | -0.0231 to +0.0168 | 1.1291 | 0.0338 / 0.0255 / 0.0458 |
| auto | 0.9183 | 0.9210 | -0.0027 | -0.0185 to +0.0214 | 0.9300 | 0.0366 / 0.0477 / 0.0674 |

Combined delta is -0.0012 nats per strip, bootstrap CI -0.0091 to +0.0061,
which includes zero. ECE favors single T for manual and
mode-specific T for auto. The global optima do differ by mode
(manual 1.189, auto 1.035, development-set), so the direction is
real in sample, but the held-out benefit is about a thousandth of
a nat per strip and not distinguishable from zero with 14 sources.
Corner-mode-specific temperatures are not justified yet. Keep one
T, and keep it at the shipped 1.12, which sits between the two
mode optima and near the single-T LOSO median. Revisit when there
are more sources or a better model; do not chase the third decimal.

Safety check by temperature: decode is unchanged by uniform
temperature, only chosen confidence moves. At T = 1.0, 1.12, and
1.46, zero boards clear min-confidence 0.6 in either mode and
confident-wrong (mean at least 0.90 and min at least 0.75, board
wrong) is 0. Sharpening manufactures acceptance and it is wrong:
at T = 0.85 auto accepts 2 boards with 1 wrong; at T = 0.7 auto
accepts 4 with 3 wrong and manual accepts 1 wrong; at T = 0.5
both modes accept 6, with 6 wrong manual and 4 wrong auto, plus
1 confident-wrong each. Lowering T to create coverage would be
weakening the decline bar by another name. Do not do it.

## 2. Precision and coverage: acceptance rules beyond min-confidence

Features were computed at shipped T = 1.12 and repeated at
per-frame LOSO T; conclusions are the same, so tables below use
shipped T and the metrics json carries both. Margin is the exact
score gap in nats between the best totals-DP board and the best
distinct alternative board under the totals constraint. Board
posterior is the exact posterior of the DP board under independent
strips plus the totals constraint, computed by forward-backward.
Predicted corrections (marginal) is the sum over strips of
1 minus the posterior marginal probability of the chosen count.

The model does not believe its own boards. Max board posterior is
0.035 manual and 0.051 auto; summed posterior over 93 boards is
0.15 manual and 0.19 auto against 3 and 7 exact boards, so the
posterior is badly under-dispersed as a probability and is only a
ranking score. Max top-2 margin is 1.28 nats manual and 1.24 auto.
Minimum predicted corrections on any board is 2.88 manual and
2.61 auto, against a target of at most 1.0 mean corrections. Even
the single most confident board is expected by the model itself
to need about 3 corrections. There is no hidden subset of clean
boards waiting for a cleverer rule.

Safety-preserving family first: every rule of the form
(feature threshold) AND (min_conf26 at least 0.6) accepts 0/93 in
both modes, coverage 0%, exact among accepted undefined, wrong
accepted 0, confident-wrong 0. That is the only recommendable
family under the hard constraint, and it buys nothing today.

Standalone rules below are diagnostic only. Each one would weaken
the 0.6 decline bar if used for acceptance, so none is recommended
regardless of its in-sample numbers. Two threshold protocols were
run LOSO for every feature: choose the threshold on the other
sources maximizing coverage subject to zero wrong accepted on
those sources, and the same subject to at least 90% exact
precision on those sources, then apply to the held-out source and
pool. Full threshold sweeps for every feature, both modes, both
temperature variants, are in metrics-calib-iter6.json.

Headline results:

- Manual: the top-ranked board by every one of the 26 features is
  wrong, so no feature has a zero-wrong threshold with any
  coverage even in sample, and every LOSO rule accepts 0 boards.
  Best ranking AUCs are mean entropy 0.848, predicted corrections
  (argmax) 0.826, mean confidence 0.800, but top-5 exact is at
  most 1 of 5 for any feature. Margin AUC is 0.467, worse than
  chance for manual corners.
- Auto: board posterior ranks best (AUC 0.864, top-10 contains 4
  of the 7 exact boards), then predicted corrections marginal
  (AUC 0.802), count of strips below 0.6 confidence (AUC 0.778),
  mean confidence (AUC 0.721), margin (AUC 0.698), min confidence
  (AUC 0.590). In sample, count below 0.6 at most 2 accepts 2
  boards, both exact. That is a Wilson 95% interval of 34% to
  100% precision, not evidence of safety. Its LOSO version
  accepts 1 board, exact. Board posterior LOSO zero-wrong rule
  accepts 4 boards with 3 wrong (per-point among accepted 99.0%,
  exact among accepted 25%). Min-confidence LOSO rule accepts 4
  with 3 wrong. Most other LOSO rules accept 0, or 1 with that 1
  wrong.
- Combined scores do not rescue it. LOSO ridge logistic on six
  features has pooled AUC 0.459 manual and 0.756 auto; its
  zero-wrong LOSO rule accepts 0 manual and 1 exact auto. Mean
  signed z-score combo AUC 0.763 manual and 0.777 auto, LOSO
  zero-wrong accepts 0 in both modes. Fixed exploratory combos
  (for example mean confidence at least 0.80 and count below 0.6
  at most 2) accept at most 2 boards in sample, development-set.
- To bound a confident-wrong rate at the 1% target with zero
  observed wrong, roughly 300 accepted boards are needed (rule of
  three). The best safe-looking coverage here is 1 to 2 boards.
  The gap is two orders of magnitude, not a threshold tweak.

Fixed round thresholds, standalone, development-set on all 93.
Coverage is accepted/93. Every row conjoined with min_conf26 at
least 0.6 accepts 0 in both modes.

| Rule (standalone, diagnostic) | Manual | Auto |
|---|---|---|
| min_conf26 >= 0.6 (current decline bar) | 0 acc, exact n/a, per-point n/a, wrong 0 | 0 acc, exact n/a, per-point n/a, wrong 0 |
| min_conf26 >= 0.5 | 1 acc, exact 0%, per-point 95.8%, wrong 1 | 2 acc, exact 50%, per-point 91.7%, wrong 1 |
| min_conf26 >= 0.4 | 2 acc, exact 0%, per-point 85.4%, wrong 2 | 7 acc, exact 43%, per-point 95.8%, wrong 4 |
| mean_conf26 >= 0.90 | 0 acc, exact n/a, per-point n/a, wrong 0 | 0 acc, exact n/a, per-point n/a, wrong 0 |
| mean_conf26 >= 0.85 | 1 acc, exact 0%, per-point 95.8%, wrong 1 | 1 acc, exact 100%, per-point 100.0%, wrong 0 |
| mean_conf26 >= 0.80 | 3 acc, exact 0%, per-point 97.2%, wrong 3 | 3 acc, exact 67%, per-point 100.0%, wrong 1 |
| mean_conf26 >= 0.75 | 21 acc, exact 5%, per-point 88.3%, wrong 20 | 20 acc, exact 20%, per-point 85.6%, wrong 16 |
| count_conf_lt_0.6 <= 0 | 0 acc, exact n/a, per-point n/a, wrong 0 | 0 acc, exact n/a, per-point n/a, wrong 0 |
| count_conf_lt_0.6 <= 1 | 1 acc, exact 0%, per-point 95.8%, wrong 1 | 1 acc, exact 100%, per-point 100.0%, wrong 0 |
| count_conf_lt_0.6 <= 2 | 1 acc, exact 0%, per-point 95.8%, wrong 1 | 2 acc, exact 100%, per-point 100.0%, wrong 0 |
| count_conf_lt_0.6 <= 3 | 3 acc, exact 0%, per-point 95.8%, wrong 3 | 5 acc, exact 40%, per-point 95.8%, wrong 3 |
| count_conf_lt_0.6 <= 5 | 14 acc, exact 7%, per-point 87.8%, wrong 13 | 16 acc, exact 19%, per-point 90.1%, wrong 13 |
| pred_corrections_marginal <= 1 | 0 acc, exact n/a, per-point n/a, wrong 0 | 0 acc, exact n/a, per-point n/a, wrong 0 |
| pred_corrections_marginal <= 2 | 0 acc, exact n/a, per-point n/a, wrong 0 | 0 acc, exact n/a, per-point n/a, wrong 0 |
| pred_corrections_marginal <= 3 | 1 acc, exact 0%, per-point 95.8%, wrong 1 | 1 acc, exact 100%, per-point 100.0%, wrong 0 |
| pred_corrections_marginal <= 4 | 3 acc, exact 0%, per-point 97.2%, wrong 3 | 3 acc, exact 33%, per-point 98.6%, wrong 2 |
| margin_top2_nats >= 1 | 1 acc, exact 0%, per-point 87.5%, wrong 1 | 2 acc, exact 50%, per-point 100.0%, wrong 1 |
| margin_top2_nats >= 2 | 0 acc, exact n/a, per-point n/a, wrong 0 | 0 acc, exact n/a, per-point n/a, wrong 0 |
| margin_top2_nats >= 3 | 0 acc, exact n/a, per-point n/a, wrong 0 | 0 acc, exact n/a, per-point n/a, wrong 0 |
| margin_top2_nats >= 5 | 0 acc, exact n/a, per-point n/a, wrong 0 | 0 acc, exact n/a, per-point n/a, wrong 0 |
| board_posterior_model >= 0.5 | 0 acc, exact n/a, per-point n/a, wrong 0 | 0 acc, exact n/a, per-point n/a, wrong 0 |
| board_posterior_model >= 0.9 | 0 acc, exact n/a, per-point n/a, wrong 0 | 0 acc, exact n/a, per-point n/a, wrong 0 |
| mean_entropy <= 0.5 | 0 acc, exact n/a, per-point n/a, wrong 0 | 0 acc, exact n/a, per-point n/a, wrong 0 |
| mean_entropy <= 0.7 | 3 acc, exact 0%, per-point 97.2%, wrong 3 | 2 acc, exact 50%, per-point 100.0%, wrong 1 |

Exploratory combos, standalone, development-set:

| Combo | Manual | Auto |
|---|---|---|
| mean>=0.80 AND count_lt0.6<=2 | 1 acc, exact 0%, per-point 95.8%, wrong 1 | 2 acc, exact 100%, per-point 100.0%, wrong 0 |
| mean>=0.80 AND pred_corr_marginal<=3 | 1 acc, exact 0%, per-point 95.8%, wrong 1 | 1 acc, exact 100%, per-point 100.0%, wrong 0 |
| mean>=0.85 AND count_lt0.6<=3 | 1 acc, exact 0%, per-point 95.8%, wrong 1 | 1 acc, exact 100%, per-point 100.0%, wrong 0 |
| margin>=3 AND mean>=0.80 | 0 acc, exact n/a, per-point n/a, wrong 0 | 0 acc, exact n/a, per-point n/a, wrong 0 |
| board_posterior>=0.5 AND mean>=0.80 | 0 acc, exact n/a, per-point n/a, wrong 0 | 0 acc, exact n/a, per-point n/a, wrong 0 |
| min>=0.4 AND mean>=0.80 | 1 acc, exact 0%, per-point 95.8%, wrong 1 | 1 acc, exact 100%, per-point 100.0%, wrong 0 |
| pred_corr_marginal<=2 AND count_lt0.6<=2 | 0 acc, exact n/a, per-point n/a, wrong 0 | 0 acc, exact n/a, per-point n/a, wrong 0 |

What these features are good for is triage. Predicted corrections
(marginal) has mean 6.69 against actual 7.52 manual (MAE 3.83,
Pearson 0.66) and mean 6.68 against actual 6.08 auto (MAE 3.40,
Pearson 0.42). Show the user an expected-corrections estimate and
order review by it, or by board posterior in auto mode. Do not
show board posterior or top-2 margin as a probability of being
right; both are miscalibrated as probabilities (mean top-2 proxy
is about 0.55 in both modes against exact rates of 3% and 8%).

Appendix table: every feature at shipped T. Direction is the safe
side. Dev zero-wrong is the largest in-sample coverage with zero
wrong accepted (development-set). LOSO zero-wrong is the pooled
held-out result of the LOSO threshold protocol above.

| Feature | Safe side | Manual AUC | Manual top5/top10 exact | Manual dev zero-wrong acc | Manual LOSO acc/wrong | Auto AUC | Auto top5/top10 exact | Auto dev zero-wrong acc | Auto LOSO acc/wrong |
|---|---|---|---|---|---|---|---|---|---|
| board_posterior_model | higher | 0.778 | 0/0 | 0 | 0/0 | 0.864 | 2/4 | 1 | 4/3 |
| log_board_posterior_model | higher | 0.778 | 0/0 | 0 | 0/0 | 0.864 | 2/4 | 1 | 4/3 |
| pred_corrections_marginal | lower | 0.759 | 0/0 | 0 | 0/0 | 0.802 | 1/4 | 1 | 0/0 |
| pred_wrong_points_marginal | lower | 0.715 | 0/0 | 0 | 0/0 | 0.789 | 1/3 | 1 | 0/0 |
| count_conf_lt_0.6 | lower | 0.778 | 0/1 | 0 | 0/0 | 0.778 | 2/2 | 2 | 1/0 |
| count_conf_lt_0.5 | lower | 0.748 | 0/0 | 0 | 0/0 | 0.763 | 2/3 | 0 | 1/1 |
| inferred_borne_off_total | lower | 0.809 | 0/2 | 0 | 0/0 | 0.751 | 1/3 | 0 | 0/0 |
| mean_top1_top2_gap | higher | 0.800 | 0/1 | 0 | 0/0 | 0.743 | 2/3 | 1 | 1/1 |
| mean_conf26 | higher | 0.800 | 1/1 | 0 | 0/0 | 0.721 | 2/3 | 1 | 1/1 |
| pred_corrections_chosen | lower | 0.800 | 1/1 | 0 | 0/0 | 0.721 | 2/3 | 1 | 1/1 |
| pred_corrections_argmax | lower | 0.826 | 1/1 | 0 | 0/0 | 0.721 | 2/3 | 1 | 0/0 |
| margin_top2_nats | higher | 0.467 | 0/0 | 0 | 0/0 | 0.698 | 1/2 | 1 | 0/0 |
| top2_posterior_proxy | higher | 0.467 | 0/0 | 0 | 0/0 | 0.698 | 1/2 | 1 | 0/0 |
| mean_entropy | lower | 0.848 | 0/1 | 0 | 0/0 | 0.671 | 1/3 | 1 | 0/0 |
| sum_entropy | lower | 0.848 | 0/1 | 0 | 0/0 | 0.671 | 1/3 | 1 | 0/0 |
| min_top1_top2_gap | higher | 0.526 | 0/0 | 0 | 0/0 | 0.669 | 1/2 | 1 | 0/0 |
| max_entropy | lower | 0.841 | 0/1 | 0 | 0/0 | 0.659 | 1/3 | 0 | 0/0 |
| count_conf_lt_0.9 | lower | 0.730 | 0/0 | 0 | 0/0 | 0.652 | 1/1 | 1 | 0/0 |
| q10_conf26 | higher | 0.748 | 0/1 | 0 | 0/0 | 0.643 | 2/3 | 1 | 0/0 |
| count_conf_lt_0.8 | lower | 0.763 | 0/1 | 0 | 0/0 | 0.617 | 1/2 | 1 | 0/0 |
| second_min_conf26 | higher | 0.611 | 1/1 | 0 | 0/0 | 0.615 | 2/3 | 1 | 0/0 |
| median_conf26 | higher | 0.726 | 0/0 | 0 | 0/0 | 0.611 | 1/1 | 1 | 0/0 |
| min_conf26 | higher | 0.667 | 0/0 | 0 | 0/0 | 0.590 | 2/3 | 1 | 4/3 |
| min_conf24 | higher | 0.615 | 0/0 | 0 | 0/0 | 0.570 | 1/3 | 1 | 0/0 |
| bar_min_conf | higher | 0.807 | 1/1 | 0 | 0/0 | 0.556 | 0/1 | 0 | 0/0 |
| dp_overrides | lower | 0.487 | 0/0 | 0 | 0/0 | 0.516 | 1/1 | 0 | 0/0 |

## 3. Strip-level flagging for the review UI

Primary unit is the 24 points; strips-26 results including bar are
in the metrics json and are similar. A point is flagged
needs-check when its DP chosen probability is below a threshold.
Wrong-point base rate is 28.8% manual and 23.7% auto. Thresholds
were selected LOSO by protocol on other sources and pooled on
held-out sources, at shipped T.

| Corners | LOSO protocol | Threshold median (range) | Precision | Recall of wrong points | F1 | Flags per board (of 24) | Unflagged accuracy |
|---|---|---|---|---|---|---|---|
| manual | f1 | 0.714 (0.696 to 0.770) | 49.4% | 69.5% | 0.578 | 9.72 | 85.2% |
| manual | recall90 | 0.906 (0.895 to 0.916) | 35.8% | 89.6% | 0.511 | 17.32 | 89.2% |
| manual | recall95 | 0.940 (0.933 to 0.945) | 32.9% | 94.7% | 0.489 | 19.88 | 91.1% |
| manual | unflagged_acc95 | 0.981 (0.979 to 0.981) | 28.9% | 99.8% | 0.449 | 23.85 | 92.9% |
| manual | unflagged_acc98 | 0.981 (0.979 to 0.981) | 28.9% | 99.8% | 0.449 | 23.85 | 92.9% |
| auto | f1 | 0.622 (0.622 to 0.645) | 48.1% | 67.5% | 0.562 | 8.00 | 88.4% |
| auto | recall90 | 0.880 (0.852 to 0.888) | 33.7% | 90.2% | 0.491 | 15.24 | 93.6% |
| auto | recall95 | 0.936 (0.909 to 0.938) | 28.4% | 94.3% | 0.437 | 18.90 | 93.7% |
| auto | unflagged_acc95 | 0.938 (0.870 to 0.986) | 26.9% | 94.2% | 0.418 | 19.95 | 91.8% |
| auto | unflagged_acc98 | 0.986 (0.986 to 0.988) | 23.9% | 99.8% | 0.385 | 23.85 | 92.9% |

Fixed thresholds, development-set on all 93, points only:

| Flag chosen_prob below | Manual precision / recall / flags per board / unflagged acc | Auto precision / recall / flags per board / unflagged acc |
|---|---|---|
| 0.5 | 61% / 50% / 5.6 / 81.1% | 52% / 51% / 5.6 / 84.9% |
| 0.6 | 56% / 59% / 7.3 / 83.1% | 49% / 64% / 7.5 / 87.7% |
| 0.7 | 52% / 70% / 9.2 / 85.7% | 44% / 74% / 9.6 / 89.7% |
| 0.8 | 45% / 80% / 12.3 / 88.5% | 39% / 82% / 12.1 / 91.3% |
| 0.85 | 41% / 86% / 14.5 / 89.7% | 36% / 87% / 13.9 / 92.7% |
| 0.9 | 37% / 89% / 16.9 / 89.7% | 32% / 92% / 16.2 / 93.9% |
| 0.92 | 35% / 92% / 18.3 / 90.4% | 31% / 94% / 17.5 / 94.6% |
| 0.95 | 32% / 96% / 21.0 / 91.7% | 27% / 97% / 20.9 / 95.2% |

Score comparison for flagging wrong points, LOSO F1 protocol:

| Score | Manual AUC / LOSO F1 / threshold median | Auto AUC / LOSO F1 / threshold median |
|---|---|---|
| chosen_prob | 0.771 / 0.578 / 0.714 | 0.780 / 0.562 / 0.622 |
| marginal_chosen | 0.775 / 0.552 / 0.751 | 0.795 / 0.539 / 0.676 |
| entropy | 0.764 / 0.593 / 1.021 | 0.760 / 0.522 / 1.089 |
| top1_prob | 0.771 / 0.576 / 0.714 | 0.783 / 0.559 / 0.622 |
| top1_top2_gap | 0.767 / 0.537 / 0.438 | 0.790 / 0.542 / 0.435 |

Marginal probability has the best AUC in both modes but worse LOSO
F1 than chosen probability. Entropy wins F1 for manual only.
Chosen probability is interpretable in the UI and near-best
everywhere, so flag on chosen probability.

Recommended two-tier flagging, inside mandatory review:

- Priority check: chosen_prob below 0.71 manual corners, below
  0.62 auto corners (LOSO F1 thresholds). Expected about 9.7
  flags per board manual at 49% precision and 70% recall of wrong
  points, and 8.0 flags auto at 48% precision and 68% recall.
  These are the points to look at first.
- Needs-check: chosen_prob below 0.91 manual, below 0.88 auto
  (LOSO recall-90 thresholds). Expected about 17.3 flags per
  board manual at 36% precision and 90% recall, and 15.2 flags
  auto at 34% precision and 90% recall. A single threshold of
  0.90 for both modes performs almost the same in sample
  (manual 36.6% precision, 89.4% recall, 16.9 flags; auto 32.2%,
  91.7%, 16.2 flags) and is simpler if corner origin is not
  tracked. The pooled single-threshold LOSO recall-90 thresholds
  sit at 0.88 to 0.91 across folds.
- Unflagged must never be shown as verified. Even at the
  needs-check tier, unflagged points are 89.2% correct manual and
  93.6% auto LOSO, so about 1 in 10 to 1 in 16 unflagged points
  is still wrong. Even the LOSO protocol that targets 95%
  unflagged accuracy on train flags 19.9 to 23.9 of 24 points
  and still lands at 91.8% to 92.9% unflagged accuracy held
  out. Flagging orders attention; it does not certify.
- Exact boards still collect about 14 to 16 needs-check flags at
  0.90, so flag count is not a board verdict. On new sources at
  0.90, precision is 47.6% manual and 38.5% auto with recall
  80.2% and 86.0% and about 16 to 18 flags per board, so the
  threshold transfers to new boards reasonably, with lower recall
  than pooled. That argues for keeping the needs-check tier at
  0.90 rather than trimming it for flag count.

Chosen-probability calibration, points, shipped T: ECE 0.036
manual and 0.052 auto. Low bins are underconfident because the
totals DP often rescues a low-probability chosen count (bin 0.1
to 0.2 is correct 36.8% manual and 46.9% auto), and the top bin
0.9 to 1.0 is overconfident (correct 89.7% manual and 93.9% auto
against mean chosen probability about 0.94). Display chosen
probability as a ranking, not as a literal chance of correctness,
especially above 0.9.

## Recommendation

1. Acceptance: none. Decline threshold stays at least 0.6,
   mandatory review stays, confident-wrong stays 0 by declining
   everything at current accuracy. No standalone rule, combo, or
   learned combiner accepts anything safely; the best LOSO
   outcomes are 0 accepted, 1 exact accepted, or 4 accepted with
   3 wrong, depending on feature and mode.
2. Temperature: keep single T = 1.12 for both corner modes.
   Mode-specific LOSO temperatures (manual median 1.188, auto
   1.035) buy a combined 0.0012 nats per strip with a bootstrap
   interval covering zero. Never lower T to manufacture
   acceptance; T = 0.85 auto already accepts 1 wrong of 2, and
   T = 0.7 or below accepts mostly wrong boards in both modes.
3. Review UI: two-tier flags on chosen probability, priority
   below 0.71 manual / 0.62 auto, needs-check below 0.91 manual /
   0.88 auto (or single 0.90), plus an expected-corrections
   estimate from predicted corrections (marginal). Label
   unflagged points as not yet checked, never as verified.
4. Revisit acceptance only when exact-board rate is far higher.
   A useful trigger: at least dozens of boards clearing
   min-confidence 0.6 on sources not used for model, corner, or
   threshold selection, with zero wrong among them, before even
   discussing a precision claim. The 1% confident-wrong target
   needs on the order of 300 zero-wrong accepted boards to bound.

## Files

- calib_iter6.py: full analysis, recomputes strip distributions
  and verifies them against iter5 per-frame files.
- metrics-calib-iter6.json: all numbers above plus full feature
  threshold sweeps, LOSO thresholds by held-out source, reliability
  and calibration bins, strips-26 flagging, LOSO-temperature
  variants.
- per-board-features-iter6.jsonl: per-board features at shipped
  and LOSO temperature, both modes.
- probs-v5-93.npz: raw strip probabilities, predictions, truth
  for the 93 frames, both modes, so later workers need not rerun
  inference for calibration questions.
- write_results.py: generates this file from the metrics json.

No push was made, checkpoint.json was not edited, and
~/workspace/bmm was not touched.
