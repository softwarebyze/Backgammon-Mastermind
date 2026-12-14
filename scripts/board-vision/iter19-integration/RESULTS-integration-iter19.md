# Iteration 19 integration and corners (2026-12-12)

Candidate unchanged: v14 G36e1a10 point head plus bar head F2e2a275
frozen plus bar DP gamma 2.0 plus bar margin tau 0.55, decline
min-conf 0.6, temperature 1.12. Both owed checks from iteration 18
and the iter18 data flag are done below. Nothing pushed, merged, or
applied; no canonical labels, corners, manifest, or checkpoint were
touched; frames stayed local. Mandatory Board/Photo review retained
in every proposal. No numeric confidence display anywhere. No em
dashes.

Labeling, stated once and applied throughout: every expanded94
number is a development-set number (v14 selection used expanded94
macro/LOSO and the iter16 flag cuts come from expanded94 by LOSO).
The GiYJP2DM2yc refit cell is a second, diagnostic evaluation only,
not a first evaluation, not selection, not training. The iter18
pristine22 numbers are diagnostic only on an already evaluated set.
Synthetic parity from iter18 is fidelity evidence, not real
accuracy.

## Verdicts

1. Float16 expanded94 check (development set): PASS, the owed
   pre-landing check is cleared. Decoded counts are identical to
   float32 on all 94 auto boards and all 94 manual boards
   (development set), exact/per-point/corrections unchanged,
   chosen-prob shift max 0.00270 (development set, auto) and
   0.00255 (development set, manual), decline and confident-wrong
   unchanged. The only nonzero effect is 4 flag-tier flips in 4,888
   strip cells (development set, both modes), every one a strip
   sitting within 0.0006 of a cut. Flag cuts stand, no
   re-derivation needed for float16.
2. GiYJP2DM2yc corner refit (diagnostic, second evaluation):
   CONFIRMED, the frozen manual quad was too wide. Refit corners
   read 97.2% per-point, 0.67 corrections, exact 1/3 on that
   source, versus manual 66.7%, 8.00 corrections, exact 0/3 and
   per-frame auto 93.1%, 1.67 corrections, exact 0/3 (all
   diagnostic, n=3, one source). The coordinator can apply the
   refit quad to the canonical corners before merge; any rerun
   after that is a second evaluation, and these frames must not
   enter training, tuning, or selection.
3. Manual-corners-with-prefill product shape: SUPPORTED as
   prefill plus mandatory corner confirmation, never auto-accept.
   Manual corners beat auto on expanded94 (development set) by
   3.0 points per-point and 0.70 corrections; auto beat manual on
   iter18 pristine22 (diagnostic only) by 5.1 points and 1.23
   corrections, driven by the one bad GiYJ manual quad. Prefill
   value is saved effort and catching gross corner errors, not an
   accuracy claim. Spec notes in patch-proposal-iter19-prefill.md,
   unapplied.
4. Hermes timing: still owed. No hermes or hermesc binary exists
   on this VM and repo compile remains blocked (no node_modules),
   so it is not trivially feasible standalone here. Device
   measurement on the lowest-end target remains a pre-landing
   check, unchanged from iter18.

## Task 1: float16 versus float32 on expanded94 (development set)

Method: the actual shipped-format asset was decoded, not a
re-rounded copy. iter18-integration/weights-v14-f16.bin (398,180
bytes, sha256
db6ae87ed86cb830f3861f292526222d439ecfc5855deb96bd83d29b00cb9605)
header and payload hash verified, payload decoded to float32
params, and asserted byte-equal to the v14 npz params rounded to
float16, tensor by tensor. Frame set and corner maps are exactly
the iter16-flags construction: canonical labels restricted to the
iter14-combined all221 keys, expanded94 subset (94 frames, 14
sources, development set), auto corners from iter11-combined plus
iter12, manual corners iter8 refit over label corners. Same warp,
same sign handling, same bar DP for both precisions; only the
weights differ.

Reproduction gate, run first and asserted in the script: float32
expanded94 auto (development set) exact 11/94, per-point 78.41%
(development set), corrections 5.28 (development set). That
reproduces the required 11/94 and 78.4 (development set) exactly,
so the comparison below is on the right footing. Float32 manual
(development set): exact 11/94, per-point 81.43% (development
set), corrections 4.57 (development set), matching the iter16
honest-metrics table.

| Cell (all development set) | Exact | Per-point | Corrections | Occupied | Empty | Macro pp | Bar nonzero | Bar FP | Decline tau | Confident wrong tau |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| auto float32 (development set) | 11/94 | 78.41% | 5.28 | 65.7% | 91.7% | 74.8% | 10/19 | 0 | 100% | 0 |
| auto float16 (development set) | 11/94 | 78.41% | 5.28 | 65.7% | 91.7% | 74.8% | 10/19 | 0 | 100% | 0 |
| manual float32 (development set) | 11/94 | 81.43% | 4.57 | 67.4% | 96.0% | 78.3% | 8/19 | 0 | 100% | 0 |
| manual float16 (development set) | 11/94 | 81.43% | 4.57 | 67.4% | 96.0% | 78.3% | 8/19 | 0 | 100% | 0 |

Agreement and shift detail (strips 0 to 25, development set):

| Measure (development set) | Auto (development set) | Manual (development set) |
|---|---:|---:|
| Boards with identical counts (development set) | 94/94 | 94/94 |
| Strips with identical counts (development set) | 2444/2444 | 2444/2444 |
| Chosen-prob abs diff mean (development set) | 0.00020 | 0.00020 |
| Chosen-prob abs diff median (development set) | 0.00014 | 0.00014 |
| Chosen-prob abs diff p99 (development set) | 0.00099 | 0.00089 |
| Chosen-prob abs diff max (development set) | 0.00270 | 0.00255 |
| Bar margin abs diff max (development set) | 0.00074 | 0.00044 |
| Bar q-net abs diff max (development set) | 0.00043 | 0.00035 |
| Flag-tier changes (development set) | 3/2444 strips | 1/2444 strips |
| Bar-escalation boards (development set) | 13 to 13 | 15 to 15 |
| Decline state changes at 0.6 plus tau (development set) | 0/94 | 0/94 |

The 4 tier flips (development set), all boundary strips: auto
Ow_-WNcpLKo frame_07800s strip 18, chosen 0.81012 to 0.80986
across the 0.81 needs-check cut (unflagged to needs-check); auto
d6rmNTK5zH8 frame_10800s strip 10, 0.49989 to 0.50045 across the
0.50 priority cut; auto 5iOq4qCi-mM frame_05400s strip 22, 0.49980
to 0.50014 across 0.50; manual PPu38oxZNaE frame_03300s strip 1,
0.52991 to 0.53014 across the 0.53 priority cut. Three of the four
move priority to needs-check, meaning marginally less flagging
under float16 on those strips; none changes a count, a decline
state, or a bar escalation. Tier counts (development set): auto
priority/needs/unflagged 765/1143/536 float32 to 763/1146/535
float16; manual 722/957/765 to 721/958/765.

Interpretation: chosen-prob shifts (max 0.00270, development set)
sit about two orders below the priority-to-needs cut spacing
(0.31 auto, 0.26 manual), same conclusion as the iter18 synthetic
parity set, now confirmed on real frames (development set). The
iter18 parity-fixture guidance still holds with one refinement:
chosen prob within 0.005 is safe (observed max 0.00270,
development set), counts exact is safe on this evidence, but flag
tiers are not guaranteed exact in general, only near-exact, since
a strip within about 0.003 of a cut can flip. A repo parity
fixture should either pick boards with no strip that close to a
cut or allow tier flips on boundary strips. No flag-cut
re-derivation for float16. Int8 remains rejected for the iter18
reasons; nothing here changes that.

## Task 2: GiYJP2DM2yc refit diagnostic (second evaluation)

Frozen v14 float32, 3 labeled frames, three corner sets. Manual
and per-frame auto cells reproduce the iter18 first-eval per-frame
preds and bar margins exactly (asserted), so the refit cell is
directly comparable. Refit quad is the single suggested
auto_typical quad from iter18-data/auto-corner-refits-iter18.json,
[[371,187],[1088,187],[1088,907],[371,907]], applied to all 3
frames. The frozen manual quad was [[352,185],[1173,185],
[1173,920],[352,920]]: right edge 85 px wider into the tray, left
edge 19 px wider. Note the refit is not identical to per-frame
auto: the auto quad on frame_01500s sat lower (y 203 to 931) and
read worse there, which is part of why the single refit quad
beats per-frame auto on this source. That is a diagnostic
observation on n=3, not a corner-method claim.

| GiYJP2DM2yc cell (diagnostic, second eval) | Exact | Per-point | Corrections | Occupied | Empty | Bar nonzero | Decline tau | Confident wrong tau |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| manual, first-eval corners (diagnostic) | 0/3 | 66.7% | 8.00 | 56.1% | 80.6% | 1/1 | 100% | 0 |
| auto, per frame (diagnostic) | 0/3 | 93.1% | 1.67 | 87.8% | 100% | 1/1 | 100% | 0 |
| refit, suggested single quad (diagnostic) | 1/3 | 97.2% | 0.67 | 95.1% | 100% | 1/1 | 100% | 0 |

Per frame, per-point and corrections (diagnostic): frame_00900s
manual 66.7% / 8, auto 95.8% / 1, refit 95.8% / 1; frame_01500s
manual 62.5% / 9, auto 87.5% / 3, refit 95.8% / 1; frame_01800s
manual 70.8% / 7, auto 95.8% / 1, refit 100% / 0. Min chosen prob
stays at or below 0.351 in every cell, so every frame still
declines into mandatory review; the refit improves the prefill
the reviewer starts from, it does not make any read acceptable
without review.

Diagnostic pristine22 overall (already evaluated set, diagnostic
only): manual first-eval exact 2/22, per-point 69.3%,
corrections 7.41; auto first-eval exact 1/22, per-point 74.4%,
corrections 6.18; manual with only the GiYJ preds replaced by
refit preds (second diagnostic) exact 3/22, per-point 73.5%,
corrections 6.41, occupied 55.9%, empty 91.9%. Decline for the
substituted cell was not recomputed because chosen probs for the
19 untouched frames are not in the saved per-frame file; saved
manual decline at tau was 100% and all 3 GiYJ refit frames still
decline. So one bad manual quad on one source accounts for most
of the auto-over-manual advantage on this set: fixing it closes
the per-point gap from 5.1 points to 0.9 points (diagnostic).

## Auto versus manual gap, for the prefill spec

- Expanded94 (development set), float32: exact tied 11/94 both
  (development set); manual per-point 81.43% versus auto 78.41%
  (development set), gap 3.01 points (development set); manual
  corrections 4.57 versus auto 5.28 (development set), gap 0.70
  (development set); manual macro per-point 78.3% versus auto
  74.8% (development set); occupied 67.4% versus 65.7%
  (development set); empty 96.0% versus 91.7% (development set);
  decline at tau 100% both (development set).
- Iter18 pristine22 (diagnostic only, already evaluated): auto
  per-point 74.4% versus manual 69.3% (diagnostic), gap 5.11
  points (diagnostic); auto corrections 6.18 versus manual 7.41
  (diagnostic), gap 1.23 (diagnostic); exact auto 1/22 versus
  manual 2/22 (diagnostic); decline at tau 100% both
  (diagnostic). With the GiYJ refit substituted (second
  diagnostic), manual-side per-point is 73.5% and corrections
  6.41, near auto.
- Auto corner failures are real in both directions: iter18
  recorded an auto quad including the left tray (2_2fALW1wLM
  frame_02400s) and a too-narrow auto quad (TZJjUApU6UY
  frame_05100s), while GiYJ shows a human-drawn quad can be the
  bad one. Neither source of corners is trustworthy unconfirmed,
  which is exactly the prefill-under-mandatory-review shape:
  detector proposes, user confirms or drags, read runs on
  confirmed corners, Board/Photo review still mandatory, decline
  still routes to review, no numeric confidence shown. Full spec
  notes in patch-proposal-iter19-prefill.md.

## Files (all in iter19-integration)

- RESULTS-integration-iter19.md: this file.
- patch-proposal-iter19-prefill.md: prefill-under-mandatory-review
  spec and patch-proposal notes, unapplied.
- eval_iter19.py: both checks, with the float32 reproduction gate
  and the GiYJ first-eval reproduction asserts.
- eval-iter19.log: run output.
- metrics-integration-iter19.json: all numbers above plus tier
  flip detail and GiYJ per-frame preds.
- per-frame-expanded94-auto-f32-f16.jsonl and
  per-frame-expanded94-manual-f32-f16.jsonl: per-frame truth,
  counts, and chosen probs for both precisions (development set).

## Exact commands used

```sh
mkdir -p ~/workspace/board-vision-sim-loop/iter19-integration
cd ~/workspace/board-vision-sim-loop/iter19-integration
python3 eval_iter19.py 2>&1 | tee eval-iter19.log
```

## Blockers and owed checks

- Hermes/device timing still owed: no Hermes binary on this VM,
  repo compile blocked (no node_modules in fresh clones). Measure
  first-use load plus decode and per-board inference on the
  lowest-end target device before landing, per iter18.
- Metro asset config for the .bin file remains unverified in the
  repo, per iter18. Nothing here was compiled in the repo.
- Candidate accuracy is unchanged and far from the target bar:
  decline 100% on every cell measured here, exact 11/94 on
  expanded94 (development set). Float16 fidelity and corner
  prefill improve the starting point for mandatory review; they
  do not change read quality claims.
- GiYJ refit application to canonical corners is a coordinator
  decision. If applied, these frames remain honest-check only,
  never training, tuning, or selection, and any rerun is a second
  evaluation.
