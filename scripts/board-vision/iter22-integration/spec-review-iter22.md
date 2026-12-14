# Review-stage edge-case spec, iteration 22 (implementable, unapplied)

Status: proposal plus standalone prototype only. Nothing here was
applied to, compiled in, or run from the repo. Repo execution remains
blocked, Hermes and device timing remain owed, and no app integration
is claimed. Candidate v14 is unchanged, mandatory Board/Photo review
is retained end to end, decline is 100% and confident-wrong is 0 on
all measured cells, and the target bar remains far from met. This
spec extends spec-prefill-iter21.md past the corner stage into the
review stage edge cases that spec left implicit. No em dashes. No
numeric confidence, margin, or score reaches the UI at any point.

Prototype: review_logic.py in this directory, importing the iter21
prefill_logic.py copied unchanged. test_review_logic.py validates it
standalone: 62 checks pass, 0 fail, including a 4,000-trial random
review sweep. The iter21 suite still passes unchanged: 53 checks,
0 fail. Porting to TypeScript is a mechanical translation once repo
execution unblocks; the invariants below are the contract.

## 1. Decline gate and bar margin tau

Decline rule, iter16 confirmed and not re-tuned: decline when the
minimum strip chosen_prob over strips 0 to 25 is below 0.6, or the
bar margin (top-two gap of the single signed bar observation) is
below tau 0.55. Boundary semantics are strict: exactly 0.6 and
exactly 0.55 do not decline; epsilon below either declines. Tau is
an acceptance gate only. It is never displayed, never a flag, and
never a substitute for the decline cut (iter16: tau alone accepted
4/221 auto boards and all 4 were wrong; as a flag it fires on 100%
of manual and 98.2% of auto boards on all221, so it has no ordering
value). Malformed read inputs (wrong strip count, non-finite or
out-of-range probability or margin) decline: a broken read is never
treated as confident. Decline changes routing not at all: declined
and non-declined reads both land in mandatory review with identical
completion requirements.

Bar halves are always confirmed by the user on every board. Bar
escalation (qnet below 0.38 manual, below 0.35 auto, development-set
derived) only orders the review queue, bar first. Escalation never
gates acceptance, never removes the always-confirm bar prompt, and
a malformed escalation input escalates rather than un-flags.

## 2. Borne-off totals

Each side has exactly 15 checkers across points plus bar plus borne
off. Borne-off is reader slack (iter17) and is not copied into the
observation; review derives it as 15 minus on-board and the confirm
step names both borne-off counts explicitly (iter16 preview shape).
An over-count (negative borne-off) is a totals error: it is never
clamped, the borne-off confirm is blocked while totals are invalid,
and completion stays blocked until the user fixes counts. Negative
bar counts, point counts over 15, and non-integer counts are
likewise invalid. The final Use action stays disabled until totals
are valid, bar halves are confirmed, borne-off counts are confirmed
by name, and the on-roll side is chosen.

## 3. Sign ambiguity (the Japan case)

When the sign mapping (which checker color is which side) cannot be
determined, as in the still sign-ambiguous and excluded Japan
F12tRMaLh6w source, the read must not guess an assignment. Review
blocks completion with a sign blocker until the user explicitly
confirms the color-to-side assignment. Confirming with swap mirrors
every signed point count and exchanges the bar halves; confirming
without swap keeps counts as read. Either way the choice is the
user's, recorded, and never a silent default. A swap voids bar,
borne-off, and on-roll confirmations given against the unswapped
counts. When the sign was determined, the sign-confirm action does
not exist; flipping colors then is a per-stack correction, so a
single tap can never silently invert a determined read.

## 4. Undo and correction flow

Every correction in review (point count or color, bar count) is
undoable and redoable. A new correction clears the redo stack. Undo
with an empty stack is a no-op, not an error. Any correction, undo,
redo, or sign swap after the borne-off confirm or on-roll choice
resets both, and any bar-affecting change also resets the bar
confirmation, so a stale confirmation never covers changed counts.
Out-of-range corrections (point index, count over 15, negative bar,
unknown side) are rejected without mutating state. After the final
confirmation the counts are locked: no correction, undo, redo, or
second completion.

## 5. Catastrophic gate boundary finding

Boundary tests against the iter21 gate found a float artifact worth
fixing in the port: exact-boundary constructions tip catastrophic
in floating point (a square of area exactly 0.08 computes as
0.07999999999999992; an edge ratio of exactly 6.0 computed via
hypot lands above 6). The tip is in the safe direction (decline to
manual default, never a bad prefill), so this is not a safety bug,
but the TypeScript port should add a 1e-9 epsilon to gate
comparisons so boundary semantics match the spec text (strictly
below and strictly above) instead of depending on rounding. The
iter22 tests use just-inside values (area 0.0801 and 0.9799, ratio
5.99) for the warn side and just-outside values for the manual
side, plus angle checks at 24.5 degrees (manual) and 25.5 degrees
(warn). Corners exactly on the image edge are allowed; epsilon
outside declines.

## 6. What this does not do

- Does not change the model, candidate v14, flag cuts, decline cut,
  or tau. All thresholds above are the iter16 confirmed values or
  development-set derived cuts, quoted, not re-derived.
- Does not claim any accuracy change. These are logic invariants on
  synthetic cases; they say nothing about read quality, drag
  usability, or Hermes timing, all still owed.
- Does not add telemetry and exposes no numeric confidence to the UI:
  blockers are plain reason codes only.

## 7. Landing checklist additions (all owed, none done here)

1. Port review_logic.py and its 62 checks with prefill_logic.py and
   its 53 checks to TypeScript; add the 1e-9 gate epsilon; repo
   compile and typecheck (blocked here).
2. On-device check of the sign-ambiguous prompt copy with a
   Japan-kind photo, and of undo/redo affordances in review.
3. Hermes timing and Metro float16 asset config, owed since iter18.
