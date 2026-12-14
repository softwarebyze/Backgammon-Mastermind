# Iteration 10 worker: handheld corners

No em dashes. Frames local only, never committed. Nothing pushed,
checkpoint and labels untouched, work only in iter10-corners.
Real corner set is not pristine: iter9 design already inspected
these frames, and iter10 quad objectives were diagnosed against
them. Gate thresholds were selected on simulation, then checked
on real frames; the warn tier reading below is post-hoc on n=14
and is flagged as such.

## Recommendation

Reject all four quad refinement variants. Keep the iter9
reranker rectangle plus iter9 side-snap refinement as the
portrait handheld initialization for mandatory Board/Photo
review, and let the user drag far corners for perspective.
Adopt the catastrophic-pick gate as a decline/warn gate only:
decline to manual corners when margin to the best spatially
distinct alternative is under 15 predicted-error px, or
predicted error over 60 px, or top-10 consensus under 0.5, or
top-5 dispersion over 50 px; otherwise initialize review with
a low-confidence flag. Never auto-accept corners; mandatory
review retained. Reject the reranker for landscape tilted
frames: it was catastrophic on all 4 new landscape frames and
the gate declined all 4, which is the correct behavior.
Rect versus quad gate threshold 0.009 remains unvalidated on
real tilt beyond n=3; warped-real evidence is below.

## Corner set growth

14 corner-labeled frames: iter9 n=10 plus 4 new corner-only
landscape tilted frames from existing local data, no downloads.
New: Backgammon_48176206642_jpg.jpg and Backgammon_game_jpg.jpg
and The_backgammon_board_19418977_jpg.jpg (Wikimedia photos
already local, position quarantined or unlabeled) and
j7k3t_ns6Rk frame_00400s.jpg (Istanbul handheld, corner
quarantined in iter9 as small, re-inspected: board about
560 px wide, corners locatable). Corners are geometry
inspection estimates, approximate 15 to 35 px, no position
labels guessed. 8 further Wikimedia photos were reviewed and
rejected as closeups or cropped (see build_corner_labels_iter10.py).
New frames are strongly tilted: manual nonrectangularity
0.035 to 0.104 versus 0.020 to 0.029 for iter9 portrait frames,
and rectangle approximation of the manual quad already errs
50.8 px mean on the new four versus 11.7 px on iter9 ten.
Perspective is worth more on landscape tilt, and the detector
is worse there. Both facts matter.

## Quad refinement: four variants, all rejected

1. Per-corner pattern search on template eta2 plus edge,
   contrast, bar objective (quad_refine.refine_quad10):
   iter9 n=10 mean 92.1 to 100.1 px, median 65.5 to 75.2.
   Eta2 at the manual quad is low (0.03 to 0.33) because
   checkers occlude points, and eta2 rises with excessive
   far-edge shrink, so the objective rewards cropping the
   board. Oracle rectangle start also degraded.
2. Constrained perspective parameters (far/near shrink, scale,
   translation, shear; refine_quad_constrained): essentially
   neutral. Iter9 n=10 mean 92.1 to 92.4, median 65.5 to 64.8,
   within 50 px 4/10 to 5/10; oracle rectangle start 11.7 to
   12.7 mean. Simulation portrait n=36: reranker 64.9 mean,
   constrained quad 63.8, oracle rect 9.4 to oracle quad 9.0.
   Safe but no real gain; not worth complexity or runtime.
3. Side-line fitting (angle and offset per side, corners from
   intersections): iter9 n=10 mean 92.9, median 63.3, but
   oracle rectangle start 11.7 to 25.8 mean. Side lines chase
   tray and case rails offset from the field edge.
4. Downstream strip-confidence objective over constrained
   parameters (quad_downstream.py, frozen v9): iter9 n=10
   mean 92.7, median 65.3; oracle rectangle 11.7 to 17.6;
   confidence drifts away from the manual quad itself.
   Single-parameter far-shrink sweeps under template,
   downstream, eta-only, and edge-only objectives gave tiny
   oracle gains (11.7 to 11.0 best) and hurt reranker starts
   (91.6 to about 94). The rectangle error is mostly offset,
   not missing trapezoid, so shrink cannot fix it.

Conclusion: classical objectives do not identify the true
trapezoid on real handheld frames. A simulation-trained quad
scorer with ranking loss is the remaining route, and it needs
the larger real tilted set first to validate against.

## Real corner errors

Iter9 set, n=10 frames, 6 sources:

| method | mean px | median px | within 50 px | over 100 px |
|---|---|---|---|---|
| reranker | 92.1 | 65.5 | 4/10 | 4/10 |
| reranker plus iter9 refinement | 91.6 | 66.2 | 4/10 | 4/10 |
| constrained quad (v2) | 92.4 | 64.8 | 5/10 | 4/10 |
| per-corner quad (v1) | 100.1 | 75.2 | 4/10 | 3/10 |
| side-line quad (v3) | 92.9 | 63.3 | 5/10 | 4/10 |
| downstream quad (v4) | 92.7 | 65.3 | 4/10 | 4/10 |
| oracle rectangle approx | 11.7 | 11.0 | 10/10 | 0/10 |

Enlarged set, n=14: reranker mean 137.9, median 130.2,
within 50 px 4/14, catastrophic over 100 px 8/14. The increase
is the 4 new landscape frames, all catastrophic (156 to
504 px), confirming portrait-only routing. Portrait subset
n=9: reranker mean 99.2, median 80.0. Landscape subset n=5:
mean 207.7, median 160.1, only the Wikimedia Set photo within
50 px. Error distribution is bimodal: picks are either within
about 50 px or catastrophic; there is no gradual middle to
polish, which is why rejection matters more than refinement.

## Catastrophic rejection gate

Features: predicted error, margin to best spatially distinct
alternative (over 80 px away), top-10 consensus within 50 px,
top-5 dispersion, eta2, side edge minimum. Simulation
portrait n=36, seeds disjoint from reranker training: margin
was the strongest catastrophic signal, AUC 0.82 catastrophic
versus good; dispersion 0.77, consensus 0.69, eta2 0.66,
predicted error only 0.61 and poorly calibrated. Margin sweep
with consensus at least 0.5, dispersion at most 50, predicted
at most 60: margin at least 15 accepted 27/36, good 25/29,
catastrophic 1/4, accepted mean err 40.3 px; margin at least
25 accepted 16/36, good 16/29, catastrophic 0/4, accepted
mean err 26.2 px.

Real margin scale is smaller (median about 10 versus 22.8
sim), so the frozen accept tier (margin at least 25) accepted
0/14 real frames, declining all 8 catastrophic and all 5 good
picks. Safe, useless. The warn tier (margin at least 15, same
other conditions) initialized 2/14, both good (27 and 37 px),
and declined 12/14 including all 8 catastrophic, 3 good, and
1 mid (81 px). That reading is post-hoc on n=14; simulation
says the same tier admits about 1/4 catastrophic picks, so
warn must mean flagged mandatory review, never trust. Adopt
as decline/warn only, per recommendation. Declining is
acceptable; a catastrophic initialization anchors review on
the wrong board.

## Downstream, tilted labeled n=3

Exact 0/3, decline 3/3, confident wrong 0 for every method
and both models. Per-point:

| method | v8 | v9 |
|---|---|---|
| manual quad | 73.6% | 73.6% |
| manual rectangle approx | 59.7% | 59.7% |
| reranker | 62.5% | 61.1% |
| reranker plus iter9 refinement | 63.9% | 63.9% |
| constrained quad | 62.5% | 61.1% |
| rect-quad gate choice | 62.5% | 62.5% |
| oracle constrained quad | 65.3% | 65.3% |

Iter9 reranker plus refinement remains the best automatic
initialization downstream; no quad variant beats it. Manual
quad beats its rectangle approximation by about 14 points,
so perspective is real, but only manual corners capture it
so far. n=3, one frame is a third of the set; treat all
downstream differences under about 5 points as noise.

## Rect versus quad gate validation honesty

Threshold 0.009 fixed from iter7 synthetic LOSO, not tuned
here. Real labeled frames cannot validate it beyond n=3:
manual corners for the other 154 labeled frames are exact
rectangles by refit convention (nonrectangularity median 0,
only the tilted 3 over 0.009). On the tilted 3, manual
nonrectangularity 0.024 to 0.029, gate chooses quad, and quad
beats rectangle downstream 73.6% versus 59.7%. Direction
consistent, n=3, not validation. On the enlarged corner set,
manual nonrectangularity is over threshold on 14/14, but the
constrained quad estimate itself is under threshold on most
frames, so the gate mostly chooses rectangle for automatic
corners and changes downstream by at most 1.4 points.
Warped-real validation (36 labeled frames across sources,
known homography, labels unchanged, frozen v9; not real
tilted photography): at far-edge shrink 0.04, median
nonrectangularity 0.021, matching real tilted magnitude,
true quad downstream 75.0% per-point versus rectangle
74.1%, quad better on corrections 13 frames, rectangle
better 12, tie 11. At shrink 0.08, nonrectangularity 0.044,
quad 74.8% versus rectangle 70.0%, wins 23 versus 9. At
shrink 0.14, nonrectangularity 0.076, quad 75.0% versus
rectangle 58.9%, wins 32 versus 2. Gate chose quad at every
shrink level because nonrectangularity always exceeded
0.009, so gate equals always-quad in this test and the
threshold itself is still not validated; what is validated
is that quad corners matter increasingly with tilt, and
only slightly at real portrait tilt magnitude. Constrained
quad refinement from the rectangle on warped frames hurt:
corner mean 41.0 px versus rectangle 15.8 px at shrink
0.04, downstream 67.6% versus 74.1%.

## Files

- build_corner_labels_iter10.py, corner-labels-iter10.jsonl:
  enlarged corner set n=14 plus reviewed rejections.
- quad_refine.py: objective, per-corner v1, constrained v2,
  side-line v3, nonrectangularity, rectangle approximation.
- quad_downstream.py: strip-confidence quad v4.
- gate.py: gate features, frozen thresholds, tiers.
- sim_eval.py, metrics-sim-iter10.json,
  per-scene-sim-iter10.jsonl: simulation n=48.
- eval_iter10.py, metrics-iter10.json, per-frame-iter10.jsonl:
  real corner set, downstream n=3, gate outcomes.
- warped_gate_eval.py, metrics-warped-gate-iter10.json,
  per-frame-warped-iter10.jsonl: warped-real gate validation.

## Next steps

1. Larger real tilted set, especially landscape and black-field
   boards, with position labels where possible. Every gate and
   quad conclusion above is n=14 corner-only and n=3 downstream.
2. Simulation-trained quad scorer with ranking loss over
   trapezoid candidates, validated on the enlarged real set
   before any adoption; classical objectives are exhausted.
3. Reranker ranking loss and margin calibration: margin is the
   gate signal, and its real scale differs from simulation.
4. Route landscape frames to manual corners by default until a
   landscape detector exists; gate decline already does this.
