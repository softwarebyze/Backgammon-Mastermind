# Iteration 12 worker: handheld corners product flow

No em dashes. Frames local only, never committed. Nothing
pushed, checkpoint and labels untouched, work only in
iter12-corners. Mandatory review retained. Quad refinement
and the rect versus quad gate were not retried. The
catastrophic gate was not re-tuned.

Base note: feat/offline-board-import moved to b22a81f, "fix:
align angled board photos using checker rims and hinge
edges" (PR #397 side). Noted, not assumed to solve handheld
corners, not evaluated here. It should be treated as another
initialization candidate behind the same routing and review,
and evaluated on held-out sources split by source before any
default changes.

## Deliverable 1: product flow spec

PRODUCT-FLOW-manual-corners-iter12.md is the integration
ready spec. Summary of decisions:

- Landscape, end-on, and diagonal route to manual corners
  by default, even if the gate would accept. Portrait is
  the only route where a detector pick may prefill, and
  only at gate warn (flagged, rough guess banner, per-corner
  confirmation) or accept (confirmation still required).
- Gate decline routes to a neutral inset quad, not the
  declined pick, so a catastrophic outline does not anchor
  the user. Detector error or timeout over 1.5 s also routes
  manual; landscape library import skips the detector.
- Retrospective routing on n=34: 24 manual by landscape or
  diagonal, 9 manual by gate decline, 1 flagged prefill at
  34.4 px error, 0 unflagged prefill, 0 catastrophic picks
  prefilled. Cost accepted: 6 picks under 50 px route to
  neutral manual placement.
- Manual screen: 44 pt handles with magnifier loupe, no
  rectangle constraint and no snapping, geometry validity
  only (convex, area, edge ratios; strong perspective and
  nonrectangularity are valid), field versus case guidance
  with warped preview caption about trays, near-edge choice
  plus Rotate and review-screen Flip for orientation,
  one-step undo and Reset, VoiceOver adjustable handles.
- Guided capture: pre-capture outline and copy (upright,
  fill outline with field not trays, clear hands and cups,
  glare, steady), live hints for too small, cropped,
  diagonal, blur, and glare that never block capture, and
  a once-only retake hint after decline. Hint thresholds in
  the spec are usability starting values, not validated
  accuracy thresholds.
- Integration contract: pure routing function over image
  orientation, source, gate tier, detector quad, and near
  edge; result type with per-corner drag distance and time
  on screen; telemetry without image content; 10 acceptance
  tests. No numeric confidence is ever displayed. Every
  route ends in Board/Photo review before save.

## Deliverable 3: labeling attempt

Reviewed the 34 downloaded Wikimedia frames in iter11
frames-local that were not used in iter11 labels, plus the
closest candidates at full size with grid overlays. None
reconciles to an exact 15/15 position: most are small,
crowded, empty, diagram, or cropped boards. Five closest
candidates are proposed as quarantined additions only, with
provenance, in labels-additions-proposed-iter12.jsonl and
manifest-additions-proposed-iter12.jsonl: Hammond Central
Asia 34 (foreground board cropped, background hand occluded),
Karpow 1986 Dubai (board cropped left and bottom), Alia
yacht (portrait end-on cropped at left), 37g9f Hannover
(close crop beyond frame), Two men 0781c (small diagonal,
stacks not countable). No position label was guessed, and
no new corner label is proposed because every candidate
board is cropped or occluded at a corner. Position-labeled
tilted downstream remains n=7 with held-out n=2. Getting
more exact tilted positions needs new sources, ideally
starting positions or sparse endgames photographed whole,
not more street scenes.

## Deliverable 2: case-board simulation

Renderer variant: iter9 sim_corners case-board renderer
(rails, slot trays, hinge bar band, checker stacks, room
clutter, photometric degradation) with new iter12 target
quads for geometries it could not produce, plus a tray and
rim overlay variant. Seeds 1200000+, disjoint from iter9
train and val and iter10 sim. n=12 per variant, 96 scenes.
Frozen iter9 reranker and iter10 gate, no tuning. Errors are
px at sim scale (704 px landscape, 384 px portrait), so rates
compare to real frames, absolute px do not.

| variant | mean | median | under 50 | catastrophic | gate accept/warn/decline | catastrophic accepted |
|---|---|---|---|---|---|---|
| portrait_endon (control) | 56.0 | 34.5 | 8/12 | 2/12 | 6/0/6 | 0 |
| landscape_sideon (control) | 70.2 | 63.7 | 5/12 | 2/12 | 6/0/6 | 0 |
| landscape_endon | 70.9 | 68.0 | 3/12 | 2/12 | 1/0/11 | 0 |
| diagonal25 | 123.7 | 125.0 | 0/12 | 10/12 | 0/1/11 | 0 |
| diagonal45 | 188.3 | 183.3 | 0/12 | 12/12 | 1/1/10 | 1 |
| small_sideon | 59.1 | 61.2 | 5/12 | 2/12 | 5/1/6 | 0 |
| lowangle_sideon | 99.6 | 102.2 | 0/12 | 7/12 | 2/2/8 | 1 |
| sideon_case_trays_rim | 42.6 | 28.4 | 8/12 | 1/12 | 5/4/3 | 0 |
| all | 88.8 | 77.2 | 29/96 | 38/96 | 26/9/61 | 2 |

Failure modes, measured:

- Diagonal is a hard geometry failure, matching real 8/8
  catastrophic. Median long-axis error 63.5 degrees at
  diagonal25 and 45.5 degrees at diagonal45: the axis-aligned
  rectangle candidate family cannot represent the board, so
  the pick is a different rectangle, not a near miss. Oracle
  rectangle error is 141.8 and 237.6 px mean, so even the
  best axis-aligned rectangle is catastrophic. Manual quad
  placement is the only correct representation.
- The gate is not safe on diagonal or low-angle sim scenes:
  it accepted 1/12 diagonal45 scenes, which was
  catastrophic, warned on 2 diagonal catastrophic picks,
  and accepted 1 low-angle catastrophic pick. Overall sim
  catastrophic accepted 2/38, warned 2/38, declined 34/38.
  On real frames it declined 23/23 catastrophic. Either
  way, gate accept must not override the landscape,
  diagonal, and end-on manual default in the product spec.
  This is new evidence for that routing rule, from
  simulation, not from re-tuning anything.
- Low angle strong foreshortening (far edge 50 to 75% of
  near, height compressed) is the second hard mode: 7/12
  catastrophic, 0/12 under 50 px, oracle rectangle 59.1 px.
  Guided capture copy about shooting from above the near
  end targets exactly this.
- Landscape end-on in sim is milder than real (2/12
  catastrophic sim versus 8/9 real landscape end-on in
  n=34, median real area ratio 3.6x). The sim end-on board
  still fills much of the frame with clean room clutter;
  real end-on frames are street scenes with people, tables,
  and small boards. Do not use sim end-on to relax routing.
  The gate declined 11/12 sim end-on scenes anyway.
- Small-in-frame side-on expands: median pick area 1.30x
  true field, mean 59.1 px. Move-closer capture guidance is
  the mitigation; gate accepted 5/12 with 0 catastrophic
  accepted.
- Case trays and rim overlay did not confuse the detector:
  best variant at 42.6 px mean, 1/12 catastrophic, median
  area ratio 0.875, median center offset 0.019 of frame.
  Caveat: overlay trays are drawn flat after photometric
  degradation and the rim ring may act as a clean edge cue,
  so this variant likely flatters the detector. It does
  suggest tray extent alone is not the main failure; axis
  geometry and foreshortening are. Field versus case
  confusion remains a manual-placement risk, handled in the
  spec by preview caption, not a detector finding.
- Portrait control reproduces the known route: 8/12 under
  50 px, gate accepted 6/12 with 0 catastrophic accepted,
  declined both catastrophic picks, cost 2/8 good picks
  declined.

New detector idea, multi-rotation reranker, frozen rule
lowest predicted_err_px over rotations -45, -25, 0, 25, 45
degrees, n=6 per variant in sim:

| variant | base mean | multirot mean | base catastrophic | multirot catastrophic | oracle rotation mean |
|---|---|---|---|---|---|
| landscape_sideon | 96.5 | 96.5 | 2/6 | 2/6 | 96.5 |
| diagonal25 | 128.1 | 74.7 | 6/6 | 2/6 | 51.1 |
| diagonal45 | 182.5 | 91.0 | 6/6 | 1/6 | 53.5 |
| landscape_endon | 74.6 | 130.4 | 1/6 | 4/6 | 74.6 |

Simulation verdict: clear diagonal gain, no side-on harm
(it chose 0 degrees on 6/6 side-on), severe end-on harm
because predicted error prefers rotated false boards there.
Oracle rotation means of 51.1 and 53.5 px show selection by
predicted error leaves about 25 to 40 px on the table; a
better cross-rotation scorer is the research direction, not
more rotation angles. Multi-rotation must never run as a
general prefill: at most a flagged initialization when the
board is known diagonal, and only if real held-out diagonal
frames confirm the sim gain. That check follows.

## Adopt or reject

Real check of multi-rotation, frozen sim rule, iter11
diagonal frames split by source plus held-out landscape
end-on as harm control. Held-out here was used in iter11 to
reject quad refinement, so it is validation for this idea,
not pristine in general. Dev is development-set.

| set | n | base mean | multirot mean | catastrophic base to multirot | under 50 |
|---|---|---|---|---|---|
| diagonal dev | 5 | 377.0 | 321.1 | 5/5 to 5/5 | 0 |
| diagonal held-out | 3 | 223.7 | 244.6 | 3/3 to 3/3 | 0 |
| end-on held-out | 5 | 214.6 | 277.2 | 4/5 to 4/5 | 1 |

Per source held-out diagonal: wiki-17-10-17 292.1 to
246.2 px at -25 degrees, wiki-7433789872 248.6 to 357.3 px
at 25 degrees, ThnLywsTfLE 130.3 unchanged at 0 degrees.
End-on held-out worsened on 3/5 and improved on 0/5,
confirming the sim harm signal. The sim diagonal gain does
not transfer: real diagonal boards are small street boards
where rotation does not restore a board-filling side-on
view, and cross-rotation selection by predicted error picks
false boards. Reject multi-rotation reranker. Do not retry
it with more angles or a re-tuned selector on these frames;
a future version needs a cross-rotation scorer trained and
selected on simulation that includes small diagonal street
geometry, then one held-out check.

Adopt: product flow spec with manual corners by default on
landscape, diagonal, and end-on, gate as decline routing
only, guided capture, mandatory review. Adopt the sim
geometry variants as the failure-mode suite for future
detector work, with the tray and rim caveat above. Adopt
the 5 proposed quarantine rows for coordinator merge.
Reject: multi-rotation reranker, any gate override of the
manual default, quad refinement and rect versus quad gate
(unchanged from iter11, not retried), declined-pick
initialization of the manual quad.

## Files

- PRODUCT-FLOW-manual-corners-iter12.md: routing, guided
  capture, manual corner screen, integration contract,
  acceptance tests.
- sim_caseboards_iter12.py, metrics-sim-caseboards-iter12.json, per-scene-sim-caseboards-iter12.jsonl, log.
- eval_multirot_real_iter12.py and metrics file if run.
- labels-additions-proposed-iter12.jsonl (5 quarantined),
  manifest-additions-proposed-iter12.jsonl (5 rows).
- review/: contact sheet and grid overlays for labeling
  review, local only.
- RESULTS-corners-iter12.md, metrics-iter12.json.

## Next steps

1. Integration worker implements the routing table and
   manual screen from the spec; coordinator decides the
   b22a81f evaluation and portrait prefill demotion
   threshold.
2. A landscape and diagonal detector trained on simulation
   that includes the iter12 geometries, validated once on
   held-out sources. Classical refinement remains exhausted.
3. New exact position sources for tilted downstream;
   held-out downstream is still n=2.
