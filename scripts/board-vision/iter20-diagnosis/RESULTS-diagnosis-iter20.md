# Iteration 20 diagnosis: blue-gray vs black occupied collapse

Descriptive re-aggregation of existing frozen v14 per-frame prediction
files only (iter14 all221, iter15 to iter19 pristine first-eval), plus
a synthetic positive-luminance sweep with the standalone iter18
renderer and frozen v14. No new scoring of real frames, no tuning or
selection on all221, pristine, or honest-check sets. Taxonomy is the
24 points; exact means exact signed count. Mandatory review retained.
Synthetic numbers are not real-photo accuracy. Japan F12tRMaLh6w
remains sign-ambiguous, is reported separately, and is excluded from
pooled sign and luminance correlations. No em dashes.

Reproduce: `python3 diagnose_iter20.py` in this directory. Outputs:
metrics-diagnosis-iter20.json (all tables, denominators, synthetic
cells, raw argmax alongside DP).

## Headline: both sets vanish, neither flips

4UruOwdoyu8 (blue-gray positive, black negative, white field, blue
and black points), manual corners, 4 frames:

- Occupied 7/49 = 14.3%, empty 47/47 = 100%, per-point 56.2%.
- Positive (blue-gray, median Y 113.4) 4/29 = 13.8%: occupied-to-empty
  23/29, sign flips 0/29, wrong height 2/29.
- Negative (black, median Y 39.6) 3/20 = 15.0%: occupied-to-empty
  13/20, sign flips 0/20, wrong height 4/20.
- Total occupied-to-empty 36/49 = 73.5%, flips 0/49. This is not sign
  confusion between the two sets (median luminance gap is 73.8, not
  close). Both sets read as empty.
- Mean predicted checkers on points: positive 2.00 of true 15.00,
  negative 4.75 of true 12.25. The DP dumps the missing mass into
  borne-off: mean predicted borne-off +13.00 / -10.25. Decline logic
  already catches this (decline 100%, confident-wrong 0 in iter19),
  but the read itself is near-empty.
- Auto corners barely differ: occupied 9/49 = 18.4%, positive
  5/29, negative 4/20, occupied-to-empty 30/49, flips 0. Not a
  corner problem.
- Height does not rescue it: h1 2/10, h2 2/24, h3 1/10, h4+ 2/5.
  Point parity is asymmetric: even-index occupied 1/21 = 4.8%,
  odd-index 6/28 = 21.4% (which parity is the blue triangle is not
  recorded in labels, so no mapping is claimed; the asymmetry is
  consistent with one point color camouflaging its checker set).

The one similar earlier source replicates it. B7O7UitabM0 (iter18,
light blue-gray vs black, positive median Y 92.4, negative 62.2,
gap 30.2), 3 frames manual: occupied 5/39 = 12.8%, empty 31/33 =
93.9%, positive 2/20 (to-empty 13, flips 3), negative 3/19
(to-empty 5, wrong height 11), mean predicted borne-off +8.67.
Blue-gray family pooled (7 frames, 2 sources): occupied 12/88 =
13.6%, positive 6/49 = 12.2%, negative 6/39 = 15.4%, empty 78/80 =
97.5%.

## Iter19 sources side by side (manual, descriptive)

| Source | Pair | Pos Y | Neg Y | Gap | Empty | Occupied | Positive | Negative | Occ-to-empty | Flips |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 4UruOwdoyu8 | blue-gray/black | 113.4 | 39.6 | 73.8 | 47/47 | 7/49 | 4/29 | 3/20 | 36/49 | 0/49 |
| A134UobahAw | white/black | 241.6 | 133.6 | 108.0 | 40/46 | 32/50 | 18/26 | 14/24 | 10/50 | 1/50 |
| FT_HXViJxqE | white/blue | 252.0 | 148.0 | 104.0 | 48/49 | 31/47 | 19/23 | 12/24 | 7/47 | 6/47 |
| w2iF-lNTzMs | white/red | 194.6 | 32.6 | 162.0 | 43/43 | 20/53 | 17/28 | 3/25 | 19/53 | 7/53 |
| bG-n41zS19g | cream/black | 151.6 | 59.1 | 92.6 | 43/51 | 13/45 | 6/26 | 7/19 | 12/45 | 5/45 |
| AXm7pL3y2vQ | white/black tilted | 39.5* | 27.3* | 12.2* | 20/27 | 9/21 | 7/12 | 2/9 | 10/21 | 0/21 |

*AXm7pL3y2vQ sign samples land off checker on the tilted board;
its Y values are not checker luminance and are excluded from
luminance reading. A134UobahAw negative Y is inflated by highlights.

## Color-pair table, pooled pristine iter15 to iter19 first-eval

Manual corners, 118 frames, 31 sources, each source once, descriptive
only. Overall occupied 699/1434 = 48.7%, empty 1290/1398 = 92.3%,
positive 410/728 = 56.3%, negative 289/706 = 40.9%. Excluding Japan:
occupied 696/1371 = 50.8%, positive 408/697 = 58.5%, negative
288/674 = 42.7%. Selected pairs (full table in metrics JSON):

| Pair | Frames/src | Empty | Occupied | Positive | Negative | Occ-to-empty | Flips |
|---|---:|---:|---:|---:|---:|---:|---:|
| white/dark blue | 9/2 | 101/102 | 105/114 = 92.1% | 50/54 | 55/60 | 5/114 | 0/114 |
| cream/maroon | 4/1 | 40/49 | 39/47 = 83.0% | 20/21 | 19/26 | 0/47 | 1/47 |
| white/gray | 4/1 | 54/54 | 32/42 = 76.2% | 23/23 | 9/19 | 3/42 | 1/42 |
| white/blue | 7/2 | 79/81 | 64/87 = 73.6% | 38/44 | 26/43 | 10/87 | 9/87 |
| white/black | 22/7 | 226/256 | 159/272 = 58.5% | 91/136 | 68/136 | 54/272 | 13/272 |
| white/red | 17/3 | 216/222 | 81/186 = 43.5% | 69/93 | 12/93 = 12.9% | 70/186 | 23/186 |
| cream/red | 14/4 | 146/171 | 69/165 = 41.8% | 47/87 | 22/78 | 57/165 | 27/165 |
| cream/black | 4/1 | 43/51 | 13/45 = 28.9% | 6/26 | 7/19 | 12/45 | 5/45 |
| red/black | 6/2 | 67/69 | 12/75 = 16.0% | 4/38 = 10.5% | 8/37 | 43/75 | 9/75 |
| blue-gray/black | 4/1 | 47/47 | 7/49 = 14.3% | 4/29 | 3/20 | 36/49 | 0/49 |
| black/maroon | 5/1 | 43/53 | 9/67 = 13.4% | 4/35 | 5/32 | 9/67 | 41/67 |
| light blue-gray/black | 3/1 | 31/33 | 5/39 = 12.8% | 2/20 | 3/19 | 18/39 | 3/39 |
| black/red (Japan, sign-ambiguous) | 5/1 | 52/57 | 3/63 = 4.8% | 2/31 | 1/32 | 42/63 | 8/63 |

Three distinct failure shapes, do not merge them:

1. Mid/dark positive vanishes (blue-gray/black, light blue-gray/
   black, red/black with positive median Y about 51 to 55):
   occupied-to-empty dominates, flips near zero, DP borne-off sink
   large (red/black mean predicted borne-off +12.00, positive on
   points 3.00 of true 14.17). The model has an absolute-luminance
   prior for positive: a positive set at Y 50 to 115 on a light
   field is below its positive template and also matches no
   negative template strongly enough, so it reads empty.
2. Dark saturated negative vanishes or flips (white/red negative
   12/93, to-empty 54, flips 22; all221 white/burgundy negative
   0/35, to-empty 32/35). Same absolute-template problem on the
   negative side for saturated red at Y about 33 to 49.
3. Close-luminance sign flips (black/maroon gap 1.6, flips 41/67;
   all221 grey/brown occupied 3/52, flips 44/52). Different
   mechanism, already targeted by hard18 hue_close_lum. Blue-gray
   is not this: its gap is 73.8 and flips are 0.

Luminance association across the 30 non-Japan pristine sources
(manual, descriptive, confounded by field, resolution, difficulty):
Spearman positive Y vs positive accuracy 0.57, positive Y vs
occupied accuracy 0.59, gap vs occupied accuracy 0.49, negative Y
vs negative accuracy 0.03. Positive-Y bands: Y under 130 (10
sources, 34 frames) occupied 113/423 = 26.7%, positive 63/223 =
28.3%; Y 130 to 180 (4 sources) occupied 100/158 = 63.3%; Y 180+
(16 sources) occupied 483/790 = 61.1%, positive 288/392 = 73.5%.
Absolute positive luminance predicts collapse better than the gap.
Counterexamples keep this honest: a dim-exposure white/black source
at positive Y 85.4 still reads occupied 31/42 = 73.8% (relative
contrast preserved), and cream/red at Y 132.8/105.7, gap 27.1 reads
27/31 = 87.1%. So it is absolute luminance interacting with hue and
point/field match, not luminance alone.

all221 descriptive context (manual, existing iter14 file, not
selection): occupied 1721/2702 = 63.7%, positive 1003/1357 =
73.9%, negative 718/1345 = 53.4%, empty 2467/2602 = 94.8%.
Red/black there is 116/284 = 40.8% occupied, grey/brown 3/52,
white/black 742/990 = 74.9%. No blue-gray source exists in all221;
the family is only in the iter18 and iter19 pristine sources.

## Synthetic sweep (diagnostic, not real accuracy)

Standalone iter18 renderer, frozen v14, DP decode, 120 boards per
cell. Blue-gray hue scaled to target positive Y, black negative
Y about 40, white field, blue and black points, clean slice:

| Pos Y | Occupied | Positive | Negative | Occ-to-empty | Flips | Empty |
|---:|---:|---:|---:|---:|---:|---:|
| 85 | 643/1425 = 45.1% | 196/735 = 26.7% | 447/690 | 390 | 326 | 1455/1455 |
| 100 | 846/1499 = 56.4% | 315/731 = 43.1% | 531/768 | 377 | 229 | 1381/1381 |
| 113 | 912/1486 = 61.4% | 374/738 = 50.7% | 538/748 | 327 | 186 | 1394/1394 |
| 130 | 981/1458 = 67.3% | 442/727 = 60.8% | 539/731 | 303 | 97 | 1422/1422 |
| 150 | 1077/1431 = 75.3% | 533/723 = 73.7% | 544/708 | 235 | 22 | 1449/1449 |
| 180 | 1241/1456 = 85.2% | 648/727 = 89.1% | 593/729 | 138 | 6 | 1424/1424 |
| 220 | 1335/1491 = 89.5% | 723/753 = 96.0% | 612/738 | 99 | 5 | 1389/1389 |
| white control | 1313/1468 = 89.4% | 723/736 = 98.2% | 590/732 | 123 | 1 | 1412/1412 |

Train slice at Y 113: occupied 773/1486 = 52.0%, positive 318/738.
Ablations at Y 113, clean: red/cream points (no point match)
occupied 1033/1493 = 69.2% but flips 366 (raw positive accuracy
16.9%, the DP rescues sign from totals); neutral gray Y 113
occupied 1006/1498 = 67.2%, positive 457/764 = 59.8% (blue hue
costs about 9 points of positive accuracy at equal luminance);
navy field, white/blue points occupied 961/1470 = 65.4% with flips
435 and raw positive accuracy 3.7% (raw strips call blue-gray
negative, DP totals flip some back). Raising negative to Y 70
(gap 43) drops occupied to 755/1478 = 51.1%.

Reading: synthetic reproduces the direction and the mechanism
(positive accuracy is a steep function of absolute positive Y,
empty stays 100%, occupied-to-empty plus flips dominate), but not
the magnitude. Synthetic Y 113 clean occupied is 61.4% versus real
14.3%, and synthetic negative reads 71.9% versus real 15.0%. The
real board adds something the renderer lacks: exact point-color
match for both sets, broadcast compression and chroma subsampling,
checker material and size, or strip registration on this geometry.
A training family built only at synthetic severity may under-teach
the real cell, the same magnitude gap iter18 renderer reported.

Why training missed it, from the standalone renderer code:
`_sample_checker_pair` enforces positive luminance 98 to 252,
negative 15 to 95, gap at least 50, and rejects checker colors
within distance 38 of the field or 24 of a point color, so
point-matched mid-luminance positives are systematically excluded
from augmented and saturated themes. Close-pair families are
grey/brown, red/red, pale grey, green/orange, red/black, mint/grey:
no blue-gray/black. Hard-pair themes have one gray-positive theme
at Y about 150. Hard18 hue_close_lum is gap 2 to 16, a different
cell. Blue-gray at Y 113 with blue and black points sits in a hole
between all of them.

## Concrete fix for a future iteration (no honest-set tuning)

Add one renderer family, `midlum_positive_dark_pair`, and train it
inside the existing hard-theme cap, replacing share rather than
adding on top:

- Positive checker: hue sampled blue, blue-gray, slate, neutral
  gray, red, or green; luminance Y 75 to 140 with mass at 85 to
  125; saturation 0.15 to 0.55 for blue/gray, up to 0.85 for red.
  Negative: black, charcoal, or dark brown, Y 15 to 60. Gap 35 to
  90 by construction, positive always lighter. This is explicitly
  not hue_close_lum (gap under 16) and not faint/translucent:
  opaque matte checkers, normal outline and rings at standard
  material rates, so the cue learned is relative luminance and
  point context, not ghosting.
- Fields: white and cream majority (the failing geometry), plus
  navy, grey, and wood minorities. Points: 50% both point colors
  match the two checker sets within RGB distance 0 to 25
  (blue/black, red/black, gray/black triangles), 25% one matches,
  25% neither (red/cream, white/blue). Remove the point-distance
  rejection for this family only.
- Subvariant at 30% of the family: white/cream positive Y 190+ vs
  saturated dark red or burgundy negative Y 25 to 60, same point
  match rules, covering the white/red negative collapse.
- Slices: clean, train, and a broadcast slice (downscale to 50 to
  75%, chroma-heavy JPEG quality 30 to 60, slight blur) at roughly
  40/40/20, because synthetic clean severity underestimates the
  real cell by about 47 points of occupied accuracy.
- Mix cap: 4 to 6% of total training rows (about 80 to 120 rows in
  a 2000-row plan), taken from hue_close_lum and
  low_contrast_low_stacks share inside the existing 15 to 18% hard
  cap. Theme count at least 24 per training run with disjoint
  held-out theme seeds for the synthetic guardrail slice.
- Sampler guard: log the positive-Y histogram of each training
  epoch and assert at least 4% of rows have positive Y under 140
  with a dark negative; the current sampler can silently produce
  near-zero such rows.
- Loss: no change in the first test. If synthetic family occupied
  rises but positive occupied-to-empty stays dominant, second test
  is an occupied-to-empty penalty multiplier (for example 1.5x on
  the empty class logit loss for occupied strips in this family
  only), pre-registered separately. Do not bundle both changes.
- Guardrails, selection on synthetic plus expanded94 development-set
  only: fresh-seed held-out family slice occupied and positive
  accuracy strictly above v14, general and close synthetic exact
  no regression beyond existing bands, expanded94 auto exact at
  least 11/94 development-set, decline 100% and confident-wrong 0
  development-set, mean predicted borne-off on synthetic boards
  with true borne-off 0 reported as a named metric. Reject on exact
  loss even if family occupied rises, per iter15 to iter19 lesson.
  No all221, pristine, or honest cell is spent designing or
  selecting this; 4UruOwdoyu8 and B7O7UitabM0 stay honest-check
  only and must not be trained on or used to pick the mix.

Longer-term architecture note, not this fix: a board-level relative
color context (per-board checker-color clustering or a sign head
conditioned on the two dominant checker colors) attacks the
absolute-luminance prior directly, but it is a bigger change than a
theme family and should not block the family test.

## Caveats

- Blue-gray evidence is 7 frames from 2 sources. Denominators are
  shown everywhere; do not read 14.3% as a population rate.
- Pooled pristine pairs confound color with field, resolution,
  tilt, and difficulty. Pair table is descriptive diagnosis, not a
  causal ranking and not a selection signal.
- Sign-evidence Y medians can be contaminated by highlights and
  off-checker samples (AXm7pL3y2vQ, A134UobahAw negative). Bands and
  correlations are approximate.
- Synthetic sweep uses one theme per cell (fixed colors, renderer
  jitter only) and the iter18 renderer copy; magnitude does not
  transfer to real boards.
- Japan F12tRMaLh6w remains sign-ambiguous and excluded from
  sign-sensitive conclusions above.
