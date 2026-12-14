# V17 pre-registration (iteration 17, train worker, written before candidate training or selection evaluation)

Context: candidate v14 is point head G36e1a10
(iter14-train/model_v14_candidateG36e1a10.npz) plus bar head
F2e2a275 frozen byte-equal plus single-observation bar DP gamma
2.0 plus bar margin decline tau 0.55, decline 0.6, temperature
1.12. Coordinator cells (not re-evaluated here): all221 auto
exact 21/221, per-point 76.6 percent, corrections 5.79, occupied
62.4 percent, decline 100 percent, confident-wrong 0. Expanded94
is a development-set; every expanded94 number in this worker is a
development-set number and is flagged as such. Expanded94 auto
for v14 (development-set): exact 11/94, per-point 78.4 percent,
occupied 65.7 percent, macro per-point 74.8, macro occupied 60.0;
manual exact 11/94 (development-set). Iterations 15 and 16: all
candidates rejected on exact fragility. Iteration 16 lessons used
here: control strip mix (main id plus auto_jitter) protected exact
better than auto-matched strips (5 of 6 versus 2 of 12 snapshots
at 11/94, development-set); mild no-cast shadow fixed the auto
occupied regression but not exact loss; alpha 0.02 preserved exact
and gained nothing; the absolute synthetic confident-wrong cap of
22 was below the v14 same-set baseline of 28 and is replaced here
by a relative cap. No push, no merge, no checkpoint, label, or
manifest edits. Downloaded frames are local evaluation data only,
never committed. No real labels in training. Mandatory human
review retained. Synthetic numbers are not real-photo accuracy.
No em dashes.

## Pristine32 diagnosis (read-only, diagnosis only)

Pristine32 labels and v14 per-frame predictions (iter15-data) were
read for diagnosis only by diagnose_pristine32.py. They are not
trained on and not used for candidate selection or tuning in this
worker. Pristine20 is likewise not used. Renderer themes below are
matched qualitatively to failure modes (palette and shadow styles)
without fitting labels. Japan (F12tRMaLh6w) is sign-ambiguous and
is excluded from sign-sensitive training and selection design: no
tan-field black-versus-red glossy family is added, and no sign
conclusion is drawn from Japan. Cyprus sign was verified in
iteration 16 (keep positive black, hue separation reliable), so a
generic close-luminance hue-separated dark pair family is allowed.

Findings, manual corners, 32 frames, 768 points (diagnosis only):
exact 0/32, per-point 59.5 percent, occupied 26.2 percent
(98/374), empty 91.1 percent (359/394). Error taxonomy over
occupied points: occupied-to-empty 157/374 (42.0 percent) is the
dominant failure, sign flips 80/374 (21.4 percent), same-sign
wrong height 39/374 (10.4 percent, 20 under and 19 over).
Empty-to-occupied is 35/394. Positive (lighter) occupied accuracy
38.0 percent (73/192) versus negative occupied accuracy 13.7
percent (25/182): the darker or red set vanishes or flips.
Height accuracy: h1 17.4 percent (12/69), h2 31.8 (50/157), h3
21.8 (19/87), h4 12.0 (3/25), h5 40.0 (14/35). Low stacks vanish
(occupied-to-empty at h1 and h2 dominates in Japan and Skopje);
h5 accuracy is carried by Australian 5-stacks (11/20).

Per source, manual occupied accuracy and dominant error:
Australian RgpswdJGf6E 50.8 percent (33/65), occupied-to-empty 27,
flips 3 (white versus red, black field green/yellow points and
light field red/black points). Venice NEJlUrEfXFE 41.2 (28/68),
occupied-to-empty 24, flips 13 (cream field, red/black points,
white versus red). Austrian IwP7BbEWhzA 25.8 (16/62),
occupied-to-empty 27, empty-to-occupied 14, flips 8 (dark field,
red/teal points, cream versus red, 480p). Skopje cjcjOWva6dg 18.4
(9/49), occupied-to-empty 28, h1 0/11 (cream field, blue/tan
points, red versus black; red stacks read as empty). Cyprus
d1bnF87b-co 13.4 (9/67), sign flips 41/67, occupied-to-empty only
9, flips often at the correct height (charcoal field, red/white
points, black versus maroon, luminance near tie, hue separates;
the head uses luminance and flips). Japan F12tRMaLh6w 4.8 (3/63),
occupied-to-empty 42, sign-ambiguous, excluded as above.

Corners: auto is not systematically worse (auto per-point 60.7
versus manual 59.5, occupied 28.6 versus 26.2, empty equal), but
per-frame corner variance is large on dark or low-resolution
sources: Australian frame_19800s auto minus 14 correct points
versus manual, Austrian swings minus 11, minus 6, plus 13, plus 5
across frames, and one Austrian manual frame reads only 4/24.
Corner error is variance and occasional catastrophe, not a fixed
bias the point head can absorb; this worker keeps the control
strip mix and does not chase corner matching again. Shadow: no
direct shadow label exists in pristine32; the observed pattern
(dark fields, dark or red checkers on saturated points, glossy
highlights raising dark-checker luminance) is matched by mild
no-cast shadow plus dark-field hard themes, not by stronger cast
shadow, which hurt exact in iteration 15.

Design consequences: (1) occupied emphasis at h1 to h3 and sign
emphasis, since occupied-to-empty and flips are 63 percent of
occupied points; (2) hard themes for dark-field, saturated-point,
red-versus-black, cream-versus-red, and close-luminance
hue-separated dark pairs; (3) exact protection via control strip
mix, lower learning rate, stronger teacher-exact replay arm, and
small alphas; (4) geometric-mean board loss lambda variants 36
versus 72 retained.

## Design, fixed now

Warm start point head from v14 G36e1a10. Teacher for exact replay
is v14. Bar head frozen byte-equal from F2e2a275 in every
candidate, verified by per-array equality and array hash in the
saved files. Architecture unchanged. Bar strips excluded from
point training. Workers 2, BLAS threads capped at 2, CPU only,
bounded for parallel tracks. Renderer copied from
iter16-train/sim-prototype-v16 to sim-prototype-v17 and edited
only in the copy; prior files are not modified.

Base loss retained from v14/v15/v16 with registered changes:
sign-group lambda 0.9 (was 0.7), empty-group lambda 0.3, focal
factor (1 minus p_true) to the 0.5, label smoothing 0.02, dropout
0.10, Adam, height weights empty 1.0, h1 3.4 (was 2.6), h2 4.0
(was 3.6), h3 4.2 (was 3.8), h4 and above 4.4, tray occupied
1.5, auto_jitter tall boost 2.0 for height at least 4 and 1.5 for
height 3, position sampler 40 percent original plus 60 percent
height-balanced, tall chunk retained. Schedule: 2 epochs, learning
rates epoch 1 0.00008, epoch 2 0.00005 (below iteration 16
0.00010 and 0.00007, exact protection). Order seed 17190, same for
every arm. Control strip mix only: main id plus auto_jitter.

New hard themes, make_hard17_themes in the v17 renderer copy,
generic jittered palettes, positive always the higher-luminance
set by construction: families in rotation (a) charcoal field,
red/white points, black versus maroon close-luminance hue pair,
luminance gap 3 to 18; (b) cream field, blue/tan points, red
positive versus black; (c) dark field, red/teal points, cream
versus red; (d) black field, green/yellow points, white versus
red, alternating with light field, red/black points, cream versus
red; (e) cream field, red/black points, white versus red. No
Japan-like tan black-versus-red family. Main themes of 180:
classic 12, hue-augmented 12, saturated 12, real-board 36, hard
pairs 18, Malta/Oslo 9, close-pair 18 (3 per family, seed
171001), Gibraltar-like 9 (seed 171002), London-like 12 (seed
171003), shadow 12 (seed 171004), hard17 30 (seed 171005).
Shadow share is below iteration 16 (12/180 versus 24/180); mild
no-cast shadow style retained (shadow_mild, cast strength 0).
Main slice mix as iteration 16: train/mild 0.40, clean/mild 0.15,
tilt/mild 0.15, dim/shadow_mild 0.06, clean/shadow_mild 0.04,
hand/mild 0.05, overlap/mild 0.05, clean/registration 0.05,
tilt/registration 0.05.

Chunks: main 800 boards, id plus auto_jitter, seed0 971000.
Hard chunk 200 boards auto_jitter only, hard17 themes seed
171104, clean/mild 0.5, train/mild 0.3, dim/shadow_mild 0.2,
seed0 972000. Shadow chunk 100 boards auto_jitter only, shadow
themes seed 171105, dim/shadow_mild 0.5, train/shadow_mild 0.3,
clean/shadow_mild 0.2, seed0 973000. Tall chunk 100 boards
auto_jitter only, main themes, train/mild 0.5, clean/mild 0.3,
tilt/mild 0.2, seed0 974000, tall-stack sampler. Targeted chunk
100 boards auto_jitter only, Gibraltar-like seed 171102 plus
London-like seed 171103, clean/mild 0.5, tilt/mild 0.5, seed0
975000. Total rows 2000, jitter rows 1200.

Three arms, everything else identical, all on the same dataset:
H36 hard themes plus occupied emphasis, lambda_geo 36, standard
teacher replay (jitter exact 6.0, near 2.5; id exact 3.0, near
1.5). H72 same, lambda_geo 72. X36 same as H36 but strong
teacher-exact replay (jitter exact 10.0, near 4.0; id exact 5.0,
near 2.5), the exact-fragility arm. Alpha blending toward v14
point weights: snapshots at epochs 1 and 2 for alpha 0.02, 0.05,
0.10 toward trained. Eighteen candidates: H36, H72, X36 crossed
with e1, e2 crossed with a02, a05, a10. No other alphas, epochs,
lambdas, or variants will be evaluated for selection; anything
else is post-hoc and flagged as such.

## Selection, fixed now

ONLY held-out synthetic with fresh seeds plus expanded94 macro
and leave-one-source-out (LOSO). Expanded94 is a development-set.
Pristine32, pristine20, pristine38, new sources, and all221 are
never evaluated, tuned on, or used for selection by this worker.
Honest cells are not spent. Synthetic sets, original position
sampler, id and auto_jitter variants:
- General: 400 boards, seed0 1710900, held-out classic plus real,
  hard, Malta/Oslo themes, clean/mild 0.7, train/mild 0.3.
- Close-pair: 240 boards (40 per family), seed0 1711900 plus 1000
  per family, close themes seed 745003 disjoint from training,
  clean/mild 0.7, train/mild 0.3.
- Shadow: 160 boards, seed0 1712900, shadow themes seed 745102
  disjoint from training, dim/shadow_mild 0.5, train/shadow_mild
  0.3, clean/shadow_mild 0.2.
- Gibraltar-like: 80 boards, seed0 1713900, themes seed 745103.
  London-like: 80 boards, seed0 1714900, themes seed 745104.
  Gibraltar plus London plus shadow pooled as targeted (320).
- Hard17: 160 boards, seed0 1715900, hard17 themes seed 745105
  disjoint from training themes, clean/mild 0.5, train/mild 0.3,
  dim/shadow_mild 0.2. This is the diagnosis-matched synthetic
  set; it is synthetic, not pristine32, and no pristine label
  enters it.
Synthetic reporting as before: raw per-point, empty, occupied,
sign flips, occupied-to-empty, wrong-height same-sign, height
slices, raw board exact count, raw mean point corrections,
synthetic confident-wrong count (raw board not exact and minimum
chosen point probability after temperature 1.12 at least 0.6),
pooled over general, close-pair, targeted, and hard17, both
variants. Baseline v14 measured on the identical sets in this
run; expanded94 baseline measured in this run (development-set).

## Adoption bar, fixed now

All versus the v14 baseline measured on the same selection sets
in this run unless stated:
- Expanded94 auto exact at least 10/94 (exact-protection bar,
  development-set). Candidates at 11/94 or above are preferred
  in ranking if any adoptable candidate reaches them.
- Expanded94 manual exact at least 10/94 (development-set).
- Decline 100 percent and confident-wrong 0 on expanded94 auto
  and manual (development-set).
- Synthetic hard17 auto_jitter occupied strictly above baseline
  (the diagnosis lever must move its matched synthetic set).
- Synthetic no-regression bands: general auto_jitter per-point at
  least baseline minus 0.003, shadow auto_jitter occupied at
  least baseline minus 0.005, close-pair auto_jitter occupied at
  least baseline minus 0.005, targeted pooled auto_jitter
  per-point at least baseline minus 0.003.
- Synthetic exact bands: general auto_jitter raw exact at least
  baseline minus 3, close-pair at least baseline minus 2, shadow
  at least baseline minus 2, hard17 at least baseline minus 2.
- Synthetic confident-wrong pooled at most same-set v14 baseline
  plus 2 (relative cap, fixing the iteration 16 absolute cap that
  sat below its own baseline).
- Expanded94 auto macro per-point and macro occupied at least
  baseline minus 0.002 (development-set); expanded94 auto
  occupied at least baseline minus 0.002 and empty at least 90.6
  percent (development-set); synthetic general auto_jitter empty
  no more than 0.5 points below baseline.
- Bar head frozen byte-equal to F2e2a275 in the saved file,
  verified per array.

Ranking score among candidates passing every guardrail, fixed
now: 0.25 times expanded94 auto macro occupied (development-set)
plus 0.15 times expanded94 auto macro per-point (development-set)
plus 0.20 times synthetic hard17 auto_jitter occupied plus 0.15
times synthetic shadow auto_jitter occupied plus 0.10 times
synthetic general auto_jitter per-point plus 0.15 times synthetic
close-pair auto_jitter occupied. Recommend adopting the best
ranked guardrail-passing candidate only if its score exceeds
baseline by at least 0.0015 (score gain bar), preferring the
exact at least 11/94 pool (development-set) when non-empty.
Otherwise recommend rejecting all and keeping v14. If all fail,
that is reported plainly as a valid result. A development-set or
synthetic gain alone is not a real-photo accuracy claim;
coordinator honest cells (all221, pristine) remain the final
adoption check and are not run by this worker. If a candidate
passes, its per-frame expanded94 auto and manual predictions
(development-set) are saved and the coordinator honest check is
warranted.

A smoke test on reduced board counts is permitted before the
registered run to check code paths; smoke outputs are deleted, no
hyperparameter or design choice may change after the smoke test
except bug fixes that restore the registered design, and smoke
numbers play no part in selection.
