# Iteration 8 corners and eval harness (worker E, 2026-12-12)

Corner correction only, no model tuning. Model is v6 phase A
(iter6-train/sim-prototype-v6/model_v6_phaseA.npz, identical hash to
iter6-train/model_v6.npz). Exact means all 24 points and both bar
counts correct, totals DP decoding, decline means min chosen strip
probability below 0.6. Decline is 100% and confident-wrong is 0
under both definitions (iter7 combined: not declined and wrong;
strict: mean confidence at least 0.90 and min at least 0.75 and
wrong) in every cell below. Frames are local only, never committed.
Mandatory Board/Photo review retained. Shared labels, checkpoint,
manifest, and PR were not edited; coordinator merges.

Provenance flag: new16 was first evaluated in iter7 (auto corners).
This iter8 manual refit is a corner-corrected re-evaluation, not a
first evaluation and not a held-out claim for the refit numbers.
The refit used downstream-independent geometry only: field edges,
triangle bases, checker tangents, bar spine edges, gradient
projection peaks, and canonical point-center tick overlays. No
model predictions were consulted and no rectangle was adjusted
against model output. Auto corner values from iter7 files were seen
during inventory, as in iter6 and iter7, but were not used as a
target.

## Audit for rough corners

Of 124 labeled frames, 93 carry corners_refit_iter6 and 15 carry
corners_refit_iter7. The only labeled rows with no refit flag are
exactly the new16 rows, so no other rough-corner frames were found
by that audit and no refit-flagged row was touched.

## Refit method and rectangles

Inner playing field convention, TL TR BR BL original pixels, edges
at the base of the outer points and roughly tangent to outer and
top or bottom checkers, excluding rail, tray, clock, and overlays.
One rectangle per board and camera setup: representative frame with
old rectangle and canonical ticks (centers 38+22i and 188+22i, bar
168, field 24..312), corner and bar zooms with labeled 25 or 50 px
grids, gradient projection peaks for every labeled frame in the
group (consistent within groups, confirming fixed cameras), then
tick verification overlays in overlays/*_refit_ticks.jpg. Estimated
accuracy about 5 to 10 original px per edge, worse for VQWSsSpcGhs.
Full evidence strings are in corners-refit-iter8.json and
refit_corners_iter8.py.

| group | frames | old rect (x0,y0,x1,y1) | refit rect | edge deltas L/T/R/B px | mean corner shift px | confidence |
|---|---|---|---|---|---|---|
| Fk3RNL2RxSg | 5 | 185,35,1015,685 | 190,42,970,686 | +5/+7/-45/+1 | 26.1 | high |
| xzKW7xLlExE | 4 | 375,185,1210,985 | 384,192,1226,978 | +9/+7/+16/-7 | 14.4 | high |
| VQWSsSpcGhs | 4 | 235,55,675,445 | 262,72,688,428 | +27/+17/+13/-17 | 26.7 | medium |
| zndiQmd15B8 green (3600s, 7200s) | 2 | 350,200,1150,920 | 348,246,1142,890 | -2/+46/-8/-30 | 38.5 | high |
| zndiQmd15B8 purple (10800s) | 1 | 330,215,1230,905 | 338,242,1158,890 | +8/+27/-72/-15 | 48.9 | high |

What was wrong: Fk old right edge included tray (rect center 600
versus bar spine center 580, refit center 580). xz old rectangle
was close, about 10 to 16 px narrow. VQ old left and top included
tray and rail and old right cut outer checkers, confirming the
iter7 note that it bounded checker centers. zndi green old top and
bottom included wood rail. zndi purple is a different board and
camera setup from the green frames in the same source, and its old
right edge included the whole right tray, so it gets its own
rectangle; a single per-source rectangle for zndiQmd15B8 is wrong.

Geometry finding: outer point centers align with canonical ticks
on all five boards, but inner ticks drift on VQWSsSpcGhs and both
zndi boards because the real bar gap is narrower relative to point
pitch than canonical renderer geometry, and the VQ right half is
perspective compressed (left half field about 215 px, right half
about 188 px). Rectangles were not fudged to compensate; that
mismatch is a training registration and strip geometry issue, not
a corner measurement error.

## Metrics, v6 phase A

From eval_all_iter8.py, metrics-eval-all-iter8.json, per-frame
files per-frame-iter8-{manual_old,manual_refit,auto}.jsonl.

| subset | mode | exact | per-point | mean corrections | decline | conf-wrong | bar nonzero |
|---|---|---|---|---|---|---|---|
| new16 | manual old | 0/16 | 61.2% | 9.62 | 100% | 0 | 0/2 |
| new16 | manual refit iter8 | 0/16 | 75.0% | 6.44 | 100% | 0 | 0/2 |
| new16 | auto | 1/16 | 75.3% | 6.38 | 100% | 0 | 0/2 |
| unseen31 | manual old | 0/31 | 66.3% | 8.55 | 100% | 0 | 0/8 |
| unseen31 | manual refit iter8 | 0/31 | 73.4% | 6.90 | 100% | 0 | 0/8 |
| unseen31 | auto | 1/31 | 73.1% | 6.94 | 100% | 0 | 0/8 |
| expanded93 | manual (iter6 refit in labels) | 9/93 | 80.3% | 5.03 | 100% | 0 | 2/19 |
| expanded93 | auto | 9/93 | 75.6% | 6.11 | 100% | 0 | 2/19 |
| pristine15 | manual (iter7 refit in labels) | 0/15 | 71.7% | 7.40 | 100% | 0 | 0/6 |
| pristine15 | auto | 0/15 | 70.8% | 7.53 | 100% | 0 | 0/6 |
| all124 | manual old | 9/124 | 76.8% | 5.91 | 100% | 0 | 2/27 |
| all124 | manual refit iter8 | 9/124 | 78.6% | 5.50 | 100% | 0 | 2/27 |
| all124 | auto | 10/124 | 75.0% | 6.31 | 100% | 0 | 2/27 |
| bar nonzero rows (27) | manual refit iter8 | 0/27 | 78.1% | 6.26 | 100% | 0 | 2/27 |
| bar nonzero rows (27) | auto | 0/27 | 75.8% | 6.85 | 100% | 0 | 2/27 |

Per source, new16 only. Exact is 0 in every cell except xz auto
1/4. Decline 100% and confident-wrong 0 everywhere.

| source | frames | manual old pp / corr | manual refit pp / corr | auto pp / corr |
|---|---|---|---|---|
| Fk3RNL2RxSg | 5 | 62.5% / 9.00 | 74.2% / 6.20 | 70.8% / 7.40 |
| xzKW7xLlExE | 4 | 81.3% / 5.00 | 83.3% / 5.00 | 81.3% / 5.25 |
| VQWSsSpcGhs | 4 | 33.3% / 16.50 | 56.3% / 11.00 | 71.9% / 7.00 |
| zndiQmd15B8 | 3 | 69.4% / 7.67 | 90.3% / 2.67 | 79.2% / 5.33 |

Reading: refit manual now matches auto on new16 overall (75.0%
versus 75.3% per-point, 6.44 versus 6.38 corrections) and beats
auto on all124 manual (78.6% versus 75.0%, 5.50 versus 6.31), with
no exact-board gain (still 0/16 new16, 9/124 all). The gain is
concentrated in zndiQmd15B8 (69.4 to 90.3%) and Fk3RNL2RxSg (62.5
to 74.2%). VQWSsSpcGhs remains far below auto under true field
corners (56.3% versus 71.9%), consistent with the perspective and
bar-gap geometry mismatch above; the auto rectangle there is
narrower than the field and effectively pitch-fits the blocks.
Bar nonzero is unchanged at 0/2 on new16 and 2/27 overall, and
new16 bar strip accuracy fell 84.4% to 78.1% (false bar reads on
zero-bar xz frames), so corners do not fix the bar problem.

## Eval harness

eval_all_iter8.py evaluates a given model path on all labeled rows
in manual_old, manual_refit, and auto modes, with subsets
expanded93, pristine15, new16, unseen31, additions (sources in
none of the known sets, reported separate and included in all),
all, and bar_nonzero, plus per-source metrics, occupied and empty
accuracy, and both confident-wrong definitions. Auto corners come
from iter6-combined/auto-corners-108.json plus
iter7-data/auto-corners-pristine-iter7.json by default, with
on-the-fly corner_detect_v4 detection for rows missing from those
files so new additions work without a precomputed corner file
(--no-detect-missing-auto to fail instead). Refit override is
idempotent after the coordinator merges the patch into labels.

Coordinator rerun example:
  python3 eval_all_iter8.py --model <model.npz> \
      [--inference <inference.py>] [--labels <labels.jsonl>] \
      [--refit corners-refit-iter8.json] [--out metrics.json]

Reproduction check: ran with v6 phase A and --check-iter7 before
any label merge. All nine checkpoint iter7 reference cells match
exactly on exact count and within rounding on per-point and
corrections: expanded93 manual 9/93 80.3% 5.03, expanded93 auto
9/93 75.6% 6.11, pristine15 manual 0/15 71.7% 7.40, pristine15
auto 0/15 70.8% 7.53, new16 manual old 0/16 61.2% 9.62, new16
auto 1/16 75.3% 6.38, unseen31 auto 1/31 73.1% 6.94, all124
manual old 9/124 76.8% 5.91, all124 auto 10/124 75.0% 6.31.

## Files for coordinator

- corners-refit-iter8.json: 16 rows keyed source|frame, iter7
  corners-additions style, with old corners, refit corners,
  confidence, method, evidence, edge deltas, mean shift.
- labels-patch-proposed-iter8.jsonl: 16 proposed patch rows,
  match on source_id plus frame_path plus timestamp, set
  board_corners_px_old_estimate, board_corners_px, and
  corners_refit_iter8. Not applied.
- refit_corners_iter8.py: rectangles, evidence, audit assert,
  regenerates both files above.
- eval_all_iter8.py, metrics-eval-all-iter8.json,
  per-frame-iter8-{manual_old,manual_refit,auto}.jsonl.
- overlays/: old rectangle, refit tick verification, and grid
  zooms. Local only, downloaded frames never committed.

## Blockers and next steps

- Exact-board rate did not move: 0/16 new16 manual refit, 9/124
  all manual refit, decline still 100%. Corner correction closes
  the manual versus auto gap but is not the accuracy bottleneck.
- VQWSsSpcGhs true-field manual remains 56.3% versus auto 71.9%;
  needs registration-robust training for narrow bar gap and
  perspective-compressed halves, or strip geometry that fits block
  pitch, not corner fudging.
- Bar nonzero still 2/27 overall in every mode; dedicated bar head
  or masked neighbor zones still needed.
- After coordinator merges the patch, manual_old in the harness
  equals manual_refit on new16 and --check-iter7 no longer applies
  to the new16 and all manual_old cells, by design.
