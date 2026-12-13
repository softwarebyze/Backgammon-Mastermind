# Iteration 18 track 2 results: whole-board context model

Verdict: REJECTED as a candidate. v14 remains the candidate.
Mandatory human review retained. No push, no merge, no checkpoint,
label, or manifest edits. Expanded94 is a development-set and is
flagged as such everywhere below. Pristine22 and all221 were not
scored and no held-out claim is made for them. Honest and pristine
cells were not spent. Synthetic numbers are not real-photo accuracy.

Evaluation was run once, on the selected checkpoint only, with
`python3 eval_wholeboard.py --checkpoint model_whole_epoch9.npz`.
The script ran clean, no bug fixes were needed. Raw output is in
metrics-wholeboard.json in this directory. Other epoch checkpoints
were not scored on the synthetic test or on expanded94
(development-set), because the pre-registration scores the test set
once for the selected checkpoint; checkpoint choice used validation
only, as registered.

## Architecture and parameters

As amended before training for CPU timing (see
PREREGISTRATION-wholeboard.md amendments):

- Input: rectified 360x270 board, crop x 8..312, y 8..264 (tray
  excluded), 4x4 block downsample to 76x64, per-board per-channel
  standardization.
- Trunk: conv 3x3 stride 2, 16 channels; depthwise-separable block
  16 to 32 channels; depthwise-separable block 32 to 48 channels.
  Feature map 38x32, one cell is 8 original pixels.
- Per-point heads (shared): sample the feature map at 8 positions
  along each point and 3 horizontal offsets (minus 3, 0, plus 3
  feature cells), project each position to 24 dims (192 total),
  concatenate a 48-dim global context vector (projection of 2x2
  quadrant mean pools plus global max pool) and a learned 8-dim
  per-point position embedding. Hidden 160, output 17 signed-count
  classes (-8..8).
- Bar head: 9 vertical sample positions along the bar column, 3
  horizontal offsets, separate projection to 24 dims, plus the same
  global vector, hidden 96, one signed 17-class distribution,
  mirrored to strips 24 and 25, same bar DP (gamma 2.0) as v14.
- Totals auxiliary heads: positive and negative checker totals
  (0..15 each) from the global vector plus mean point hidden state,
  cross-entropy weight 0.2. Decoding uses the same totals DP as v14.
- Loss: point cross-entropy, label smoothing 0.02, per-point weights
  empty 1.0, height 1: 2.5, height 2: 3.0, height 3+: 3.5,
  sign/empty group auxiliary lambda 0.5; bar weight 0.3; totals
  weight 0.2. Adam, weight decay 1e-4 on matrices. Augmentation:
  horizontal flip with label permutation (p 0.5), channel gains,
  integer translation up to 2 downsampled pixels.
- Temperature 1.12 fixed, as v14, not refit.
- Parameters: 106,898. Numpy manual backprop, CPU only.

## Training data and run

- Training: 7,000 unique synthetic boards only, iter17 renderer,
  mixed themes recipe with fresh theme seeds 181001..181005,
  60 percent height-balanced positions, 40 percent original sampler,
  half with measured auto-corner affine jitter, half identity.
  No real frames, no hand labels, no pseudo-labels.
- Validation: 500 held-out synthetic boards (held-out theme recipe,
  fresh seeds), used only for checkpoint and tau selection.
- Synthetic test: 600 held-out synthetic boards, disjoint board and
  theme seeds from training and validation.
- Epochs 1 to 5: batch 128, learning rates 1e-3, 1e-3, 7e-4, 5e-4,
  3e-4. Extension epochs 6 to 9: batch 64, learning rates 2e-3,
  2e-3, 1.5e-3, 1e-3, Adam state reset. The extension went beyond
  the amended 5-epoch cap; per train_extend.py it was decided from
  the validation curve only, before the synthetic test or expanded94
  (development-set) were scored, and selection stayed on validation
  mean corrections. A planned epoch 10 was not completed; only
  checkpoints epoch1..epoch9 exist. Total is about 713 Adam steps
  over 7,000 boards, which matters for the diagnosis below.
- Train augmented point accuracy was still only 56.1 percent at
  epoch 9, so the model is undertrained, not converged.

Validation (500 synthetic boards, after totals DP), by epoch.
Exact was 0/500 at every epoch and decline was 100 percent at every
epoch.

| Epoch | Mean corrections | Per-point | Occupied | Empty | Sign flips |
| --- | --- | --- | --- | --- | --- |
| 1 | 13.67 | 46.9% | 2.7% | 93.4% | 114 |
| 2 | 12.10 | 53.4% | 28.0% | 80.2% | 1052 |
| 3 | 11.02 | 57.9% | 36.2% | 80.9% | 983 |
| 4 | 10.97 | 58.1% | 38.4% | 78.9% | 981 |
| 5 | 10.80 | 58.8% | 40.1% | 78.5% | 946 |
| 6 | 10.56 | 59.7% | 49.2% | 70.8% | 1006 |
| 7 | 9.70 | 63.3% | 52.9% | 74.3% | 925 |
| 8 | 10.50 | 59.8% | 48.7% | 71.4% | 863 |
| 9 | 9.51 | 63.9% | 54.7% | 73.7% | 854 |

Checkpoint selection per pre-registration (lowest validation mean
corrections, tie broken by exact count): epoch 9, mean corrections
9.51, exact 0/500, per-point 63.9 percent.

Decline threshold: tau selected on validation only from the
registered grid as the smallest value with zero confident-wrong.
Tau 0.6 already had zero confident-wrong on validation, so tau is
0.6, applied unchanged to synthetic test and expanded94
(development-set). That zero is trivial: decline was 100 percent
on validation, so no board was ever confident.

## Held-out synthetic test (600 boards, identical boards both models)

After the same totals DP for both models. Exact means all 24 points
plus both bar counts.

| Metric | Whole-board epoch 9 | v14 |
| --- | --- | --- |
| Exact | 0/600 | 180/600 |
| Raw argmax exact | 0/600 | 55/600 |
| Per-point | 63.5% | 92.9% |
| Raw per-point | 61.6% | 90.8% |
| Occupied accuracy | 53.8% | 88.3% |
| Empty accuracy | 73.7% | 97.8% |
| Mean corrections | 9.62 | 2.21 |
| Sign flips | 1053 | 378 |
| Bar nonzero correct | 46/543 | 248/543 |
| Bar empty to occupied | 15 | 16 |
| Decline at tau 0.6 | 100% | 98% |
| Confident-wrong at tau 0.6 | 0 | 5 |

Global-context ablation (zeroing the global projection at inference
only, synthetic test): exact 0/600, per-point 58.0 percent,
occupied 47.3 percent, empty 69.4 percent, mean corrections 10.92,
sign flips 1267, decline 100 percent, confident-wrong 0. The global
vector helps (per-point 63.5 versus 58.0 percent, corrections 9.62
versus 10.92), but inference-time zeroing is off-distribution, so
this only shows the trained model uses the global path, not how
much a model trained without it would lose.

## Expanded94 (development-set, 94 frames, 14 sources)

Development-set check only, not held out. Identical corners, sign
rule, and bar DP as iter17 eval for both models.

Manual corners, expanded94 (development-set):

| Metric | Whole-board epoch 9 | v14 |
| --- | --- | --- |
| Exact | 0/94 | 11/94 |
| Per-point | 64.8% | 81.4% |
| Occupied accuracy | 53.3% | 67.4% |
| Empty accuracy | 76.9% | 96.0% |
| Mean corrections | 8.66 | 4.57 |
| Sign flips | 98 | 66 |
| Bar nonzero correct | 1/19 | 8/19 |
| Bar empty to occupied | 3 | 0 |
| Macro per-point | 62.4% | 78.3% |
| Macro occupied | 49.5% | 63.7% |
| LOSO macro per-point range | 60.9% to 63.8% | 76.9% to 79.7% |
| LOSO macro occupied range | 47.7% to 51.7% | 61.2% to 65.7% |
| Decline at tau 0.6 | 100% | 100% |
| Confident-wrong at tau 0.6 | 0 | 0 |

Auto corners, expanded94 (development-set):

| Metric | Whole-board epoch 9 | v14 |
| --- | --- | --- |
| Exact | 0/94 | 11/94 |
| Per-point | 58.9% | 78.4% |
| Occupied accuracy | 46.8% | 65.7% |
| Empty accuracy | 71.5% | 91.7% |
| Mean corrections | 10.09 | 5.28 |
| Sign flips | 125 | 65 |
| Bar nonzero correct | 1/19 | 10/19 |
| Bar empty to occupied | 2 | 0 |
| Macro per-point | 55.7% | 74.8% |
| Macro occupied | 40.2% | 60.0% |
| LOSO macro per-point range | 54.4% to 56.7% | 73.1% to 76.2% |
| LOSO macro occupied range | 38.0% to 42.4% | 57.2% to 62.4% |
| Decline at tau 0.6 | 100% | 100% |
| Confident-wrong at tau 0.6 | 0 | 0 |

Reference v14 numbers supplied with the task, not rescored here:
expanded94 auto exact 11/94 (development-set), matching the v14
auto row above; all221 auto exact 21/221, per-point 76.6 percent,
decline 100 percent, confident-wrong 0. All221 was not scored in
this track and no claim is made from it.

## Guardrail (pre-registered, applied exactly)

1. Expanded94 auto exact at least 11/94 (development-set):
   FAIL. Whole-board scored 0/94.
2. Synthetic test confident-wrong equals 0 at selected tau (0.6):
   PASS, but only because decline is 100 percent. No board is ever
   accepted, so this leg carries no useful signal at this quality.
3. Decline mechanism present (per-point confidence, board decline
   below tau, mandatory review retained): PASS.

Adoption requires all three. Verdict: REJECTED. v14 remains the
candidate. This is a negative feasibility result for the bounded
version of the family, with the diagnosis below. It is not evidence
that a whole-board model cannot work at larger scale.

## Diagnosis

- Severely undertrained. About 713 Adam steps on 7,000 boards,
  train augmented point accuracy 56.1 percent at epoch 9, validation
  still improving at the end (corrections 13.67 to 9.51 over 9
  epochs). The model has not converged; capacity conclusions would
  be premature.
- Resolution was cut hard for CPU timing. The registered design was
  152x127 input; the trained model saw 76x64 with a feature cell of
  8 original pixels, so a checker is only about 3 feature cells
  wide and stack heights must be read from very coarse samples.
  Empty accuracy (73.7 percent synthetic, 71.5 percent expanded94
  auto, development-set) is far below v14 (97.8 and 91.7 percent),
  which points at basic occupancy detection failing, not only
  counting or color identity.
- Color identity is still weak: 1053 sign flips on the synthetic
  test versus 378 for v14, and 125 versus 65 on expanded94 auto
  (development-set). The global vector helps (ablation above) but
  does not fix sign assignment at this training scale.
- Bar reading is near absent: 46/543 nonzero bar strips correct on
  synthetic test and 1/19 on expanded94 (development-set), versus
  248/543 and 10/19 for v14.
- The decline mechanism is present but degenerate: 100 percent
  decline everywhere, so confident-wrong is 0 by construction and
  the model would send every board to review with about 9 to 10
  corrections needed. That is safe but useless.

## What would make it competitive

In rough order of expected value:

1. Train properly: a real framework on GPU, tens of thousands of
   fresh synthetic boards, and an order of magnitude more optimizer
   steps, with the validation curve run to convergence. The current
   gap (synthetic per-point 63.5 versus 92.9 percent, exact 0 versus
   180/600) is mostly a training-budget gap until proven otherwise.
2. Restore resolution: 2x2 downsample to about 152x127 as originally
   registered, wider trunk (the pre-amendment 20/40/56 or larger),
   and denser sampling along each point, so occupancy and stack
   height are readable.
3. Distill or initialize from v14: pretrain the trunk, or add a
   distillation loss matching v14 strip distributions on synthetic
   boards, so the whole-board model starts from v14-level local
   reading and only has to learn what global context adds.
4. Strengthen the global mechanism: attention from each point head
   to board-wide features, or explicit per-color prototype vectors
   estimated from the board, instead of one pooled 48-dim vector,
   since sign flips are the signature failure global context was
   meant to fix.
5. Re-run the same pre-registered guardrail unchanged (expanded94
   auto exact at least 11/94, development-set; synthetic
   confident-wrong 0 at a validation-selected tau; decline plus
   mandatory review), and require decline well below 100 percent
   before treating the confident-wrong leg as meaningful. Keep
   pristine22 and all221 unscored until a candidate passes on
   development data.
