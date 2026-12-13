# Iteration 23 integration (2026-12-13)

Candidate unchanged: v14 not integrated. Mandatory Board/Photo
review, confirmation always, no auto-accept, decline 100% stand.
Preparation only: no app code changed, nothing compiled in the
repo, nothing pushed, PR #408 not merged, ~/workspace/bmm not
touched, repo tree read only. No em dashes.

## Verdicts

1. Implementation plan written: spec-implementation-iter23.md maps
   prefill/review prototypes to exact repo files, float16 bundle
   plan, TS parity plan with the iter22 epsilon note, corrections
   schema, and the Hermes/device checklist. Key finding from repo
   inspection: the current flow auto-reads on detected corners
   (photo-use-import.ts load path, plus overhead bypass), which
   conflicts with confirmation-always; the plan removes auto-read
   so the detector only prefills handles. Local repo tree is at
   89c8567, stale against PR #397 head 62f8729, so the file map
   must be re-verified at head before patching. Coordinator heads:
   PR #408 9f318896, PR #397 base 62f8729, ahead 34 behind 0.
2. Existing suites re-verified: prefill 53 pass 0 fail, review 62
   pass 0 fail (prototype, synthetic; copies run in this
   directory, outputs test-output-prefill.txt and
   test-output-review.txt).
3. One clear gap extended: corrections-saved record had no
   prototype. corrections_logic.py plus test_corrections_logic.py,
   36 checks pass 0 fail (prototype, synthetic), including
   2,000-trial sweep with zero export-without-opt-in violations.
   Default consent not_asked, device-only storage, never upload by
   default, no photo/EXIF/confidence fields, opt-in export strips
   record id and precise timestamps, revoke blocks export.

## Plan summary

- New pure modules under src/lib/board-vision/: prefill.ts,
  review-session.ts, reader-v14.ts (iter17 port), weights-loader.ts,
  corrections-record.ts, each with ported tests. usePhotoImport
  stays flow owner with PrefillSession plus ReviewSession state;
  photo-import.tsx gets route copy and confirm gating,
  photo-preview.tsx one engagement callback, photo-review.tsx
  blockers, flag queue, always-confirm bar, undo/redo, guarded
  sign confirm. Corrections saved to MMKV on completion only,
  local only, opt-in export only, no upload code in plan.
- Float16: assets/board-vision/weights-v14-f16.bin, 398,180 bytes,
  lazy load on first photo-import use, header plus sha256
  validation, bit-trick decode, session cache, Metro assetExts
  bin addition, assetBundlePatterns already covers it, outside OTA
  payload. Any load failure falls back to manual_default with
  import intact. Int8 rejected, JSON debug only.
- TS parity: iter17 synthetic parity stands (counts 53/53, flags
  53/53, decline 53/53); port adds 1e-9 gate epsilon with exact
  boundary tests, strict decline/tau boundaries at 0.6 and 0.55,
  float16 tier-flip envelope from iter18 synthetic (0 of 1378)
  and iter19 development-set (4 of 4888).
- Hermes/device timing: 8-item checklist in spec section 5, all
  owed, standalone anchors only (20.24 ms CPU per board synthetic
  parity inputs, decode 3.56 ms CPU standalone Node).

## Files (all in iter23-integration)

- RESULTS-integration-iter23.md: this file.
- spec-implementation-iter23.md: full plan, unapplied.
- corrections_logic.py, test_corrections_logic.py,
  test-output-corrections.txt (36 pass, prototype synthetic).
- prefill_logic.py, review_logic.py, test_prefill_logic.py,
  test_review_logic.py: iter22 copies unchanged, re-run here
  (53 and 62 pass, prototype synthetic).
- metrics-integration-iter23.json.
- Coordinator files already present: ghapi-recheck-iter23.json and
  related raw evidence, not modified.

## Exact commands used

```sh
cd ~/workspace/board-vision-sim-loop/iter23-integration
cp ../iter22-integration/prefill_logic.py ../iter22-integration/review_logic.py ../iter22-integration/test_prefill_logic.py ../iter22-integration/test_review_logic.py .
python3 test_prefill_logic.py > test-output-prefill.txt 2>&1
python3 test_review_logic.py > test-output-review.txt 2>&1
python3 test_corrections_logic.py 2>&1 | tee test-output-corrections.txt
```

## Blockers and owed checks

- Repo execution blocked (no node_modules): TS port, compile,
  typecheck, jest, Metro assetExts verification all owed. Nothing
  unapplied is claimed as integrated.
- Hermes/device timing owed since iter18; checklist in spec.
- File map re-verification against PR #397 head 62f8729 owed
  (local tree stale at 89c8567).
- Candidate accuracy unchanged, far from target bar; decline 100%.
  This iteration is integration preparation, not read quality.
