# Board vision v8 results (iteration 8, worker A)

Dedicated bar head with vertically centered, neighbor-masked bar
crop. Point and tray weights are v6 phase A exactly, frozen.
Mandatory human review retained, decline threshold 0.6 unchanged,
temperature 1.12 unchanged, totals DP. Downloaded frames are local
evaluation data only, never committed. Expanded93 is
development-set in part (orig77 selection and auto corner tuning in
earlier iterations, plus per-source macro candidate selection here).
Unseen31 is pristine15 plus new16, reported only, never used for
training, tuning, or selection. Headline metrics keep the harness
sign rule for checkpoint comparability; corrected-sign cells are
reported alongside because the harness sign rule is wrong for cream
and mint positive rows, see below.

## Verdict first

Adopt v8 candidate F as the new final model, replacing v6 phase A
for the bar read only. On expanded93, exact rose manual 9/93 to
12/93 and auto 9/93 to 10/93, per-point rose manual 80.3 to 80.4
percent and auto 75.6 to 75.9 percent, corrections fell manual
5.03 to 4.84 and auto 6.11 to 5.91, and nonzero bar rose manual
2/19 to 8/19 and auto 2/19 to 10/19 with empty-bar false positives
falling manual 12 to 2 and auto 7 to 3. Decline stayed 100 percent
and confident-wrong stayed 0 everywhere. That meets the adoption
bar set for this iteration: exact and per-point do not regress on
expanded93, bar nonzero improves, confident-wrong stays 0. The
unseen31 picture is mixed and must not be oversold: auto exact
stays 1/31, bar nonzero rises 0/8 to 1/8 and false positives fall
7 to 4, but per-point falls 73.1 to 72.4 percent and corrections
rise 6.94 to 6.97 under the harness sign; under corrected sign
unseen31 auto per-point is 75.0 percent for v8 versus 75.5 for v6,
corrections 6.29 versus 6.35, bar nonzero 2/8 versus 0/8. The bar
head generalizes in direction but unseen bar counts rest on only 8
nonzero strips. model_v8.npz is candidate F, sha256
ff92bdc473491e1e796e10cd296ac1a8b4690a9842b0d42f5d045645e3aab275.

## Diagnosis summary (diagnosis-bar-v6.md)

- Bar nonzero under v6: expanded93 2/19 manual and auto, unseen31
  0/8 manual and auto. Raw argmax nonzero was 1/19 manual, 0/19
  auto, 0/8 unseen; the DP suppressed most raw empty-bar false
  positives (38 raw to 7 DP, expanded93 auto) and rescued the only
  correct nonzero reads. Mean true-class probability on nonzero
  bar strips was 0.065 expanded93 auto against 0.38 empty-class
  probability on the same strips.
- Root cause is vertical position. Real bar checkers sit near the
  vertical center of the bar, often straddling the half boundary.
  The v6/v7 renderer stacked bar checkers from the field edge, and
  the half-height bar strips clipped a centered checker at the tip
  end. Loss and sampling changes in v7 could not fix a position
  the model never saw as a stack base.
- Geometry: adjacent point centers are 20 px from the bar center,
  inside the 48 px crop, and neighbor checkers bleed across the
  outer feature columns. Masking neighbor columns alone with v6
  weights on the old half strips exploded empty-bar false
  positives, so masking had to be trained with the new crop.
- Ow_-WNcpLKo is a model by auto-corner interaction: manual
  per-point 84.4 percent with empty accuracy 94.5 percent, auto
  per-point 68.8 percent with empty accuracy 63.4 percent and
  occupied unchanged at 74.1 percent. Iteration 8 freezes point
  weights, so Ow points are unchanged except DP coupling; v8 Ow
  auto per-point stays 68.8 percent, manual 83.7 percent, and Ow
  bar nonzero rises 0/2 to 1/2 in both corner modes. The Ow point
  problem remains open and needs a registration-robust point
  treatment that does not trade occupied accuracy away.
- Danish n4vUXc_UE6k is a sign mapping bug, not an appearance
  failure. The harness treats label positive as the light set only
  for white, red, and green; Danish positive is cream against
  black, so every sign flipped and per-point was 51.0 percent
  under all corners. Corrected sign gives v6 Danish 68.8 percent
  manual and 69.8 percent auto, sign flips 1 in 96 points,
  corrections 7.75 auto against 12.25 flipped. Audit of the 124
  labeled rows: positive colors white 93, red 24, cream 4 (all
  Danish), green 2, mint 1 (DZvi938AG-k, also flipped by the
  whitelist). No yellow positive rows exist in the current labels;
  worker C yellow positive sources would flip the same way. No
  Danish appearance theme was built into the final candidate.
  Coordinator should fix the sign rule by measured luminance or an
  explicit per-source sign field. Shared labels were not edited.

## V8 changes

Architecture per strip is unchanged (48 px strips, zoned neighbor
pooling, 99529 parameters per copy). The model file holds two
copies: point_* is v6 phase A exactly, bar_* is the dedicated bar
head. Inference in sim-prototype-v8/inference_v8.py:

- Bar crop centered vertically on the board center, y 79..191,
  x 144..192, neighbor feature columns 0, 1, 2, 9, 10, 11 masked
  to neutral 128 after standardization, bar strips only.
- The bar head predicts one signed bar distribution per crop
  (positive count light set, negative count dark set, zero empty),
  averaged over the crop and its vertical flip, assigned to both
  bar strips; the totals DP restricts each strip to its own sign.
  One signed label per crop avoids labeling the same visible
  checker occupied on one strip and empty on the other.
- Point and tray strips use v6 weights and the v6 crop unchanged,
  so point regression is impossible except through DP coupling,
  which the metrics below measure directly.

Renderer in sim-prototype-v8/prototype_v8.py:

- Bar stacks centered near y 135 with per-side vertical jitter
  plus/minus 16 px, horizontal jitter plus/minus 3.5 px, vertical
  separation when both sides are on the bar, 20 percent old edge
  placement retained for convention robustness.
- Bar spine width 10..24 px, was 18..30 px.
- Bar sampling weights back to v6 (x3, endgame x2). V7 doubling
  overshot. No empty/occupied loss rebalance anywhere; points are
  frozen and the bar loss is nonzero x2.0, empty x1.0 for the
  selected candidate.
- Themes: v6 mix scaled to 90 percent plus 10 percent generic
  targeted themes (white versus black on green and purple, red
  versus black on grey). Candidate F was retrained after removing
  cream versus black targeted themes, because Danish is a sign
  bug and no Danish appearance theme belongs in training.

Training in sim-prototype-v8/train_v8.py, no real labels used:
3200 boards x2 variants (id, reg_mild), v6 slice mix with broad
registration at 10 percent, render about 150 to 182 seconds per
run, workers 2, threads capped at 2. Bar examples are the central
crop and its flip with one signed label; boards with both sides on
the bar are skipped (1334 of 6400 board variants; no labeled real
frame has both sides on the bar). 10132 bar examples, 55.5 percent
nonzero signed. Candidates warm started from v6 phase A and
trained only on bar examples: A 2 epochs lr 0.0008, B 1 epoch
lr 0.0006 with stronger nonzero loss, C 4 epochs, D 8 epochs,
E 6 epochs lr 0.0012, F same config as E without cream targeted
themes. Bar training itself took 14 to 108 seconds per candidate.

Selection used held-out synthetic boards (800 boards, different
seeds, held-out classic plus real, hard, and targeted themes, 637
usable after both-bar skip) plus expanded93 per-source macro
per-point (LOSO style, development-set). Never pristine, new, or
unseen sources. Synthetic signed bar accuracy: mask-only v6
weights in the new crop 43.6 percent (nonzero 60/357, empty
78.0 percent), A 61.5, B 49.6, C 69.1, D 73.2, E 73.8, F 73.9
percent (nonzero 216/357 or 60.5 percent, empty 91.1 percent).
Expanded93 macro per-point auto was 71.5 percent for v6 and 71.6
to 71.7 for candidates A, C, D, E, F. Candidate F had the best
synthetic score and tied best macro, so F is v8. Synthetic numbers
are not real accuracy; the synthetic nonzero-to-empty floor near
77/357 is largely the 20 percent edge-placement convention, whose
checkers fall mostly outside the central crop.

## Real frames, v6 versus v8 candidate F, totals DP, decline 0.6

Exact means all 24 points and both bar counts correct. Corrections
means wrong strips among 26 per frame. Manual corners are label
corners (inner-field refits for expanded93 and pristine15, rough
estimates for new16). Auto corners are iter6 auto-corners-108 plus
iter7 auto-corners-pristine-iter7. Decline is 100 percent and
confident-wrong is 0 in every cell. Expanded93 is development-set
in part; unseen31 was not used for training, tuning, or selection.

| Subset | Model | Corners | Exact | Per-point | Corrections | Empty acc | Occupied acc | Bar nonzero | Bar empty FP | Red-black per-point | Red-black occupied |
|---|---|---|---|---|---|---|---|---|---|---|---|
| expanded93 | v6 | manual | 9/93 | 80.3% | 5.03 | 96.5% | 64.9% | 2/19 | 12 | 62.3% | 29.7% |
| expanded93 | v8 | manual | 12/93 | 80.4% | 4.84 | 96.7% | 64.9% | 8/19 | 2 | 62.5% | 29.7% |
| expanded93 | v6 | auto | 9/93 | 75.6% | 6.11 | 90.4% | 61.5% | 2/19 | 7 | 60.9% | 26.6% |
| expanded93 | v8 | auto | 10/93 | 75.9% | 5.91 | 90.4% | 62.1% | 10/19 | 3 | 61.3% | 27.5% |
| unseen31 | v6 | manual | 0/31 | 66.3% | 8.55 | 86.1% | 47.1% | 0/8 | 6 | n/a | n/a |
| unseen31 | v8 | manual | 0/31 | 66.1% | 8.48 | 86.6% | 46.3% | 0/8 | 3 | n/a | n/a |
| unseen31 | v6 | auto | 1/31 | 73.1% | 6.94 | 88.3% | 58.5% | 0/8 | 7 | n/a | n/a |
| unseen31 | v8 | auto | 1/31 | 72.4% | 6.97 | 87.7% | 57.7% | 1/8 | 4 | n/a | n/a |
| all124 | v6 | manual | 9/124 | 76.8% | 5.91 | 93.9% | 60.5% | 2/27 | 18 | 62.3% | 29.7% |
| all124 | v8 | manual | 12/124 | 76.8% | 5.75 | 94.2% | 60.3% | 8/27 | 5 | 62.5% | 29.7% |
| all124 | v6 | auto | 10/124 | 75.0% | 6.31 | 89.9% | 60.8% | 2/27 | 14 | 60.9% | 26.6% |
| all124 | v8 | auto | 11/124 | 75.0% | 6.18 | 89.8% | 61.0% | 11/27 | 7 | 61.3% | 27.5% |

Corrected-sign cells (cream and mint as light sets), same models:
expanded93 v8 manual exact 12/93, per-point 80.5 percent,
corrections 4.82, bar nonzero 8/19; auto exact 10/93, per-point
76.0 percent, corrections 5.89, bar nonzero 10/19. Unseen31 v8
auto exact 1/31, per-point 75.0 percent, corrections 6.29, bar
nonzero 2/8, against v6 corrected auto per-point 75.5 percent,
corrections 6.35, bar nonzero 0/8. All124 v8 auto corrected exact
11/124, per-point 75.7 percent, corrections 5.99, bar nonzero
12/27. Danish per-source under harness sign stays 51.0 percent
for both models because the sign flip dominates; corrected Danish
v6 is 69.8 percent auto. Ow per-source: v8 manual per-point 83.7
percent exact 1/12, auto 68.8 percent exact 0/12, bar nonzero 1/2
both modes, against v6 manual 84.4 percent and auto 68.8 percent
with bar nonzero 0/2.

Raw bar argmax also improved but remains weaker than DP: expanded93
auto raw nonzero 0/19 v6 to 9/19 v8, raw empty false positives 38
to 12. The DP still does real work suppressing bar false positives,
so bar probabilities are not yet calibrated enough to trust raw.

## Target bar status

Not met. Best cell is now v8 expanded93 manual exact 12/93 (12.9
percent), per-point 80.4 percent, corrections 4.84, decline 100
percent, against targets of 75 to 90 percent exact, 98 percent
per-point, at most 1.0 corrections. Unseen exact stays 1/31 auto.
Mandatory review remains essential. The bar is no longer the
single worst strip group on expanded93, but nonzero bar at 10/19
auto and 1/8 unseen auto is still far from reliable, and point
occupied accuracy near 62 percent auto is now the dominant error.

Next levers: fix the harness sign rule at merge and re-baseline
Danish, mint, and any yellow positive sources; registration-robust
point inference for the Ow interaction without occupied tradeoff;
more labeled bar positions, especially unseen sources and both
sides on the bar, since unseen nonzero bar rests on 8 strips;
bar crop height or multi-crop coverage for edge-placed bar
checkers; occupied point accuracy, especially red versus black at
27.5 percent occupied auto.

## Files

- diagnosis-bar-v6.md, diagnosis-bar-v6.json, diagnose_bar.py,
  diagnose-bar.log
- RESULTS-v8.md, metrics-v8.json, metrics-iter8-selection.json,
  metrics-iter8-selection-DE.json, metrics-iter8-selection-F.json,
  eval_v8.py, eval-selection.log, eval-selection-DE.log,
  eval-selection-F.log, eval-v8.log
- per-frame-v8-manual-124.jsonl, per-frame-v8-auto-124.jsonl, each
  with label-space probs_label
- model_v8.npz (candidate F, adopted; sha256 ff92bdc4...),
  sim-prototype-v8/model_v8.npz (same),
  sim-prototype-v8/model_v8_candidateA.npz through candidateF.npz
- sim-prototype-v8/prototype_v8.py, inference_v8.py, train_v8.py,
  train-v8.log, train-v8-DE.log, train-v8-F.log,
  train-v8-info.json, train-v8-info-DE.json, train-v8-info-F.json
