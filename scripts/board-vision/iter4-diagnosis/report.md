# Iteration 4 diagnosis: v3 plus DP errors on 73 real frames

Scope: v3 CNN with totals DP decoding, manual corners, 73 labeled
held-out frames from 11 sources. Exact board 0/73, per-point
61.8 percent (1082/1752), mean corrections 9.60 of 26 strips,
decline 100 percent, confident-wrong 0. The iter3 per-frame file
only had 61 rows, so the harness was rerun for 73 frames into
`per-frame-v3-dp-73.jsonl` in this directory; it reproduces the
checkpoint metrics exactly (per-point 0.6176, mean corrections
9.6027). Analysis script: `analyze.py` (writes `summary.json`;
`--synthetic` adds the renderer probes). No real labels were used
for training. Offset tests below are diagnostics on these labels,
not held-out claims.

## Headline: the model reads occupied points as empty

Error types over 1752 points, 670 wrong:

| Error type | Count | Share of point errors |
|---|---|---|
| Occupied predicted empty | 401 | 59.9% |
| Same sign, count off by 1 | 118 | 17.6% |
| Empty predicted occupied | 66 | 9.9% |
| Color flip (opposite sign) | 51 | 7.6% |
| Same sign, count off by 2 or more | 34 | 5.1% |

Empty points are read well (786/852, 92.3 percent). Occupied
points are read badly (296/900, 32.9 percent), and 401/900
occupied points (44.6 percent) are predicted empty. This is not
primarily a tall-stack counting problem, an ordinal regression
problem, or a totals problem: DP only moved per-point accuracy
from 61.4 to 61.8 percent (fixed 12 points, broke 6). The single
biggest error class is occupied-to-empty, and everything below
points at strip registration and geometry mismatch as its main
mechanism, with checker/point color camouflage second.

Probability structure confirms the model often sees something but
cannot commit: among the 670 wrong points, the true class ranks
2nd in 240 cases, 3rd in 123, and 6th or worse in 160. Mean
probability on empty for occupied points is 0.31 for positive
truth and 0.41 for negative truth; correct-sign probability mass
beats empty mass on only 544/900 occupied points. A hierarchical
sign-mass decode was tested and does not help (61.8 percent raw,
same as argmax), so class fragmentation across counts is not the
bottleneck either.

## By true stack height

| True height | n | Accuracy | Wrong | Occupied-to-empty |
|---|---|---|---|---|
| 0 | 852 | 92.3% | 66 | n/a |
| 1 | 182 | 29.1% | 129 | 117 |
| 2 | 413 | 38.5% | 254 | 156 |
| 3 | 198 | 32.3% | 134 | 88 |
| 4 | 62 | 17.7% | 51 | 27 |
| 5 | 36 | 22.2% | 28 | 12 |
| 6 | 8 | 12.5% | 7 | 1 |
| 7 | 1 | 0.0% | 1 | 0 |

Even single checkers are missed: 117/182 height-1 points are
predicted empty. Height 2 alone contributes 254/670 errors
(37.9 percent) because it is the most common occupied height,
not because it is the hardest per point. Tall stacks (4+) are
worse per point (20.0 percent accuracy on 107 points) and skew
to undercounting, but they are only 86/670 errors (12.8 percent).
Ordinal regression for tall stacks would address a minor slice.

## By sign, color, and color pair

| True sign | n | Accuracy | Occupied-to-empty | Flips |
|---|---|---|---|---|
| Positive (label light set) | 465 | 44.7% | 168 (36.1%) | 18 |
| Negative (dark set) | 435 | 20.2% | 233 (53.6%) | 33 |
| Empty | 852 | 92.3% | n/a | n/a |

Dark checkers are missed far more than light ones. By true
checker color (occupied points only): white 52.1 percent
(330 points), red 29.2 percent (113), dark translucent 28.2
percent (71), blue 27.3 percent (33), black 19.2 percent (307),
green 18.8 percent (16), orange 0/13, mint 0/6, gray 0/7,
brown 0/4. Black alone is 248/670 errors (37.0 percent).

By pair (all points): white/black 64.5 percent (840 points, 298
wrong), white/blue 65.0 percent (120, 42 wrong), white/dark
translucent 64.2 percent (288, 103 wrong), red/black 56.1
percent (408, 179 wrong), red/brown 66.7 percent (24, 8 wrong),
green/orange 43.8 percent (48, 27 wrong), mint/gray 45.8
percent (24, 13 wrong). Small-n pairs are one or two frames, so
treat their rates as flags, not estimates. Two flags matter:
green/orange and mint/gray have small luminance gaps, which the
model's light-versus-dark sign assumption cannot separate, and
the eval sign rule (`LIGHT_POSITIVE = {white, red, green}` in
eval_real.py) flips mint/gray the wrong way: flipping all signs
on the single DZvi938AG-k frame would move it from 45.8 to 70.8
percent. Sign should come from measured checker cluster
luminance, not a color-name list.

## By source

| Source | Frames | Per-point | Occupied acc | Occupied-to-empty | Empty-to-occ | Flips |
|---|---|---|---|---|---|---|
| 41aNoSehfZw | 13 | 70.8% | 44.2% | 81 | 0 | 0 |
| wikimedia-commons | 2 | 70.8% | 25.0% | 9 | 2 | 1 |
| PPu38oxZNaE | 5 | 65.0% | 41.9% | 20 | 6 | 10 |
| cKO7bBCb7II | 12 | 64.2% | 45.8% | 56 | 25 | 3 |
| Ow_-WNcpLKo | 10 | 62.9% | 35.0% | 48 | 11 | 5 |
| b8Ncyz-tht0 | 2 | 60.4% | 32.1% | 3 | 0 | 3 |
| 6KkgZf582ro | 11 | 58.3% | 26.8% | 79 | 1 | 5 |
| rACn3XKLOMM | 9 | 56.9% | 23.1% | 53 | 10 | 4 |
| a-NjHUOIo8w | 6 | 52.1% | 13.2% | 35 | 10 | 5 |
| DZvi938AG-k | 1 | 45.8% | 0.0% | 5 | 0 | 8 |
| d6rmNTK5zH8 | 2 | 43.8% | 10.3% | 12 | 1 | 7 |

Every source has the same signature: occupied-to-empty dominates.
41aNoSehfZw is the cleanest case: 81 of its 91 errors are
occupied-to-empty, with zero empty-to-occupied and zero flips.
That is a systematic "stack not seen in its strip" failure, not
noise, occlusion, or color confusion. a-NjHUOIo8w is the
registration outlier in the other direction: its corners include
the left score tray inside the field quad, and shifting
predictions one column improves it from 52.1 to 69.2 percent,
while the symmetric offset below hurts it (52.1 to 45.8 raw).
Per-source optimal global dx ranged from -8 (rACn3XKLOMM) to +12
(d6rmNTK5zH8), so corner conventions differ by source and no
single global shift fixes all of them.

## By point position

Columns are strip columns left to right (0 to 11, bar between 5
and 6). Left half is the outer boards, right half the home
boards, for both rows.

| Col | n | Accuracy | Occupied n | Occupied acc | Occupied-to-empty |
|---|---|---|---|---|---|
| 0 (left edge) | 146 | 72.6% | 80 | 56.2% | 23 |
| 1 | 146 | 73.3% | 61 | 41.0% | 21 |
| 2 | 146 | 67.8% | 81 | 46.9% | 24 |
| 3 | 146 | 65.8% | 90 | 48.9% | 19 |
| 4 | 146 | 57.5% | 102 | 40.2% | 27 |
| 5 (left of bar) | 146 | 47.9% | 114 | 36.0% | 21 |
| 6 (right of bar) | 146 | 57.5% | 71 | 21.1% | 30 |
| 7 | 146 | 45.2% | 93 | 18.3% | 62 |
| 8 | 146 | 65.1% | 53 | 18.9% | 32 |
| 9 | 146 | 70.5% | 37 | 16.2% | 26 |
| 10 | 146 | 65.8% | 43 | 18.6% | 28 |
| 11 (right edge) | 146 | 52.1% | 75 | 8.0% | 63 |

Occupied accuracy falls from 40 to 56 percent on the left half
to 8 to 21 percent on the right half. Left/outer overall 64.2
percent versus right/home 59.4 percent, but the occupied-only
split is the real signal: left occupied 50.4 percent after the
offset fix below versus right occupied 38.2 percent, and far
worse before it. Top row 59.7 percent versus bottom 63.8
percent (occupied-to-empty 203 top, 198 bottom; the top row has
more count-off errors, 97 versus 55). Near-bar columns 5 and 6:
52.7 percent, with column 5 carrying the most count errors
(tall stacks, mean height 2.46) and column 6 mostly
occupied-to-empty. Edge columns 0 and 11 combined: 62.3 percent,
but that hides column 0 at 72.6 and column 11 at 52.1.

This left-to-right gradient is the fingerprint of a geometry
error, and the canonical geometry has one. The warp maps the
field to x 24..312 (center 168), but canonical strip centers are
35..145 and 197..307 with bar at 174: left margin 11, right
margin 5, block midpoint 171, bar 6 px right of field center.
A symmetric board in that field has centers 38..148 and
188..298 with bar 168. The renderer draws training boards with
the same asymmetric centers, so the model learned stacks that
sit up to 9 px right of where a symmetric real board puts them,
worst at the right edge where the strip also clips into the
tray/blank canvas. Training randomization does not cover this:
point_scale is only 0.98 to 1.02, field inset varies by about
3 px, and strip jitter is random per strip, which teaches
position invariance rather than systematic per-board pitch and
block-offset error.

## Bar

Bar strips: 115/146 correct (78.8 percent), 31 wrong. All 14
nonzero bar truths are wrong (11 predicted empty, 3 count-off),
and 17/132 empty bar strips are false positives, some large
(predicted 5 on an empty positive bar twice). Bar checkers sit
on the spine at canonical x 174 versus symmetric 168, often over
hinge hardware, and the bar strip sees the same registration
error as column 6. Bar needs the same geometry fix plus
upweighted bar examples in training; DP cannot fix a bar strip
that reads empty.

## Cheap experiment 1: symmetric strip offsets, no retraining

Re-extracting strips with left dx +3, right dx -9, bar dx -6
(the symmetric centers above), same v3 weights, same DP:

| Extraction | Raw per-point | DP per-point | DP occupied acc | Occupied-to-empty | Empty acc |
|---|---|---|---|---|---|
| Canonical (base) | 61.42% | 61.76% | 32.9% | 401 | 92.3% |
| Symmetric centers | 68.15% | 68.32% | 43.9% | 325 | 94.1% |
| Symmetric + dy +2 | 68.66% | 68.84% | 44.9% | 317 | 94.1% |
| Symmetric + dy +4 | 70.15% | 70.03% | 47.2% | 306 | 94.1% |
| Right half only -6 | 64.38% | 64.55% | 37.3% | 370 | 93.3% |
| Global dx +2 | 61.99% | 61.99% | 35.4% | 390 | 90.0% |
| Global dy +2 | 64.27% | 64.78% | 39.0% | 382 | 92.0% |

The symmetric x offsets are derived from board geometry, not
fitted per source, and they buy +6.6 DP points and remove 76
occupied-to-empty errors with zero retraining. Per source (raw,
symmetric + dy2): 41aNoSehfZw 70.8 to 84.0, wikimedia 70.8 to
81.2, cKO7bBCb7II 64.2 to 73.6, Ow_-WNcpLKo 63.3 to 70.4,
b8Ncyz-tht0 56.2 to 66.7, rACn3XKLOMM 55.6 to 63.0, 6KkgZf582ro
58.3 to 64.8, PPu38oxZNaE 62.5 to 66.7, d6rmNTK5zH8 45.8 to
54.2; only a-NjHUOIo8w (52.1 to 45.8, tray inside its corners)
and DZvi938AG-k (50.0 to 41.7, sign-rule flip) get worse. The
dy term is fitted on these labels and must not be claimed; it
likely reflects real stack base inset versus the renderer, where
the first checker center sits at field edge plus radius. Treat
dy as a renderer parameter to randomize (base inset 0 to 8 px),
not a constant to ship. Even after the fix, occupied accuracy is
only about 44 to 47 percent, so registration is necessary but
not sufficient.

## Cheap experiment 2: synthetic probes of the error signature

Same v3 weights on fresh synthetic boards (clean slice, no
overlay or corner jitter; 60 boards per geometry set, 90 per
theme set). Which manipulation reproduces mass
occupied-to-empty?

| Synthetic set | Per-point | Occupied acc | Occupied-to-empty | Empty acc |
|---|---|---|---|---|
| Control (train themes) | 98.5% | 97.7% | 3/744 | 99.4% |
| Real-like themes (dark field, matching point/checker colors) | 93.1% | 87.8% | 39/1110 | 98.8% |
| Separated stacks, diameter 21, spacing about 24 | 93.8% | 88.2% | 2/744 | 99.9% |
| Vertical squash 0.8 (aspect anisotropy) | 71.9% | 46.0% | 8/744 | 99.7% |
| Point pitch scale 0.95 | 96.8% | 94.9% | 7/744 | 98.9% |
| Point pitch scale 0.90 | 74.7% | 68.0% | 142/744 | 81.8% |
| Whole board shift dx -11 | 58.3% | 48.0% | 194/744 | 69.3% |
| Whole board shift dx +11 | 69.7% | 62.0% | 141/744 | 78.0% |

Only registration manipulations (pitch scale, board shift)
produce the real signature of mass occupied-to-empty. Theme
camouflage, separated spacing, and aspect squash degrade counts
and sign but rarely produce empty reads. Real frames combine all
of them: field aspect in the labels ranges 0.99 to 1.26 by
source, so warp anisotropy sx/sy ranges 0.99 to 1.27 and real
checkers arrive as ellipses up to 27 percent wider than tall,
while training checkers are circles; real stack spacing is
separated (about one diameter) while training spacing is mostly
9 to 17 px against diameter 19 to 31; real point colors often
equal a checker color (red on red, black on black, white on
white, blue on blue) while training points are two mid-dark
shades of one hue on a light field.

## Recommendation: fix geometry and registration first

Single biggest change for iteration 5, in order:

1. Correct the canonical geometry everywhere (renderer,
   inference, eval warp): strip centers 38+22i and 188+22i,
   bar 168, field 24..312. Keep the tray strip but do not let
   tray width shift the points. Re-evaluate the existing v3
   weights with symmetric extraction as the sanity baseline
   (68.3 percent DP per-point on the 73, diagnostic only).
2. Add systematic per-board registration randomization to the
   renderer, replacing reliance on per-strip jitter: pitch
   scale 0.90 to 1.04 around field center, independent left and
   right block offsets of plus/minus 6 px, global dx plus/minus
   8 and dy plus/minus 6, stack base inset 0 to 8 px, corner
   quad variants that include tray or rail on either side, and
   anisotropic warp with sx/sy ratio 0.80 to 1.25 so checkers
   render as ellipses. Keep small per-strip jitter (plus/minus
   3) for messy stacks. Mechanism: the model must read a stack
   whose center is systematically displaced within or across
   strip boundaries, which is exactly the occupied-to-empty
   failure; current training only displaces strips randomly and
   independently, which teaches the opposite invariance.
3. Add real-board themes and stack geometry: dark saturated
   fields (navy, green, purple, grey, teal), points in
   white/cream versus red/black/blue/orange with checker color
   equal to one point color on at least half of boards, small
   luminance-gap pairs (red/black, green/orange, mint/gray)
   with sign assigned by measured luminance, marbled and
   translucent checkers, checker diameter 20 to 26 px, and
   stack spacing 0.75 to 1.15 times diameter so separated
   stacks are common. Upweight nonzero bar counts.
4. Only after 1 to 3, architecture: wider strips (about 40 px,
   so a displaced stack and its neighbor are both visible),
   finer features (2 px cells instead of 4, about 12x56),
   a strip position embedding (column, row, half), and
   neighbor context across the 24 strips (small attention or
   1D conv over strips) so a stack split between two strips is
   assigned to one point instead of read as empty by both.
   Hierarchical occupancy/sign/count heads are optional; the
   sign-mass test says they are not the bottleneck. Higher
   strip resolution alone is not the fix: separated real
   checkers are about 6 feature rows apart at current
   resolution, and the synthetic separated-spacing probe only
   drops occupied accuracy to 88 percent, far above the real
   33 percent.
5. Eval hygiene: derive sign from checker cluster luminance
   (fixes mint/gray), recheck a-NjHUOIo8w corners (left tray
   inside the quad) and the two suspected label column shifts
   from iteration 3, and validate any geometry constant on a
   source split, never on the full 73. Report occupied accuracy
   and occupied-to-empty count alongside per-point accuracy;
   per-point accuracy is inflated by the 49 percent empty
   points.

Expected mechanism and bar for success: if registration is the
main cause, retraining with items 1 to 3 at the same model size
and epochs should cut occupied-to-empty from 401 toward the
synthetic control rate (under 5 percent of occupied) and lift
occupied accuracy well above the 44 to 47 percent that offset
extraction alone reaches, with the right-half occupied gradient
flattening. If occupied-to-empty stays above about 200 after
the geometry retrain, the next suspect is checker/point color
camouflage plus materials, and the wider-strip neighbor-context
architecture becomes the priority.

## Caveats

73 frames from 11 sources, correlated within source; several
color pairs are one or two frames. Corners are manual and
approximate, and corner conventions differ by source. The
offset experiment was run on the same labels it is reported on;
the symmetric x offsets are geometry-derived, but the dy gain
is fitted and unvalidated. Synthetic probes use the same
renderer family as training and say nothing about real accuracy
by themselves; they are used only to identify which manipulation
reproduces the error signature.
