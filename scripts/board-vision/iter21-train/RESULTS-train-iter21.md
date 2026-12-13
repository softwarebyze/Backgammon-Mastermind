# Iteration 21 train results: midlum_positive_dark_pair warm-start test

Pre-registration: PREREGISTRATION-iter21-train.md, written before
any iter21 scoring or training, with one arithmetic correction
note appended before any candidate was trained or scored (main
750 boards so total rows and the 4 and 6 percent family shares
hold; see the note in that file). Candidate entering: v14 point
head G36e1a10 plus bar head F2e2a275 frozen byte-equal plus bar
DP gamma 2.0 plus bar margin tau 0.55, decline 0.6, temperature
1.12. Selection used only fresh-seed held-out synthetic plus
expanded94 macro and LOSO. Expanded94 is a development set and
every expanded94 number below is flagged development-set.
Synthetic numbers are labeled synthetic and are not real-photo
accuracy. No all221, pristine, unseen, or honest-check set was
scored, tuned on, or used. Blue-gray sources 4UruOwdoyu8 and
B7O7UitabM0 were not trained on or used. Mandatory human review
retained. No em dashes.

## Verdict first

Reject all 12 candidates, keep v14, spend no honest cell. The
midlum family at 4 and 6 percent of rows inside the hard cap,
warm-started from v14 with the registered recipe (2 epochs, lr
0.00008 then 0.00005, lambda_geo 36, standard teacher replay,
alpha 0.02, 0.05, 0.10 toward trained), did not move its own
held-out synthetic family slice: synthetic midlum auto_jitter
occupied stayed at 67.7 to 67.8 percent versus v14 67.8 percent,
and synthetic midlum positive occupied fell slightly in every
candidate, 55.4 to 55.8 percent versus v14 55.9 percent. Every
candidate therefore fails the pre-registered synthetic midlum
positive guardrail, every candidate raises synthetic
confident-wrong pooled above the same-set v14 baseline (52 to 54
versus 51), and 9 of 12 lose expanded94 auto exact
(development-set). Best score is M4e1a10 at 0.6794, gain plus
0.0015 over same-run v14 0.6779, but it fails expanded94 auto
exact 10/94 versus at least 11/94 (development-set), synthetic
confident-wrong pooled 54 versus at most 51, and both synthetic
midlum guardrails. No candidate is adoptable and no honest check
is warranted from this lane. The family lever as registered was
too weak at these alphas and shares to change the positive
read; that is a result about this recipe, not evidence the
diagnosis family is wrong, and any stronger variant (larger
alpha, higher share, occupied-to-empty penalty) needs its own
pre-registration.

## Baseline reproduction, same run

v14 on the selection sets in this run: expanded94 auto exact
11/94, per-point 78.4 percent, occupied 65.7 percent, empty
91.7 percent, macro per-point 74.8, macro occupied 60.0, LOSO
macro per-point 73.1 to 76.2, decline 100 percent,
confident-wrong 0 (all development-set); expanded94 manual
exact 11/94, per-point 81.4 percent, occupied 67.4 percent,
decline 100 percent, confident-wrong 0 (development-set). This
matches the known v14 expanded94 development-set cells. Synthetic
v14 auto_jitter: general per-point 88.8 percent, occupied 83.7,
exact 109/400; close-pair occupied 66.1, exact 13/240; shadow
occupied 66.2; hard pooled occupied 64.2, exact 23/320; midlum
family occupied 67.8, positive 55.9, negative 79.7, empty 94.9,
exact 23/240 (all synthetic). Synthetic confident-wrong pooled
51. Mean predicted borne-off on synthetic true-borne-off-0 sides
0.747 (857 sides, 640 boards, synthetic).

## Arms and family implementation

Two arms, 2002 realized rows each (gen_mix rounding on the main
mix gives 1502 main rows instead of 1500; family shares are
80/2002 = 3.996 percent for M4 and 120/2002 = 5.994 percent for
M6). Hard chunk fixed at 200 auto_jitter rows in both arms:
M4 pooled hard17/hard18 120 rows plus family 80 rows, replacing
all hue_close_lum and low_contrast_low_stacks share; M6 pooled
80 rows plus family 120 rows. Family slices clean/mild 32,
train/mild 32, broadcast/mild 16 rows in M4 and 48/48/24 in M6.
Family themes 48, seed 211109: main variant 35 themes,
white-versus-dark-red subvariant 13 themes; point match both 25,
one 11, neither 12; fields white/cream 29, navy 9, wood 6, grey
4. Main-variant positive Y range in the training themes 80.7 to
139.3, negative Y 15.3 to 59.9, gap 37.9 to 88.0, inside the
registered spec. Sampler guard passed both arms: expected share
of rows with positive Y under 140 and dark negative 26.9 percent
(M4) and 27.7 percent (M6), above the 4 percent assert; the
assert is not binding because main and hard theme pools already
contain many such rows, which is itself informative: absolute
positive luminance alone is present in training, the missing
cell is the point-matched mid-luminance combination. Broadcast
slice implemented in the renderer copy as registered (downscale
50 to 75 percent, JPEG quality 30 to 60 with 4:2:0 subsampling,
blur 0.3 to 0.9). Held-out midlum selection set: 240 boards,
main-variant themes 168 boards seed0 2117900 plus subvariant
themes 72 boards seed0 2118000, pooled for the guardrail,
theme seed 2120107 disjoint from training. Synthetic v14 on the
main-variant subset alone: auto_jitter occupied 61.0 percent,
positive 43.3, negative 79.1, exact 4/168; subvariant occupied
83.4, positive 85.9, exact 19/72 (all synthetic). The main
variant is the weak cell, as diagnosed, and candidates did not
improve it: best synthetic main-variant positive among
candidates is 43.2 percent versus v14 43.3 percent.

## Candidates, scores, and guardrails

Score formula as pre-registered (expanded94 terms
development-set, rest synthetic). All candidates pass decline
100 percent and confident-wrong 0 on expanded94 auto and manual
(development-set), expanded94 manual exact at least 10/94
(development-set, all 11/94), macro and empty bands
(development-set) except M6e2a10 expanded94 auto occupied band
(development-set), and all synthetic no-regression and exact
bands. Failures are concentrated in three guardrails:
synthetic midlum positive above v14 (12 of 12 fail), synthetic
confident-wrong pooled at most v14 (12 of 12 fail, 52 to 54
versus 51), expanded94 auto exact at least 11/94
(development-set, 9 of 12 fail), plus synthetic midlum occupied
above v14 (7 of 12 fail; the other 5 tie at 67.8 percent, which
is not strictly above).

| Candidate | Score | Gain | Exp auto exact (dev) | Exp man exact (dev) | Syn CW | Syn midlum occ/pos | Failed guardrails |
|---|---:|---:|---:|---:|---:|---:|---|
| v14 | 0.6779 | 0 | 11/94 | 11/94 | 51 | 67.8/55.9 | baseline |
| M4e1a10 | 0.6794 | +0.0015 | 10/94 | 11/94 | 54 | 67.7/55.4 | exp exact (dev), syn CW, midlum occ, midlum pos |
| M4e2a10 | 0.6789 | +0.0010 | 9/94 | 11/94 | 53 | 67.7/55.4 | exp exact (dev), syn CW, midlum occ, midlum pos |
| M6e1a05 | 0.6788 | +0.0009 | 10/94 | 11/94 | 53 | 67.8/55.8 | exp exact (dev), syn CW, midlum pos |
| M6e1a10 | 0.6787 | +0.0008 | 9/94 | 11/94 | 54 | 67.7/55.6 | exp exact (dev), syn CW, midlum occ, midlum pos |
| M4e2a05 | 0.6787 | +0.0008 | 10/94 | 11/94 | 53 | 67.7/55.6 | exp exact (dev), syn CW, midlum occ, midlum pos |
| M4e1a05 | 0.6787 | +0.0008 | 10/94 | 11/94 | 53 | 67.7/55.6 | exp exact (dev), syn CW, midlum occ, midlum pos |
| M6e2a05 | 0.6787 | +0.0008 | 10/94 | 11/94 | 53 | 67.8/55.7 | exp exact (dev), syn CW, midlum pos |
| M6e2a10 | 0.6785 | +0.0005 | 9/94 | 11/94 | 54 | 67.7/55.4 | exp exact (dev), exp occ band (dev), syn CW, midlum occ, midlum pos |
| M4e1a02 | 0.6784 | +0.0004 | 11/94 | 11/94 | 52 | 67.8/55.8 | syn CW, midlum pos |
| M6e1a02 | 0.6784 | +0.0004 | 11/94 | 11/94 | 52 | 67.8/55.8 | syn CW, midlum pos |
| M4e2a02 | 0.6783 | +0.0004 | 11/94 | 11/94 | 52 | 67.8/55.8 | syn CW, midlum pos |
| M6e2a02 | 0.6781 | +0.0002 | 10/94 | 11/94 | 52 | 67.8/55.8 | exp exact (dev), syn CW, midlum pos |

Expanded94 columns are development-set; synthetic columns are
synthetic. Full per-candidate synthetic sets (general, close by
family, targeted by set, hard17, hard18, hard pooled, midlum,
midlum main, midlum subvariant, both variants), expanded94
macro and LOSO (development-set), guardrail pass/fail per arm,
and model file hashes are in metrics-train-iter21.json.
Mean predicted borne-off on synthetic true-borne-off-0 sides
ranged 0.742 to 0.756 across candidates versus v14 0.747
(synthetic, reported not guardrailed); the family did not
reduce the DP borne-off sink on these synthetic sets.

## Bar head verification

Bar head F2e2a275 array sha256
287be1e4b0c501f96bf4adbc2fb5dba2b0cbb83b00ed7a8d5de9b3307a99c52c
in every saved candidate, verified per array byte-equal to
iter12-bar/model_bar_F2e2a275.npz at save time in train_v21.py
(assert per candidate) and recorded in metrics-train-iter21.json.
No candidate passed, so no candidate model is recommended; all
12 candidate npz files remain in this directory for inspection,
for example model_v21_candidateM4e1a10.npz sha256
0140e2a935cc833c41c8cf578ed128811295a105cd0db88c9aa837afa8473134.

## Reproduce

From ~/workspace/board-vision-sim-loop/iter21-train:

```
cd sim-prototype-v21 && python3 train_v21.py
cd .. && python3 eval_expanded94_v21.py --models "v14=v14,M4e1a02=model_v21_candidateM4e1a02.npz,M4e1a05=model_v21_candidateM4e1a05.npz,M4e1a10=model_v21_candidateM4e1a10.npz,M4e2a02=model_v21_candidateM4e2a02.npz,M4e2a05=model_v21_candidateM4e2a05.npz,M4e2a10=model_v21_candidateM4e2a10.npz,M6e1a02=model_v21_candidateM6e1a02.npz,M6e1a05=model_v21_candidateM6e1a05.npz,M6e1a10=model_v21_candidateM6e1a10.npz,M6e2a02=model_v21_candidateM6e2a02.npz,M6e2a05=model_v21_candidateM6e2a05.npz,M6e2a10=model_v21_candidateM6e2a10.npz" --out metrics-v21-expanded94.json
python3 select_v21.py
```

Train wall 1189 seconds in the registered run. A reduced-count
smoke test was run first per the pre-registration; smoke outputs
were deleted and played no part in selection (smoke-v21.log
retained). Deviations from the pre-registration text, all
disclosed: realized rows 2002 not 2000 from gen_mix rounding
(family shares 3.996 and 5.994 percent); held-out midlum set
generated as main 168 boards seed0 2117900 plus subvariant 72
boards seed0 2118000 instead of one 240-board generation, pooled
exactly as registered; the arithmetic correction note in the
pre-registration. No other deviation. Selection decision:
reject all, keep v14. Coordinator should not spend a pristine
honest check on any iter21 candidate.
