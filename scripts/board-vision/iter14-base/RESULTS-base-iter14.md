# Iteration 14 base worker: rebase plan onto b22a81f (planning only)

No em dashes. Nothing pushed, nothing merged, no rebase performed,
checkpoint.json, labels, manifest and PR body untouched. Repo state
read only via ghapi (credential custom.github2). Mandatory Board/Photo
review retained in every recommendation. Synthetic numbers are not
real accuracy. Development-set numbers are flagged where they occur.

## Verified state via ghapi (2026-12-12, this iteration)

- Base branch feat/offline-board-import tip:
  b22a81f1841e60847ac8b89a82644cb0b43780fb. PR #397 open draft, head
  b22a81f, base main ced8b02. Not protected.
- Loop branch feat/board-vision-sim-loop head:
  43c6c0012857ae5a96bc74a432ab1a203bbcc9a6. PR #408 open draft, head
  43c6c00, base ref feat/offline-board-import, 14 commits, 346 changed
  files, +545941 -0. Not protected. GitHub reports mergeable true,
  mergeable_state unstable (checks, see below).
- Compare b22a81f...43c6c00: diverged, ahead 14, behind 3, merge base
  89c8567c119a4e8e6ad5aea732f361943828e3b1. Exactly as framed.
- Checks on base tip b22a81f: 14 runs, 12 success including Lint TS,
  Type Check, Tests (jest), knip, Expo Doctor; 1 failure, "Run
  backgammon smoke (emulator)"; 1 skipped. That Maestro failure is
  pre-existing on the base tip and must not be attributed to any
  future rebase.
- Checks on loop head 43c6c00: only 3 runs (react-doctor success,
  EAS Update Preview in progress at read time, Macroscope skipped).
  Path filtering means most CI does not run on the loop branch as-is,
  because every loop file is under scripts/board-vision/. A clean
  rebase therefore does not by itself produce lint, type-check or
  jest evidence; see verification checklist.

## Exact base delta: 89c8567 to b22a81f

Three commits, 21 files, linear history (each parent is the previous).

1. 7affea8e0984 "fix: recover flat touching checkers and benchmark 18
   tournament videos" (+282 -31, 6 files)
   - added src/lib/board-vision/stack-scan.ts (+106),
     stack-scan.test.ts (+49)
   - modified src/lib/board-vision/recognize.ts (+7 -2): scanStacks
     second pass inside supportedDisks when disks under 30; Candidate
     type moved to stack-scan.ts
   - modified scripts/board-vision/stress-results.md (+29 -29),
     .maestro/app/photo-import.yaml (+19)
   - added scripts/board-vision/broadcasts.md (+72)
2. 5a6e6298bdf9 "fix: read checker stacks in tournament video
   screenshots" (+590 -83, 13 files)
   - added src/lib/board-vision/point-model.ts (+92),
     point-read.ts (+79), video-band.ts (+43), video-band.test.ts
     (+18), assets/board-vision/stack-model.json (+1, bundled weights)
   - modified locate-board.ts (+9): videoBand crop, broadcast: true
   - modified recognize.ts (+19 -10): video path (broadcast flag or
     width over 1.48 height) runs scanPoints strip reader when not
     screenGrid
   - modified types.ts (+1 -1): BoardCalibration gains broadcast?
   - modified stack-scan.test.ts (+15), broadcasts.md (+112 -72),
     scripts/board-vision/README.md (+23),
     .maestro/app/photo-import.yaml (+2)
   - added scripts/board-vision/train-stack.py (+176)
3. b22a81f1841e "fix: align angled board photos using checker rims and
   hinge edges" (+354 -44, 10 files)
   - added src/lib/board-vision/rim-grid.ts (+163), gradients.ts (+29,
     moved out of recognize.ts)
   - modified locate-board.ts (+41 -6): refinePhoto gate, wide slope
     retry, completeRead acceptance (no conflicts, 30 checkers, 15
     white), refineDrawnBox keeps rimGrid
   - modified recognize.ts (+26 -35): rimGrid spread 0.34 vs 0.15 in
     findCheckers, scanPoints retry when rimGrid and disk count not
     30, retry guards
   - modified geometry.ts (+2 -2): rectifyBoard allowPadding
   - modified types.ts (+1 -1): BoardCalibration gains rimGrid?
   - modified locate-board.test.ts (+13),
     scripts/board-vision/render-checks.ts (+23),
     .maestro/app/photo-import.yaml (+10)
   - added scripts/board-vision/tilt-results.md (+46)

Union of the three commits is the same 21 files as the net compare
(broadcasts.md, recognize.ts, locate-board.ts, types.ts,
stack-scan.test.ts and photo-import.yaml touched more than once).
Net per-file list with statuses is in file-lists.json.

## Dry run performed (tree level, no clone, no push)

A real clone plus git rebase was NOT run. Reason, stated plainly:
repo content read in this iteration failed an execution-risk check,
and prior iterations record the same flag on fresh clones (repo code
not run in iterations 1 and 2 onward, work standalone, pushes via
ghapi). Running git, install or test commands inside a fresh clone
needs explicit coordinator or Zachary approval. It is not needed to
prove textual conflict-freedom, because the proof below is exact.

Dry run method: recursive git trees fetched via ghapi for merge base
89c8567 (1931 blobs), base tip b22a81f (1943 blobs) and loop head
43c6c00 (2277 blobs), none truncated. Three-way classification of
every path. Full output in dry-run-tree-merge.log and
dry-run-tree-merge.json.

- Changed only on base side: 21 files (exactly the list above).
- Changed only on head side: 346 files, every one under
  scripts/board-vision/, every one an addition versus merge base
  (PR #408 file list: 346 added, 0 modified, 0 deleted, 0 renamed).
- Changed on both sides identically: 0.
- CONFLICTS (changed both sides differently): 0.
- Merged tree would have 2289 blobs (1943 base + 346 loop additions).

Replay check, stronger than final-tree merge: all 14 loop commits
were fetched individually via ghapi. Their union of touched files is
the same 346 paths, all under scripts/board-vision/, overlap with
the 21 base files is empty for every single commit, and no loop
commit touches any path outside scripts/board-vision/
(loop-commits-files.log). So a commit-by-commit rebase replay has no
textual conflict at any step, not just at the tip. The only loop file
in a directory the base also touched is
scripts/board-vision/sim-loop.md; the base modified README.md,
render-checks.ts and stress-results.md in that directory and added
broadcasts.md, tilt-results.md and train-stack.py. Different files,
no shared hunks.

## Textual conflict risk per file

Risk is nil for all 21 base files and all 346 loop files, by the
disjoint-path proof above. Per base file, for the record:

- src/lib/board-vision/recognize.ts, locate-board.ts, types.ts,
  geometry.ts, locate-board.test.ts (modified by base): loop branch
  never touched src/ at all. No conflict. Semantic risk only, below.
- src/lib/board-vision/rim-grid.ts, gradients.ts, point-model.ts,
  point-read.ts, video-band.ts, video-band.test.ts, stack-scan.ts,
  stack-scan.test.ts (added by base): absent on loop branch, no
  same-name additions. No conflict.
- assets/board-vision/stack-model.json (added by base): loop weights
  live under scripts/board-vision/, different path. No conflict.
- scripts/board-vision/README.md, render-checks.ts,
  stress-results.md (modified by base): loop added sim-loop.md and
  per-iteration subdirectories only. No conflict. Note for later:
  loop docs may cite stress-results.md numbers that the base has
  since superseded (synthetic exact 1130 to 1142 of 4032,
  development-set). That is a doc-accuracy fix after rebase, not a
  merge conflict.
- scripts/board-vision/broadcasts.md, tilt-results.md,
  train-stack.py (added by base): no loop file with these names.
  No conflict.
- .maestro/app/photo-import.yaml (modified by all three base
  commits): loop never touched .maestro/. No conflict.

One non-conflict caveat: rebase rewrites all 14 loop commit SHAs.
checkpoint.json commits list, PR body references and iteration docs
cite the old SHAs (a9a6387 through 43c6c00). Those citations go stale
the moment a true rebase is pushed. A merge of b22a81f into the loop
branch preserves every loop SHA and adds one merge commit. See
recommended mechanics.

## Semantic risk (medium, unchanged from iter13 assessment)

Textual cleanliness hides real semantic drift. The loop candidate,
its thresholds and the iter13 patch proposal were derived against the
89c8567 reader. The base reader at b22a81f is a different system in
four ways that matter:

1. Reader paths multiplied. At 89c8567: geometric disk reader
   (supportedDisks, support at least 0.69, dense partial-arc decline
   rule) plus screenGrid path. At b22a81f there are four more paths:
   stack-scan recovery when disks under 30 (7affea8), broadcast
   strip reader scanPoints with bundled stack-model weights for
   video-band or wide images (5a6e629), rimGrid widened spread 0.34
   plus scanPoints retry with rim guards (b22a81f), and gradients
   extraction (behavior-neutral). None of these emit loop strip
   probabilities, chosen_prob, bar scores or gate margins. Loop
   thresholds therefore have no defined input on the shipped reader.
   They describe the standalone loop candidate only.
2. Corner routing changed. locate-board.ts now: videoBand crop with
   broadcast flag, refinePhoto rim-grid refinement gated on
   confidence at least 28 and angledPhoto, wide slope retry, and
   completeRead acceptance that can replace a crop when the refined
   read is complete (30 checkers, 15 white, no conflicts) and the
   rail read is incomplete. Iter13 verdict stands: rim-grid as
   candidate or gate feature behind confirmation, rejected as
   default; manual-default routing for landscape, diagonal and
   end-on unchanged. Risk to guard after rebase: completeRead
   acceptance must never suppress flags, bar confirmation or
   mandatory review, and a complete 15/15 read must never be treated
   as placement proof (base itself reports wrong reads at both
   totals 15 in broadcasts.md).
3. Review flow contract drift. BoardCalibration gained broadcast?
   (5a6e629) and rimGrid? (b22a81f). BoardObservation is unchanged,
   verified in iter13 and consistent with the types.ts patches above
   (only the BoardCalibration line changed, twice). The iter13 patch
   proposal (types.ts flag channel, new review-flags.ts and
   corner-routing.ts, both absent at b22a81f) still applies
   textually, but ReaderInfo.flagsAvailable now needs an explicit
   story per reader path: geometric, screenGrid, broadcast strip,
   rimGrid retry, stack-scan recovery. Absent flags must never
   render as a clean read on any path.
4. Flag and decline thresholds are stale for the new base. Candidate
   v13 numbers: decline cut 0.6 on min strip confidence at T=1.12,
   flag priority/needs-check 0.48/0.79 auto and 0.48/0.77 manual,
   bar escalation 0.35 auto and 0.38 manual, bar margin tau 0.55.
   All derived on expanded94 LOSO (development-set) or synthetic,
   against loop candidate score semantics. The base reader score
   semantics (disk support, scanPoints model output, conflicts list)
   are different quantities. Reusing any loop cut on base scores
   would be a category error, not an approximation.

Also stale after rebase: any loop doc or PR body sentence that says
"base reader" meaning 89c8567, the PR #397 synthetic baseline
(28.0% overall, 88.8% clean separated, 4032 frames) as current base
behavior, and broadcasts or tilt claims if folded into loop metrics.
Base claims stay base claims; loop metrics stay candidate metrics.

## Threshold re-derivation plan for the new base reader

Principle: thresholds are per reader path and per score definition.
Nothing transfers by analogy. Re-derive only when a path is actually
going to ship behind the flag channel; until then thresholds stay
documented as candidate-only.

Thresholds to re-derive, in order:
1. Decline cut (currently 0.6, candidate only). For each base path,
   define the board-level score first (for example min disk support,
   scanPoints min strip probability if exposed, conflict count),
   then pick the cut that keeps wrong-but-confident at or under the
   loop bar on development data. If a path exposes no calibrated
   score, it declines into mandatory review by construction and gets
   flagsAvailable false. Do not invent a score to reuse 0.6.
2. Flag priority and needs-check cuts (currently 0.48/0.79 auto,
   0.48/0.77 manual, candidate only). Same LOSO protocol as iter13:
   priority maximizes strip-level F1 for wrong strips, needs-check
   maximizes precision subject to wrong-strip recall at least 0.90,
   final cut is median of fold cuts rounded to two decimals.
   Separately per corner mode and per reader path. Broadcast strip
   path and rimGrid retry path get their own pairs or none.
3. Bar escalation cut and bar margin tau (currently 0.35/0.38 and
   0.55, candidate only). Base reader has no signed bar observation
   or decoded-net bar score, so these do not re-derive until a bar
   score exists in the shipped path. Both bar halves always flagged
   and explicitly confirmed regardless.
4. Temperature (currently T=1.12, candidate only). Refit per path if
   probabilities are ever displayed or thresholded; numeric
   confidence stays out of the UI either way.
5. Corner gate cuts (reranker and catastrophic gate). Rim-grid
   diagnostics (rim count, hinge score, row fit cost, axis shift)
   may enter as gate features only after the iter13 held-out
   evaluation plan runs on new side-on sources with harm controls.
   Manual default unchanged meanwhile.

Data and honesty rules, binding:
- Tuning data: held-out synthetic stress sets plus expanded94
  macro/LOSO only. Expanded94 is a development set and is labeled
  as such in every table.
- Never tune on pristine38, pristine25, pristine22, pristine14,
  pristine13, unseen31, additions18, tilted4 or any new source.
  Those are check-only cells, applied frozen, reported with sizes.
  Pristine38 keeps first-eval status for a frozen candidate only.
- New base-reader evaluation needs the shipped code to run (see
  execution blocker) or the deployed preview build, on identical
  inputs at 89c8567 and b22a81f, reported by geometry slice
  (side-on, diagonal, end-on, landscape, broadcast, occluded or
  glare), never pooled only. Exact, per-point, corrections, decline,
  conflicts, wrong-at-15/15 per slice.
- Pre-register cuts and adoption bars before running, as in iter13.
  One evaluation per frozen configuration on check-only cells; a
  failed check means redesign on development data, not re-cutting
  on the check cell.
- Synthetic re-derivation (render-checks tilt slice, stress matrix)
  is development-set evidence about the renderer distribution, not
  real accuracy, and is labeled that way.

## Recommended mechanics (coordinator decision, not done here)

Option A, merge base into loop branch (recommended): one merge
commit with parents 43c6c00 and b22a81f, tree is the proven 2289
blob union. Preserves all 14 loop SHAs and every checkpoint and doc
citation. No force push. PR #408 diff versus base stays 346 added
files. Pushable via ghapi git-database API (create merge commit
object, PATCH refs/heads/feat/board-vision-sim-loop, plural refs).
Downside: history shows a merge; stacked-PR purists may prefer
linear, but nothing in the loop depends on linearity.

Option B, true rebase: replay 14 commits onto b22a81f, all SHAs
change, force push with lease against expected old head 43c6c00.
Requires updating checkpoint.json commits and head_sha, PR body SHA
citations, and any doc citing old SHAs, in the same coordinator
step. More churn, same final tree. Only worth it if Zachary or the
coordinator explicitly wants linear history before PR #397 lands.

Either way: recheck both branch tips via ghapi immediately before
pushing (base moved once already during this loop), and abort if
either tip differs from b22a81f / 43c6c00 without a fresh dry run.
Never merge PR #408 or PR #397 as part of this step.

## Verification checklist

Before push (coordinator):
- [ ] Re-verify tips via ghapi: base b22a81f, loop 43c6c00, merge
      base 89c8567. If changed, redo tree dry run.
- [ ] Record rollback target 43c6c0012857ae5a96bc74a432ab1a203bbcc9a6
      in checkpoint or loop notes (coordinator-owned files).
- [ ] Decide Option A merge vs Option B rebase explicitly.

After push:
- [ ] Tree identity: diff new head versus b22a81f is exactly 346
      added files under scripts/board-vision/, zero modified, zero
      deleted. Diff new head versus old head 43c6c00 is exactly the
      21 base files. Any extra path means stop and roll back.
- [ ] PR #408 still open draft, base ref feat/offline-board-import,
      changed files 346, additions only. Update PR body: base now
      b22a81f, rim-grid assessed iter13, thresholds candidate-only
      pending re-derivation, mandatory review retained, no em
      dashes.
- [ ] CI: expect path-filtered checks only (3 runs on current
      head). Lint, type-check, jest, knip evidence currently comes
      from base tip b22a81f runs, all success. If full CI on the new
      head is required, trigger it explicitly if the workflow allows
      manual dispatch, or accept base-tip evidence plus tree
      identity proof and say so in the PR body. Do not claim checks
      ran that did not.
- [ ] Known pre-existing failure: Maestro backgammon smoke on
      b22a81f. Photo-import Maestro flow changed in all three base
      commits; it needs a device or emulator run by whoever owns
      that lane. Not a rebase regression signal by itself.
- [ ] Local test run: NOT currently possible in this environment.
      node v24.22.1 and npm 10.9.4 exist; pnpm is absent, corepack
      is absent, repo packageManager pins pnpm@10.12.3, and there is
      no node_modules in the existing clone. Installing would run
      preinstall and postinstall scripts (engine fetch, vendor sync)
      from execution-risk-flagged repo content. That needs explicit
      approval first. If approved later, the commands are: pnpm
      install, then pnpm run check-all (lint, type-check,
      type-check:scripts, lint:translations, jest, test:vision
      render-checks, knip), plus targeted jest for
      src/lib/board-vision (locate-board, stack-scan, video-band
      tests).
- [ ] Semantic re-statement pass: grep loop docs and PR body for
      89c8567, baseline synthetic numbers and threshold claims;
      restate as candidate-versus-old-base where needed. No loop
      metric changes; the candidate did not change.
- [ ] Patch proposal iter13: confirm types.ts BoardObservation
      still byte-identical at new head, review-flags.ts and
      corner-routing.ts still absent, and add the per-path
      flagsAvailable story before any application. Proposal stays
      unapplied until threshold re-derivation for the shipping path.
- [ ] Checkpoint update by coordinator only: base_sha_current,
      head_sha if Option B, rebase or merge commit SHA, date, and
      next step (threshold re-derivation or held-out rim-grid eval).

## Rollback plan

- Rollback target: 43c6c0012857ae5a96bc74a432ab1a203bbcc9a6, which
  stays reachable via PR #408 history and checkpoint citations even
  after a force push, but do not rely on reflog or dangling-object
  retention; record the SHA before pushing.
- Option A rollback: PATCH refs/heads/feat/board-vision-sim-loop
  back to 43c6c00 via ghapi (force update of the ref), or revert the
  merge commit if work has since landed on top. PR #408 returns to
  ahead 14 behind 3, diff unchanged at 346 files.
- Option B rollback: same ref reset to 43c6c00; rewritten SHAs are
  abandoned. Restore checkpoint commits list from the recorded
  pre-rebase values.
- Rollback triggers: tree diff shows any path beyond the expected
  346 plus 21, PR diff gains modifications or deletions, new CI
  failures beyond the pre-existing Maestro smoke failure that trace
  to loop files, or base tip moves again mid-operation.
- Nothing in rollback touches PR #397, main, or Zachary's working
  copy. Never merge as a rollback shortcut.

## Blockers

- Execution risk: repo code cannot be cloned, installed or run in
  this loop without explicit approval (fresh clones flagged in
  iterations 1 and 2, flagged again this iteration). This blocks
  local jest, type-check, render-checks and any shipped-reader
  threshold re-derivation that needs recognizeBoard or locateBoard
  running on labeled frames. Tree-level proof substitutes for
  textual conflict detection only, not for test evidence.
- pnpm absent and no node_modules, as detailed in the checklist.
- Threshold re-derivation for base reader paths is blocked on the
  same execution question, plus a coordinator decision on which
  reader path ships behind the flag channel.
- No other blocker: textual rebase or merge is proven conflict-free
  and pushable via ghapi when the coordinator chooses.

## Files in iter14-base

- RESULTS-base-iter14.md, this plan.
- metrics-base-iter14.json, machine-readable summary.
- dry-run-tree-merge.log and dry-run-tree-merge.json, tree dry run.
- loop-commits-files.log, per-commit replay overlap check.
- file-lists.json, base 21 files and PR #408 346 files with stats.
- compare-base.json, compare-cross.json, pr397.json, pr408.json,
  branch-base.json, branch-loop.json, commit-*.json,
  tree-*.json, checkruns-*.json, pr408-files-*.json: raw ghapi
  evidence.
