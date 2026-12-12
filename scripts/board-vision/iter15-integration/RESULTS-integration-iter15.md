# Iteration 15 integration and thresholds, post-merge verification (2026-12-12)

Status: base b22a81f is now merged into the loop branch. No threshold
changed this iteration, so the flags preview was not rebuilt. Nothing
was pushed, merged, or integrated into the app. checkpoint.json was
not edited. Mandatory Board/Photo review is retained throughout.
Expanded94 numbers below are development-set numbers and are flagged
as such. Synthetic numbers are not real-photo accuracy. The target
bar is not met: candidate v14 all221 auto exact 21/221, per-point
76.6%, corrections 5.79, decline 100%, confident-wrong 0, no safe
acceptance.

## 1. Post-merge PR #408 verification via ghapi

Verified 2026-12-12 via ghapi (credential custom.github2). Raw
evidence saved in this directory: pr408.json, branch-base.json,
merge-commit.json, pr408-files-1 to 5.json, tree-head.json,
tree-base.json, compare.json, checkruns-head.json.

- PR #408: open, draft true, base ref feat/offline-board-import at
  b22a81f1841e60847ac8b89a82644cb0b43780fb, head ref
  feat/board-vision-sim-loop at
  f44a41346c51b5251d8714ed4308d86b148f55d0. Base branch tip re-read
  separately and also b22a81f, so the base has not moved again.
- Merge commit f44a413 parents: e199de95 (loop head, iteration 14)
  and b22a81f (base). Message: "merge: bring PR 397 base updates
  into board vision sim loop". This is Option A from the iteration
  14 base plan (merge base into loop, loop SHAs preserved, no force
  push). Compare b22a81f...f44a413: ahead 16, behind 0, merge base
  b22a81f. The behind-3 divergence is gone.
- Diff sanity: PR reports 402 changed files, 676076 additions, 0
  deletions. The paginated files API lists exactly 402 files, every
  one status added, every one under scripts/board-vision/, none
  outside it, deletions sum 0. Files API additions sum to 513314
  with 136 zero-addition entries (binary or large files), which
  accounts for the gap to the PR-level additions count; no file is
  modified or deleted either way.
- Tree identity, stronger than the files list: recursive trees,
  neither truncated. Head tree 2345 blobs, base tree 1943 blobs.
  Head-only paths: exactly 402, matching the PR file list.
  Base-only paths: 0. Shared paths with differing blob SHA: 0. So
  the merged tree is exactly base tree plus 402 loop additions, and
  no base file was altered by the merge.
- Base reader-path files present in the loop branch tree, each with
  blob SHA identical to base b22a81f (all 21 base-delta files from
  the iteration 13/14 base notes):
  - rim-grid side-on path: src/lib/board-vision/rim-grid.ts,
    gradients.ts, locate-board.ts, locate-board.test.ts,
    geometry.ts, types.ts, recognize.ts.
  - broadcast strip path: point-model.ts, point-read.ts,
    video-band.ts, video-band.test.ts,
    assets/board-vision/stack-model.json,
    scripts/board-vision/train-stack.py, broadcasts.md.
  - stack-scan path: stack-scan.ts, stack-scan.test.ts.
  - shared: scripts/board-vision/README.md, render-checks.ts,
    stress-results.md, tilt-results.md,
    .maestro/app/photo-import.yaml.
- Checks on head f44a413 at read time: 3 runs only (react-doctor in
  progress, EAS Update Preview in progress, Macroscope skipped).
  Path filtering still means lint, type-check, and jest do not run
  on this branch because every loop file is under
  scripts/board-vision/. mergeable true, mergeable_state unstable,
  consistent with pending checks, not with conflicts. The
  pre-existing Maestro smoke failure on base tip b22a81f (iteration
  14 base notes) is not attributable to this merge.
- Still absent from the merged tree, as expected:
  src/lib/board-vision/review-flags.ts and corner-routing.ts (the
  iteration 13 patch proposal remains unapplied). Iteration 14
  loop directories are present under scripts/board-vision/.

Conclusion: the merge is clean and exactly the proven union from the
iteration 14 dry run, extended by the iteration 14 loop additions
(346 files then, 402 now). No rollback trigger from the iteration
14 plan fires.

## 2. Threshold ownership per reader path

Principle, unchanged: thresholds are per reader path and per score
definition. Nothing transfers by analogy. The base merge does not
change any loop threshold, because no loop score is emitted by any
base path.

| Reader path | Score emitted | Decline | Tau | Priority / needs-check | Bar escalation | Status |
|---|---|---|---|---|---|---|
| Candidate v14, manual corners (handheld default) | chosen_prob per strip at T=1.12, bar margin, bar qnet | 0.6 on min chosen_prob strips 0 to 25 | 0.55 bar margin, acceptance gate only | 0.52 / 0.78 | 0.38 | Candidate-only. Flag cuts LOSO expanded94 development-set, derived on v13, carried to v14, not yet re-derived on v14 (see below) |
| Candidate v14, auto corners | same | 0.6 | 0.55 | 0.49 / 0.79 | 0.35 | Candidate-only, same provenance |
| Base geometric disk reader and screenGrid | disk support, conflicts list; no chosen_prob | none defined | none | none | none | flagsAvailable false; declines into mandatory review by construction |
| Base stack-scan recovery (disks under 30) | recovered disks; no strip probability | none defined | none | none | none | flagsAvailable false |
| Base broadcast strip reader (scanPoints, bundled stack-model) | strip model output, semantics unexposed to loop protocol | none defined | none | none | none | Needs its own derivation if it ever ships behind the flag channel; loop cuts must not be reused on its scores |
| Base rim-grid retry (side-on only) | rim diagnostics, widened spread 0.34, scanPoints retry | none defined | none | none | none | Logged candidate/gate feature behind per-corner confirmation only, rejected as default in iterations 13/14; no accept authority; manual default unchanged |

Notes on ownership:

- Decline 0.6 and tau 0.55 belong to the candidate only, both
  corner modes. Tau must never replace the decline cut (tau alone
  accepts wrong boards, re-confirmed below) and must never be
  displayed or used as a flag ordering signal at 0.55.
- Priority/needs-check and bar escalation cuts belong to the
  candidate only, separately per corner mode. Manual 0.52/0.78 is
  the handheld product pair if the candidate ships; auto 0.49/0.79
  covers upright auto-corner reads.
- Base-internal gates (for example the rim-grid refinement
  confidence gate and completeRead acceptance in locate-board.ts)
  are base behavior, not loop thresholds. They were not derived or
  validated under the loop protocol. CompleteRead acceptance must
  never suppress flags, bar confirmation, or mandatory review when
  the flag channel lands.
- Temperature T=1.12 is candidate-only. Numeric confidence stays
  out of the UI on every path.

## 3. Re-derivation plan and what was actually re-derived

Data rules, binding, unchanged: tuning data is held-out synthetic
stress sets plus expanded94 macro/LOSO only, and expanded94 is a
development set (v14 selection used expanded94 macro/LOSO; flag
thresholds come from expanded94 by LOSO). Never tune on pristine38,
pristine30, pristine25, pristine22, pristine14, pristine13,
unseen31, additions18, tilted4, or any new source. Those are
check-only cells, applied frozen, reported with sizes. One
evaluation per frozen configuration on check-only cells; a failed
check means redesign on development data, not re-cutting on the
check cell.

Pre-registered acceptance criteria for any threshold change, per
path and per corner mode:

1. Derivation protocol identical to iterations 7/10/12/13/14:
   LOSO on expanded94 (development-set, 14 sources). Priority
   maximizes strip-level F1 for wrong strips; needs-check
   maximizes precision subject to wrong-strip recall at least
   0.90; bar escalation maximizes board-level F1 for a wrong bar
   pair; final cut is the median of fold cuts rounded to two
   decimals.
2. Adoption guardrails: expanded94 exact does not regress
   (development-set); pooled LOSO combined recall at or near the
   90% design target with residual errors per board not worse than
   the incumbent cuts; check-only cells (unseen31, pristine25,
   pristine22 at minimum) show no combined-recall or residual
   regression beyond small-cell noise; confident-wrong stays 0 in
   every cell and decline stays 100% unless a coordinator decision
   explicitly waives an accepted-exact floor, as happened for tau
   in iteration 13.
3. Decline/tau changes additionally require: no accepted wrong
   board in expanded94 (development-set) or any check-only cell at
   the proposed pair, in a joint sweep, not tau alone.
4. A new base path gets thresholds only after its score is defined
   and exposed, the shipped code runs on labeled frames (blocked,
   see section 5), and criteria 1 to 3 are met for that path
   separately. Until then flagsAvailable false is the correct
   state, not a placeholder cut.
5. Coordinator sign-off before any constant changes in a patch or
   preview. Threshold, temperature, tau, and decline move jointly
   or not at all.

What could be re-derived from existing per-frame outputs in
iter14-combined, and what was done:

- The iter14-combined per-frame v14 files (auto and manual, 221
  frames each) contain only source_id, frame, pred, truth, and
  bar_margin. They do not contain chosen_prob or bar qnet. So
  priority, needs-check, bar escalation, decline 0.6, and
  temperature cannot be re-derived for v14 from these files. Any
  claim to have re-derived them from iter14-combined alone would be
  fabricated. They remain v13-derived, carried to v14.
- Tau 0.55 could be checked, because bar_margin is present. Bar
  head F2e2a275 is frozen from v13 to v14, and this was verified
  directly: v14 bar_margin equals the iteration 14 integration v13
  flags file bar_margin on all 221 frames in both modes, max
  difference 0.0, same frame keys in the same order. So the tau
  evidence base is literally unchanged by the v14 point head.
- Tau check on v14 outputs (metrics-tau-check-iter15.json):
  expanded94 (development-set, 94 frames, 14 sources): auto margin
  max 0.5346, manual max 0.5416, tau alone accepts 0/94 both modes,
  exact 11/94 both modes. All221 (mixed, bookkeeping only): auto
  tau alone accepts 4/221 and all 4 are wrong; manual accepts
  0/221 (max margin 0.548). Margin AUC for a wrong bar pair:
  expanded94 (development-set) 0.927 auto, 0.932 manual; all221
  0.921 auto, 0.878 manual. Identical conclusions to iteration 14:
  tau 0.55 holds as an acceptance gate only, tau alone is not a
  safe gate in auto mode, and at 0.55 it flags nearly everything,
  so it has no ordering value.
- Diagnostic only, not adopted: a LOSO F1 cut for using bar margin
  as a bar flag on expanded94 (development-set) would be about
  0.14 auto and 0.15 manual. That is a different role for the
  margin than tau, it was not pre-registered, and bar qnet
  escalation already fills the ordering role. It is recorded here
  to show the margin does carry ordering signal at a much lower
  cut, and explicitly not proposed as a threshold change.
- Pristine38 per-frame v14 files in iter14-combined were not used
  for any derivation or check in this iteration. Pristine30 and
  new sources were not touched.

Net threshold outcome: no threshold changed. Decline 0.6, tau 0.55,
manual priority/needs-check 0.52/0.78, auto 0.49/0.79, bar
escalation 0.38 manual and 0.35 auto all stand, candidate-only,
development-set provenance for the flag cuts.

Outstanding derivation debt, stated plainly: the flag cuts and bar
escalation cuts have not been re-derived on the v14 point head.
Doing so requires regenerating chosen_prob and bar qnet with v14
inference, restricted to the exact all221 frame keys before
inference (excluding pristine38 and pristine30 by construction),
asserting pred, truth, and bar_margin against the iter14-combined
per-frame files, then running the LOSO protocol in criterion 1.
That is a defined next step, not done here because the task scoped
re-derivation to existing per-frame outputs.

## 4. Flags preview status

Unchanged. No threshold changed, so preview-iter14.html and
PHONE-TEST-iter14.md in iter14-integration were not rebuilt, per
the update-only-if-thresholds-changed rule. Caveat: the preview
still shows candidate v13 example reads and v13 honest metrics,
because it was built before v14 adoption. Its flag cuts (manual
0.52/0.78, auto 0.49/0.79, bar escalation 0.38/0.35, decline 0.6
plus tau 0.55) are still the current constants, so the review-flow
behavior it demonstrates is current; the example boards and metrics
table are one candidate behind. A rebuild is warranted when the v14
flag re-derivation above runs, or sooner if Zachary is about to
phone-test, in which case the metrics table must be updated to v14
all221 (auto exact 21/221, manual 21/221, decline 100%) with
development-set and check-only labels intact.

## 5. Integration readiness checklist: what still blocks integrating the candidate behind mandatory review

The base merge removed the rebase/merge blocker. It did not remove
any of these:

- [ ] Repo execution blocked. No node_modules, pnpm absent, install
  runs preinstall/postinstall scripts from execution-risk-flagged
  repo content, fresh clones repeatedly flagged in this loop. No
  typecheck, jest, knip, or render-checks has run on loop code.
  Needs explicit coordinator or Zachary approval to install and
  run, or CI triggered on the branch (path filtering currently
  skips the relevant jobs; head checks are 3 runs, none of them
  lint/type-check/jest).
- [ ] No TypeScript port of the candidate. V14 point head G36e1a10
  plus bar head F2e2a275 plus bar DP exists as standalone Python
  under scripts/board-vision/. There is no bundled weights asset,
  no inference module in src/lib/board-vision/, no parity test
  against the Python outputs. Integration means porting and
  proving parity on the all221 per-frame outputs first.
- [ ] Patch proposal stale. iter13-integration/patch-proposal-
  iter13.diff is unapplied and uncompiled; its threshold constants
  are superseded (current: manual 0.52/0.78, auto 0.49/0.79, bar
  escalation 0.38/0.35, decline 0.6 plus tau 0.55 gate only), and
  it predates both the v14 head and the base merge. It must be
  rewritten against the merged tree, not applied.
- [ ] Per-path flagsAvailable story unwritten. BoardCalibration
  now carries broadcast and rimGrid flags. ReaderInfo.flagsAvailable
  needs an explicit value for geometric, screenGrid, stack-scan,
  broadcast strip, rim-grid retry, and candidate reads. Absent
  flags must never render as a clean read on any path.
- [ ] CompleteRead reconciliation. locate-board.ts completeRead
  acceptance can replace a crop on a complete 15/15 read before
  review. It must be reconciled so a complete read never
  suppresses flags, bar confirmation, or mandatory review, and a
  15/15 total is never treated as placement proof.
- [ ] Corner routing not integrated. Manual-corner default for
  landscape, diagonal, and end-on is a product spec from the loop,
  not app code. Diagonal auto corners remain rejected (harm
  controls accepted catastrophic quads in iteration 14); rim-grid
  is side-on candidate/gate feature behind confirmation only.
  Corner placement screen edits, loupe, and VoiceOver adjustable
  handles are not in any patch.
- [ ] Screen edits absent. Photo review and corner placement
  screens need their own change with unit tests, a Maestro
  photo-import flow run, and PR evidence. The Maestro smoke
  failure on base b22a81f is pre-existing and needs its own lane;
  it also means photo-import flow evidence cannot be claimed from
  base CI.
- [ ] V14 flag re-derivation debt (section 3). Shipping flag cuts
  derived on v13 for a v14 reader without the regeneration and
  LOSO check would repeat the category error this loop has avoided
  on base paths, in miniature.
- [ ] Accuracy itself. Exact 21/221 all221 auto, per-point 76.6%,
  corrections 5.79, occupied 62.4%, decline 100%, pristine38 auto
  exact 0/38, pristine30 manual exact 0/30. Flags order attention
  inside mandatory review; they do not make the reader ready to
  test for accuracy, and integration behind mandatory review must
  be framed as review-flow plumbing, not as an accuracy claim.
- [ ] Coordinator-owned updates pending: PR #408 body (base now
  b22a81f merged at f44a413, thresholds candidate-only, mandatory
  review, no em dashes), checkpoint.json (head f44a413, merge
  recorded, next steps), and any loop doc citing 89c8567 as the
  current base or the old synthetic baseline as current base
  behavior. Not done here, per task rules.

## Deliverables in this directory

- RESULTS-integration-iter15.md, this file. No em dashes.
- metrics-tau-check-iter15.json: tau check and diagnostic LOSO
  margin cut, expanded94 flagged development-set in the text above.
- pr408.json, branch-base.json, merge-commit.json,
  pr408-files-1 to 5.json, tree-head.json, tree-base.json,
  compare.json, checkruns-head.json: raw ghapi evidence.
- No preview rebuild, no push, no merge, no checkpoint edit, no
  repo files modified, no frames embedded or committed.
