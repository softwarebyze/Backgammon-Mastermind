# Iteration 21 combined results, 2026-12-13

Candidate remains v14: point head G36e1a10 plus bar head F2e2a275
frozen byte-equal (array sha256 prefix 287be1e4) plus bar DP gamma
2.0 plus bar margin tau 0.55, decline threshold 0.6. Mandatory
Board/Photo human review retained. Target bar far from met:
all221 auto exact 21/221, per-point 76.6 percent, corrections
5.79, occupied 62.4 percent, bar nonzero 17/50 FP 6, decline
100 percent, confident-wrong 0 (honest-check cell, spent for
candidate comparison, not re-scored in iter21). Expanded94 is a
development set. Synthetic numbers are not real-photo accuracy.
No em dashes. Zachary not messaged, no routine report, nothing
merged into base, PR #408 stays draft.

## Training: midlum_positive_dark_pair, all 12 rejected

Pre-registration written before any iter21 scoring
(iter21-train/PREREGISTRATION-iter21-train.md, one arithmetic
correction appended before any candidate was trained or scored).
Family per iter20 diagnosis: positive Y 75 to 140 (mass 85 to
125, blue/blue-gray/slate/gray/red/green), negative Y 15 to 60,
gap 35 to 90, 30 percent white-positive versus saturated dark
red subvariant, point-color match 50/25/25, broadcast slice,
4 or 6 percent of rows inside the existing hard cap replacing
hue_close_lum and low_contrast share. Arms M4/M6 by epoch 1/2 by
alpha 0.02/0.05/0.10, warm start from v14. Selection only on
fresh-seed synthetic plus expanded94 macro/LOSO development-set.
No all221, pristine, or honest-check cell scored for selection;
blue-gray sources 4UruOwdoyu8 and B7O7UitabM0 untouched.

Same-run v14 baseline reproduced: expanded94 auto exact 11/94,
per-point 78.4 percent, occupied 65.7 percent, decline 100
percent, confident-wrong 0 (development-set); manual exact
11/94 (development-set). Synthetic v14 midlum slice jitter
occupied 67.8 percent, positive 55.9 percent, exact 23/240;
synthetic confident-wrong pooled 51.

All 12 candidates rejected, v14 kept, no honest cell spent on
any candidate. Best score M4e1a10 0.6794 versus v14 0.6779
(gain +0.0015) but expanded94 auto exact 10/94 (development-set,
guardrail at least 11/94), synthetic confident-wrong pooled 54
versus 51, synthetic midlum occupied 67.7 and positive 55.4
versus 67.8 and 55.9. Closest arms M4e1a02, M6e1a02, M4e2a02
kept expanded94 auto exact 11/94 (development-set) with score
gain +0.0004, still failing synthetic confident-wrong (52 versus
51) and synthetic midlum positive (55.8 versus 55.9).
Guardrail failures: synthetic midlum positive strictly above
v14 failed 12/12; synthetic confident-wrong at most baseline
failed 12/12; expanded94 auto exact at least 11/94
(development-set) failed 9/12; synthetic midlum occupied
strictly above v14 failed 7/12; one expanded94 occupied band
failure (development-set). Bar head byte-equal verified per
array in all 12 candidates. Sampler assert passed. Reading:
at 4 to 6 percent share and alpha 0.02 to 0.10 the family does
not move its own held-out synthetic slice; the main variant
subset is the weak cell (v14 synthetic jitter positive 43.3
percent, exact 4/168). A stronger variant needs its own
pre-registration (larger alpha or share, or the iter20 diagnosis
second-test occupied-to-empty penalty, not bundled).

## Data: 24 new labeled pristine, honest-check only

8 new sources checked against the canonical manifest, 50 frames
accounted: 24 labeled from 6 sources, 26 quarantined (including
2 fully quarantined sources, tilted glare and digital board,
sign not asserted). Sign positive lighter verified on all 6
labeled sources, median gaps 40.59 to 178.22. Labels frozen
before eval (md5 1358191bc48bec57388fbf203efd6106), merged into
canonical labels and manifest after iter20 backups: totals now
455 labeled frames, 105 labeled sources, 533 quarantined,
989 label rows, 1154 manifest rows. Frames local only, never
committed.

Frozen v14 first eval, once, honest-check only, clearer-set
caveat (mostly clear overhead): manual exact 5/24, per-point
80.4 percent, corrections 4.96, occupied 64.7 percent, empty
96.8 percent, bar nonzero 4/10 FP 0; auto exact 2/24,
per-point 79.5 percent, corrections 5.12, occupied 63.7
percent, empty 96.1 percent, bar nonzero 5/10 FP 0; decline
100 percent, confident-wrong 0 both. No candidate scored on
this set (training rejected all), nothing tuned on it; set is
spent for candidate comparison as a v14 honest check.

## Integration: prefill spec plus base merge

Manual-corners prefill spec refined (iter21-integration/
spec-prefill-iter21.md): three routes only (accept_prefill,
warn_prefill, manual_default); auto corners only prefill handle
positions; explicit corner confirmation always required;
confirm_review is the only path to done, so every read lands in
mandatory Board/Photo review; no auto-accept path. Catastrophic
gate declines to neutral manual default; borderline geometry
warns and blocks confirm until all four corners are dragged or
confirmed one by one; dragging a corner in review discards the
read. Standalone pure-logic prototype: 53 checks pass, 0 fail,
including 4,000-trial random event sweep with zero auto-accept
violations and 4,000-quad gate fuzz. Geometry cannot detect
rotated corner identity (8 of 24 orderings valid), so corner
order is the detector contract and user confirmation is the
backstop. Unapplied and uncompiled in repo; repo execution
blocked, Hermes/device timing owed, gate thresholds are proposal
values needing on-device validation.

Base assessment via ghapi reads: PR #397 head
62f8729ac9b24e15b3a6636cbf5b324a61e8ea0f, direct descendant of
loop base 66dff2f8c8c035234d704252d919cbfc4b130d0e (7 ahead,
0 behind); loop head 3abf3ceabe0b208d61fcb6d43bc1d7ba14d2da59
31 ahead of same base; tree-level file overlap zero (base delta
23 files, loop delta 561 added and 2 modified, no shared file).
Coordinator merged feat/offline-board-import at 62f8729 into
feat/board-vision-sim-loop only (merge commit recorded in
checkpoint), never into base, PR #408 stays draft. Heads
re-verified at merge time.

## Next steps

1. Stronger midlum test only under new pre-registration: larger
   alpha/share or occupied-to-empty penalty second test, one
   change at a time, same guardrails, selection synthetic plus
   expanded94 development-set only.
2. More pristine sources honest-check only; Japan sign handling.
3. Prefill implementation behind mandatory review and float16
   lazy weights when repo execution unblocks; Hermes/device
   timing.
4. Final deadline 2026-12-13 12:00 ET: honest final report,
   then remove cron board-vision-sim-loop.
