# Iteration 4 results (2026-12-12)

Real held-out set after label audit: 77 labeled frames, 11 sources, 81 quarantined.
Label audit confirmed both suspected column shifts and found 3 more label errors
in a 15-row sample (20 percent sample error rate, all preserving 15/15 totals).
5 labels fixed, 4 quarantined frames promoted, all totals reconcile 15/15.
Full recheck of remaining labeled rows recommended before trusting exact rate.

## Combined best stack, corrected 77 frames, totals DP, decline 0.6
| Config | Exact | Per-point | Mean corrections | Decline | Confident-wrong |
|---|---|---|---|---|---|
| v4 model, manual corners | 0/77 | 64.6% | 9.01 | 100% | 0 |
| v4 model, iter4 auto corners | 2/77 | 71.5% | 7.13 | 100% | 0 |
| v3 model, manual corners (iter3, old labels, 73) | 0/73 | 61.8% | 9.60 | 100% | 0 |

## Pieces
- v4 training: warm start v3, about 23,700 cumulative boards, overlay/corner
  hard mining, legacy mixing recovered legacy_clean synthetic exact 65.0 to
  88.9. Real 73 manual per-point 61.8 to 64.3. Still undertrained.
  Temperature 1.46 applied; refit LOSO for v4 next.
- Auto corners v4: grid-template reranking. Mean corner error 40.6px vs manual
  (iter3 detector 59.1px on same 73), within 20px 26.7%. Downstream beats
  manual corners because manual corners often include tray/rail.
  Weights tuned on these frames: development-set measurement.
- Diagnosis: biggest error class is occupied points predicted empty
  (401/670 errors). Root cause is systematic strip registration error:
  canonical strip centers are asymmetric vs the field warp. Symmetric centers
  with v3 weights: per-point 61.8 to 68.3 diagnostic. Iteration 5 priority:
  fix canonical geometry everywhere, add systematic registration randomization
  (pitch scale, block offsets, tray-inclusive corners, warp anisotropy),
  real-board themes, upweighted bar.

Target bar not met. Exact 2/77, per-point 71.5% vs 98% target, decline 100%.
Mandatory review retained. No synthetic number here is a real-photo claim.
