# Iteration 21 train pre-registration (written before any iter21 scoring or training results)

Date: 2026-12-13. Worker scope: only
~/workspace/board-vision-sim-loop/iter21-train/. No repo, checkpoint,
manifest, label, PR, or other iteration directory edits. Never touch
~/workspace/bmm. Standalone code only, no cloned repo tooling.
Mandatory human review retained. Synthetic numbers are not real-photo
accuracy and are labeled synthetic everywhere. Expanded94 is a
development set and every expanded94 number is flagged
development-set. No em dashes.

Candidate entering: v14 = point head G36e1a10
(iter14-train/model_v14_candidateG36e1a10.npz) plus bar head
F2e2a275 frozen byte-equal (array sha256 prefix 287be1e4) plus bar
DP gamma 2.0 plus bar margin tau 0.55, decline threshold 0.6,
temperature 1.12. Known cells, not re-scored here: all221 auto
exact 21/221, per-point 76.6 percent, corrections 5.79, occupied
62.4 percent, bar nonzero 17/50 FP 6, decline 100 percent,
confident-wrong 0. Expanded94 development-set v14 auto exact
11/94. All221 and pristine sets are honest-check only and spent;
they are never scored, tuned on, or selected on in this worker.
Blue-gray sources 4UruOwdoyu8 and B7O7UitabM0 are honest-check
only and are never trained on or used to pick the mix. No real
labels in training. Design source: iter20 diagnosis
midlum_positive_dark_pair fix spec, adopted as written below.

## Family definition, fixed now (midlum_positive_dark_pair)

Implemented as make_midlum_positive_dark_pair_themes(n, seed) in a
standalone copy of the iter19 renderer (sim-prototype-v21/
prototype_v21.py), theme tuple format unchanged: (field, point_a,
point_b, frame, positive_checker, negative_checker, table),
positive always the higher-luminance set. Luminance is Rec. 601 Y.
Colors are built at target Y by bisection on HSV value.

Main variant, 70 percent of family themes:
- Positive checker hue category sampled blue 25 percent (hue
  0.58 to 0.68, saturation 0.15 to 0.55), blue-gray 20 percent
  (hue 0.55 to 0.65, saturation 0.15 to 0.35), slate 15 percent
  (hue 0.55 to 0.65, saturation 0.15 to 0.35), neutral gray
  15 percent (saturation 0.00 to 0.08), red 15 percent (hue
  -0.02 to 0.03, saturation 0.35 to 0.85), green 10 percent
  (hue 0.28 to 0.42, saturation 0.20 to 0.60).
- Positive Y 75 to 140, mass at 85 to 125: 70 percent uniform
  85 to 125, 15 percent uniform 75 to 85, 15 percent uniform
  125 to 140.
- Negative checker black, charcoal, or dark brown: hue 0.00 to
  0.12, saturation 0.00 to 0.45, Y 15 to 60, sampled so the
  luminance gap positive minus negative is 35 to 90 by
  construction. This is explicitly not hue_close_lum (gap under
  16) and not faint or translucent: standard mild style mode,
  normal outline and rings at standard material rates, no
  faint-edge style. The cue is relative luminance and point
  context.

Subvariant, 30 percent of family themes: white or cream positive
Y 190 to 250 (hue 0.06 to 0.14, saturation 0.00 to 0.14) versus
saturated dark red or burgundy negative Y 25 to 60 (hue -0.02 to
0.04, saturation 0.55 to 0.92), covering the white/red negative
collapse. Same field and point-match rules.

Fields: white or cream 60 percent (Y 225 to 252, saturation
0.00 to 0.18), navy 15 percent (hue 0.58 to 0.68, saturation
0.40 to 0.80, Y 25 to 70), grey 15 percent (saturation 0.00 to
0.10, Y 90 to 170), wood 10 percent (hue 0.05 to 0.12,
saturation 0.30 to 0.60, Y 90 to 160).

Points: 50 percent both point colors match the two checker sets
within RGB distance 0 to 25 (per-channel jitter up to 12, distance
checked, resampled until inside 25), 25 percent exactly one
matches (which one random, the other from a contrasting
red/cream/white/blue palette), 25 percent neither matches
(red/cream or white/blue point pairs). No point-distance
rejection applies to this family; the generic checker-pair sampler
is not used for it.

Slices for family rows, roughly 40/40/20: clean/mild 0.40,
train/mild 0.40, broadcast/mild 0.20. Broadcast is a new slice in
the renderer copy: downscale to 50 to 75 percent and back up,
chroma-heavy JPEG quality 30 to 60 with 4:2:0 subsampling, slight
blur 0.3 to 0.9, noise 2 to 6, brightness 0.90 to 1.05, warp
0 to 4. Family themes per training run: 48, seed 211109. Held-out
family themes: 48, seed 2120107, disjoint from training themes.

Sampler guard: before training each arm, log the positive-Y
histogram over the arm training theme pools weighted by chunk
rows (expected row share, since theme assignment per board is
uniform random inside gen_mix) and assert at least 4 percent of
training rows have positive Y under 140 with a dark negative
(negative Y at most 60). The family main-variant row count is
also logged exactly. If the assert fails the arm is invalid and
reported as such, not retuned.

## Training plan and arms, fixed now

Warm start point head from v14 G36e1a10, teacher for exact replay
is v14, bar head frozen byte-equal from F2e2a275 in every
candidate, verified per array and by array hash in saved files.
Architecture unchanged. Bar strips excluded from point training.
CPU only, render workers 2, BLAS threads capped at 2. Renderer
copied from iter19-train/sim-prototype-v19 to sim-prototype-v21
and edited only in the copy; training code adapted from iter17
warm-start recipe. Loss unchanged from the v14 recipe lineage as
registered in iter17 (no occupied-to-empty penalty in this first
test, per diagnosis spec): sign-group lambda 0.9, empty-group
lambda 0.3, focal factor (1 minus p_true) to the 0.5, label
smoothing 0.02, dropout 0.10, Adam, height weights empty 1.0,
h1 3.4, h2 4.0, h3 4.2, h4 and above 4.4, tray occupied 1.5,
auto_jitter tall boost 2.0 for height at least 4 and 1.5 for
height 3, position sampler 40 percent original plus 60 percent
height-balanced, tall chunk tall-stack sampler, lambda_geo 36,
standard teacher replay (jitter exact 6.0, near 2.5; id exact
3.0, near 1.5). Schedule 2 epochs, learning rates epoch 1
0.00008, epoch 2 0.00005. Order seed 21190, same for every arm.
Control strip mix only: main id plus auto_jitter, chunks
auto_jitter only.

Total 2000 rows per arm, identical except the hard chunk:
- Main 750 boards id plus auto_jitter, 1500 rows, seed0 981000.
  Main themes 180 as iter17: classic 12, hue-augmented 12 (seed
  2118181), saturated 12 (seed 2128282), real-board 36, hard
  pairs 18, Malta/Oslo 9 (rng seed 21100), close-pair 18 (seed
  211001), Gibraltar-like 9 (seed 211002), London-like 12 (seed
  211003), shadow 12 (seed 211004), hard17 30 (seed 211005).
  Main slice mix as iter17: train/mild 0.40, clean/mild 0.15,
  tilt/mild 0.15, dim/shadow_mild 0.06, clean/shadow_mild 0.04,
  hand/mild 0.05, overlap/mild 0.05, clean/registration 0.05,
  tilt/registration 0.05.
- Hard chunk 200 auto_jitter rows total in every arm (inside the
  existing hard cap, family replaces share, never added on top),
  slices clean/mild 0.5, train/mild 0.3, dim/shadow_mild 0.2
  for non-family hard rows. Base hard composition: hard17 plus
  hard18 pooled themes (24 plus 24 themes, seeds 211104 and
  211106) 120 rows seed0 982000, hue_close_lum palette themes
  (24 themes, seed 211107, palette maker copied from the iter18
  renderer families, mild style) 40 rows seed0 982100,
  low_contrast_low_stacks palette themes (24 themes, seed
  211108, same source, mild style) 40 rows seed0 982200.
- Shadow chunk 100 auto_jitter rows, shadow themes seed 211105,
  dim/shadow_mild 0.5, train/shadow_mild 0.3,
  clean/shadow_mild 0.2, seed0 983000.
- Tall chunk 100 auto_jitter rows, main themes, train/mild 0.5,
  clean/mild 0.3, tilt/mild 0.2, seed0 984000.
- Targeted chunk 100 auto_jitter rows, Gibraltar-like seed
  211102 plus London-like seed 211103, clean/mild 0.5,
  tilt/mild 0.5, seed0 985000.

Arms, family share of total rows, replacing hue_close_lum and
low_contrast_low_stacks share first:
- M4: family 80 rows (4 percent of 2000), replacing all 40
  hue_close_lum rows and all 40 low_contrast rows. Hard chunk:
  pooled hard17/hard18 120 rows plus family 80 rows.
- M6: family 120 rows (6 percent of 2000), replacing all 40
  hue_close_lum rows, all 40 low_contrast rows, and 40 pooled
  hard17/hard18 rows. Hard chunk: pooled 80 rows plus family
  120 rows.
Family rows seed0 982300, slices clean/mild 0.40, train/mild
0.40, broadcast/mild 0.20, family themes seed 211109, same
family rows are a prefix-consistent set across arms only in
theme pool; board seeds are shared seed0 so M4 family boards are
the first boards of the M6 family generation at the same mix
proportions as gen_mix allocates. No other shares, lambdas,
learning rates, or variants are adoptable.

Candidates: 12 total. Each arm crossed with epoch snapshots 1
and 2 crossed with alpha blending toward v14 point weights,
alpha toward trained 0.02, 0.05, 0.10: M4e1a02, M4e1a05,
M4e1a10, M4e2a02, M4e2a05, M4e2a10, M6e1a02, M6e1a05, M6e1a10,
M6e2a02, M6e2a05, M6e2a10. Baseline v14 measured on identical
selection sets in the same run; v14 baseline reproduction on the
selection sets is verified and reported (expanded94
development-set exact and synthetic cells) before any candidate
is judged against it. Anything else evaluated is diagnostic only
and flagged as such, never adoptable here.

## Selection sets, fixed now

Selection ONLY on fresh-seed held-out synthetic plus expanded94
macro and leave-one-source-out (LOSO), development-set. No
all221, pristine, unseen, or honest-check cell is scored during
selection. Synthetic sets, original position sampler, id and
auto_jitter variants, sizes and mixes as iter19/iter20 selection,
fresh board seed0s disjoint from iter20 selection (2010900 to
2016900) and from all training seed0s above:
- General: 400 boards, seed0 2110900, held-out classic plus
  real, hard, Malta/Oslo themes, clean/mild 0.7, train/mild 0.3.
- Close-pair: 240 boards (40 per family), seed0 2111900 plus
  1000 per family index, close themes seed 2120003, clean/mild
  0.7, train/mild 0.3.
- Shadow: 160 boards, seed0 2112900, shadow themes seed
  2120102, dim/shadow_mild 0.5, train/shadow_mild 0.3,
  clean/shadow_mild 0.2.
- Gibraltar-like: 80 boards, seed0 2113900, themes seed
  2120103, clean/mild 0.6, train/mild 0.4. London-like: 80
  boards, seed0 2114900, themes seed 2120104, tilt/mild 0.7,
  tilt/registration 0.3. Targeted pooled is shadow plus
  Gibraltar plus London (320 boards).
- Hard17: 160 boards, seed0 2115900, hard17 themes seed
  2120105, clean/mild 0.5, train/mild 0.3, dim/shadow_mild 0.2.
  Hard18: 160 boards, seed0 2116900, hard18 themes seed
  2120106, same mix. Hard pooled is hard17 plus hard18 (320).
- Midlum family held-out: 240 boards, seed0 2117900, family
  themes seed 2120107 (48 themes, disjoint from training),
  slices clean/mild 0.40, train/mild 0.40, broadcast/mild 0.20,
  id and auto_jitter. Main-variant and white-subvariant theme
  subsets reported separately as synthetic diagnostics; the
  guardrail uses the pooled family slice.
Expanded94 auto and manual corners with macro and LOSO,
development-set, iter19/iter20 eval code path copied standalone.
Synthetic reporting as before: raw per-point, empty, occupied,
positive and negative occupied, sign flips, occupied-to-empty,
wrong-height same-sign, height slices, raw board exact count,
raw mean point corrections, synthetic confident-wrong count
(raw board not exact and minimum chosen point probability after
temperature 1.12 at least 0.6). Mean predicted borne-off on
synthetic boards with true borne-off 0 is reported as a named
metric for v14 and every candidate: DP decode (bar DP gamma
2.0, temperature 1.12, frozen bar head) on synthetic general
plus midlum auto_jitter rows, mean absolute predicted tray
count over sides whose true tray count is 0, with denominators.
It is reported, not a guardrail.

## Guardrails, fixed now (all versus same-run v14 baseline)

A candidate is eligible only if every guardrail passes:
- Expanded94 auto exact at least 11/94 (development-set).
- Expanded94 manual exact at least 10/94 (development-set).
- Decline 100 percent and confident-wrong 0 on expanded94 auto
  and manual (development-set).
- Synthetic confident-wrong pooled at most same-set v14
  baseline, pooled over general, close-pair, targeted, hard17,
  hard18, and midlum family sets, both variants.
- Bar head byte-equal to F2e2a275, verified per array and by
  array hash (sha256 prefix 287be1e4) in every saved candidate.
- Expanded94 auto macro per-point and macro occupied at least
  baseline minus 0.002 (development-set); expanded94 auto
  occupied at least baseline minus 0.002 and empty at least
  90.6 percent (development-set).
- Synthetic no-major-regression bands (auto_jitter): general
  per-point at least baseline minus 0.003, shadow occupied at
  least baseline minus 0.005, close-pair occupied at least
  baseline minus 0.005, targeted per-point at least baseline
  minus 0.003, hard pooled occupied at least baseline minus
  0.002, general empty at least baseline minus 0.005.
- Synthetic exact bands (auto_jitter raw exact): general at
  least baseline minus 3; close-pair, shadow, hard17, hard18
  each at least baseline minus 2.
- Fresh-seed held-out midlum family slice auto_jitter occupied
  accuracy strictly above v14 AND positive occupied accuracy
  strictly above v14 (synthetic).

## Selection and adoption rule, fixed now

Ranking score, same formula as iter20: 0.25 times expanded94
auto macro occupied (development-set) plus 0.15 times
expanded94 auto macro per-point (development-set) plus 0.20
times synthetic hard pooled auto_jitter occupied plus 0.15
times synthetic shadow auto_jitter occupied plus 0.10 times
synthetic general auto_jitter per-point plus 0.15 times
synthetic close-pair auto_jitter occupied. Pick at most ONE
candidate: the highest ranked guardrail-passing candidate, only
if its score exceeds same-run v14 by at least 0.0015. If none
pass, reject all, keep v14, and spend no honest cell. If one
passes, this worker does not honest-check it; the coordinator
runs one honest check on new pristine sources, and adoption
requires that check. Reject on exact loss even if family
occupied rises, per iter15 to iter19 lesson. A development-set
or synthetic gain alone is not a real-photo accuracy claim.

A smoke test on reduced board counts is permitted before the
registered run to check code paths; smoke outputs are deleted,
no hyperparameter or design choice may change after the smoke
test except bug fixes that restore the registered design, and
smoke numbers play no part in selection.

Correction note, 2026-12-13, before any candidate training or
candidate scoring: the first draft of this plan said main 800
boards and 1600 rows while also fixing total rows at 2000 and
family rows at 80 (4 percent) and 120 (6 percent); those numbers
sum to 2100, not 2000. The run was stopped during training-data
rendering, before any candidate was trained or scored and before
any candidate metric existed, and main is corrected to 750 boards
and 1500 rows so the registered total of 2000 rows and the 4 and
6 percent family shares hold exactly. Selection sets, seeds,
arms, guardrails, and score are unchanged. The v14 synthetic
baseline on the selection sets had been computed in the stopped
run; selection sets are identical in the rerun, so the baseline
is recomputed on the same sets in the same run as candidates.
