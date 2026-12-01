# QA re-test of PR 385 at e188f0ad

Date: Tuesday, Dec 1, 2026, America/New_York (UTC-5)
Commit: e188f0adbc81e15671d33df01663cbffa575b3b7
Preview: https://backgammon-mastermind-864ujgc4u-softwarebyzes-projects.vercel.app
Production compared: https://backgammon-mastermind.vercel.app (main, includes #333)

## Verdicts

- Web: PASS
- Android native: BLOCKED (official preview APK is x86_64 only; Galaxy S22 is arm64)
- iOS native: BLOCKED (iPhone 17 Pro and iPad Pro 11 unavailable; 13 Pro Max DDI not mounted)

## Web (Playwright on the pinned preview, posthog aborted)

- pnpm check-all on e188f0ad: 216 suites, 1,546 tests, exit 0 (knip hint only). See logs/check-all.log
- Drag-to-move opening 3-1 (8 to 5): 6/6 on preview Chromium, 6/6 preview WebKit, 6/6 production both. This was 6/6 fail at 303d40d.
- Tap-to-move 8/5 plus remaining die 6/5, undo, redo, long-press: 4/4 (preview and production, Chromium and WebKit) using coordinate pointer events. See logs/board-retry.json and web/retry-preview-*
- Playwright locator.click on [data-testid="point-N"] times out on the preview because GestureHitTarget uses pointerEvents="box-only". Real pointer / phone taps work.
- Hint on the #394 positions: 5/5 match vs current main.
- Tutor on those positions: 5/5 vs main (coordinate taps). First locator.click pass failed on the hit target. Preview race-44 needed a scrollIntoView retry; modal rank 11 of 13 / 0.34 below matches production.
- Computer-move destinations match main. COMPARE text diffs are main's #333 "Computer: N pips" labels, not different moves.
- Status labels visible: "Your turn" / "Computer" or White/Black with pip counts, on desktop and on Galaxy Chrome.
- Editor stack-drag was not proven in Playwright on preview or production (same script result).
- Browser Back: no beforeunload dialog on preview or production. A deep-link goBack landed on about:blank, so resume-from-home was not re-proven in this pass. The PR box was already checked from an earlier run.

## Devices (Zack's MacBook Pro, machine 44d6ba80-fe8e-45ca-a7f9-7fa387acc127)

- Galaxy S22 adb R5CT91DC4PL: present. Official APK https://github.com/softwarebyze/Backgammon-Mastermind/releases/download/pr-test-builds/pr-385-preview.apk (built from e188f0ad) has ABIs [x86_64] only. Install failed INSTALL_FAILED_NO_MATCHING_ABIS. No arm64 / EAS device APK on this SHA. Did not rebuild an APK.
- Chrome on that phone, pinned preview (web only, not native expo-bgsage):
  - Position editor and play board show status labels (Black/White, then Computer / You: Your turn, pip counts). devices/galaxy-01-position-editor.png, galaxy-03-after-play-tap.png
  - Hint: 8/5 · 6/5. devices/galaxy-04-hint.png
  - Tap-to-move plus remaining die, then Confirm/Undo. devices/galaxy-09-sel8-v2.png, galaxy-10-after-8-5-v2.png, galaxy-11-after-taps-v2.png, galaxy-12-after-undo.png
  - Drag 8 to 5 committed (pip count 167 to 164). devices/galaxy-14-after-drag.png
- iPhone 17 Pro 564FCEDA-CC48-5F91-8E02-28A5B4CDCAD2: unavailable
- iPad Pro 11 BA232454-1567-5248-9FAF-ED9D0944CCA4: unavailable
- iPhone 13 Pro Max: paired, but idevicescreenshot failed (password protected / DDI not mounted). Skipped as instructed; DDI was not mounted.

Native device plan boxes were left unchecked.
