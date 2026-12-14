# Iteration 24 train results: lower beta and empty-protecting penalty follow-up

Pre-registration: PREREGISTRATION-iter24-train.md, written before
any iter24 training or scoring. Follow-up to iter23, whose nearest
miss was P1e1a10 (beta 1.0, epoch 1, alpha 0.10; expanded94 auto
exact 11/94 development-set, score gain +0.001502, failed only
synthetic confident-wrong pooled 43 versus 42 synthetic). Three
arms, each one change versus the iter23 P1 design: L2 beta 0.25
gamma 0, L5 beta 0.5 gamma 0, E1 beta 1.0 plus gamma 0.5
empty-protecting term gamma * (1 - p_empty) on truly empty point
strips (gradient -gamma * p_empty * (e_empty - p), tray strips
excluded, before the same per-strip weight normalization). No
combined low-beta plus gamma arm, by design, so effects stay
attributable. Epoch snapshots 1 and 2, alpha toward trained 0.05,
0.075, 0.10, 0.125 centered on the near-miss alpha 0.10, 24
candidates total. Candidate entering: v14 point head G36e1a10 plus
bar head F2e2a275 frozen byte-equal plus bar DP gamma 2.0 plus bar
margin tau 0.55, decline 0.6, temperature 1.12. Selection used
only fresh-seed held-out synthetic plus expanded94 macro and LOSO.
Expanded94 is a development set and every expanded94 number below
is flagged development-set. Synthetic numbers are labeled
synthetic and are not real-photo accuracy. No all221, pristine,
unseen, or honest-check set was scored, tuned on, or used; all221
remains a spent honest-check cell. Blue-gray sources 4UruOwdoyu8
and B7O7UitabM0 were not trained on or used. Mandatory human
review retained, decline flagging retained. No em dashes.

## Verdict first

Reject all 24 candidates, keep v14, spend no honest cell. No
candidate passed all guardrails: 0 of 24 passed. Every candidate
failed exactly the same two guardrails and passed all the rest:
expanded94 auto exact at least 11/94 (development-set) failed
24 of 24 (19 candidates at 10/94, 5 at 9/94, development-set),
and synthetic confident-wrong pooled at most same-run v14 failed
24 of 24 (63 to 65 versus v14 61, synthetic). The mechanism
passed 24 of 24: synthetic pooled auto_jitter occupied-to-empty
rate 3.220 to 3.290 percent (synthetic) versus v14 3.322 percent
(synthetic, 616/18542), and synthetic pooled occupied accuracy
rose in every candidate (69.944 to 70.106 percent synthetic
versus v14 69.879 percent synthetic). The synthetic pooled empty
floor passed 24 of 24, but synthetic pooled empty accuracy still
fell in every candidate (93.110 to 93.260 percent synthetic
versus v14 93.321 percent synthetic), inside the 0.005 band.
Best score was L5e2a100 at +0.002105 gain, above the +0.0015
threshold, but at expanded94 auto exact 10/94 (development-set)
and synthetic confident-wrong 64 versus 61 (synthetic), so it is
rejected on exact loss and confident-wrong per the
pre-registration. There is no guardrail-passing candidate at any
gain, so the best guardrail-passing gain does not exist this
iteration. The registered kill criterion IS triggered: no
candidate passed all guardrails with gain at least 0.0015, and
the expanded94 development-set exact floor failed for 24 of 24
candidates, above the 20 of 24 kill line. Under the
pre-registration, the occupied-to-empty penalty family inside
this warm-start recipe is dead and should not be retried without
a different mechanism. Nothing here is flagged for an honest
check, and the coordinator should not spend a pristine honest
check on any iter24 candidate.

## What the three arms showed

Lower beta did not rescue exact or confident-wrong. Even the
gentlest candidate, L2e1a050 (beta 0.25, epoch 1, alpha 0.05),
lost an expanded94 auto exact board (10/94, development-set) and
raised synthetic confident-wrong to 63 versus 61 (synthetic),
while gaining only +0.000554 score. The empty-protecting term
did not protect: at matched epoch and alpha, E1 synthetic pooled
empty accuracy was the same as or slightly below the L2 and L5
arms (for example epoch 2 alpha 0.125: E1 93.110 percent
synthetic, L5 93.126 percent synthetic, L2 93.160 percent
synthetic), and E1 synthetic confident-wrong matched the other
arms at every matched setting. At matched epoch and alpha the
three arms are nearly identical in score, exact
(development-set), and synthetic confident-wrong; beta and gamma
move the result far less than epoch and alpha do. Two readings
are consistent with that, and this design cannot separate them
because, as in iter21 to iter23, there is no beta 0 control arm:
either the penalty at any tested dose costs exact boards and
confident-wrong, or warm-start retraining on fresh-seed data in
this recipe costs them regardless of the penalty and the penalty
dose is nearly irrelevant at these alphas. Attribution beyond
that is not claimed. Either way, under the registered guardrails
no candidate is adoptable, and the kill criterion as registered
is met. Note also that iter23 kept expanded94 auto exact 11/94
(development-set) in 5 of 12 candidates under the same recipe
with different training and selection seeds, so one exact board
(development-set) and a synthetic confident-wrong difference of
2 are within the seed-to-seed wobble this recipe shows; that
wobble is itself part of why the guardrail discipline rejects
these candidates rather than adopting on score.

## Baseline reproduction, same run

v14 on the selection sets in this run: expanded94 auto exact
11/94, per-point 78.4 percent, occupied 65.7 percent, empty 91.7
percent, macro per-point 74.8, macro occupied 60.0, LOSO macro
per-point 73.1 to 76.2, corrections 5.28, occupied-to-empty
151/1152, empty-to-occupied 92/1104, decline 100 percent,
confident-wrong 0, bar nonzero 10/19, bar FP 0 (all
development-set); expanded94 manual exact 11/94, per-point 81.4
percent, occupied 67.4 percent, empty 96.0 percent, decline 100
percent, confident-wrong 0 (development-set). This matches the
known v14 expanded94 development-set cells. Synthetic v14
auto_jitter: general per-point 88.3 percent, occupied 81.9,
empty 94.9, exact 105/400; close-pair occupied 65.5, exact
20/240; shadow occupied 66.5; hard pooled occupied 62.7, exact
25/320; midlum occupied 66.5, positive 56.4, negative 77.1,
exact 26/240 (all synthetic). Synthetic pooled auto_jitter
occupied-to-empty 616/18542 = 3.322 percent, pooled occupied
69.879 percent, pooled empty 93.321 percent (synthetic).
Synthetic confident-wrong pooled 61 (synthetic). Mean predicted
borne-off on synthetic true-borne-off-0 sides 0.840 (825 sides,
640 boards, synthetic).

## Arm implementation

All three arms trained on identical rendered data: 2002 realized
rows (gen_mix rounding on the main mix gives 1502 main rows
instead of 1500, as in iter21 to iter23 and as registered as
possible), chunks main 1502, pooled hard17/hard18 120,
hue_close_lum 40, low_contrast_low_stacks 40, shadow 100, tall
100, targeted 100, midlum family 0 rows. Same order seed 24190,
same initialization, arm the only difference. Teacher replay: 313
teacher-exact rows and 250 near-exact rows of 2002 (synthetic
training rows). Training diagnostics, synthetic: mean p_empty on
truly occupied point strips fell from epoch 1 to epoch 2 in every
arm and was lower at higher beta (L2 0.0354 then 0.0340; L5
0.0347 then 0.0332; E1 0.0342 then 0.0325), and mean p_empty on
truly empty point strips was highest in E1 at epoch 2 (0.7861
versus L2 0.7846 and L5 0.7819, synthetic training diagnostic),
so both terms pushed in their intended directions during
training even though selection metrics did not reward E1. Both
penalty gradients were verified against finite differences before
the run (max error under 2e-9 on a random test batch). Train wall
2004 seconds in the registered run, expanded94 evaluation
(development-set) 217 seconds, within the registered CPU budget.

## Candidates, scores, and guardrails

Score formula as pre-registered (expanded94 terms
development-set, rest synthetic). All 24 candidates pass decline
100 percent and confident-wrong 0 on expanded94 auto and manual
(development-set), expanded94 manual exact at least 10/94
(development-set, all 11/94), expanded94 macro, occupied, and
empty bands (development-set), all synthetic no-regression and
exact bands, the synthetic mechanism guardrail (pooled
occupied-to-empty rate strictly below v14, synthetic, 24 of 24),
the synthetic pooled empty floor within 0.005 (24 of 24), and the
synthetic pooled occupied anti-collapse band (24 of 24).
Failures: expanded94 auto exact at least 11/94 (development-set,
24 of 24 fail) and synthetic confident-wrong pooled at most v14
(24 of 24 fail, 63 to 65 versus 61 synthetic). Zero candidates
pass every guardrail, so none is adoptable at any gain; 10
candidates cleared the +0.0015 gain threshold on score alone and
all 10 are rejected on the two failed guardrails.

| Candidate | Score | Gain | Exp auto exact (dev) | Exp man exact (dev) | Syn CW | Syn pooled occ-to-empty | Syn pooled empty | Failed guardrails |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| v14 | 0.6739 | +0.0000 | 11/94 | 11/94 | 61 | 3.322% | 93.321% | baseline |
| L5e2a100 | 0.6760 | +0.0021 | 10/94 | 11/94 | 64 | 3.231% | 93.149% | exp exact (dev), syn CW |
| L2e2a125 | 0.6760 | +0.0021 | 9/94 | 11/94 | 65 | 3.220% | 93.160% | exp exact (dev), syn CW |
| L5e2a125 | 0.6759 | +0.0020 | 9/94 | 11/94 | 65 | 3.220% | 93.126% | exp exact (dev), syn CW |
| E1e2a125 | 0.6759 | +0.0020 | 9/94 | 11/94 | 65 | 3.220% | 93.110% | exp exact (dev), syn CW |
| L2e2a100 | 0.6759 | +0.0020 | 9/94 | 11/94 | 64 | 3.236% | 93.188% | exp exact (dev), syn CW |
| E1e2a100 | 0.6757 | +0.0018 | 9/94 | 11/94 | 64 | 3.231% | 93.143% | exp exact (dev), syn CW |
| L2e1a125 | 0.6756 | +0.0017 | 10/94 | 11/94 | 64 | 3.241% | 93.182% | exp exact (dev), syn CW |
| L5e1a125 | 0.6756 | +0.0017 | 10/94 | 11/94 | 64 | 3.225% | 93.154% | exp exact (dev), syn CW |
| L5e2a075 | 0.6755 | +0.0016 | 10/94 | 11/94 | 64 | 3.252% | 93.204% | exp exact (dev), syn CW |
| L2e2a075 | 0.6754 | +0.0015 | 10/94 | 11/94 | 64 | 3.268% | 93.221% | exp exact (dev), syn CW |
| E1e2a075 | 0.6753 | +0.0015 | 10/94 | 11/94 | 64 | 3.252% | 93.193% | exp exact (dev), syn CW |
| E1e1a125 | 0.6753 | +0.0014 | 10/94 | 11/94 | 64 | 3.225% | 93.143% | exp exact (dev), syn CW |
| L5e1a100 | 0.6749 | +0.0010 | 10/94 | 11/94 | 64 | 3.257% | 93.182% | exp exact (dev), syn CW |
| L2e1a100 | 0.6749 | +0.0010 | 10/94 | 11/94 | 64 | 3.257% | 93.204% | exp exact (dev), syn CW |
| E1e1a100 | 0.6748 | +0.0009 | 10/94 | 11/94 | 64 | 3.252% | 93.171% | exp exact (dev), syn CW |
| L5e1a075 | 0.6746 | +0.0007 | 10/94 | 11/94 | 63 | 3.268% | 93.216% | exp exact (dev), syn CW |
| L2e1a075 | 0.6745 | +0.0006 | 10/94 | 11/94 | 63 | 3.268% | 93.227% | exp exact (dev), syn CW |
| L2e2a050 | 0.6745 | +0.0006 | 10/94 | 11/94 | 63 | 3.290% | 93.243% | exp exact (dev), syn CW |
| L5e2a050 | 0.6745 | +0.0006 | 10/94 | 11/94 | 63 | 3.284% | 93.243% | exp exact (dev), syn CW |
| E1e1a075 | 0.6745 | +0.0006 | 10/94 | 11/94 | 63 | 3.263% | 93.210% | exp exact (dev), syn CW |
| E1e2a050 | 0.6745 | +0.0006 | 10/94 | 11/94 | 63 | 3.284% | 93.232% | exp exact (dev), syn CW |
| L5e1a050 | 0.6745 | +0.0006 | 10/94 | 11/94 | 63 | 3.279% | 93.249% | exp exact (dev), syn CW |
| E1e1a050 | 0.6745 | +0.0006 | 10/94 | 11/94 | 63 | 3.279% | 93.255% | exp exact (dev), syn CW |
| L2e1a050 | 0.6745 | +0.0006 | 10/94 | 11/94 | 63 | 3.284% | 93.260% | exp exact (dev), syn CW |

Expanded94 columns are development-set; synthetic columns are
synthetic. Expanded94 auto occupied-to-empty counts
(development-set) fell from v14 151/1152 to 150/1152 in the top
candidates, while expanded94 auto empty-to-occupied
(development-set) stayed at 92/1104, so the exact board loss
(development-set) is not a simple empty-to-occupied trade on
that set. Mean predicted borne-off on synthetic
true-borne-off-0 sides ranged 0.818 to 0.829 across candidates
versus v14 0.840 (synthetic, reported not guardrailed). Full
per-candidate synthetic sets (general, close by family, targeted
by set, hard17, hard18, hard pooled, midlum, midlum main, midlum
subvariant, both variants), expanded94 macro and LOSO
(development-set), guardrail pass/fail per candidate, pooled
synthetic occupied/empty rates, and model file hashes are in
metrics-train-iter24.json. Per-frame expanded94 predictions
(development-set) are in per-frame-*-expanded94.jsonl for v14
and all 24 candidates, auto and manual.

## Bar head verification

Bar head F2e2a275 array sha256
287be1e4b0c501f96bf4adbc2fb5dba2b0cbb83b00ed7a8d5de9b3307a99c52c
in every saved candidate, verified per array byte-equal at save
time in train_v24.py (assert per candidate), recorded in
metrics-train-iter24.json, and independently re-verified after
the run by direct array comparison of all 24 saved candidate npz
files against iter12-bar/model_bar_F2e2a275.npz: 24 of 24
byte-equal. No candidate passed, so no candidate model is
recommended; all 24 candidate npz files remain in this directory
for inspection, for example best-score model_v24_candidateL5e2a100.npz
sha256 5da4b2a27b53a2adf124d890bb642bc5fb656718496879aa7a3f9f0bd96f3c18.

## Reproduce

From ~/workspace/board-vision-sim-loop/iter24-train:

```
cd sim-prototype-v24 && python3 train_v24.py
cd .. && python3 eval_expanded94_v24.py --models "v14=v14,L2e1a050=model_v24_candidateL2e1a050.npz,L2e1a075=model_v24_candidateL2e1a075.npz,L2e1a100=model_v24_candidateL2e1a100.npz,L2e1a125=model_v24_candidateL2e1a125.npz,L2e2a050=model_v24_candidateL2e2a050.npz,L2e2a075=model_v24_candidateL2e2a075.npz,L2e2a100=model_v24_candidateL2e2a100.npz,L2e2a125=model_v24_candidateL2e2a125.npz,L5e1a050=model_v24_candidateL5e1a050.npz,L5e1a075=model_v24_candidateL5e1a075.npz,L5e1a100=model_v24_candidateL5e1a100.npz,L5e1a125=model_v24_candidateL5e1a125.npz,L5e2a050=model_v24_candidateL5e2a050.npz,L5e2a075=model_v24_candidateL5e2a075.npz,L5e2a100=model_v24_candidateL5e2a100.npz,L5e2a125=model_v24_candidateL5e2a125.npz,E1e1a050=model_v24_candidateE1e1a050.npz,E1e1a075=model_v24_candidateE1e1a075.npz,E1e1a100=model_v24_candidateE1e1a100.npz,E1e1a125=model_v24_candidateE1e1a125.npz,E1e2a050=model_v24_candidateE1e2a050.npz,E1e2a075=model_v24_candidateE1e2a075.npz,E1e2a100=model_v24_candidateE1e2a100.npz,E1e2a125=model_v24_candidateE1e2a125.npz" --out metrics-v24-expanded94.json
python3 select_v24.py
```

A reduced-count smoke test was run first per the
pre-registration; smoke outputs were deleted and played no part
in selection (smoke-v24.log retained). Deviations from the
pre-registration text: none, apart from realized rows 2002 not
2000 from gen_mix rounding, as registered as possible.
Selection decision: reject all, keep v14, kill criterion
triggered as registered. Coordinator should not spend a pristine
honest check on any iter24 candidate under this
pre-registration, and all221 was not scored by this worker.
Honest cells spent: none.
