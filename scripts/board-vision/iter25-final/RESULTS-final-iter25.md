# Board vision sim loop, final iteration 25 (2026-12-13)

Final wrap-up before the Dec 13 noon ET deadline. No new training
mechanism was ready, so no training churn and no new pristine labels
were rushed in the final hour. Candidate v14 is unchanged. Nothing
was merged. PR #408 stays draft, stacked on PR #397, mandatory
Board/Photo review retained.

## Verdict

Target bar not met, and not close. Best candidate v14 (point head
G36e1a10, bar head F2e2a275 frozen, bar DP gamma 2.0, bar margin
tau 0.55, decline threshold 0.6), unchanged since iteration 14, not
integrated into the app.

Bar targets: clear separated real boards at least 90% exact, usable
real frames at least 75% exact, per-point at least 98%, mean
corrections at most 1.0, wrong-but-confident at most 1%, held-out
real data. Exact means all 24 points plus both bar counts correct.

## Final verified metrics, with set status

- all221 auto corners: exact 21/221 (9.5%, spent honest-check),
  per-point 76.6% (spent honest-check), mean corrections 5.79
  (spent honest-check), occupied 62.4% (spent honest-check), bar
  nonzero 17/50, FP 6 (spent honest-check), decline 100% (spent
  honest-check), confident-wrong 0 (spent honest-check).
- all221 manual corners: exact 21/221 (spent honest-check),
  per-point 79.0% (spent honest-check), decline 100% (spent
  honest-check), confident-wrong 0 (spent honest-check).
- expanded94 auto corners: exact 11/94 (development-set),
  per-point 78.4% (development-set), occupied 65.7%
  (development-set), decline 100% (development-set),
  confident-wrong 0 (development-set). Development-set numbers were
  used for selection and guardrails, never honest proof.
- Latest pristine first-eval, iter24 new33, frozen v14 once: manual
  exact 5/33, per-point 79.2%, corrections 5.45, occupied 63.3%,
  bar 2/8 FP 9; auto exact 2/33, per-point 74.9%, corrections 6.39,
  occupied 58.1%, bar 2/8 FP 6; decline 100%, confident-wrong 0
  (spent first-eval, clearer-set caveat, honest-check only).
- Pristine series overall: hard sets exact 0, per-point about 59%
  to 71% (spent first-evals); clearer sets per-point about 80% to
  92%, exact 2 to 5 per set (spent first-evals, clearer/easy
  caveats). No pristine set approaches the bar.
- Synthetic is not real accuracy: PR #397 baseline synthetic stress
  exact 28.0% overall, 88.8% clean separated, 4032 frames
  (synthetic, PR-reported, not rerun locally).

The one bar component met is confident-wrong 0 (spent honest-check),
only because decline is 100% (spent honest-check): nothing is ever
auto-accepted, every board goes to mandatory review.

## Data totals

545 labeled frames, 129 labeled sources, 606 quarantined frames.
Labels file 1152 rows including the convention row (545 labeled
plus 606 quarantined), manifest 1344 rows, both local in
hidden_files. Frames stayed local, never committed. Uncertain frames
were quarantined, never guessed into labels. Japan source
F12tRMaLh6w remains sign-ambiguous and excluded.

Spent-set accounting: expanded94 and synthetic sets are
development-set (selection allowed). all196, all221, and every
pristine first-eval set are spent for candidate comparison after
their frozen honest check. Pristine and all221 labels never entered
training, tuning, or selection. The iter11 pristine22 set is
development-set for the parallel reader track, a caveat for any
combined claim. There is no large untouched real set left; a future
candidate needs fresh pristine sources frozen before first eval.

## What was tried

Iterations 2 to 10 built the simulation-trained reader: domain
randomization, geometry fixes, wider strips, dedicated bar head,
matched registration jitter, height-balanced sampling, and bar DP
decode. Iterations 11 and 12 rejected close-pair candidates and
adopted a retrained bar head. Iterations 13 and 14 adopted v13 and
v14, the last adopted steps. Iterations 15 to 24 rejected every
lever under pre-registered guardrails: shadow and close-pair themes
(v15, v16), hard themes (v17), larger from-scratch models
undertrained at CPU budget (v18), ensembles that helped per-point
but regressed exact or failed guardrails (v19, v20), mid-luminance
positive themes at two doses (v21, v22, family dead inside caps),
and occupied-to-empty penalty plus follow-up (v23, v24, all 36
candidates rejected, kill criterion triggered in iter24, penalty
family dead inside the warm-start recipe). Corner detection variants
were all rejected; manual corners by default stands. No safe
auto-acceptance threshold exists; numeric confidence must not be
displayed.

Core failure: occupied accuracy 62.4% auto (spent honest-check),
dominated by occupied points read as empty on mid-luminance and
close color pairs. Bar nonzero recall 17/50, FP 6 (spent
honest-check). Warm-start plateau, larger models undertrained,
candidate not integrated, repo execution blocked in this
environment, Hermes and device timing owed, prefill and review specs
unapplied and uncompiled.

## Next levers

1. A genuinely new mechanism for occupied-to-empty collapse, not
   midlum dose and not the warm-start penalty recipe, both dead.
   Pre-register, select on synthetic plus expanded94
   (development-set) only.
2. Fresh pristine sources frozen before first eval to rebuild an
   untouched proof set.
3. Real compute budget for larger or longer training, or a stronger
   teacher plus larger disjoint unlabeled corpus before pseudo-labels.
4. Ensemble only with a new diversity source and pre-registered
   weights protecting auto exact.
5. Integration when repo execution unblocks: prefill and review
   logic behind mandatory review, lazy float16 weights (398180
   bytes), Hermes and device timing, real-photo checks. File map
   verified at PR #397 head 62f8729 in iteration 24.

## Review-flow test instructions

Review flow only, not read accuracy. Bar not met, candidate not
integrated.

- Open preview-iter16.html (iter16-flags) on a phone browser. It is
  a self-contained harness with honest metrics labeled
  development-set versus honest-check, decline 100% and
  target-not-met warnings, tap-to-correct review, missing-checker
  warning, mandatory confirm and on-roll gate, no numeric confidence.
- Walk the flow: review against the photo, tap flagged points to
  correct, confirm explicitly. No auto-accept path, by design.
- Expect full review every time, about 5 to 6 corrections per board
  (spent honest-check mean 5.79, all221 auto). Confident-wrong 0
  (spent honest-check) because nothing is accepted without review.
- Do not judge read quality, device drag usability, or gate
  thresholds from the prototype. Dice, cube, and match context
  remain separate from the v14 candidate; at PR #397 head they live
  inside PR #397 review.
