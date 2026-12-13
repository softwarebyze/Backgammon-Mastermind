# Iteration 17 pseudo-label protocol (pre-registered before any scoring)

Written before measuring v14 or any candidate on the eval subset
below. No em dashes. Mandatory review retained. Synthetic numbers
are not real-photo accuracy. Every real number from this track is
a development-set number (see split rationale).

## Why this split

The iter16 pseudo track used teacher v10, pseudo frames from the
5 pristine22 sources, no decline mechanism, and scored pristine22
repeatedly, so pristine22 is development-set for that track and
pristine22/all221 must not be scored as held out for any pseudo
candidate. This redo therefore:

- Teacher is candidate v14 only: point head G36e1a10
  (iter14-train/model_v14_candidateG36e1a10.npz, sha256 asserted
  against candidate-config-v14.json), bar head F2e2a275 frozen
  byte-equal in every snapshot, bar DP single signed observation
  gamma 2.0, temperature 1.12.
- Pseudo-train and eval sources are drawn only from expanded94
  sources, which are already a development-set for v14 selection.
  No pristine source (pristine9/10/11/12/15/16, pristine22,
  pristine32/38, iter14/15/16 new sources) is used for pseudo
  training, eval, or selection, so honest cells are not spent.
- wikimedia-commons is excluded from both sides: heterogeneous
  photos, per-photo corners, source grouping not meaningful.
- Japan F12tRMaLh6w (sign-ambiguous) is excluded from all
  sign-sensitive use; it is in neither set, asserted in code.
  Cyprus d1bnF87b-co likewise in neither set.
- pristine22 and all221 are never scored in this track, asserted
  by source disjointness and eval size. expanded94 as a whole is
  never scored either; only the disjoint eval subset below.

## Split (fixed)

Pseudo-train sources (7): cKO7bBCb7II, Ow_-WNcpLKo, a-NjHUOIo8w,
5iOq4qCi-mM, spW1KHxS2lU, 7KmvYPa0kus, b8Ncyz-tht0.
Eval-selection sources (6): 41aNoSehfZw, 6KkgZf582ro, rACn3XKLOMM,
PPu38oxZNaE, d6rmNTK5zH8, DZvi938AG-k.
Intersection empty, asserted. Eval subset is the labeled frames
of the eval sources (expected 44), manual and auto corners.
It is a development-set: expanded94 was used to select v14, and
this subset is used to select among the snapshots below. It must
never be quoted as held out. A pseudo candidate that looks good
here still needs a fresh source-held-out check by the coordinator
before any adoption claim.

## Pseudo frames and labels (no hand labels in training)

- Frames: labeled-status frames of pseudo sources (hand count
  labels never read; code sanitizes rows to source_id, status,
  frame_path, board_corners_px before any training use and
  asserts no points/bar/borne_off/positive_color keys survive)
  plus extra on-disk frames of pseudo sources that appear in no
  label row. Quarantined frames are excluded by status (hands,
  break screens, uncertain stacks).
- Corners: manual geometry only (refit map if present, else row
  corners; extra frames use the single corner set of labeled
  frames from the same source directory, image size asserted
  equal). Corners are geometry metadata, not count labels. This
  matches the manual-corner product mode; auto-corner transfer
  is measured on the eval subset.
- Teacher labels: v14 predict_probs (T 1.12) on the manual warp,
  bar DP gamma 2.0, in model space (positive = lighter set), so
  no sign metadata is read for training. Point counts 0..23 are
  the pseudo targets; tray strips get loss weight 0.
- Frame sanity gates, fixed here: exclude a pseudo frame if mean
  chosen probability over strips 0..25 is below 0.35, or total
  borne-off slack from the DP exceeds 12. Exclusions reported.
- Strip weights: height weight by pseudo height (0:1.0, 1:2.6,
  2:3.6, 3:3.8, 4:4.4, 5+:4.4, as v16) times chosen probability;
  strips with chosen probability below 0.30 get weight 0.
- Variants per kept frame (6): clean, shifts (+3,-2), (-3,+2),
  (+5,+3), (-5,-3) px on strip extraction, and one photometric
  variant (gamma/brightness/noise, seeded). Teacher label comes
  from the clean manual warp for all variants, so the mechanism
  is totals-DP targets plus corner-jitter consistency on real
  textures, not only self-sharpening.

## Arms, training, decline

- Arm P: shared synthetic replay (350 boards, id plus auto_jitter
  rows, v16 mix and themes) plus pseudo rows.
- Arm C (control): same shared synthetic rows plus extra synthetic
  rows matched in count to pseudo rows, same seeds otherwise.
  Difference P minus C attributes the pseudo effect.
- Selection synthetic: 200 fresh-seed boards, id plus auto_jitter,
  test themes, never trained on.
- Init v14 point head, bar frozen byte-equal asserted per
  snapshot. Loss and optimizer as train_v16 train_one_epoch
  (label smoothing, sign/empty aux, focal, lambda_geo 36),
  2 epochs, lr 0.00010 then 0.00007, batch 20 rows.
- Snapshots per arm: alpha 0.05, 0.10, 0.20 toward trained from
  v14. Six candidates plus v14 baseline.
- Decline mechanism present in every reported cell: decline if
  min chosen probability over strips 0..25 is below 0.6 OR bar
  margin (top1 minus top2 of bar net distribution) is below
  tau 0.55, exactly the candidate pair. Confident-wrong means
  accepted (not declined) and not exact. Thresholds are not
  re-tuned here.
- CPU bounded: BLAS/OMP threads 2, render workers 2.

## Selection rule and guardrails (fixed)

Score (auto corners, eval44 development-set plus synthetic):
mean of pooled per-point, macro per-point, pooled occupied,
macro occupied on eval44 auto, plus 0.25 times synthetic
auto_jitter per-point. Rank guardrail passers by score.
Guardrails versus v14 on the same cells: decline 100 percent and
confident-wrong 0 on eval44 manual and auto; exact auto at least
v14 auto and exact manual at least v14 manual; macro per-point
and macro occupied auto not below v14 by more than 0.01;
synthetic auto_jitter per-point not below v14 by more than
0.005; synthetic confident-wrong at most v14 plus 2.
Promising verdict additionally requires pooled per-point and
pooled occupied auto both above v14. If no candidate passes,
reject all, v14 kept. Even a pass is development-set evidence
only, not adoption.
