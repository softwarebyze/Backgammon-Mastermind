# Iteration 8 worker B: real tilted handheld frames

No em dashes in this file. Downloaded frames are local only under
~/workspace/board-vision-sim-loop/data/ and must never be committed.
Canonical checkpoint, labels, manifest, and PR were not edited and
nothing was pushed. Coordinator merges additions.

## Outcome

3 real tilted frames labeled with exact 15/15 reconciliation, from
3 sources. This is the first labeled real tilted set in the loop.
4 new frames quarantined. 9 previously quarantined tilted frames
reviewed and left quarantined. Gate threshold was not tuned on
these frames; this is a first evaluation.

## Quarantined pool review

Existing tilted or handheld candidates in the manifest:

- j7k3t_ns6Rk, 5 frames: board small, tilted, partly occluded or
  cropped in every frame. Left quarantined.
- X0esQxd_3vo, 2 frames: arm occlusion and cropped edge. Left
  quarantined.
- 8AP4o_kt-lM, 2 frames: arm and scorecard occlusion, end screen
  overlay. Left quarantined.
- wikimedia-commons Backgammon_Set.jpg: labeled, see below. The
  iter1 ambiguity was resolved with an enlarged crop. The top right
  white pair sits on the black point 24 triangle next to the tray
  divider. It is the starting position, all 30 checkers visible,
  15/15. The dice cup occludes the bottom rail near empty points,
  and since all 30 checkers are already visible elsewhere, no
  checker can be hidden there. Coordinator must replace the
  existing quarantined label row for this frame with the labeled
  row in labels-additions.jsonl, not append a duplicate. Same for
  the manifest note.

Other Wikimedia physical photos were rechecked on a contact sheet;
none is a countable full tilted board (closeups, partial boards,
cropped, scattered checkers, or hand occlusion).

## New sources

The quarantined pool alone yielded only the Wikimedia photo, so new
handheld sources were searched. The Alex Eshaghian Backgammon
channel posts portrait phone shorts of real games, board long axis
vertical in frame, camera at the short end looking along the board,
near short edge larger. That is genuine handheld tilt plus a
90 degree board rotation. Frames were extracted with the iter7
fetch method (yt-dlp 2 second sections, ffmpeg frame at plus 1
second), local only, provenance in manifest-additions.jsonl.

Extracted 6 frames from 3 new sources:

- 1s28KuVTDO4 frame 15s: labeled. Purple field, white vs black,
  all 30 on board. Instagram icon overlays the center of the single
  black checker on point 16; checker edges are visible and totals
  reconcile without guessing.
- phxA2246R9s frame 25s: labeled. Black field, white vs red, one
  red checker on the bar hinge, all 30 visible. Frame 5s
  quarantined, arm occludes the lower half mid move.
- incd4WOsNf0 frames 5s, 15s, 25s: all quarantined. 5s and 15s
  have a hand on or over checkers mid move. 25s looks clean but
  only 14 dark checkers are visible against 15 light, and the
  Instagram icon plus hinge occlude the dark bar row area where a
  fifteenth dark checker could be hidden, so borne off cannot be
  proven without guessing.

Labeling followed iter7-data/orientation-convention.md. Portrait
frames carry board_rotation_deg_est 90, near_edge bottom,
camera_tilt_deg_est 35. Points are indexed in canonical orientation
after rotating the image 90 degrees clockwise.
board_corners_px is the inner playing field quad in canonical
TL TR BR BL order with original image pixel coordinates, so
canonical TL is the image bottom left corner. Corners were checked
with quad overlays on the original frames and rectified point
center tick overlays, approximate within roughly 10 px. They were
not fit to model output.

Blocker on more data: one download batch approval timed out and
was not retried, and one fetch hit a YouTube bot check. The channel
has many more shorts in the same style (for example 9vVZauJKvC4,
Eir-YEgNBb8, 8Vm2KKAk7BE, Ob1xkKx1JAc, WAol6kQH7ko) if the
coordinator wants a larger tilted set next iteration. Each short
seems to need a clean timestamp with no arm over the board; roughly
half the sampled timestamps were occluded or mid move.

## Evaluation

v6 phase A model (iter6-train/model_v6.npz), totals DP decoding,
exact means all 24 points plus both bar counts, decline means
minimum chosen strip probability below 0.6, confident wrong means
not declined and not exact. Gate is the iter7 synthetic rule,
unchanged: choose quad when detected quad nonrectangularity is
above 0.009. n equals 3 frames, so treat rates as indicative only.

Manual quad corners (reference, separates model from detector):

- exact 0/3, per-point 73.6 percent, mean corrections 6.33,
  decline 3/3, confident wrong 0.
- Per frame wrong strips of 26: 1s28KuVTDO4 3, phxA2246R9s 9,
  Backgammon_Set 7.
- Reading: with true corners the model handles real tilt about as
  well as it handles broadcast manual corners (iter7 all124 manual
  per-point 76.8 percent). Tilt itself is not the main failure.

Auto rect vs auto quad vs gate, original frames, iter7 pipeline
unchanged (detectors assume a landscape board):

- auto rect: exact 0/3, per-point 36.1 percent, corrections 16.0,
  decline 3/3, confident wrong 0.
- auto quad: exact 0/3, per-point 34.7 percent, corrections 16.7,
  decline 3/3, confident wrong 0.
- gate: chose quad on 3/3 (nonrectangularity 0.139, 0.011, 0.089),
  so gate equals always quad here, per-point 34.7 percent, worse
  than always rect on this tiny set.
- Corner error against manual quad is 463 to 514 px on the two
  portrait frames: the detectors lock onto a subregion because the
  board is rotated 90 degrees. On the landscape Wikimedia photo
  corner error is still 89 px quad and 101 px rect, locking onto
  roughly one board half plus bar. The gate cannot rescue corner
  detection that has already failed; it only chooses between two
  bad corner sets.

Orientation normalized view (portrait frames rotated 90 degrees
clockwise before the same detectors, same threshold; Wikimedia
photo unchanged):

- auto rect: exact 0/3, per-point 36.1 percent, corrections 16.0,
  decline 3/3, confident wrong 0.
- auto quad: exact 0/3, per-point 43.1 percent, corrections 14.7,
  decline 3/3, confident wrong 0.
- gate: chose quad, rect, quad (nonrectangularity 0.178, 0.0088,
  0.089). The phxA2246R9s value sits just below the 0.009
  threshold, so the gate picked rect there; rect and quad scored
  the same on that frame, so gate aggregate equals always quad,
  per-point 43.1 percent, above always rect at 36.1 percent.
- Corner error after rotation is still 66 to 222 px. Even
  orientation normalized, the broadcast tuned detectors do not find
  these case boards with wide hinge bars, slot trays, clocks, and
  table surroundings.

Honest summary: the synthetic tilt gate direction (quad helps
under tilt) is consistent with the orientation normalized result,
but with n equals 3 and corner detection failing outright, this
does not validate the gate for real phone photos. The blocker for
real tilted photos is corner detection and board orientation
normalization, not the rect versus quad choice and not primarily
the strip model. Decline behavior is safe: every auto read
declined, confident wrong 0 in all methods.

## Files

- labels-additions.jsonl: 3 labeled, 4 quarantined rows, same
  schema as canonical labels including board_orientation.
- manifest-additions.jsonl: 3 new sources, 6 new frames, plus the
  Wikimedia Set superseding frame note.
- build_additions.py: regenerates both additions files, validates
  15/15 totals.
- eval_tilted.py: regenerates metrics and per-frame records.
  Rotated derivative frames go to /tmp only.
- metrics-tilted-iter8.json, per-frame-tilted-iter8.jsonl.

## Suggested next steps for coordinator

1. Merge additions, replacing the Backgammon_Set quarantine row.
   Labeled real frames would go 124 to 127, sources 22 to 24
   (wikimedia-commons already counted), quarantined 123 to 126
   (plus 4 new, minus 1 superseded).
2. Corner detection for case boards: orientation normalization
   first, then a detector that handles wide hinge bar, trays, and
   table background. Gate tuning is premature until corners land.
3. More tilted frames from the same shorts pool with clean
   timestamps, plus landscape handheld photos if any can be found,
   before drawing gate conclusions.
