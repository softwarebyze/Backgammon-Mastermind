# Iteration 8 review flags prototype (worker D, 2026-12-12)

Standalone prototype of two-tier flags inside the mandatory
Board/Photo review, plus the design for wiring it into the PR #397
review screen. No app code was modified, nothing was pushed, no
downloaded frames are embedded anywhere, and the board in the
prototype is synthetic. Mandatory review is retained throughout:
flags order attention, they never auto-accept a board, and an
unflagged point is never presented as verified.

## Deliverables

- `review-flags-prototype.html`: self-contained prototype (no
  external assets, no embedded photos; board drawn with inline SVG
  and JS). Open it in any browser, phone width works.
- `prototype-phone.png`, `prototype-desktop.png`: headless Chromium
  screenshots of the prototype at 430px and 1180px widths.
- `metrics-flags-iter8.json` plus `eval_flags_all124.py`: flag
  metrics recomputed at the fixed iteration 7 thresholds, extended
  to new16, unseen31, and all124.
- This file.

## Measured numbers used

Thresholds on v6 chosen-label probability, auto corners: priority
below 0.49, needs-check below 0.74 (iteration 7 leave-one-source-out
on expanded93, held fixed for every set below; manual-refit pair
0.52 / 0.75 is diagnostic only). Recomputation from
`iter6-combined/per-frame-v6-auto-108.jsonl` plus
`iter7-data/per-frame-pristine-iter7-v6-auto.jsonl` reproduces the
iteration 7 expanded93 and pristine15 rows exactly, which validates
the extension to the new sets.

| Set | Priority flags/board | Priority precision / recall | All flags/board | Combined precision / recall | Residual errors/board | Unflagged correct | Exact after perfect flagged-only correction |
|---|---|---|---|---|---|---|---|
| expanded93 (development set) | 9.37 | 43.1% / 66.0% | 18.97 | 29.2% / 90.7% | 0.57 | 91.9% | 61/93 |
| pristine15 (held out) | 9.40 | 44.7% / 55.8% | 18.20 | 34.4% / 83.2% | 1.27 | 83.8% | 5/15 |
| new16 (first evaluation) | 10.44 | 39.5% / 64.7% | 19.94 | 29.2% / 91.2% | 0.56 | 90.7% | 12/16 |
| unseen31 (pristine15 + new16) | 9.94 | 41.9% / 60.0% | 19.10 | 31.6% / 87.0% | 0.90 | 86.9% | 17/31 |
| all124 (mixed, bookkeeping only) | 9.51 | 42.7% / 64.4% | 19.00 | 29.8% / 89.7% | 0.65 | 90.7% | 78/124 |

How to quote these: unseen31 is the honest expectation for a new
board (priority pass about 10 stacks catching 60% of wrong stacks;
full queue about 19 of 26 strips catching 87%; about 0.9 wrong
stacks per board still hiding in unflagged points, which are 86.9%
correct, roughly 1 in 8 wrong). Expanded93 is development-set and
flatters recall and residual. All124 mixes the two and should not
be quoted as a generalization number. Exact-after-correction
assumes the user perfectly fixes every flagged stack and touches
nothing else, so it is an upper bound on flag-guided review, not a
workflow promise. Bar strips are flagged 1.87 of 2 per board on
unseen31 at 24.1% precision and 93.3% recall: the flag adds little
beyond "always confirm the bar", so the design gives the bar a
standing prompt instead of relying on its tier.

The prototype example board mirrors the averages: 9 priority, 10
needs-check, 7 unflagged of 26 strips, White 13/15 and Black 14/15
so the borne-off warning is live.

## Flag tiers and copy

- Priority check (chosen_prob < 0.49): "the reader was least sure
  here. Compare against the photo." Solid double ring plus filled
  badge marked "!".
- Needs check (0.49 to 0.74): "worth a look against the photo."
  Dashed ring plus badge marked "?".
- No flag (>= 0.74): no badge, no green, no check mark. Legend and
  editor copy say "No flag, still glance" and "comparatively
  confident, but that is not verified."
- Checked by you: filled gold badge with a check mark, only ever
  set by an explicit user action on that stack. This is the only
  check mark on the screen, and it means the human looked, not that
  the model was sure.
- Standing banner above the board: "Check the flagged stacks
  first, then glance at every other stack. Points with no flag are
  not verified. In testing, about 1 in 8 unflagged stacks on new
  boards was still wrong, so the full board still needs your eyes
  before you confirm below." The 1-in-8 figure is unseen31
  unflagged accuracy (86.9%); if the model improves, this copy must
  be re-measured, not softened by feel.
- Never display chosen_prob as a chance of correctness and never
  display sum of (1 - p) as expected corrections; both are
  miscalibrated for v6 (iteration 7 calibration warning). Tier
  names and queue order carry the information.

## Interaction flow (as prototyped)

1. Board tab opens with flags on the reconstructed board, legend,
   progress ("Priority 0 of 9 checked. Flagged queue 0 of 19."),
   and the queue as tappable chips in correction order (priority
   first, least confident first within a tier, matching
   `flags.py` correction_queue).
2. Tapping a point, a bar half, or a queue chip selects that stack
   and opens the editor: tier explanation, count stepper, color
   choice for points, and "Looks right, mark checked", which marks
   the stack checked-by-you and advances to the next unchecked
   flagged stack. Editing a count or color unchecks the final
   confirmation, as the current screen already does on any change.
3. "Next flagged" jumps through the queue without requiring the
   current stack to be marked, for users who scan visually first.
4. Photo tab shows the same rings and badges overlaid on the photo
   inside the crop corners (synthetic stand-in in the prototype,
   captioned as such), so each flag can be compared against the
   actual checkers without flipping back and forth from memory.
5. Bar halves are first-class tappable stacks with their own tiers
   and a standing "always confirm both bar counts" note in the
   editor.
6. Totals and the borne-off warning update live: under 15 a side
   warns that missing checkers count as borne off, naming the off
   counts and suggesting a tall-stack undercount or a clearer
   photo; over 15 blocks import, matching current validity rules.
7. When the queue empties, progress copy switches to "Flagged
   queue done. Now glance at the unflagged stacks before
   confirming. No flag is not a guarantee." It does not check the
   confirmation box, does not enable import by itself, and does
   not celebrate. The existing gates stay: valid totals, explicit
   "I checked every stack and the bar" confirmation with off
   counts, and on-roll selection.
8. Unflagged stacks remain fully tappable and editable at all
   times; marking one checked is allowed and shows the same
   checked-by-you badge.

Burden honesty: the full queue is about 19 of 26 strips, saving
only about 7 checks against checking everything, and the
needs-check band is low yield per check (iteration 7: 6.4 checks
per correction in the band against 2.3 in priority, expanded93
auto). So the flow pushes priority as a queue and needs-check as a
highlighted scan, and the copy never promises a light review. The
value today is attention ordering and earlier error discovery.

## Mapping onto PR #397 components

Read-only inspection of `~/workspace/board-vision-sim-loop/repo`
(the PR #397 tree as cloned for this loop). Nothing was edited.

- Data plumbing gap first: `src/lib/board-vision/types.ts`
  `BoardObservation` carries points, bar, checker detections, and
  optional `conflicts`, but no per-point confidence or tier. The
  detection `support` field is explicitly geometric edge support,
  "not a probability of correctness", and must not be thresholded
  as if it were chosen_prob. Integration needs the reader to emit
  per-strip chosen probabilities (or precomputed tiers plus queue
  rank) and a strip-to-point mapping through the same geometry
  that cut the strips; strip index is not point number plus one
  (iteration 7 flags.py warning). Suggested shape: extend
  `BoardObservation` with optional `reviewFlags` listing
  `{ target: number | 'white-bar' | 'black-bar', tier, queueRank }`,
  keeping `reviewRequired: true` untouched. Optional, so the
  current reader keeps working with no flags shown rather than
  fake ones.
- `src/features/positions/photo-review.tsx` (`PhotoReview`): owns
  Board/Photo segmented tabs, draft, reviewed, player, corrections,
  and selected point state. Flags state (checked set, queue) lives
  here beside `point`; initial selection becomes the first queue
  entry instead of `observation.conflicts?.[0] ?? 1`, with conflicts
  still shown as their own alert and forced into the priority tier.
  The banner, legend, progress, and queue chips render between the
  board and `PhotoCountEditor`. `change()` already resets
  `reviewed` on any edit; keep that. Queue completion must not set
  `reviewed`. The confirm checkbox, totals, missing-checkers
  warning, on-roll row, and disabled logic for
  `photo-use-position` stay as they are; the prototype copy for
  the borne-off warning extends the existing `positions.photo.missing`
  string with explicit off counts.
- `src/features/positions/photo-reconstructed.tsx`
  (`PhotoReconstructed`): wraps `BoardView` with `emphasisPoints`
  for the single selected point and `onBarPress`/`onBearOffPress`
  as no-ops. Needs tier-aware emphasis (two ring styles plus
  badges, not one emphasis set), bar halves tappable through
  `onBarPress` (BoardView already accepts `emphasisBar`), and
  checked-by-you badges. Selected-point emphasis must stay visually
  distinct from both tiers (prototype uses a gold outline).
- `src/features/positions/photo-preview.tsx` (`PhotoPreview`):
  compare mode currently renders the photo with crop `Guides` only
  when editing corners; in review compare it is a plain image.
  Flag overlay belongs in the same SVG layer as `Guides`, mapping
  each flagged point to its rectified strip region through
  `BoardCalibration` corners and `barRatio`, reusing
  `src/lib/board-vision/geometry.ts`. Tapping a flag in Photo tab
  should select the same stack in the editor, so selection state
  stays shared across tabs.
- `src/features/positions/photo-count-editor.tsx`
  (`PhotoCountEditor`): currently previous/next point by number,
  count input, color buttons, and both bar count inputs always
  visible. Add tier explanation for the selected stack, a
  mark-checked-and-advance action, and queue-aware next (next
  flagged) alongside numeric prev/next. Bar inputs stay, and gain
  the standing confirm-the-bar note; when a bar half is selected
  from the board, focus the matching input.
- `src/features/positions/photo-draft.ts`: `PhotoDraft` is a Pick
  of points/bar/conflicts, and `transformPhotoDraft` remaps
  conflicts under mirror/rotate and swaps bar under colors. Flags
  and checked state need the same treatment: mirror/rotate remap
  point targets exactly like conflicts, colors swap bar targets
  and keep point tiers, and any transform should probably clear
  checked-by-you marks, since the user checked a different
  orientation. `photoDraftPosition` gating (reviewed required,
  conflicts block, borne-off derived from totals) is unchanged.
- Copy and i18n: new strings under `positions.photo` in
  `src/translations/en.json` (banner, tier labels, legend, queue
  progress, mark checked, bar note, queue-done glance prompt),
  following the existing `translate` pattern. The honest banner
  number must be regenerated from measured unflagged accuracy
  whenever thresholds or the model change.
- Thresholds: ship the auto pair 0.49 / 0.74 only with the v6
  reader they were derived on, re-derive leave-one-source-out on
  held-out sources after any model, temperature, or corner change
  (v5 thresholds on v6 flag 24 of 26 strips: no triage), and keep
  `flags.py` semantics as the reference implementation to port.
- Repo definition of done, when this is implemented for real:
  unit tests for tier assignment, queue order, transform remapping,
  and gating; a Maestro flow for the review screen; screenshot or
  recording evidence on the PR; `pnpm check-all` green. None of
  that is done here, this iteration is prototype and design only.

## Accessibility and color choices

- Tier is never color alone: priority is solid double ring plus
  filled "!" badge plus solid queue chip border; needs-check is
  dashed ring plus "?" badge plus dashed chip border; checked is a
  check-mark badge plus struck-through chip; unflagged is absence
  of badge plus explicit "still glance" text. A grayscale rendering
  keeps all four states distinguishable by shape, pattern, and
  glyph.
- Palette follows the app (`GAME_PALETTE` dark brown surface, gold
  control) with priority coral `#FF7A59` and needs-check amber
  `#FFC566`, both light against the dark board and distinct from
  the red and cream points; no green anywhere, so nothing reads as
  "correct" by color. Gold is reserved for selection, progress,
  and checked-by-you.
- Every point and bar half is a real button with an accessible
  label naming the stack, its count and color, and its tier in
  words ("Point 24, 2 white, priority check. Activate to
  correct."). Queue chips announce tier and checked state.
  Progress is an aria-live region. Focus outline is a thick gold
  ring. Touch targets are at least 40 to 44px in the prototype;
  board hit areas are full point columns.
- Reduced-motion is respected (no animation is used at all), text
  is never below 11px on the board and 13px elsewhere, and the
  layout holds at 430px phone width without horizontal scroll
  (metrics table scrolls inside its own container on narrow
  screens; in the app that table does not ship, it is prototype
  evidence only).

## Verification

- Prototype rendered in headless Chromium (Playwright cache build)
  at 430x1500 and 1180x1400; screenshots saved beside it and
  visually inspected. First phone render overflowed horizontally
  and bar badges sat mid-board; both fixed and re-rendered clean:
  full board with tray visible, queue chips wrap, editor, totals,
  borne-off warning, confirm row all inside the phone frame.
- DOM dump confirms JS execution: progress text, queue chips, and
  totals (White 13/15, Black 14/15) render from the data model.
  Interaction logic (tap to select, stepper, mark checked advance,
  tabs, gating) is plain DOM code exercised by construction, but
  no automated click-through was run; treat interaction as
  mock-verified, not test-verified.
- No external references in the HTML (single file, inline CSS/JS,
  synthetic SVG board, no images). No em dashes in any deliverable.
- Metrics recomputation asserts wrong-strip lists match
  pred versus truth on every row before counting.

## Blockers and open questions

- The v6 reader is not integrated into PR #397, and
  `BoardObservation` has no confidence channel, so flags cannot
  appear in the app until reader integration lands with per-strip
  probabilities and strip-to-point mapping. Prototype tiers are
  hand-assigned to mirror measured averages.
- Flag quality on unseen boards (unseen31 combined recall 87.0%,
  residual 0.90/board, unflagged 86.9% correct) still requires a
  genuinely full review; flags order attention but do not lighten
  it much until reader accuracy improves and flag counts fall.
- Photo-tab overlay geometry (strip regions on the rectified
  photo, tall stacks, bar halves) is designed but not prototyped
  against a real photo, by rule; it needs the geometry mapping
  from the integrated reader.
- Whether checked-by-you marks should survive mirror/rotate/color
  transforms, and whether needs-check should be a queue at all
  versus highlight-only, are product calls for Zachary; the
  prototype defaults to queue-with-scan copy and clearing marks on
  transform is recommended above.
