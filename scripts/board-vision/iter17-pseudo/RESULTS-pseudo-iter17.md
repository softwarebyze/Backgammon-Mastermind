# Iteration 17 pseudo-label results (2026-12-12)

Verdict: clean redo executed, all 6 candidates rejected, v14 kept.
No candidate passed the pre-registered guardrails. Pseudo training
protected exact versus the matched synthetic-only control but did
not improve over v14 on the source-disjoint eval subset. Mandatory
review retained. Every real number below is a development-set
number. Synthetic numbers are not real-photo accuracy.

## Protocol compliance

Pre-registered in PROTOCOL-pseudo-iter17.md before any scoring,
enforced with assertions in pseudo_iter17.py:

- Teacher v14 only: point G36e1a10, file sha256 asserted against
  candidate-config-v14.json, bar F2e2a275 frozen byte-equal in all
  6 snapshots, bar DP gamma 2.0, temperature 1.12.
- Source-disjoint: pseudo sources cKO7bBCb7II, Ow_-WNcpLKo,
  a-NjHUOIo8w, 5iOq4qCi-mM, spW1KHxS2lU, 7KmvYPa0kus, b8Ncyz-tht0
  (7); eval sources 41aNoSehfZw, 6KkgZf582ro, rACn3XKLOMM,
  PPu38oxZNaE, d6rmNTK5zH8, DZvi938AG-k (6). Intersection empty
  asserted. Both sides are expanded94 subsets only, already a
  development-set for v14 selection, so no pristine cell was spent.
  pristine22, all221, and expanded94 as a whole were never scored.
  Eval44 (44 labeled frames, 6 sources) is a development-set
  selection subset, never held out, and must not be quoted as such.
- Decline present in every cell: decline if min chosen probability
  over strips 0..25 below 0.6 or bar margin below tau 0.55, the
  candidate pair, not re-tuned. Decline 100 percent and
  confident-wrong 0 for v14 and all 6 candidates, both corner
  modes, eval44 development-set.
- No hand labels in training: pseudo rows sanitized to source,
  status, frame path, corners, asserted free of points, bar,
  borne-off, and color/sign fields. Targets are v14 DP counts in
  model space. Corners are manual geometry metadata only.
  Quarantined frames excluded by status. Japan F12tRMaLh6w and
  Cyprus d1bnF87b-co in neither set, asserted. wikimedia-commons
  excluded from both sides (heterogeneous photos, per-photo
  corners).
- CPU bounded: threads 2, render workers 2, wall 995 seconds
  under parallel-track contention.

## Data

Pseudo candidate frames 63 (47 labeled-status with labels unread,
16 extra on-disk unlabeled), 7 sources. Gates (mean chosen below
0.35 or DP slack above 12) excluded 4: two 5iOq4qCi-mM extra
frames at mean chosen 0.265, one a-NjHUOIo8w and one cKO7bBCb7II
frame with slack 16 and 25. Kept 59 frames, 6 variants each
(clean, 4 corner shifts, 1 photometric), 354 pseudo rows.
Strip weights: pseudo height weight times chosen probability,
zero below chosen 0.30. Arm P: 702 shared synthetic rows plus
354 pseudo rows. Arm C control: same 702 plus 354 extra synthetic
rows. Selection synthetic: 200 fresh boards, id plus auto_jitter.
2 epochs, lr 0.00010 then 0.00007, lambda_geo 36, alphas 0.05,
0.10, 0.20 toward trained from v14.

## Results, eval44 development-set plus synthetic

Auto corners, eval44 development-set:

| model | exact | per-point | macro pp | occupied | macro occ | corr | decline | conf-wrong |
|---|---|---|---|---|---|---|---|---|
| v14 | 5/44 | 78.8% | 74.0% | 63.8% | 57.2% | 5.20 | 100% | 0 |
| Pa05 | 5/44 | 78.8% | 74.0% | 63.8% | 57.2% | 5.20 | 100% | 0 |
| Pa10 | 5/44 | 78.8% | 74.0% | 63.8% | 57.2% | 5.20 | 100% | 0 |
| Pa20 | 4/44 | 79.0% | 74.8% | 64.2% | 58.6% | 5.16 | 100% | 0 |
| Ca05 | 4/44 | 78.7% | 73.9% | 63.7% | 57.1% | 5.23 | 100% | 0 |
| Ca10 | 3/44 | 78.5% | 73.8% | 63.3% | 56.8% | 5.27 | 100% | 0 |
| Ca20 | 3/44 | 78.6% | 74.5% | 63.5% | 58.1% | 5.25 | 100% | 0 |

Manual corners, eval44 development-set: v14 exact 6/44,
per-point 80.1%, occupied 64.7%, corrections 4.91. Pa05 6/44,
80.2%, 64.9%, 4.89. Pa10 and Pa20 6/44, 80.3%, 65.1%, 4.86.
Control manual exact 6/44 at all alphas, per-point 80.1% to
79.9%. Bar auto eval44 development-set: nonzero 2/7, FP 0 for
v14 and all candidates (bar head frozen). Empty accuracy auto
95.9% throughout, development-set.

Synthetic selection, auto_jitter rows, 200 boards: v14 per-point
89.4%, occupied 83.4%, raw exact 51/200, confident-wrong 1.
Candidates per-point 89.4% to 89.4%, raw exact 52/200,
confident-wrong 1 at every alpha and arm. No synthetic regression,
no synthetic gain worth naming.

Guardrails: Pa05 and Pa10 pass everything except pooled per-point
and occupied above v14 (both exactly flat auto). Pa20 is the only
candidate with pooled gains auto (per-point +0.2, occupied +0.4,
development-set) but exact falls 5/44 to 4/44, all on 41aNoSehfZw
(5/14 to 4/14, development-set), so it fails the exact guardrail.
Macro gains at Pa20 are driven by DZvi938AG-k (n=1) and
6KkgZf582ro, development-set, and are not evidence of transfer.
All control snapshots fail exact auto. Promising: none.

## Interpretation

At alpha 0.05 to 0.10 pseudo rows exactly cancel the exact and
per-point erosion that extra synthetic fine-tuning causes in the
control (P exact 5/44 flat versus C 4/44 to 3/44, development-set),
and manual per-point rises slightly. That is a protective signal,
not an improvement over v14, and it is within eval44 noise
(44 frames, 6 sources, one source supplying all exact boards).
Self-distillation from a teacher that declines 100 percent on
real boards has little new information to give beyond DP totals
and jitter consistency, and exact fragility remains the binding
constraint, as in iterations 15 and 16. Do not spend a pristine
cell on Pa20: its only gains are development-set, macro-driven,
and bought with an exact loss. A future pseudo attempt would need
a materially larger source-disjoint pseudo corpus (new unlabeled
broadcast sources outside every eval cell, not more frames from
expanded94), a stronger teacher, or a different student, and
should pre-register the same exclusion and decline rules used
here. No further alphas were tried, to avoid tuning on eval44.

## Files

PROTOCOL-pseudo-iter17.md, pseudo_iter17.py,
pseudo-labels-iter17.jsonl (59 kept, 4 gate-excluded, model-space
counts, no pixels), metrics-pseudo-iter17.json,
run-pseudo-iter17.log, model_pseudo17_candidate{Pa05,Pa10,Pa20,
Ca05,Ca10,Ca20}.npz (all rejected, bar byte-equal asserted).
Nothing pushed, checkpoint, labels, and manifest untouched.
