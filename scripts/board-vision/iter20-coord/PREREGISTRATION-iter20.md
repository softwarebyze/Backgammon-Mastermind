# Iteration 20 pre-registration (written before any iter20 candidate or honest-check scoring)

Date: 2026-12-12, scheduled run 23:17 ET. Deadline 2026-12-13 12:00 ET.
Candidate entering iter20: v14, point head G36e1a10 plus bar head
F2e2a275 frozen byte-equal plus bar DP gamma 2.0 plus bar margin
tau 0.55, decline threshold 0.6, temperature 1.12. Known cells:
all221 auto exact 21/221, per-point 76.6 percent, corrections 5.79,
occupied 62.4 percent, bar nonzero 17/50 FP 6, decline 100 percent,
confident-wrong 0. Expanded94 is a development set, auto exact
11/94 for v14. All221 was spent for the iter19 E10 honest check
(E10 rejected, auto exact 20/221). No tuning or selection on
all221, any pristine set, or any honest-check set in iter20.
Mandatory human review retained. Synthetic numbers are not
real-photo accuracy. No em dashes.

## Candidate definition space, fixed now

Members: v14 point head G36e1a10 and the iter19 larger model D4
(model_v19_candidateD4.npz, C2 continued 4 epochs, hard themes
capped 16 percent). Bar strips always come from the single frozen
F2e2a275 bar head, byte-equal, never averaged. Temperature 1.12
after combination, then bar DP and tau 0.55 and decline 0.6
exactly as v14 evaluation.

Geometric ensembles (weighted log-probability, renormalized,
point and tray strips only), D4 weight lower than E10 weight 0.40:
- G15: 0.85 v14 plus 0.15 D4
- G25: 0.75 v14 plus 0.25 D4
- G35: 0.65 v14 plus 0.35 D4

Exact-protection gated variants of the same three geometric
ensembles, per point strip: let p be v14 tempered or untempered
chosen-class probability for that strip, defined once in code
before scoring and stated in the results. The ensemble
distribution replaces the v14 distribution for a strip only when
v14 is uncertain on that strip, meaning v14 top class probability
below 0.85 (gate G85) or below 0.70 (gate G70); otherwise the v14
distribution is kept unchanged for that strip. Tray strips follow
the same rule. Bar strips are never gated or averaged.
- G15g85, G25g85, G35g85, G15g70, G25g70, G35g70

Total 9 candidates plus v14 baseline measured on identical
selection sets in the same run. No other weights, gates, members,
or post-hoc variants are adoptable in iter20. Anything else is
diagnostic only and flagged as such.

## Selection, fixed now

Selection ONLY on held-out synthetic with fresh seeds disjoint
from iter19 training and selection seeds, plus expanded94 macro
and leave-one-source-out (LOSO). Expanded94 is a development set
and every expanded94 number is flagged development-set. Synthetic
sets follow the iter19 selection design (general, close-pair,
shadow, Gibraltar-like, London-like, hard17, hard18, id and
auto_jitter variants, comparable sizes) with new seed0s recorded
in the metrics file before results are read. No all221, pristine,
unseen, or honest-check cell is scored during selection.

## Guardrails, fixed now (all versus same-run v14 baseline)

A candidate is eligible only if every guardrail passes:
- Expanded94 auto exact at least 11/94 (development-set).
- Expanded94 manual exact at least 10/94 (development-set).
- Decline 100 percent and confident-wrong 0 on expanded94 auto
  and manual (development-set).
- Synthetic confident-wrong pooled at most same-set v14 baseline
  (stricter than iter19, which allowed baseline plus 2).
- Bar head byte-equal to F2e2a275, verified per array and hash.
- Expanded94 auto macro per-point and macro occupied at least
  baseline minus 0.002 (development-set); expanded94 auto
  occupied at least baseline minus 0.002 and empty at least
  90.6 percent (development-set).
- Synthetic no-major-regression bands (auto_jitter): general
  per-point at least baseline minus 0.003, shadow occupied at
  least baseline minus 0.005, close-pair occupied at least
  baseline minus 0.005, targeted per-point at least baseline
  minus 0.003, hard pooled occupied at least baseline minus
  0.002, general empty at least baseline minus 0.005.
- Synthetic exact bands (auto_jitter): general raw exact at
  least baseline minus 3; close-pair, shadow, hard17, hard18
  each at least baseline minus 2.

## Selection rule, fixed now

Ranking score, same formula as iter17 to iter19: 0.25 times
expanded94 auto macro occupied (development-set) plus 0.15 times
expanded94 auto macro per-point (development-set) plus 0.20 times
synthetic hard pooled auto_jitter occupied plus 0.15 times
synthetic shadow auto_jitter occupied plus 0.10 times synthetic
general auto_jitter per-point plus 0.15 times synthetic
close-pair auto_jitter occupied. Pick at most ONE candidate: the
highest ranked guardrail-passing candidate, only if its score
exceeds same-run v14 by at least 0.0015. If none pass, reject
all, keep v14, and spend no honest cell on any candidate.

## Honest check and adoption rule, fixed now

New pristine sources collected in iter20, labeled and frozen
before any scoring on them, form the honest-check set. Frozen v14
is scored exactly once on that set (manual and auto corners).
If and only if one candidate passed every selection guardrail
above, that ONE candidate is also scored exactly once on the
same new pristine set. All221 is not re-scored for the candidate.
Adopt the candidate only if, on the new pristine set auto cell:
candidate exact at least v14 exact AND per-point strictly
improves AND confident-wrong stays 0 AND decline stays
100 percent. Otherwise keep v14, whatever the development-set
or synthetic gains. Pristine numbers are honest-check only, and
the set is marked spent for candidate comparison afterward.
Target bar is far from met and no result here changes that
unless the LOOP.md bar is actually met on held-out data.
