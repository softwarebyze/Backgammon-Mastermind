# Iteration 23 combined results, 2026-12-13

Candidate remains v14: point head G36e1a10 plus bar head F2e2a275
frozen byte-equal (array sha256 prefix 287be1e4) plus bar DP gamma
2.0 plus bar margin tau 0.55, decline threshold 0.6. Mandatory
Board/Photo human review retained. Target bar far from met:
all221 auto exact 21/221, per-point 76.6 percent, corrections
5.79, occupied 62.4 percent, bar nonzero 17/50 FP 6, decline
100 percent, confident-wrong 0 (honest-check cell, spent for
candidate comparison, not re-scored in iter23). Expanded94 is a
development set. Synthetic numbers are not real-photo accuracy.
No em dashes. Zachary not messaged, no routine report, nothing
merged into base, PR #408 stays draft. GitHub recheck before
push: PR #397 head 62f8729, PR #408 head 9f31889, ancestry ahead
34 behind 0, merge base 62f8729, parallel track isolated, main
4 ahead of PR #397 base and not absorbed.

## Training: occupied-to-empty penalty, all 12 rejected

Pre-registration written before any iter23 training or scoring
(iter23-train/PREREGISTRATION-iter23-train.md). Exactly one lever:
loss penalty beta times p_empty on truly occupied point strips,
arms P1 beta 1.0 and P3 beta 3.0 on identical data (pre-midlum
composition, zero midlum rows), epochs 1/2, alpha 0.05/0.10/0.20,
12 candidates, warm start v14. Selection only on fresh-seed
synthetic plus expanded94 macro/LOSO development-set. No all221,
pristine, or honest-check cell scored for selection.

Same-run v14: expanded94 auto exact 11/94, per-point 78.4
percent, occupied 65.7 percent (development-set); synthetic
pooled occupied-to-empty 3.296 percent, synthetic
confident-wrong pooled 42 (synthetic).

All 12 rejected, v14 kept, no honest cell spent. Three passed
guardrails but below the plus 0.0015 score threshold (best plus
0.0009, exact 11/94 development-set). Best scores plus 0.0031
failed exact floor at 10/94 (development-set). Near miss
P1e1a10 exact 11/94 (development-set), gain plus 0.001502,
failed only synthetic confident-wrong 43 vs 42 (synthetic).
Failure counts: exact floor 7/12 (development-set), synthetic
confident-wrong 4/12, synthetic empty band 2/12. Mechanism
guardrail passed 12/12: synthetic occupied-to-empty fell to
2.989 to 3.215 percent (synthetic), clean dose response, but
synthetic empty accuracy fell in all 12. Kill criterion not
triggered, so the penalty is not declared dead; it moves its
target error but pays in exact boards, empty accuracy, and
confident-wrong at tested doses. Any follow-up needs its own
pre-registration. Bar head byte-equal 12/12.

## Data: 36 new labeled pristine, honest-check only

10 new sources checked against canonical manifest and labels,
54 frames accounted: 36 labeled from 9 sources, 18 quarantined
(including 1 fully quarantined digital source, sign not
asserted). Sign positive lighter verified on all 9 labeled
sources, smallest median gap 55.69 Y units. Labels frozen
before eval, merged into canonical labels and manifest after
iter22 backups: totals now 512 labeled frames, 120 labeled
sources, 584 quarantined, 1097 label rows, 1280 manifest rows.
Frames local only, never committed. Japan F12tRMaLh6w not used,
still sign-ambiguous.

Frozen v14 first eval, once, honest-check only, clearer-set
caveat (clearer separated overhead broadcast, source-weighted,
thin/narrow-bar geometry, one tilted board): manual exact
2/36, per-point 64.9 percent, corrections 8.61, occupied 40.2
percent, bar nonzero 1/7 FP 1; auto exact 2/36, per-point 70.5
percent, corrections 7.25, occupied 46.6 percent, bar nonzero
1/7 FP 0; decline 100 percent, confident-wrong 0 both modes
(spent first-eval). No candidate scored on this set; spent as
a v14 honest check, one future candidate honest check may use
the same frozen set.

## Integration: implementation plan, no base movement

Implementation plan and standalone corrections prototype
(iter23-integration/spec-implementation-iter23.md,
corrections_logic.py): pure modules under src/lib/board-vision,
usePhotoImport stays flow owner, auto-read on detected corners
removed so detector only prefills handles, confirmation always,
no auto-accept. Float16 lazy binary 398,180 bytes, Metro
assetExts bin, load failure falls back to manual default.
TS parity plan with 1e-9 gate epsilon, strict decline/tau
boundaries. Corrections record schema: before/after, flag tiers
only, no photo/EXIF/confidence, consent default not_asked,
device only, never upload by default, opt-in export only.
Tests: prefill 53 pass, review 62 pass, corrections 36 pass
including 2,000-trial sweep with zero export-without-opt-in
violations (prototype checks, not app tests). Unapplied and
uncompiled in repo; local repo tree stale at 89c8567 vs PR #397
head 62f8729, file map must be re-verified at head before
patching. Hermes/device timing owed.

## Next steps

1. Penalty follow-up only under new pre-registration, for
   example empty-protecting pairing, one change at a time,
   selection synthetic plus expanded94 development-set only.
   Do not retry midlum dose.
2. More pristine sources honest-check only; Japan sign handling.
3. Prefill/review implementation behind mandatory review and
   float16 lazy weights when repo execution unblocks;
   Hermes/device timing.
4. Final deadline 2026-12-13 12:00 ET: honest final report,
   then remove cron board-vision-sim-loop.
