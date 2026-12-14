# Iteration 10 review flags and calibration for v9 (worker 5, 2026-12-12)

Re-derived two-tier review flag thresholds for the adopted v9 reader
(Be1a50) and checked decline/confidence calibration. Mandatory
Board/Photo review is retained throughout: flags order attention,
they never auto-accept a board, and unflagged never means verified.
Nothing outside `iter10-flags/` was touched; no checkpoint or label
edits, no push, no app code.

Headline: the priority threshold did not move (auto 0.49, manual
0.52, same as the v6 pair), but the needs-check threshold rose
(auto 0.74 to 0.79, manual 0.75 to 0.77). V9 chosen probabilities
at the shipped temperature T=1.12 are markedly underconfident
(mean chosen prob 0.60 against 79% strip accuracy on expanded94
auto; LOSO temperature refit 0.82 auto, 0.76 manual), which is why
the old needs-check cut under-flags v9. Decline is still 100% at
min-confidence 0.6 in every subset and corner mode, confident-wrong
is 0, and no acceptance rule is safe to add.

## Method and development-set flags

Same protocol as iteration 7, re-derived for v9: leave-one-source-out
(LOSO) on expanded94 only (94 frames, 14 sources), separately per
corner mode. Priority threshold maximizes strip-level F1 for
catching wrong strips (flag when chosen_prob < t); needs-check
maximizes precision subject to recall of wrong strips at least
0.90. Candidates are unique chosen_prob values; the final threshold
is the median of the 14 LOSO fold thresholds rounded to two
decimals. Frozen thresholds were then applied report-only to
unseen31, additions18, and pristine14; none of those subsets
influenced any threshold, temperature, or model choice here.

Expanded94 is a development set: v9 selection used expanded94
macro/LOSO, auto corner weights were tuned on earlier frames, and
the flag thresholds come from expanded94 by LOSO. Pooled LOSO
held-out metrics remove the held source from threshold selection
only; they do not undo model or corner selection. Unseen31 is the
honest transfer quote. Additions18 was first evaluated in
iteration 8 in aggregate, so it is not pristine. Pristine14 was
first evaluated with frozen v8 in iteration 9; this is its first
flag evaluation. Africa Open (qmzJObOuKb4, 2 of the pristine14
frames) has an unconfirmed sign call, so pristine12 excluding
Africa is reported alongside; the expanded94 derivation never
contained it, and no conclusion below depends on it.

Per-frame chosen_prob and full strip distributions were regenerated
with the iter9-combined corner maps (including its detector fill
for 19 missing auto corners) and v9 inference at T=1.12, totals DP
decode, strips 0 to 25 (24 points plus 2 bar, tray excluded).
Regenerated pred/truth match `iter9-combined/per-frame-v9-*-157.jsonl`
exactly on all 157 frames in both modes, which validates the
extension. Saved as `per-frame-v9-{auto,manual}-157-flags.jsonl`.

## Recommended thresholds

| Corners | Priority LOSO median (range) | Final priority | Needs-check LOSO median (range) | Final needs-check |
|---|---|---|---|---|
| auto | 0.487 (0.483 to 0.494) | 0.49 | 0.788 (0.759 to 0.806) | 0.79 |
| manual | 0.521 (0.489 to 0.521) | 0.52 | 0.773 (0.746 to 0.816) | 0.77 |

Ship the auto pair 0.49 / 0.79 with v9 at T=1.12 (auto corners are
the app path); the manual pair is the diagnostic variant. Fold
thresholds are tight, especially auto priority. Rounding medians to
two decimals is already reflected in every number below.

The old v6 thresholds on v9 (auto 0.49 / 0.74) keep the same
priority pass but under-flag the needs-check band: combined recall
falls to 86.3% on expanded94 auto (residual 0.74/board,
exact-after-flagged-correction 61/94 against 64/94 at 0.79),
88.6% on unseen31 (residual 0.65, exact-after 19/31 against
21/31), and 85.7% on pristine14 (residual 0.64, exact-after 8/14
against 9/14). Unlike the v5-to-v6 transition, the old pair does
not collapse into flagging everything; it just quietly misses more
errors. Thresholds still must be re-derived after any model,
temperature, or corner change.

## Flag metrics at frozen v9 thresholds, auto corners

| Set | Priority flags/board | Priority P / R | All flags/board | Combined P / R | Residual errors/board | Unflagged correct | Exact after perfect flagged-only correction |
|---|---|---|---|---|---|---|---|
| expanded94 (development set) | 8.36 | 41.5% / 63.7% | 19.98 | 24.6% / 90.2% | 0.53 | 91.2% | 64/94 (orig 10/94) |
| unseen31 (report only) | 9.97 | 39.5% / 69.3% | 20.10 | 25.8% / 91.5% | 0.48 | 91.8% | 21/31 (orig 2/31) |
| additions18 (report only) | 9.22 | 54.8% / 71.1% | 19.06 | 35.0% / 93.8% | 0.44 | 93.6% | 13/18 (orig 0/18) |
| pristine14 (report only) | 7.64 | 37.4% / 63.5% | 20.93 | 19.1% / 88.9% | 0.50 | 90.1% | 9/14 (orig 2/14) |
| pristine12 excl. Africa | 6.83 | 35.4% / 59.2% | 20.75 | 17.3% / 87.8% | 0.50 | 90.5% | 8/12 (orig 2/12) |
| all157 (mixed, bookkeeping only) | 8.71 | 42.3% / 65.9% | 19.98 | 25.5% / 90.9% | 0.51 | 91.5% | 107/157 (orig 14/157) |

Pooled LOSO held-out on expanded94 auto (each source scored at
thresholds fitted without it): priority 8.31 flags/board, P 41.0%,
R 62.5%; combined 19.93 flags/board, P 24.6%, R 89.8%; residual
0.55/board; unflagged 90.9% correct; exact-after 65/94. Close to
the final-threshold development numbers, so threshold overfitting
to expanded94 sources looks small; model and corner selection on
expanded94 remain.

Against v6 at its own thresholds on unseen31 auto (iteration 8:
priority 9.94/board P 41.9% R 60.0%; combined 19.10/board
P 31.6% R 87.0%; residual 0.90/board; unflagged 86.9%;
exact-after 17/31), v9 flags catch materially more of the error:
priority recall 69.3% at the same flag count, combined recall
91.5%, residual roughly halved to 0.48/board, unflagged accuracy
91.8% (about 1 in 12 unflagged stacks still wrong, against about
1 in 8 for v6), exact-after 21/31. The cost is about one more
flag per board in the combined queue (20.1 of 26 strips) and lower
combined precision. The needs-check band is low yield: 10.13
flags/board on unseen31 at 12.4% precision, 8.1 checks per
correction, against 2.5 in the priority pass. Keep the iteration 8
flow shape: priority as a queue, needs-check as a highlighted
scan, and copy that never promises a light review. If the banner
number is updated for v9, unseen31 supports "about 1 in 12
unflagged stacks on new boards was still wrong"; re-measure again
at the next model or threshold change rather than softening by
feel.

Bar strips: both bar halves are combined-flagged on every board in
every subset (2.00 flags/board; max bar chosen_prob 0.742 auto
across all157, below the 0.79 cut), at 14.5% precision and 100%
recall on unseen31. The flag still adds nothing beyond "always
confirm the bar", so the standing bar prompt from iteration 8
stands.

Exact-after-correction assumes the user perfectly fixes every
flagged stack and touches nothing else; it is an upper bound on
flag-guided review, not a workflow promise. Priority-only perfect
correction reaches only 11/31 exact on unseen31 auto (residual
after priority 1.74/board), so stopping after the priority pass
is not enough.

## Flag metrics at frozen v9 thresholds, manual corners

Manual corners are the refit/inner-field convention; pristine14
manual trails auto badly (known convention gap), so manual
pristine numbers measure corner quality as much as flags.

| Set | Priority flags/board | Priority P / R | All flags/board | Combined P / R | Residual errors/board | Unflagged correct | Exact after perfect flagged-only correction |
|---|---|---|---|---|---|---|---|
| expanded94 (development set) | 7.77 | 41.6% / 67.7% | 17.65 | 24.4% / 90.0% | 0.48 | 94.3% | 64/94 (orig 11/94) |
| unseen31 (report only) | 10.26 | 40.3% / 74.9% | 18.61 | 27.6% / 93.0% | 0.39 | 94.8% | 24/31 (orig 2/31) |
| additions18 (report only) | 9.83 | 41.8% / 65.5% | 18.89 | 29.7% / 89.4% | 0.67 | 90.6% | 13/18 (orig 1/18) |
| pristine14 (report only) | 9.79 | 56.2% / 71.3% | 18.14 | 36.2% / 85.2% | 1.14 | 85.5% | 6/14 (orig 0/14) |
| pristine12 excl. Africa | 9.75 | 56.4% / 69.5% | 18.75 | 35.6% / 84.2% | 1.25 | 82.8% | 5/12 (orig 0/12) |
| all157 (mixed, bookkeeping only) | 8.68 | 42.8% / 69.3% | 18.03 | 26.7% / 89.9% | 0.54 | 93.2% | 107/157 (orig 14/157) |

Pooled LOSO held-out on expanded94 manual: priority 7.55
flags/board, P 40.8%, R 64.6%; combined 17.83 flags/board,
P 24.2%, R 90.2%; residual 0.47/board; unflagged 94.3%;
exact-after 65/94.

## Decline and confidence calibration for v9

Decline rule unchanged: decline when min strip chosen_prob over
strips 0 to 25 is below 0.6. At shipped T=1.12, decline is 100%
in every subset and both corner modes, confident-wrong is 0
everywhere, and the strict confident-wrong rule (mean at least
0.90 and min at least 0.75, board wrong) is also 0. Max
min-confidence per board: expanded94 0.513 auto / 0.486 manual;
unseen31 0.359 / 0.315; additions18 0.363 / 0.409; pristine14
0.413 / 0.282. Median min-confidence is about 0.20. No board is
anywhere near acceptance, so the decline threshold is not the
binding constraint; reader accuracy is.

Acceptance sweep on min-confidence (accepted boards, of which
exact): auto expanded94 accepts 19 (7 exact) at 0.30, 1 (1 exact)
at 0.40 and 0.50, 0 at 0.60 and above. Auto unseen31 accepts 2
(0 exact) at 0.30 and 0 at 0.40 and above; additions18 accepts 6
(0 exact) at 0.30, 0 above; pristine14 accepts 5 (1 exact) at
0.30, 1 (1 exact) at 0.40, 0 at 0.50 and above. Manual is
similar or weaker. Any threshold low enough to accept a useful
number of boards accepts mostly wrong ones. Keep decline at 0.6
and mandatory review; there is still no safe acceptance rule.

Calibration at T=1.12 is poor in the underconfident direction,
worse than v5/v6 era numbers. Expanded94 auto: mean chosen_prob
0.601 against 79.1% strip accuracy, chosen-prob ECE 0.198, argmax
ECE 0.170, truth NLL 0.927. Reliability bins (mean chosen_prob,
strip accuracy): 0.45 to 0.68 in the 0.4-0.5 bin, 0.55 to 0.84 in
0.5-0.6, 0.75 to 0.92 in 0.7-0.8, 0.85 to 0.93 in 0.8-0.9, and
the top bin flips overconfident at 0.93 to 0.87 (179 strips).
Sum of (1 - p) predicts 10.36 corrections/board against 5.45
actual wrong strips, roughly double. Report subsets are the same
shape: unseen31 auto ECE 0.208, NLL 0.938, sum(1-p) 11.08 against
5.68 wrong; pristine14 auto ECE 0.229, NLL 0.832, 10.44 against
4.50; pristine12 excl. Africa ECE 0.230, NLL 0.808, so the
underconfidence is not an Africa artifact. Never display
chosen_prob as a chance of correctness and never display
sum(1-p) as expected corrections; that iteration 7/8 warning
applies with more force to v9.

LOSO temperature refit on expanded94: median T 0.82 auto (fold
range 0.78 to 0.85), 0.76 manual (0.73 to 0.80); global fits match
the medians. That is a large move from the shipped 1.12, which was
carried from the v5 LOSO refit. Applying the frozen expanded94
temperatures report-only (`check_temperature_transfer.py`,
`metrics-temperature-transfer-iter10.json`): ECE roughly halves
in every subset (auto unseen31 0.208 to 0.113, pristine14 0.229
to 0.117, additions18 0.143 to 0.054; manual unseen31 0.205 to
0.081) and NLL improves everywhere except manual pristine14
(1.165 to 1.200, excl. Africa 1.206 to 1.250), where the manual
corner convention gap dominates. Decline at 0.6 stays at or above
98.9% everywhere; the only newly accepted board is 1 exact
expanded94 board in each mode, 0 accepted-wrong in any subset.
Sum(1-p) moves closer but still overpredicts (auto unseen31 8.18
against 5.68 wrong), so it still must not be shown as expected
corrections.

Recommendation on temperature: do not change T in isolation. A
temperature change rescales every chosen_prob, so flag thresholds
and the decline cut must be re-derived jointly on the new scale
(the rescaling is not a function of chosen_prob alone, so old
thresholds do not map cleanly). The gain from T near 0.8 is
calibration cosmetics (ECE, NLL, any future confidence display);
decode, flag ranking, and review order barely move, and decline
coverage stays near zero either way. Two coherent options:
(1) ship v9 as-is at T=1.12 with thresholds 0.49 / 0.79 auto and
no numeric confidence shown to the user, which is what all
numbers above assume; or (2) adopt T=0.82 auto (0.76 manual
diagnostic) in the same change that re-derives thresholds and
re-checks decline, before any confidence number is ever displayed.
Option 1 is the smaller, safer step for integration; option 2 is
worth doing only if a confidence display is planned. Either way,
do not sharpen T further to manufacture acceptance: at the fitted
temperatures acceptance is still 1 board, and pushing below the
fit would repeat the iteration 6 warning in reverse.

## Caveats

- Expanded94 is development-set for model selection, corner
  tuning, thresholds, and temperature. LOSO removes only the
  named fitted quantity. Quote unseen31 (and pristine14 auto) for
  transfer; all157 mixes development and held-out and is
  bookkeeping only.
- Subsets are small (unseen31 is 8 sources, pristine14 is 4,
  additions18 is 7); per-subset precision/recall move several
  points per source. Pristine14 combined recall 88.9% auto is
  below the 90% design target, and excluding Africa it is 87.8%,
  so the needs-check tier does not guarantee 90% capture on a new
  source mix.
- Manual-corner numbers, especially pristine14 manual, are
  confounded by the inner-field versus auto convention gap; auto
  is the product path and the headline.
- Flags still cover about 20 of 26 strips per board combined.
  The value is attention ordering and earlier error discovery
  inside mandatory review, not a lighter review. Unflagged
  accuracy 91.8% on unseen31 auto still requires a genuine full
  glance at every unflagged stack.
- Exact-after-flagged-correction is a perfect-user upper bound.
- Calibration conclusions are Africa-independent: derivation sets
  exclude qmzJObOuKb4, and pristine12-excl-Africa rows track
  pristine14 closely. The Africa sign still needs confirmation
  before any training use, unrelated to these thresholds.
- Synthetic numbers play no part in this report; all figures are
  real labeled frames, local only.

## Deliverables in this directory

- `eval_flags_iter10.py`: regeneration plus LOSO derivation,
  frozen-threshold metrics, calibration, temperature refit.
- `check_temperature_transfer.py`: frozen-temperature transfer.
- `metrics-flags-iter10.json`, `metrics-temperature-transfer-iter10.json`.
- `per-frame-v9-auto-157-flags.jsonl`,
  `per-frame-v9-manual-157-flags.jsonl`: pred/truth/chosen_prob/
  probs_label per frame, pred/truth asserted equal to
  iter9-combined.
- This file. No em dashes in any deliverable.
