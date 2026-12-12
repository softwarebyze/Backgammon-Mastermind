# V11 pre-registration (iteration 11, worker 1, written before candidate training or evaluation)

Baseline reproduced exactly first, expanded94 only, partly
development-set, single-observation bar DP gamma 2.0, decline 0.6,
temperature 1.12, mandatory human review retained: v10 auto exact
11/94, per-point 77.9 percent, corrections 5.41, empty 91.6,
occupied 64.8, macro per-point 74.1, macro occupied 58.9, LOSO
macro per-point 72.4-75.4, bar nonzero 9/19, bar empty FP 1,
decline 100 percent, confident-wrong 0. Manual exact 11/94,
per-point 81.2, corrections 4.64, empty 96.2, occupied 66.8,
bar nonzero 8/19, bar FP 0. This matches the iter10 combined
report. Model sha256
7398d99dd90f06c67d62dadc17f20012dbc1f68b806e04b3d3c3428943598be0.

Diagnosis, expanded94 development-set, v10 auto: occupied errors
405 of 1152 split to-empty 157, sign flips 68, wrong height same
sign 180; empty-to-occupied 93. Heights 1-2: n=769, accuracy
67.0 percent, to-empty 131, sign flips 52, wrong height 71.
Height 4+: n=142, accuracy 52.8, to-empty 11, sign flips 4,
wrong height 52. So heights 1-2 fail mostly by to-empty and sign
flip, tall stacks mostly by wrong height. Color pairs auto:
red/black occupied 33.2 percent (n=229, to-empty 66, flips 21,
wrong height 66), green/orange with green positive 48.3 (n=29,
flips 13 of 29, to-empty 2), white/gray 40.0 (n=50, flips 6,
to-empty 12), mint/gray 30.8 (n=13, flips 5), red/brown 37.5
(n=8, flips 2), white/black 75.6 (n=587). Manual corners do not
fix sign flips (73 manual versus 68 auto), so sign confusion is
a color representation problem, not only registration. Expanded94
contains no Belgrade, Malta, Oslo, or Africa pristine source;
those honest cells are never evaluated, tuned on, or used for
selection by this worker. Pristine13, pristine14, unseen31, and
additions18 are likewise untouched. No real labels in training.
Downloaded frames local only, never committed.

Design: one shared synthetic training set, 2000 boards x2 variants
(id, auto_jitter), v10 slice mix and 50 percent original plus 50
percent height-balanced position sampler retained (heights 1-2
and tall stacks). Themes of 180: classic 18, hue-augmented 18,
saturated 18, real-board 36, hard pairs 27, Malta/Oslo 9, new
close-pair 54 (9 each grey/brown, red-on-red, pale grey,
green/orange, red/black, mint/grey; seed 111001). Close-pair
themes use small luminance gaps 14-72 and both luminance orders
for hue pairs, so hue alone cannot determine sign; green is
positive and lighter in 65 percent of green/orange themes (Africa
corrected sign) and orange positive in the rest. Point triangles
often equal a checker color. Total hard-theme share is not raised
above the v10 level, to avoid the v7 empty and exact collapse;
classic, augmented, saturated, and real themes remain as anchors.

Candidate grid, fixed now: two loss variants on identical data,
same order seed, warm start point head from v10, bar head frozen
byte-equal from v10 in every candidate (verified by array equality
and hash), lr 0.0003 epoch 1 and 0.00018 epoch 2.
Variant C (control): v10 variant B height-aware loss with empty
guardrail (empty 1.0, h1 2.2, h2 3.0, h3 3.0, h4+ 3.6, tray 1.5).
Variant S (sign-aware): same weights plus an auxiliary sign-group
loss, lambda 0.7, on occupied point strips: minus log of total
probability mass on the correct sign, which penalizes opposite-sign
mass directly rather than only through the exact-count class; plus
lambda 0.3 empty-group loss on empty strips as the empty-collapse
guardrail. Snapshots per variant: epoch1 alpha 0.35, epoch2 alpha
0.25, 0.35, 0.5 interpolated toward v10 point weights. Eight
candidates total: Ce1a35, Ce2a25, Ce2a35, Ce2a50, Se1a35, Se2a25,
Se2a35, Se2a50. No other alphas, epochs, or variants will be
evaluated for selection; anything else is post-hoc and flagged.

Selection, fixed now: held-out synthetic only plus expanded94
macro and LOSO. Synthetic general set 500 boards, fresh seed
1110900, original sampler, held-out classic plus real, hard, and
Malta/Oslo themes, id and auto_jitter. Synthetic close-pair set
360 boards (60 per family), fresh seed 1111900, close-pair themes
drawn with seed 222002 so exact colors are disjoint from training
themes, original sampler, id and auto_jitter, reported per family
and pooled. Expanded94 auto and manual, development-set flagged.
Guardrails for adoption: decline 100 percent and confident-wrong
0; expanded auto exact at least 10/94 and manual at least 9/94;
expanded auto empty at least 90.6 percent; synthetic general
auto_jitter per-point no more than 0.3 points below v10 and
empty no more than 0.5 points below v10. Ranking score among
candidates passing guardrails: 0.35 times expanded auto macro
occupied plus 0.25 times expanded auto macro per-point plus 0.25
times synthetic close-pair auto_jitter occupied plus 0.15 times
synthetic general auto_jitter per-point. Recommend adopting the
best candidate only if its score exceeds the v10 score by at
least 0.003, synthetic close-pair sign flips fall versus v10 in
auto_jitter, and no guardrail is breached. Otherwise recommend
rejecting and keeping v10. The coordinator honest cells remain
the final adoption check; a development-set gain alone is not a
real-photo accuracy claim.
