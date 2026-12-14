# Iteration 24 combined results (2026-12-13)

Candidate remains v14 G36e1a10 plus bar F2e2a275 frozen byte-equal plus bar DP plus tau 0.55. Mandatory Board/Photo review retained, decline 100% on real cells, confident-wrong 0. Target bar not met: all221 auto exact 21/221, per-point 76.6%, corrections 5.79, occupied 62.4%, bar nonzero 17/50 FP 6 (spent honest-check). Expanded94 is development-set; synthetic is not real accuracy.

## Training: penalty follow-up, all 24 rejected, kill criterion triggered
Own pre-registration before training. Near miss was iter23 P1e1a10 (beta 1.0, epoch 1, alpha 0.10). Arms, one change at a time: L2 beta 0.25, L5 beta 0.5, E1 beta 1.0 plus gamma 0.5 empty-protecting term; alpha 0.05/0.075/0.10/0.125, epochs 1/2, 24 candidates. Selection fresh-seed synthetic plus expanded94 macro/LOSO development-set only; no honest cell scored.
Guardrail pass 0/24. Expanded94 auto exact floor 11/94 (development-set) failed 24/24 (19 at 10/94, 5 at 9/94, development-set). Synthetic confident-wrong cap failed 24/24 (63 to 65 vs v14 61, synthetic). Mechanism passed 24/24: synthetic occupied-to-empty 3.220 to 3.290% vs v14 3.322% (synthetic), but synthetic empty fell in all 24 and gamma did not protect empty or confident-wrong. Best score L5e2a100 gain +0.002105, exact 10/94 (development-set), rejected. Bar head byte-equal 24/24. Registered kill criterion met: penalty family dead inside this warm-start recipe, do not retry without a different mechanism. Caveat: no beta-0 control arm, so penalty cost vs warm-start retrain cost cannot be separated.

## Data: 9 new pristine sources, frozen v14 first eval
33 labeled, 22 quarantined, frames local only, sign positive lighter verified all 9, smallest median gap 44.37. Totals after merge: 545 labeled, 129 sources, 606 quarantined.
Frozen v14 first eval, spent first-eval, clearer-set caveat: manual exact 5/33, per-point 79.2%, corrections 5.45, occupied 63.3%, bar nonzero 2/8 FP 9; auto exact 2/33, per-point 74.9%, corrections 6.39, occupied 58.1%, bar nonzero 2/8 FP 6; decline 100%, confident-wrong 0 both modes. Honest-check only, no candidate scored on it.

## Integration: file map re-verified at PR #397 head 62f8729
Drift from stale local tree 89c8567 is 11 commits, 40 files. Corrections: dice/cube/match are edited inside PR #397 photo review at head (separate from v14 candidate only); BoardCalibration flags screenGrid/broadcast/hingeGrid/rimGrid must be preserved; drawing-mode onFinish auto-read must become prefill-only; 17 locales; useReview corrections boolean name collision. Prototype suites re-run byte-identical: prefill 53 pass, review 62 pass, corrections 36 pass (prototype, not app tests). Unapplied/uncompiled, repo execution blocked, Hermes timing owed. Noon final-report draft prepared with iter24 placeholders.

PR #397 head 62f8729 unchanged, PR #408 head e7584e0 before this push, ancestry ahead 35 behind 0, no base merge, parallel track isolated, draft only, do not merge.
