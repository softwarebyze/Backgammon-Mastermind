# Iteration 20 ensemble results (geometric v14 plus D4, gated variants)

Pre-registration: iter20-coord/PREREGISTRATION-iter20.md, written
before scoring. Candidate entering iter20: v14 point head
G36e1a10 plus bar head F2e2a275 frozen byte-equal plus bar DP
gamma 2.0 plus bar margin tau 0.55, decline 0.6, temperature
1.12. Expanded94 is a development set and every expanded94
number below is flagged development-set. Selection used only
held-out synthetic with fresh seeds plus expanded94 macro and
LOSO (development-set). No all221, pristine, unseen, or
honest-check set was scored, tuned on, or used. Mandatory human
review retained. Synthetic numbers are not real-photo accuracy.
No em dashes. No push, no merge, no canonical edits.

## Verdict first

Reject all 9 candidates, keep v14, spend no honest cell. Every
candidate beats v14 on ranking score by more than the plus
0.0015 bar (gains plus 0.0036 to plus 0.0094), and every
candidate keeps expanded94 auto exact 11/94 (development-set),
manual exact at least 11/94 (development-set), decline
100 percent and confident-wrong 0 on expanded94 auto and manual
(development-set). But no candidate passes every guardrail:

- G15, G15g85, G15g70 fail only the expanded94 auto macro band
  (development-set): macro occupied 59.7 percent versus v14
  60.0 percent (development-set), a drop of 0.0030 against an
  allowed 0.0020 (development-set), while macro per-point rises
  (development-set).
- G25 and G25g85 fail the macro band (development-set, macro
  occupied drop 0.0074, development-set) and the expanded94
  auto occupied band (development-set, drop 0.0035 against
  allowed 0.0020, development-set). G25g70 fails those two plus
  synthetic confident-wrong pooled 49 versus v14 46.
- G35 and G35g85 fail only synthetic general auto_jitter empty
  accuracy: 93.7 percent versus v14 94.3 percent, a drop of
  0.0060 against an allowed 0.0050. Their synthetic
  confident-wrong pooled is 33 versus v14 46, well inside the
  stricter iter20 cap of at most baseline.
- G35g70 ranks first on score (gain plus 0.0094) but fails
  synthetic general empty (drop 0.0060, allowed 0.0050) and
  synthetic confident-wrong pooled 48 versus v14 46.

No post-hoc guardrail relaxation and no other weights or gates
are adoptable in iter20, so no candidate-spec JSON is saved and
the coordinator should not spend the new pristine honest check
on any ensemble candidate from this lane. The pattern matches
iter19 in direction (geometric D4 blending helps synthetic hard
and shadow slices and expanded94 per-point, development-set)
but the lower D4 weights here do not clear the macro band
(development-set) and the 0.35 weight trades empty accuracy on
synthetic general. Gating at 0.85 changed no synthetic argmax
metric versus ungated at any weight and only nudged expanded94
manual numbers (development-set); gating at 0.70 raised
synthetic confident-wrong pooled at every weight (42 to 46,
40 to 49, 33 to 48), because keeping confident v14 strips
unchanged preserves confident errors the blend would soften.

## Candidates and gate definition, fixed before scoring

Geometric ensembles (weighted log-probability, renormalized,
point and tray strips only): G15 (0.85 v14 plus 0.15 D4), G25
(0.75 plus 0.25), G35 (0.65 plus 0.35), where D4 is
iter19-train/model_v19_candidateD4.npz. Gated variants g85 and
g70 of each. Gate definition, stated in code before scoring:
per point or tray strip, p is the untempered v14 top-class
probability for that strip; the ensemble distribution replaces
the v14 distribution only when p is below 0.85 (g85) or below
0.70 (g70), otherwise the untempered v14 distribution is kept
unchanged. Bar strips always come from the single frozen
F2e2a275 bar head, never averaged or gated. Temperature 1.12
after combination, then bar DP gamma 2.0, tau 0.55, decline 0.6,
exactly as v14 evaluation. Same-run v14 baseline on identical
sets.

## Selection sets and seeds

Synthetic sizes identical to iter19 selection: general 400,
close-pair 240 (40 per family, 6 families), shadow 160,
Gibraltar 80, London 80, targeted pooled 320, hard17 160,
hard18 160, hard pooled 320, each id plus auto_jitter. Fresh
board seed0s disjoint from iter19 training (991000 to 994000)
and iter19 selection (1910900 to 1916900): general 2010900,
close 2011900 plus 1000 per family index, shadow 2012900,
Gibraltar 2013900, London 2014900, hard17 2015900, hard18
2016900. Fresh theme seeds disjoint from iter19 selection theme
seeds (946003 to 946106): close 2020003, shadow 2020102,
Gibraltar 2020103, London 2020104, hard17 2020105, hard18
2020106. Seeds and sizes are recorded in
metrics-iter20-ensemble.json. Expanded94 auto and manual with
macro and LOSO (development-set), iter19 eval code path copied
standalone into this directory.

## Scores and guardrails (all versus same-run v14)

Score formula as pre-registered (expanded94 terms
development-set). v14 score 0.6725.

| Candidate | Score | Gain | Guardrails | Failed guardrails |
|---|---:|---:|---|---|
| G35g70 | 0.6819 | +0.0094 | fail | synthetic CW pooled 48 vs 46; synthetic general empty drop 0.0060 vs allowed 0.0050 |
| G35 | 0.6816 | +0.0091 | fail | synthetic general empty drop 0.0060 vs allowed 0.0050 |
| G35g85 | 0.6816 | +0.0091 | fail | synthetic general empty drop 0.0060 vs allowed 0.0050 |
| G25 | 0.6779 | +0.0054 | fail | macro band (development-set); expanded occupied band (development-set) |
| G25g85 | 0.6779 | +0.0054 | fail | macro band (development-set); expanded occupied band (development-set) |
| G25g70 | 0.6779 | +0.0054 | fail | synthetic CW pooled 49 vs 46; macro band (development-set); expanded occupied band (development-set) |
| G15 | 0.6761 | +0.0036 | fail | macro band (development-set) |
| G15g85 | 0.6761 | +0.0036 | fail | macro band (development-set) |
| G15g70 | 0.6761 | +0.0036 | fail | macro band (development-set) |

Every candidate passes: expanded94 auto exact at least 11/94
(development-set, all exactly 11/94, development-set),
expanded94 manual exact at least 10/94 (development-set, range
11/94 to 14/94, development-set), decline 100 percent and
confident-wrong 0 on expanded94 auto and manual
(development-set), bar byte-equal, expanded94 auto empty at
least 90.6 percent (development-set, range 92.2 to 93.0
percent, development-set), all synthetic no-major-regression
bands except general empty at D4 weight 0.35, and all synthetic
exact bands. Synthetic confident-wrong pooled (cap at most
same-set v14 46, stricter than iter19): G15 and G15g85 42,
G15g70 46, G25 and G25g85 40, G25g70 49, G35 and G35g85 33,
G35g70 48.

## Expanded94 metrics (development-set)

Every number in this table is a development-set number.

| Model | Auto exact (dev) | Auto pp/occ/empty (dev) | Auto macro pp/occ (dev) | Auto LOSO pp/occ (dev) | Auto corr (dev) | Manual exact (dev) | Manual pp/occ (dev) | Decline/CW (dev) |
|---|---|---|---|---|---|---|---|---|
| v14 | 11/94 | 78.4/65.7/91.7 | 74.8/60.0 | 73.1-76.2 / 57.2-62.4 | 5.28 | 11/94 | 81.4/67.4 | 100% / 0 |
| G15 | 11/94 | 78.7/65.7/92.2 | 75.0/59.7 | 73.4-76.6 / 56.9-62.1 | 5.22 | 12/94 | 82.0/68.5 | 100% / 0 |
| G25 | 11/94 | 78.8/65.4/92.8 | 75.0/59.3 | 73.6-76.7 / 56.7-61.6 | 5.20 | 11/94 | 82.0/68.7 | 100% / 0 |
| G35 | 11/94 | 79.3/66.1/93.0 | 75.3/60.2 | 73.8-77.0 / 57.7-62.3 | 5.07 | 13/94 | 82.4/69.6 | 100% / 0 |
| G35g70 | 11/94 | 79.3/66.2/93.0 | 75.3/60.3 | 73.9-77.0 / 57.8-62.4 | 5.06 | 14/94 | 82.5/69.6 | 100% / 0 |

Gated g85 rows match ungated auto rows above at every weight
(development-set) and differ only slightly on manual
(development-set): G15g85 manual 12/94, 82.0/68.4
(development-set); G25g85 manual 11/94, 82.0/68.6
(development-set); G35g85 manual 13/94, 82.4/69.5
(development-set). G15g70 manual 12/94, 82.0/68.5
(development-set); G25g70 manual 11/94, 82.0/68.6
(development-set). Full per-candidate numbers, including LOSO
for all 9, are in metrics-iter20-ensemble.json
(development-set flagged in the keys).

## Synthetic metrics, auto_jitter (not real-photo accuracy)

| Model | General pp/occ/empty/exact | Close pp/occ/exact | Targeted pp/occ/exact | Shadow pp/occ/exact | Gibraltar pp/occ/exact | London pp/occ/exact | Hard17 pp/occ/exact | Hard18 pp/occ/exact | Hard pooled occ/exact | CW pooled |
|---|---|---|---|---|---|---|---|---|---|---:|
| v14 | 88.2/82.4/94.3/99 of 400 | 77.8/63.6/18 of 240 | 77.7/66.7/27 of 320 | 78.0/67.7/11 of 160 | 78.3/66.1/3 of 80 | 76.5/65.6/13 of 80 | 75.0/57.5/5 of 160 | 79.2/67.9/20 of 160 | 62.6/25 of 320 | 46 |
| G15 (g85/g70 same argmax) | 88.2/82.7/94.1/105 | 78.3/64.2/22 | 78.2/67.4/33 | 78.8/68.6/15 | in metrics | in metrics | 75.3/57.8/6 | 79.9/69.1/22 | 63.4/28 | 42/42/46 |
| G25 (g85/g70 same argmax) | 88.3/83.0/94.0/110 | 78.3/64.1/18 | 78.6/68.0/30 | 79.6/69.8/13 | in metrics | in metrics | 75.6/58.4/7 | 80.3/69.6/23 | 63.9/30 | 40/40/49 |
| G35 (g85 same argmax) | 88.3/83.1/93.7/111 | 78.1/63.8/17 | 78.6/68.3/28 | 79.7/70.3/12 | 78.1/66.3/4 | 77.0/66.5/12 | 75.8/58.9/8 | 80.6/70.2/21 | 64.5/29 | 33 |
| G35g70 | 88.2/83.1/93.7/111 | 78.0/63.8/17 | 78.6/68.3/28 | 79.7/70.3/12 | 78.2/66.3/4 | 77.0/66.5/12 | 75.8/58.8/8 | 80.6/70.1/21 | 64.4/29 | 48 |

Confident-wrong pooled counts id plus auto_jitter over general,
close, targeted, hard17, hard18. Id-variant and per-height
numbers for all candidates are in the metrics JSON.

## Bar head frozen verification

Bar arrays in both members (v14 G36e1a10 and D4) verified
per-array byte-equal (all 10 arrays: cw1, cb1, cw2, cb2, cw3,
cb3, w4, b4, w5, b5) against each other and against the
standalone reference iter12-bar/model_bar_F2e2a275.npz. Array
hash (sha256 over PARAM_KEYS names and array bytes)
287be1e4b0c501f96bf4adbc2fb5dba2b0cbb83b00ed7a8d5de9b3307a99c52c
for the reference and both members. Member file sha256 values
are in metrics-iter20-ensemble.json under members.

## Integration cost note (no candidate picked)

Any of the 9 would ship 2 point models (v14 small 99,529 params
plus D4 large 294,817 params = 394,346 point params) plus one
shared frozen bar head (99,529 params), total 493,875 params.
Float16 asset estimate 987,750 bytes versus v14 alone 398,116
bytes, about 2.48x, before compression. Member npz files sum to
2,172,250 bytes (float32 compressed, not the shipping format).
Measured forward on this VM (general synthetic set, 24 point
strips per board row, BLAS capped at 2): v14 30.2 ms per board
row, D4 72.1 ms, ensemble sum about 102.3 ms per board row
versus 30.2 ms for v14, about 3.4x in this run (absolute times
slower than iter19, likely shared VM load; ratio is the useful
figure), excluding feature extraction, bar head, tray strips,
DP, and device timing. Gating adds only a per-strip max and
select, negligible. Since none is picked, this cost is not
incurred.

## Honest interpretation

The ensemble direction still looks real on selection data
(score gains at every weight, synthetic hard pooled occupied
62.6 to 64.5 percent, shadow occupied 67.7 to 70.3 percent,
expanded94 per-point up at every weight, development-set), but
under the pre-registered guardrails it does not clear adoption
in iter20: low weights dip expanded94 macro occupied
(development-set), the 0.35 weight dips synthetic general
empty, and g70 gating hurts confident-wrong. Iter19 E10 at D4
weight 0.40 already failed its all221 honest check per the
coordinator note in the pre-registration, so nothing here
revives it. A future pre-registered iteration could target the
empty-accuracy tradeoff directly (for example a member trained
with stronger empty weighting) rather than re-weighting D4, but
weights and guardrails must be fixed before scoring again.
Target bar remains far from met, decline stays 100 percent on
expanded94 (development-set), mandatory review retained.

## Reproduction

    cd ~/workspace/board-vision-sim-loop/iter20-ensemble
    python3 eval_ensemble_iter20.py --workers 2 > eval-iter20-ensemble.log 2>&1

Pure numpy, system python3, CPU only. Render 155s, wall 460s in
this run. Standalone copies: eval_lib_v19.py and bar_dp.py from
iter19-train, sim-prototype-v19/ (prototype_v19.py,
inference_v19.py, train_lib_v19.py) from iter19-train. No code
from the repo worktree was run, built, or imported.

## Files

- ~/workspace/board-vision-sim-loop/iter20-ensemble/RESULTS-ensemble-iter20.md
- ~/workspace/board-vision-sim-loop/iter20-ensemble/metrics-iter20-ensemble.json
- ~/workspace/board-vision-sim-loop/iter20-ensemble/eval_ensemble_iter20.py
- ~/workspace/board-vision-sim-loop/iter20-ensemble/eval-iter20-ensemble.log
- ~/workspace/board-vision-sim-loop/iter20-ensemble/eval_lib_v19.py, bar_dp.py, sim-prototype-v19/
- No candidate-spec-iter20.json: no candidate picked.
