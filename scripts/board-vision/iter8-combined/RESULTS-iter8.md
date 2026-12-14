# Iteration 8 results (2026-12-12)

Draft PR #408, branch feat/board-vision-sim-loop, stacked on PR #397. Mandatory Board/Photo review retained. Downloaded frames local only, never committed. Target bar not met.

## Headline: v8 dedicated bar head adopted

Bar failure root cause was vertical position: real bar checkers sit near the vertical center of the bar, the renderer stacked them from the field edge and half-height strips clipped centered checkers. V8 freezes v6 point weights exactly, adds a dedicated bar head trained only on synthetic bar crops (vertically centered crop, neighbor columns masked, flip-averaged, DP sign restriction), renderer bar stacks centered with jitter. Selection on held-out synthetic plus expanded93 macro; never pristine/new/unseen. No v7 rebalance.

Sign bug fixed: harness LIGHT_POSITIVE flipped cream/mint/yellow positive rows. Danish n4vUXc_UE6k was a sign bug, not appearance failure: v6 Danish 51.0% per-point flipped, 68.8% manual / 69.8% auto corrected. Labels now carry positive_is_lighter. Prior metrics for cream/mint sources were understated.

## Final evaluation, merged 143 labeled frames, 29 sources, 145 quarantined

Exact = all 24 points plus both bar counts, totals DP, decline min confidence below 0.6. Decline 100% and confident-wrong 0 in every cell. Expanded94 is expanded93 plus the newly labeled Wikimedia tilted frame; it is partly development-set. Unseen31 and iter8 additions are reported separate and were not used for selection.

| Subset | Model | Corners | Exact | Per-point | Corrections | Bar nonzero |
|---|---|---|---|---|---|---|
| expanded94 (dev) | v6 | manual | 9/94 | 80.3% | 5.03 | 2/19 |
| expanded94 (dev) | v8 | manual | 12/94 | 80.4% | 4.84 | 8/19 |
| expanded94 (dev) | v6 | auto | 9/94 | 75.6% | 6.12 | 2/19 |
| expanded94 (dev) | v8 | auto | 10/94 | 75.8% | 5.93 | 10/19 |
| unseen31 | v6 | auto | 1/31 | 75.5% | 6.35 | 0/8 |
| unseen31 | v8 | auto | 1/31 | 75.0% | 6.29 | 2/8 |
| unseen31 | v8 | manual refit | 2/31 | 75.8% | 6.06 | 2/8 |
| iter8 additions18 | v6 | auto | 0/18 | 69.2% | 7.83 | 0/7 |
| iter8 additions18 | v8 | auto | 0/18 | 69.4% | 7.78 | 2/7 |
| all143 | v6 | auto | 10/143 | 74.8% | 6.38 | 2/34 |
| all143 | v8 | auto | 11/143 | 74.9% | 6.24 | 14/34 |
| all143 | v8 | manual refit | 14/143 | 76.1% | 5.92 | 11/34 |

## Data added

5 new pristine sources, 16 labeled, 19 quarantined (Chicago, Charlemagne, Malta, Montreal, Oslo). First evaluation v6 auto 0/16 exact, 75.0% per-point, 6.38 corrections; manual 53.1% (corner convention gap). Danish-like Charlemagne and Montreal read 81.2% auto under correct sign. Weak: Malta red-on-red, Oslo pale grey.

First labeled real tilted set: 3 frames (2 portrait phone shorts, 1 Wikimedia starting position), 4 quarantined. Manual quad v6: 0/3 exact, 73.6% per-point, 6.33 corrections. Auto corner detection fails on handheld case boards (463-514px error portrait, 66-222px after orientation normalization); gate not validated on real tilt, n=3, threshold not tuned. Decline safe throughout.

Corner refits: new16 manual corners refit geometry-only; new16 manual per-point 61.2% to 75.0%, corrections 9.62 to 6.44, exact still 0/16 with v6. All124 manual 76.8% to 78.6%.

## Review flags prototype

Standalone prototype in iter8-flags with two-tier flags. Unseen31 measured: priority 9.94 flags/board P41.9 R60.0; combined 19.10/board P31.6 R87.0; residual 0.90/board after perfect flagged-only correction; unflagged 86.9% correct. Flags order attention, they do not lighten review yet. PR #397 BoardObservation has no per-point confidence channel, so flags cannot appear in-app until reader integration.

## Blockers

Exact and per-point far below 75-90% / 98% target; decline 100%. Ow_-WNcpLKo empty-to-occupied under auto misregistration remains. Auto corner detection fails on handheld tilted case boards. Candidate not integrated, no phone preview. Malta/Oslo appearance weak spots.
