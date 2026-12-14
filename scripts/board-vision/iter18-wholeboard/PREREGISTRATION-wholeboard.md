# Iteration 18 track 2 pre-registration: whole-board context model

Written before any training or evaluation of this model family.
No push, no merge, no checkpoint, label, or manifest edits.
Mandatory human review retained. Downloaded frames local only,
never committed. No real hand labels in training. No pseudo-labels
in this track, so source disjointness is by construction: training
is synthetic only, rendered with the iter17 renderer
(iter17-train/sim-prototype-v17). Expanded94 is a development-set
and is flagged as such everywhere it appears. Pristine22 and
all221 are not scored, not trained on, and not claimed held out
by this track. Honest and pristine cells are not spent here.

## Question

Can a single whole-board model, reading the full rectified board
with global context (consistent checker color identity across the
board, totals awareness), match or beat the v14 per-strip reader
as a candidate family? This is a bounded family feasibility test,
CPU only, small CNN, numpy manual backprop (no torch in this
environment), about 90 minutes total.

## Model (fixed before training)

Input: rectified 360x270 board, crop x 8..312, y 8..262 (tray
excluded, matching the real-frame warp where the tray is blank
canvas), 2x2 block downsample to 152x127, per-board per-channel
standardization (128 + 45 * (x - mean) / max(std, 8), clipped,
scaled to about -1..1), same form as the strip model.

Trunk: conv 3x3 stride 2, 20 channels; conv 3x3 stride 2, 40
channels; depthwise 3x3 plus pointwise 1x1, 56 channels. Feature
map 38x32, one cell is 8 original pixels.

Per-point heads (shared): for each of 24 points, sample the
feature map at 8 positions along the point axis (base to tip) and
3 horizontal offsets (minus 3, 0, plus 3 feature cells, covering
neighbor point centers), project each position to 32 dims, flatten
to 256. Concatenate a 64-dim global context vector (projection of
2x2 quadrant mean pools plus global max pool of the feature map)
and a learned 8-dim per-point position embedding. Hidden 192,
output 17 signed-count classes (-8..8). The global vector is the
color-identity mechanism: every point head sees board-wide color
evidence, not only its strip.

Bar head: same sampling scheme along the bar column (9 vertical
positions across the center, 3 horizontal offsets), separate
projection, plus the same global vector, hidden 128, output one
signed 17-class bar distribution, assigned to strip 24 with its
mirror on strip 25, matching the v14 single-observation bar
convention and the same bar DP (gamma 2.0).

Totals awareness: auxiliary heads predict positive and negative
checker totals on points plus bar (0..15 each) from the global
vector plus mean point hidden state, trained with cross-entropy
weight 0.2. Decoding uses the same totals DP as v14 (each side at
most 15, borne off as slack, bar pair gamma 2.0).

Loss: point cross-entropy with label smoothing 0.02, per-point
weights empty 1.0, height 1: 2.5, height 2: 3.0, height 3+: 3.5,
sign/empty group auxiliary lambda 0.5; bar cross-entropy weight
0.3; totals auxiliary weight 0.2. Adam, batch 64, learning rate
1e-3 with step decay, weight decay 1e-4 on matrices. Augmentation
per batch: horizontal flip with label permutation (p 0.5), channel
gains, small integer translation up to 2 downsampled pixels.

## Data (fixed before training)

Training: synthetic only, up to 16000 unique rendered boards.
Renderer, slice/style mix proportions, and theme recipe follow
iter17 train (mixed themes recipe with fresh theme seeds
181001..181005, slice/style MIX proportions as iter17), positions
60 percent height-balanced sampler, 40 percent original sampler,
50 percent of boards get the measured auto-corner affine jitter
variant, 50 percent identity. No real frames, no hand labels, no
pseudo-labels.

Held-out synthetic validation: 600 boards, held-out theme recipe
(test themes plus real-board, hard-pair, Malta/Oslo theme tables,
fresh seeds), clean 70 / train 30, mild style, half auto-jitter,
original position sampler. Used only for checkpoint selection and
decline threshold selection.

Held-out synthetic test: 800 boards, same recipe, disjoint board
and theme seeds from validation and training. Scored once for the
selected checkpoint and once for v14 on identical boards. Exact
means all 24 points plus both bar counts after the same totals DP
for both models. Raw argmax metrics also reported.

Expanded94: development-set, scored for the selected checkpoint
and v14 with identical corners (manual and auto), sign rule, and
bar DP as iter17 eval. Macro per-source and leave-one-source-out
macro range reported. It is a development-set check, not held
out, and no pristine22 or all221 claim is made.

## Selection and decline (fixed before training)

Checkpoint selection: lowest validation mean corrections (wrong
strips among 26 after DP), tie broken by higher validation exact
count. Maximum 12 epochs, early stop after 4 epochs without
validation improvement, training time cap about 50 minutes.

Temperature 1.12 fixed, as v14, not refit. Per-point confidence is
the tempered probability of the DP-chosen class. Board decline if
minimum confidence over the 26 strips is below threshold tau.
Tau is selected on validation only, from the grid
0.6, 0.7, 0.8, 0.85, 0.9, 0.95, 0.98, as the smallest value with
zero confident-wrong boards on validation (confident-wrong: not
exact and minimum confidence at or above tau). If no grid value
achieves zero, tau is 0.98 and the guardrail is expected to fail.
Tau is then applied unchanged to synthetic test and expanded94
(development-set). Confident-wrong at tau 0.6 is also reported for
comparability with v14.

## Adoption guardrail (fixed before training)

Adopt as a candidate only if all hold:

1. Expanded94 auto exact at least 11/94 (development-set), the v14
   level.
2. Synthetic test confident-wrong equals 0 at the selected tau.
3. Decline mechanism present (per-point confidence, board decline
   below tau, mandatory review retained).

Otherwise v14 remains candidate and this track reports a negative
or partial feasibility result with diagnosis. Selection uses
held-out synthetic plus expanded94 macro/LOSO only
(development-set); honest and pristine cells are not spent.

## Amendment before training (CPU benchmark)

A matmul benchmark before any training measured about 1 GFLOPS
effective on this shared CPU, which makes the 152x127 input with
standard convolutions and 16000 boards too slow for the bounded
budget. Amended before training, guardrail and selection rules
unchanged: input crop x 8..312, y 8..264, 4x4 block downsample to
76x64; trunk conv 3x3 stride 2 with 24 channels, then two
depthwise-separable blocks (depthwise 3x3 plus pointwise) 24 to
48 and 48 to 64 channels, feature map 38x32 as before (one cell
is 8 original pixels, sampling coordinates unchanged); training
boards up to 9000 unique, maximum 6 epochs. All other architecture
details (sampling heads, global context, bar head, totals
auxiliary, loss, augmentation, decline, guardrail) unchanged.

## Second amendment before training (timing)

Full-size batch timing before training measured about 5.6 seconds
per batch of 64 for forward plus backward, too slow for 9000
boards times 6 epochs in the bounded budget. Amended before
training, guardrail and selection unchanged: channels 16, 32, 48;
sample projection 24; global vector 48; point hidden 160; bar
hidden 96; training boards up to 7000 unique; maximum 5 epochs;
validation 500 boards; synthetic test 600 boards; training wall
cap about 40 minutes, stopping after the current epoch if the cap
is exceeded, checkpoint selection among completed epochs.
