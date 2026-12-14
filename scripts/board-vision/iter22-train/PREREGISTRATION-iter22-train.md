# Iteration 22 train pre-registration (written before any iter22 scoring or training results)

Date: 2026-12-13. Worker scope: only
~/workspace/board-vision-sim-loop/iter22-train/. No repo, checkpoint,
manifest, label, PR, or other iteration directory edits. Never touch
~/workspace/bmm. Standalone code only, copied from iter21-train into
sim-prototype-v22 and edited only in the copy. Mandatory human
review retained. Decline flagging retained (decline threshold 0.6,
bar margin tau 0.55 as decline gate). Synthetic numbers are not
real-photo accuracy and are labeled synthetic everywhere.
Expanded94 is a development set and every expanded94 number is
flagged development-set. No em dashes.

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
labels in training.

## The one lever chosen, and why

Exactly one lever: (a) larger alpha/share for the same
midlum_positive_dark_pair family, as defined unchanged in
PREREGISTRATION-iter21-train.md (same theme maker, same main
variant 70 percent and white subvariant 30 percent, same field
and point-match rules, same clean/train/broadcast slices
40/40/20, same mild style, no faint-edge style). The
occupied-to-empty penalty lever (b) is explicitly NOT used in
this iteration: loss, lambdas, and height weights are unchanged
from iter21, so any movement is attributable to dose, not to a
new loss term that would confound the test and risk empty and
false-positive regressions.

Justification from iter21 results: at family share 4 and 6
percent with alpha 0.02, 0.05, 0.10 toward trained, synthetic
midlum positive occupied fell slightly in all 12 candidates
(55.4 to 55.8 percent synthetic versus v14 55.9 percent
synthetic) and synthetic midlum occupied tied or fell, while
the ranking score was best at the largest alpha tested
(M4e1a10). That pattern is consistent with the blend and share
being too weak to move the positive read at all, rather than
with a dose that was already sufficient and harmful on the
family slice itself. The registered test therefore raises dose
on both registered axes of lever (a) together, share and alpha,
which the task defines as one lever, and keeps everything else
fixed. Effective dose proxy share times alpha: iter21 maximum
0.06 times 0.10 = 0.006; iter22 maximum 0.10 times 0.35 =
0.035, about 5.8 times larger. Intermediate alphas 0.10 and
0.20 give a dose-response read inside the same arm: if even
alpha 0.35 at 10 percent share does not lift synthetic midlum
positive above v14, the family-plus-warm-start recipe is dead
at any plausible dose inside the caps and should not be
retried again without a different mechanism.

## Training plan and arm, fixed now

Warm start point head from v14 G36e1a10, teacher for exact replay
is v14, bar head frozen byte-equal from F2e2a275 in every
candidate, verified per array and by array hash in saved files.
Architecture unchanged. Bar strips excluded from point training.
CPU only, render workers 2, BLAS threads capped at 2. Loss
unchanged from iter21: sign-group lambda 0.9, empty-group lambda
0.3, focal factor (1 minus p_true) to the 0.5, label smoothing
0.02, dropout 0.10, Adam, height weights empty 1.0, h1 3.4,
h2 4.0, h3 4.2, h4 and above 4.4, tray occupied 1.5, auto_jitter
tall boost 2.0 for height at least 4 and 1.5 for height 3,
position sampler 40 percent original plus 60 percent
height-balanced, tall chunk tall-stack sampler, lambda_geo 36,
standard teacher replay (jitter exact 6.0, near 2.5; id exact
3.0, near 1.5). Schedule 2 epochs, learning rates epoch 1
0.00008, epoch 2 0.00005. Order seed 22190. Control strip mix
only: main id plus auto_jitter, chunks auto_jitter only.

Total rows and hard cap discipline, explicit: total 2000 rows
nominal, identical to iter21 (gen_mix rounding may realize 2002
rows as in iter21; realized count and realized family share are
reported). The hard chunk cap stays 200 auto_jitter rows. The
single arm fills that cap entirely with the family:
- M10: family 200 rows (10 percent of 2000 nominal), hard chunk
  = family 200 rows plus pooled hard17/hard18 0 rows. This
  replaces, inside the existing cap, all 40 hue_close_lum rows,
  all 40 low_contrast_low_stacks rows, and all 120 pooled
  hard17/hard18 rows of the iter21 base composition. Family
  rows are never added on top of the total, main is not cut,
  and no share above 10 percent is tested because 10 percent
  is the maximum share the existing 200-row hard cap admits
  without either raising total rows or cutting main, shadow,
  tall, or targeted chunks, each of which would be a second
  change. The known cost of this arm, registered in advance,
  is zero pooled hard17/hard18 training rows; the synthetic
  hard pooled occupied band and hard17/hard18 exact bands below
  guard exactly that risk.

All other chunks identical in composition to iter21, fresh board
seed0s disjoint from iter21 training and selection seed0s:
- Main 750 boards id plus auto_jitter, 1500 rows nominal,
  seed0 1081000. Main themes 180 as iter21, same theme seeds
  (classic 12, hue-augmented 12 seed 2118181, saturated 12 seed
  2128282, real-board 36, hard pairs 18, Malta/Oslo 9 rng seed
  21100, close-pair 18 seed 211001, Gibraltar-like 9 seed
  211002, London-like 12 seed 211003, shadow 12 seed 211004,
  hard17 30 seed 211005), same main slice mix as iter21.
- Hard chunk 200 auto_jitter rows: family 200 rows, seed0
  1082300, slices clean/mild 0.40, train/mild 0.40,
  broadcast/mild 0.20, family themes 48 seed 211109 (same
  training theme pool as iter21, fresh boards, so dose is the
  only change). Pooled hard17/hard18 0 rows; hue_close_lum 0
  rows; low_contrast_low_stacks 0 rows.
- Shadow chunk 100 auto_jitter rows, shadow themes seed 211105,
  dim/shadow_mild 0.5, train/shadow_mild 0.3, clean/shadow_mild
  0.2, seed0 1083000.
- Tall chunk 100 auto_jitter rows, main themes, train/mild 0.5,
  clean/mild 0.3, tilt/mild 0.2, seed0 1084000.
- Targeted chunk 100 auto_jitter rows, Gibraltar-like seed
  211102 plus London-like seed 211103, clean/mild 0.5,
  tilt/mild 0.5, seed0 1085000.

Sampler guard as iter21: before training, log the positive-Y
histogram over the arm training theme pools weighted by chunk
rows and assert at least 4 percent of training rows have
positive Y under 140 with a dark negative (negative Y at most
60). Family main-variant expected row count logged exactly. If
the assert fails the arm is invalid and reported as such, not
retuned.

Candidates: 6 total. The one arm crossed with epoch snapshots 1
and 2 crossed with alpha blending toward v14 point weights,
alpha toward trained 0.10, 0.20, 0.35: M10e1a10, M10e1a20,
M10e1a35, M10e2a10, M10e2a20, M10e2a35. Alpha 0.10 is the
bridge to the iter21 maximum alpha at the new share. Baseline
v14 measured on identical selection sets in the same run; v14
baseline reproduction on the selection sets is verified and
reported (expanded94 development-set exact and synthetic cells)
before any candidate is judged against it. Anything else
evaluated is diagnostic only and flagged as such, never
adoptable here. No other shares, alphas, lambdas, learning
rates, or variants are adoptable.

## Selection sets, fixed now

Selection ONLY on fresh-seed held-out synthetic plus expanded94
macro and leave-one-source-out (LOSO), development-set. No
all221, pristine, unseen, or honest-check cell is scored during
selection. Synthetic sets, original position sampler, id and
auto_jitter variants, sizes and mixes as iter21 selection, fresh
board seed0s disjoint from iter21 selection (2110900 to 2118000)
and from all iter22 training seed0s above:
- General: 400 boards, seed0 2210900, held-out classic plus
  real, hard, Malta/Oslo themes, clean/mild 0.7, train/mild 0.3.
- Close-pair: 240 boards (40 per family), seed0 2211900 plus
  1000 per family index, close themes seed 2220003, clean/mild
  0.7, train/mild 0.3.
- Shadow: 160 boards, seed0 2212900, shadow themes seed
  2220102, dim/shadow_mild 0.5, train/shadow_mild 0.3,
  clean/shadow_mild 0.2.
- Gibraltar-like: 80 boards, seed0 2213900, themes seed
  2220103, clean/mild 0.6, train/mild 0.4. London-like: 80
  boards, seed0 2214900, themes seed 2220104, tilt/mild 0.7,
  tilt/registration 0.3. Targeted pooled is shadow plus
  Gibraltar plus London (320 boards).
- Hard17: 160 boards, seed0 2215900, hard17 themes seed
  2220105, clean/mild 0.5, train/mild 0.3, dim/shadow_mild 0.2.
  Hard18: 160 boards, seed0 2216900, hard18 themes seed
  2220106, same mix. Hard pooled is hard17 plus hard18 (320).
- Midlum family held-out: 240 boards, family themes seed
  2220107 (48 themes, disjoint from training themes seed
  211109), slices clean/mild 0.40, train/mild 0.40,
  broadcast/mild 0.20, id and auto_jitter, generated as
  main-variant theme subset boards seed0 2217900 plus
  subvariant theme subset boards seed0 2218000 in 70/30 board
  proportion (168 plus 72 at full size), pooled for the
  guardrail. Main-variant and white-subvariant subsets reported
  separately as synthetic diagnostics; the guardrail uses the
  pooled family slice.
Expanded94 auto and manual corners with macro and LOSO,
development-set, iter21 eval code path copied standalone.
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

Identical to iter21 guardrail discipline, no band loosened for
the stronger dose. A candidate is eligible only if every
guardrail passes:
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

Ranking score, same formula as iter21: 0.25 times expanded94
auto macro occupied (development-set) plus 0.15 times
expanded94 auto macro per-point (development-set) plus 0.20
times synthetic hard pooled auto_jitter occupied plus 0.15
times synthetic shadow auto_jitter occupied plus 0.10 times
synthetic general auto_jitter per-point plus 0.15 times
synthetic close-pair auto_jitter occupied. Pick at most ONE
candidate: the highest ranked guardrail-passing candidate, only
if its score exceeds same-run v14 by at least 0.0015. If none
pass, reject all, keep v14, and spend no honest cell. If one
passes, this worker does not score all221 or any honest-check
set; it reports the candidate to the coordinator, and the
coordinator decides the honest check. Reject on exact loss even
if family occupied rises, per iter15 to iter21 lesson. A
development-set or synthetic gain alone is not a real-photo
accuracy claim.

A smoke test on reduced board counts is permitted before the
registered run to check code paths; smoke outputs are deleted,
no hyperparameter or design choice may change after the smoke
test except bug fixes that restore the registered design, and
smoke numbers play no part in selection.
