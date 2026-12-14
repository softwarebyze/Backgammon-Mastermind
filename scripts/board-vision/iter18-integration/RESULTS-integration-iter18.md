# Iteration 18 integration and weights bundle decision (2026-12-12)

Candidate unchanged: v14 G36e1a10 point head plus bar head F2e2a275
frozen plus bar DP gamma 2.0 plus bar margin tau 0.55, decline
min-conf 0.6, temperature 1.12. Metrics carry from iteration 14 by
construction: all221 auto exact 21/221, per-point 76.6%, corrections
5.79, decline 100%, confident-wrong 0. Preview unchanged (v13
examples) because the candidate has not changed. Nothing pushed,
merged, or applied; repo compile still blocked (no node_modules in
fresh clones), so every integration statement here is standalone
Node measurement plus framing to verify in the repo. Mandatory
Board/Photo review retained in every proposal. No em dashes.

## Recommendation

Ship the weights as a lazy-loaded float16 binary asset
(weights-v14-f16.bin, 398,180 bytes including a 64-byte header),
decoded once on first photo-import use into the same Float32Array
PreparedWeights the iter17 TS port already consumes, cached for the
session, behind mandatory Board/Photo review. Fallback if the asset
pipeline cannot take a .bin file without config change the
coordinator does not want: the same bytes base64-encoded in a lazy
JS module (530,908 chars), which stays OTA-updatable at a 33% size
premium. Reject int8 for now. Keep the 2.76 MB JSON as the
export/debug artifact only, not a shipped format.

Why: float16 is 6.9x smaller than the JSON raw and 3.3x smaller
gzip-compressed, decodes in about 2 to 4 ms CPU, and on the 53
iter17 parity boards it changed no decoded count, no flag tier, and
no decline state (chosen-prob shift mean 0.00014, max 0.00166).
Int8 per-channel saves only another 196 KB over float16 but changed
decoded counts on 4 of 53 boards, flag tiers on 21 of 1378 strips,
and one chosen prob by 0.43; that materially breaks the parity
claim and the flag-cut derivation for a small size win. Float32
binary is exact and zero-copy but twice the float16 size for no
measured behavior difference.

One pre-landing check remains for float16 because it is lossy in
principle: rerun candidate inference with float16-rounded weights
on expanded94 (development set) and confirm chosen-prob shifts stay
far below flag-cut granularity there. That needs the local frames
and corner maps, which are not in the iter16/iter17 directories
this track was scoped to, so it is stated as owed, not done. The
53-board synthetic parity result is evidence, not a substitute.

## Measured bundle options

199,058 params total (99,529 per head; w4 alone is 87,808 per head).
Binary files carry a 64-byte header (magic BVW1, version, format
code, param count, sha256 of payload). Int8 variants quantize
matrices only; biases stay float32 (410 values). Gzip-9 is a proxy
for store compression and OTA payload, not a measured store size.
Load timing: Node v24.22.1 on this VM (AMD EPYC, shared and
throttled; wall clock inflated roughly 3x over CPU time in the
inference run, so CPU medians are the comparable column). Disk reads
are page-cache warm. Hermes on device will differ; measure there.

| Option | File bytes | Gzip-9 bytes | Load median CPU / wall (ms) | Retained memory | Agreement vs float32, 53 parity boards |
|---|---|---|---|---|---|
| JSON (iter17 weights-v14.json) | 2,757,779 | 1,053,648 | 27.6 / 85.1 read+parse+prepare | 778 KiB prepared; transient text 2.76 MB plus parsed object about 1,698 KiB heap | exact by definition |
| Float32 binary asset | 796,296 | 697,730 | 0.72 / 0.80 read+zero-copy views | 778 KiB (the buffer is the weights) | exact, chosen-prob diff 0 |
| Float16 binary asset | 398,180 | 322,411 | 1.61 / 1.64 decode only (lookup table); 3.56 / 3.81 decode only (bit trick, no table); plus about 0.7 read | 778 KiB prepared; peak about 1,166 KiB with source buffer | counts 53/53 boards, 1484/1484 strips; flag tiers 0 changes in 1378 strips; flag queue exact 52/53 (one order swap); decline 53/53; chosen-prob shift mean 0.00014, p99 0.00068, max 0.00166 |
| Float16 base64 in JS module | 530,908 chars | 348,504 | 8.04 / 24.8 with naive Math.pow decode; about 2.3 CPU estimated with lookup-table decode (base64 step measured inside the int8 base64 row) | 778 KiB prepared; transient string plus decoded buffer | same as float16 binary |
| Int8 per-output-channel binary | 201,992 | 180,178 | 1.39 / 1.25 read+dequantize | 778 KiB prepared; peak about 975 KiB | counts 49/53 boards, 1472/1484 strips; flag tiers 21/1378 changed; flag queue exact 16/53; decline 53/53; chosen-prob shift mean 0.00563, p99 0.02384, max 0.42557 |
| Int8 per-tensor binary | 200,392 | 147,653 | 1.65 / 5.36 read+dequantize | 778 KiB prepared | counts 50/53 boards, 1475/1484 strips; flag queue exact 12/53; decline 53/53; chosen-prob max shift 0.37450 |
| Int8 per-channel base64 | 269,324 chars | 198,682 | 2.11 / 2.28 read+decode+dequantize | 778 KiB prepared | same as int8 per-channel binary |
| Float32 base64 in JS module | 1,061,728 chars | 770,269 | 1.23 / 1.09 read+decode+views | 778 KiB | exact |

Quantization error vs float32 source (all 199,058 params): float16
max abs err 0.000242, RMS err 1.84e-5, relative RMS 0.0002. Int8
per-channel max abs err 0.00379, RMS 0.000739, relative RMS 0.0084.
Int8 per-tensor max abs err 0.00382, RMS 0.00115, relative RMS
0.0130. The int8 chosen-prob outlier (0.43) despite sub-1% relative
weight RMS is the warning: this network amplifies weight noise on
some strips, so int8 cannot be adopted on size math alone. It would
need flag-cut re-derivation and real-set validation first, and the
prize is only 196 KB.

Naive float16 decode with Math.pow per element measured 7.02 ms CPU
median; do not ship that decoder. The lookup-table decoder (65536
entries, 256 KiB table if retained) and the bit-trick decoder agree
exactly with the reference decode on all weights; the bit trick
needs no table and is the recommended decoder at 3.56 ms CPU once
per session.

## Inference timing (standalone, parity inputs)

analyzeBoard over the 53 iter17 parity boards, 20 rounds, 1060
boards, float32 weights: 20.24 ms CPU per board, 59.27 ms wall per
board on this throttled VM. extractFeatures alone: 1.23 ms CPU per
board, so the CNN forward and decode dominate. This matches the
iter17 estimate of about 19 ms CPU. Interpretation: fine for a
one-shot read inside the review flow even if Hermes on device is
several times slower; not a real-time viewfinder budget. First-use
cost with the recommended format is asset read plus about 3.6 ms
CPU decode plus one 20 ms CPU-class inference; startup cost is zero
if loading is deferred to first photo-import use. Device measurement
is still owed before landing.

Memory estimate, retained: PreparedWeights is 796,232 bytes of
Float32Arrays (778 KiB) regardless of shipped format, measured as
778 KiB external/arrayBuffers delta in isolated Node processes.
Transient peaks: JSON path holds the 2.76 MB text, about 1,698 KiB
parsed-object heap, and the 778 KiB prepared arrays at once (about
5.2 MB before release); float16 binary peak measured about
1,166 KiB external; int8 per-channel about 975 KiB; float32 views
778 KiB total. Per-board inference allocations are small typed
arrays per strip; no board-sized float buffers. Hermes accounting
will differ in detail, not in order of magnitude.

## App bundle impact framing (Expo / React Native, verify in repo)

These are framing statements to confirm against the actual repo
config, which this track could not compile or inspect beyond the
stale local clone noted in iter17. No repo files were touched.

- JSON imported from JS: the 2.76 MB becomes part of the JS bundle
  (Metro JSON module, then Hermes bytecode), counts in every OTA
  update payload that includes the bundle (gzip proxy 1.05 MB), and
  pays parse or bytecode-constant cost. Lazy require or dynamic
  import defers evaluation; assume it does not remove the bytes from
  the bundle or the OTA payload unless the repo uses a split-bundle
  setup. Verify in metro.config and the EAS Update config.
- Binary asset: file ships inside the app binary, outside the JS
  bundle and outside OTA payloads, so OTA updates stay lean and
  startup never touches it. Cost: changing weights then needs a new
  store build (or a deliberate remote-download path with integrity
  checks, not recommended now), and Metro may need .bin added to
  resolver.assetExts, since .bin is not a default Metro asset
  extension. Verify assetExts and assetBundlePatterns in the repo.
  Loading route on device (expo-asset plus fetch arrayBuffer, or
  expo-file-system base64 read) changes transient memory: a base64
  read inflates the transient copy by 4/3 plus decode. Verify which
  route the repo already uses for binary assets.
- Base64 in a lazy JS module: no Metro config change, OTA-updatable
  weights, but 33% larger than the binary and inside the OTA
  payload (gzip proxy 348,504 bytes for float16). Needs a base64
  decoder available in the RN runtime or a small dependency; verify
  what the repo already bundles.
- The TS reader module itself is 28,575 bytes (9,183 gzip), noise
  next to any weights option.
- Install-size context: even the JSON is small next to a typical
  Expo binary, so the real costs of JSON are OTA payload on every
  update and first-use parse, not install size. That is why the
  asset route wins despite needing a store build for weight changes:
  weights change rarely, JS changes often. While the candidate is
  still changing every few iterations and decline is 100%, keeping
  weights out of OTA also prevents silent model swaps via OTA; a
  weights change should be a deliberate, reviewed build.

## Flag cuts for v14: already re-derived, verified here

The checkpoint base_note saying flag re-derivation for v14 is owed
is stale. Iteration 16 re-derived the cuts for v14 (LOSO on
expanded94, development set, 14 sources), and the iter17 TS port
already ships them: manual priority 0.53 / needs-check 0.79, bar
escalation 0.38; auto priority 0.50 / needs-check 0.81, bar
escalation 0.35. This track re-ran the standing protocol from the
saved iter16 per-frame scores (chosen_prob rounded to 4dp in those
files) and reproduced the same final cuts exactly:

| Corners | Priority median (range) | Final | Needs-check median (range) | Final | Bar escalation median (range) | Final |
|---|---|---|---|---|---|---|
| manual | 0.5266 (0.4841 to 0.5328) | 0.53 | 0.7893 (0.7633 to 0.8264) | 0.79 | 0.3789 (0.2675 to 0.4166) | 0.38 |
| auto | 0.4995 (0.4724 to 0.5021) | 0.50 | 0.8059 (0.7573 to 0.8356) | 0.81 | 0.3543 (0.3543 to 0.4337) | 0.35 |

Expanded94 is a development set: v14 selection used expanded94
macro/LOSO and these cuts come from expanded94 by LOSO, so every
expanded94 number is a development-set number. No new derivation is
needed unless the model, warp, sign handling, or shipped weights
precision changes. Note the interaction with the bundle decision:
float16 shifts chosen probs by at most 0.00166 on the parity set,
two orders below cut granularity, so the cuts stand; int8 shifts
would require re-derivation, which is part of why int8 is rejected.
The one missing piece, stated precisely: float16 chosen-prob
verification on expanded94 itself needs the local frames and corner
maps to rerun inference with rounded weights; the iter16/iter17
directories contain only float32 per-frame scores, so that check
cannot be done from saved data alone.

## Patch proposal

Updated in patch-proposal-iter18.md in this directory, because the
measurements change the weights-delivery section of the iter17
proposal. Still unapplied and uncompiled-in-repo. The rest of the
iter17 proposal (adapter contract, types sketch, review flow,
mandatory Board/Photo review, no numeric confidence in UI) is
unchanged.

## Files (all in iter18-integration)

- RESULTS-integration-iter18.md: this file.
- patch-proposal-iter18.md: updated weights-delivery proposal,
  unapplied, uncompiled-in-repo.
- make_variants.py: builds all binary/base64 variants from
  iter17-ts/weights-v14.json, writes variants-report.json with
  sizes, gzip sizes, sha256, and quantization error stats.
- weights-v14-f32.bin, weights-v14-f16.bin, weights-v14-int8pc.bin,
  weights-v14-int8pt.bin, plus .b64.txt for f32/f16/int8pc: local
  measurement artifacts. The f16 bin sha256 is
  db6ae87ed86cb830f3861f292526222d439ecfc5855deb96bd83d29b00cb9605.
- bench.ts / bench-output.txt: load timing, first memory pass,
  per-format agreement, inference timing.
- bench2.ts / bench2-output.txt / mem-output.txt: fast float16
  decoders, chosen-prob shift distribution, isolated-process memory.
- flag_verify.py / flag-verify.json: flag-cut reproduction from
  iter16 saved scores.

## Exact commands used

```sh
mkdir -p ~/workspace/board-vision-sim-loop/iter18-integration
cd ~/workspace/board-vision-sim-loop/iter18-integration
python3 make_variants.py
node --expose-gc bench.ts > bench-output.txt 2>&1
node --expose-gc bench2.ts > bench2-output.txt 2>&1
for m in parsed-json prepared-json f32-views f16-decoded int8pc-dequant; do
  node --expose-gc bench2.ts mem:$m
done | tee mem-output.txt
python3 flag_verify.py
gzip -9 -c ../iter17-ts/board-vision-v14.ts | wc -c
```

## Blockers and owed checks

- Repo compile, typecheck, Metro asset config, and Hermes device
  timing remain blocked/unverified: no node_modules in fresh clones.
  Nothing here is compiled in the repo.
- Float16 expanded94 (development set) chosen-prob check owed
  before landing; needs frames plus corner maps rerun.
- Candidate accuracy unchanged and far from the target bar: decline
  100% on real frames, mandatory review essential. Bundle choice
  does not change read quality; float16 parity is fidelity to v14,
  not correctness.
