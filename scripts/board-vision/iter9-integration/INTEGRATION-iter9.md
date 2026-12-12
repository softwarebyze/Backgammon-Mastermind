# Reader integration design, iteration 9 (worker, priority 5)

Date: 2026-12-12. Status: design and standalone prototype only. No repo
files were modified, nothing was pushed, nothing was merged. Candidate v8
is not integrated, there is no phone preview of v8, and the target bar is
not met (best exact 12/94 on the expanded94 development set, per-point
80.4% manual corners, decline 100%). This document is the plan for wiring
the v8 strip reader plus a per-point confidence channel into the PR #397
review flow when accuracy warrants it. It is not a launch plan.

Mandatory Board/Photo review is retained in every part of this design.
Dice, cube, turn, and match context stay separate and are never inferred
from a photo. Flags order attention. They never auto-accept a board, and
an unflagged point is never presented as verified.

## 1. What exists today in PR #397 (read-only map)

Repo tree read: `~/workspace/board-vision-sim-loop/repo` (PR #397 base,
branch feat/offline-board-import). File paths below are repo-relative.

### 1.1 Entry and flow

- `src/features/positions/position-screen.tsx`, `PositionScreen`:
  renders `PhotoImport` with `onImport={replace}` (line 145 area).
- `src/features/positions/photo-import.tsx`, `PhotoImport`,
  `PhotoImportWorkspace`, `PhotoSources`: source buttons (Choose image,
  Take photo on native, Try example), modal workspace, crop editing with
  draw-box and bar-width controls, then `PhotoReview` in a ScrollView.
  Test IDs include `photo-library`, `photo-camera`, `photo-demo`,
  `photo-detect`, `photo-cancel`.
- `src/features/positions/photo-use-import.ts`, `usePhotoImport`:
  state machine. `load(source)` picks or loads the demo photo, then
  `scanPhoto(photo)` tries, in order, `overheadBoard` (straight overhead
  tray boards), then `locateBoard` auto corners, then a manual box.
  `read(input, geometry)` calls `recognizeBoard(input.image, geometry)`
  synchronously and stores the `BoardObservation` if it found checkers,
  else sets the `positions.photo.no_checkers` error. `recognize(crop)`
  re-reads after crop adjustment. `editing` is true while adjusting.
- `src/lib/board-vision/load-photo.ts`, `pickBoardPhoto`,
  `loadDemoPhoto`: expo-image-picker plus `decodePhoto`; demo asset is
  `assets/board-vision/demo.jpg`. Comment notes existing builds can
  receive a JS preview before rebuilding with the photo module, so the
  import flow must tolerate missing native support.
- `src/lib/board-vision/decode-photo.ts` and `decode-photo.web.ts`:
  platform decode to `PixelImage`.

### 1.2 The current reader

- `src/lib/board-vision/recognize.ts`, `recognizeBoard(image,
  calibration): BoardObservation`: geometric circle finder on a
  600x500 rectified board (`rectifyBoard` in `geometry.ts`), exposure
  gain, ellipse ring support, a small synthetic-trained checker crop
  classifier (`checker-model.ts`, `checkerProbability`, threshold 0.5),
  two-cluster brightness color assignment, point mapping by column and
  half, bar by column 12, `conflicts` when both colors land on one
  point. It is not the v6/v8 strip CNN. It emits checker detections with
  geometric `support`, explicitly documented in `types.ts` as "not a
  probability of correctness".
- `src/lib/board-vision/overhead.ts`, `overheadBoard(image)`: separate
  portrait overhead path. Returns an observation only for a fully
  accounted 15/15 board, bar forced to zero, `conflicts: []`.
- `src/lib/board-vision/locate-board.ts`, `locateBoard`,
  `refineDrawnBox`; `src/lib/board-vision/screen-grid.ts`,
  `screenGrid`: corner location and screenshot grid alignment.
  `BoardCalibration` is `{ corners, barRatio, screenGrid? }`.
- `src/lib/board-vision/geometry.ts`: `boardProjection` (unit square to
  four clockwise corners), `rectifyBoard` (600x500), `boardBarGuides`,
  tap mapping helpers.
- `src/lib/board-vision/checker-model.ts`: precedent for bundling model
  weights. It imports `assets/board-vision/checker-model.json` (63 KB,
  versioned JSON with training metadata and `layers` arrays of
  weight/bias/input/output/kernel/stride) and runs a hand-written
  convolution and dense forward pass in TypeScript. No ML runtime
  dependency. This is the pattern v8 integration should follow.

### 1.3 The observation type (the gap)

`src/lib/board-vision/types.ts`:

```ts
export type BoardObservation = {
  points: BoardPoint[];            // length 25, index 0 unused
  bar: Record<Player, number>;
  checkers: CheckerDetection[];    // center, radii, player, point, support
  conflicts?: number[];
  reviewRequired: true;            // literal true, by design
};
```

There is no per-point confidence, no tier, no queue, no decline signal,
and no reader identity or version. `support` must not be thresholded as
if it were a chosen-label probability. Until this channel exists, flags
cannot appear in the app, which is the current blocker.

### 1.4 Review screen components

- `src/features/positions/photo-review.tsx`, `PhotoReview`: owns
  Board/Photo segmented tabs (`compare`), `draft`, `reviewed`, `player`
  (on roll), `corrections`, and selected `point` state. Initial point is
  `observation.conflicts?.[0] ?? 1`. Any `change()` resets `reviewed`.
  Validity: no unresolved conflicts, each side at most 15, at least one
  checker. Confirm checkbox text names borne-off counts. Use button
  (`photo-use-position`) is disabled unless valid, reviewed, and player
  chosen. Totals, missing-checkers warning, conflicts alert, mirror /
  rotate / swap-colors transforms all live here.
- `src/features/positions/photo-reconstructed.tsx`,
  `PhotoReconstructed`: wraps `BoardView` with `emphasisPoints` for the
  single selected point, point numbers on, move hints off.
  `onBarPress` and `onBearOffPress` are no-ops today, so bar halves are
  not tappable in review. `BoardView`
  (`src/features/game/components/board/board-view.tsx`) already accepts
  `emphasisPoints?: ReadonlySet<number>` and `emphasisBar?: boolean`,
  but only one emphasis style, not two flag tiers plus checked state.
- `src/features/positions/photo-preview.tsx`, `PhotoPreview`: photo with
  crop `Guides` SVG overlay while editing corners. In review compare
  mode it renders the plain photo with no overlay. This SVG layer is
  where flag rings on the photo belong.
- `src/features/positions/photo-count-editor.tsx`,
  `PhotoCountEditor`: previous/next point by number, count input, color
  buttons, both bar count inputs always visible. Editing a point clears
  it from `conflicts`.
- `src/features/positions/photo-draft.ts`: `PhotoDraft` is
  `Pick<BoardObservation, 'points' | 'bar' | 'conflicts'>`.
  `transformPhotoDraft` remaps conflicts under mirror/rotate and swaps
  bar under colors. `photoDraftPosition` throws unless reviewed and
  conflict-free, derives borne-off from totals, sets current player.
  This gating is correct and stays unchanged.
- Copy: `positions.photo.*` in `src/translations/en.json` (intro already
  says "Check every stack before importing", confirm already says "I
  checked every stack and the bar"). New strings need keys in all
  bundled locales with English fallback, per `docs/positions.md`.

## 2. The v8 reader, as it would plug in

Source: `iter8-train/sim-prototype-v8/inference_v8.py` and
`iter8-train/model_v8.npz` (candidate F). Architecture per strip is the
v6 CNN. Two copies of the weights: `point_*` is v6 phase A frozen,
`bar_*` is the dedicated bar head.

- Input: rectified board 360x270 RGB. Canonical field rect x 24..312,
  y 20..250. Point centers x 38 + 22i and 188 + 22i, bar x 168, tray
  x 326, top strips y 20..132, bottom y 138..250.
- Strips: 28 total in training order (12 top points, 12 bottom points,
  bar positive, bar negative, tray positive, tray negative). Each strip
  crop is 48x112, block-averaged to a 12x28 RGB feature grid,
  per-board channel standardized, neighbor columns masked for bar.
- Bar: one signed distribution from a vertically centered crop
  (y 79..191), flip-averaged, assigned to both bar strips. The totals
  DP restricts each bar strip to its own sign.
- Output: 17 signed classes per strip, count -8..8, positive is the
  higher-luminance checker set. Temperature 1.12, decline threshold
  0.6 on minimum tempered strip confidence. Totals DP enforces 15 per
  side across points, bar, and tray in the evaluation harness.
- Product adaptation needed: a photo never establishes borne-off
  counts, so tray strips 26 and 27 must not feed the imported position.
  Either drop tray from the DP (points plus bar at most 15 per side,
  missing becomes borne off only after the existing explicit confirm),
  or keep tray only as a consistency signal for flagging. Dropping tray
  changes DP behavior versus every measured number, so the chosen
  variant must be re-evaluated before any accuracy claim carries over.
  Recommendation: points plus bar DP with at most 15 per side, tray
  strips not run at all in the app, re-measure exact, per-point,
  corrections, decline, and flag quality on the same held-out sets.

### 2.1 Geometry mismatch, the main integration risk

PR #397 calibration corners are the playing surface the user drags, and
`rectifyBoard` warps them to the full 600x500 frame. The v8 model
expects the field quad warped onto (24, 20) to (312, 250) inside a
360x270 frame, with the bar at a fixed x and a fixed implied bar ratio.
These conventions differ in three ways:

1. Frame and field inset. A new canonical rectify (360x270, field inset
   as above) is needed. Do not reuse the 600x500 output and rescale
   strips from it. The strip geometry was trained at exact canonical
   coordinates, and iteration history shows registration errors of a
   few pixels move per-point accuracy by points.
2. Bar ratio. `BoardCalibration.barRatio` is user-adjustable (0 to
   0.2) in the crop UI. The strip model has no bar-ratio input. Options:
   ignore barRatio for the strip read and warn when it is far from the
   canonical value, or warp with a piecewise horizontal mapping that
   places the bar center at x 168 and point centers at canonical x.
   The piecewise warp is more faithful to boards with wide bars but is
   a new, unmeasured geometry. Recommendation: start with the plain
   field-quad warp, measure on held-out frames with the app corner
   convention, and only add piecewise warp if bar-adjacent points
   regress.
3. Corner convention. Manual corners, auto corners, and the evaluation
   harness corners are three slightly different conventions, and
   iteration 8 already saw a manual-versus-auto gap on new sources.
   The integration must define one convention in code (which physical
   edges the four corners mark), use it in the crop UI guides, the
   auto locator, and the evaluation harness, and re-measure. Shipping
   the model behind a different corner convention than it was measured
   with invalidates the numbers.

Sign mapping is the second convention risk. The model positive sign is
the higher-luminance set. The app needs a measured luminance decision
per board (the current reader clusters checker brightness) plus the
existing swap-colors correction in review. Iteration 8 found a harness
sign bug flipping cream and mint boards. The app must decide sign by
measured luminance, never by color name, and a totals mismatch or a
near-tie luminance gap should force priority flags on occupied points
rather than silently flipping.

### 2.2 Where the strip reader sits in the flow

Keep the existing flow shape. Replace or augment only the read step:

1. `scanPhoto` in `photo-use-import.ts` keeps overhead and locate
   behavior for corner suggestion. The overhead path returns its own
   observation today. If the strip reader becomes primary, overhead
   should become a corner suggester only, or its observation must carry
   no flags (optional channel, see section 3) and the UI must say flags
   are unavailable for that read rather than showing none. Showing no
   flags must never read as high confidence.
2. `read()` calls a new `recognizeStrips(image, calibration)` beside
   `recognizeBoard`, or `recognizeBoard` gains the strip path behind a
   flag. Keep the geometric reader as fallback for boards where the
   strip reader declines with no usable draft, and for regression
   comparison during development. Do not blend the two reads into one
   draft without a measured rule for which wins per point.
3. The read stays synchronous and on-device, after the existing
   `paint()` yield, with the existing busy indicator. If device
   benchmarking shows jank, move the forward pass to chunked async
   batches of strips with the same busy state. No upload, matching the
   current intro copy.
4. Decline handling changes. Today an empty read is an error
   (`no_checkers`). With the strip reader, decline (minimum strip
   confidence below 0.6, currently 100% of boards) is a routing state:
   show the draft in the same mandatory review with flags, plus a
   decline banner offering recrop, retake, or hand-correct. Decline
   must not block review, must not import, and must not be presented as
   a user error. A truly empty or invalid read (no checkers, totals
   impossible) keeps the current error path.

## 3. Confidence channel design

### 3.1 Types

Extend `types.ts`, keeping `reviewRequired: true` untouched and the new
fields optional so the geometric and overhead readers keep working:

```ts
export type ReviewFlagTier = 'priority-check' | 'needs-check';
export type ReviewFlag = {
  target: number | 'white-bar' | 'black-bar';
  tier: ReviewFlagTier;
  queueRank: number; // 0-based, priority first, least confident first
};
export type BoardObservation = {
  points: BoardPoint[];
  bar: Record<Player, number>;
  checkers: CheckerDetection[];
  conflicts?: number[];
  reviewFlags?: ReviewFlag[];      // absent means flags unavailable
  reader?: {
    id: string;                    // for example 'strip-v8'
    declined: boolean;             // min strip confidence below 0.6
    minStripConfidence: number;    // internal, not displayed as odds
  };
  reviewRequired: true;
};
```

Design choices:

- Tier and queue rank ship to the UI. Raw chosen probability does not
  need to ship, and must never be displayed as a chance of correctness.
  Iteration 7 calibration work showed chosen probability is not a
  calibrated correctness probability for this model family. If a future
  calibrated score is validated, add it then, with its own name.
- `reviewFlags` absent is distinct from empty. Absent means this reader
  cannot flag (geometric, overhead, old JS preview). Empty means the
  strip reader ran and flagged nothing. The UI copy differs: absent
  shows the current check-every-stack guidance with no queue; empty
  still shows the glance-at-everything banner.
- Conflicts from the geometric reader, and any strip-reader internal
  contradiction (for example DP forced a count far from argmax), merge
  into the priority tier. One queue, one order.
- Bar targets are first-class. Both bar halves also get a standing
  confirm prompt regardless of tier, because bar flags fire on about
  1.87 of 2 strips per unseen board at 24.1% precision. The flag adds
  little beyond always confirm the bar.

### 3.2 Thresholds

Iteration 7 leave-one-source-out on expanded93, auto corners, v6 chosen
probability: priority below 0.49, needs-check below 0.74. Manual-refit
pair 0.52 / 0.75 is diagnostic only. Held fixed into iteration 8, on
unseen31: priority 9.94 flags/board at P41.9 R60.0, combined 19.10
flags/board at P31.6 R87.0, residual 0.90 wrong strips/board in
unflagged points, unflagged 86.9% correct, exact after perfect
flagged-only correction 17/31.

Caveats that must travel with these numbers:

- They were derived on v6 point probabilities. v8 point weights are
  frozen v6, so point tiers carry over, but bar probabilities come from
  a new head and the DP-chosen label can change where bar coupling
  shifts a point choice. Re-derive thresholds leave-one-source-out for
  the exact shipped reader, DP variant, and corner convention before
  shipping. Do not reuse thresholds across model or geometry changes.
  Iteration 7 showed v5 thresholds on v6 flag 24 of 26 strips, which is
  no triage at all.
- The honest expectation on a new board is the unseen31 row: about 10
  priority checks catching 60% of wrong stacks, about 19 flagged of 26
  catching 87%, about 1 in 8 unflagged stacks still wrong. Expanded93
  flatters recall and residual and must be labeled development set
  wherever quoted.
- Burden honesty: the full queue saves only about 7 checks against
  checking everything, and the needs-check band is low yield per check.
  The flow pushes priority as a queue and needs-check as a highlighted
  scan. Copy never promises a light review.

### 3.3 Review UX with flags

Prototype: `review-flags-prototype-iter9.html` in this directory,
extended from the iter8 prototype, synthetic board only, phone viewport
verified by screenshot (`prototype-phone-iter9.png`). Behavior:

1. Board tab opens with tier rings and badges on the reconstructed
   board, legend, progress (priority checked, queue checked), and queue
   chips in correction order. Initial selection is the first queue
   entry, replacing `conflicts?.[0] ?? 1` when flags exist.
2. Standing banner: check flagged first, then glance at every other
   stack, no flag is not verified, about 1 in 8 unflagged stacks was
   still wrong in testing. The 1-in-8 figure must be re-measured
   whenever model or thresholds change. It is not copy to soften by
   feel.
3. Tapping a point, a bar half, or a queue chip selects that stack and
   opens the editor with tier explanation, count stepper, color choice
   for points, and "Looks right, mark checked", which sets the only
   check mark on the screen (checked by you) and advances to the next
   unchecked flagged stack. Editing count or color resets the final
   confirmation, as `change()` already does.
4. Next flagged jumps the queue without requiring a mark, for visual
   scanners. Unflagged stacks stay tappable and editable at all times,
   and marking one checked is allowed.
5. Photo tab shows the same rings and badges overlaid on the photo
   inside the crop corners, mapped through `boardProjection`, so each
   flag compares against actual checkers without flipping from memory.
   Selection is shared across tabs. This overlay is designed, not yet
   prototyped against a real photo.
6. Queue completion switches progress copy to a glance-at-unflagged
   prompt. It does not check the confirmation box, does not enable
   import, and does not celebrate. Existing gates stay: valid totals,
   explicit confirm naming borne-off counts, on-roll selection.
7. Transforms: mirror and rotate remap flag targets exactly like
   conflicts, swap-colors swaps bar targets and keeps point tiers, and
   any transform clears checked-by-you marks, because the user checked
   a different orientation. This is a product call flagged for Zachary,
   with clearing as the recommendation.
8. Decline scenario (new in iter9 prototype): banner explains the
   reader declined, nothing is auto-accepted, and the options are
   recrop, retake, or hand-correct in the same review.

### 3.4 Accessibility

- Tier is never color alone. Priority: solid double ring, filled badge
  marked "!", solid chip border. Needs-check: dashed ring, "?" badge,
  dashed chip border. Checked by you: check-mark badge plus
  struck-through chip. Unflagged: no badge, explicit "still glance"
  text. Grayscale keeps all four states distinguishable.
- No green anywhere, so nothing reads as correct by color. Gold stays
  reserved for selection, progress, and checked-by-you, matching
  `GAME_PALETTE`. Priority coral and needs-check amber are light
  against the dark board and distinct from point colors. Final values
  need contrast checks against the real board palette in both themes.
- Every point and bar half is a real button with a label naming stack,
  count, color, and tier in words. Queue chips announce tier and
  checked state. Progress is a live region. Touch targets at least
  44pt on iOS and 48dp on Android per `docs/positions.md`. Board hit
  areas are full point columns. Reduced motion respected, no animation
  required. Dynamic type must not clip queue chips or the banner.
- Screen reader order: banner, progress, queue, editor, totals,
  confirm, use. The board graphic itself is not the only path to any
  stack. The queue list is the accessible equivalent.

## 4. Model bundling and on-device cost

### 4.1 Size

v8 weights: 99,529 parameters per copy, two copies (point and bar),
199,058 total, all float32. Raw float32 is about 778 KB. The `.npz`
file is 704 KB zipped. Options, following the `checker-model.json`
precedent:

- JSON arrays like today: simplest, no new asset plumbing, but at
  roughly 9 characters per rounded number this is about 1.8 MB of JSON
  to parse at import time, and it inflates the JS bundle. Acceptable
  for a prototype branch, wasteful for shipping.
- Binary asset (`.bin`, float32 little-endian) loaded via expo-asset,
  viewed as `Float32Array`: about 778 KB on disk, near-zero parse
  cost, exact values. Needs Metro asset extension config check for
  `.bin` on web and native, and a versioned header or sidecar manifest
  with shapes, temperature, thresholds, reader id, and a checksum.
  This is the recommendation.
- Float16 binary: about 389 KB. Needs conversion on load and a parity
  check that tier assignments do not flip on held-out frames.
- Int8 quantized: about 194 KB plus scales. Smallest, but quantization
  error interacts with thresholds derived on float probabilities.
  Only with full re-derivation of thresholds and flag metrics on the
  quantized model. Not recommended for first integration.

Whichever format: weights are synthetic-trained, no downloaded frames
or labels are embedded, and the manifest should record training
provenance the way `checker-model.json` does (seed, counts, validation,
and the explicit note that scores are not calibrated real-photo
confidence). A parity test must prove the TypeScript forward pass
matches the Python reference on fixed synthetic inputs to float
tolerance, including bar masking, flip averaging, temperature, and DP
tie-breaking. `scripts/board-vision/check-classifier-parity.ts` is the
existing precedent for this kind of check.

### 4.2 Inference cost estimate

Per strip forward pass, from the layer shapes in `inference_v8.py`
(conv1 20 channels, conv2 28, conv3 28, hidden 112, 17 classes):

- conv1: 28x6 output positions x 20 channels x 27 taps = 90,720 MACs
- conv2: 28 positions x 28 channels x 240 taps = 188,160 MACs
- conv3: 28 positions x 28 channels x 84 taps = 65,856 MACs
- dense hidden: 784 x 112 = 87,808 MACs
- output: 112 x 17 = 1,904 MACs
- Total: about 434k MACs per strip, about 0.87 MFLOP counting multiply
  and add separately.

Per board: 24 point strips plus 2 bar flip passes is 26 strip forwards
if tray is dropped, about 11.3M MACs, about 22.6 MFLOP. Running all 28
strips plus bar as the Python reference does is 30 forwards, about
13.0M MACs. Feature extraction is 26 crops of 48x112 block-averaged to
12x28, and canonical rectification is 360x270, about 97k pixels,
smaller than the current 600x500 rectify. Activations are tiny (largest
tensor is 28x6x20 floats). The totals DP over 26 strips and 17 classes
is negligible next to the CNN.

Interpretation, stated as estimate only: 11M MACs in hand-written
TypeScript loops is small for a modern phone but not free in Hermes or
a web JS engine, and loop overhead, array allocation, and GC will
dominate the arithmetic. Budget tens of milliseconds, measure on a real
iPhone and a mid-range Android before promising anything, and keep the
existing busy indicator and `paint()` yield. Corner location
(`locateBoard`) already runs on the full image and may well cost more
than the strip CNN. Profile the whole read path, not just the model.
Batch strips through shared buffers, avoid per-strip allocations, and
consider running point and bar heads from one weight buffer with two
offsets.

## 5. File-by-file change list for real integration

Nothing here is done. This is the list a future implementation PR
should touch, with symbols. Repo definition of done applies: unit
tests, a Maestro flow, PR evidence screenshots or recording, and
`pnpm check-all` green.

Reader core:

1. `src/lib/board-vision/types.ts`: add `ReviewFlagTier`, `ReviewFlag`,
   optional `reviewFlags` and `reader` on `BoardObservation`. Keep
   `reviewRequired: true`.
2. `src/lib/board-vision/strip-model.ts` (new): weight loading,
   feature extraction (canonical crops, standardization, bar masking),
   forward pass for point and bar heads, temperature. Pure functions
   over `PixelImage` and `Float32Array`, mirroring `checker-model.ts`
   style.
3. `assets/board-vision/strip-model.bin` plus manifest JSON (new):
   versioned weights, shapes, temperature 1.12, thresholds, reader id,
   provenance, checksum. Metro asset config if `.bin` is not already
   bundled on web and native.
4. `src/lib/board-vision/recognize-strips.ts` (new): canonical rectify
   to 360x270 with field inset, sign decision by measured luminance,
   strip probabilities, points-plus-bar totals DP, tier assignment,
   queue ordering, decline computation, observation assembly including
   checker detections for overlay geometry or a strip-region mapping
   for the photo tab. Strip index is not point number plus one. The
   mapping lives here and is unit tested.
5. `src/lib/board-vision/geometry.ts`: canonical projection helpers
   (field quad to canonical frame, strip region to photo polygon for
   overlay). Keep existing `rectifyBoard` for the geometric reader.
6. `src/lib/board-vision/recognize.ts`: unchanged if strip reader is a
   sibling. Only touch if the fallback rule needs shared helpers.
7. `src/lib/board-vision/overhead.ts`: either demote to corner
   suggestion or leave flags absent with explicit UI copy. Decide
   before implementation, measure either way.

Flow and UI:

8. `src/features/positions/photo-use-import.ts`: `read()` calls the
   strip reader, decline becomes a state not an error, fallback rule
   to geometric reader, busy handling for the longer read.
9. `src/features/positions/photo-draft.ts`: `PhotoDraft` gains flags
   and checked state handling. `transformPhotoDraft` remaps flag
   targets and clears checked marks. `photoDraftPosition` gating
   unchanged.
10. `src/features/positions/photo-review.tsx`: banner, legend,
    progress, queue chips, checked set, initial selection from queue,
    decline banner, queue-done copy. Confirm, totals, on-roll, and
    disabled logic unchanged in spirit.
11. `src/features/positions/photo-reconstructed.tsx`: tier rings and
    badges, tappable bar halves via `onBarPress`, checked badges,
    selection emphasis distinct from both tiers. May need a
    `BoardView` extension in
    `src/features/game/components/board/board-view.tsx` for per-point
    tier emphasis beyond the single `emphasisPoints` set. Prefer an
    overlay in the review component over changing game board behavior.
12. `src/features/positions/photo-preview.tsx`: flag overlay in the
    `Guides` SVG layer for compare mode, tap a flag to select the
    stack, shared selection across tabs.
13. `src/features/positions/photo-count-editor.tsx`: tier explanation,
    mark-checked-and-advance, next-flagged alongside numeric prev/next,
    standing bar confirm note, focus matching bar input when a bar
    half is selected.
14. `src/features/positions/photo-import.tsx`: decline and recrop
    routing copy, no structural change expected.
15. `src/translations/en.json` plus all bundled locales: banner, tier
    labels, legend, queue progress, mark checked, bar note, decline
    copy, queue-done glance prompt, flags-unavailable copy. The honest
    unflagged-error figure is a measured value with a date, regenerated
    on model or threshold change.

Tests and evidence:

16. Unit tests beside each touched module, following existing naming:
    tier assignment at boundaries, queue order, strip-to-point mapping,
    DP constraints, sign decision, transform remapping of flags,
    decline routing, gating (queue completion never enables import),
    Python parity on synthetic fixtures.
17. `.maestro/app/` flow for photo import review with flags, using the
    demo photo. Extend the existing position flow if one covers import.
18. `docs/positions.md`: document the reader, flags, decline, and the
    mandatory review contract.
19. `scripts/board-vision/`: parity and evaluation harness entry so
    held-out metrics can be rerun against the shipped TypeScript
    reader, not only the Python reference.

## 6. Risks

- Accuracy is the blocker, not plumbing. Best exact is 12/94
  development-set, unseen exact 1/31 auto, per-point about 75 to 80%,
  corrections about 5 to 6 per board, decline 100%. Flags order the
  corrections. They do not reduce them to the target of at most 1.0.
  Integrating now would ship a review queue of about 19 of 26 stacks
  on a typical new board. That is honest but burdensome, and it risks
  users trusting unflagged points that are wrong about 1 time in 8.
- Geometry convention drift between crop UI, auto corners, and the
  evaluation harness silently invalidates measured numbers. Mitigation
  is one convention in code plus re-measurement through the app path.
- Sign flips on low luminance-gap checker pairs (red on red, pale grey,
  cream and mint history). Mitigation is measured-luminance sign, gap
  detection forcing priority flags, and the existing swap-colors fix.
- Threshold reuse across model, DP, tray, or geometry changes. Any of
  those changes requires leave-one-source-out re-derivation.
- Handheld tilted case boards: auto corner detection currently fails on
  the small real tilted set, and the tilt gate is unvalidated. The
  strip reader assumes a rectified field quad. Tilted phone photos are
  the likely real user input, so this is a product risk, not only a
  metrics risk.
- JS preview compatibility: existing builds can receive a JS update
  before native modules rebuild. A binary weight asset and any new
  native dependency must degrade to the current reader, not crash
  import. No new native dependency is proposed, which helps.
- Bundle size and startup: 778 KB binary asset is fine. 1.8 MB JSON
  parsed at import is not. Lazy-load weights on first photo import,
  not at app start.
- Privacy copy stays true only if inference stays on device. No upload,
  no analytics on photo content or flag data without explicit product
  decision.

## 7. Phone preview plan, for when the bar is met

The target bar is not met, so there is no preview to open today. When
held-out metrics meet the bar in LOOP.md and the integration PR exists,
preview routes already used by this repo are:

- EAS Update QR comment on the PR, from `.github/workflows/preview.yml`
  (publishes on PR open and synchronize, posts the QR comment). Loads
  JS into an existing development build. This is the fastest phone
  route for a JS-only integration.
- Vercel web preview, URL pattern
  `backgammon-mastermind-git-<branch-slug>-softwarebyzes-projects.vercel.app`,
  linked from PR checks. Exact URL must be copied from the PR when it
  exists. Do not guess the slug. Web preview covers the review UI and
  library photo pick. Camera capture differs on mobile web.
- Android `pr-<number>-preview.apk` on the `pr-test-builds` release,
  linked in a PR comment, per `docs/ios-testing-and-store.md`.
  Installs beside the Play Store app.
- iOS TestFlight preview app `com.backgammonmastermind.preview`
  (Backgammon Mastermind Preview) for a native build, slower, only if
  native changes land.

Exact steps for Zachary, once a preview link is posted on the PR:

1. Open the PR link, tap the preview QR or URL for your phone. If using
   the QR, scan it with the phone camera and open it in the development
   build. Confirm the build shows the integration branch name or build
   number in the PR comment matches what opened.
2. From Home, tap Set up a position. Scroll to Import a photo.
3. First run, tap Try example. Confirm the demo board reads, the review
   screen opens on the Board tab, flags and legend are visible, and the
   banner says unflagged points are not verified.
4. Tap the first queue chip. Confirm the editor opens on that stack with
   a tier explanation. Tap Photo tab. Confirm the same stack is ringed
   on the photo. Tap Board tab again.
5. Work the priority queue with Looks right, mark checked, correcting
   any wrong count or color. Confirm progress counts up, checked badges
   appear, and finishing the queue does not check the confirmation box
   or enable Use this position by itself.
6. Tap both bar halves on the board. Confirm each opens the editor with
   the standing bar confirm note. Confirm totals and borne-off warning
   update when you change a count.
7. Choose who is on roll, read the confirmation line naming borne-off
   counts, check it only if it matches the photo, tap Use this
   position. Confirm the editor shows the imported position and reminds
   you to check dice, cube, and match settings. Dice and cube must not
   come from the photo.
8. Second run, Choose image with a real board photo, then a third run
   with Take photo overhead in good light. For each: check auto corners
   fit the playing surface, drag a corner if not, tap Read this board,
   and repeat steps 4 to 7. Try one deliberately poor photo (tilted,
   glare, hand in frame) and confirm decline or heavy flagging routes
   you to recrop or hand-correct, never to silent acceptance.
9. Check orientation tools once: Mirror, Rotate 180, Swap colors.
   Confirm flags move with their stacks and checked marks clear.

What to check, as pass or fail:

- Every wrong stack you can see in the photo was either flagged or
  caught by your glance at unflagged stacks. Note any wrong unflagged
  stack. That is the residual error the design worries about.
- No screen ever says or implies unflagged means correct, and there is
  no green check from the model. The only check marks are ones you set.
- Import is impossible without valid totals, on-roll choice, and your
  explicit confirmation. Queue completion alone never enables it.
- Bar counts, tall stacks over 5, and borne-off counts match the photo
  after your corrections.
- Read time feels acceptable and the busy indicator shows. Note any
  freeze, crash, or blank review.
- Text is readable at your phone text size, chips do not clip, and
  VoiceOver or TalkBack names each stack with its tier if you test it.

How to report failures, one message per photo:

- Preview route and build (QR, Vercel URL, APK, TestFlight) and phone
  model and OS.
- Photo source: demo, library, or camera. Attach the photo only if you
  are comfortable sharing it. Never required.
- What the reader produced: totals line, priority count, queue count,
  declined or not.
- What was wrong: point numbers and bar, reader count and color versus
  true count and color, and whether each wrong stack was priority,
  needs-check, or unflagged.
- What you tapped, in order, and a screenshot of the review screen if
  possible.
- Expected versus actual in one line each.

## 8. What remains blocked and why

- Target bar not met. Exact, per-point, corrections, and decline all
  miss by a wide margin on held-out data. Preview is a plan, not a
  launch, until held-out real-frame metrics meet LOOP.md.
- Candidate v8 not integrated. No strip reader, weights asset, or
  confidence channel exists in the app. `BoardObservation` cannot carry
  flags today.
- Thresholds need re-derivation for the shipped configuration: v8 bar
  head, tray handling decision, app corner convention, and any
  quantization. Current 0.49 / 0.74 pair is v6-derived.
- Corner detection on handheld tilted case boards fails on the small
  real tilted set. Rectification quality gates everything downstream.
- Occupied point accuracy, especially red versus black and the
  Ow_-WNcpLKo auto-corner interaction, is the dominant error. Bar
  improved in v8 but unseen nonzero bar still rests on 8 strips.
- Photo-tab flag overlay geometry is designed but unproven against a
  real photo. It needs the strip-region mapping from the integrated
  reader.
- Product calls for Zachary: whether checked marks clear on transform
  (recommended yes), whether needs-check is a queue or highlight-only
  (prototype does queue with scan copy), and whether a declined board
  offers hand-correct immediately or pushes retake first.
- Verification limits of this iteration: repo code was read only, not
  run. The app was not built, no tests were run, and inference cost is
  an arithmetic estimate from layer shapes, not a device measurement.
  The prototype is synthetic data only, rendered at phone width and
  screenshot-checked. Interaction logic is mock-verified, not
  test-verified.

## 9. Deliverables in this directory

- `INTEGRATION-iter9.md`: this document.
- `review-flags-prototype-iter9.html`: standalone prototype extended
  from iter8-flags, synthetic board only, no external assets, no
  downloaded frames. New in iter9: decline scenario toggle, confidence
  channel data inspector for the selected stack, integration notes.
- `prototype-phone-iter9.png`: headless Chromium screenshot at 430px
  width, visually inspected. Board, flags, legend, queue, editor,
  totals, borne-off warning, and confirm row render inside the phone
  frame with no horizontal overflow.
