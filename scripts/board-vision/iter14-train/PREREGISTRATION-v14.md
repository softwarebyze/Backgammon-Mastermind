# V14 pre-registration (iteration 14, train worker, written before candidate training or selection evaluation)

Context: adopted candidate v13 is point head B1e2a20
(iter13-train/model_v13_candidateB1e2a20.npz, sha256
a34fbb7cfe68b66d4c9f07adc319780f85a11c73a7eea8dda73df5478ac07676)
plus bar head F2e2a275 plus single-observation bar DP gamma 2.0
plus bar margin decline tau 0.55. Coordinator cells: all221 auto
exact 21/221, per-point 76.4 percent, corrections 5.83, occupied
62.1 percent, bar nonzero 17/50, bar empty false positives 6,
decline 100 percent, confident-wrong 0. Expanded94 is partly
development-set; every expanded94 number in this worker is a
development-set number and is flagged as such. Expanded94 auto
for v13 (development-set): exact 11/94, per-point 78.2 percent,
occupied 65.4 percent, macro per-point 74.4, macro occupied 59.4.
Pristine38 first eval with the prior candidate (coordinator):
manual exact 1/38, per-point 69.4 percent, occupied 50.5 percent;
auto exact 0/38, per-point 68.1 percent. Pristine38 and any new
iter14 sources stay OUT of training and selection in this worker:
no pristine, unseen, additions, tilted, all196, all221, or new
data is evaluated, tuned on, or used for selection here. Honest
cells are not spent by this worker under any outcome.

Weak spots named by the coordinator: shadow and low-contrast
occupied accuracy (Turkish blue-black shadow, FM dark wood),
diagonal corners (corner work is a separate worker, not this
one), and a board-level loss that was near inert in v13 because
mean soft-exact P was about 0.007, so lambda times P was tiny
next to per-strip cross-entropy. Mandatory human review is
retained in every configuration. Decline threshold 0.6,
temperature 1.12, bar margin tau 0.55 retained as a decline gate
only (it does not change predictions). Downloaded frames are
local evaluation data only, never committed. No real labels are
used in training. No push, no checkpoint, label, manifest, or PR
body edits by this worker. Synthetic numbers are not real-photo
accuracy.

Question: can shadow and low-contrast occupied accuracy rise
while exact boards survive, using only these levers: shadow and
low-contrast renderer themes plus a cast-shadow style,
occupied-height emphasis, and a board-level loss at geometric
mean scale with lambda in the tens, warm started from v13 at the
v13 low learning rate with alpha blending toward v13?

Design, fixed now. Warm start point head from v13 B1e2a20. Bar
head frozen byte-equal from F2e2a275 in every candidate, verified
by per-array equality and array hash in the saved files; there
is no synthetic reason to move the bar head, since this worker
changes point-strip appearance only. Architecture unchanged. Bar
strips excluded from point training. Workers 2, BLAS threads
capped at 2, bounded CPU, no GPU. Renderer copied from
iter13-train/sim-prototype-v13 to sim-prototype-v14 and edited
only in the copy; iter13 files are not modified.

Base loss retained from v13 for comparability except the
occupied-height emphasis below: sign-group lambda 0.7 on
occupied point strips, empty-group lambda 0.3, focal factor
(1 minus p_true) to the 0.5, label smoothing 0.02, dropout
0.10, Adam, teacher-exact replay weighted toward auto_jitter
rows with teacher v13 (jitter exact factor 6.0, near-exact 2.5;
id exact 3.0, near-exact 1.5; other 1.0). Learning rate epoch 1
0.00012, epoch 2 0.00008, two epochs, as in v13.

New levers, fixed now:

1. Shadow and low-contrast themes, generic only, never copied
   from any labeled frame. make_shadow_themes draws four
   families in rotation with caller seeds, positive always the
   lighter checker set:
   (a) Turkish-like blue-black shadow: dark navy field
   (luminance about 25 to 60), deep blue and near-black blue
   point triangles, blue positive checkers (luminance about 55
   to 95) versus black or blue-black negative (about 15 to 45),
   luminance gap about 18 to 50.
   (b) FM-like dark wood: dark brown wood field (luminance
   about 35 to 70), brown point triangles close to the field,
   muted cream or tan positive (about 130 to 185) versus dark
   brown or black negative (about 25 to 60) close to the point
   and field colors.
   (c) Low-contrast grey-brown: mid grey-brown field, positive
   and negative both mid luminance with gap about 15 to 40.
   (d) Shadow red-black: dark field, muted red positive versus
   black negative, red point triangles.
2. Cast-shadow style mode "shadow" in sample_style: mild
   geometry, plus stronger drop shadows (shadow_len about 6 to
   12, shadow_alpha about 110 to 170, stack_shade about 0.25 to
   0.45), a diagonal soft cast-shadow band across the board
   (darkening factor down to about 0.45 to 0.70 on the shadowed
   side, soft edge), contrast compression toward the board mean
   (factor about 0.65 to 0.85), and an extra brightness scale
   about 0.70 to 0.95. Non-shadow modes render exactly as
   before apart from fresh seeds.
3. Occupied-height emphasis: height weights empty 1.0, h1 2.6,
   h2 3.6, h3 3.8, h4 and above 4.4, tray occupied 1.5 (v13:
   1.0, 2.2, 3.0, 3.0, 3.6, 1.5); auto_jitter tall boost factor
   2.0 for height at least 4 and 1.5 for height 3 (v13: 1.8 and
   1.35); position sampler 40 percent original plus 60 percent
   height-balanced (v13: 50/50); tall chunk retained.
4. Board-level loss at geometric-mean scale. Batches are grouped
   by board row (20 rows x 26 point+tray strips). For each row,
   G is the geometric mean of p_true over the 24 point strips,
   G = exp(mean log p_true). Board loss is lambda_geo times
   (1 minus G); its gradient wrt point-strip logits is
   lambda_geo times G divided by 24 times (p minus onehot_true),
   added to the base gradient before the same per-strip weight
   normalization as v13. Tray strips get no board term. With G
   typically about 0.7, lambda_geo 12 gives a per-strip board
   gradient coefficient of about 0.35 and lambda_geo 36 about
   1.05, comparable to per-strip cross-entropy, unlike the v13
   product form. Three variants, everything else identical, same
   data, same order seed: S0 lambda_geo 0 (shadow plus height
   emphasis only, ablation arm), G12 lambda_geo 12, G36
   lambda_geo 36.
5. Alpha blending toward v13 point weights: snapshots at epoch
   1 and epoch 2 for alpha 0.1, 0.2, 0.3 toward the trained
   weights. Eighteen candidates total: S0, G12, G36 crossed with
   e1, e2 crossed with a10, a20, a30. Alpha 0.4 and 0.5 are
   excluded in advance because exact fell off a cliff there in
   v13. No other alphas, epochs, lambdas, or variants will be
   evaluated for selection; anything else is post-hoc and
   flagged as such.

Training data, one shared synthetic set, order seed 14190,
position sampler as above except the tall chunk:

1. Main chunk: 1100 boards x2 variants (id, auto_jitter),
   seed0 891000. auto_jitter is the existing measured
   auto-corner affine warp, unchanged. Slice mix: train/mild
   0.35, clean/mild 0.15, tilt/mild 0.15, dim/shadow 0.10,
   clean/shadow 0.05, hand/mild 0.05, overlap/mild 0.05,
   clean/registration 0.05, tilt/registration 0.05. Themes of
   180: classic 18, hue-augmented 12, saturated 12, real-board
   36, hard pairs 18, Malta/Oslo 9, close-pair 18 (3 per
   family, theme seed 141001), Gibraltar-like 9 (theme seed
   141002), London-like 9 (theme seed 141003), shadow 39
   (theme seed 141004).
2. Shadow chunk: 150 boards, auto_jitter only, shadow themes
   (theme seed 141104), slice mix dim/shadow 0.5, train/shadow
   0.3, clean/shadow 0.2, seed0 892000.
3. Tall chunk: 150 boards, auto_jitter only, main theme list,
   slice mix train/mild 0.5, clean/mild 0.3, tilt/mild 0.2,
   seed0 893000, tall-stack position sampler as in v13.
4. Targeted chunk: 150 boards, auto_jitter only, Gibraltar-like
   75 themes (seed 141102) plus London-like 75 themes (seed
   141103) in one list, slice mix clean/mild 0.5, tilt/mild
   0.5, seed0 894000.

Selection, fixed now: ONLY held-out synthetic with fresh seeds
plus expanded94 macro and leave-one-source-out (LOSO).
Expanded94 is partly development-set. Synthetic sets, original
position sampler, id and auto_jitter variants:
- General: 400 boards, seed0 1410900, held-out classic plus
  real, hard, and Malta/Oslo themes, clean/mild 0.7 and
  train/mild 0.3, as in v13.
- Close-pair: 240 boards (40 per family), seed0 1411900 plus
  1000 per family, close themes seed 545003 disjoint from
  training, clean/mild 0.7 and train/mild 0.3.
- Shadow: 160 boards, seed0 1412900, shadow themes seed 545102
  disjoint from training, dim/shadow 0.5, train/shadow 0.3,
  clean/shadow 0.2.
- Gibraltar-like: 80 boards, seed0 1413900, themes seed 545103
  disjoint from training, clean/mild 0.6 and train/mild 0.4.
  London-like: 80 boards, seed0 1414900, themes seed 545104
  disjoint from training, tilt/mild 0.7 and tilt/registration
  0.3. Gibraltar plus London plus shadow are also pooled as
  targeted (320 boards).
Synthetic reporting: raw per-point, empty, occupied, sign
flips, occupied-to-empty, wrong-height same-sign, height
slices, raw board exact count (all 24 point argmax correct),
raw mean point corrections, and synthetic confident-wrong
count, defined as boards whose raw read is not exact and whose
minimum chosen point probability after temperature 1.12 is at
least 0.6. Baseline v13 point head is measured on the same
synthetic sets in this run; expanded94 baseline is the v13
candidate file (point B1e2a20 plus F2e2a275 bar plus bar DP
gamma 2), measured in this run.

Guardrails for adoption, fixed now, all versus the v13 baseline
measured on the same selection sets in this run:
- Expanded94 auto exact at least 10/94 (hard guardrail,
  development-set). At least 11/94 preferred by ranking
  restriction below.
- Expanded94 manual exact at least 9/94 (development-set).
- Decline 100 percent and confident-wrong 0 on expanded94 auto
  and manual (development-set). The bar margin tau 0.55 gate
  can only add decline, so this is checked on the point decline
  definition as in v13.
- Synthetic exact not below baseline: general auto_jitter raw
  board exact count at least baseline, close-pair auto_jitter
  raw board exact count at least baseline, and shadow
  auto_jitter raw board exact count at least baseline minus 2
  (shadow exact is a low-count slice; the occupied condition
  below is the binding shadow test).
- Synthetic confident-wrong not above baseline: pooled over
  general, close-pair, and targeted sets, both variants.
- LOSO macro not below baseline: expanded94 auto macro
  per-point at least baseline and macro occupied at least
  baseline (macro is the mean over sources; LOSO range is
  reported for both). Development-set.
- Expanded94 auto empty accuracy at least 90.6 percent
  (development-set), and synthetic general auto_jitter empty
  no more than 0.5 points below baseline, synthetic general
  auto_jitter per-point no more than 0.3 points below baseline.

Ranking score among guardrail-passing candidates, fixed now:
0.30 times expanded94 auto macro occupied plus 0.20 times
expanded94 auto macro per-point plus 0.20 times synthetic
shadow auto_jitter occupied plus 0.15 times synthetic general
auto_jitter per-point plus 0.15 times synthetic close-pair
auto_jitter occupied. If any guardrail-passing candidate has
expanded94 auto exact at least 11/94 (development-set), ranking
is restricted to those; candidates at exactly 10/94 are
considered only if none reach 11/94, and that shortfall is
flagged. Recommend adopting the best ranked candidate only if
its score exceeds baseline by at least 0.0015, expanded94 auto
occupied is not below baseline (development-set), and synthetic
shadow auto_jitter occupied is above baseline. Otherwise
recommend rejecting all and keeping v13. If all candidates fail
the guardrail, that is reported plainly as a valid result. A
development-set or synthetic gain alone is not a real-photo
accuracy claim; coordinator honest cells remain the final
adoption check.

A smoke test on reduced board counts is permitted before the
registered run to check code paths; smoke outputs are deleted,
no hyperparameter or design choice may change after the smoke
test except bug fixes that restore the registered design, and
smoke numbers play no part in selection.
