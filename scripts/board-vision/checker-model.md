# Local checker crop classifier

`src/lib/board-vision/checker-model.ts` evaluates a small convolutional network in
plain TypeScript. Its weights are bundled in `assets/board-vision/checker-model.json`;
there are no runtime services, model downloads, or ML runtime dependencies.

This classifies an **already proposed ellipse** as a checker versus background.
It does not locate the board, count an occluded stack, read dice, infer whose turn
it is, or establish a complete position. Its output is a synthetic-trained object
score, not calibrated confidence on real photographs. The import must retain
human review even for high scores.

## Reproduce

From the repository root, after installing the app's development dependencies:

```sh
uv venv /tmp/board-vision-venv
uv pip install --python /tmp/board-vision-venv/bin/python torch==2.15.0 numpy==2.4.6
pnpm exec tsx scripts/board-vision/make-patches.ts /tmp/board-checker-training 200
/tmp/board-vision-venv/bin/python scripts/board-vision/train-classifier.py /tmp/board-checker-training
```

The 200 training boards produce two jittered positive crops per visible checker
plus random negatives on point/bar columns, including empty triangles, checker
edges, dice and background. A further 50 boards each supply validation and test
crops. Seed ranges and theme sets are disjoint; position-content hashing prevents
the same board arrangement appearing in more than one split. Low-contrast boards
are included. Crops and parity probes remain outside the repository.

The sampler produces 24×24 grayscale patches spanning 1.4 times each ellipse
radius, bilinearly sampled, mean-centered and divided by standard deviation with
a floor of 12. Values clamp to [-3,3]. Training adds contrast inversion and noise.
The network is Conv(1→6,3,stride2), ReLU, Conv(6→12,3,stride2), ReLU,
Dense(300→16), ReLU, Dense(16→1), sigmoid. The training script selects weights
using validation loss and evaluates the held-out test set once. The JSON records
seed, sample counts and metrics. Default decision threshold is 0.5.

Training and rendering code is authored in this repository; no downloaded models
or third-party images are used in these weights. PyTorch and NumPy are training
only and are not bundled into the app.

## Validation

`checker-model.test.ts` checks contrast inversion, empty crops, triangle rejection
and equivalence of the image/crop inference entry points. Training also writes
`parity.json`: normalized patches and Python probabilities that can be compared
against `checkerCropProbability` for numerical parity after changing inference.
Synthetic crop metrics must not be presented as whole-board or real-photo accuracy.
