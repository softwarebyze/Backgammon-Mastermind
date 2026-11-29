# bgmm-qa evidence for PR #389 @ 0e9debb

Commit-pinned preview: https://backgammon-mastermind-qdtrjvppg-softwarebyzes-projects.vercel.app

**PASS**, with notes. Zack reviews first — this branch is evidence only. The previous pass at `7b10132` had missed that Position setup looked too thin; this tip is the 7 px editor fix.

## Visual judgment

On a 428-wide iPhone (13 Pro Max), Position setup at 7 px with a 1 px gap no longer looks too thin. The pieces match the game's thickness, they're easy to tell apart at 7 and at 15, and the cube in the owner's corner leaves a hairline of tray (2.76 px on White, 1.76 px on Black) — not the 3–4 px claimed, but they do not touch. The game itself still uses a 2 px gap, so it looks a little airier than the editor, which is fine.

On a 390-wide phone, the editor keeps 7 px by overlapping neighbouring pieces by 1.16 px. The soft-3D shading still lets you read them as separate checkers rather than a smear, and the count is what you'd actually use to count 15. The game at 390 now also stays at 7 px (1 px gap, no overlap), which is better than the 6 px play stack at `7b10132`.

A real Galaxy S22 shot of the official editor link (White owns, 15 off each) looks good in portrait: 7-ish pieces, cube in White's corner, no overlap with the stack or the 15.

Landscape play stays 6 px, iPad and desktop stay 9 px. At 667×375, Position setup's chrome pushes the board down so White's half is off-screen; I still measured it, but that view isn't a fair look at the tray.

## Checks

Local `pnpm check-all` on `0e9debb`: 213 suites / 1,529 tests, knip hints only. iOS simulator smoke, Android APK + Maestro, lint, tsc and jest are green on the tip. The Android emulator smoke was still running when this was posted.

## Devices

MacBook Pro was online. Galaxy S22 portraits are in `devices/`. I couldn't get the share link into play mode from `adb` (Chrome's page doesn't expose Human/Play to the UI dump). iPhone 17 Pro and 13 Pro Max were paired; `idevicescreenshot` failed (`Password protected` / Developer disk image not mounted). I did not mount a disk image. `pymobiledevice3` is not installed; `devicectl` has no screenshot command. The iPad was unavailable.
