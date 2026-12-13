# Board vision v19 training results (iteration 19 train, ensemble plus continued C2)

Probability ensemble anchored on v14 plus continued training of
iter18 C2 with hard themes capped at 16 percent. Bar head
F2e2a275 frozen byte-equal in every member and saved candidate
(verified below), single bar head in every ensemble, bar DP gamma
2.0 and bar margin tau 0.55 decline gate at evaluation. Mandatory
human review retained, decline threshold 0.6, temperature 1.12
after averaging. Downloaded frames are local evaluation data
only, never committed. No real labels used in training. No push,
no merge, no checkpoint, label, or manifest edits by this
worker. Work only in iter19-train. Synthetic numbers are not
real-photo accuracy. No em dashes.

## Verdict first

Adopt in principle E10, the geometric (weighted log-probability)
ensemble 0.60 v14 plus 0.40 D4, subject to coordinator
honest-check on all221 before any adoption. E10 passes every
pre-registered guardrail and its score gain is plus 0.0117,
well above the plus 0.0015 bar. Expanded94 auto exact 11/94
(development-set), manual exact 12/94 (development-set), decline
100 percent and confident-wrong 0 auto and manual
(development-set). E6 (0.60 v14 plus 0.20 X plus 0.20 D4,
arithmetic) also passes every guardrail with gain plus 0.0061
but ranks below E10 and needs three models, so E10 is the
recommendation. All other candidates are rejected, including
standalone D2, D4, D_EMA, which remain far behind v14 on exact
(development-set) despite better hard synthetic slices. Honest,
pristine, unseen, and all221 cells were not spent by this
worker. Target bar remains far from met; this is a candidate
improvement, not a ready-to-test claim.

Why E10 wins where arithmetic ensembles mostly fail: arithmetic
averaging with D4 improves pooled expanded94 per-point
(development-set) but drops macro occupied below the guardrail
band (development-set) for E3, E4, E7, E8, E1, E9, E2, E5.
Geometric averaging sharpens agreement between v14 and D4 and
keeps macro occupied at 60.4 percent versus v14 60.0 percent
(development-set) while lifting pooled metrics and synthetic
slices. Exact stays flat at 11/94 (development-set); the gain is
per-point, corrections, macro, and synthetic, not exact boards.

## Pre-registration summary

PREREGISTRATION-v19.md was written before any candidate
evaluation in this iteration. It fixed both levers, all 13
candidates and weights, continued-training recipe, selection
sets and seeds, guardrails, and score formula. Guardrails:
expanded94 auto exact at least 11/94 (development-set), manual
at least 10/94 (development-set), decline 100 percent and
confident-wrong 0 on expanded94 (development-set), synthetic
confident-wrong pooled at most same-set v14 plus 2, bar frozen
byte-equal, synthetic no-regression and exact bands, expanded94
macro and occupied bands (development-set), score gain at least
plus 0.0015. Selection was held-out synthetic fresh seeds plus
expanded94 macro and leave-one-source-out (LOSO) only.
Expanded94 is a development-set and every expanded94 number
below is a development-set number. A smoke test on reduced board
counts ran before the registered run (smoke logs kept, smoke
outputs deleted, no design change, smoke numbers not used).

## Continued training (lever 2)

Warm start from iter18 C2 point weights (294,817 point
parameters), fresh Adam (optimizer state was not saved in
iter18), fresh synthetic boards only, no teacher replay, iter18
main mix and position sampler (40 percent original, 60 percent
height-balanced), hard17 plus hard18 themes 32 of 200 themes =
16 percent, within the 15 to 18 percent cap. Chunk A: 1,500
boards, 2,500 rows, lr 0.0009 then 0.00065, loss 0.8700 then
0.8023, mean geometric-mean G 0.4633 then 0.4934, snapshot D2.
Chunk B: 1,500 fresh boards, 2,500 rows, lr 0.0005 then 0.00035,
loss 0.8285 then 0.7827, G 0.4826 then 0.5046, snapshots D4 and
D_EMA (EMA decay 0.995 per step from C2 start). Total 3,000
unique fresh boards, 10,000 row-passes on top of C2. Renders
98s and 82s, epochs 222s, 186s, 201s, 183s, train wall 974s.
Snapshots were saved and bar-verified immediately when reached.
CPU only, workers 2, BLAS threads capped at 2. Standalone D4
improved over C2 directionally (score minus 0.0338 versus C2
minus 0.0321 on iter18 sets, not directly comparable) and D_EMA
is the best standalone large model here (minus 0.0272), but all
standalone large models still fail exact by a wide margin
(development-set). Their value is as ensemble members.

## Synthetic metrics, v14 versus candidates

Held-out synthetic, fresh seeds, auto_jitter variant. Synthetic
is not real-photo accuracy. Confident-wrong pooled counts both
variants over general, close, targeted, hard17, hard18; same-set
v14 is 46, relative cap 48.

| Model | General pp/occ/exact | Close pp/occ/exact | Targeted pp/occ/exact | Shadow pp/occ/exact | Hard17 pp/occ/exact | Hard18 pp/occ/exact | Hard pooled occ/exact | Conf-wrong pooled |
|---|---|---|---|---|---|---|---|---:|
| v14 | 87.6/81.7/98 of 400 | 80.0/67.3/18 of 240 | 78.2/68.0/32 of 320 | 76.0/65.6/5 of 160 | 74.7/56.6/6 of 160 | 80.0/69.5/12 of 160 | 63.1/18 of 320 | 46 |
| E10 geo 0.6 v14 + 0.4 D4 | 87.6/81.8/100 of 400 | 80.2/68.0/21 of 240 | 80.2/70.5/36 of 320 | 79.1/68.8/10 of 160 | 76.0/58.7/8 of 160 | 81.5/71.0/20 of 160 | 64.9/28 of 320 | 29 |
| E6 0.6 v14 + 0.2 X + 0.2 D4 | 88.0/82.3/107 of 400 | 80.0/67.4/19 of 240 | 79.4/69.5/36 of 320 | 77.8/67.4/8 of 160 | 75.6/58.0/6 of 160 | 80.6/70.1/16 of 160 | 64.1/22 of 320 | 31 |
| E4 0.55 v14 + 0.45 D4 | 87.8/82.0/100 of 400 | 80.2/67.9/22 of 240 | 80.2/70.3/37 of 320 | 79.1/68.5/10 of 160 | 76.1/58.8/8 of 160 | 81.6/71.3/20 of 160 | 65.1/28 of 320 | 16 |
| D4 standalone | 84.3/77.8/50 of 400 | 76.4/62.6/5 of 240 | 79.4/70.2/27 of 320 | 78.8/68.9/8 of 160 | 75.9/60.8/5 of 160 | 80.5/71.2/11 of 160 | 66.0/16 of 320 | 6 |
| D_EMA standalone | 83.6/78.3/48 of 400 | 75.7/63.1/6 of 240 | 78.5/70.3/26 of 320 | 78.0/69.4/8 of 160 | 75.0/60.9/6 of 160 | 79.5/71.6/11 of 160 | 66.3/17 of 320 | 4 |

E10 synthetic gains are broad: targeted per-point 80.2 versus
78.2, shadow occupied 68.8 versus 65.6, hard pooled occupied
64.9 versus 63.1 and exact 28/320 versus 18/320, close exact
21/240 versus 18/240, general exact 100/400 versus 98/400, and
confident-wrong pooled 29 versus 46. No synthetic slice in the
table regresses for E10. Full per-candidate synthetic numbers
for all 13 candidates are in metrics-v19.json.

## Expanded94 metrics (development-set)

Every number in this section is a development-set number.

| Model | Auto exact (dev) | Auto pp/occ/empty (dev) | Auto macro pp/occ (dev) | Auto LOSO pp/occ (dev) | Auto corr (dev) | Manual exact (dev) | Manual pp/occ (dev) | Decline/conf-wrong (dev) |
|---|---|---|---|---|---|---|---|---|
| v14 | 11/94 | 78.4/65.7/91.7 | 74.8/60.0 | 73.1-76.2 / 57.2-62.4 | 5.28 | 11/94 | 81.4/67.4 | 100% / 0 |
| E10 | 11/94 | 79.6/66.3/93.4 | 75.8/60.4 | 74.2-77.5 / 57.9-62.8 | 5.00 | 12/94 | 82.4/69.8 | 100% / 0 |
| E6 | 11/94 | 78.7/65.6/92.4 | 75.1/60.1 | 73.5-76.8 / 57.3-62.5 | 5.20 | 11/94 | 82.1/68.6 | 100% / 0 |
| E4 | 11/94 | 79.5/65.5/94.1 | 75.6/59.2 | 74.0-77.2 / 56.6-61.3 | 5.02 | 10/94 | 82.0/69.0 | 100% / 0 |
| D4 | 8/94 | 75.4/57.8/93.7 | 69.7/49.4 | 67.8-71.5 / 46.3-52.6 | 6.02 | 7/94 | 78.8/63.4 | 100% / 0 |
| D_EMA | 8/94 | 75.9/59.5/93.0 | 70.1/51.2 | 68.3-72.3 / 48.2-54.5 | 5.89 | 9/94 | 79.8/66.2 | 100% / 0 |

Bar nonzero auto (development-set): v14 10/19, E10 10/19, false
positives 0 for both (development-set), as expected with the
single frozen bar head. Sign flips auto (development-set): v14
65, E10 57. Positive and negative occupied auto
(development-set): v14 71.1/60.0, E10 70.8/61.6. E10 corrections
5.00 versus v14 5.28 (development-set).

## Guardrail pass/fail and scores

Score formula as pre-registered (expanded terms
development-set). v14 score 0.6753. Ranking: E10 0.6870 (gain
plus 0.0117, all guardrails pass, adoptable in principle), E4
0.6838 (plus 0.0085, fails macro band and expanded occupied
band, development-set), E7 0.6836 (plus 0.0083, same two
failures, development-set), E3 0.6817 (plus 0.0064, same two
failures, development-set), E5 0.6815 (plus 0.0062, fails exact
auto and manual, general empty band, macro and occupied bands,
development-set where applicable), E6 0.6814 (plus 0.0061, all
guardrails pass, adoptable in principle), E8 0.6812 (plus
0.0059, fails macro band, development-set), E1 0.6806 (plus
0.0053, fails manual exact, macro and occupied bands,
development-set), E9 0.6791 (plus 0.0038, fails macro and
occupied bands, development-set), E2 0.6778 (plus 0.0025, fails
exact auto and manual plus synthetic and macro bands,
development-set where applicable), D_EMA 0.6481 (minus 0.0272,
9 failed guardrails), D4 0.6415 (minus 0.0338, 9 failed), D2
0.6254 (minus 0.0500, 10 failed). Every candidate passes decline
100 percent and confident-wrong 0 on expanded94
(development-set), synthetic confident-wrong relative cap (at
most 48; worst candidate E6 at 31, v14 itself 46), and bar
byte-equal. Adoptable in principle: E10 first, E6 second.
Rejected: E1, E2, E3, E4, E5, E7, E8, E9, D2, D4, D_EMA as
standalone or ensemble candidates under the registered rules.
Note E4 and E7 score above E6 but fail guardrails, so they are
not adoptable here; no post-hoc guardrail relaxation.

## Integration cost if E10 is adopted in principle

Two point models (v14 small 99,529 params plus D4 large 294,817
params = 394,346 point params) plus one shared frozen bar head
(99,529 params), total 493,875 params. Float16 asset estimate
987,750 bytes versus v14 alone 398,116 bytes, about 2.48x,
before compression. Member npz files sum to 2,172,250 bytes
(float32 compressed, not the shipping format). Measured forward
on this VM (general synthetic set, 24 point strips per board
row, BLAS capped at 2): v14 18.0 ms per board row, D4 23.6 ms,
E10 sum about 41.6 ms per board row versus 18.0 ms for v14,
about 2.3x, excluding feature extraction, bar head, tray strips,
and DP, and excluding device or Hermes timing which remains
owed. Geometric averaging itself is negligible (log, weighted
sum, renormalize over 26 strips by 17 classes). Coordinator
must honest-check all221 before adoption, and decide pristine
spend; if all221 regresses on exact or confident-wrong, E10
should not be adopted despite this development-set and
synthetic result. Flag thresholds and float16 parity would need
re-derivation and re-verification for the ensemble, as with any
candidate change.

## Bar head frozen verification

Bar array hash (sha256 over PARAM_KEYS names and array bytes)
287be1e4b0c501f96bf4adbc2fb5dba2b0cbb83b00ed7a8d5de9b3307a99c52c
for F2e2a275 and for every member (v14, X, H, B, C1, C2, D2, D4,
D_EMA), verified per array byte-equal in eval_ensemble_v19.py
and independently after training for D2, D4, D_EMA against
iter12-bar/model_bar_F2e2a275.npz, 3 of 3 byte-equal.

## Context cells (not re-evaluated here)

All221 auto for v14 (coordinator cells): exact 21/221,
per-point 76.6 percent, corrections 5.79, occupied 62.4
percent, bar nonzero 17/50, bar FP 6, decline 100 percent,
confident-wrong 0. Honest, pristine, unseen, and all221 cells
were not run by this worker.

## Next levers, honestly

1. Coordinator honest-check E10 on all221 first. That is the
   adoption gate. E6 is the fallback only if E10 fails honest
   check and coordinator chooses to spend another check; do not
   assume E6 honest performance from development-set numbers.
2. Geometric ensembling is the first lever since v14 that clears
   exact plus macro plus score together (development-set). A
   future pre-registered iteration could train a second diverse
   large member (different seed or theme emphasis) for a
   three-way geometric ensemble, or continue D4 further, but
   weights must be pre-registered again, not tuned on expanded94
   (development-set) or honest cells.
3. Standalone large model remains far from v14 exact
   (development-set). More continued training alone is unlikely
   to replace v14 soon at CPU budget; its ensemble diversity is
   the demonstrated value.
4. Mandatory review remains essential. Target bar is far from
   met. Decline remains 100 percent on expanded94
   (development-set), so no board is auto-accepted.

## Reproduction commands

Run from ~/workspace/board-vision-sim-loop/iter19-train. Pure
numpy, system python3, no torch, CPU only, workers 2.

    cd sim-prototype-v19 && python3 train_continue_v19.py --workers 2 > ../train-v19.log 2>&1
    cd ..
    python3 eval_ensemble_v19.py --workers 2 > eval-v19.log 2>&1

## Files

- ~/workspace/board-vision-sim-loop/iter19-train/RESULTS-train-iter19.md
- ~/workspace/board-vision-sim-loop/iter19-train/PREREGISTRATION-v19.md
- ~/workspace/board-vision-sim-loop/iter19-train/model_v19_candidateD2.npz (rejected standalone, ensemble member source only via D4 line)
- ~/workspace/board-vision-sim-loop/iter19-train/model_v19_candidateD4.npz (E10 member, adopt in principle pending coordinator all221 honest-check)
- ~/workspace/board-vision-sim-loop/iter19-train/model_v19_candidateD_EMA.npz (rejected standalone)
- ~/workspace/board-vision-sim-loop/iter19-train/metrics-v19.json (synthetic plus expanded94 selection, development-set flagged, guardrails, integration)
- ~/workspace/board-vision-sim-loop/iter19-train/train-v19-info.json
- ~/workspace/board-vision-sim-loop/iter19-train/train-v19.log, eval-v19.log, smoke-train-v19.log, smoke-eval-v19.log
- ~/workspace/board-vision-sim-loop/iter19-train/eval_ensemble_v19.py, eval_lib_v19.py, bar_dp.py
- ~/workspace/board-vision-sim-loop/iter19-train/sim-prototype-v19/prototype_v19.py, inference_v19.py, train_lib_v19.py, train_continue_v19.py
