# Iteration 17 combined results (2026-12-12)

Candidate remains v14 G36e1a10 point head plus bar head F2e2a275
frozen plus bar DP plus bar margin tau 0.55. No v17 candidate
adopted from training or pseudo-label tracks. Mandatory review
retained, decline 100% on every real cell, confident-wrong 0.
Expanded94 and eval44 numbers are development-set numbers.
Synthetic numbers are not real-photo accuracy. Pristine22 remains
development-set for the parallel reader track. Japan remains
sign-ambiguous and excluded from sign-sensitive training and
selection.

## Training (all 18 rejected, v14 kept)

Pristine32 diagnosis only, read-only, not trained on and not used
for selection: manual occupied 26.2%, empty 91.1%. Occupied
errors are occupied-to-empty 42.0%, sign flips 21.4%, same-sign
wrong height remainder. Positive occupied 38.0% vs negative
13.7%; darker and red checkers vanish or flip. Cyprus sign flips
41/67 with hue-only separation. Auto corners are not
systematically worse than manual on pristine32 but per-frame
variance is large on dark and low-resolution sources.

Sweep pre-registered, selection held-out synthetic plus
expanded94 macro/LOSO only (development-set), honest cells not
spent. Thirteen of 18 pass guardrails; relative confident-wrong
cap fixed and non-binding, candidates 37 to 40 vs same-set v14
baseline 38, cap 40. Binding failure is score: best gain
+0.0011 below the +0.0015 bar. Most passers expanded94 auto
exact 10/94 vs v14 11/94 (development-set); only X36e1a02 keeps
11/94 (development-set) with gain +0.0003. Bar head byte-equal
18/18. Iterations 15 to 17 all trade one exact board
(development-set) for sub-bar gains under warm-start fine-tuning;
next lever likely needs a different reader or data approach.

## Clean pseudo-label redo (all 6 rejected, v14 kept)

Protocol enforced in code: teacher v14 only, bar frozen
byte-equal, decline mechanism in every cell, no hand labels in
training, Japan/Cyprus/wikimedia excluded, source-disjoint split
inside expanded94 sources. Eval44 is a development-set selection
subset, never held out; pristine22, all221, and expanded94
whole were never scored. Pseudo arms protect exact versus
control on eval44 (development-set) but do not beat v14: Pa05
and Pa10 flat pooled, Pa20 exact 5/44 to 4/44 (development-set).
Decline 100%, confident-wrong 0. Future pseudo work needs a
larger source-disjoint unlabeled corpus outside every eval cell
or a stronger teacher/student. No pristine cell spent.

## TypeScript port (standalone, parity verified)

Standalone TypeScript port of v14 inference with bar DP, tau,
decline, flag cuts, and per-strip confidence channel. Parity on
53 synthetic boards, all corner-mode and sign combos: feature
bytes 100% identical, logit max abs diff 4.6e-6, argmax
1590/1590, decoded counts 53/53 boards, flags and decline
53/53. Unit tests 8/8. Two traps pinned: conv column coverage
follows code not docstring, and float32 standardization
emulation is required for byte-identical features. Repo compile
still blocked, no node_modules; patch proposal unapplied and
labeled uncompiled-in-repo, wires behind mandatory Board/Photo
review. Weights JSON is 2.76 MB, bundle-size decision flagged;
parity fixtures and weights stay local in this push. Parity
proves port fidelity, not read correctness.

## Data (merged, honest-check only)

Seven new pristine sources across difficulty, deliberately hard:
dark boards, glossy maroon, cream-on-cream, tilted 640x480, dim
852x480, vertical long axis, plus one medium navy source. Added
22 labeled, 31 quarantined, merged by coordinator with backups.
Totals now 363 labeled, 80 labeled sources, 429 quarantined,
frames local only. No new source sign-ambiguous, positive
lighter verified for all 7, no labels flipped. Frozen v14 first
evaluation on new 22 only: manual exact 0/22, per-point 70.8%,
corrections 7.23, occupied 52.0%; auto exact 0/22, per-point
58.7%, corrections 10.09, occupied 41.9%; decline 100%,
confident-wrong 0. Honest-check only, never training or
selection. Auto corners are the weak link on this hard mix.

## Corners (rectified verifier rejected, manual default)

Rectified-board verification instead of global presence head,
pre-registered exactly-0 harm bar. Fresh held-out harm false
accepts 1/1320, fails exactly-0. Gated sim accept 19/1000,
accepted catastrophic 0, far below accept bar and worse than
iteration 16. Real development-set check-only accept 0/20,
diagonal catastrophic. Warn-only also rejected. Manual default
unchanged, no accept authority. Exactly-0 harm at useful accept
has failed three times; occluded harm is binding. Next: fix
occlusion label tension, native-resolution edge checks with
full-frame context, real diagonal corner data outside pristine,
or manual corners with prefill under mandatory review.

## Same-221 evaluation

Candidate unchanged, so all221 metrics carry from iteration 14
by construction: auto exact 21/221, per-point 76.6%,
corrections 5.79, occupied 62.4%, bar nonzero 17/50 FP 6,
decline 100%, confident-wrong 0. Manual exact 21/221,
per-point 79.0%.

Target bar far from met. Mandatory review essential.
Details: iter17-train, iter17-pseudo, iter17-ts, iter17-data,
iter17-corners under scripts/board-vision/.
