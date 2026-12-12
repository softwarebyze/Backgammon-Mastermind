# Iteration 2 real-frame evaluation (2026-12-12)

Downloaded frames are local evaluation data only and are never committed
to this repo. Provenance and labels live in the local goal workspace.

## Labeled real set

- 61 labeled held-out frames across 10 sources (iteration 1: 27 across
  6). Monte Carlo sources re-extracted at 1080p and now labelable.
  New sources include Africa Open (translucent green vs orange), Texas
  (marbled white vs black), and Japan Open additions. 99 quarantined.
- Every label reconciles: points plus bar plus borne off equals 15 per
  color. Split held out by source, never by frame.
- Manual board corners per source (approximate, fixed broadcast
  cameras). Automatic corner detection is a separate metric, not yet
  measured. Tray strips are not read in this evaluation; borne off is
  assessed only through totals, so exact means all 24 points and both
  bar counts correct.

## Iteration 1 sim candidate on real frames

| Set | Exact | Per-point | Mean corrections | Decline (min conf < 0.6) | Confident wrong |
|---|---|---|---|---|---|
| 27 frames, 6 sources | 0.0% (0/27) | 43.2% | 14.30 | 100% | 0 |
| 61 frames, 10 sources | 0.0% (0/61) | 37.7% | 15.85 | 100% | 0 |

Per source (61 set): cKO7bBCb7II per-point 50.0%, wikimedia 52.1%,
rACn3XKLOMM 44.6%, PPu38oxZNaE 37.5%, 41aNoSehfZw 35.3%,
6KkgZf582ro 34.7%, a-NjHUOIo8w 34.2%, b8Ncyz-tht0 31.2%,
d6rmNTK5zH8 31.2%, Ow_-WNcpLKo 25.6%. Exact is 0 everywhere.

Strip alignment in warped overlays is generally good, so this is a
true sim-to-real gap, not a rectification failure. Main differences:
real checker diameter is about 1/8 of field height with long sharp
points, and real themes (navy field white/blue checkers, green field
translucent checkers, saturated red/black, glossy black) are outside
the iteration 1 renderer themes, which assumed light versus dark
checkers on pastel fields. Synthetic exact of 77.7% totals-completed
did not transfer at all. The one good property: uncertainty is honest.
Every real board declines at min confidence 0.6 and there are zero
confident-wrong reads, so mandatory review would catch all of these.

Diagnostics that did not fix it: grayscale or desaturated input
(per-point 42.4% on the 27 set), vertical scale sweeps of the warp
rect (worse), totals-constrained DP decoding (per-point 46.9%, mean
corrections 13.22 on the 27 set, a small gain worth keeping).

## Iteration 2 candidate (v2 CNN) on the same real frames

Renderer v2 adds hue-randomized themes including saturated checker
colors, checker diameter randomization 19..31 px covering the real
ratio, longer sharper points, tilt in hard-example mining, shift
augmentation, and a small CNN instead of the MLP. Synthetic held-out:
overall exact 74.0% and totals-completed 77.8% across main slices,
tilt exact 69.4% (v1 49.4% on same set), color slice 85.6% (v1
7.2%), big-diameter slice 91.1% (v1 0.0%). Synthetic only, see
sim-prototype-v2/RESULTS-v2.md.

Real frames, same 61, same manual corners:

| Model | Exact | Per-point | Mean corrections | Decline | Confident wrong |
|---|---|---|---|---|---|
| v1 MLP | 0.0% (0/61) | 37.7% | 15.85 | 100% | 0 |
| v2 CNN | 0.0% (0/61) | 60.2% | 10.25 | 100% | 0 |

Per source v2 per-point: wikimedia 75.0%, 41aNoSehfZw 70.8%,
cKO7bBCb7II 66.2%, rACn3XKLOMM 65.5%, PPu38oxZNaE 63.3%,
6KkgZf582ro 56.5%, a-NjHUOIo8w 51.7%, d6rmNTK5zH8 45.8%,
b8Ncyz-tht0 41.7%, Ow_-WNcpLKo 41.1%.

Domain broadening moved real per-point accuracy from 37.7% to 60.2%
and cut mean corrections by a third, with uncertainty still honest
(every board declines, zero confident-wrong). Exact-board rate is
still zero and per-point accuracy is far from the 98% target, so the
remaining gap is still renderer realism: checker materials and
rings, height parallax, broadcast overlays and score panels, tray
and rail geometry inside the warp, and corner accuracy. Next
iteration should attack those, plus totals-constrained decoding
(small gain in v1 diagnostics) and leave-one-source-out calibration
once per-point accuracy is in a sane range. Do not tune on the full
real set and then report it as held out.

Target bar is not met. No real-photo accuracy is claimed for any
candidate yet; the numbers above are the measured failure that the
next model has to beat.
