# Iteration 5: held-out source check for auto corners, perspective quad, stack term

Standalone work in `iter5-corners/`, copied from `iter4-corners/`
(iter4 directories untouched). No repo clone touched, nothing pushed,
frames local only and never committed. Labels: 77 labeled frames,
11 sources. Downstream is the v4 model (`sim-prototype-v4/model_v4.npz`)
with totals DP decoding and decline threshold 0.6, same as the iter4
combined eval. Exact means all 24 points and both bar counts correct.

## Headline numbers

| Corners | Corner mean px vs manual | Within 20 px | Exact | Per-point | Mean corrections | Decline | Confident-wrong |
|---|---|---|---|---|---|---|---|
| manual | n/a | n/a | 0/77 | 64.6% | 9.01 | 100% | 0 |
| iter4 default weights (development-set) | 41.0 | 26.0% | 2/77 | 71.5% | 7.13 | 100% | 0 |
| LOSO, config selected by corner error on other 10 sources | 43.0 | 24.0% | 2/77 | 70.9% | 7.27 | 100% | 0 |
| LOSO, config selected by downstream per-point on other 10 sources | 43.2 | 25.6% | 2/77 | 71.5% | 7.16 | 100% | 0 |

The iter4 default reproduces the checkpoint numbers on the 77-frame
set (corner mean 41.0 px here vs 40.6 px on the older 73-frame set,
downstream 71.5% and exact 2/77, matching). The held-out source
check says the downstream advantage over manual corners is real and
not mainly weight overfitting: LOSO per-point is 70.9 to 71.5%
against 64.6% manual, a 6.3 to 6.9 point gap, with exact still 2/77
and decline still 100%. Corner error under LOSO selection is worse
than the tuned-on-all default (43.0 to 43.2 vs 41.0 px), entirely
because of one fold, Ow_-WNcpLKo, detailed below. Mandatory review
stays; nothing here is close to the target bar.

## Method: what is truly held out and what is not

The detector score is a linear combination of weight-independent
components, so `corner_detect_v5.py` makes the 15 iter4 weights
overridable (`set_weights`, defaults exactly iter4) and caches
components per rectangle and candidate lists per frame. A family of
13 configs was run on all 77 frames: the iter4 default, one-at-a-time
group scalings (template, edge, bar/symmetry, geometry priors, base
row; low and high each), and the new checker-stack term at weights
0.15 and 0.4. Because detection is per-frame, evaluating a config on
a frame does not depend on any other frame, so per-fold selection is
exact for this family: for each held-out source, the config was
selected using only the other 10 sources, once by mean corner error
and once by downstream per-point accuracy, then measured on the
held-out source. Pooling the 11 folds gives the LOSO rows above.

Honesty limits:

- This is held-out conditional on the config family. The family, the
  scaling factors, and the default weights themselves were all chosen
  knowing development results on all 11 sources (iter4 tuning plus
  this iteration's design). A pristine test needs a new source the
  detector design never saw.
- Selection among 13 configs on 64 to 76 training frames is itself
  noisy, and per-source behavior is heterogeneous, so LOSO selection
  sometimes picks a config that is wrong for the held-out source
  (Ow_-WNcpLKo, 41aNoSehfZw below). That is the honest cost of
  selection and is included in the pooled numbers.
- Manual corners mix field, rail, and tray conventions by source
  (iter4 finding), so corner error against them is a flawed
  selection criterion. It is reported because it was the iter4
  objective, not because lower is always better downstream.
- The v4 strip model, warp, and decline threshold were fixed, not
  re-tuned per fold.

## Sensitivity: all 13 configs on all 77 frames (development-set)

| Config | Corner mean px | Within 20 px | Per-point | Exact |
|---|---|---|---|---|
| default_iter4 | 41.0 | 26.0% | 71.5% | 2/77 |
| template_low (x0.6) | 42.1 | 25.6% | 70.9% | 1/77 |
| template_high (x1.6) | 50.6 | 22.4% | 67.4% | 1/77 |
| edge_low (x0.4) | 50.1 | 22.4% | 67.8% | 1/77 |
| edge_high (x2.5) | 41.5 | 26.6% | 72.7% | 2/77 |
| bar_sym_low (x0.4) | 49.4 | 24.7% | 68.2% | 1/77 |
| bar_sym_high (x2.5) | 42.6 | 22.7% | 70.7% | 2/77 |
| geom_low (x0.4) | 50.3 | 22.7% | 70.6% | 2/77 |
| geom_high (x2.5) | 44.3 | 26.9% | 70.3% | 1/77 |
| base_off | 43.4 | 24.4% | 70.9% | 1/77 |
| base_high (x2) | 45.9 | 24.7% | 71.1% | 2/77 |
| stack_015 | 42.7 | 26.0% | 71.9% | 2/77 |
| stack_04 | 43.1 | 25.0% | 69.5% | 1/77 |

Reading: the iter4 weights sit near a local optimum for corner
error (only edge_high and geom_high come close, neither beats it),
and most directions degrade both metrics, which is consistent with
weights that were tuned on this set but not wildly overfit to it.
Two configs beat the default downstream on the development set,
edge_high (72.7%) and stack_015 (71.9%). The LOSO check below shows
neither gain survives source holdout, so neither should be adopted
on this evidence.

## Per-source LOSO results

Corner mean px and downstream per-point on the held-out source.
Sel-C is the config selected by corner error on the other 10
sources, Sel-D by downstream per-point on the other 10.

| Source | n | Sel-C config | Sel-C corner | Sel-C per-point | Sel-D config | Sel-D corner | Sel-D per-point | Default corner | Default per-point | Manual per-point |
|---|---|---|---|---|---|---|---|---|---|---|
| 41aNoSehfZw | 13 | default_iter4 | 32.7 | 79.2% | stack_015 | 36.0 | 73.7% | 32.7 | 79.2% | 74.4% |
| 6KkgZf582ro | 11 | default_iter4 | 26.0 | 64.8% | edge_high | 26.2 | 64.8% | 26.0 | 64.8% | 62.5% |
| DZvi938AG-k | 1 | default_iter4 | 60.1 | 37.5% | edge_high | 60.4 | 41.7% | 60.1 | 37.5% | 45.8% |
| Ow_-WNcpLKo | 11 | edge_high | 49.2 | 52.7% | edge_high | 49.2 | 52.7% | 34.8 | 56.8% | 71.6% |
| PPu38oxZNaE | 6 | default_iter4 | 30.9 | 63.9% | edge_high | 26.9 | 72.9% | 30.9 | 63.9% | 64.6% |
| a-NjHUOIo8w | 7 | default_iter4 | 63.0 | 75.0% | edge_high | 59.9 | 78.0% | 63.0 | 75.0% | 50.6% |
| b8Ncyz-tht0 | 2 | default_iter4 | 46.0 | 75.0% | edge_high | 46.2 | 95.8% | 46.0 | 75.0% | 79.2% |
| cKO7bBCb7II | 13 | default_iter4 | 49.3 | 81.4% | edge_high | 50.4 | 83.0% | 49.3 | 81.4% | 63.1% |
| d6rmNTK5zH8 | 2 | default_iter4 | 41.7 | 72.9% | edge_high | 41.4 | 68.8% | 41.7 | 72.9% | 47.9% |
| rACn3XKLOMM | 9 | default_iter4 | 52.1 | 78.7% | edge_high | 52.1 | 76.9% | 52.1 | 78.7% | 57.4% |
| wikimedia-commons | 2 | default_iter4 | 44.8 | 64.6% | edge_high | 43.9 | 66.7% | 44.8 | 64.6% | 77.1% |

Per-source failures and patterns:

- Ow_-WNcpLKo is the dominant failure and the reason LOSO corner
  error exceeds the default. Auto corners lose badly to manual
  downstream on this source under every config tried (default 56.8%
  vs manual 71.6%), and edge_high, selected by both criteria when
  Ow is held out because it is good on the other sources, is the
  worst of the three on Ow itself (49.2 px, 52.7%). Source-level
  heterogeneity, not frame noise: a weight change that helps 10
  sources hurts this one. Iter4 already flagged Ow top and bottom
  anchoring; it remains unsolved.
- Corner-selected LOSO picks the default in 10 of 11 folds, which
  says the iter4 weights are at least a stable corner-error optimum
  across source subsets. Downstream-selected LOSO picks edge_high in
  10 of 11 folds, yet pooled downstream only ties the default
  (71.5% both), because edge_high gains on PPu38oxZNaE, a-NjHUOIo8w,
  b8Ncyz-tht0, and cKO7bBCb7II are offset by losses on Ow_-WNcpLKo,
  d6rmNTK5zH8, and rACn3XKLOMM, plus the stack_015 pick losing
  5.5 points on 41aNoSehfZw. Do not adopt edge_high.
- Auto beats manual downstream on 7 of 11 sources under the default,
  with large gains where manual corners are tray-inclusive
  (a-NjHUOIo8w +24.4, d6rmNTK5zH8 +25.0, rACn3XKLOMM +21.3,
  cKO7bBCb7II +18.3 points). Auto loses on Ow_-WNcpLKo (-14.8),
  wikimedia-commons (-12.5), DZvi938AG-k (-8.3, n=1), and
  b8Ncyz-tht0 (-4.2, n=2). The small-n sources should not drive
  decisions.
- Corner error and downstream disagree by source, as in iter4:
  a-NjHUOIo8w has 63.0 px corner error and 75.0% per-point, while
  Ow_-WNcpLKo has 34.8 px and 56.8%. Corner error against the
  current manual labels is not a reliable proxy for warp quality.

## Checker-stack vertical term (checkpoint idea, Ow_-WNcpLKo test case)

Implemented in `corner_detect_v5.stack_term`: mean horizontal
gradient at point-column centers on expected checker boundary rows
(top + k*d and bottom - k*d for k = 1..5, d = 0.078 of field width)
minus the same at rows offset half a diameter toward the center.
Default weight 0 (off, iter4 behavior preserved); tested at 0.15
and 0.4 in the sweep.

Result: rejected at these settings. Development-set downstream rises
slightly at weight 0.15 (71.9% vs 71.5%) with worse corner error
(42.7 vs 41.0 px), falls at 0.4 (69.5%), and on the Ow_-WNcpLKo
test case it makes both metrics worse (corner 34.8 to 42.2 px at
0.15, per-point 56.8% to 56.1%; 40.7 px and 54.9% at 0.4). LOSO
selected it once and lost 5.5 per-point points on that fold.

Diagnostic before the sweep: sampled at the default auto rectangle,
the term peaks near zero shift for 41aNoSehfZw frames (signal exists
when anchoring is already right) but is negative at zero shift for
Ow_-WNcpLKo and PPu38oxZNaE frames, peaking around plus or minus
10 working px in bottom position, about half a checker diameter.
That suggests the diameter assumption (checker diameter equals
column pitch) is wrong for those boards, or checker stacks overlap
so boundaries are not at pitch intervals. A usable version needs
the stack period estimated per frame (for example by scanning d)
rather than fixed at 0.078 of width, and probably only the first
boundary row, which is the one tied to the base edge. Not pursued
further in this time box.

## Perspective quad prototype

`quad_detect.py` generalizes every score component to bilinear board
coordinates (u across, v down): template, bar, symmetry, and base
rows sampled at bilinear(u, v); side edge support sampled along the
quad sides; side contrast from u/v offset strips; same geometry
priors on mean edge lengths. The rectangle detector initializes the
quad and pattern search moves the 8 corner coordinates (steps 16
down to 2 working px, plus shift and scale moves).

There are no labeled tilted frames: all 77 manual quads are
axis-aligned. Evaluation is therefore synthetic tilt of real frames
(`perspective_eval.py`): two known perspective warps applied to the
first labeled frame of each source (11 frames, 22 tilted images),
manual corners transformed by the same homography. This measures
tilt recovery under interpolation and background fill, not real
phone-photo accuracy. Tilted images were written to /tmp only.

| Set | Corners | Corner mean px | Corner median px | Within 20 px | Exact | Per-point | Mean corrections |
|---|---|---|---|---|---|---|---|
| untilted, 11 frames | manual | n/a | n/a | n/a | 0/11 | 64.8% | 8.91 |
| untilted | rect | 37.3 | 31.0 | 36.4% | 1/11 | 66.7% | 8.45 |
| untilted | quad | 38.3 | 31.0 | 36.4% | 1/11 | 68.2% | 8.09 |
| tilt mild, 11 frames | manual (transformed) | n/a | n/a | n/a | 0/11 | 64.8% | 8.91 |
| tilt mild | rect | 77.9 | 45.2 | 27.3% | 0/11 | 54.9% | 11.27 |
| tilt mild | quad | 72.0 | 32.1 | 29.5% | 0/11 | 59.1% | 10.45 |
| tilt strong, 11 frames | manual (transformed) | n/a | n/a | n/a | 0/11 | 64.0% | 9.09 |
| tilt strong | rect | 130.9 | 71.5 | 2.3% | 0/11 | 45.1% | 13.55 |
| tilt strong | quad | 128.1 | 71.7 | 4.5% | 0/11 | 43.2% | 14.18 |
| tilted pooled, 22 images | manual (transformed) | n/a | n/a | n/a | 0/22 | 64.4% | 9.00 |
| tilted pooled | rect | 104.4 | 57.3 | 14.8% | 0/22 | 50.0% | 12.41 |
| tilted pooled | quad | 100.0 | 47.1 | 17.0% | 0/22 | 51.1% | 12.32 |

Decline is 100% and confident-wrong 0 in every row.

Reading: quad refinement helps where the rectangle initialization is
in the right basin. On mild tilt it improves per-point by 4.2 points
and median corner error from 45.2 to 32.1 px; excluding one
catastrophic frame per tilt (frame mean error over 150 px), mean
corner error improves from 46.4 to 39.8 px (mild, 10 frames) and
62.9 to 59.1 px (strong, 8 frames). It also slightly helps untilted
frames downstream (68.2% vs 66.7%), consistent with absorbing small
broadcast camera skew. But it cannot recover catastrophic rectangle
initializations, which are the dominant strong-tilt failure:
b8Ncyz-tht0 mild rect error 392.5 px, Ow_-WNcpLKo strong 384.2 px,
b8Ncyz-tht0 strong 342.9 px, a-NjHUOIo8w strong 209.6 px, and quad
refinement moves those by only a few px. On strong tilt overall,
quad downstream is slightly worse than rect (43.2% vs 45.1%) despite
slightly better mean corner error, because refinement optimizes the
grid score, not the strip model.

Blockers for real tilted photos, in order:

1. Quad candidate generation, not refinement. The rectangle candidate
   stage assumes axis-aligned long edges; under strong tilt it locks
   onto overlay panels or subregions. A tilted detector needs quad
   proposals, for example from line segment detection and vanishing
   points, or a coarse grid search over trapezoid parameters scored
   by the same template, with the current refinement as the last
   stage.
2. Geometry priors fight foreshortening. Aspect, height-fraction,
   and width-fraction priors are calibrated on overhead broadcast
   framing; a phone photo at an angle legitimately violates them.
   They need weakening or re-centering for quad mode, which then
   needs its own held-out check.
3. No real tilted labeled data. Synthetic tilt keeps broadcast
   lighting, overlays, and checker appearance, and adds interpolation
   blur and flat background fill. Phone photos will differ in all of
   those. Labeling even 20 to 30 real tilted photos would change
   this from a prototype check to a measurement.
4. Runtime: about 3 seconds per frame for rect plus quad refinement
   in this environment, on top of downstream inference.

## Recommendations

1. Keep iter4 default weights. LOSO says they generalize across
   sources about as well as anything in the tested family; edge_high
   and stack_015 development gains do not survive holdout.
2. Quote auto-corner downstream as LOSO 70.9 to 71.5% per-point,
   exact 2/77, decline 100%, not the development-set 71.5% alone,
   and note the family-conditional caveat until a truly new source
   is measured.
3. Ow_-WNcpLKo is the corner problem to solve next, not global
   weights. Its auto rectangle is consistently wrong in a way manual
   corners are not, and global weight changes trade it against other
   sources. Inspect its frames against the grid template directly.
4. If the stack term is revisited, estimate stack period per frame
   and use only the first boundary row; fixed pitch diameter is
   wrong on the sources that need anchoring help.
5. For tilted input, build quad candidate generation before more
   refinement tuning, and label real tilted photos. The current
   quad refinement is a reasonable last stage and a mild-tilt win,
   not a tilted-photo solution.
6. Re-annotate manual corners to one inner-field convention if
   corner error remains a selection metric; it currently
   anti-correlates with downstream quality on key sources.

## Files

- `corner_detect_v5.py`: iter4 detector copy with overridable
  weights, per-rectangle component cache, frame reuse, and the
  optional stack term (default off; default behavior reproduces
  iter4 exactly on checked frames).
- `loso_sweep.py`: 13-config sweep, LOSO selection by both criteria,
  downstream v4 DP. Runtime about 16 minutes in this environment,
  detection dominated.
- `metrics-loso-iter5.json`: per-config and per-source tables, LOSO
  folds and pooled numbers.
- `per-frame-loso-iter5.jsonl`: per-frame manual, default, and both
  LOSO-selected corners with errors and per-point correct counts.
- `quad_detect.py`: perspective quad score and refinement.
- `perspective_eval.py`: synthetic tilt evaluation, about 2 minutes.
- `metrics-perspective-iter5.json`, `per-frame-perspective-iter5.jsonl`:
  perspective summary and per-frame corners.
- `eval_corners.py`, `eval_downstream.py`: copied from iter4,
  unchanged, for reference.
- `loso-sweep.log`, `perspective-eval.log`: run logs.
