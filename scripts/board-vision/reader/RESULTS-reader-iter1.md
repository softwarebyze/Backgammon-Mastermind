# Whole-board reader — iteration 1 (honest result)

Frozen pristine22 remains the held-out set; nothing here trained or tuned on it.

## What was built

- `datasets/` — reproducible specs + `materialize.py`; synthetic is fully
  deterministic (renderer SHA recorded in `dataset.json`), broadcast pixels stay
  local and are rebuilt from ids/timestamps.
- `synth/render.py` — schema-v2 renderer with mirrored row/column labels,
  deterministic seeds, wider checker/stack randomization, shorter points,
  matte checkers, and occlusion labels.
- `reader/geometry.py` — canonical field rectification (480×360, fixed 24 point
  boxes + bar) shared by synthetic and broadcast frames.
- `reader/model.py` — depthwise-separable trunk at stride 8, fixed-region
  adaptive pooling, shared 31-way signed-count head per point and 0–15 bar heads.
- `reader/train.py`, `reader/eval_real.py` — training and frozen-set scoring.

## Data

| split | rows | notes |
|---|---|---|
| synthetic train | 20,000 | 22,000 total validated, 0 bad |
| synthetic val | 1,000 | |
| synthetic test | 1,000 | |
| pristine22 | 22 labeled / 20 quarantined | frozen, manual corners |

## Results

Synthetic (closest checkpoint, `reader-v3`): 90.4% per-point on val, ~3% exact
boards. `reader-v2`: 92.1% per-point, 4.3% exact.

Pristine22, manual corners, 24 points + 2 bar:

| model | exact | per-point | occupancy | corrections |
|---|---|---|---|---|
| iter11 baseline (v10 + bar DP) | 2/22 | 80.1% | 61.4% | 4.91 |
| reader-v1 (schema v2, 2k steps) | 0/22 | 47.9% | 83.1% | 14.50 |
| reader-v2 (+instance norm, 8k) | 0/22 | 53.2% | 85.0% | 13.23 |
| reader-v3 (matte checkers, shorter points) | 0/22 | 54.0% | 83.3% | 13.05 |

Per-sign on pristine22 (v3): positive points 26.1%, negative points 15.2%,
empty 89.5%. The model is good at "empty" and poor at reading real stacks.

## Diagnosis

- Identity orientation scored best among all row/column/sign transforms, so the
  warp and label orientation are correct.
- The model **memorizes a single real frame in 400 steps (100% train point
  accuracy)**, so the architecture and geometry can express real boards.
- Therefore the gap is appearance generalization, not geometry: synthetic
  checkers/points/textures are still too different from broadcast frames.
- Blur/JPEG stress does not explain it (occupancy stays ~99% under 1.6 px blur).

## Iteration 2: pseudo-label distillation

The synthetic-only model does not transfer, so real broadcast frames were added
as pseudo-labels rather than hand labels:

- `reader/make_pseudo.py` locates the board in each frame
  (`iter4-corners`), warps it, runs the iteration-11 teacher (v10 strips +
  bar-aware totals DP, 80.1% per-point), and stores the DP counts, the
  remapped 31-way strip probabilities and a confidence score.
- `reader/finetune.py` trains on synthetic batches (CE) plus real batches
  (KL to teacher probabilities, or CE to DP counts with label smoothing), with
  20% of real frames held out as a teacher-agreement dev split.
- Frames whose detected corners are far from the source camera, or whose corner
  score is low, are skipped (camera cuts, replays, gaps).

| real frames | model | objective | exact | per-point | occupancy | corrections | bar |
|---|---|---|---|---|---|---|---|
| 81 | reader-v4 | KL soft targets | 0/22 | 72.2% | 85.4% | 6.86 | 90.9% |
| 209 | reader-v5 | KL soft targets | 0/22 | 73.7% | 85.2% | 6.45 | 93.2% |
| 209 | reader-v6-hard | CE to DP counts, smoothing 0.1 | 0/22 | **78.2%** | **92.4%** | **5.36** | **93.2%** |

Hard DP targets clearly beat KL distillation: the teacher's strip
distributions are overconfident and calibrated to a different crop geometry,
while the DP counts encode the 15/15 constraint.

The 78.2% is still below the teacher's 80.1% on the same frames, but the gap is
now small enough that more real frames and a second training pass are the
obvious next lever rather than architecture changes.

## Next

1. Keep expanding the pseudo-labeled real set (the three long broadcast streams
   still have unused timestamps) and retrain from `reader-v6-hard`.
2. Add a small *hand-labeled* real dev set to measure true accuracy against a
   less biased target than the teacher; pristine22 stays frozen.
3. Only then revisit renderer realism (field textures, boards with logos,
   broadcast overlays, oblique cameras).

## Repro

```
python scripts/board-vision/datasets/materialize.py synth --jobs 8
python scripts/board-vision/datasets/materialize.py pristine --jobs 4
python scripts/board-vision/reader/train.py --name reader-v3 --steps 8000
python scripts/board-vision/reader/make_pseudo.py
python scripts/board-vision/reader/finetune.py --init reader-v4 --name reader-v6-hard \
    --steps 3000 --lr 7e-5 --real-weight 1.5 --hard
python scripts/board-vision/reader/eval_real.py --ckpt data/board-vision/models/reader-v6-hard.pt
```
