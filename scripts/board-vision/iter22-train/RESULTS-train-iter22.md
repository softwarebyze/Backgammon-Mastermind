# Iteration 22 train results: stronger midlum dose test (lever a)

Pre-registration: PREREGISTRATION-iter22-train.md, written before
any iter22 training or scoring. Exactly one lever was tested:
(a) larger alpha/share for the unchanged iter21
midlum_positive_dark_pair family. The occupied-to-empty penalty
lever (b) was not used; loss and lambdas are unchanged from
iter21. Candidate entering: v14 point head G36e1a10 plus bar
head F2e2a275 frozen byte-equal plus bar DP gamma 2.0 plus bar
margin tau 0.55, decline 0.6, temperature 1.12. Selection used
only fresh-seed held-out synthetic plus expanded94 macro and
LOSO. Expanded94 is a development set and every expanded94
number below is flagged development-set. Synthetic numbers are
labeled synthetic and are not real-photo accuracy. No all221,
pristine, unseen, or honest-check set was scored, tuned on, or
used. Blue-gray sources 4UruOwdoyu8 and B7O7UitabM0 were not
trained on or used. Mandatory human review retained, decline
flagging retained. No em dashes.

## Verdict first

Reject all 6 candidates, keep v14, spend no honest cell. The
stronger dose (family share 10 percent of rows, filling the
whole 200-row hard cap, alpha 0.10, 0.20, 0.35 toward trained,
epochs 1 and 2; maximum effective dose about 5.8 times the
iter21 maximum) still did not lift the synthetic midlum
positive read: synthetic midlum auto_jitter positive occupied
was 54.1 to 54.9 percent versus v14 54.9 percent synthetic, so
the pre-registered strictly-above guardrail failed 6 of 6
(best candidate ties v14 exactly at 0.549495). The dose
response is informative and negative: as alpha rises, synthetic
midlum occupied rises slightly (67.3 to 67.7 percent synthetic)
but only through the negative side (79.7 to 81.4 percent
synthetic), while synthetic midlum positive falls monotonically
with alpha at both epochs (54.9, 54.3, 54.1 percent synthetic
at epoch 1; 54.9, 54.3, 54.2 percent synthetic at epoch 2) and
synthetic midlum main-variant positive falls from v14 43.4
percent synthetic to 42.6 percent synthetic at alpha 0.35.
Every candidate also loses expanded94 auto exact (7/94 to
10/94 versus at least 11/94, development-set), 4 of 6 raise
synthetic confident-wrong pooled above the same-set v14
baseline (54 to 56 versus 53; the two alpha 0.20 candidates tie
at 53), and the best score gain, M10e2a35 at plus 0.0011 over
same-run v14, is below the registered plus 0.0015 threshold
anyway. Conclusion registered in advance and now triggered:
the midlum family plus warm-start recipe is dead at any
plausible dose inside the caps; it moves the dark negative
read, not the mid-luminance positive read. Any further work on
this failure mode needs a different mechanism (for example the
untested occupied-to-empty penalty lever (b), or a renderer or
feature change), under its own pre-registration. No candidate
is reported to the coordinator for an honest check.

## Baseline reproduction, same run

v14 on the selection sets in this run: expanded94 auto exact
11/94, per-point 78.4 percent, occupied 65.7 percent, empty
91.7 percent, macro per-point 74.8, macro occupied 60.0, LOSO
macro per-point 73.1 to 76.2, decline 100 percent,
confident-wrong 0 (all development-set); expanded94 manual
exact 11/94, per-point 81.4 percent, occupied 67.4 percent,
decline 100 percent, confident-wrong 0 (development-set). This
matches the known v14 expanded94 development-set cells.
Synthetic v14 auto_jitter: general per-point 88.0 percent,
occupied 82.0, exact 105/400; close-pair occupied 67.9, exact
20/240; shadow occupied 66.1; hard pooled occupied 63.8, exact
26/320; midlum family occupied 67.3, positive 54.9, negative
79.7, empty 95.2, exact 30/240 (all synthetic). Synthetic
confident-wrong pooled 53. Mean predicted borne-off on
synthetic true-borne-off-0 sides 0.813 (847 sides, 640 boards,
synthetic). Synthetic v14 on the midlum main-variant subset
alone: auto_jitter occupied 61.0 percent, positive 43.4,
exact 9/168; subvariant occupied 81.5, positive 80.6 (all
synthetic).

## Arm and dose implementation

One arm, 2002 realized rows (gen_mix rounding on the main mix
gives 1502 main rows instead of 1500, as in iter21; family
share realized 200/2002 = 9.99 percent). Hard chunk fixed at
the 200-row cap, filled entirely by the family: midlum family
200 rows (clean/mild 80, train/mild 80, broadcast/mild 40),
pooled hard17/hard18 0 rows, hue_close_lum 0 rows,
low_contrast_low_stacks 0 rows. Main 1502 rows, shadow 100,
tall 100, targeted 100, all as registered, fresh board seed0s.
Family themes 48, seed 211109, same training pool as iter21:
main variant 35 themes, white subvariant 13 themes; expected
main-variant family rows 145.8. Sampler guard passed: expected
share of rows with positive Y under 140 and dark negative
29.4 percent, above the 4 percent assert. Held-out midlum
selection set: 240 boards, main-variant themes 168 boards
seed0 2217900 plus subvariant themes 72 boards seed0 2218000,
theme seed 2220107 disjoint from training, pooled for the
guardrail. Despite zero pooled hard training rows, synthetic
hard pooled occupied rose slightly in every candidate (64.0 to
64.5 percent synthetic versus v14 63.8 percent synthetic) and
all synthetic hard exact bands passed; the registered risk
from emptying the pooled hard chunk did not materialize on
these synthetic sets.

## Candidates, scores, and guardrails

Score formula as pre-registered (expanded94 terms
development-set, rest synthetic). All candidates pass decline
100 percent and confident-wrong 0 on expanded94 auto and manual
(development-set), expanded94 manual exact at least 10/94
(development-set, all 11/94), expanded94 auto empty band
(development-set), and all synthetic no-regression and exact
bands except M10e1a35 synthetic general per-point band.
Failures: synthetic midlum positive above v14 (6 of 6 fail),
expanded94 auto exact at least 11/94 (development-set, 6 of 6
fail), synthetic confident-wrong pooled at most v14 (4 of 6
fail), expanded94 macro and occupied bands (development-set,
4 of 6 fail), synthetic midlum occupied above v14 (1 of 6
fails, M10e1a20 ties v14; the other 5 pass on the negative
side alone).

| Candidate | Score | Gain | Exp auto exact (dev) | Exp man exact (dev) | Syn CW | Syn midlum occ/pos | Failed guardrails |
|---|---:|---:|---:|---:|---:|---:|---|
| v14 | 0.6789 | 0 | 11/94 | 11/94 | 53 | 67.3/54.9 | baseline |
| M10e2a35 | 0.6800 | +0.0011 | 7/94 | 11/94 | 56 | 67.7/54.2 | exp exact (dev), syn CW, macro band (dev), exp occ band (dev), midlum pos |
| M10e2a20 | 0.6794 | +0.0005 | 9/94 | 11/94 | 53 | 67.4/54.3 | exp exact (dev), macro band (dev), exp occ band (dev), midlum pos |
| M10e2a10 | 0.6792 | +0.0002 | 9/94 | 11/94 | 54 | 67.5/54.9 | exp exact (dev), syn CW, midlum pos |
| M10e1a35 | 0.6791 | +0.0002 | 9/94 | 11/94 | 56 | 67.5/54.1 | exp exact (dev), syn CW, macro band (dev), exp occ band (dev), syn general pp band, midlum pos |
| M10e1a10 | 0.6790 | +0.0000 | 10/94 | 11/94 | 55 | 67.5/54.9 | exp exact (dev), syn CW, midlum pos |
| M10e1a20 | 0.6766 | -0.0024 | 9/94 | 11/94 | 53 | 67.3/54.3 | exp exact (dev), macro band (dev), exp occ band (dev), midlum occ, midlum pos |

Expanded94 columns are development-set; synthetic columns are
synthetic. Full per-candidate synthetic sets (general, close by
family, targeted by set, hard17, hard18, hard pooled, midlum,
midlum main, midlum subvariant, both variants), expanded94
macro and LOSO (development-set), guardrail pass/fail per
candidate, and model file hashes are in
metrics-train-iter22.json. Mean predicted borne-off on
synthetic true-borne-off-0 sides ranged 0.789 to 0.813 across
candidates versus v14 0.813 (synthetic, reported not
guardrailed); the stronger dose slightly reduced the DP
borne-off sink on these synthetic sets, most at alpha 0.35.

## Bar head verification

Bar head F2e2a275 array sha256
287be1e4b0c501f96bf4adbc2fb5dba2b0cbb83b00ed7a8d5de9b3307a99c52c
in every saved candidate, verified per array byte-equal at save
time in train_v22.py (assert per candidate), recorded in
metrics-train-iter22.json, and independently re-verified after
the run by direct array comparison of all 6 saved candidate
npz files against iter12-bar/model_bar_F2e2a275.npz: 6 of 6
byte-equal. No candidate passed, so no candidate model is
recommended; all 6 candidate npz files remain in this
directory for inspection, for example
model_v22_candidateM10e2a35.npz sha256
b82e5b70fcd7e582ee746a9210a5fb24f2bb6f37b42e0f6bcea15d0ce2b525f1.

## Reproduce

From ~/workspace/board-vision-sim-loop/iter22-train:

```
cd sim-prototype-v22 && python3 train_v22.py
cd .. && python3 eval_expanded94_v22.py --models "v14=v14,M10e1a10=model_v22_candidateM10e1a10.npz,M10e1a20=model_v22_candidateM10e1a20.npz,M10e1a35=model_v22_candidateM10e1a35.npz,M10e2a10=model_v22_candidateM10e2a10.npz,M10e2a20=model_v22_candidateM10e2a20.npz,M10e2a35=model_v22_candidateM10e2a35.npz" --out metrics-v22-expanded94.json
python3 select_v22.py
```

Train wall 794 seconds in the registered run. A reduced-count
smoke test was run first per the pre-registration; smoke
outputs were deleted and played no part in selection
(smoke-v22.log retained). Deviations from the pre-registration
text, all disclosed: realized rows 2002 not 2000 from gen_mix
rounding (family share 9.99 percent). No other deviation.
Selection decision: reject all, keep v14. Coordinator should
not spend a pristine honest check on any iter22 candidate, and
all221 was not scored by this worker.
