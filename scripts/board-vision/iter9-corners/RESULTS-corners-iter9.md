# Iteration 9 worker: handheld corner detection

No em dashes. Frames local only, never committed. Nothing pushed,
checkpoint and PR body untouched, work only in iter9-corners.
Expanded94 is a development set in part and is flagged as such.
Real frames were never used for training. Renderer design was
informed by failure inspection on the real tilted frames, so the
real corner set is not a pristine held-out set for design choices;
no real corner or position label was fit directly.

## Recommendation

Adopt orientation normalization plus the simulation-trained
candidate reranker for portrait handheld frames only, as an
initialization for mandatory Board/Photo review. Reject the
simulation-trained CNN corner heatmap model. Reject the reranker
as a replacement for the broadcast detector on expanded94.
The rect versus quad gate remains unvalidated on real tilt.

## Corner set growth

10 corner-labeled frames from 6 sources: the 3 iter8
position-labeled tilted frames plus 7 quarantined frames with
geometry-inspected corners (incd4WOsNf0 x3, X0esQxd_3vo x1,
8AP4o_kt-lM x2, phxA2246R9s x1), approximate within roughly
10 to 15 px, no position labels guessed. 6 frames remain
corner-quarantined (X0esQxd_3vo frame 30s cropped at right edge,
j7k3t_ns6Rk x5 small or cropped). See corner-labels-iter9.jsonl
and build_corner_labels.py. No new downloads were needed.

## Diagnosis

Full detail in diagnosis.md. Summary: orientation failure first
(463 to 514 px portrait), then scoring failure after rotation.
Rectangle candidates contain near-true quads (best candidate
15 to 38 px on the labeled three) but the broadcast combined
score at the manual quad is far below wrong quads (36.9 vs 71.1,
43.3 vs 61.0, 41.9 vs 91.5). Causes: signed template
cancellation when both point colors are lighter than a dark
field, explained-std and base-row terms rewarding tray, clock,
and checker rows, bar terms misfiring on wide hinge bars with
clasps and overlays, broadcast geometry priors fighting
foreshortened aspect 0.77 to 0.88 and width fraction 0.36 to
0.82, and strong competing case, tray, and clock rectangles.
A 3-class eta-squared template variant also favored wrong
subregions.

## Methods tried

1. Simulation corner CNN. Scene renderer sim_corners.py draws
   case boards with hinge, slot trays, rails, checker stacks,
   dice, clocks, room and table background, hands, overlays,
   portrait end-on, landscape side-on, broadcast, and overhead
   modes with physical aspect and known field corners.
   Image-order corner heatmap CNN (112x112 input, 28x28x4
   heatmap, deterministic canonical assignment by image aspect
   and near-edge length, assignment exact on all 10 real manual
   quads and 987/1000 sim val). Sim val at epoch 5: mean
   28.2 px, median 17.6 px, portrait median 15.3 px. Real
   corner set: mean 271.5 px, median 166.8 px, only the
   Wikimedia photo within 50 px at 21 px, two assignment flips
   near 800 px. Expanded94 corner error median 349 px.
   Domain gap did not close with richer backgrounds or more
   epochs; predicted quads expand to case outer extent or
   image edges on real scenes. Rejected.

2. Candidate reranker. Portrait frames rotated 90 degrees
   clockwise to canonical landscape. Relaxed rectangle
   proposals (ratio 0.52 to 1.65, 300 candidates, oracle
   median 23 px on the real corner set). Structural features
   per candidate: old score parts, 3-class template eta2 over
   triangle lengths, tip and base row eta, bar band edge and
   contrast, per-side edge and contrast minima, center
   uniformity, outside short-edge gradient, base periodicity,
   geometry, plus within-scene z-scores. MLP trained on
   360 simulation scenes to predict log corner error, selected
   on 140 disjoint simulation scenes: pick mean 69.4 px,
   median 43.0 px, versus old-score pick mean 99.8 px, median
   78.8 px, oracle mean 46.1 px. Classical side-snapping
   refinement (refine.py) gave a small further gain on real
   frames and is included as reranker_refined.

## Real corner errors, n=10 frames, 6 sources

| method | mean px | median px | within 50 px |
|---|---|---|---|
| old auto quad, original | 450.2 | 484.0 | 0/10 |
| old auto quad, orientation normalized | 97.5 | 70.6 | 3/10 |
| old auto rect, orientation normalized | 103.6 | 88.8 | 4/10 |
| CNN heatmap | 271.5 | 166.8 | 1/10 |
| reranker | 92.1 | 65.5 | 4/10 |
| reranker plus refinement | 91.6 | 66.2 | 4/10 |

Per frame reranker errors: 1s28KuVTDO4 27, phxA2246R9s 230,
Wikimedia Set 28, incd4WOsNf0 106/34/30, X0esQxd_3vo 80,
8AP4o_kt-lM 51/165, phxA2246R9s frame 5s 170. Catastrophic
picks remain on phxA2246R9s and the dark overlay frame.
Orientation normalization alone accounts for most of the gain
over the original pipeline; the reranker adds a modest median
gain over orientation-normalized old quad and a large gain on
two of three labeled frames, but loses on phxA2246R9s
(230 vs 75 px).

## Downstream, frozen v8, totals DP, decline below 0.6

Real tilted labeled set, n=3, exact 0/3 and decline 3/3 and
confident wrong 0 for every method:

| method | per-point | mean corrections |
|---|---|---|
| manual quad | 73.6% | 6.67 |
| old auto quad original | 34.7% | 16.33 |
| old auto quad orientation normalized | 43.1% | 14.00 |
| CNN | 38.9% | 15.00 |
| reranker | 62.5% | 9.67 |
| reranker plus refinement | 63.9% | 9.33 |

Expanded94, development set in part, decline 94/94 and
confident wrong 0 for every method:

| method | exact | per-point | mean corrections | corner median px |
|---|---|---|---|---|
| manual | 12/94 | 80.4% | 4.84 | 0 |
| old auto stored (93 frames) | 10/93 | 76.0% | 5.89 | 15.4 |
| reranker | 5/94 | 64.8% | 8.65 | 39.9 |
| CNN | 0/94 | 31.6% | 16.84 | 349.1 |

No confident-wrong regression anywhere; decline is 100%
throughout, so the safety property is preserved by declining,
not by accuracy.

## Rect versus quad gate

Threshold 0.009 was kept fixed from iter7 synthetic LOSO and
not tuned on real tilt. With an orientation-correct
nonrectangularity definition (deviation from the best-fit
rectangle in the quad own orientation, normalized by width):
manual tilted quads have median nonrectangularity 0.031, above
threshold, and manual quad beats its rectangle approximation
downstream on tilted frames (73.6% vs 59.7% per-point, n=3).
Manual expanded94 quads have median nonrectangularity near 0,
only 1/94 above threshold, and quad versus rect downstream is
identical within rounding. Direction is consistent with the
synthetic gate, but n=3 does not validate it. The reranker
output is a rectangle by construction, so the gate is moot
for it; missing perspective correction is a known limitation,
worth about 14 per-point points at true corners on tilted
frames. CNN quads exceed threshold on 10/10 corner frames and
gate equals always-quad there, with no downstream difference
from always-rect. Note the iter8 nonrectangularity definition
(axis-aligned rectangle in canonical order) is broken for
portrait canonical quads and gives values near 0.85; do not
reuse it for portrait frames.

## Files

- diagnosis.md: failure decomposition with measured scores.
- build_corner_labels.py, corner-labels-iter9.jsonl: corner set.
- sim_corners.py: case-board scene renderer.
- corner_cnn.py, train_cnn.py, gen_dataset.py,
  model_corners_iter9.npz, train_cnn_v2sim.log: rejected CNN.
- candidate_features.py, gen_candidates.py, train_reranker.py,
  detect_reranker.py, model_reranker_iter9.npz,
  metrics-reranker-sim.json: adopted-for-portrait reranker.
- refine.py, eval_refine.py: side-snapping refinement.
- eval_iter9.py, metrics-iter9.json, per-frame-iter9.jsonl,
  per-frame-expanded94-iter9.jsonl, eval_iter9.log: evaluation.
Simulation candidate datasets were deleted after training;
regenerate with gen_candidates.py.

## Next steps

1. Quad refinement of the reranker rectangle: generalize
   candidate features to quads and pattern-search corners
   against predicted error, or fit side lines by Hough peaks
   near each rectangle side. Perspective is the largest known
   remaining term at true corners.
2. More simulation candidate scenes and ranking loss; current
   reranker saw only 360 scenes and catastrophic picks remain.
3. Larger real tilted set from the same shorts channel for
   corner-only evaluation, especially black-field boards like
   phxA2246R9s where the reranker fails worst.
4. Keep broadcast detector for landscape broadcast frames;
   route portrait frames to orientation normalization plus
   reranker, with predicted error shown in review.
