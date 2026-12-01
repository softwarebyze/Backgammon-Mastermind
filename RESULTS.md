# QA follow-up for PR 385 at da09c33

Date: 2026-12-01, America/New_York (UTC-5).
PR head tested: `da09c33aecd33190a51e08773100ea25200d89ef` (Expo Doctor pin fix).
Preview: https://backgammon-mastermind-oms81t3wq-softwarebyzes-projects.vercel.app
Prod (main): https://backgammon-mastermind.vercel.app
Android APK on device: the previously installed `pr-385-preview.apk` at a1a8749 (sha256 `05bdecc1…`, package `com.backgammonmastermind.preview` 1.2.0). No new APK was published for da09c33.
Galaxy: SM-S901U, adb `R5CT91DC4PL`.
No merge, no approval.

## 1. Resume after a finished game — on main too (not a #385 blocker)

Playwright, Chromium, viewport 390×844, `*posthog*` aborted. Fresh storage. Shared near-bear-off position (White: 2 on point 1, 13 off, dice 1-1), Play vs Computer. Auto-move bears both off: “You win 2 · gammon”. Leave to Home, then reload Home.

| Site | Game ended | Resume after leave | Resume after reload | Review card | Stats |
| --- | --- | --- | --- | --- | --- |
| web prod (main) | yes | yes — “Resume game / Continue where you left off” | yes | no | Won 1 of 1 |
| #385 preview (da09c33) | yes | yes, same | yes | no | Won 1 of 1 |

The saved session is `phase: "game-over"` with `winner: "white"`, and also `match.length: 0` and `match.winner: null`. `isResumableGame` is true when `phase !== 'game-over' || (!!state.match && !state.match.winner)`, so a finished money game still counts as resumable and Home shows Resume instead of Review.

Store app `com.backgammonmastermind` 1.0.2 (installed 2026-09-30 13:44 ET): not used to finish a new game. Home already had an in-progress saved game (White to roll, turn 1, Roll Dice). I opened it, screenshot, and left without moving. That Resume is the mid-game one, not this bug. The save was still on Home afterward.

## 2. iOS simulator pass — not run

No iOS simulator `.app` artifact exists for `da09c33`, or for earlier #385 heads (a1a8749, e188f0a, 303d40d). The `iOS — release simulator smoke` job in `bgsage-verify.yml` builds a Release-iphonesimulator `.app` under `$RUNNER_TEMP/bgsage-dd/Build/Products/Release-iphonesimulator/` and only uploads `maestro-visual-report-ios` screenshots, never the `.app`. At comment time the da09c33 iOS job had been cancelled once and later re-entered in_progress; even a green run would not publish a downloadable `.app`. I did not clone the repo or build on the Mac, per instructions.

Combined “iPhone + Android” checkboxes stay unchecked.

## 3. Editor stack drag on Galaxy — pass (injected events)

Opened Position setup → Standard setup. Point 13 started at 5 white checkers. The page / toolbar did not scroll in any attempt (Standard setup stayed at `[504,459][870,603]`, point 13 bounds stayed `[60,883][125,1204]`).

| Method | Result |
| --- | --- |
| `adb shell input draganddrop 92 1043 92 1600 1500` (down) | No count change (still 5). |
| `adb shell input swipe 92 1043 92 1600 1500` (down) | No count change (still 5). |
| `adb shell input swipe 92 1043 92 683 1500` (up, 1500ms) | **Count changed:** point 13 empty, White 5 off, pips 167→102. |
| `input motionevent` DOWN/MOVE/UP down the column | **Count changed back:** 5 white checkers on point 13, pips 167, off cleared. |

So a slow upward swipe (and a motionevent sequence) drive the stack-edit gesture; downward draganddrop/swipe from mid-stack did not. This un-sticks the earlier “injected events unproven” note from the a1a8749 Android pass, on Android only.
