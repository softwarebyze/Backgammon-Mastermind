# Iteration 22 combined results, 2026-12-13

Candidate remains v14: point head G36e1a10 plus bar head F2e2a275
frozen byte-equal (array sha256 prefix 287be1e4) plus bar DP gamma
2.0 plus bar margin tau 0.55, decline threshold 0.6. Mandatory
Board/Photo human review retained. Target bar far from met:
all221 auto exact 21/221, per-point 76.6 percent, corrections
5.79, occupied 62.4 percent, bar nonzero 17/50 FP 6, decline
100 percent, confident-wrong 0 (honest-check cell, spent for
candidate comparison, not re-scored in iter22). Expanded94 is a
development set. Synthetic numbers are not real-photo accuracy.
No em dashes. Zachary not messaged, no routine report, nothing
merged into base, PR #408 stays draft.

## Training: stronger midlum dose, all 6 rejected, family dead

Pre-registration written before any iter22 training or scoring
(iter22-train/PREREGISTRATION-iter22-train.md). Exactly one lever:
larger alpha/share. One arm M10, family 200 rows (10 percent)
filling the whole existing 200-row hard cap, alpha 0.10/0.20/0.35,
epochs 1/2, 6 candidates, warm start v14, loss unchanged,
occupied-to-empty penalty explicitly not used. Selection only on
fresh-seed synthetic plus expanded94 macro/LOSO development-set.
No all221, pristine, or honest-check cell scored for selection.

Same-run v14: expanded94 auto exact 11/94, manual 11/94
(development-set); synthetic midlum occupied 67.3 percent,
positive 54.9 percent; synthetic confident-wrong pooled 53.

All 6 rejected, v14 kept, no honest cell spent. Best M10e2a35
score gain +0.0011 (below +0.0015 threshold), expanded94 auto
exact 7/94 (development-set), synthetic confident-wrong 56 vs
53, synthetic midlum positive 54.2 vs 54.9. Guardrails:
synthetic midlum positive strictly above v14 failed 6/6 (best
ties), expanded94 auto exact at least 11/94 (development-set)
failed 6/6, synthetic confident-wrong at most baseline failed
4/6. Dose-response: synthetic midlum occupied rises only via
the negative side (79.7 to 81.4) while positive falls
monotonically with alpha; main-variant positive 43.4 to 42.6
(synthetic). Per the pre-registered kill criterion, the midlum
family plus warm-start recipe is dead inside the caps. Further
work needs a different mechanism, for example the untested
occupied-to-empty penalty, under its own pre-registration.
Bar head byte-equal verified in all 6 candidates.

## Data: 21 new labeled pristine, honest-check only

8 new sources checked against canonical manifest and labels, 54
frames accounted: 21 labeled from 6 sources, 33 quarantined
(including 2 fully quarantined, digital and top-clipped/break,
sign not asserted). Sign positive lighter verified on all 6
labeled sources, smallest gap 22.53. Labels frozen before eval
(md5 afaeeb521b7e2d1a276bf42d0931686a), merged into canonical
labels and manifest after iter21 backups: totals now 476 labeled
frames, 111 labeled sources, 566 quarantined, 1043 label rows,
1216 manifest rows. Frames local only, never committed.
Japan F12tRMaLh6w not used, still sign-ambiguous.

Frozen v14 first eval, once, honest-check only, clearer-set
caveat (clearer separated overhead, source-weighted): manual
exact 0/21, per-point 71.2 percent, corrections 7.10, occupied
55.4 percent, bar nonzero 2/6 FP 0; auto exact 2/21, per-point
80.0 percent, corrections 4.90, occupied 74.4 percent, bar
nonzero 4/6 FP 0; decline 100 percent, confident-wrong 0 both.
Manual versus auto reversal on two sources is a corner-geometry
effect (narrow/wide bar), recorded as-is with no rerun. No
candidate scored on this set; spent as a v14 honest check, one
future candidate honest check may use the same frozen set.

## Integration: review-stage edge cases, no base movement

GitHub recheck via ghapi: PR #397 head
62f8729ac9b24e15b3a6636cbf5b324a61e8ea0f and PR #408 head
1807792bc18c220b8f46a4c341ad1c7f11e894e3, both open draft,
mergeable clean, compare ahead 33 behind 0, merge base 62f8729.
Main advanced 4 commits past PR #397 reported base; absorbing
main is the parallel reader track call, isolated from this push.

Review-stage spec and standalone prototype
(iter22-integration/spec-review-iter22.md, review_logic.py over
iter21 prefill_logic.py unchanged): decline and bar tau strict
boundaries, bar always-confirm, borne-off totals with over-count
blocking confirm, sign-ambiguous case blocks completion until
user confirms, undo/redo correction flow. Tests 62 pass 0 fail
including 4,000-trial sweep with zero completions while a
blocker stood; iter21 suite re-run 53 pass 0 fail. Finding:
exact-boundary gate constructions tip catastrophic in float,
safe direction, TS port should add 1e-9 epsilon. Unapplied and
uncompiled in repo; repo execution blocked, Hermes timing owed.

## Next steps

1. Occupied-to-empty penalty test only under new
   pre-registration, one change at a time, selection synthetic
   plus expanded94 development-set only, never tune on
   all221/pristine. Midlum dose lever is dead, do not retry.
2. More pristine sources honest-check only; Japan sign handling.
3. Prefill/review implementation behind mandatory review and
   float16 lazy weights when repo execution unblocks;
   Hermes/device timing.
4. Final deadline 2026-12-13 12:00 ET: honest final report,
   then remove cron board-vision-sim-loop.
