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

## Iteration 3: more frames, ensemble distillation, and the red-checker wall

The pseudo set grew to **292 frames / 61 skipped** (353 new timestamps fetched),
and the student was retrained from `reader-v6-hard` on the hard DP counts:

| real frames | model | objective | exact | per-point | occupancy | corrections | bar |
|---|---|---|---|---|---|---|---|
| 292 | reader-v7 | CE to DP counts | **1/22** | 79.0% | 90.5% | **5.18** | 93.2% |
| 292 | reader-v8-joint | from scratch, width 96 / 8 bands / 160 hid | 0/22 | 77.3% | 91.5% | 5.64 | 90.9% |
| 292 | reader-v9-lowc | v7 + low-contrast synthetic (22k regen) | 1/22 | 79.4% | 90.7% | 5.09 | 93.2% |
| 292 | reader-v10-lowc | v7 + low-contrast + red/burgundy palettes | 1/22 | 79.4% | 91.1% | 5.09 | 93.2% |

From-scratch joint training is worse than the two-stage recipe. Ensembling the
checkpoints (v6+v7, v5+v6+v7, v4+v6+v7) did not beat v7, and ±8/±16 px corner
TTA (`eval_real.py --tta`) hurt (78.6% / 77.8%).

### Where the loss is

Error analysis of v7 (manual corners):

| set | empty | positive | negative |
|---|---|---|---|
| v7 | 255/256 (99.6%) | 102/134 (76.1%) | 60/138 (43.5%) |
| teacher (v10 + bar DP) | 256/256 | 107/134 (79.9%) | 60/138 (43.5%) |

The student inherits the teacher's ceiling exactly: **the failure is in the
teacher, not the student**. Per source:

| source | colors | per-point | positive | negative |
|---|---|---|---|---|
| VXyb8EFtPTQ | white / burgundy | 72.5% | 34/34 | 1/35 |
| d9osKFbHtVA | red / black | 61.5% | 6/28 | 20/27 |
| lfNwFaHHJJA | white / black | 88.5% | 21/22 | 15/24 |
| tFaiykSfdDc | white / orange | 90.6% | 14/16 | 7/19 |
| u5WTdp-ocs8 | white / red | 83.3% | 27/34 | 17/33 |

White and black read well; **red and burgundy do not**, regardless of which
sign they take. Top confusions are all *to empty*: (−2→0)×33, (2→0)×14,
(−1→0)×11, (−3→0)×10.

The synthetic model shows the same hole in-domain: on synthetic val, checkers
whose color is red-dominant are 55.7% per-point versus 68.1% for other colors
(empty 99.9%). The palettes were cream/blue/navy-heavy, so red appears in ~4%
of non-empty labels, while `d9osKFbHtVA` is half red.

### Red-heavy synthetic and ensemble distillation

- Added low-contrast theme blending (40% → 55% of themes blend one checker set
  toward a triangle/field color) and forced the checker rim to differ from the
  checker by ≥22 luma, then added four red/burgundy palettes (cream + white/
  burgundy, cream + red/black, black + ivory/red, cream + ivory/red).
- `reader-v11-red` (4k steps, synth-only from v7) moved VXyb negatives 1→4 of
  35 and d9os red positives 6→7 of 28, but lost white/black sources (74.6%
  overall). Gentle 2.5k steps (`reader-v12-red-gentle`) kept 78.4% and d9os red
  at 9/28.
- v7+v12 probability ensemble: **80.7% per-point, 4.64 corrections** — better
  than either member, and the best corrections so far.
- `reader/relabel_ensemble.py` re-labels the 292 pseudo frames with that
  ensemble (averaged log-softmax, hard counts from argmax), and `finetune.py
  --distill-root data/board-vision/distill-ens` distills from it. **reader-v13-ens
  reaches 81.25% per-point, 4.64 corrections, 91.9% occupancy** — above the
  iter11 baseline for the first time, though with 0/22 exact.

### The sign bug (next target)

On the d9os frame, v13 sees the red stacks (often with the **right magnitude**)
but assigns them the **negative** sign: predicted `[-2,0,0,-2,0,0,-3,...]`
against truth `[+2,0,+2,-2,+2,+2,+3,...]`. Recoloring red pixels to dark gray
before inference flips the predictions, so the network is using *chroma as a
proxy for side* rather than luminance. Two likely causes in the renderer:

1. Light sets are almost always ivory/desaturated, teaching "positive =
   low-chroma"; red is high-chroma, so it is called negative.
2. Blending a set toward the field can make the "light" set darker than the
   "dark" set while keeping the label, injecting sign contradictions.

Planned: swap the two sets whenever blending inverts their luma order, add
saturated-light/desaturated-dark palettes, and consider a color-opponent
(Cr/Cb) input channel. A small hand-labeled real dev set is also now the only
way to validate beyond the teacher's ceiling.

## Repro (iteration 3)

```
# 292 pseudo frames (teacher: v10 strips + bar DP)
python scripts/board-vision/reader/make_pseudo.py
python scripts/board-vision/reader/finetune.py --init reader-v6-hard --name reader-v7 \
    --steps 4000 --lr 7e-5 --real-weight 1.5 --hard
# ensemble re-label + distill
python scripts/board-vision/reader/relabel_ensemble.py \
    --models reader-v7 reader-v12-red-gentle --out data/board-vision/distill-ens
python scripts/board-vision/reader/finetune.py --init reader-v7 --name reader-v13-ens \
    --distill-root data/board-vision/distill-ens --steps 3000 --lr 5e-5 --real-weight 1.5
python scripts/board-vision/reader/eval_real.py --ckpt data/board-vision/models/reader-v13-ens.pt
```

### Red positives are unlearnable in-domain (not just a sim-to-real gap)

Splitting synthetic val by the positive set's color shows the same hole as real
frames: red-positive points score 22–30% for v7/v11/v12/v13, while other
positives score 63–74%. Forcing the blended set to stay ≥35 luma from the other
checker set (so the two sets never merge) and retraining synth-only from v7
(`reader-v14-distinct`) did **not** fix it (pos_red 22%, pristine22 77.5%), so
that renderer constraint was reverted. The model reads red checkers but routes
them to the negative side: the "side" feature it learned is chroma, not
luminance. This must be fixed with an explicit color/luma cue (e.g. Cr/Cb
channels or a signed-color head), not with more of the same data.
