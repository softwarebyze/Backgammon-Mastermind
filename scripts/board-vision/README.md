# Offline board-vision synthetic fixtures

Goal and measurable acceptance gates: [docs/board-vision-goal.md](../../docs/board-vision-goal.md).

## Datasets (reproducible, no media in git)

Bulk pixels live under `data/board-vision/` (gitignored). Committed specs rebuild
them anywhere:

```sh
python scripts/board-vision/datasets/materialize.py all        # synth + pristine22
python scripts/board-vision/synth/validate.py 'data/board-vision/synth/synth-v1/*/labels-*.jsonl'
```

- `datasets/synth-v1.json` + `synth/render.py` are the synthetic source of truth
  (renderer SHA-256, seeds and counts are recorded in `dataset.json`).
- `datasets/pristine22.jsonl` holds broadcast labels + YouTube ids/timestamps;
  `loop/fetch_sections.py` rebuilds the frames. Never commit or publish them.
- `datasets/hf_sync.py` pushes/pulls *synthetic* shards to a private HF dataset.
  Broadcast frames stay local for copyright reasons.

Details: [scripts/board-vision/datasets/README.md](datasets/README.md).

## Whole-board reader

Canonical rectified reader (Python/PyTorch prototype) that shares one label
schema across synthetic and broadcast data:

```sh
python scripts/board-vision/reader/train.py --name reader-v3 --steps 8000
python scripts/board-vision/reader/eval_real.py --ckpt data/board-vision/models/reader-v3.pt
```

`reader/` contains the geometry, torch datasets, model and eval. Iteration 1
results and the sim-to-real diagnosis are in
[reader/RESULTS-reader-iter1.md](reader/RESULTS-reader-iter1.md). The reader is a
research prototype; the shipped app still uses the TypeScript heuristics.

To add local YouTube frames for pseudo-label distillation:

```sh
python scripts/board-vision/reader/collect_real.py \
  --interval 600 --start 300 --out /tmp/distill-manifest.jsonl \
  --out-root data/board-vision/distill
python scripts/board-vision/loop/fetch_sections.py /tmp/distill-manifest.jsonl \
  --jobs 4
python scripts/board-vision/reader/make_pseudo.py \
  --frames data/board-vision/distill --out data/board-vision/distill
```

The collector reads source ids/durations from `datasets/pristine22.jsonl`,
skips timestamps already in that label manifest, and writes only ids/timestamps.
The fetcher stores copyrighted broadcast frames locally. `make_pseudo.py`
rejects outputs that do not conserve 15/15 or have mean teacher confidence below
0.35. It also rejects teacher outputs with inferred borne-off checkers, because
the reader has no borne-off label. Never commit or upload those frames; Hugging
Face is for synthetic renders only.

## TypeScript generator (legacy fixtures)

Real-frame fetching: `scripts/board-vision/loop/fetch_sections.py` (local-only; never commit media).

This generator creates reproducible PNG images with exact checker labels. It does
not call a service or download assets. It uses the existing game rules for legal
random-game positions and an independent SVG renderer, then applies a perspective
homography, bilinear sampling, lighting gradients, texture, blur and seeded noise.

```sh
pnpm exec tsx scripts/board-vision/generate.ts --count 100 --seed 4100 --split test --out /tmp/board-vision --fixtures
pnpm exec tsx --test scripts/board-vision/render-checks.ts
pnpm exec tsc -p scripts/board-vision/tsconfig.json
```

Use `--split train`, `validation`, or `test`. Defaults are 24 test samples, seed
4100 and output `/tmp/backgammon-vision`. Keep generated corpora out of Git.
`--fixtures` also writes six deliberately constructed edge cases, separately from
the partitioned benchmark manifest: standard setup, bar, bearoff, tall stacks,
low contrast and occlusion. Fixed edge cases must not be counted as independent
held-out samples.

## Label contract

Each PNG has a matching JSON containing:

- `version`, `seed`, `split`, `theme`, `scenario`, `source`, and `image`.
- `width` and `height` in image pixels.
- `corners` in image pixels: **top-left, top-right, bottom-right, bottom-left**
  of the playable surface. The wooden frame is outside this quadrilateral.
- `barRatio`: central bar width divided by playable-surface width (currently .08).
- `boardAspect`: rectified physical width/height before camera perspective.
- `position`: 25 point entries (index zero unused), bar, borne-off, current player,
  and dice. Top points run **13–24 left to right**, bottom **12–1 left to right**.
- `checkers`: projected centers and local approximate radii, color/player, point
  or `white-bar` / `black-bar`, and visibility/overlap flags.
- `recoverable`: false whenever checkers overlap or are occluded. This is a
  conservative label about visual evidence, not a promise that detection works.
- `warnings`: information not established by the photograph. In particular,
  borne-off counts and current player are truth from simulation, not visible cues.

Colors map light checkers to `white` and dark to `black`. No turn marker is drawn.
Dice are drawn but cube and off trays are not. Do not treat missing detections as
borne-off checkers.

## Reproducibility and split integrity

Each seed generates a legal sequence by rolling seeded dice and selecting from
`getLegalMoves`. Samples stop before a game-winning move. Position content—not
image seed—is hashed into a train/validation/test split, so identical checker
positions cannot leak across splits even if reached by different games. The CLI
also excludes duplicate positions within a batch. Theme palettes are disjoint
across splits. Dice and turn do not enter the partition hash because they do not
change checker recognition truth.

After using a test batch to tune a detector, treat it as development data and
create a new held-out seed range for the final report. Changing the generator or
rules implementation can change images; record the Git revision alongside metrics.

`renderSample(seed, split, scenario, optionalPosition)` is the programmatic API
and returns `{png, metadata}`. It intentionally allows fixtures outside the CLI's
partitioning policy; use the CLI manifest for benchmark split membership.

A useful clean demo is `renderSample(11008, 'test', 'midgame')`: a legal varied
30-checker position without overlapping stacks, bar checkers or borne-off pieces.

## Limits

This is **2D synthetic rendering with camera perspective**, not a physically based
3D scene. It has soft checker shading, rings and shadows, but no true specular
reflections, checker height/parallax, transparent dice, hands with articulated
fingers, or real-world lens distortion. Tall stacks are compressed and overlap;
the dataset explicitly flags those samples as not fully recoverable. Occlusion
uses a simple hand-colored shape. Numeric stack labels and alternate screenshot
UI layouts are not yet simulated. Simulated success alone does not establish
accuracy on real photographs.

Tests cover homography corner mapping/inversion, determinism, legal-simulation
checker conservation, raster/label dimensions, checker projection, and explicit
uncertainty for overlaps and occlusions.

## Integrated importer and measured baseline

In the app: **Set up a position → Import / export → Import a photo**.
Choose a local photo, camera image, or bundled example. Mark the four inner board
corners clockwise, adjust bar width, then detect. The review supports mirrored
boards, 180° rotation, checker color swaps, and per-point/bar corrections. The user
must choose who is on roll and explicitly confirm all counts, including borne-off
checkers, before importing into the existing editor. Dice, cube, and match context
must be entered separately. No image or inference request is sent to a service;
the crop model and demo image ship with the app.

The frozen seed-83000 batch (`evaluation.json`) contains 40 new legal positions:
19/40 complete checker arrangements were exact. Of the 11 boards labelled as
having neither overlap nor occlusion, 11/11 were exact. These small synthetic
subsets are not a real-photo accuracy estimate. Ground-truth board corners and bar
width were supplied, so this does not measure manual calibration error. Earlier
seed-4100 fixtures were development data and are excluded from these figures.

Three independently sourced images were also inspected locally: a Wikimedia
physical board, an annotated GNU Backgammon screenshot, and a public-domain start
position diagram. None was completely correct without review. Border handling
helped, but false detections and hidden/overlapping checker counts remain. Their
images are not included in the training corpus or repository. Sources:

- https://commons.wikimedia.org/wiki/File:Backgammon_board.jpg
- https://commons.wikimedia.org/wiki/File:Backgammon.jpg
- https://commons.wikimedia.org/wiki/File:Bg-start.svg

Automatic game recording is not implemented. It needs continuous local capture,
frame stabilization, hand/occlusion rejection, and legal-move reconciliation with
explicit handling of ambiguous observations. Single-image synthetic crop accuracy
alone is insufficient to enable recording safely.

## Recording reconciliation experiment

```sh
pnpm exec tsx scripts/board-vision/recording-experiment.ts /tmp/board-recording-experiment.json
pnpm exec jest scripts/board-vision/reconcile.test.ts --runInBand
```

This separate research path renders the end of 12 seeded legal turns, runs the
pixel recognizer, and searches the existing rules engine for complete legal move
sequences matching each observation. It assumes a **known roll**, a **confirmed
turn boundary**, and known camera calibration. It does not capture video or read
dice. The simulation also checks perfect observations separately to distinguish
recognition failures from inherent move-order ambiguity.

The initial seed-92000 run recovered the actual path among the image hypotheses
in 6/12 cases (five unique, one ambiguous); four images had no legal match and two
had conflicting/invalid detections. Perfect observations retained the actual
path in all 12 cases, but five still admitted multiple move orders. These are
small development experiments, not a reliability estimate or permission to
record automatically. The report retains individual moves and search outcomes.

`reconcileObservedTurn` returns all matching paths within a fixed node budget.
It never treats an incomplete search as uniqueness, rejects partial turns, uses
the rules engine for compulsory dice use and bar priority, and derives borne-off
counts from legal play. Every result remains review-required: a wrong but legal
image reading can still match. Tests cover ambiguous orders, doubles/hits/bar
entry, bearoff, blocked rolls, malformed observations, and budget exhaustion.

Next recording work needs temporally stable frames, occlusion rejection, reliable
roll/turn-boundary input, and persistent sessions with correction and undo. This
experiment deliberately does not expose an automatic-recording UI yet.

The temporal experiment re-encodes each selected board as three JPEGs to test
whether small compression changes alter recognition. The gate requires three
matching observations over at least 600 ms. Unusable observations, a changed
board or a gap of more than 1,200 ms clear the streak. Capture timestamps and a
generation identifier discard stale results after restarting or recalibrating.
The experiment supplies camera-quality input itself. It does not measure hand
occlusion or camera motion.

Ordered intermediate boards can narrow the legal move search. On the same 12
simulated turns, exact intermediate boards resolved all five ambiguities from
final-board-only matching. With image-derived observations the actual path was
retained in 6/12 turns, three final boards failed the stability gate and three
produced no legal match. One of the six retained paths remained ambiguous. This
isolates the main remaining bottleneck: stable image readings can still be wrong
or miss an intermediate position.

## Photo import stress test

Run the [tournament stress matrix](stress-results.md) from the repo root.
The first two arguments are the zero-based shard index and shard count.
Every shard emits JSON Lines and exits nonzero on a wrong, conflict-free
15/15 result. Keep the logs even on failure. A passing exit code alone
does not measure recognition quality. Compare exact and declined rates too.

```sh
for finish in polished flat ridged; do
  pnpm exec tsx scripts/board-vision/stress.ts 0 1 "$finish" > "/tmp/board-$finish.jsonl" || exit 1
done
```

Each finish generates 1,344 rows. To replay a failure, pass the matching
seed and condition from `stressCases(finish)` to `evaluateCase`. The returned
JPEG is the exact input for visual inspection. Keep user photos outside git.

## Broadcast stack reader

For wide images and video bands inside phone screenshots, the app samples
24 strips of the rectified playing surface. A five-layer convolutional
network predicts candidate checker centers along each strip. The reader
filters by spacing and face color and assigns one color per stack. Bar
detections come from the existing geometric reader. Sparse or ambiguous
palettes fall back to that reader. A large score describes one local peak
and cannot certify a position. See [frame results](broadcasts.md).

The app evaluates the bundled weights entirely in TypeScript. To retrain,
run the following in a separate Python 3.12 environment from the repo root.

```sh
python -m pip install torch==2.15.0 numpy==2.5.5 opencv-python-headless==5.1.0.95
python scripts/board-vision/train-stack.py
```

Training generates 32,000 synthetic point strips with seed 979. Each epoch
overwrites assets/board-vision/stack-model.json. Keep the last of 18 epochs.
Floating-point results may differ across machines. Rerun the regression
suite and inspect real positions after changing the weights.
