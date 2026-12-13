# Board vision v18 training results (iteration 18 track 1, bigger change)

From-scratch larger strip CNN with easy to hard curriculum,
bar head frozen byte-equal from F2e2a275 in every evaluated
candidate (verified below), single-observation bar DP gamma 2.0
and bar margin tau 0.55 decline gate at evaluation. Mandatory
human review retained, decline threshold 0.6, temperature 1.12.
Downloaded frames are local evaluation data only, never
committed. No real labels used in training. No push, no merge,
no checkpoint, label, or manifest edits by this worker. Work
only in iter18-train. Synthetic numbers are not real-photo
accuracy. No em dashes.

## Verdict first

Reject all evaluated candidates (B, C1, C2), keep v14
G36e1a10. The exact guardrail fails for every candidate:
expanded94 auto exact B 4/94, C1 5/94, C2 6/94 versus the
pre-registered at least 11/94 and v14 11/94 (all
development-set). Score gains are negative: B minus 0.0782,
C1 minus 0.0541, C2 minus 0.0321 versus the plus 0.0015
adoption bar. No coordinator honest-cell check is warranted.
Honest, pristine, and all221 cells were not spent by this
worker.

EMA candidate status, stated plainly: a service restart killed
the training process during the C2 synthetic snapshot
evaluation, after all training epochs completed and C2 weights
were saved. EMA weights existed only in memory and are lost.
EMA was not evaluated and is not adoptable. C2 synthetic
evaluation was recovered by recover_c2.py, which re-rendered
the registered selection sets with identical seeds and verified
identity by exact v14 metric match on all six synthetic sets,
both variants, before evaluating C2. No design or selection
change was made in recovery.

## Pre-registration summary

PREREGISTRATION-v18.md was written before candidate training or
selection evaluation. Guardrails fixed there: expanded94 auto
exact at least 11/94 to adopt (development-set), expanded94
manual exact at least 10/94 (development-set), decline 100
percent and confident-wrong 0 on expanded94 auto and manual
(development-set), synthetic confident-wrong pooled at most
same-set v14 baseline plus 2 (relative cap), bar head frozen
byte-equal to F2e2a275, synthetic hard pooled (hard17 plus
hard18) auto_jitter occupied strictly above v14, synthetic
no-regression and exact bands, expanded94 macro and occupied
bands (development-set), and score gain at least plus 0.0015.
Selection was held-out synthetic with fresh seeds plus
expanded94 macro and leave-one-source-out (LOSO) only.
Expanded94 is a development-set and every expanded94 number
below is a development-set number. Honest, pristine, and
all221 cells were never evaluated, tuned on, or used for
selection by this worker. A smoke test on reduced board counts
ran before the registered run (smoke-v18.log, outputs deleted,
no design change).

## Architecture and training

Point head from scratch, He init seed 18190, no warm start, no
alpha blending toward v14. Strip CNN structure as v14 (3x3 conv
stride (1,2), zoned width pooling, 1D convs along height,
flatten, hidden, 17 logits) at much larger capacity: C1 32,
C2 48, C3 48, plus extra 1D conv cw3b 48 to 48 kernel 3 along
height, hidden 192. Point parameters 294,817 versus v14
99,529, about 3.0x. Candidate files are about 1.46 MB each
versus about 0.70 MB for v17 candidates. Bar head architecture
unchanged and frozen.

Curriculum, fresh synthetic boards each phase, no real labels:
phase A easy 1,400 boards id plus auto_jitter, 2,800 rows,
1 epoch lr 0.0022, loss 1.4223, mean geometric-mean G 0.3105.
Phase B main 2,000 boards, 3,000 rows, 2 epochs lr 0.0016 and
0.0011, loss 1.1042 then 0.9352, G 0.3713 then 0.4354;
snapshot B at end of phase B. Phase C hard 2,200 boards, 2,700
rows, 2 epochs lr 0.0007 and 0.00035, loss 0.7954 then 0.7139,
G 0.4860 then 0.5248; snapshots C1 and C2 at epoch ends.
Teacher-exact replay standard factors in phase C only, teacher
v14 on synthetic rows only (teacher exact 299/2700 rows, near
264/2700). Total unique boards 5,600, rows 8,500, row-passes
14,200, versus the v14 run at 1,550 unique boards and 2,650
rows. Hard themes targeted the iter17 diagnosis qualitatively
(negative or dark occupied 13.7 percent versus positive 38.0
percent on pristine32 diagnosis-only, sign flips, hue-only
separation, low stacks vanishing) without training on pristine
labels: hard17 themes, new hard18 themes (dark saturated,
red negative on matching points, black versus maroon hue-only,
cream-on-cream, dark blue-green), close-pair, shadow, and a
low-stack position sampler in phase C (h1 plus h2 were 83.0
percent of occupied points in phase C unique boards). Japan
sign-ambiguous family excluded. Loss retained from v17 (sign
lambda 0.9, empty lambda 0.3, focal 0.5, height weights,
lambda_geo 36, dropout 0.10, Adam, batch 20 rows). CPU only,
workers 2, BLAS threads capped at 2. Renders: selection 362s,
phase A 255s, phase B 263s, phase C 129s. Training epochs:
493s, 373s, 319s, 295s, 295s under shared CPU contention.
Recorded train wall to the restart was 3,136s; recovery,
expanded94 evaluation, and selection added about 5 minutes.

## Synthetic metrics, v14 versus candidates

Held-out synthetic, fresh seeds, auto_jitter variant. Synthetic
is not real-photo accuracy.

| Model | General pp/occ/exact | Close pp/occ/exact | Targeted pp/occ/exact | Shadow pp/occ/exact | Hard17 pp/occ/exact | Hard18 pp/occ/exact | Hard pooled occ/exact | Conf-wrong pooled |
|---|---|---|---|---|---|---|---|---:|
| v14 | 88.0/82.4/100 of 400 | 79.6/66.0/20 of 240 | 78.9/68.7/35 of 320 | 76.8/65.2/11 of 160 | 76.5/60.0/12 of 160 | 80.8/70.2/16 of 160 | 65.2/28 of 320 | 30 |
| B | 79.7/71.0/31 of 400 | 73.1/58.0/3 of 240 | 74.3/64.5/8 of 320 | 74.0/62.6/2 of 160 | 73.2/59.4/6 of 160 | 74.9/62.8/5 of 160 | 61.1/11 of 320 | 0 |
| C1 | 81.3/74.2/35 of 400 | 75.3/61.0/9 of 240 | 76.1/66.5/17 of 320 | 76.6/67.3/6 of 160 | 73.5/59.1/3 of 160 | 78.0/67.9/15 of 160 | 63.5/18 of 320 | 7 |
| C2 | 81.4/74.8/36 of 400 | 75.5/61.9/9 of 240 | 77.5/69.1/17 of 320 | 77.7/69.0/8 of 160 | 76.0/65.4/8 of 160 | 78.9/70.0/17 of 160 | 67.7/25 of 320 | 11 |

Confident-wrong pooled counts both variants over general,
close, targeted, hard17, and hard18. Relative cap is same-set
v14 30 plus 2 equals 32; all candidates pass it (0, 7, 11),
largely because the undertrained head is less confident, not
because it reads better. Decline behavior on expanded94 is
reported below (development-set).

What moved, honestly: the hard curriculum did move its matched
synthetic slices by C2. Hard pooled occupied 67.7 versus v14
65.2, hard17 occupied 65.4 versus 60.0, shadow occupied 69.0
versus 65.2, targeted occupied 69.1 versus 68.7, hard18 exact
17/160 versus 16/160. Negative occupied accuracy improved
relative to positive on hard sets (hard pooled pos 63.8, neg
71.7 for C2 versus v14 pos 67.8, neg 62.6), consistent with
the dark-checker emphasis. But general per-point 81.4 versus
88.0, general exact 36/400 versus 100/400, and close occupied
61.9 versus 66.0 show the from-scratch head is far from v14
overall. Loss was still falling steeply at the end (0.9352 to
0.7954 to 0.7139 across the last three epochs, G 0.4354 to
0.5248), so this run mainly proves the registered budget
(14,200 row-passes, about 710 optimizer steps) is too small to
train a 3x head from scratch to v14 level; it does not prove
the larger architecture is worse at equal training. Capacity
and undertraining are confounded here.

## Expanded94 metrics (development-set)

Every number in this section is a development-set number.

| Model | Auto exact (dev) | Auto pp/occ/empty (dev) | Auto macro pp/occ (dev) | Auto LOSO pp/occ (dev) | Auto corr (dev) | Manual exact (dev) | Manual pp/occ (dev) | Decline/conf-wrong (dev) |
|---|---|---|---|---|---:|---|---|---|
| v14 | 11/94 | 78.4/65.7/91.7 | 74.8/60.0 | 73.1-76.2 / 57.2-62.4 | 5.28 | 11/94 | 81.4/67.4 | 100% / 0 |
| B | 4/94 | 71.6/52.3/91.8 | 67.2/46.1 | 65.2-68.9 / 43.0-48.6 | 6.91 | 4/94 | 76.3/60.4 | 100% / 0 |
| C1 | 5/94 | 73.3/56.1/91.2 | 67.9/48.2 | 65.9-69.6 / 45.1-51.0 | 6.52 | 8/94 | 78.3/64.3 | 100% / 0 |
| C2 | 6/94 | 74.2/58.0/91.1 | 69.0/51.4 | 67.0-70.5 / 48.5-54.1 | 6.30 | 8/94 | 77.9/64.1 | 100% / 0 |

Bar nonzero auto (development-set): v14 10/19, B 9/19, C1
9/19, C2 9/19, bar false positives 0 for all (development-set).
Sign flips auto (development-set): v14 65, B 58, C1 61, C2 66.
Positive and negative occupied auto (development-set): v14
71.1/60.0, B 61.0/43.2, C1 63.0/48.8, C2 65.5/50.1. The
synthetic negative-occupied gain did not transfer to the
development-set at this training budget.

## Guardrail pass/fail per candidate

Score: v14 0.6774, B 0.5992 (gain minus 0.0782), C1 0.6233
(minus 0.0541), C2 0.6453 (minus 0.0321). Adoption needs every
guardrail plus gain at least plus 0.0015. None pass.

Passing guardrails for all three candidates: decline 100
percent and confident-wrong 0 on expanded94 (development-set),
synthetic confident-wrong relative cap (at most 32), bar head
frozen byte-equal, expanded94 auto empty at least 90.6 percent
(development-set). C2 additionally passes hard pooled occupied
strictly above v14, shadow occupied band, and hard18 exact
band. C1 additionally passes shadow occupied band.

Failed guardrails:
- B (15): expanded auto exact at least 11/94 (development-set),
  expanded manual exact at least 10/94 (development-set), hard
  pooled occupied above v14, general pp band, shadow occupied
  band, close occupied band, targeted pp band, general, close,
  shadow, hard17, and hard18 exact bands, macro band
  (development-set), expanded occupied band (development-set),
  general empty band.
- C1 (13): expanded auto exact at least 11/94
  (development-set), expanded manual exact at least 10/94
  (development-set), hard pooled occupied above v14, general pp
  band, close occupied band, targeted pp band, general, close,
  shadow, and hard17 exact bands, macro band (development-set),
  expanded occupied band (development-set), general empty band.
- C2 (12): expanded auto exact at least 11/94
  (development-set), expanded manual exact at least 10/94
  (development-set), general pp band, close occupied band,
  targeted pp band, general, close, shadow, and hard17 exact
  bands, macro band (development-set), expanded occupied band
  (development-set), general empty band.

Adopted: none. Rejected: B, C1, C2. EMA: lost, not evaluated,
not adoptable. Candidate remains v14 G36e1a10 point head plus
bar head F2e2a275 frozen plus bar DP gamma 2 plus tau 0.55.

## Bar head frozen verification

Bar array hash (sha256 over PARAM_KEYS names and array bytes)
287be1e4b0c501f96bf4adbc2fb5dba2b0cbb83b00ed7a8d5de9b3307a99c52c
for F2e2a275 and for B, C1, and C2. Independent check after
training: every bar array byte-equal to F2e2a275
(np.array_equal per key) in every saved candidate file, 3 of 3.
Point parameters 294,817 in each candidate file.

## Context cells (not re-evaluated here)

All221 auto for v14 (coordinator cells): exact 21/221,
per-point 76.6 percent, corrections 5.79, occupied 62.4
percent, decline 100 percent, confident-wrong 0. Expanded94
auto exact 11/94 for v14 (development-set). Honest, pristine,
and all221 cells were not run by this worker.

## Next levers, honestly

1. If the bigger head is retried, budget is the binding
   constraint: loss and G were still improving fast at the
   registered stop. A fair test needs several times the
   row-passes at sustained learning rate (for example repeated
   fresh-board epochs in phase B before hard phase C), which
   at current CPU throughput means hours, not about 90 minutes,
   or a faster training implementation. Pre-register that
   budget explicitly; do not extend this run post-hoc.
2. The hard-theme and low-stack curriculum moved matched
   synthetic hard and shadow occupied above v14 by C2 even
   while undertrained. That slice design is worth keeping in
   any longer run, measured synthetically before honest cells
   are spent.
3. Warm-start fine-tuning (iterations 15 to 17) and this
   undertrained from-scratch run both fail the exact guardrail
   (development-set). Exact protection at 11/94
   (development-set) remains the binding constraint either way.
4. Mandatory review remains essential. Target bar is far from
   met and unchanged by this iteration.

## Reproduction commands

Run from ~/workspace/board-vision-sim-loop/iter18-train.
Pure numpy, system python3, no torch, CPU only, workers 2.
Note the service-restart recovery step for C2 synthetic
evaluation and the lost EMA snapshot described above.

    cd sim-prototype-v18 && python3 train_v18.py --workers 2 > ../train-v18.log 2>&1
    cd ..
    python3 recover_c2.py > recover-c2.log 2>&1
    python3 eval_v18.py --models "v14=v14,B=model_v18_candidateB.npz,C1=model_v18_candidateC1.npz,C2=model_v18_candidateC2.npz" > eval-v18.log 2>&1
    python3 select_v18.py > select-v18.log 2>&1

## Files

- ~/workspace/board-vision-sim-loop/iter18-train/RESULTS-train-iter18.md
- ~/workspace/board-vision-sim-loop/iter18-train/PREREGISTRATION-v18.md
- ~/workspace/board-vision-sim-loop/iter18-train/model_v18_candidateB.npz (rejected)
- ~/workspace/board-vision-sim-loop/iter18-train/model_v18_candidateC1.npz (rejected)
- ~/workspace/board-vision-sim-loop/iter18-train/model_v18_candidateC2.npz (rejected)
- ~/workspace/board-vision-sim-loop/iter18-train/metrics-v18.json (combined synthetic plus expanded94 selection, development-set flagged)
- ~/workspace/board-vision-sim-loop/iter18-train/metrics-v18-expanded94.json (development-set)
- ~/workspace/board-vision-sim-loop/iter18-train/train-v18-info.json
- ~/workspace/board-vision-sim-loop/iter18-train/train-v18.log, smoke-v18.log, recover-c2.log, eval-v18.log, select-v18.log
- ~/workspace/board-vision-sim-loop/iter18-train/sim-prototype-v18/prototype_v18.py, inference_v18.py, train_v18.py
- ~/workspace/board-vision-sim-loop/iter18-train/eval_v18.py, select_v18.py, bar_dp.py, recover_c2.py
