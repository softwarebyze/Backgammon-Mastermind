# Implementation plan, iteration 23 integration (unapplied)

Status: preparation only. No app code was changed, nothing was
compiled in the repo, nothing was pushed, PR #408 was not merged.
Candidate v14 is not integrated. Mandatory Board/Photo review,
explicit corner confirmation, explicit review confirmation, no
auto-accept, decline 100% and confident-wrong 0 on measured cells
all stand. Every metric below is flagged prototype, synthetic,
development-set, or spent as applicable. No em dashes. No numeric
confidence, margin, or score reaches the UI.

Heads verified by coordinator recheck in this directory
(ghapi-recheck-iter23.json): PR #397 head 62f8729, PR #408 head
9f318896, ancestry ahead 34 behind 0, both open draft mergeable
clean. Main is 4 commits past the PR #397 reported base; that is
the parallel reader track's call, isolated from this plan.

Repo inspection caveat: the local tree at
~/workspace/board-vision-sim-loop/repo is at 89c8567, which predates
the PR #397 head 62f8729 by the 7 reader-track commits iter21
enumerated (23 files, adding src/lib/board-vision/rail-check.ts and
point-read.test.ts among others, and refactoring photo review).
Paths below are exact for the inspected tree and must be re-verified
against 62f8729 before any patch is written. Repo execution remains
blocked: no node_modules in the local tree.

## 1. Prefill and review: prototype to repo mapping

### 1.1 What exists today (inspected tree)

- src/features/positions/photo-use-import.ts: usePhotoImport hook,
  the flow owner. scanPhoto tries overheadBoard, then locateBoard
  (src/lib/board-vision/locate-board.ts), falling back to a
  suggestion crop or the full image frame. Conflict with the
  iter21 spec: on load, a detected crop or overhead result runs
  recognizeBoard immediately with no explicit corner confirmation.
  The plan below removes that auto-read; the detector only
  prefills handles.
- src/features/positions/photo-import.tsx: PhotoImport and
  PhotoImportWorkspace. Corner stage renders PhotoPreview with
  draw mode, bar-width stepper, reset, and a Detect button that
  calls state.recognize. Review stage renders PhotoReview keyed by
  revision. This is where route copy and per-corner engagement UI
  land.
- src/features/positions/photo-preview.tsx: PhotoPreview, props
  photo, crop, drawing, onChange(corners), onFinish, busy. Drag
  handles already exist via cropHandle. Needs one added callback
  for per-corner engagement (drag start or handle tap reports the
  corner index); no geometry logic moves into the component.
- src/features/positions/photo-review.tsx: PhotoReview, props
  source {photo, crop}, observation, onImport, onRecalibrate.
  Already has Board/Photo toggle, PhotoCountEditor corrections,
  mirror/rotate/colors transforms, totals, a borne-off confirm
  checkbox naming both missing counts, on-roll choice, and Use
  disabled until valid plus reviewed plus player. Gaps against
  iter22: no separate always-confirm bar step, no undo/redo, the
  colors swap is unguarded (no sign-ambiguous blocker), no flag
  tiers or review queue, conflicts are the only uncertainty
  surface.
- src/features/positions/photo-draft.ts: PhotoDraft (points, bar,
  conflicts), photoTotals, transformPhotoDraft, photoDraftPosition
  (throws unless reviewed; borne-off derived as 15 minus totals).
  This is the conversion seam between signed review counts and the
  app Position type.
- src/lib/board-vision/types.ts: ImagePoint, BoardCorners,
  PixelImage, BoardCalibration {corners, barRatio, screenGrid},
  BoardObservation {points, bar, checkers, conflicts,
  reviewRequired: true}. The literal true is the existing
  mandatory-review anchor; keep it.
- src/lib/board-vision/recognize.ts, overhead.ts, locate-board.ts,
  geometry.ts, checker-model.ts, load-photo.ts: current reader.
  checker-model.ts already imports a JSON weights asset
  (assets/board-vision/checker-model.json, 63,796 bytes) eagerly;
  the v14 weights must not follow that pattern (section 2).
  load-photo.ts already uses expo-asset Asset.fromModule for
  demo.jpg, so the asset loading route exists in-repo.
- src/lib/storage.tsx: MMKV via react-native-mmkv, getItem/setItem
  JSON helpers with corrupt-payload drop. This is the corrections
  store seam (section 4). zustand is a dependency but the photo
  flow uses plain useState; keep it that way, no new store.
- src/translations/*.json (10 locales): all new copy goes through
  translate keys under positions.photo, en first, others flagged
  for translation. No hardcoded strings in components.

### 1.2 New pure-logic modules (mechanical ports, tests port too)

All under src/lib/board-vision/, zero React imports, erasable type
syntax, mirroring the standalone prototypes:

1. prefill.ts, port of prefill_logic.py: Route
   (accept_prefill, warn_prefill, manual_default), Stage,
   catastrophicGate(quad) with the 1e-9 epsilon (section 3),
   quadIsConfirmable, and a PrefillSession reducer or class with
   start, dragCorner, confirmCorner, canConfirmCorners,
   confirmCorners, backToCorners, confirmReview, provenance,
   flagCuts. Port test_prefill_logic.py (53 checks, prototype,
   synthetic) to prefill.test.ts in repo jest style.
2. review-session.ts, port of review_logic.py: declineDecision
   (strict boundaries, malformed declines), barEscalated,
   BoardCounts signed-count helpers (validate, onBoard, borneOff,
   totalsValid, mirrored), ReviewSession with correctPoint,
   correctBar, undo, redo, confirmBar, confirmBorneOff,
   chooseOnRoll, confirmSign, blockers, canComplete, complete.
   Port test_review_logic.py (62 checks, prototype, synthetic) to
   review-session.test.ts.
3. reader-v14.ts, the iter17 board-vision-v14.ts (28,575 bytes,
   zero imports) moved in unchanged except prepareWeights gains a
   float16-decoded entry point (section 2). Exports already fit:
   extractFeatures, analyzeBoard, assignFlags, decodeBarDp,
   FLAG_CUTS, DECLINE_MIN_CONF 0.6, BAR_MARGIN_TAU 0.55.
   analyzeBoard already returns reviewRequired literal true and an
   internal confidence channel that must stay internal.
4. weights-loader.ts: lazy float16 asset load, header and hash
   validation, bit-trick decode, session cache, typed failure
   result (section 2). No top-level import of the asset.
5. corrections-record.ts, port of corrections_logic.py (new this
   iteration, 36 checks, prototype, synthetic): buildRecord,
   validateRecord, setConsent, exportPayload, diffCounts. Plus a
   thin MMKV adapter in src/features/positions/photo-corrections.ts
   (section 4); the pure module does no IO.

### 1.3 State shape and ownership

usePhotoImport remains the single flow owner; components stay
presentational. Proposed hook state, replacing the current
calibration/initial/previous/observation/needsBox cluster:

- photo: BoardPhoto or null (uri plus decoded PixelImage).
- session: PrefillSession or null. Owns route, stage, quad in
  normalized coordinates, engaged corners, provenance. The hook
  converts normalized quad to BoardCalibration pixel corners plus
  barRatio at the recognize seam only; PhotoPreview keeps working
  in pixel corners, with conversion helpers in geometry.ts.
- read: { observation, declined, signAmbiguous, flags } or null.
  Observation extends BoardObservation with flag tiers per strip
  (priority-check, needs-check, unflagged, bar-always-confirm),
  decline boolean, and sign state. No chosen_prob, margin, or
  qnet in component props; those stay inside reader-v14 and the
  decline decision.
- review: ReviewSession or null, created from the read's signed
  counts. PhotoReview renders from it and dispatches its methods;
  local useState for draft/reviewed/player in photo-review.tsx is
  deleted in favor of the session so blockers() is the single
  source for Use enablement.
- busy, error, revision as today. The operation token pattern for
  stale async work stays and also guards the weights load.

Transitions enforced by construction, same as prototype:
confirmCorners is the only path corners to review and is the only
place the read runs; confirmReview/complete is the only path to
done and to onImport; drag in review discards the read and returns
to corners; back-to-corners keeps the quad, discards the read; a
new photo creates a fresh session, no confirmation carries over.
The current auto-read on detected crop and the overhead bypass in
scanPhoto are removed: overhead and locateBoard results become
detector quad candidates fed to catastrophicGate, nothing more.
Forced-manual routes (landscape, diagonal, end-on per iter14 to
iter17) start manual_default regardless of detector output.

Flag-cut provenance: untouched accept_prefill uses auto cuts
(priority 0.50, needs-check 0.81, bar escalation 0.35,
development-set derived); any drag, warn route, or manual_default
uses manual cuts (0.53, 0.79, 0.38, development-set derived).
Proposal to verify, not a measured result.

### 1.4 Component changes

- photo-import.tsx: corner stage copy per route ("We guessed the
  board corners. Drag any corner that is off, then confirm." plus
  warn line "Check each corner. Drag any corner that is off."),
  Detect button becomes "Use these corners", disabled until
  canConfirmCorners; invalid user quad shows plain copy, quad never
  silently replaced. Manual-default fallback copy when weights or
  detector fail (section 2): same handles, neutral inset quad.
- photo-preview.tsx: add onEngageCorner(index) fired on handle
  drag start and handle tap; engaged state rendered as
  checked-by-you only. No other change.
- photo-review.tsx: render blockers as plain reason copy; flag
  queue orders correction targets priority first, bar first when
  escalated, bar halves always confirmed as their own step;
  undo/redo buttons wired to ReviewSession; sign-ambiguous blocker
  shows explicit color-to-side confirm with swap option, and the
  existing unguarded colors transform is removed or gated to the
  sign-confirm action so one tap cannot invert a determined read;
  borne-off confirm keeps naming both counts; Use disabled until
  canComplete.
- photo-count-editor.tsx and photo-reconstructed.tsx: unchanged
  except receiving flag tier per point for ordering/highlight, no
  numbers.
- Tests: photo-import.test.tsx, photo-review.test.tsx,
  photo-use-import.test.ts updated for no-auto-read and blocker
  behavior; new prefill.test.ts, review-session.test.ts,
  corrections-record.test.ts. All owed, none run here (repo
  execution blocked).

### 1.5 Where corrections are saved, opt-in training path

On complete() only, the hook builds a corrections record
(section 4) from reader counts (before) and final counts (after)
and writes it to MMKV under a versioned key prefix via
src/lib/storage.tsx helpers. Saving is local, silent, and never a
condition of import: if the write fails, import still succeeds.
Records become training data only if the user later opts in
(section 4 consent flow) and an export is explicitly triggered;
export payload excludes record id and precise timestamps. There is
no upload code in this plan; adding one needs its own review,
endpoint, and consent copy. Photo bytes are never part of a
record, so opt-in training from records alone yields
counts/corners/flags supervision, not image training data; image
donation would be a separate, explicit per-photo consent, out of
scope here.

## 2. Float16 bundle plan

Format: weights-v14-f16.bin, 398,180 bytes including 64-byte
header (magic BVW1, version, format code, param count 199,058,
sha256 of payload), gzip-9 proxy 322,411 bytes (iter18,
standalone measurement). Int8 rejected (counts changed on 4 of 53
synthetic parity boards, flag tiers 21 of 1378 strips, chosen-prob
shift up to 0.43, synthetic). JSON 2,757,779 bytes is debug/export
only, never shipped. Float16 evidence: counts 53/53 synthetic
parity boards, flag tiers 0 of 1378 strips changed (synthetic);
expanded94 counts 94/94 both modes, flag flips 4 of 4888 strips,
chosen-prob max shift 0.00270 (development-set, spent for
selection; iter19 PASS). Retained prepared weights 778 KiB
Float32Arrays regardless of format (standalone Node measurement).

Placement and config:
- File at assets/board-vision/weights-v14-f16.bin, next to the
  existing checker-model.json and demo.jpg.
- app.config.ts already has assetBundlePatterns ["**/*"], so no
  change there. metro.config.js (PostHog plus Uniwind wrappers, no
  resolver overrides today) needs resolver.assetExts to include
  "bin", since bin is not a default Metro asset extension. That is
  the only Metro change; verify against 62f8729 and in an EAS
  build, uncompiled here.
- Binary asset ships in the app binary, outside the JS bundle and
  outside OTA payloads (expo-updates is configured, runtimeVersion
  policy appVersion). Weights changes then need a store build,
  which is desired while decline is 100%: no silent model swap
  via OTA. Fallback if assetExts proves unacceptable: same bytes
  base64 in a lazy JS module, 530,908 chars, gzip proxy 348,504
  bytes, OTA-updatable at a 33% premium (iter18). Not preferred.

Lazy load:
- Nothing imports the asset at module top level. First photo-import
  open (or first corner confirmation, decide at implementation;
  first open hides latency behind corner dragging) calls
  weights-loader.loadWeights() once; result cached in a module
  promise for the session, concurrent calls share it.
- Load route: expo-asset Asset.fromModule(require of the .bin),
  the pattern load-photo.ts already uses for demo.jpg, then read
  bytes via expo-file-system (already a dependency) or fetch
  arrayBuffer on the asset uri; verify which avoids the base64
  transient (4/3 inflation) on device. Web target needs its own
  check: decode-photo.web.ts exists, so a weights-loader.web.ts
  split may be required; unverified.
- Validate before decode: byte length exactly 398,180, header
  magic, version, format code, param count, payload sha256.
  Decode with the bit-trick decoder (3.56 ms CPU median standalone
  Node; lookup table 1.61 ms but 256 KiB table if retained; naive
  Math.pow 7.02 ms, do not ship). prepareWeights validates shapes
  and finiteness once.
- Failure fallback, every failure mode (asset missing, hash
  mismatch, decode throw, unsupported platform): route becomes
  manual_default with neutral inset quad, plain copy that corner
  guessing is unavailable, full manual flow and mandatory review
  unchanged, read falls back to the existing recognizeBoard path
  or manual count entry per coordinator decision at landing. A
  failed load never blocks import, never retries in a loop (one
  attempt per session, next photo may retry), and never shows a
  numeric error to the user. Failure reason is a local diagnostic
  code only.

## 3. TypeScript parity plan and checks

Existing parity (iter17, synthetic, standalone): 53 boards (48
rendered synthetic plus 5 degenerate), feature bytes exact, logit
max abs diff 4.6e-6 against 2e-5 tolerance, chosen-prob max diff
8.7e-7 against 5e-6, per-strip argmax 1590/1590, decoded counts
53/53 boards and 1484/1484 strips, flags/tiers/queue 53/53,
decline 53/53, bar escalation 53/53. All 53 decline at shipped
cuts, as expected. Unit tests 8 pass under node --test standalone.
Float16 layer on top: section 2 numbers (synthetic plus
development-set).

Port checks owed when repo execution unblocks:
1. Move parity vectors with the code: parity-reference.json,
   parity-inputs.bin.gz, parity-feats.bin.gz from iter17-ts become
   a jest parity test or a scripts/board-vision check, not app
   bundle content. Same tolerances as iter17; any tolerance
   widening needs a written reason.
2. Epsilon boundary note from iter22: exact-boundary gate
   constructions tip catastrophic in floating point (area 0.08
   computes as 0.07999999999999992, edge ratio 6.0 via hypot lands
   above 6). Safe direction, but the TS gate adds 1e-9 epsilon to
   every catastrophic and warn comparison so strictly-below and
   strictly-above semantics match spec text. Add boundary tests:
   area exactly 0.08 and 0.98 warn not manual, ratio exactly 6.0
   and 3.5, angle exactly 25 and 45 degrees, corner exactly on
   image edge allowed, epsilon outside declines. Python prototype
   keeps strict comparisons; tests there use just-inside values,
   so parity of boundary semantics is asserted in TS tests, not by
   diffing Python output at exact boundaries.
3. Decline and tau boundaries: min chosen_prob exactly 0.6 and bar
   margin exactly 0.55 do not decline, epsilon below declines;
   malformed inputs (wrong strip count, NaN, out of range)
   decline. No epsilon on these two: they are probability cuts,
   strictness is the spec (iter22).
4. Counts and flag tiers: decoded counts exact on parity vectors;
   flag tier agreement exact under float32, and under float16 the
   accepted envelope is the iter18/iter19 evidence (0 of 1378
   synthetic strips, 4 of 4888 development-set strips, all within
   0.0006 of a cut). Any new float16 tier flip beyond that envelope
   on the parity set fails the check.
5. Signed-count conversion parity: reader strip counts to
   BoardCounts to PhotoDraft to Position round-trip tests,
   including bar halves, borne-off slack, sign swap mirroring, and
   photoDraftPosition throwing when unreviewed.
6. Determinism: same photo plus same corners twice gives identical
   counts, flags, decline. No Date, random, or locale input in
   reader or gate code.

## 4. Corrections-saved schema

Prototype: corrections_logic.py plus test_corrections_logic.py in
this directory, 36 checks pass, 0 fail (prototype, synthetic),
including a 2,000-trial sweep with zero export-without-opt-in
violations. This was the one clear gap in prior prototypes, so it
is the only extension this iteration.

Record fields (schema_version 1):
- record_id: local random id, never exported.
- created_at, confirmed_at: ISO 8601 with timezone. Export keeps
  only confirmed day.
- candidate_id, weights_format: model provenance, e.g. v14,
  float16.
- route, provenance, declined, sign_ambiguous, sign_swapped.
- corners_normalized: final confirmed quad, 4 pairs in [0,1].
  Geometry only; no photo, no uri, no EXIF, no location.
- before, after: signed points[24] (positive white, negative
  black) plus bar {white, black}; both totals-valid, over-count
  rejected, never clamped.
- corrections: derived diff, list of {place, before, after} for
  changed points and bar halves; validator recomputes it, forged
  diffs fail.
- flags_shown: list of {place, tier} with tier in priority-check,
  needs-check, unflagged, bar-always-confirm. Tiers only, never
  scores; forbidden-key scan rejects confidence, chosen_prob,
  margin, score anywhere in the record.
- on_roll: white or black.
- consent: {state not_asked/opted_in/opted_out, consent_version,
  decided_at}. Default not_asked. Opt-in requires version plus
  timestamp; revoke always allowed and blocks future export.
- storage device_only, upload never_by_default: literal fields,
  validator rejects any other value.

Privacy and consent rules:
- Local only by default. No upload path exists in the prototype or
  this plan; exportPayload returns null unless consent is a
  complete opt-in, and even then only produces a payload object
  for an explicit user-triggered export.
- Consent ask is separate from import: never during review, never
  blocking Use, default answer no, plain copy stating records
  contain counts, corners, and flags, not photos. Ask once, store
  decision, settings toggle to revoke and to delete all records.
- Retention: cap stored records (propose newest 200, oldest
  dropped) in the MMKV adapter; delete-all in settings; records
  excluded from any analytics (PostHog is in the app; corrections
  must never be sent there).
- Training use: opted-in exports are labeled user-corrected,
  route and decline state attached, and must be split by user
  session before any evaluation use; they are not held-out data
  and must not be quoted as accuracy evidence. Spent/development
  labeling applies to any metric derived from them.

## 5. Hermes and device timing checklist (owed since iter18)

Nothing here was measured on device. Standalone anchors: inference
20.24 ms CPU per board, extractFeatures about 1.23 to 3 ms CPU,
float16 decode 3.56 ms CPU bit-trick, retained 778 KiB (all
standalone Node on throttled VM, synthetic parity inputs).

Owed checks, lowest-end target device first, release build:
1. Cold first photo-import open: asset resolve plus read plus hash
   plus decode plus prepareWeights, wall time; target no visible
   stall before corner stage renders.
2. analyzeBoard per board, manual and auto provenance, p50 and
   p95 over at least 20 boards; confirm one-shot review budget,
   not viewfinder.
3. Corner drag frame rate with quad overlay and guides on the
   largest supported photo; per-corner engagement taps register.
4. Memory: peak during load (source buffer plus prepared 778 KiB),
   steady state after, behavior under memory warning mid-review.
5. Metro assetExts bin change in EAS build: asset present in iOS
   and Android bundles, absent from OTA payload, web build either
   loads or falls back to manual_default cleanly.
6. Failure drills on device: corrupted asset (hash mismatch),
   missing asset, airplane mode (must be irrelevant, fully
   offline), each landing in manual_default with import intact.
7. Sign-ambiguous prompt and undo/redo affordances with a
   Japan-kind photo; warn-route per-corner engagement usability;
   gate threshold sanity on tray-in-quad and cut-off-column
   photos.
8. Hermes bytecode size delta from reader-v14.ts plus prefill and
   review modules; startup time unchanged (lazy load proof: no
   weights work before first photo-import open).

## 6. Landing order when unblocked

1. Re-verify file map against PR #397 head 62f8729; absorb main
   only if the parallel track does.
2. Pure modules plus ported tests (prefill, review-session,
   corrections-record, reader-v14) with parity vectors; compile
   and typecheck.
3. Weights asset plus Metro assetExts plus loader with fallback;
   EAS preview build; Hermes checklist section 5.
4. Hook state machine swap in photo-use-import.ts, removing
   auto-read; component copy and blockers; translations.
5. Corrections MMKV adapter, consent settings surface, delete-all.
6. Fresh honest check on new sources before any accuracy language
   changes. Expanded94 is development-set and spent for selection;
   pristine sets are diagnostic; synthetic parity is fidelity
   evidence only.
