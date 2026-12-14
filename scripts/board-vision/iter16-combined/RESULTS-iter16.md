# Iteration 16 combined results (2026-12-12)

Candidate remains v14 G36e1a10 point head plus bar head F2e2a275
frozen plus bar DP plus bar margin tau 0.55. No v16 candidate
adopted. Mandatory review retained, decline 100% on every real
cell, confident-wrong 0. Expanded94 numbers are development-set
numbers. Synthetic numbers are not real-photo accuracy. Flag cuts
updated to the v14 LOSO pair (candidate-only, see Flags).

## Coordination: parallel pseudo-label track isolated

Six parallel commits landed during iteration 15 (6de3f12,
68cb8e0, 40760fe, aef73df, dc3dc9e, a294a42), all ancestors of
head 0a75ebf, additions only, no candidate or label files
touched. The pseudo-label distillation student is a separate
whole-board CNN track: teacher v10 plus iter10 bar DP, synthetic
plus pseudo-labeled frames from the 5 pristine22 sources, no
hand labels in training, no decline mechanism. Its headline
78.2% per-point is pristine22 manual corners, exact 0/22,
below teacher and below v14 on that subset, with non-comparable
occupancy and corrections definitions. Pristine22 is
development-set for that track (pseudo frames from its sources,
repeated selection on its scores), so any future pseudo-trained
candidate must not be scored on pristine22 or all221 as held
out. V14 metrics and pristine32 honesty are unaffected.
Verdict: isolate the reader track, adopt manifest protocol and
renderer ideas only with source exclusion enforced in code.
Details: iter16-coord. Two more parallel reader commits landed
during iteration 16 (a860f83 ensemble-distilled reader,
bbacd50 red-positive ceiling note, v14 rejected on that track),
reader and synth files only, no overlap with iteration 16
files; this push parents on bbacd50 after ancestry check.

## Training (all 18 candidates rejected, v14 kept)

Milder shadow themes without cast-shadow style plus auto-corner
strip distribution matching arms and a control arm, alphas
0.02 to 0.10, pre-registered. Selection held-out synthetic plus
expanded94 macro/LOSO only (development-set); honest cells not
spent. Best score gain +0.0012 below the +0.0015 bar; best
candidate expanded94 auto exact 9/94 vs v14 11/94
(development-set). Exact 11/94 kept by 7/18 (development-set),
control arm protected exact better than auto-strip matching.
Mild shadow fixed the iteration 15 auto occupied regression
(65.5 to 65.7 vs 65.7 baseline, development-set) but not exact
fragility. Synthetic confident-wrong cap 22 was below the v14
same-set baseline 28; verdict does not hinge on it. Bar head
byte-equal 18/18. Next: relative confident-wrong cap, exact
fragility is the binding constraint.

## Corners (quad detector rejected again, manual default)

Harder partial-board harm negatives plus diagonal/portrait
realism, presence head, gate frozen on dev. Fresh held-out harm
n=1320: false accepts 1/1320, fails exactly-0 bar. Held-out sim
target gated accept 111/1000, accepted catastrophic 0, accept
rate far below bar. Real development-set check-only accept
1/20, ungated 239.3 eq px, diagonal 7/7 catastrophic. Tradeoff
worse than iteration 15. Manual default unchanged, no accept
authority. Next: rectified-board verification stage instead of
global presence head, real diagonal corner-labeled data outside
pristine sets.

## Data (merged, honest-check only)

Cyprus sign verified, keep positive black, luminance-ambiguous
but hue separation reliable. Japan still sign-ambiguous, do not
flip, exclude from sign-flip logic and sign-sensitive
training/selection. Five new pristine sources, 20 labeled, 12
quarantined, merged by coordinator with backups. Totals now
341 labeled, 73 labeled sources, 398 quarantined, frames local
only. Frozen v14 first evaluation on new 20 only: manual exact
4/20, per-point 91.5%, corrections 2.20, occupied 84.7%; auto
exact 2/20, per-point 88.1%, corrections 2.95, occupied 83.1%;
decline 100%, confident-wrong 0. Caveat: this set is all
high-contrast, much easier than pristine32; source difficulty,
not a model change. New sources honest-check only.

## Flags and preview (v14 cuts adopted, candidate-only)

V14 flag re-derivation, LOSO expanded94 (development-set),
all221-key-restricted score regeneration asserted exact against
iteration 14 outputs. Adopted cuts: manual priority 0.53,
needs-check 0.79; auto priority 0.50, needs-check 0.81 (was
0.52/0.78 and 0.49/0.79). Expanded94 combined recall 90.2%
manual, 90.5% auto (development-set); check-only unseen31
recall 94.0% manual, 91.8% auto; residual never worse in any
cell. Tau 0.55 and decline 0.6 unchanged, no safe acceptance.
Preview rebuilt with v14 examples, honest metrics labeled,
mandatory review, no numeric confidence:
iter16-flags/preview-iter16.html.

## Same-221 evaluation

Candidate unchanged, so all221 metrics carry from iteration 14
by construction: auto exact 21/221, per-point 76.6%,
corrections 5.79, occupied 62.4%, bar nonzero 17/50 FP 6,
decline 100%, confident-wrong 0. Manual exact 21/221,
per-point 79.0%.

Target bar far from met. Mandatory review essential.
Details: iter16-coord, iter16-train, iter16-corners,
iter16-data, iter16-flags under scripts/board-vision/.
