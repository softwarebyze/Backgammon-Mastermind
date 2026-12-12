# Iteration 13 base worker: evaluate base b22a81f angled alignment

No em dashes. Mandatory Board/Photo review retained in every
recommendation. Nothing pushed, nothing merged, checkpoint, labels,
manifest and PR body untouched. Repo files read only via ghapi.
Downloaded frames were read locally and never copied or committed.
Synthetic numbers are not real accuracy. Development-set numbers are
flagged where they occur.

## Heads rechecked via ghapi at start

- Base feat/offline-board-import: b22a81f1841e60847ac8b89a82644cb0b43780fb,
  PR #397 head, open draft.
- Loop feat/board-vision-sim-loop: 1e17a4015abbe88f06c793f4d7bfba9c5387ed99,
  PR #408 head, open draft, base ref feat/offline-board-import,
  merge base still 89c8567. Loop is 13 ahead and 3 behind b22a81f.
- Correction to the task framing: 89c8567 to b22a81f is three commits,
  not one. The angled alignment commit is only the third.

## 1. Diff 89c8567 to b22a81f

Three commits, 21 files changed in total by recursive tree comparison.

1. 7affea8, fix: recover flat touching checkers and benchmark 18
   tournament videos. Adds stack-scan.ts (second pass for flat touching
   checkers whose rims merge into shadows) plus tests, broadcasts.md
   benchmark (2/18 exact at video size, 0/18 portrait copies, small
   labeled set), stress-results.md update (synthetic exact 1130 to
   1142 of 4032, development-set), recognize.ts wiring, Maestro flow.
2. 5a6e629, fix: read checker stacks in tournament video screenshots.
   Adds point-model.ts and point-read.ts (strip CNN candidate centers
   for wide or video-band images, bundled weights in
   assets/board-vision/stack-model.json, trainer
   scripts/board-vision/train-stack.py), video-band.ts (isolate a
   landscape player inside a tall screenshot) plus tests, locate-board
   and recognize wiring, broadcasts.md update (40 labeled frames from
   18 matches, 26 exact in each format, 3 of 80 reads wrong with both
   totals at 15, small and partly development-set), README.
3. b22a81f, fix: align angled board photos using checker rims and
   hinge edges. 10 files, +354 -44:
   - src/lib/board-vision/rim-grid.ts (new, 163 lines): the alignment.
   - src/lib/board-vision/gradients.ts (new, 29 lines): strongest RGB
     channel derivative, moved out of recognize.ts unchanged in logic.
   - src/lib/board-vision/locate-board.ts (+41 -6): refinePhoto gate,
     wide slope retry, completeRead acceptance, refineDrawnBox keeps
     the full fit including rimGrid.
   - src/lib/board-vision/recognize.ts (+26 -35): rimGrid reader
     changes, see below.
   - src/lib/board-vision/geometry.ts (+2 -2): rectifyBoard gains
     allowPadding, corners may fall outside the image and sample with
     edge clamp.
   - src/lib/board-vision/types.ts (+1 -1): BoardCalibration gains
     rimGrid?: boolean. Note broadcast?: boolean was added by 5a6e629,
     so types.ts changed in two of the three commits.
   - src/lib/board-vision/locate-board.test.ts (+13): one test, gate
     off for flat and broadcast, tilted blank image rejected.
   - scripts/board-vision/render-checks.ts (+23): three synthetic
     regression tests (tilted polished seed 80003 exact with rimGrid
     true, dim ridged seed 82031 exact, four arrow seeds not
     wrongFull).
   - scripts/board-vision/tilt-results.md (new, 46 lines): claims,
     see below.
   - .maestro/app/photo-import.yaml (+10): after rescan, assert totals
     text White 15/15 and Black 15/15, screenshot.

### What the angled alignment does

Entry conditions, all must hold for refinePhoto in locate-board.ts:
confidence at least 28 from the rail and point score search (a
tentative outline below 28 is only suggested for manual work and never
refined), angledPhoto true, and refineRimGrid returns a quad.
angledPhoto is false for screenGrid, broadcast, or image width over
1.48 times height. Otherwise it requires the longer of the top and
bottom quad edges to exceed 1.15 times the shorter. That is the whole
tilt detector: one edge ratio, no orientation or axis check. The
calibration convention is image-axis TL TR BR BL with 12 columns plus
bar across the width, so the target geometry is a side-on board, near
long edge at the bottom, far long edge narrower at the top, in a
square or portrait-ish photo. It is not an end-on or diagonal solver.

refineRimGrid mechanics:
- Expand the initial quad by 13 percent in board coordinates on every
  side and rectify to 600x500 with edge-clamp padding, so a crop that
  cut off the far row can still see it.
- Rim search independent of predicted columns: radial gradient score
  over 32 directions at radii 13, 15, 17, 19, 21 px (y radius scaled
  0.9), grid step 2 px, middle band y 223 to 277 skipped. A rim needs
  summed aligned gradient over 24 of a possible 32, so roughly 24 of
  32 directions with gradient magnitude at least 16 and alignment over
  0.8. Non-maximum suppression within 27 px. Reject unless 18 to 32
  rims survive. This is a strong full-rim requirement: partial,
  occluded, flat or low-contrast checkers do not count.
- Hinge axis: both bar edges fit together. Forty scanlines, edge
  strength capped at 90, tilt search -0.18 to 0.18 in 0.005 steps,
  bar width 27 to 47 px, score is the weaker of the two edges minus
  penalties for center offset from 300 (0.25 per px) and width offset
  from 36 (0.35 per px). Reject unless best score over 27. This is
  the guard against a one-column shift that still yields 30 disks.
- Outer rows: rims with y under 120 (top) and over 380 (bottom),
  outermost row within 21 px, at least 3 rims per row, row slope at
  most 0.12. Fit pitch 32 to 42 px in 0.25 steps and left edge 5 to
  114, 13 pitches total (12 points plus one bar column), right edge
  482 to 597, midpoint within 8 px of the hinge axis. Cost is squared
  distance to nominal rails at x 62 and 537 times 0.016, plus hinge
  midpoint error squared times 1.4, plus per-rim column assignment
  cost capped at 160, with a rim landing in the bar column or outside
  costing the full 160. New corners sit 17 px beyond the outer rim
  row centers. Both rows are then shifted so the projected midpoint
  matches the hinge axis, rejecting a shift over 28 px. Corners
  outside the image reject. Output barRatio is fixed at 1/13.
- Acceptance: the refined crop replaces the rail crop only if the
  rail crop has barRatio under 0.02 or its read is incomplete, and
  the refined read is complete. Complete means no conflicts, exactly
  30 checkers, exactly 15 white, by the existing recognizeBoard. A
  complete rail read is never replaced. Totals are an acceptance
  gate here, which is exactly the signal the loop treats as
  insufficient on its own, though mandatory review still follows.
- Wide retry: if the first crop is not screenGrid or rimGrid and the
  image is not wide, and side rails are steep (horizontal drift over
  vertical run at least 0.27) or top or bottom edge tilts over 0.075
  of its width, rerun the whole rail search with slope limit 18
  instead of 12 (slope step 0.025, so max slope 0.45 instead of
  0.30). The wide result is used only if it is rimGrid verified and
  the first crop has barRatio under 0.02 or an incomplete read.
- Reader changes when rimGrid is set: checker search spread widens
  from 0.15 to 0.34 of a cell, and if the disk count is not 30 a
  second-pass scanPoints retry runs even for non-video images, with
  guards: a strong rim (support at least 0.8) missing from the retry
  peaks rejects the retry, a peak with support under 0.55 rejects
  it, and a peak extending a stack past its last visible rim rejects
  it. Color mapping for the retry keeps the original brightness
  ordering unless the image is video, fixing a red and blue swap.

### Claims in commit, docs and PR #397 body

- Synthetic tilt slice, tilt-results.md: 168 tilted setups times 6
  conditions, 1008 cases. Exact 228 to 339, incorrect draft 554,
  conflict 14, declined 101. By condition exact: clean 97 to 122 of
  168, dim 70 to 94, glare 10 to 27, hand 4 to 4, arrow 32 to 72,
  padded portrait 15 to 20. All 228 previously exact cases stayed
  exact. No conflict-free incorrect draft had both totals at 15 in
  the final run, with four arrow regressions from development now
  covered by tests. Honest label: synthetic, and a development-set
  regression suite, since the same stress matrix was used across
  these commits and the arrow failures were found and fixed on it.
  The majority outcome is still an incorrect draft, 554 of 1008.
  Synthetic is not real accuracy.
- One physical board: the reported angled photo with metallic rims
  matched in Chrome and WebKit, photo private and not in the repo.
  Mutations of that one photo: development group 7 to 56 of 60 exact,
  additional group 54 of 60, none of the 10 failures at both totals
  15. PR body says 110 of 120 variations matched. Honest label:
  sensitivity on n=1 board, thresholds were presumably developed
  against the development group, so 56 of 60 is development-set and
  54 of 60 is same-board generalization only.
- PR body also claims local pnpm check-all passed and Maestro totals
  check. Not rerun here, repo execution remains blocked in this loop.
- The doc itself says these results cannot predict accuracy on
  independent tournament photographs, and that users must verify.
  That framing is correct and should be kept.

## 2. Should loop geometry adopt any of it

Recommendation: adopt as a candidate, reject as a default. Keep the
iter12 manual-default spec unchanged until this is measured on
held-out real sources through the full pipeline.

Where it helps, in principle:
- Handheld side-on, board filling a square or portrait photo, near
  long edge at the bottom, metallic or high-contrast rims, most
  checkers separated: this is the one geometry the mechanism targets,
  and it attacks a real failure, a rail crop cutting the far row and
  shifting stacks across points. The hinge-axis anchor is a genuinely
  independent check against one-column shifts, which neither the
  loop reranker nor quad refinement had. The 13 percent expansion
  plus padding is a clean way to recover a too-tight crop.
- As a reranker feature or candidate: rim count, hinge score, row fit
  cost and axis shift are exactly the kind of independent geometric
  evidence the loop gate lacks. A candidate quad from refineRimGrid
  can compete with the reranker rectangle and manual quad behind the
  same routing, with gate decline still routing to neutral manual.
- The reader guards (strong rim must survive the retry, no stack
  extension past the last rim, support floor 0.55) are good
  wrong-but-confident hygiene and worth mirroring in loop decode.

Where it hurts or does not apply:
- Diagonal: angledPhoto has no axis check, but the rim and row fit
  assume top and bottom outer rows in the rectified frame. A diagonal
  board rectified from a wrong initial quad will usually fail the rim
  count, which is safe, but a return would be a confident wrong quad
  with no diagonal evidence behind it. Iter12 diagonal was 8/8
  catastrophic real and 10 to 12 of 12 sim. Manual default stands.
- End-on, landscape or portrait: the calibration assumes 12 columns
  across the width. End-on boards put the long axis vertical, so the
  13-pitch fit and hinge axis are the wrong model. Landscape end-on
  is mostly excluded by the width over 1.48 height rule, but a square
  end-on photo passes angledPhoto on edge ratio alone (measured
  below: 2 of 7 landscape end-on manual quads pass the gate). The
  loop guided capture teaches portrait end-on, which this mechanism
  cannot read. Do not let it override the end-on manual default.
- Tilted but small, occluded, glare, hands, flat checkers: the rim
  threshold needs about 24 of 32 radial directions per checker and
  18 to 32 such rims. That is a separated, visible-rim assumption.
  Synthetic hand stayed 4 of 168 exact and glare 27 of 168, so even
  the base claims concede this. On real street and tournament frames
  the port check below shows rim count is the binding rejection.
- Broadcast: explicitly excluded by angledPhoto and by the width
  rule, and 5a6e629 handles wide frames with a different reader.
  No change for broadcast routing. Note the loop all196 set is
  mostly broadcast-like, so this mechanism cannot move that headline.
- Acceptance by complete 15/15 read: conflicts with loop evidence
  that totals do not certify placement (base itself reports 3 of 80
  broadcast reads wrong at both totals 15, and synthetic arrow cases
  produced that failure during development). If adopted, acceptance
  must stay behind mandatory review and must not demote the manual
  corner confirmation. A complete read may rank a candidate first,
  never skip confirmation.
- Fixed barRatio 1/13 and pitch bounds 32 to 42 in a 600 px frame
  assume a standard case board filling the crop. Tray-heavy,
  slot-style or nonstandard boards can be fit to the wrong rails
  while still satisfying rims and hinge.

Net: keep iter12 routing. Add refineRimGrid as one more
initialization candidate for portrait or square side-on only, behind
gate warn or accept plus per-corner confirmation, and log its
diagnostics. Reject any change that lets rimGrid, gate accept or a
complete read override landscape, diagonal or end-on manual default.

## 3. Rebase risk and patch proposal status

Rebase risk, textual: low. Recursive git tree blob comparison at
89c8567, b22a81f and loop head 1e17a40: loop changed 300 files versus
89c8567, every one an added file under scripts/board-vision/, zero
modified existing files. Base changed 21 files. Overlap is empty.
A rebase or merge of the loop branch onto b22a81f should be
conflict-free on file content. Not done here, per task.

Rebase risk, semantic: medium. Loop docs, metrics and the patch
proposal describe a reader and calibration that base has since
changed three times: stack-scan second pass, strip CNN point reader
for wide and video-band images, broadcast and rimGrid calibration
flags, rimGrid spread and retry in recognize.ts, completeRead
acceptance in locate-board.ts. PR #408 body already flags b22a81f as
unevaluated. After any rebase, loop results must be re-stated as
measured against the loop candidate, not against the shipped base
reader, and base claims must not be folded into loop metrics.

Patch proposal iter12-integration/patch-proposal-iter12.diff:
- Textually it still applies conceptually against b22a81f. Its only
  existing-file hunk is the BoardObservation block in types.ts, which
  is byte-identical at 89c8567 and b22a81f, verified from ghapi file
  contents. review-flags.ts and review-flags.test.ts are new files
  and absent at b22a81f, so no collision.
- No hunk breaks. What breaks is meaning, in three places:
  1. BoardCalibration gained broadcast (5a6e629) and rimGrid
     (b22a81f). The proposal does not touch that type, so nothing
     conflicts, but ReaderInfo.flagsAvailable needs an explicit story
     for geometric, broadcast strip and rimGrid reads, since flags
     absent must not render as a clean read.
  2. Thresholds 0.47 and 0.79 and decline cut 0.6 describe the loop
     strip reader at T=1.12 on expanded94, development-set. The base
     reader now includes stack-scan, point-read and rimGrid retry
     paths with different score semantics. The proposal header already
     says re-derive before use; that is now mandatory, not cautionary.
  3. completeRead acceptance in locate-board.ts can replace a crop
     based on a complete 15/15 read before review. The proposal
     decline and flag routing must be reconciled with that path so a
     complete read never suppresses flags, bar confirmation or
     mandatory review.
- The proposal base note predicted angled alignment would touch
  geometry, locate-board or decode rather than types.ts. That was
  mostly right: types.ts changed by one line, BoardObservation not
  at all.

## 4. Standalone port check

Feasible in part, and done. port_rim_grid_eval.py ports
refineRimGrid, angledPhoto, gradients and rectifyBoard logic and
thresholds line for line from the ghapi patches, in numpy and PIL.
Not ported: locateRails, recognizeBoard and the completeRead
acceptance gate, so this measures the refinement as a candidate
generator from a supplied initial quad, not the shipped pipeline and
not downstream position accuracy. Rectified pixels stay float instead
of Uint8ClampedArray rounding, a minor port difference. No repo code
was executed.

Protocol was fixed in the script docstring before running, no
threshold tuning: iter11 corner-labeled new set, n=20, dev 10 and
heldout 10 split by source. Heldout was validation for quad and gate
ideas in iter11 and iter12; this is its first rim-grid look, and it
is development-set for rim-grid decisions from now on. Initial quads:
manual corners, manual shrunk 8 percent to centroid, top edge moved
12 percent toward bottom, manual expanded 8 percent. Corner error is
mean per-corner px minimized over perimeter rotations, as in iter11.
Manual corners are approximate on some frames and may include case
extent, while rim-grid corners hug the field, so px against manual
is a sanity metric, not ground truth for reading.

Real-frame results, per-frame-rimgrid-iter13.jsonl:
- angledPhoto gate on manual quads: 3 of 20 true. By mode:
  landscape side-on 1 of 4, landscape end-on 2 of 7, landscape
  diagonal 0 of 7, portrait end-on 0 of 1, portrait diagonal 0 of 1.
  The width over 1.48 height rule excludes most landscape frames,
  which is most of this set. The two end-on passes confirm the gate
  has no axis check.
- Refinement returned a quad in 9 of 80 runs (2 of 20 manual init,
  7 of 60 perturbed init). Rejections were dominated by rim count
  outside 18 to 32: 65 of 80. Row fit rejected 5, hinge axis 1.
  By mode, perturbed inits: landscape side-on returned 6 of 12,
  diagonal 1 of 21, end-on 0 of 21, portrait modes 0 of 6. Only
  board-filling side-on frames produce enough strong rims.
- Where it returned on perturbed inits, mean corner error went from
  30.5 px init to 34.5 px refined, median refined 33.8 px, improved
  3, worsened 4, under 25 px 1 of 7, under 50 px 6 of 7, catastrophic
  over 100 px 0 of 7. Split: dev returned 2 of 30, refined mean
  23.1 px; heldout returned 5 of 30, refined mean 39.1 px. On manual
  init it moved the quad to 12.3 px and 51.9 px error on the two
  returns, so it is not a no-op on a correct crop and must not
  replace manual corners without the completeRead gate and review.
- No gain is claimed. On this set the mechanism mostly declines,
  which is safe, and where it fires it does not beat the perturbed
  init against manual corners. That does not refute the base claim,
  because this set is landscape street and tournament frames, not
  board-filling square or portrait side-on photos with metallic
  rims, and the shipped pipeline starts from a rail fit and accepts
  only on a complete read. It does refute any expectation that this
  fixes loop handheld, diagonal or end-on corners.

Synthetic companion, port_rim_grid_sim.py: iter9 case-board renderer
plus iter12 target quads, fresh seeds 1300000+, n=12 per variant,
manual, shrink8 and topcut12 inits. Synthetic only, flat rendered
ellipses are not metallic rims, and corner error minimized over
perimeter rotations flatters diagonal and end-on returns, since a
rotated corner assignment would rotate or mirror the read position.
Per-scene results in per-scene-rimgrid-sim-iter13.jsonl.
- Landscape side-on perturbed: returned 8 of 24, refined mean
  12.4 px versus 23.1 px init on returns, improved 7, worsened 1,
  under 25 px 7 of 8, catastrophic 0. This is the mechanism working
  in its target geometry, in simulation only.
- Low-angle side-on perturbed: returned 6 of 24, refined mean
  21.6 px versus 20.1 px init, improved 2, worsened 4. Strong
  foreshortening defeats the row and pitch fit even in simulation.
- Diagonal25 perturbed: returned 4 of 24, refined mean 17.9 px
  versus 19.4 px init, but angledPhoto gate was true on only 6 of
  24 inits and rotation-minimized error hides assignment rotation.
  Not evidence for diagonal use.
- Portrait end-on perturbed: returned 4 of 24, refined mean
  12.3 px versus 17.3 px init, gate true 0 of 24. The shipped
  pipeline would not refine these at all, and the corner assignment
  convention differs. Not evidence for end-on use.
- Manual init returns moved the quad 5.9 to 14.6 px mean by variant,
  confirming refinement is a candidate generator, not a polish step
  for already correct corners.
- Port sanity: the base unit test case (600x500 blank, tilted quad)
  reproduces angledPhoto true, flat quad false, refinement rejected
  on rim count 0, matching locate-board.test.ts expectations.

### Concrete evaluation plan for a real verdict

1. New held-out sources only, split by source before any run, in the
   target geometry: at least 30 board-filling square or portrait
   side-on physical board photos across at least 10 boards, plus
   harm controls: 10 diagonal, 10 end-on, 10 landscape, 10 occluded
   or glare. Exact position labels plus corner labels, quarantine
   anything uncertain, frames local only.
2. Run the shipped locateBoard and recognizeBoard at b22a81f and at
   89c8567 on identical inputs, once repo execution unblocks or via
   the deployed preview build, with mandatory review retained.
   Report exact, per-point, corrections, decline, conflicts and
   wrong-at-15/15 by geometry slice, never pooled only.
3. Pre-register adoption bars before running: rimGrid candidate may
   prefill only if catastrophic returned quads are 0 on harm
   controls, corner error under 50 px on at least 80 percent of
   target-geometry returns, downstream exact or corrections improve
   versus rail-only on held-out target geometry, and wrong-at-15/15
   does not increase. Manual default for landscape, diagonal and
   end-on stays regardless of outcome.
4. Expected metrics if the base synthetic claim transfers at all:
   return rate high only on separated board-filling side-on, exact
   gain concentrated in clean and dim, near zero on hand and glare,
   decline or manual routing elsewhere. If return rate on target
   geometry is under half, or refined corners do not beat rail
   corners downstream, reject and keep iter12 routing as is.

## Files

- RESULTS-base-iter13.md, this file.
- metrics-base-iter13.json, built by build_metrics_iter13.py.
- port_rim_grid_eval.py, real-frame standalone port check.
- port_rim_grid_sim.py, synthetic companion.
- per-frame-rimgrid-iter13.jsonl, per-run real results, no frames.
- per-scene-rimgrid-sim-iter13.jsonl, per-run synthetic results.
