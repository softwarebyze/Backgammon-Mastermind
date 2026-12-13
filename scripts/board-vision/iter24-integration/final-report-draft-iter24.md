# Board vision loop, final report draft (iteration 24, for Dec 13 noon ET)

Draft only. Not sent anywhere. Coordinator fills the bracketed
placeholders from iteration 24 train and data results, then sends.
No em dashes. Mandatory Board/Photo review stands throughout.

---

Zachary, final report on the board vision loop. The honest verdict
first: the target bar is not met, and it is not close. I worked the
loop through iteration 24 [ITER24 TRAIN RESULT: one line, candidate
adopted or rejected, guardrail outcome] and [ITER24 DATA RESULT:
new pristine sources, labeled and quarantined counts, frozen v14
first-eval exact and per-point with spent first-eval flag]. The best
candidate is still v14, unchanged since iteration 14, and it is not
integrated into the app. Nothing was merged. PR #408 is still a
draft stacked on PR #397 [PR408 HEAD AFTER ITER24 PUSH], PR #397
head 62f8729.

## The bar versus the best verified numbers

The bar was: clear separated real boards at least 90% exact, usable
real frames at least 75% exact, per-point at least 98%, mean
corrections at most 1.0, wrong-but-confident at most 1%, all on
held-out real data. Exact means all 24 points plus both bar counts
correct.

Best candidate v14 on all221, the largest honest-check set (spent
for candidate comparison, so read it as the adoption evidence, not
untouched proof):

- Auto corners: exact 21/221 (9.5%, spent honest-check), per-point
  76.6% (spent honest-check), mean corrections 5.79 (spent
  honest-check), occupied accuracy 62.4% (spent honest-check), bar
  nonzero 17/50 with 6 false positives (spent honest-check).
- Manual corners: exact 21/221 (spent honest-check), per-point
  79.0% (spent honest-check).
- Decline 100% and confident-wrong 0 (spent honest-check). That is
  the one bar component met, and only because the reader never
  auto-accepts anything. Every board goes to mandatory review.

On expanded94, the development set used for selection (never an
honest number): auto exact 11/94, per-point 78.4% (development-set).
Fresh pristine sets, each frozen then evaluated once and now spent
for comparison, tell the same story: hard sets at exact 0 with
per-point roughly 59% to 71% (spent first-evals), clearer sets at
per-point roughly 80% to 92% but exact still only 2 to 5 per set
(spent first-evals, clearer-set caveats). The latest, pristine36 in
iteration 23: manual exact 2/36, per-point 64.9%; auto exact 2/36,
per-point 70.5% (spent first-eval, clearer-set caveat).
[ITER24 PRISTINE FIRST-EVAL LINE, same flagging, or delete if none.]

Synthetic numbers are not real accuracy and I am not quoting them
as such. For reference only, the PR #397 baseline synthetic stress
was exact 28.0% overall and 88.8% clean separated (synthetic,
PR-reported, not rerun locally).

Data totals: [512 plus ITER24 labeled frames], [120 plus ITER24
labeled sources], [584 plus ITER24 quarantined frames]. Frames stayed
local, never committed. Uncertain frames were quarantined, never
guessed into labels.

## What was tried

Twenty-four iterations. The short version: simulation training with
domain randomization built v2 through v10 (synthetic gains, real
exact stayed near zero to low teens); a dedicated bar head, bar
dynamic programming decode, and a bar margin gate fixed bar false
positives without moving exact; v13 and v14 (board-level losses,
shadow and low-contrast themes) were the last adopted steps, moving
per-point from 76.4% to 76.6% on all221 auto (spent honest-check)
with exact flat at 21/221. After v14, every lever was rejected under
pre-registered guardrails: stronger shadow and close-pair themes
(v15, v16), hard themes from error diagnosis (v17), larger
from-scratch models that were undertrained at the CPU budget (v18),
ensembles that helped per-point but regressed exact or failed
guardrails (v19 to v20, E10 per-point 77.8% versus 76.6% but exact
20/221 versus 21/221, spent honest-check, not adopted), mid-luminance
positive themes at two doses (v21, v22, family declared dead inside
the caps), and an occupied-to-empty penalty (v23, mechanism moved,
exact and empty accuracy paid). [ITER24 TRAIN: what was tried, how
many candidates, why rejected, honest cells spent or not.]
Corner detection variants were all rejected on held-out or
harm-control evidence; manual corners by default stands. No safe
auto-acceptance threshold exists at any cut; numeric confidence must
not be displayed.

The core failure is occupied accuracy: 62.4% auto (spent
honest-check), dominated by occupied points read as empty on
mid-luminance and close color pairs. That is a reader problem, not a
review-flow problem.

## Integration state

The candidate is not in the app. What exists is preparation,
verified this iteration against PR #397 head 62f8729: an
implementation plan mapping prefill, review, and corrections logic
to exact repo files and functions, with drift corrections (the head
moved 11 commits and 40 files past the stale local tree; dice, cube,
and match editing now live inside review; calibration carries reader
flags the port must preserve; a second auto-read path in drawing
mode must become prefill-only). Standalone prototypes pass their
check suites: prefill 53, review 62, corrections 36 (prototype,
synthetic; not app tests). Float16 lazy weights binary is 398,180
bytes and recommended; int8 was rejected on parity. Blockers:
repo execution is blocked in this environment (no node_modules), so
no compile, typecheck, or jest run; Hermes and device timing are
owed since iteration 18; Metro asset config for the binary is
unverified. Confirmation always, no auto-accept, decline 100% are
baked into every spec and prototype.

## If you want to try something today: review flow only

This tests the review experience, not read accuracy. The bar is not
met and the reader is not integrated.

- Open preview-iter16.html (in iter16-flags) on your phone browser.
  It is a self-contained harness with honest metrics labeled
  development-set versus honest-check, decline 100% and
  target-not-met warnings, tap-to-correct review with priority and
  needs-check flags, missing-checker warning, mandatory confirm and
  on-roll gate, and no numeric confidence.
- Walk the flow: review the board against the photo, tap flagged
  points to correct them, confirm explicitly. There is no
  auto-accept path, by design.
- Expect full review every time, roughly 5 to 6 corrections per
  board (spent honest-check mean 5.79 on all221 auto).
  Confident-wrong is 0 precisely because nothing is accepted
  without your review.
- Do not judge read quality, drag usability on device, or gate
  thresholds from the prototype. Those need the integrated build
  and real photos.

## Next levers, if we keep going

1. Occupied-to-empty penalty follow-up only under a new
   pre-registration, one change at a time, selection on synthetic
   plus expanded94 (development-set) only. Do not retry the
   mid-luminance dose family; it is dead inside the caps.
2. Fresh pristine sources, frozen before first eval, to rebuild an
   untouched proof set. There is currently no large untouched real
   set left; every honest set is spent for comparison.
3. A real compute budget for larger or longer training, or a
   stronger teacher with a larger disjoint unlabeled corpus before
   retrying pseudo-labels.
4. Integration when repo execution unblocks: port prefill and
   review logic behind mandatory review, lazy float16 weights, then
   Hermes and device timing with real photos.
5. Ensemble only with a genuinely new diversity source and
   pre-registered weights protecting auto exact.

[COORDINATOR: confirm loop cron disabled after this report, per
LOOP.md stop rules. Delete this line before sending.]

That is the honest state: a safe review-first design and a
reader that is nowhere near the accuracy bar yet. The work is in
draft PR #408, unmerged, ready for your call on whether to keep
pushing on the reader, land the review flow with the current PR #397
reader, or stop here.
