# Board vision v17 training results (iteration 17, train worker)

Hard-theme and occupied-emphasis training matched qualitatively to
pristine32 failure modes, warm started from v14 point head
G36e1a10, bar head frozen byte-equal from F2e2a275 in every
candidate (verified below), single-observation bar DP gamma 2.0
and bar margin tau 0.55 decline gate at evaluation. Mandatory
human review retained, decline threshold 0.6, temperature 1.12.
Downloaded frames are local evaluation data only, never
committed. No real labels used in training. No push, no merge, no
checkpoint, label, or manifest edits by this worker. Synthetic
numbers are not real-photo accuracy. No em dashes.

Selection protocol, stated plainly: candidate grid, guardrails,
score, and adoption bar were pre-registered in
PREREGISTRATION-v17.md before candidate training or evaluation on
the registered sets, including the pristine32 diagnosis summary.
Selection used ONLY held-out synthetic with fresh seeds (general
400 boards seed0 1710900, close-pair 240 boards seed0 1711900,
shadow 160 boards seed0 1712900, Gibraltar-like 80 and London-like
80 boards seed0 1713900 and 1714900, hard17 160 boards seed0
1715900, theme seeds disjoint from training) plus expanded94
per-source macro and leave-one-source-out (LOSO) macro range.
Expanded94 is a development-set and every expanded94 number below
is a development-set number. Pristine32 labels and predictions
were read for diagnosis only (diagnose_pristine32.py,
diagnosis-pristine32.txt); they were not trained on and not used
for selection or tuning. Pristine20, pristine38, new sources, and
all221 were never evaluated, tuned on, or used for selection by
this worker. Honest cells were not spent. No post-hoc candidates
were evaluated. The training code was smoke-tested once on reduced
board counts before the registered run (smoke-v17.log, hit its 280
second cap during H36 epoch 1 snapshots, smoke outputs deleted, no
design change). One pre-registration arithmetic slip, flagged
plainly: the registered chunk specs (main 800 boards x2 variants
plus hard 200, shadow 100, tall 100, targeted 100 auto_jitter
rows) total 2100 rows with 1300 jitter rows, not the 2000 and
1200 stated in the pre-registration total line. The coded design
matches the registered chunk specs; only the total line was wrong.

## Pristine32 diagnosis (read-only, diagnosis only)

Manual corners, 32 frames, 768 points: exact 0/32, per-point 59.5
percent, occupied 26.2 percent (98/374), empty 91.1 percent
(359/394). Auto corners: per-point 60.7, occupied 28.6, empty
91.1. Japan F12tRMaLh6w is sign-ambiguous and excluded from
sign-sensitive training and selection design; no Japan-like family
was added and no sign conclusion is drawn from it. Cyprus sign was
verified in iteration 16 (positive black, hue separation
reliable).

| Source | Theme | Manual occ | Auto occ | Dominant manual error |
|---|---|---:|---:|---|
| RgpswdJGf6E Australian | white/red, black field green/yellow pts and light field red/black pts | 50.8% (33/65) | 46.2% | occupied-to-empty 27, flips 3 |
| NEJlUrEfXFE Venice | cream field, red/black pts, white/red | 41.2% (28/68) | 44.1% | occupied-to-empty 24, flips 13 |
| IwP7BbEWhzA Austrian | dark field, red/teal pts, cream/red, 480p | 25.8% (16/62) | 27.4% | occupied-to-empty 27, empty-to-occupied 14 |
| cjcjOWva6dg Skopje | cream field, blue/tan pts, red/black | 18.4% (9/49) | 26.5% | occupied-to-empty 28, h1 0/11 |
| d1bnF87b-co Cyprus | charcoal field, red/white pts, black/maroon hue pair | 13.4% (9/67) | 11.9% | sign flips 41/67, often correct height |
| F12tRMaLh6w Japan | tan field, red/black pts, black/red glossy, sign-ambiguous | 4.8% (3/63) | 14.3% | occupied-to-empty 42, excluded from sign design |

Error taxonomy, manual, occupied points: occupied-to-empty
157/374 (42.0 percent) dominant, sign flips 80/374 (21.4),
same-sign wrong height 39/374 (10.4, 20 under, 19 over).
Empty-to-occupied 35/394. Positive occupied accuracy 38.0 percent
(73/192) versus negative 13.7 percent (25/182): the darker or red
set vanishes or flips. Height accuracy manual: h1 17.4 percent
(12/69), h2 31.8 (50/157), h3 21.8 (19/87), h4 12.0 (3/25), h5
40.0 (14/35, carried by Australian 5-stacks 11/20). Low stacks
vanish; height error is secondary to occupancy and sign.

Corners: auto is not systematically worse overall, but per-frame
variance is large on dark or low-resolution sources (Australian
frame_19800s auto minus 14 correct points versus manual; Austrian
swings minus 11, minus 6, plus 13, plus 5; one Austrian manual
frame 4/24). Corner error is variance and occasional catastrophe,
not a fixed bias. Shadow: no direct shadow label exists; the
pattern is dark fields, dark or red checkers on saturated points,
and glossy highlights, matched by mild no-cast shadow plus
dark-field hard themes, not stronger cast shadow.

## Verdict first

Reject all 18 candidates, keep v14 G36e1a10. No candidate passes
the pre-registered adoption bar, and no coordinator honest-cell
check is warranted for any v17 candidate. No per-frame prediction
files are saved for adoption, since none is adopted; the
expanded94 per-frame dumps written during evaluation were
deleted.

The binding failure is the score gain bar, not the guardrails.
Thirteen of 18 candidates pass every guardrail, including
expanded94 auto exact at least 10/94 (development-set), the
relative synthetic confident-wrong cap (candidates 37 to 40
versus same-set v14 baseline 38, cap baseline plus 2), and
hard17 synthetic occupied strictly above baseline (59.2 percent
baseline to at most 59.8). But the best score gain is H72e1a05 at
plus 0.0011 (0.6691 versus 0.6680 baseline), below the plus
0.0015 adoption bar. Movement is real but small: hard17 occupied
plus 0.2 to 0.6 points, general exact 100/400 to 101/400, close
exact 13/240 to at most 15/240, expanded94 auto exact
(development-set) 10/94 for most guardrail passers versus v14
11/94 (development-set).

Exact fragility, updated: only X36e1a02 (strong teacher-exact
replay, epoch 1, alpha 0.02) keeps expanded94 auto exact 11/94
(development-set), with score gain plus 0.0003. Every other
candidate is 10/94 or 9/94 (development-set); alpha 0.10 at epoch
2 is 9/94 in all three arms (development-set). Manual exact is
11/94 for baseline and every candidate (development-set), manual
per-point up to 81.5 and manual occupied up to 67.6 versus 81.4
and 67.4 (development-set). The strong-replay arm protected exact
at the smallest step and nowhere else; it did not buy score.

Baseline v14 reproduced, expanded94 auto (development-set):
exact 11/94, per-point 78.4 percent, corrections 5.28, empty
91.7, occupied 65.7, macro per-point 74.8, macro occupied 60.0,
LOSO macro per-point 73.1 to 76.2, LOSO macro occupied 57.2 to
62.4, sign flips 65, bar nonzero 10/19, bar empty false positives
0, decline 100 percent, confident-wrong 0. Expanded94 manual
(development-set): exact 11/94, per-point 81.4, corrections 4.57,
empty 96.0, occupied 67.4, macro 78.3/63.7, bar nonzero 8/19,
decline 100 percent, confident-wrong 0. Synthetic baseline
auto_jitter: general per-point 87.8, occupied 81.7, exact
100/400; close per-point 76.4, occupied 61.3, exact 13/240;
targeted per-point 79.3, occupied 68.7, exact 32/320; shadow
per-point 81.3, occupied 71.7, exact 19/160; hard17 per-point
76.4, occupied 59.2, exact 9/160; pooled confident-wrong 38.
Decline is 100 percent and confident-wrong is 0 on expanded94
auto and manual for baseline and every candidate
(development-set). Bar nonzero is 10/19 auto and 8/19 manual with
0 bar false positives for baseline and every candidate
(development-set).

## Guardrail pass/fail, all 18 candidates

Hard guardrails, pre-registered: expanded94 auto exact at least
10/94 and manual at least 10/94 (development-set), decline 100
percent and confident-wrong 0 on expanded94 (development-set),
synthetic hard17 jitter occupied strictly above v14, general
jitter per-point within 0.003, shadow and close jitter occupied
within 0.005, targeted jitter per-point within 0.003, synthetic
exact bands (general minus 3, close/shadow/hard17 minus 2),
synthetic confident-wrong pooled at most same-set baseline plus
2, macro per-point and occupied within 0.002 (development-set),
expanded94 auto occupied within 0.002 and empty at least 90.6
percent (development-set), synthetic general jitter empty within
0.5 points, bar head frozen byte-equal. Failure counts over 18
candidates: expanded auto exact 5 (development-set), expanded
auto occupied band 5 (development-set), macro band 3
(development-set). Every other guardrail passes for every
candidate, including the relative confident-wrong cap and hard17
occupied gain. Guardrail passers: 13. Adoptable candidates: none,
because no score gain reaches plus 0.0015.

| Candidate | Score | Gain | Exp auto exact (dev) | Exp auto pp/occ (dev) | Macro pp/occ (dev) | Exp man exact (dev) | Syn gen/close/shadow/hard17 exact | Hard17 occ | Syn conf-wrong | Failed guardrails |
|---|---|---:|---|---|---|---|---|---:|---:|---|
| v14 | 0.6680 | +0.0000 | 11/94 | 78.4/65.7 | 74.8/60.0 | 11/94 | 100/400, 13/240, 19/160, 9/160 | 59.2 | 38 | hard17_occ_gain |
| H72e1a05 | 0.6691 | +0.0011 | 10/94 | 78.4/65.7 | 74.8/60.0 | 11/94 | 101/400, 14/240, 18/160, 9/160 | 59.6 | 38 | none |
| X36e1a05 | 0.6690 | +0.0010 | 10/94 | 78.4/65.7 | 74.8/60.0 | 11/94 | 101/400, 14/240, 18/160, 9/160 | 59.6 | 39 | none |
| X36e1a10 | 0.6690 | +0.0010 | 10/94 | 78.4/65.6 | 74.8/60.0 | 11/94 | 101/400, 15/240, 18/160, 9/160 | 59.6 | 40 | none |
| H36e1a05 | 0.6689 | +0.0009 | 10/94 | 78.4/65.7 | 74.8/60.0 | 11/94 | 101/400, 14/240, 18/160, 9/160 | 59.5 | 37 | none |
| H72e1a10 | 0.6686 | +0.0007 | 9/94 | 78.3/65.5 | 74.7/59.9 | 11/94 | 101/400, 14/240, 18/160, 9/160 | 59.7 | 38 | exp_exact,exp_occupied |
| H36e1a10 | 0.6686 | +0.0006 | 9/94 | 78.3/65.5 | 74.7/59.9 | 11/94 | 101/400, 14/240, 17/160, 9/160 | 59.7 | 37 | exp_exact,exp_occupied |
| H36e2a05 | 0.6685 | +0.0006 | 10/94 | 78.4/65.6 | 74.7/59.9 | 11/94 | 101/400, 13/240, 18/160, 9/160 | 59.5 | 37 | none |
| H36e1a02 | 0.6684 | +0.0005 | 10/94 | 78.4/65.6 | 74.7/60.0 | 11/94 | 101/400, 14/240, 19/160, 9/160 | 59.5 | 38 | none |
| X36e2a05 | 0.6684 | +0.0004 | 10/94 | 78.4/65.6 | 74.7/59.9 | 11/94 | 101/400, 13/240, 18/160, 9/160 | 59.6 | 38 | none |
| H72e2a05 | 0.6684 | +0.0004 | 10/94 | 78.4/65.6 | 74.7/59.9 | 11/94 | 101/400, 13/240, 18/160, 9/160 | 59.5 | 38 | none |
| H72e1a02 | 0.6683 | +0.0003 | 10/94 | 78.4/65.6 | 74.7/60.0 | 11/94 | 101/400, 13/240, 18/160, 9/160 | 59.5 | 38 | none |
| X36e1a02 | 0.6683 | +0.0003 | 11/94 | 78.4/65.7 | 74.8/60.0 | 11/94 | 101/400, 13/240, 18/160, 9/160 | 59.4 | 38 | none |
| H72e2a02 | 0.6681 | +0.0001 | 10/94 | 78.4/65.6 | 74.7/60.0 | 11/94 | 101/400, 13/240, 18/160, 9/160 | 59.4 | 38 | none |
| X36e2a02 | 0.6681 | +0.0001 | 10/94 | 78.4/65.6 | 74.7/60.0 | 11/94 | 101/400, 13/240, 18/160, 9/160 | 59.4 | 38 | none |
| H36e2a02 | 0.6681 | +0.0001 | 10/94 | 78.4/65.6 | 74.7/60.0 | 11/94 | 101/400, 13/240, 18/160, 9/160 | 59.4 | 38 | none |
| H72e2a10 | 0.6680 | +0.0001 | 9/94 | 78.1/65.2 | 74.5/59.6 | 11/94 | 101/400, 13/240, 18/160, 9/160 | 59.8 | 39 | exp_exact,macro,exp_occupied |
| X36e2a10 | 0.6678 | -0.0002 | 9/94 | 78.1/65.2 | 74.5/59.6 | 11/94 | 101/400, 13/240, 18/160, 9/160 | 59.7 | 40 | exp_exact,macro,exp_occupied |
| H36e2a10 | 0.6677 | -0.0003 | 9/94 | 78.1/65.1 | 74.5/59.5 | 11/94 | 101/400, 14/240, 18/160, 9/160 | 59.7 | 37 | exp_exact,macro,exp_occupied |

Baseline row failure is the strict hard17 gain condition against
itself. Decline is 100 percent and confident-wrong is 0 on
expanded94 auto and manual for every candidate and baseline
(development-set).

## What the levers did, honestly

- Hard17 themes plus occupied emphasis: synthetic hard17 occupied
  59.2 to 59.3-59.8, hard17 per-point 76.4 to 76.5-76.7, hard17
  exact flat 9/160, general exact 100/400 to 101/400 for every
  candidate, close occupied 61.3 to at most 61.4, shadow occupied
  71.7 to at most 72.0. On the development-set, auto occupied is
  flat to slightly down (65.7 to 65.1-65.7, development-set) and
  exact falls to 10/94 or 9/94 (development-set) except X36e1a02.
  The diagnosis-matched synthetic set moves in the right direction
  by a few tenths; the development-set does not confirm a gain at
  adoption scale.
- Strong teacher-exact replay (X36 versus H36): the only exact
  11/94 keeper is X36e1a02 (development-set); at alpha 0.05 X36
  holds exact 10/94 with occupied 65.7 (development-set) where
  H36 also holds 10/94 and 65.7 (development-set). Score X36 is
  at or slightly above H36 at matched snapshots epoch 1 and equal
  or below at epoch 2. Directional exact protection at tiny alpha,
  no score breakthrough.
- Lambda_geo 72 versus 36 (H72 versus H36): H72e1a05 is the best
  scorer (+0.0011) and epoch losses are lower (H36 0.6405/0.6239,
  H72 0.6344/0.6160, X36 0.6360/0.6198), but exact behavior is the
  same pattern (10/94 at alpha 0.02-0.05 epoch 1, 9/94 at alpha
  0.10, development-set). No adoption credit.
- Alpha and epoch: exact 11/94 (development-set) survives only at
  alpha 0.02 in the strong-replay arm; alpha 0.05 costs one exact
  board in every arm (development-set) and epoch 2 alpha 0.10
  costs two (development-set). Score peaks at epoch 1 alpha 0.05.
  The exact-versus-gain tradeoff from iterations 15 and 16 is
  unchanged in shape, only softened: guardrails now pass at
  exact 10/94 (development-set), but the gain at that point is
  still below the score bar.
- Relative confident-wrong cap: candidates 37 to 40 versus
  same-set baseline 38, cap 40, all pass. The iteration 16 cap
  calibration error is fixed and does not bind here.

## Context cells (not re-evaluated here)

All221 auto for v14 (coordinator cells): exact 21/221, per-point
76.6 percent, corrections 5.79, occupied 62.4 percent, decline
100 percent, confident-wrong 0. Expanded94 is a development-set
(exact 11/94 for v14, development-set). Pristine32 was read for
diagnosis only; pristine20, pristine38, and all221 honest cells
were not run by this worker.

## V17 changes

Code in sim-prototype-v17/ (prototype_v17.py copied from v16 plus
make_hard17_themes, five generic families, no Japan-like family;
inference_v17.py; train_v17.py), eval_v17.py, select_v17.py,
bar_dp.py copied from iter16-train, diagnose_pristine32.py.
Training rows 2100 (main 800 boards id plus auto_jitter, hard17
200, shadow 100, tall 100, targeted 100 auto_jitter chunks; see
arithmetic-slip note above), jitter rows 1300. Workers 2, threads
capped at 2. Train wall 2494 seconds under shared CPU contention,
train render 219 seconds, selection render 423 seconds,
expanded94 evaluation 168 seconds. Unique-board height share of
occupied: h1 37.9, h2 29.8, h3 16.9, h4 6.1, h5 4.5, h6 2.3, h7
2.5 percent; empty fraction 49.6 percent. Themes of 180 as
registered: classic 12, aug 12, sat 12, real 36, hard 18,
Malta/Oslo 9, close 18, Gibraltar 9, London 12, shadow 12,
hard17 30. Teacher exact rows 282/2100, near-exact 216/2100.

## Bar head frozen verification

Bar array hash (sha256 over PARAM_KEYS names and array bytes)
287be1e4b0c501f96bf4adbc2fb5dba2b0cbb83b00ed7a8d5de9b3307a99c52c
for F2e2a275 and for all eighteen candidates. Independent check
after training: every bar array byte-equal to F2e2a275
(np.array_equal per key) in every saved candidate file, 18 of 18.
No candidate is adopted, so no chosen weights path or hash is
issued; v14 model_v14_candidateG36e1a10.npz remains the candidate
point head.

## Target bar status and next levers

Not met, and unchanged by this iteration: best cells remain v14
exact 11/94 expanded94 auto and manual (development-set), all221
auto exact 21/221, per-point 76.6, corrections 5.79, decline 100
percent, against targets of 75 to 90 percent exact, 98 percent
per-point, at most 1.0 corrections. Mandatory review remains
essential. Next levers, in order: (1) warm-start fine-tuning of
this head keeps trading one exact board (development-set) for
score gains below the adoption bar across iterations 15, 16, and
17; a step change likely needs a different lever than theme mix,
replay strength, or lambda at alpha 0.02-0.10, for example a
larger-capacity or context-aware reader, or training data closer
to broadcast appearance at scale; (2) pristine32 diagnosis says
occupied-to-empty on dark or red checkers and hue-only sign
separation are the real-photo blockers, so any future reader
should be measured on those slices synthetically before honest
cells are spent; (3) corner variance on dark and low-resolution
sources is a separate track, point-head training does not absorb
it; (4) coordinator honest cells stay unspent for v17, since no
candidate passed the score gain bar.

## Reproduction commands

Run from ~/workspace/board-vision-sim-loop/iter17-train.
Pure numpy, system python3, no torch, CPU only, workers 2.

    cd sim-prototype-v17 && python3 train_v17.py --workers 2 > ../train-v17.log 2>&1
    cd ..
    MODELS="v14=v14"; for v in H36 H72 X36; do for e in 1 2; do for a in 02 05 10; do MODELS="$MODELS,${v}e${e}a${a}=model_v17_candidate${v}e${e}a${a}.npz"; done; done; done
    python3 eval_v17.py --models "$MODELS" > eval-v17.log 2>&1
    python3 select_v17.py > select-v17.log 2>&1

## Files

- RESULTS-train-iter17.md, PREREGISTRATION-v17.md,
  diagnosis-pristine32.txt, diagnose_pristine32.py, metrics-v17.json
  (combined synthetic plus expanded94 selection, development-set
  flagged), metrics-v17-expanded94.json, train-v17-info.json,
  train-v17.log, smoke-v17.log, eval-v17.log, select-v17.log
- model_v17_candidate{H36,H72,X36}e{1,2}a{02,05,10}.npz
  (18 candidates; none adopted, keep v14)
- sim-prototype-v17/prototype_v17.py, inference_v17.py,
  train_v17.py; eval_v17.py, select_v17.py, bar_dp.py
