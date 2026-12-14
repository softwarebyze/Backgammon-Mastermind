# V18 pre-registration (iteration 18 track 1, written before candidate training or selection evaluation)

Context: candidate v14 is point head G36e1a10
(iter14-train/model_v14_candidateG36e1a10.npz) plus bar head
F2e2a275 frozen byte-equal plus bar DP gamma 2.0 plus bar margin
tau 0.55, decline 0.6, temperature 1.12. Coordinator cells (not
re-evaluated here): all221 auto exact 21/221, per-point 76.6
percent, corrections 5.79, occupied 62.4 percent, decline 100
percent, confident-wrong 0. Expanded94 is a development-set; every
expanded94 number in this worker is a development-set number and
is flagged as such. Expanded94 auto for v14 (development-set):
exact 11/94. Warm-start fine-tuning plateaued in iterations 15 to
17, all rejected on exact fragility or sub-bar gains. This track
is the bigger change: a from-scratch, much larger capacity strip
CNN, more synthetic boards than the v14 run, and an easy to hard
curriculum. No push, no merge, no checkpoint, label, or manifest
edits. Work only in iter18-train. Downloaded frames are local
evaluation data only, never committed. No real labels in
training. Mandatory human review retained. Synthetic numbers are
not real-photo accuracy. No em dashes.

Diagnosis used qualitatively only (iter17 pristine32 diagnosis,
read-only there, not trained on here, no pristine label used):
negative or dark occupied accuracy 13.7 percent versus positive
38.0 percent, occupied-to-empty dominant, sign flips including
hue-only separation, low stacks vanish. Japan remains
sign-ambiguous and excluded from sign-sensitive design; no
tan-field black-versus-red glossy family is added. Cyprus sign was
verified in iteration 16, so a generic close-luminance
hue-separated dark pair family is allowed.

## Architecture, fixed now

Point head from scratch, random He init, seed 18190, no warm
start and no alpha blending toward v14 (shapes differ). Strip CNN
as v14 in structure (3x3 conv stride (1,2), zoned width pooling
left max, center max, center mean, right max, 1D convs along
height, flatten, hidden, 17 logits) with much larger capacity:
C1 32 (v14: 20), C2 48 (v14: 28), C3 48 (v14: 28), plus one
extra 1D conv layer cw3b 48 to 48 kernel 3 along height (height
receptive field 7 rows versus 5), hidden 192 (v14: 112). Point
parameters 294,817 versus v14 99,529, about 3.0x. New point keys
cw3b and cb3b are saved as point_cw3b and point_cb3b; inference
dispatches on their presence, so v14 files still load through the
same module. Bar head is the old architecture and is frozen
byte-equal from F2e2a275 in every candidate, verified per array
and by array hash in the saved files. Bar strips are excluded
from point training. CPU only, render workers 2, BLAS threads
capped at 2, batch 20 rows (520 strips), bounded runtime aiming
under about 90 minutes. Renderer and training code copied from
iter17-train/sim-prototype-v17 to sim-prototype-v18 and edited
only in the copy; prior files are not modified.

Loss retained from v17: label smoothing 0.02, sign-group lambda
0.9, empty-group lambda 0.3, focal factor (1 minus p_true) to the
0.5, dropout 0.10 on hidden, Adam (0.9, 0.999), weight decay
1e-4 in gradients as in the copied backward pass, height weights
empty 1.0, h1 3.4, h2 4.0, h3 4.2, h4 and above 4.4, tray
occupied 1.5, auto_jitter tall boost 2.0 for height at least 4
and 1.5 for height 3, board geometric-mean term lambda_geo 36 in
all phases. Class weights from phase A labels by the copied
class_weights_for, reused in all phases. Order and dropout rng
seed 18191, same stream across phases.

## Curriculum and data, fixed now

Fresh synthetic boards in every phase, no real labels. Total
unique boards 5,600 and training rows 8,500, versus the v14 run
at 1,550 unique boards and 2,650 rows. Total row-passes 14,200.

Phase A, easy: 1,400 boards, variants id plus auto_jitter, 2,800
rows, seed0 981000, original position sampler, 1 epoch, lr
0.0022. Themes 72: classic 24, hue-augmented 24 (seed 1818181),
real-board 24 (rng seed 18100). Mix clean/mild 0.55, train/mild
0.25, tilt/mild 0.10, clean/registration 0.10.

Phase B, main: 2,000 boards, position sampler 40 percent
original plus 60 percent height-balanced (as v17), 2 epochs, lr
0.0016 then 0.0011. Themes 180 as v17 with fresh seeds and half
the hard17 share replaced by hard18: classic 12, augmented 12
(seed 1818182), saturated 12 (seed 1828282), real 36, hard pairs
18, Malta/Oslo 9 (rng seed 18101), close-pair 18 (3 per family,
seed 181001), Gibraltar-like 9 (seed 181002), London-like 12
(seed 181003), shadow 12 (seed 181004), hard17 15 (seed 181005),
hard18 15 (seed 181006). Chunk B1: 1,000 boards id plus
auto_jitter, 2,000 rows, seed0 982000. Chunk B2: 1,000 boards
auto_jitter only, 1,000 rows, seed0 983000. Both chunks use the
v17 main mix: train/mild 0.40, clean/mild 0.15, tilt/mild 0.15,
dim/shadow_mild 0.06, clean/shadow_mild 0.04, hand/mild 0.05,
overlap/mild 0.05, clean/registration 0.05, tilt/registration
0.05. Snapshot B is saved at the end of phase B.

Phase C, hard: 2,200 boards, 2 epochs, lr 0.0007 then 0.00035.
Themes 188: hard17 40 (seed 181104), hard18 40 (seed 181106),
close-pair 36 (6 per family, seed 181101), shadow 24 (seed
181105), Gibraltar-like 12 (seed 181102), London-like 12 (seed
181103), real-board 12, hard pairs 12 (rng seed 18102 for the
last two). Chunk C1: 1,700 boards auto_jitter only, 1,700 rows,
seed0 984000, mix clean/mild 0.35, train/mild 0.30,
dim/shadow_mild 0.20, tilt/mild 0.15. Chunk C2: 500 boards id
plus auto_jitter, 1,000 rows, seed0 985000, mix clean/mild 0.50,
train/mild 0.30, tilt/mild 0.20. Position sampler: 60 percent
low-stack sampler (6 to 9 occupied points per side, heights
mostly 1 to 3, low stacks emphasized because they vanish) plus
40 percent height-balanced. Teacher-exact replay in phase C
only, standard v17 factors (jitter exact 6.0, near 2.5; id exact
3.0, near 1.5; other 1.0), teacher is v14 evaluated on the
synthetic phase C rows only; no real label enters. Snapshots C1
and C2 are saved at the ends of phase C epochs 1 and 2. An
exponential moving average of point weights, decay 0.995 per
optimizer step during phase C only, initialized at phase C start
weights, is saved as candidate EMA after phase C epoch 2.

Hard18 themes, make_hard18_themes in the v18 renderer copy,
generic jittered palettes, positive always the higher-luminance
set by construction, five families in rotation: (a) dark
saturated field and points, cream positive versus near-black
negative that is low contrast against the points; (b) cream
field, white positive versus red negative on red and black
points, so the negative set vanishes on matching points; (c)
charcoal field, red and white points, black versus maroon
close-luminance hue-only pair, luminance gap 3 to 18; (d)
cream-on-cream field and points, cream positive close to the
field versus brown-red negative; (e) dark blue-green field and
points, pale positive versus very dark saturated negative close
to the field. No Japan-like tan black-versus-red family.

Four candidates only: B, C1, C2, EMA. No other snapshots,
seeds, widths, learning rates, or variants will be evaluated for
selection; anything else is post-hoc and flagged as such.

## Selection, fixed now

ONLY held-out synthetic with fresh seeds plus expanded94 macro
and leave-one-source-out (LOSO). Expanded94 is a development-set
and every expanded94 number is flagged development-set.
Honest, pristine, and all221 cells are NOT spent by this worker:
pristine32, pristine20, pristine38, new sources, and all221 are
never evaluated, tuned on, or used for selection here. Synthetic
sets, original position sampler, id and auto_jitter variants,
same sizes and mixes as v17 selection with fresh board and theme
seeds:
- General: 400 boards, seed0 1810900, held-out classic plus real,
  hard, Malta/Oslo themes, clean/mild 0.7, train/mild 0.3.
- Close-pair: 240 boards (40 per family), seed0 1811900 plus 1000
  per family, close themes seed 845003 disjoint from training,
  clean/mild 0.7, train/mild 0.3.
- Shadow: 160 boards, seed0 1812900, shadow themes seed 845102
  disjoint from training, dim/shadow_mild 0.5, train/shadow_mild
  0.3, clean/shadow_mild 0.2.
- Gibraltar-like: 80 boards, seed0 1813900, themes seed 845103.
  London-like: 80 boards, seed0 1814900, themes seed 845104.
  Gibraltar plus London plus shadow pooled as targeted (320).
- Hard17: 160 boards, seed0 1815900, hard17 themes seed 845105
  disjoint from training themes, clean/mild 0.5, train/mild 0.3,
  dim/shadow_mild 0.2.
- Hard18: 160 boards, seed0 1816900, hard18 themes seed 845106
  disjoint from training themes, clean/mild 0.5, train/mild 0.3,
  dim/shadow_mild 0.2.
Synthetic reporting as v17: raw per-point, empty, occupied,
positive and negative occupied, sign flips, occupied-to-empty,
wrong-height same-sign, height slices, raw board exact count,
raw mean point corrections, synthetic confident-wrong count (raw
board not exact and minimum chosen point probability after
temperature 1.12 at least 0.6), pooled over general, close-pair,
targeted, hard17, and hard18, both variants. Baseline v14 is
measured on the identical sets in this run; expanded94 baseline
is measured in this run (development-set).

## Adoption bar, fixed now

All versus the v14 baseline measured on the same selection sets
in this run unless stated. A candidate is adoptable only if
every guardrail passes:
- Expanded94 auto exact at least 11/94 (exact guardrail,
  development-set). This is stricter than the v17 bar of 10/94;
  trading an exact board for sub-bar gains is not accepted here.
- Expanded94 manual exact at least 10/94 (development-set).
- Decline 100 percent and confident-wrong 0 on expanded94 auto
  and manual (development-set).
- Synthetic confident-wrong pooled at most same-set v14 baseline
  plus 2 (relative cap versus same-set v14).
- Bar head frozen byte-equal to F2e2a275 in the saved file,
  verified per array.
- Synthetic hard pooled (hard17 plus hard18) auto_jitter
  occupied strictly above baseline; the hard-theme lever must
  move its matched synthetic sets.
- Synthetic no-regression bands: general auto_jitter per-point
  at least baseline minus 0.003, shadow auto_jitter occupied at
  least baseline minus 0.005, close-pair auto_jitter occupied at
  least baseline minus 0.005, targeted pooled auto_jitter
  per-point at least baseline minus 0.003.
- Synthetic exact bands: general auto_jitter raw exact at least
  baseline minus 3; close-pair, shadow, hard17, and hard18 each
  at least baseline minus 2.
- Expanded94 auto macro per-point and macro occupied at least
  baseline minus 0.002 (development-set); expanded94 auto
  occupied at least baseline minus 0.002 and empty at least 90.6
  percent (development-set); synthetic general auto_jitter empty
  no more than 0.5 points below baseline.

Ranking score among guardrail-passing candidates, fixed now:
0.25 times expanded94 auto macro occupied (development-set)
plus 0.15 times expanded94 auto macro per-point
(development-set) plus 0.20 times synthetic hard pooled
auto_jitter occupied plus 0.15 times synthetic shadow
auto_jitter occupied plus 0.10 times synthetic general
auto_jitter per-point plus 0.15 times synthetic close-pair
auto_jitter occupied. Recommend adopting the best ranked
guardrail-passing candidate only if its score exceeds the v14
baseline score by at least 0.0015. Otherwise recommend rejecting
all and keeping v14, stated plainly. A development-set or
synthetic gain alone is not a real-photo accuracy claim;
coordinator honest cells (all221, pristine) remain the final
adoption check and are not run by this worker.

A smoke test on reduced board counts is permitted before the
registered run to check code paths; smoke outputs are deleted,
no hyperparameter or design choice may change after the smoke
test except bug fixes that restore the registered design, and
smoke numbers play no part in selection.
