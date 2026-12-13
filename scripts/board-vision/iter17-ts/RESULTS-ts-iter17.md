# Iteration 17 TS port results (2026-12-12)

Candidate v14 G36e1a10 point head plus bar head F2e2a275 frozen
plus bar DP gamma 2.0 plus bar margin tau 0.55, decline min-conf
0.6, temperature 1.12, flag cuts manual priority 0.53 /
needs-check 0.79 and auto 0.50 / 0.81 (candidate-only,
development-set derived), bar escalation manual 0.38 / auto 0.35.
Ported to standalone TypeScript with no repo imports and no
external dependencies. Parity against the Python candidate is
exact on predictions and byte-identical on features over 53 boards.
Nothing was pushed, applied, or compiled in the repo. Mandatory
Board/Photo review retained. No em dashes.

## What was ported

board-vision-v14.ts (28.6 KB, zero imports, erasable type syntax
only) exports:

- extractFeatures: canonical v5 strip geometry (point centers
  38+22i and 188+22i, bar 168, tray 326, top y 20..132, bottom
  y 138..250 flipped), dedicated bar crop y 79..191 both halves
  with the negative half flipped, 48x112 crops block-averaged 4x4
  to 12x28 RGB, per-board per-channel standardization (population
  std floored at 8, rescaled to 45 around 128), bar neighbor
  columns 0,1,2,9,10,11 masked to 128. Optional dx/dy and per-strip
  offsets with the same clipping as Python.
- Point head and bar head forward (20/28/28/112 CNN, zoned width
  pooling), raw and temperature-scaled probabilities. Bar head
  reads strips 24 and 25 and their averaged signed distribution
  replaces both, as in Python.
- probsToLabelSpace: sign handling identical to the harness,
  including the inherited strip-25 chosen-prob quirk (below).
- decodeBarDp: totals DP, single signed bar observation
  log q(a-b), matched-pair gamma 2.0, borne off as slack, numpy
  argmax tie-breaking and Python loop order preserved.
- assignFlags: priority and needs-check tiers per corner mode,
  both bar halves always flagged, bar escalation to priority below
  the decoded-net cut, queue rank priority-first then least
  confident first.
- analyzeBoard: counts for 28 strips, internal confidence channel
  per strip (chosen-label probability at T=1.12, tray 1.0 by
  harness slack convention), per-strip flag tiers, decline state
  with reasons (min-conf below 0.6 or bar margin below tau 0.55),
  bar margin, decoded-net bar score, barReviewRequired and
  reviewRequired literal true. Confidence is an ordering signal
  only and must never be displayed.

Weights: export_weights.py reads
iter14-train/model_v14_candidateG36e1a10.npz, asserts sha256
844adc8fbd7deb070057cfb89ba2bd1274d3023075b5b019d65628d2c23884a3
(matching candidate-config-v14.json) and every array shape, and
writes weights-v14.json (2,757,779 bytes, 199,058 params, meta
block with candidate constants). Float32 values print at 9
significant digits; the script asserts exact float32 round-trip
through JSON, and a rerun produced a byte-identical file.
prepareWeights validates shapes and finiteness once at load.

## Parity numbers

Reference: parity_reference.py renders 48 synthetic boards with
the v14 renderer (TRAIN, TEST, REAL_BOARD, and HARD_PAIR themes;
clean, glare, tilt, dim, overlap, hand slices; test, mild, shadow,
materials styles; seeds SeedSequence([1717, i, 101/202])) plus 5
degenerate edge boards (uniform 128, black, white, seeded noise,
gradient). Corner mode and sign alternate so all four combinations
run. Python side is the exact candidate pipeline: inference_v14,
temperature 1.12, harness sign flip, bar_dp CANDIDATE_CONFIG,
tau 0.55, decline 0.6, iter16 flag cuts. Logits come from a numpy
replication stopped before softmax, asserted against
inference_v14.forward (max softmax diff below 1e-6). Checker:
parity-check.ts under Node v24.22.1 type stripping, no build, no
npm install. All 53 boards decline in both implementations, as
expected at the shipped cuts.

| Check | Tolerance | Observed |
|---|---|---|
| Feature bytes exact | 100 percent, max abs 0 | 100 percent, max abs 0 |
| Logit max abs diff (point 28 + bar 2 rows per board) | 2e-5 | 4.6e-6 |
| Tempered label-space prob max abs diff | 5e-6 | 9.2e-7 |
| Chosen prob (confidence channel) max abs diff | 5e-6 | 8.7e-7 |
| Bar margin / qnet / min-conf max abs diff | 5e-6 | 8.7e-7 |
| Per-strip argmax agreement | exact | 1590/1590 |
| Decoded counts agreement | exact | 53/53 boards, 1484/1484 strips |
| Flags, tiers, queue rank agreement | exact | 53/53 boards |
| Decline state and reasons agreement | exact | 53/53 boards |
| Bar escalation agreement | exact | 53/53 boards |

Unit tests: board-vision-v14.test.ts, 8 tests, all pass under
node --test (flag cuts, tiers and escalation, DP totals and pair
gamma suppression of matched bar pairs, sign flip, temperature,
feature mask and validation, blank-board decline and 15/15 totals).

Timing on this VM (1.5 shared CPUs, heavy throttling, so wall
clock is inflated roughly 5x over CPU time): analyzeBoard about
19 ms CPU per board, extractFeatures about 3 ms CPU. Weights JSON
read plus parse 169 ms wall, prepareWeights 219 ms wall, once at
first use. Hermes on device will differ; measure there before
landing. The 2.76 MB weights JSON needs a bundle decision (lazy
load or binary Float32 asset); see patch proposal.

## Two porting traps found and pinned

1. Conv window offset. The inference_v14 docstring says conv
   window centers at feature columns 0,2,4,6,8,10, but
   _im2col2d slices the padded array from column 1, so window cx
   actually covers columns 2cx..2cx+2 and the last window reaches
   the zero pad at column 12. The weights were trained with the
   offset windows. A centered port still argmax-agreed on 1362 of
   1590 strips, which is exactly the kind of near-miss that ships
   silently. The TS port follows the code, comments the
   discrepancy, and parity pins it.
2. Float32 standardization boundary. In float64, the standardized
   value for a repeated feature byte can land exactly on an integer
   that Python float32 rounding puts just below, flipping every
   occurrence of that byte by 1 LSB. Observed on 7 of 53 boards,
   up to 123 bytes on one board, moving logits by up to 0.028 and
   changing one board flag queue. Sequential float32 accumulation
   (Math.fround, row-major per channel) reproduces numpy mean and
   std exactly here and makes feature bytes byte-identical. The
   forward pass itself is float64 over float32 weights, which is
   where the residual 4.6e-6 logit gap comes from.

Inherited quirk, preserved on purpose: both bar strips hold the
same averaged distribution in model space, so after the harness
sign flip, the chosen probability read off strip 25 for a negative
bar count b is q(+b) in model space, not q(-b). Flag cuts, bar
escalation, and the decline rule were all derived against this
exact chosen_prob definition, so the port keeps it and documents
it in code. Fixing it requires re-deriving the cuts jointly.

## Files (all in iter17-ts)

- board-vision-v14.ts: standalone inference module, no imports.
- weights-v14.json: exported candidate weights plus meta.
- export_weights.py: reproducible export with sha256 and shape
  assertions and float32 round-trip check.
- parity_reference.py: renders boards, runs Python candidate,
  writes reference outputs.
- parity-inputs.bin.gz (11.4 MB), parity-feats.bin.gz (1.0 MB),
  parity-reference.json (1.2 MB): parity fixtures. Local only, do
  not commit the input bundle to the repo; a small fixture subset
  is enough there.
- parity-check.ts: TS versus Python comparison, exits nonzero on
  any tolerance or agreement failure.
- board-vision-v14.test.ts: 8 unit tests, node --test.
- patch-proposal-iter17.md: unapplied, uncompiled-in-repo wiring
  proposal behind mandatory Board/Photo review.
- RESULTS-ts-iter17.md: this file.

Run order to reproduce: python3 export_weights.py, then
python3 parity_reference.py (about 32 s wall here), then
node parity-check.ts and node --test board-vision-v14.test.ts.

## Integration steps (summary, details in patch proposal)

1. Recheck PR #397 head on GitHub and rebase-check types,
   BoardObservation consumers, corner convention, and transforms.
   Local clone inspected here was at 89c8567, already known stale.
2. Add strip-reader-v14.ts (verbatim module), weights delivery
   (lazy JSON or binary asset), and an adapter that warps the
   confirmed field quad onto (24,20)-(312,250) of a 360x270 canvas
   with outside-field fill RGB (110,96,74) exactly as the harness,
   because tray strips feed standardization.
3. Adapter maps strips to game points through an explicit
   stripToPoint table from corner-placement code; this track does
   not invent the orientation mapping. Borne-off slack is not
   copied into the observation; explicit confirm stays the path.
4. Review UI consumes only flag tier and queue rank. Decline
   routes into the same mandatory review. No numeric confidence
   anywhere. Bar halves always confirmed.
5. Port tests to the repo runner, add a small parity fixture, run
   pnpm check-all and a Maestro review flow, measure on device.

## Blockers

- Repo execution still blocked: no node_modules in fresh clones
  (flagged since iteration 1), so nothing here is compiled,
  typechecked, or tested inside the app, and the patch proposal is
  labeled accordingly. No tsc is installed in this environment
  either; Node 24 type stripping ran the module and tests, which
  validates runtime behavior but not full typechecking. Erasable
  syntax only was used so a standard compiler or Metro pipeline
  should accept it, but that is unverified.
- Weights bundle size (2.76 MB JSON) and first-read latency on
  device are undecided and unmeasured on Hermes.
- Strip-to-point orientation mapping and sign-cluster estimation
  live in repo corner code that has moved since the local clone;
  both need the rebase check before wiring.
- Candidate accuracy is unchanged by this port: decline 100
  percent on real frames, target bar far from met, mandatory
  review essential. Parity proves the port matches Python, not
  that the read is right.
