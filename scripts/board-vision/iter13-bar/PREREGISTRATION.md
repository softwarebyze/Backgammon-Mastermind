# Iteration 13 bar worker: preregistration (written before any sweep)

Date: 2026-12-12. Worker scope: ~/workspace/board-vision-sim-loop/iter13-bar/ only.
No push, no checkpoint, label, manifest, or PR edits. No em dashes.
Mandatory human review retained in every setting considered.

## Starting point and problem

Adopted bar head F2e2a275 (iter12-bar/model_bar_F2e2a275.npz,
alpha 0.275 toward trained, point head frozen byte-equal to v10),
single-observation bar DP with bar_pair_gamma 2.0, temperature 1.12,
decline when the minimum chosen strip probability over strips 0..25
is below 0.6. Iter12 disclosure: synthetic confident-wrong rose from
2 to 5 of 1400 pooled rows on the selection cache (seed0 1210900)
and from 0 to 4 of 1400 on the confirmation cache (seed0 1211900);
synthetic decline fell 99.8 to 99.4 percent selection and 99.9 to
98.6 percent confirmation (v10 baseline to F2e2a275). Real
confident-wrong stayed 0 and decline stayed 100 percent in the
coordinator honest check (all196), which this worker does not rerun
or use for selection. Goal: fix the synthetic confident-wrong
regression by calibration or a bar-specific decline threshold while
keeping the real false-positive gains, as proxied here only by
expanded94, which is partly development-set. Every expanded94 number
in this iteration is a development-set number. Synthetic numbers are
not real-photo accuracy.

## Data allowed for selection

1. Synthetic selection cache: iter12-bar/synthetic-selection-cache.npz
   (1400 rows, id plus auto_jitter, seed0 1210900), read-only.
2. Synthetic confirmation cache: iter12-bar/synthetic-confirm-cache.npz
   (1400 rows, seed0 1211900), read-only. Per the task, this cache is
   also used for selection in iteration 13, so it is no longer an
   untouched confirmation set; that loss of an untouched synthetic
   check is flagged in the results, and the coordinator honest check
   on real cells remains the untouched check.
3. Expanded94 macro and LOSO only, from the iter11-bar expanded94
   cache read-only (development-set).

Never used for selection, tuning, or evaluation by this worker:
pristine25, unseen, additions, all196, or any other real cell.
Point head frozen in all settings. No training in stage A or B.

## Definitions

- q: tempered signed bar distribution in label space, exactly as
  assembled in iter12 bar_common.assemble_probs (raw bar head output
  averaged over both crops, temperature 1.12, sign flip where the
  label positive is darker). Strips 24 and 25 both carry q.
- Bar confidence margin: top1(q) minus top2(q), per board.
- Bar-specific decline rule (new lever): decline (flag for review)
  if the existing rule declines (minimum chosen strip probability
  over strips 0..25 below 0.6) OR bar margin is below tau.
  Tau 0 reproduces the current rule exactly. This lever changes
  only the decline decision, never the decoded board, so exact,
  bar nonzero recall, and bar empty FP are unchanged by construction
  at fixed temperature and gamma. That invariance is stated plainly
  in the results rather than presented as an accuracy gain.
- Bar temperature scaling (lever): q' proportional to
  q^(1/T_extra), renormalized, applied before both DP decode and
  the decline rule, so decode and decline see the same calibrated
  distribution. T_extra 1 is current behavior; total temperature
  versus raw head output is 1.12 times T_extra. Only T_extra at
  least 1 is considered, since sharpening would be expected to
  worsen confident-wrong.
- DP gamma (lever): bar_pair_gamma in the single-observation bar
  DP, currently 2.0.
- Confident-wrong: not declined and decoded board not exact
  (exact means all 24 points plus both bar strips correct), the
  iter12 definition, pooled over id plus auto_jitter (1400 rows).
- Accepted-exact: not declined and exact. This is the cost side of
  a stricter decline rule and is reported for every setting.
- Bar-flag rate: fraction of boards with bar margin below tau,
  reported on synthetic caches and on expanded94 (development-set),
  so the review burden of the bar rule is explicit even where the
  global decline rate is already 100 percent.

## Success criteria (all must hold for adoption)

Reference F2e2a275 values are reproduced in code first and must
match iter12 (selection exact 434/1400, nonzero 539/1244, empty FP
41/1556, confident-wrong 5, decline 99.36 percent; confirmation
exact 453/1400, nonzero 531/1268, empty FP 53/1532,
confident-wrong 4, decline 98.64 percent; expanded94 auto exact
11/94, nonzero 10/19, FP 0, manual exact 11/94, nonzero 8/19,
FP 0, all development-set). If reproduction fails, stop and report
instead of sweeping.

1. Synthetic confident-wrong at most 2/1400 on the selection cache
   and at most 1/1400 on the confirmation cache.
2. Synthetic exact not materially below F2e2a275: drop at most 7
   boards (0.5 points) on each cache.
3. Synthetic bar nonzero recall not materially below F2e2a275:
   drop at most 1.0 point on each cache; synthetic bar empty FP
   count not above F2e2a275 on either cache.
4. Expanded94 (development-set): auto bar empty FP stays 0 and
   auto bar nonzero at least 10/19; manual bar empty FP stays 0
   and manual bar nonzero at least 8/19; exact at least 10/94 in
   both modes; macro bar strip accuracy (development-set) not
   more than 0.5 points below F2e2a275 in either mode; LOSO bar
   nonzero recall lower bound (development-set) not below
   F2e2a275 in either mode.
5. Decline behavior explicit and bounded: decline rate,
   accepted-exact count, and bar-flag rate reported for both
   synthetic caches and expanded94 (development-set) for the
   chosen setting. Cost guardrail against a degenerate
   decline-everything fix: accepted-exact at least 2 on the
   selection cache (F2e2a275 has 4) and at least 7 on the
   confirmation cache (F2e2a275 has 15). Expanded94 decline is
   already 100 percent (development-set), so the bar rule can
   only add bar flags there, never remove decline; the bar-flag
   rate is the reported cost on real frames.

## Sweep plan, staged

Stage A (primary): full grid tau in 0.00, 0.05, ..., 0.90 crossed
with T_extra in {1.0, 1.1, 1.2, 1.35, 1.5, 1.75, 2.0}, gamma fixed
at 2.0, alpha fixed at F2e2a275. Evaluate every grid point on both
synthetic caches and expanded94 auto plus manual (development-set).

Stage B (gamma interaction, diagnostic plus fallback): gamma in
{1.0, 2.0, 3.0, 4.0} at three settings: current (tau 0, T_extra 1),
the stage A chosen setting if one passes, and the best
temperature-only setting (tau 0) by the selection rule below.
Gamma changes are adopted only if no stage A setting passes and a
gamma variant passes all criteria; otherwise gamma stays 2.0 and
stage B is reported as an interaction check.

Stage C (alpha, only if stages A and B both fail): existing
iter12 model files F2e2a20 and F2e2a35 (no new training) on the
stage A grid. If stage A or B passes, stage C is not run, per the
task instruction that alpha variants are a fallback only.

## Selection rule among passing settings

Minimal intervention, lexicographic, with a safety buffer on
confident-wrong because the counts are small:

1. Prefer T_extra 1.0 (pure decline threshold, decoded boards
   unchanged) over any temperature change; among temperature
   settings prefer the smallest T_extra.
2. Within the preferred T_extra, prefer the smallest tau that
   also clears the buffer target confident-wrong at most 1/1400
   selection and 0/1400 confirmation, if such a tau passes all
   criteria including the accepted-exact cost guardrail.
   Otherwise prefer the smallest tau meeting the task criteria
   (at most 2 selection, at most 1 confirmation).
3. Gamma stays 2.0 unless stage B fallback triggers.

If no setting passes all criteria, reject: keep F2e2a275 as is,
report the closest settings and which criteria failed, and do not
relax criteria after seeing results.

## Deliverables

RESULTS-bar-iter13.md (sweep table, chosen setting, synthetic
confident-wrong before and after, expanded94 development-set bar
numbers, adopt or reject), metrics-bar-iter13.json (full grid),
candidate-config.json (chosen setting), and the sweep code, all in
iter13-bar/. No downloaded frames are committed anywhere; caches
are read read-only from iter11-bar and iter12-bar.
