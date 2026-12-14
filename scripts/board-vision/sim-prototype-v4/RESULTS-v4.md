# Board vision simulation prototype v4 results

Synthetic only. Every number below is measured on held-out
synthetic boards from the unchanged v3 renderer, with the
same seeds and slice definitions as the v3 run, so the v3
model column is scored on byte-identical boards in this run.
None of this is real-photo or real-frame accuracy. Real
frames are measured separately by eval_v4.py. Decline and
wrong-confident use temperature-scaled confidence
(T = 1.46, iteration 3 LOSO fit on real frames); decline
threshold 0.6 on minimum strip confidence.

## Training

- Init: warm start from /home/hatch/workspace/board-vision-sim-loop/sim-prototype-v4/../sim-prototype-v3/model_v3.npz. Architecture unchanged (20/28/28/112,
  96169 parameters).
- Phase A: 8000 fresh boards x2 variants (id + aug_mix), 3 epochs, lr 0.0016. Mix counts: {'train/train': 5000, 'clean/overlay': 900, 'clean/corner': 700, 'clean/realism': 600, 'clean/legacy': 500, 'tilt/legacy': 300}.
- Phase B: 3200 hard boards x2 variants plus replay, 2 epochs, lr 0.0009. Mix counts: {'clean/overlay': 960, 'clean/corner': 640, 'clean/realism': 384, 'tilt/train': 384, 'hand/train': 256, 'overlap/train': 256, 'clean/legacy': 192, 'tilt/legacy': 128}.
- aug_mix: wider corner-error board shifts and per-strip
  jitter, horizontal mirror flip, photometric channel gains,
  contrast, brightness and gamma on strip features.
- Wall time 2842s. Inference 15.41 ms/board. Standalone inference max prob diff 0.00e+00.

## After phase A, held-out synthetic slices

Main slices:

| Slice | Exact v4 | Exact v3 same set | Totals-DP exact v4 | Totals-DP exact v3 | Per-point v4 | Per-point v3 | Mean corrections v4 | Wrong-confident v4 | Decline at 0.6 v4 |
|---|---|---|---|---|---|---|---|---|---|
| clean | 33.9% | 31.7% | 61.7% | 63.3% | 94.8% | 94.8% | 1.54 | 0.0% (0) | 94.4% |
| glare | 22.2% | 21.7% | 52.8% | 53.3% | 92.4% | 92.2% | 2.14 | 0.0% (0) | 98.9% |
| tilt | 32.2% | 30.0% | 58.3% | 60.0% | 92.8% | 92.6% | 1.95 | 0.0% (0) | 95.6% |
| dim | 35.0% | 40.0% | 67.2% | 64.4% | 95.0% | 95.0% | 1.49 | 0.0% (0) | 96.1% |
| overlap | 15.0% | 14.4% | 41.7% | 35.0% | 89.5% | 88.9% | 2.88 | 0.0% (0) | 100.0% |
| hand | 16.1% | 19.4% | 40.0% | 46.1% | 92.1% | 92.8% | 2.21 | 0.0% (0) | 99.4% |

Color and geometry slices:

| Slice | Exact v4 | Exact v3 same set | Totals-DP exact v4 | Totals-DP exact v3 | Per-point v4 | Per-point v3 | Mean corrections v4 | Wrong-confident v4 | Decline at 0.6 v4 |
|---|---|---|---|---|---|---|---|---|---|
| color | 35.0% | 34.4% | 67.2% | 65.0% | 93.6% | 93.4% | 1.87 | 0.0% (0) | 97.8% |
| color_tilt | 15.0% | 19.4% | 44.4% | 46.7% | 89.1% | 89.2% | 2.98 | 0.0% (0) | 98.9% |
| big | 35.0% | 33.9% | 67.8% | 68.9% | 95.2% | 95.3% | 1.46 | 0.0% (0) | 97.8% |
| big_tilt | 21.7% | 25.6% | 54.4% | 58.3% | 91.0% | 91.5% | 2.45 | 0.0% (0) | 99.4% |

Realism slices:

| Slice | Exact v4 | Exact v3 same set | Totals-DP exact v4 | Totals-DP exact v3 | Per-point v4 | Per-point v3 | Mean corrections v4 | Wrong-confident v4 | Decline at 0.6 v4 |
|---|---|---|---|---|---|---|---|---|---|
| materials | 33.9% | 34.4% | 69.4% | 67.8% | 94.1% | 93.8% | 1.76 | 0.0% (0) | 95.6% |
| parallax | 29.4% | 30.6% | 70.6% | 69.4% | 94.2% | 93.4% | 1.68 | 0.0% (0) | 98.3% |
| overlay | 7.8% | 7.2% | 35.6% | 30.6% | 88.8% | 88.1% | 3.18 | 0.0% (0) | 100.0% |
| corner | 6.7% | 7.8% | 22.2% | 21.1% | 82.4% | 81.4% | 4.87 | 0.0% (0) | 100.0% |
| realism | 8.3% | 6.1% | 35.0% | 35.6% | 86.8% | 87.1% | 3.65 | 0.0% (0) | 100.0% |
| heldout | 13.9% | 12.8% | 40.0% | 37.8% | 86.2% | 86.7% | 3.79 | 0.0% (0) | 100.0% |

Legacy slices (realism off):

| Slice | Exact v4 | Exact v3 same set | Totals-DP exact v4 | Totals-DP exact v3 | Per-point v4 | Per-point v3 | Mean corrections v4 | Wrong-confident v4 | Decline at 0.6 v4 |
|---|---|---|---|---|---|---|---|---|---|
| legacy_clean | 91.7% | 65.0% | 92.2% | 91.1% | 100.0% | 99.2% | 0.12 | 0.0% (0) | 23.3% |
| legacy_tilt | 77.2% | 47.2% | 90.0% | 87.8% | 99.4% | 97.6% | 0.30 | 0.0% (0) | 76.1% |

Overall main-slice exact: v4 25.7%, v3 26.2%. Totals-DP exact: v4 53.6%, v3 53.7%.

## After phase B (final candidate), held-out synthetic slices

Main slices:

| Slice | Exact v4 | Exact v3 same set | Totals-DP exact v4 | Totals-DP exact v3 | Per-point v4 | Per-point v3 | Mean corrections v4 | Wrong-confident v4 | Decline at 0.6 v4 |
|---|---|---|---|---|---|---|---|---|---|
| clean | 34.4% | 31.7% | 65.6% | 63.3% | 95.2% | 94.8% | 1.47 | 0.0% (0) | 93.9% |
| glare | 20.6% | 21.7% | 54.4% | 53.3% | 92.4% | 92.2% | 2.15 | 0.0% (0) | 98.9% |
| tilt | 31.7% | 30.0% | 63.9% | 60.0% | 93.0% | 92.6% | 1.91 | 0.0% (0) | 96.7% |
| dim | 38.3% | 40.0% | 65.6% | 64.4% | 95.3% | 95.0% | 1.38 | 0.0% (0) | 93.9% |
| overlap | 11.1% | 14.4% | 32.2% | 35.0% | 88.6% | 88.9% | 3.16 | 0.0% (0) | 99.4% |
| hand | 20.0% | 19.4% | 36.1% | 46.1% | 92.4% | 92.8% | 2.16 | 0.0% (0) | 98.9% |

Color and geometry slices:

| Slice | Exact v4 | Exact v3 same set | Totals-DP exact v4 | Totals-DP exact v3 | Per-point v4 | Per-point v3 | Mean corrections v4 | Wrong-confident v4 | Decline at 0.6 v4 |
|---|---|---|---|---|---|---|---|---|---|
| color | 32.2% | 34.4% | 66.7% | 65.0% | 93.6% | 93.4% | 1.84 | 0.0% (0) | 98.3% |
| color_tilt | 16.7% | 19.4% | 46.1% | 46.7% | 89.8% | 89.2% | 2.82 | 0.0% (0) | 98.9% |
| big | 33.3% | 33.9% | 67.8% | 68.9% | 95.0% | 95.3% | 1.51 | 0.0% (0) | 96.7% |
| big_tilt | 22.8% | 25.6% | 56.7% | 58.3% | 91.5% | 91.5% | 2.32 | 0.0% (0) | 98.9% |

Realism slices:

| Slice | Exact v4 | Exact v3 same set | Totals-DP exact v4 | Totals-DP exact v3 | Per-point v4 | Per-point v3 | Mean corrections v4 | Wrong-confident v4 | Decline at 0.6 v4 |
|---|---|---|---|---|---|---|---|---|---|
| materials | 38.9% | 34.4% | 68.9% | 67.8% | 94.3% | 93.8% | 1.72 | 0.0% (0) | 95.6% |
| parallax | 28.9% | 30.6% | 71.1% | 69.4% | 94.1% | 93.4% | 1.72 | 0.0% (0) | 99.4% |
| overlay | 8.3% | 7.2% | 35.6% | 30.6% | 88.7% | 88.1% | 3.22 | 0.0% (0) | 100.0% |
| corner | 8.3% | 7.8% | 25.0% | 21.1% | 82.9% | 81.4% | 4.74 | 0.0% (0) | 99.4% |
| realism | 10.0% | 6.1% | 36.7% | 35.6% | 87.7% | 87.1% | 3.44 | 0.0% (0) | 100.0% |
| heldout | 11.7% | 12.8% | 42.8% | 37.8% | 87.3% | 86.7% | 3.53 | 0.0% (0) | 99.4% |

Legacy slices (realism off):

| Slice | Exact v4 | Exact v3 same set | Totals-DP exact v4 | Totals-DP exact v3 | Per-point v4 | Per-point v3 | Mean corrections v4 | Wrong-confident v4 | Decline at 0.6 v4 |
|---|---|---|---|---|---|---|---|---|---|
| legacy_clean | 88.9% | 65.0% | 92.2% | 91.1% | 100.0% | 99.2% | 0.14 | 0.0% (0) | 25.6% |
| legacy_tilt | 75.0% | 47.2% | 90.6% | 87.8% | 99.3% | 97.6% | 0.35 | 0.0% (0) | 73.3% |

Overall main-slice exact: v4 26.0%, v3 26.2%. Totals-DP exact: v4 53.0%, v3 53.7%.

Definitions: exact means all 28 strips correct. Mean
corrections is the mean number of wrong strips per board.
Wrong-confident means predicted totals are 15/15, mean
tempered strip confidence at least 0.90, minimum at least
0.75, and the board is still wrong. Decline at 0.6 means at
least one strip has tempered max probability below 0.60.
Totals-DP exact decodes all 28 strips under exact 15/15
totals with bar/tray sign restrictions.

## Honest caveats

- Synthetic only, same renderer family as training. Real
  accuracy is whatever eval_v4.py measures on the 73 labeled
  real frames; do not quote synthetic numbers as real.
- Overlay and hand occlusion can hide checkers entirely;
  uncertainty flagging plus mandatory review is the right
  behavior there, exact rate has a ceiling below 100 percent.
- Point counts capped at 7 in generation (model range
  -8..8), bar at 4, borne-off at 8, matching v1 to v3.

## Files and reproduce

- prototype_v4.py: renderer (unchanged from v3), v4 training,
  evaluation, report. inference_v4.py: standalone numpy
  inference with temperature 1.46, decline threshold 0.6.
- model_v4.npz: final weights. model_v4_phaseA.npz:
  intermediate checkpoint. metrics-v4.json: full metrics.
- eval_v4.py: real 73-frame evaluation, manual corners,
  totals DP, per-source breakdown, v3 comparison.

```bash
cd ~/workspace/board-vision-sim-loop/sim-prototype-v4
OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 MKL_NUM_THREADS=4 python3 prototype_v4.py
python3 eval_v4.py
```


## Real 73-frame evaluation (eval_v4.py, manual corners, totals DP)

Measured with the iteration 3 harness unchanged. Exact means all 24
points and both bar counts correct. Decline at minimum chosen-class
confidence below 0.6. v4 confidence is temperature scaled (T = 1.46);
v3 is untempered, matching iteration 3. These are real-frame numbers,
separate from every synthetic number above.

| Model | Exact | Per-point | Mean corrections | Decline at 0.6 | Confident-wrong |
|---|---|---|---|---|---|
| v3 DP | 0/73 | 61.8% | 9.60 | 100% | 0 |
| v4 phase A DP | 0/73 | 63.8% | 9.16 | 100% | 0 |
| v4 final DP | 0/73 | 64.3% | 9.05 | 100% | 0 |
| v4 final raw ablation | 0/73 | 64.3% | 9.05 | 100% | 0 |

Temperature does not change DP decoding outcomes on these 73 frames
(raw, tempered, and raw-decode with tempered confidence all agree).
v4 raw mean strip confidence is 0.681 versus v3 0.740, so the v3-fitted
temperature 1.46 may now over-flatten; refit LOSO temperature for v4
before relying on calibrated confidence. Decline is 100 percent either
way, so every board still routes to mandatory review.

Per-source per-point, v3 to v4: 41aNoSehfZw (13) 70.8 to 74.4;
6KkgZf582ro (11) 58.3 to 62.1; DZvi938AG-k (1) 45.8 to 45.8;
Ow_-WNcpLKo (10) 62.9 to 69.2; PPu38oxZNaE (5) 65.0 to 66.7;
a-NjHUOIo8w (6) 52.1 to 50.7; b8Ncyz-tht0 (2) 60.4 to 79.2;
cKO7bBCb7II (12) 64.2 to 62.2; d6rmNTK5zH8 (2) 43.8 to 47.9;
rACn3XKLOMM (9) 56.9 to 57.4; wikimedia-commons (2) 70.8 to 77.1.
Two sources regress slightly (a-NjHUOIo8w, cKO7bBCb7II); the rest
improve or hold. Full per-source metrics in metrics-real-v4.json,
per-frame predictions in per-frame-v4.jsonl.

Verdict: keep v4. It is verified better than v3 on the same 73 real
frames (per-point plus 2.6 points, corrections minus 0.55, no
confident-wrong), legacy synthetic slices recovered strongly, and
overlay/corner/realism synthetic slices improved, while main-slice
synthetic exact is essentially flat (26.0 versus 26.2 percent) and
exact-board rate on real frames is still 0. Far from the target bar.
