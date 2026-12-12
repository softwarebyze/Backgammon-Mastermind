# Board orientation convention, iteration 7 proposal

Status: proposal for coordinator merge. No canonical labels file was
edited by worker B. New iter7 label rows carry this field so tilted
phone photos can be labeled without forcing them into the broadcast
axis-aligned assumption. No em dashes in this file.

## Why

The existing label convention is image based: points[0] is point 1 at
image bottom right, points 1 to 12 run right to left along the image
bottom, point 13 is image top left, and points 13 to 24 run left to
right along the image top. board_corners_px is TL TR BR BL in image
pixels for the inner playing field. That works for overhead broadcast
frames. It does not record which physical side is a player's home
board, how far the camera is tilted from overhead, whether the image
is portrait or landscape, or whether the board long axis is rotated
in the image. The iter6 Istanbul handheld frame was quarantined partly
for this reason: the board was rotated about 90 degrees and the schema
had no place to say so.

## Field

Add one object per labeled or quarantined row:

```json
"board_orientation": {
  "home_board_side": "bottom_right",
  "camera_tilt_deg_est": 5,
  "camera_tilt_source": "visual_estimate",
  "image_aspect": "landscape",
  "board_rotation_deg_est": 0,
  "near_edge": "bottom",
  "tray_side": "both",
  "orientation_confidence": "high",
  "notes": "overhead broadcast, fixed camera"
}
```

Field definitions:

- home_board_side: image quadrant of the home board of the player
  whose checkers are positive_color, one of bottom_right, bottom_left,
  top_right, top_left, or unknown. This is descriptive metadata only.
  It does not change points indexing, which stays image based as
  defined above. If home_board_side is not bottom_right, a reader that
  wants game point numbering for the positive player must rotate or
  reflect the image-based points array itself; labels must not be
  silently renumbered per source.
- camera_tilt_deg_est: estimated angle between the camera optical
  axis and the board normal, in degrees. 0 is directly overhead,
  about 30 to 50 is a typical handheld phone photo from a seated
  player, 90 would be edge on. Use null when it cannot be estimated.
  Round to the nearest 5 degrees for visual estimates. This is a
  measurement aid for slicing metrics by tilt, not a precise pose.
- camera_tilt_source: visual_estimate, synthetic_warp, exif, or
  unknown. Synthetic tilt rows must say synthetic_warp and must never
  be reported as real phone-photo accuracy.
- image_aspect: portrait, landscape, or square, from image_size_px.
- board_rotation_deg_est: in-plane rotation of the board long axis
  relative to the image horizontal, degrees, signed, rounded to the
  nearest 5 for visual estimates. 0 is the broadcast case, about 90
  or -90 is a board photographed from the short side, about 180 is
  upside down relative to the label convention. board_corners_px
  stays in canonical board order TL TR BR BL as seen in the image
  after mentally rotating the board to the label convention, so a
  rotated board gets a rotated quad, not an axis-aligned rectangle.
  Points indexing still follows the image convention above only when
  board_rotation_deg_est is near 0. For rotations near 90, 180, or
  -90, the labeler must state in notes which image edge holds points
  1 to 12, and the evaluation harness must rotate the frame or the
  corners into canonical orientation before warping. Until the
  harness supports that, such rows should be labeled but flagged
  orientation_confidence low for evaluation, or quarantined if point
  assignment is uncertain. Never guess point assignment to fit the
  schema.
- near_edge: image edge closest to the camera, bottom, top, left,
  right, or unknown. For a seated phone photo this is usually bottom.
  It disambiguates which short edge is foreshortened most.
- tray_side: left, right, both, none, or unknown, where borne-off
  trays sit relative to the inner field in the image. This extends
  the existing tray_side row field where present; keep both in sync
  during migration.
- orientation_confidence: high, medium, or low. Low means the
  orientation fields themselves are uncertain, separate from whether
  checker counts are certain.
- notes: free text, for example handheld, glare, cropped tray, or
  board rotated 90 degrees clockwise.

## Labeling rules for tilted phone photos

1. Label only when every point, bar, and borne-off count is certain
   and totals reconcile 15/15, exactly as for broadcast frames.
   Occluded or cropped areas that could hide a checker mean
   quarantine, unless totals and visible checkers prove the hidden
   area is empty, and that proof is written in the row notes.
2. Corners are the inner playing field quad in canonical board order,
   following the iter6 inner-field convention, even when the quad is
   a trapezoid under tilt. Do not use the outer case, trays, or table
   edge.
3. Record camera_tilt_deg_est and board_rotation_deg_est for every
   tilted row, even if rough, so metrics can be sliced by tilt.
4. A synthetic warp of a labeled frame is a synthetic test row, not a
   new real source. It keeps the original source_id in provenance,
   carries camera_tilt_source synthetic_warp, and is reported
   separately from real accuracy.

## Migration

Existing 108 labeled rows can be backfilled mechanically with
home_board_side unknown unless known, camera_tilt_deg_est 5,
camera_tilt_source visual_estimate, image_aspect from image_size_px,
board_rotation_deg_est 0, near_edge unknown, orientation_confidence
medium, notes overhead broadcast assumed. Backfill is a coordinator
decision; worker B did not edit canonical files. Iter7 new rows carry
the field directly.
