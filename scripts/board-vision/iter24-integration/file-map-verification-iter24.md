# File map verification, iteration 24 integration (read-only)

Verified 2026-12-13 against PR #397 head
62f8729ac9b24e15b3a6636cbf5b324a61e8ea0f via ghapi GET only
(pulls, recursive tree, compare, contents). PR #408 draft head
e7584e02040bac3239aaae53a1eee759432fc221, base PR #397 head
62f8729, both open draft. Candidate v14 unchanged, not integrated.
Mandatory Board/Photo review, confirmation always, no auto-accept,
decline 100% stand. No app code changed, nothing compiled, nothing
pushed, PR #408 not merged, ~/workspace/bmm not touched. Evidence:
pr397-iter24.json, pr408-iter24.json, tree-62f8729.json,
compare-89c8567-to-62f8729.json, head-map-62f8729.json,
head-62f8729/ raw contents, fetch_head_map.py. No em dashes.

## Drift headline

The iter23 spec understated the drift. It said the local tree at
89c8567 predates head 62f8729 by 7 reader-track commits and 23
files. The compare API says 11 commits ahead, 0 behind, 40 files
changed. Commits: 7affea8, 5a6e629, b22a81f, 66dff2f, 06920da,
a575836, 640a77a, cc006e1, be644e0, f1526c9, 62f8729. The plan
shape survives, but four spec assumptions need correction before
any patch (section 3). Landing step 1 of the iter23 spec, re-verify
the file map at head, is now done by this file.

## 1. Exact touch map at head 62f8729

Flow owner and components (existing, to modify):

- src/features/positions/photo-use-import.ts (135 lines, unchanged
  since 89c8567): exports usePhotoImport. Internal scanPhoto,
  imageFrame, read, load, recognize. State calibration, initial,
  observation, previous, revision, needsBox, busy, error, operation
  token. This is where PrefillSession and ReviewSession state land
  and where auto-read is removed. Verified conflict still present:
  load() sets observation directly from overheadBoard via scanPhoto,
  or calls read(result, crop) when locateBoard detected a crop, with
  no explicit corner confirmation.
- src/features/positions/photo-import.tsx (168 lines, +13/-5 since
  89c8567): exports PhotoImport; internal PhotoSources and
  PhotoImportWorkspace. Corner stage renders PhotoPreview, draw
  toggle, bar-width stepper (changeBar), reset, Detect button
  calling state.recognize(). Second auto-read path the iter23 spec
  did not name: PhotoPreview onFinish in drawing mode calls
  refineDrawnBox(photo.image, calibration.corners) and, if fit and
  no observation, state.recognize(fit) immediately. That must also
  become prefill-only. Note adjust() calls here rebuild calibration
  as {barRatio, corners} and drop calibration flags (section 3).
- src/features/positions/photo-preview.tsx (163 lines, +10/-4):
  exports PhotoPreview. PreviewProps is now photo, crop, drawing,
  onChange(corners), onFinish, busy, markers (Markers from new
  photo-markers.tsx). Drag handles via cropHandle from photo-crop.ts;
  zoom and pan via fitPhoto and panPhoto from photo-zoom.ts. Still
  no onEngageCorner; adding that one callback is the only planned
  change, and it must not break the markers overlay or pan mode
  (handle kind pan when onChange is absent).
- src/features/positions/photo-review.tsx (215 lines, +127/-33, the
  largest drift): exports PhotoReview; ReviewProps is wide, source
  {photo, crop}, observation, onImport, onRecalibrate. Internal
  useReview hook now owns details (photoDetails dice and cube read),
  options (dice, cube, match context Position), swapped, mapping,
  field, compare, draft, reviewed, player, corrections (a boolean
  toggle for the correction editor, name collision with the planned
  corrections record), point. Internal ReviewVisual and
  ReviewLayout. Existing gates: ready requires valid, no missing
  cube owner, no partial dice, reviewed, player; borne-off confirm
  checkbox naming both missing counts; mirror, rotate, and colors
  transform buttons, colors still unguarded. Still no undo or redo,
  no flag tiers or review queue, no always-confirm bar step. The
  ReviewSession port must absorb or coexist with useReview state,
  not just replace draft, reviewed, and player as the iter23 spec
  assumed.
- src/features/positions/photo-draft.ts (50 lines, +4/-1): exports
  PhotoDraft, PhotoTransform, photoTotals, mapPhotoPoint,
  transformPhotoDraft, photoDraftPosition. Conversion seam stands;
  photoDraftPosition still throws unless reviewed and derives
  borneOff as 15 minus totals. New in drift: mapPhotoPoint export
  used by useReview mapping.
- src/features/positions/photo-count-editor.tsx (90 lines, +44/-22):
  exports PhotoCountEditor and PhotoBarEditor (spec named only the
  first). Flag tier per point lands here as ordering and highlight
  only, no numbers.
- src/features/positions/photo-reconstructed.tsx (33 lines, +10/-8):
  exports PhotoReconstructed. Same flag-tier note.
- New since 89c8567, not in the iter23 map, must be accounted for:
  photo-hint.tsx (PhotoHint, offline cube and move hint from a
  validated Position, rendered in review once position exists),
  photo-markers.tsx (Markers, PhotoMarkers overlay in preview and
  review), photo-options.tsx (Field type bar, dice, cube, match;
  PhotoOptions editor). Dice, cube, and match context are now
  edited inside review at head, so the final report must not claim
  they are separate from the PR #397 flow; they are separate from
  the v14 candidate, which reads points and bar only.

Reader and support modules (existing):

- src/lib/board-vision/types.ts (25 lines, +1/-1): ImagePoint,
  BoardCorners, PixelImage, BoardCalibration, BoardObservation with
  reviewRequired literal true (mandatory-review anchor intact).
  Drift: BoardCalibration is now {corners, barRatio, screenGrid,
  broadcast, hingeGrid, rimGrid}. Prefill conversion must preserve
  the full calibration, flags included; the iter23 seam of pixel
  corners plus barRatio would silently drop reader behavior flags.
- src/lib/board-vision/recognize.ts (290 lines, +94/-45): exports
  recognizeBoard(image, calibration) returning BoardObservation.
  Now imports scanPoints from point-read.ts, scanStacks from
  stack-scan.ts, gradients, checkerProbability, exposureGain,
  boardProjection and rectifyBoard. The reader-v14 seam is still
  this one function signature; replacing or gating it is the
  integration point, and the current reader stays as fallback.
- src/lib/board-vision/locate-board.ts (397 lines, +74/-6): exports
  locateBoard(image, suggestCrop), refineDrawnBox(image, box),
  inconsistentRails(corners). Imports recognizeBoard, angledPhoto,
  hingeGrid, refineRimGrid from rim-grid.ts, screenGrid, videoBand.
  Detector output becomes catastrophicGate input only.
- src/lib/board-vision/overhead.ts (174 lines, unchanged): exports
  overheadBoard. Its observation bypass in scanPhoto is removed;
  its calibration becomes a detector quad candidate.
- src/lib/board-vision/geometry.ts (87 lines, +2/-2): exports
  boardProjection, rectifyBoard, boardBarGuides, photoPointAtTap,
  photoPointAtBrowserTap. Normalized-to-pixel conversion helpers
  land here or in prefill.ts; either way they must round-trip
  BoardCalibration flags.
- src/lib/board-vision/checker-model.ts (86 lines, unchanged):
  exports checkerCrop, checkerCropProbability, checkerProbability;
  eagerly imports assets/board-vision/checker-model.json (63,796
  bytes at head, matches spec). V14 weights must not follow this
  pattern. New asset since 89c8567: stack-model.json (74,242 bytes)
  plus demo.json (362 bytes) next to demo.jpg (70,766 bytes).
- src/lib/board-vision/load-photo.ts (32 lines, unchanged): exports
  BoardPhoto, pickBoardPhoto, loadDemoPhoto; Asset.fromModule route
  for demo.jpg confirmed. expo-asset ~57.0.22 and expo-file-system
  ~57.0.7 are dependencies at head (package.json verified), so the
  weights-loader route needs no new dependency.
- New reader internals since 89c8567, no planned change, listed so
  the patch does not collide: point-read.ts (scanPoints,
  distinctStacks), point-model.ts (pointPeaks), rail-check.ts
  (checkRails), photo-details.ts (photoDetails, Details with dice
  and cube marks), stack-scan.ts (scanStacks, Candidate),
  rim-grid.ts (angledPhoto, hingeGrid, refineRimGrid),
  video-band.ts (videoBand), gradients.ts (gradients).
- src/lib/storage.tsx (36 lines, unchanged): storage (createMMKV),
  getItem, setItem, removeItem, getRawString, setRawString.
  Corrections store seam stands. react-native-mmkv ~4.1.1.
- metro.config.js (10 lines, unchanged): PostHog plus Uniwind
  wrappers, no resolver overrides. The assetExts bin addition is
  still the only Metro change, still unverified in a build.
- app.config.ts (245 lines): assetBundlePatterns ["**/*"] confirmed,
  expo-updates configured, runtimeVersion present. No change.
- src/translations/*.json: 17 locales at head, not 10 as the spec
  said (ar, de, el, en, es, fr, he, hi, it, ja, ko, nl, pl, pt, ru,
  tr, zh). New copy under positions.photo, en first, 16 others
  flagged for translation.
- Tests at head: photo-import.test.tsx, photo-review.test.tsx
  (+64 lines in drift), photo-use-import.test.ts, photo-draft.test.ts,
  plus board-vision unit tests including new point-read.test.ts,
  photo-details.test.ts, stack-scan.test.ts, video-band.test.ts.
  jest ^29.7.0, scripts test, type-check, lint confirmed. None run
  here; repo execution still blocked.

New modules (all paths verified free at head, no collisions):

- src/lib/board-vision/prefill.ts plus prefill.test.ts (port of
  prefill_logic.py, 53 checks prototype synthetic).
- src/lib/board-vision/review-session.ts plus review-session.test.ts
  (port of review_logic.py, 62 checks prototype synthetic).
- src/lib/board-vision/reader-v14.ts (iter17 port, parity plan
  unchanged).
- src/lib/board-vision/weights-loader.ts (lazy float16, 398,180
  bytes, fallback manual_default).
- src/lib/board-vision/corrections-record.ts plus test (port of
  corrections_logic.py, 36 checks prototype synthetic) and
  src/features/positions/photo-corrections.ts MMKV adapter.
- assets/board-vision/weights-v14-f16.bin (path free).

## 2. What did not drift

usePhotoImport ownership and state cluster, the auto-read conflict,
reviewRequired literal true, photoDraftPosition review throw,
checker-model eager JSON import, load-photo Asset route, storage
seam, Metro and app config shape, and every proposed new path.
The iter23 landing order stands with the corrections in section 3.

## 3. Spec corrections required before patching

1. Drift size: 11 commits, 40 files, not 7 and 23. Rebase or merge
   expectations must use the compare evidence, not the spec text.
2. Calibration flags: BoardCalibration carries screenGrid,
   broadcast, hingeGrid, rimGrid. PrefillSession conversion and
   every adjust() rebuild must preserve them; photo-import.tsx
   currently drops them on corner drag and bar change, which the
   patch should fix or explicitly accept.
3. Review scope: useReview plus photoDetails, PhotoOptions, and
   PhotoHint mean dice, cube, match context, and hint state live in
   review. ReviewSession blockers must compose with missingOwner
   and partial-dice gates, the corrections boolean must be renamed
   to avoid colliding with the corrections record, and PhotoHint
   must only ever see a validated, confirmed position.
4. Second auto-read: drawing-mode onFinish refineDrawnBox then
   recognize(fit) must become prefill-only alongside the load path.
5. Locales: 17 translation files, not 10.
6. Preview markers prop and PhotoBarEditor export are new surfaces
   for engagement and flag-tier rendering.

## 4. Prototype suites re-run (iter24 copies, byte-identical)

Copies of the iter23-integration Python files, sha256 verified
identical, run in this directory:

- test_prefill_logic.py: PASS 53 FAIL 0 (prototype, synthetic),
  test-output-prefill.txt.
- test_review_logic.py: PASS 62 FAIL 0 (prototype, synthetic),
  test-output-review.txt.
- test_corrections_logic.py: PASS 36 FAIL 0 (prototype, synthetic),
  test-output-corrections.txt.

These are prototype checks, not app tests. No repo compile,
typecheck, jest, Metro verification, or Hermes and device timing
was done; all remain owed. Hermes timing owed since iter18 stands.
