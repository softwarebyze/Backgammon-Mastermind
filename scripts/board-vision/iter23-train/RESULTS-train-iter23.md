# Iteration 23 train results: occupied-to-empty penalty test

Pre-registration: PREREGISTRATION-iter23-train.md, written before
any iter23 training or scoring. Exactly one lever was tested: an
occupied-to-empty penalty beta * p_empty on truly occupied point
strips (gradient beta * p_empty * (e_empty - p), tray strips
excluded, added before the same per-strip weight normalization as
all other loss terms), warm-starting from v14. Arms P1 (beta 1.0)
and P3 (beta 3.0), epoch snapshots 1 and 2, alpha toward trained
0.05, 0.10, 0.20, 12 candidates total. Training composition was
the pre-midlum iter21 base with zero midlum family rows; the
midlum dose lever was not retried. Candidate entering: v14 point
head G36e1a10 plus bar head F2e2a275 frozen byte-equal plus bar DP
gamma 2.0 plus bar margin tau 0.55, decline 0.6, temperature
1.12. Selection used only fresh-seed held-out synthetic plus
expanded94 macro and LOSO. Expanded94 is a development set and
every expanded94 number below is flagged development-set.
Synthetic numbers are labeled synthetic and are not real-photo
accuracy. No all221, pristine, unseen, or honest-check set was
scored, tuned on, or used. Blue-gray sources 4UruOwdoyu8 and
B7O7UitabM0 were not trained on or used. Mandatory human review
retained, decline flagging retained. No em dashes.

## Verdict first

Reject all 12 candidates, keep v14, spend no honest cell. No
candidate both passed every guardrail and cleared the registered
score gain threshold of plus 0.0015. Three candidates passed
every guardrail (P3e2a05, P1e1a05, P3e1a05, all alpha 0.05) but
their score gains were only plus 0.0009, plus 0.0007, and plus
0.0007, below the threshold. The mechanism itself worked as
designed on fresh synthetic seeds: synthetic pooled auto_jitter
occupied-to-empty rate fell below same-run v14 in 12 of 12
candidates (2.989 to 3.215 percent synthetic versus v14 3.296
percent synthetic, 613/18600), with a clean dose response in both
beta and alpha, and synthetic pooled occupied accuracy rose in
every candidate. The cost was the registered mirror failure:
synthetic pooled empty accuracy fell in every candidate (92.690
to 93.266 percent synthetic versus v14 93.333 percent synthetic),
the two P3 alpha 0.20 candidates broke the synthetic pooled empty
band, expanded94 auto exact fell to 10/94 in 7 of 12 candidates
(development-set, floor 11/94), and 4 of 12 raised synthetic
confident-wrong pooled above baseline (43 versus 42 synthetic).
The highest score gains, P3e2a20 and P1e2a20 at plus 0.0031, both
lost an expanded94 auto exact board (10/94, development-set) and
are rejected on exact loss per the pre-registration. Closest near
miss, diagnostic only and not adoptable: P1e1a10 kept expanded94
auto exact 11/94 (development-set), gained plus 0.001502 score,
and failed exactly one guardrail, synthetic confident-wrong
pooled 43 versus v14 42 (synthetic). The registered kill
criterion was not triggered: mechanism failure 0 of 12 and
expanded94 development-set exact failure 7 of 12, below the 10 of
12 kill line, so this result does not declare the penalty dead;
it shows the penalty moves its target error and score at alpha
0.10 to 0.20 but pays for it in exact boards, empty accuracy, and
confident-wrong at the doses tested. Any follow-up needs its own
pre-registration; nothing here is flagged for an honest check,
and the coordinator should not spend a pristine honest check on
any iter23 candidate under this pre-registration.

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
auto_jitter: general per-point 87.5 percent, occupied 81.0,
empty 94.2, exact 95/400; close-pair occupied 63.8, exact
14/240; shadow occupied 65.6, exact 14/160; hard pooled occupied
64.1, exact 23/320; midlum occupied 67.0, positive 54.2,
negative 80.2, exact 20/240 (all synthetic). Synthetic pooled
auto_jitter occupied-to-empty 613/18600 = 3.296 percent, pooled
occupied 69.683 percent, pooled empty 93.333 percent (synthetic).
Synthetic confident-wrong pooled 42 (synthetic). Mean predicted
borne-off on synthetic true-borne-off-0 sides 0.798 (841 sides,
640 boards, synthetic).

## Arm implementation

Both arms trained on identical rendered data: 2002 realized rows
(gen_mix rounding on the main mix gives 1502 main rows instead of
1500, as in iter21 and iter22), chunks main 1502, pooled
hard17/hard18 120, hue_close_lum 40, low_contrast_low_stacks 40,
shadow 100, tall 100, targeted 100, midlum family 0 rows. Same
order seed 23190, same initialization, beta the only difference
between arms. Teacher replay: 266 teacher-exact rows and 256
near-exact rows of 2002 (synthetic training rows). Training
diagnostic, synthetic: mean p_empty on truly occupied point
strips fell from epoch 1 to epoch 2 in both arms and was lower at
higher beta (P1 0.0347 then 0.0328; P3 0.0306 then 0.0282), as
the penalty intends. Penalty gradient was verified against
finite differences of beta * p_empty before the run (max error
under 1e-5 on a random test batch). Train wall 1274 seconds in
the registered run.

## Candidates, scores, and guardrails

Score formula as pre-registered (expanded94 terms
development-set, rest synthetic). All 12 candidates pass decline
100 percent and confident-wrong 0 on expanded94 auto and manual
(development-set), expanded94 manual exact at least 10/94
(development-set, all 11/94), expanded94 auto occupied and empty
bands (development-set), all synthetic no-regression and exact
bands, the synthetic mechanism guardrail (pooled occupied-to-empty
rate strictly below v14, synthetic), and the synthetic pooled
occupied anti-collapse band. Failures: expanded94 auto exact at
least 11/94 (development-set, 7 of 12 fail, all 10/94), synthetic
confident-wrong pooled at most v14 (4 of 12 fail, 43 versus 42),
synthetic pooled empty within 0.005 (2 of 12 fail, both P3 alpha
0.20), expanded94 macro band (development-set, 1 of 12 fails,
P3e2a10). Three candidates pass every guardrail but gain less
than plus 0.0015 score, so none is adoptable.

| Candidate | Score | Gain | Exp auto exact (dev) | Exp man exact (dev) | Syn CW | Syn pooled occ-to-empty | Syn pooled empty | Failed guardrails |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| v14 | 0.6721 | 0 | 11/94 | 11/94 | 42 | 3.296% | 93.333% | baseline |
| P3e2a20 | 0.6751 | +0.0031 | 10/94 | 11/94 | 41 | 3.005% | 92.752% | exp exact (dev), syn pooled empty |
| P1e2a20 | 0.6751 | +0.0031 | 10/94 | 11/94 | 43 | 3.108% | 92.987% | exp exact (dev), syn CW |
| P1e1a20 | 0.6746 | +0.0026 | 10/94 | 11/94 | 42 | 3.075% | 92.908% | exp exact (dev) |
| P3e1a20 | 0.6737 | +0.0016 | 10/94 | 11/94 | 41 | 2.989% | 92.690% | exp exact (dev), syn pooled empty |
| P1e1a10 | 0.6736 | +0.0015 | 11/94 | 11/94 | 43 | 3.183% | 93.132% | syn CW |
| P3e2a05 | 0.6729 | +0.0009 | 11/94 | 11/94 | 42 | 3.188% | 93.221% | none, gain below +0.0015 |
| P1e2a05 | 0.6729 | +0.0009 | 11/94 | 11/94 | 43 | 3.215% | 93.266% | syn CW |
| P1e2a10 | 0.6729 | +0.0008 | 10/94 | 11/94 | 43 | 3.188% | 93.171% | exp exact (dev), syn CW |
| P1e1a05 | 0.6728 | +0.0007 | 11/94 | 11/94 | 42 | 3.215% | 93.261% | none, gain below +0.0015 |
| P3e1a05 | 0.6727 | +0.0007 | 11/94 | 11/94 | 42 | 3.183% | 93.194% | none, gain below +0.0015 |
| P3e1a10 | 0.6726 | +0.0005 | 10/94 | 11/94 | 42 | 3.124% | 92.992% | exp exact (dev) |
| P3e2a10 | 0.6720 | -0.0000 | 10/94 | 11/94 | 42 | 3.145% | 93.054% | exp exact (dev), macro band (dev) |

Expanded94 columns are development-set; synthetic columns are
synthetic. P1e1a10 gain is plus 0.001502 unrounded, just above
the plus 0.0015 threshold, but it fails the synthetic
confident-wrong guardrail and is rejected. Expanded94 auto
occupied-to-empty counts (development-set) fell from v14 151/1152
to 143 to 151/1152 across candidates, lowest at alpha 0.20, while
expanded94 auto empty-to-occupied (development-set) rose from
92/1104 to 92 to 96/1104, the same trade seen on synthetic sets.
Mean predicted borne-off on synthetic true-borne-off-0 sides
ranged 0.748 to 0.797 across candidates versus v14 0.798
(synthetic, reported not guardrailed); higher penalty dose
reduced the DP borne-off sink on these synthetic sets. Full
per-candidate synthetic sets (general, close by family, targeted
by set, hard17, hard18, hard pooled, midlum, midlum main, midlum
subvariant, both variants), expanded94 macro and LOSO
(development-set), guardrail pass/fail per candidate, pooled
synthetic occupied/empty rates, and model file hashes are in
metrics-train-iter23.json. Per-frame expanded94 predictions
(development-set) are in per-frame-*-expanded94.jsonl for v14 and
all 12 candidates, auto and manual.

## Bar head verification

Bar head F2e2a275 array sha256
287be1e4b0c501f96bf4adbc2fb5dba2b0cbb83b00ed7a8d5de9b3307a99c52c
in every saved candidate, verified per array byte-equal at save
time in train_v23.py (assert per candidate), recorded in
metrics-train-iter23.json, and independently re-verified after
the run by direct array comparison of all 12 saved candidate npz
files against iter12-bar/model_bar_F2e2a275.npz: 12 of 12
byte-equal. No candidate passed, so no candidate model is
recommended; all 12 candidate npz files remain in this directory
for inspection, for example model_v23_candidateP3e2a20.npz sha256
280b5a6ad074cdb05d202132898c5ba29d890dbdf76ae1e0657e616b2f91476a
and near-miss model_v23_candidateP1e1a10.npz sha256
9e3a0bd420091ecd068199d52c64867530834f998c36a6dd685a0344476544ee.

## Reproduce

From ~/workspace/board-vision-sim-loop/iter23-train:

```
cd sim-prototype-v23 && python3 train_v23.py
cd .. && python3 eval_expanded94_v23.py --models "v14=v14,P1e1a05=model_v23_candidateP1e1a05.npz,P1e1a10=model_v23_candidateP1e1a10.npz,P1e1a20=model_v23_candidateP1e1a20.npz,P1e2a05=model_v23_candidateP1e2a05.npz,P1e2a10=model_v23_candidateP1e2a10.npz,P1e2a20=model_v23_candidateP1e2a20.npz,P3e1a05=model_v23_candidateP3e1a05.npz,P3e1a10=model_v23_candidateP3e1a10.npz,P3e1a20=model_v23_candidateP3e1a20.npz,P3e2a05=model_v23_candidateP3e2a05.npz,P3e2a10=model_v23_candidateP3e2a10.npz,P3e2a20=model_v23_candidateP3e2a20.npz" --out metrics-v23-expanded94.json
python3 select_v23.py
```

A reduced-count smoke test was run first per the
pre-registration; smoke outputs were deleted and played no part
in selection (smoke-v23.log retained). Deviations from the
pre-registration text, all disclosed: realized rows 2002 not
2000 from gen_mix rounding, as registered as possible. One
post-run bug fix in select_v23.py only: a stale train_info key
name (family_train_theme_meta) left from the iter22 copy raised
KeyError after training and expanded94 evaluation were complete;
the key list was corrected to the iter23 info keys (penalty,
hard_chunk_theme_counts) and selection rerun. No metric, guardrail,
candidate, or design choice changed. Selection decision: reject
all, keep v14. Coordinator should not spend a pristine honest
check on any iter23 candidate under this pre-registration, and
all221 was not scored by this worker. Honest cells spent: none.
