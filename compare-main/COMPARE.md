# iPhone landscape editor stack-drag: #385 vs main

Date: 2026-12-04, America/New_York (UTC-5).
Simulator: iPhone 17 Pro `5C3DE826-CF5C-4D1A-B888-12EC8C14027A` (iOS 26.4) on Zack's MacBook Pro.
Steps (same Maestro flow on both builds): `LANDSCAPE_LEFT`, open Positions, Standard setup, drag up on point 13 (`14%, 30%` → `14%, 18%`, 1500 ms), then drag down (`14%, 18%` → `14%, 40%`, 1500 ms).

## Result: the bug also happens on main

This is not unique to #385 / Expo SDK 58.

On both builds, the upward drag removes all 5 white checkers from point 13 (White 167 → 102 pips, 5 off). The Positions page does not scroll. The reverse downward drag does not restore the stack. On each build, the after-up and after-down stills are identical.

## Builds

No `ios-sim-app*` artifact was produced by a run on `main`. The workflow that uploads the sim app, `bgsage native verify` (`.github/workflows/bgsage-verify.yml`), runs on `pull_request` and supports `workflow_dispatch`. The push of #403 to main (`79f9972`, 2026-12-01 14:01 America/New_York) ran Jest, tsc, knip, and Android E2E, but not the iOS sim smoke, so main itself never uploaded a sim app.

The main-side build used here is the closest equivalent of current main:

- Artifact `ios-sim-app-pr-403` (id 15518172702) from run [46702587481](https://github.com/softwarebyze/Backgammon-Mastermind/actions/runs/46702587481), head `db88084bc58d992df050e7854474402b9bd52da5` on `ci/ios-sim-app-artifact`.
- PR #403 only changed CI to upload the sim app (1 file). App source is identical to current main `79f9972f70e7502b8ce8cc3daefa79047181f4ee` (the merge of #403).
- Installed bundle `com.backgammonmastermind.preview` 1.2.0. `main.jsbundle` sha256 `e167c187cc058ffd3bef57010012ecf29328751c91b4abc29bacf15a9858da02`. Binary sha256 `b8e2054c37cc9e0fe16107221f7eea5132ed457d77a5e753243ce29e909f9868`.

The #385 comparison build:

- Artifact `ios-sim-app-pr-385` (id 15530457992) from run [46721498346](https://github.com/softwarebyze/Backgammon-Mastermind/actions/runs/46721498346), head `989fe3803c2e3fca3fcd342362d750eb4b383f99`.
- Installed `main.jsbundle` sha256 `7e2edb0830e7ea6a198b904445bbc083f3718ab31cf0198f85572db18cbe7280`. Binary sha256 `6f9fc3374c608b7a294a5f959d2d4830631344f9d74d0d2207f664df1c4e99d3`.

Clips were recorded with `xcrun simctl io recordVideo` and rotated 90° counter-clockwise so they play upright (simctl stores landscape frames in a 1206×2622 portrait buffer).

No PR comment was posted for this compare. No workflow was triggered.
