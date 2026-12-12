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

## Next

1. Pseudo-label distillation: fetch extra timestamps from the five known
   sources, run the v10 heuristic (80.1% per-point) with per-source corners,
   keep confident labels, fine-tune the CNN on synthetic + real frames.
2. Or a manual real dev/train set (30–60 frames) to break the appearance gap
   directly; pristine22 stays frozen.
3. Only then revisit renderer realism (field textures, boards with logos,
   broadcast overlays, oblique cameras).

## Repro

```
python scripts/board-vision/datasets/materialize.py synth --jobs 8
python scripts/board-vision/datasets/materialize.py pristine --jobs 4
python scripts/board-vision/reader/train.py --name reader-v3 --steps 8000
python scripts/board-vision/reader/eval_real.py --ckpt data/board-vision/models/reader-v3.pt
```
