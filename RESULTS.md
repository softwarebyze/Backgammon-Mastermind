# QA for PR 385 at 989fe38 — iOS simulator pass (iPhone 17 Pro + iPad Pro 11)

Date: 2026-12-04, America/New_York (UTC-5).
PR head tested: `989fe3803c2e3fca3fcd342362d750eb4b383f99` (Merge origin/main into chore/expo-sdk-58, includes #403).
Build: iOS simulator app from CI artifact `ios-sim-app-pr-385` (id 15530457992, run 46721498346), zip sha256 `5627e2b9…`, bundle `com.backgammonmastermind.preview` 1.2.0. Installed on both sims; installed binary sha256 `6f9fc337…` and `main.jsbundle` `7e2edb08…` match the artifact.
Simulators (Zack's MacBook Pro): iPhone 17 Pro `5C3DE826…` (iOS 26.4), iPad Pro 11-inch (M5) `3A8B2DC4…`. Driven with Maestro 2.5.1.
Landscape stills are rotated upright for viewing.
No merge, no approval, no release.

## Result

- iPhone 17 Pro simulator: **PASS** (portrait and landscape)
- iPad Pro 11 simulator: **PASS** (portrait and landscape)
- Android (Galaxy S22): previously **PASS** at a1a8749. Not re-run at 989fe38: the preview app on the Galaxy is still the a1a8749 build (installed base.apk sha256 `05bdecc1…`); the published `pr-385-preview.apk` (sha256 `1504a24e…`) was not installed in this pass.

## Checklist

| Check | iPhone portrait | iPhone landscape | iPad portrait | iPad landscape |
| --- | --- | --- | --- | --- |
| Drag 8→5 | PASS `iphone/portrait/02` | PASS `iphone/landscape/02` | PASS `ipad/portrait/02` | PASS `ipad/landscape/02` |
| Tap 8/5 then remaining die 6/5 | PASS `03`,`04` | PASS `03`,`04` | PASS `03`,`04` | PASS `03`,`04` |
| Rapid Undo x2 / Redo x2 | PASS `05`,`06` | PASS `05`,`06` | PASS `05`,`06` | PASS `05`,`06` |
| Long-press (slow) point 8, then 5 | PASS `07`,`08` | PASS `07` | PASS `07` | PASS `07` |
| Hint opening 3-1 = 8/5 · 6/5 | PASS `09` | PASS `08` | PASS `08` | PASS `08` |
| Tutor mid 5-2, best move vs web | PASS `10`,`11` (Big blunder, ranked 5 of 13, 0.46; Best 13/8 · 6/4) | not run | PASS `09`,`10` (same) | not run |
| Learn | PASS `12`,`13` | not run | PASS `11` | not run |
| Full game (bear-off vs computer) | PASS `14` “You win 2 · gammon” | not run | PASS `12` | not run |
| Stats | PASS `15` Played 1, Won 1 | — | PASS `13` Played 1, Won 1 | — |
| Cold relaunch saved game | PASS `16`–`18` | not run | PASS `14`–`16` | not run |
| Editor stack drag, page stays put | PASS `19`–`21` (up: 5→1 on 13, 4 off; down: back to 5) | PASS with note `09`–`11` (up: 5→0, 5 off; reverse down did not restore) | PASS `17`–`19` | PASS `09`–`11` |
| Status labels visible | PASS | PASS | PASS | PASS |

Notes:
- iPhone landscape editor: the upward stack drag on point 13 removed all 5 white checkers (White 167→102 pips, 5 off) and the Positions page did not scroll. The following downward drag in the same run did not put them back. Portrait iPhone and both iPad orientations restored on the reverse drag. Treated as a note, not a blocker; the box asks that the stack change and the page stay put.
- Tutor on iPad was off by default on that simulator; it was switched on in Settings before the Tutor run.
- iPad Home has no “Your stats” link (the iPhone Home does); Stats on iPad was opened from Settings → Your stats.
- Home after relaunch shows “Resume game” for these unfinished games; this matches the known resume-after-finished-game behaviour noted at da09c33 (on main too).
