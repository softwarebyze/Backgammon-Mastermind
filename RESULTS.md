# QA native pass of PR 385 at a1a8749 (Galaxy S22)

Date: Tuesday, Dec 1, 2026, America/New_York (UTC-5)
PR head: a1a8749a33db622d60a3f7b132af6050617049b1 (Merge origin/main into chore/expo-sdk-58; includes #333 stats and #401 dual-ABI APK)
APK: https://github.com/softwarebyze/Backgammon-Mastermind/releases/download/pr-test-builds/pr-385-preview.apk
SHA256: 05bdecc16f304d5cfb4361b13547f7e827478de6c8cf21a85bfc853bb296514b
ABIs: arm64-v8a, x86_64 (includes lib/arm64-v8a/libbgsage_jni.so)
Package: com.backgammonmastermind.preview 1.2.0, installed next to the store app com.backgammonmastermind
Device: Galaxy S22 (SM-S901U) adb R5CT91DC4PL, primaryCpuAbi=arm64-v8a

## Verdict

- Android native (Galaxy S22): PASS, with notes
- iOS native: still pending (iPhone 17 Pro and iPad Pro 11 were not part of this pass)
- Web was already PASS at e188f0ad; this SHA is e188f0ad plus the main merge for the dual-ABI APK and #333

## What passed

- Install succeeded (store app left in place). App launched to Home.
- Drag 8→5 on opening 3-1: 3/3 commits (point 8 went 3→2, point 5 gained a checker, pips 167→164). Undo between tries worked. See android/06-drag1-after.png and videos/drag.mp4
- Tap-to-move remaining die 6→5: 2 on 8, 4 on 6, 2 on 5, pips 163, Confirm move shown. android/07-after-remaining.png
- Rapid undo/redo: double undo returned to the opening (3/5/empty, 167 pips); double redo restored the full play (163 pips, Confirm). android/08-after-double-undo.png, 08-after-double-redo.png
- Long-press (~1s) on point 8 selected it with legal targets; tap 5 committed 8/5 (164 pips). android/09-longpress-sel8.png, 09-longpress-after.png
- Hint on 3-1: Suggested move 8/5 · 6/5, matching #394 / web main. android/10-hint.png
- Tutor on mid 5-2 (bad line 24/22 · 13/8): after Confirm, Big blunder, ranked 5 of 13, 0.46 below the best choice; revealed Best: 13/8 · 6/4. Matches the earlier web comparison. android/19-tutor-after-confirm.png, 20-tutor-best.png
- Status labels: Computer / You, Your turn, pip counts, visible immediately in the editor and in play.
- Force-quit mid-move (8/5, 164 pips): Home showed Resume saved game; resume restored 2 on 8, 1 on 5, 164 pips. android/12-after-relaunch.png, 13-resumed.png
- Learn: opened the hub (0 of 10), played Goal & board through all 3 steps (home-board tap, bar tap), then auto-advanced to Direction & setup. Home later showed 1 of 10 lessons done. android/21-learn-hub.png, 22-lesson-open.png, 22-lesson-complete.png
- Full game to the end: a near-finished bear-off (2 on point 1, dice 1-1) auto-completed. You win 2 · gammon, Winner, confetti. videos/game-end.mp4, android/24-endgame-after.png
- Stats (#333 is on this SHA): Played 1, Won 1, win streak 1, gammons won 1, recent game “vs Computer · Gammon · 2 moves”, Dec 1. android/25-stats.png
- logcat: no Fatal / AndroidRuntime crash for the preview app

## Notes / not fully proven

- Editor stack-drag: the Positions toolbar stayed put during vertical drags (no page scroll). Injected adb/Maestro swipes did not change the 5-checker count on point 13, so a real-finger stack resize was not proven. The corresponding PR checkbox is left unchecked. videos/editor-drag.mp4, android/23-editor-after-drag.png
- After the finished game, Home still offered “Resume saved game” (the ended position). Stats still recorded the win. Not treated as a #385 fail.
- The home-stats-link row was not visible on Home in this session (Resume was at the top). Stats were opened from Settings → Your stats.
- Confirm move was on (device default). Tutor evaluates after Confirm, not after the last checker tap.
- Combined “iPhone + Android” checkboxes in the PR body were left unchecked because iOS is still pending.

## iOS

Not re-tested in this pass.
