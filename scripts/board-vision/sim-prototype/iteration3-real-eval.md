# Iteration 3 real-frame evaluation (2026-12-12)

Manual board corners, same 61 held-out labeled frames as iteration 2
for comparability, plus an expanded 73-frame set (12 newly labeled
from quarantine, 11 sources, 85 still quarantined). Frames are local
only and never committed. Exact means all 24 points and both bar
counts correct. Decline means minimum strip confidence below 0.6, so
the board goes to mandatory review.

## Same 61 frames

| Model | Decode | Exact | Per-point | Mean corrections | Decline | Confident-wrong |
|---|---|---|---|---|---|---|
| v2 | raw | 0/61 | 60.2% | 10.25 | 100% | 0 |
| v2 | totals DP | 0/61 | 60.5% | 10.02 | 100% | 0 |
| v3 | raw | 0/61 | 63.0% | 9.46 | 100% | 0 |
| v3 | totals DP | 0/61 | 63.4% | 9.16 | 100% | 0 |

## Expanded 73 frames, totals DP

| Model | Exact | Per-point | Mean corrections | Decline | Confident-wrong |
|---|---|---|---|---|---|
| v2 | 0/73 | 58.5% | 10.58 | 100% | 0 |
| v3 | 0/73 | 61.8% | 9.60 | 100% | 0 |

## What changed

- Renderer v3: checker materials (rings, bevels, translucency,
  speckle, gloss, inner designs), height parallax and stack shading,
  drop shadows, broadcast overlays, rail/tray/bar geometry inside the
  warp, corner jitter, diameter weighted to real scale. 7500 boards
  x2 variants, wider CNN (96,169 params). Details in
  sim-prototype-v3/RESULTS-v3.md. Synthetic v3 slices are much
  harder than v2 sets; v2 weights score 6.8% exact overall on the
  identical v3 synthetic sets versus 26.2% for v3. Synthetic numbers
  are not real-photo accuracy.
- Totals-constrained DP decoding integrated in the eval harness and
  kept: small consistent real gain, confident-wrong stays 0. The
  tray-strip variant (dp28) hurts and is documented do-not-use.
- Calibration (leave-one-source-out only): model is overconfident on
  real frames; LOSO temperature about 1.46, ECE 0.162 to 0.042.
  Keep decline threshold at least 0.6; no threshold accepts a correct
  board yet. Details in iter3-eval/RESULTS-eval.md.
- Corner jitter sensitivity: flat to sigma 5 original px, then
  degrades. Auto corner prototype: mean error 49.2 px, precision
  failure (picks outer tray edges), downstream per-point similar
  because manual corners are approximate and the model is weak.
  Development-set numbers, not held-out.
- Label audit flag: two existing labeled rows are suspected column
  shifts (a-NjHUOIo8w 5100s, cKO7bBCb7II 390s). Not fixed; recheck
  before iteration 4 evaluation.

## Honest status

Target bar not met. Exact-board rate is still zero on real frames
and per-point 63.4% is far from 98%. Direction is positive: v3 plus
totals DP cut mean corrections from 10.25 to 9.16 on the same frames
with honest declines and zero confident-wrong. The v3 domain looks
undertrained (loss still falling, decline 65-97% on synthetic
slices); more boards/epochs and corner/overlay-heavy hard mining are
the iteration 4 levers, plus label recheck and corner work.
