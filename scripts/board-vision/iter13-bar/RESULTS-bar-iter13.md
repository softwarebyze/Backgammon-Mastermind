# Iteration 13 bar worker: calibration and bar decline threshold (2026-12-12)

## Verdict first

Conditional recommend adopt: bar margin decline threshold
tau 0.55 on top of F2e2a275, with temperature, gamma, alpha, and
the decoded board all unchanged. Synthetic confident-wrong falls
5 to 1 of 1400 on the selection cache and 4 to 0 of 1400 on the
confirmation cache, meeting the coordinator success criteria
(at most 2 selection, at most 1 confirmation) with the
pre-registered buffer target (at most 1 and 0) also met.
Synthetic exact, bar nonzero recall, and bar empty FP are
unchanged by construction, and expanded94 bar FP stays 0 with
nonzero 10/19 auto (development-set).

One disclosure decides the formal status. No setting passed this
worker preregistration as written, because the preregistration
added an accepted-exact floor (at least 2 selection, at least 7
confirmation) as an anti-degenerate guardrail, and every setting
that fixes confident-wrong fails that floor. Tau 0.55 fails only
that floor. The floor was this worker addition, not a
coordinator criterion, and it is arguably miscalibrated: it
demands more accepted-exact synthetic boards than the v10
baseline itself had (1 selection, 1 confirmation), while
mandatory review is retained and real decline is already
100 percent, so accepted synthetic boards currently buy nothing
in the product. This worker does not relax its own
pre-registration after seeing results. Recommendation: the
coordinator waives or amends that floor and adopts tau 0.55, or
keeps the floor and rejects, in which case the synthetic
confident-wrong regression stands at 5 and 4. Temperature
scaling, gamma changes, and alpha variants are rejected either
way; none dominates tau and each costs exact, nonzero recall,
or FP.

Mandatory review retained. Point head frozen. Selection used
only the synthetic selection cache (seed0 1210900), the
synthetic confirmation cache (seed0 1211900, used for selection
this iteration per task, so no longer untouched), and
expanded94 macro/LOSO. Expanded94 is partly development-set;
every expanded94 number below is a development-set number.
Pristine25, unseen, additions, and all196 were never evaluated,
tuned on, or used for selection by this worker. Synthetic
numbers are not real-photo accuracy.

## Mechanism: why only near-total decline fixes this

All 9 confident-wrong boards across both synthetic caches are
bar-only errors with zero point errors: predicted bar empty,
truth bar nonzero, signed bar distribution top class 0 with
q(0) between 0.601 and 0.687, bar margin (top1 minus top2)
between 0.456 and 0.554. F2e2a275 is more confident on empty
bar than v10, so q(0) crosses the 0.6 chosen-confidence decline
line on missed nonzero bars, and those boards get accepted.
Accepted-exact boards have bar margins 0.468 to 0.512
(selection) and 0.453 to 0.514 (confirmation), fully overlapping
the confident-wrong margins. There is no margin or temperature
setting that separates the two groups; fixing confident-wrong
necessarily declines nearly every currently accepted board.
Accepted pool precision under F2e2a275 was 4 of 9 selection and
15 of 19 confirmation, versus v10 accepted 3 and 1 boards with
confident-wrong 2 and 0. Tau 0.55 returns acceptance to
1 board selection (the one remaining confident-wrong) and
0 confirmation, close to v10 acceptance levels and to the
100 percent real decline rate.

## Baseline reproduction

F2e2a275 at tau 0, T_extra 1, gamma 2 reproduced iter12
exactly: selection exact 434/1400, nonzero 539/1244, empty FP
41/1556, confident-wrong 5, decline 99.36 percent,
accepted-exact 4; confirmation exact 453/1400, nonzero
531/1268, FP 53/1532, confident-wrong 4, decline 98.64
percent, accepted-exact 15; expanded94 auto exact 11/94,
nonzero 10/19, FP 0 and manual exact 11/94, nonzero 8/19,
FP 0 (development-set). V10 context reproduced too:
confident-wrong 2 selection and 0 confirmation, decline
99.79 and 99.93 percent, accepted-exact 1 and 1, expanded94
auto FP 1 and nonzero 9/19 (development-set).

## Sweep table

Stage A tau sweep at T_extra 1, gamma 2. Exact, nonzero, and
FP are constant across tau by construction (selection
434/1400, 539/1244, FP 41; confirmation 453/1400, 531/1268,
FP 53; expanded94 auto 11/94, 10/19, FP 0 and manual 11/94,
8/19, FP 0, development-set).

| Tau | Sel CW | Conf CW | Sel decline | Conf decline | Sel acc-exact | Conf acc-exact | Exp94 auto bar-flag (dev) | Exp94 manual bar-flag (dev) |
|---|---|---|---|---|---|---|---|---|
| 0.00 | 5 | 4 | 99.36% | 98.64% | 4 | 15 | 0/94 | 0/94 |
| 0.25 | 5 | 4 | 99.36% | 98.64% | 4 | 15 | 21/94 | 24/94 |
| 0.45 | 5 | 4 | 99.36% | 98.64% | 4 | 15 | 71/94 | 83/94 |
| 0.50 | 1 | 1 | 99.86% | 99.86% | 1 | 1 | 92/94 | 93/94 |
| 0.55 | 1 | 0 | 99.93% | 100% | 0 | 0 | 94/94 | 94/94 |
| 0.60 | 0 | 0 | 100% | 100% | 0 | 0 | 94/94 | 94/94 |

Tau below 0.50 does nothing to confident-wrong because every
accepted board has margin above 0.45. Tau 0.50 is the smallest
grid point meeting the coordinator criteria; tau 0.55 is the
smallest meeting the pre-registered buffer target, so the
pre-registered selection rule (minimal intervention, buffer
first) picks 0.55 once the accepted-exact floor question is
set aside. Tau 0.60 also works on these caches but is a larger
intervention than the buffer rule requires. Synthetic
bar-flag counts at tau 0.55: 1271/1400 selection, 1285/1400
confirmation. The bar flag is near universal at any effective
tau, so it must not be sold as a selective review
prioritization signal; it is purely an acceptance gate.

Stage A temperature sweep at tau 0, gamma 2 (T_extra multiplies
the existing 1.12 temperature on the bar distribution only,
applied before decode and decline):

| T_extra | Sel CW | Conf CW | Sel exact | Conf exact | Sel nonzero | Conf nonzero | Sel FP | Conf FP | Decline sel/conf | Acc-exact sel/conf |
|---|---|---|---|---|---|---|---|---|---|---|
| 1.00 | 5 | 4 | 434 | 453 | 539/1244 | 531/1268 | 41 | 53 | 99.36% / 98.64% | 4 / 15 |
| 1.10 | 1 | 0 | 431 | 453 | 534/1244 | 530/1268 | 43 | 54 | 99.93% / 100% | 0 / 0 |
| 1.20 | 0 | 0 | 430 | 451 | 531/1244 | 522/1268 | 43 | 58 | 100% / 100% | 0 / 0 |
| 1.35 | 0 | 0 | 430 | 450 | 528/1244 | 517/1268 | 46 | 59 | 100% / 100% | 0 / 0 |
| 1.50 | 0 | 0 | 430 | 450 | 528/1244 | 511/1268 | 47 | 62 | 100% / 100% | 0 / 0 |
| 1.75 | 0 | 0 | 430 | 448 | 524/1244 | 501/1268 | 46 | 63 | 100% / 100% | 0 / 0 |
| 2.00 | 0 | 0 | 429 | 447 | 519/1244 | 494/1268 | 50 | 66 | 100% / 100% | 0 / 0 |

Temperature fixes confident-wrong only by flattening q(0)
below the decline line, the same near-total decline as tau,
but it also moves decoded boards: FP rises at every
T_extra above 1, exact and nonzero recall fall, and
expanded94 numbers stay flat (development-set) only because
no expanded94 decode flips. Tau dominates temperature on
every metric. Reject temperature scaling.

Stage B gamma interaction: gamma in {1, 2, 3, 4} at
(tau 0, T_extra 1) and at (tau 0, T_extra 1.2) produced
identical metrics at every gamma (confident-wrong 5 and 4 in
the first setting, 0 and 0 in the second, exact unchanged).
The matched-pair penalty never binds because a both-sides bar
decode is never optimal on these caches. Gamma is inert here;
keep 2.0. Reject gamma changes.

Stage C alpha fallback ran because stages A and B produced no
pass under the preregistration as written. Existing iter12
files, no new training, same grid, criteria still referenced
to F2e2a275. F2e2a20 at tau 0: confident-wrong 5 selection,
3 confirmation, exact 433 and 452, FP 44 and 54 (above
F2e2a275), expanded94 auto nonzero 10/19 FP 0
(development-set); it needs tau 0.50 to reach
confident-wrong 1 and 0 and still carries worse FP.
F2e2a35 at tau 0: confident-wrong 6 and 5, expanded94 auto
nonzero 9/19 (development-set), below the 10/19 floor at
every tau. Alpha alone does not fix confident-wrong and both
variants are worse than F2e2a275 plus tau. Reject alpha
variants; keep alpha 0.275.

Full grid (133 stage A settings, 8 stage B, 266 stage C) is
in metrics-bar-iter13.json with per-setting failures.

## Chosen setting, before and after

Setting: F2e2a275 unchanged, bar_pair_gamma 2.0, temperature
1.12, T_extra 1.0, decline if minimum chosen strip
probability below 0.6 OR bar margin below 0.55. Config in
candidate-config.json.

| Metric | F2e2a275 before | Plus tau 0.55 after |
|---|---|---|
| Synthetic selection confident-wrong | 5/1400 | 1/1400 |
| Synthetic confirmation confident-wrong | 4/1400 | 0/1400 |
| Synthetic selection exact / nonzero / FP | 434/1400, 539/1244, 41 | unchanged |
| Synthetic confirmation exact / nonzero / FP | 453/1400, 531/1268, 53 | unchanged |
| Synthetic decline selection / confirmation | 99.36% / 98.64% | 99.93% / 100% |
| Synthetic accepted-exact selection / confirmation | 4 / 15 | 0 / 0 |
| Expanded94 auto exact / nonzero / FP (dev) | 11/94, 10/19, 0 | unchanged (dev) |
| Expanded94 manual exact / nonzero / FP (dev) | 11/94, 8/19, 0 | unchanged (dev) |
| Expanded94 macro bar strip auto / manual (dev) | 96.7% / 94.4% | unchanged (dev) |
| Expanded94 LOSO nonzero recall range auto (dev) | 46.7% to 58.8% | unchanged (dev) |
| Expanded94 decline auto / manual (dev) | 100% / 100% | 100% / 100% (dev) |
| Expanded94 bar-flag auto / manual (dev) | 0/94, 0/94 by definition at tau 0 | 94/94, 94/94 (dev) |

By construction, decoded boards are identical on every
possible input, so on any real cell the coordinator honest
check can only see decline stay or rise and confident-wrong
stay or fall, with exact, bar nonzero, and bar FP exactly as
F2e2a275 measured in iter12. That is a construction guarantee,
not a measurement by this worker, who did not touch honest
cells. The one remaining synthetic confident-wrong board
(selection, auto_jitter) has bar margin 0.554, just above
tau; a fresh synthetic seed could plausibly produce 1 to 3
such boards per 1400, which is why tau 0.55 over tau 0.50.

## Adopt or reject

Adopt tau 0.55 if the coordinator accepts that synthetic
accepted-exact boards have no current product value under
mandatory review and 100 percent real decline, and waives the
accepted-exact floor in this worker preregistration. Reject
temperature, gamma, and alpha changes unconditionally. If the
floor stands, reject everything and keep F2e2a275 as is,
accepting synthetic confident-wrong 5/1400 and 4/1400 (still
under the 1 percent target-bar ceiling, and 0 on real cells
in the iter12 honest check) as the price of the small
accepted pool. Either way, do not present tau as an accuracy
improvement: it is an acceptance-gate calibration that trades
acceptance for confident-wrong safety, and the bar flag it
produces is near universal on expanded94 (development-set),
so it carries no review-prioritization information.

## Files

- PREREGISTRATION.md: criteria, grids, staged plan, selection
  rule, written before any sweep.
- sweep_bar.py: sweep code, reuses iter12 bar_common read-only.
- metrics-bar-iter13.json: full grid, references, diagnostics.
- candidate-config.json: tau 0.55 config with conditional status.
- sweep.log: run log. Caches read read-only from iter11-bar
  and iter12-bar; nothing outside iter13-bar modified; no
  checkpoint, labels, manifest, or PR edits; no push; no
  downloaded frames committed; mandatory review retained.
