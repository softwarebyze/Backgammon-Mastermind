# VR: Meta Quest panel and WebXR offer

## TLDR

- The Quest build is the existing app in a floating 2D panel on Horizon OS,
  controlled by laser pointer or look-and-pinch. It is not an immersive 3D
  table yet.
- The web build offers "Enter VR" only when the browser can really start an
  `immersive-vr` WebXR session (for example Quest Browser). That session
  renders an experimental static board; playable 3D backgammon is a
  follow-up, not shipped here.
- No store submission happens from this change. The Meta app, App ID, and
  release-channel steps below are manual and still to do.

## How it is wired

- `expo-horizon-core` is pinned to `57.0.3`, the line that matches Expo
  SDK 57. The 58.x line requires SDK 58, so upgrading the SDK stays a
  separate change.
- The `expo-horizon-core` plugin in `app.config.ts` adds `mobile` and
  `quest` Android product flavors plus a quest manifest overlay that strips
  Meta-prohibited permissions, declares `quest2|quest3|quest3s`, sets a
  1280x800dp default panel, and disables backup in the quest flavor.
  iOS and web are unaffected.
- `horizonAppId` comes from the `HORIZON_APP_ID` build environment variable
  with an empty default, so builds work before the Meta app exists and no
  Meta secret is committed. Set it in the EAS environment for
  `production-quest` (and preview if Platform SDK features are tested).
- Because flavors exist, unflavored Gradle tasks are ambiguous or build
  both flavors. Every script and EAS profile names its variant:
  `mobileDebug`/`mobileRelease` for phones, `questDebug`/`questRelease`
  for headsets. The CI test APK script builds `assembleMobileRelease`.
- EAS profiles: `production-quest` and `preview-quest` build APKs with
  `:app:assembleQuestRelease`; `development-quest` builds a dev client with
  `:app:assembleQuestDebug`. Existing mobile profiles are pinned to the
  mobile flavor tasks they effectively used before
  (`bundleMobileRelease`, `assembleMobileRelease`, and
  `assembleMobileDebug` for the `developmentClient` profiles).
- OTA channels are separate for Quest (`production-quest`,
  `preview-quest`) so a JS update published for phones is never silently
  pushed to headsets, and vice versa. Runtime version still follows the
  app version policy.
- Runtime detection lives in `src/lib/vr/horizon.ts`
  (`isHorizonDevice`, `isHorizonBuild`). The package ships web and iOS
  stubs that report false, so importing it is safe everywhere.
- WebXR detection lives in `src/lib/vr/webxr.ts`: secure context plus
  `navigator.xr.isSessionSupported('immersive-vr')`, never user-agent
  sniffing alone. The offer in `src/features/vr/webxr-offer.tsx` is
  dismissible (persisted), has 48dp targets, and dynamically imports
  `src/lib/vr/webxr-session.ts` on tap so the scene code stays out of the
  native bundle path and out of ordinary web page loads.

## Test on a Quest 3

1. Enable developer mode for the headset (Meta Horizon phone app, device
   settings) and connect it by USB. Confirm `adb devices` lists it.
2. Install dependencies and start Metro in one terminal:

   ```sh
   pnpm install
   pnpm start
   ```

3. Build and install the quest dev client in another terminal:

   ```sh
   pnpm quest
   ```

   This runs `expo run:android --variant questDebug`. After the first
   build, JS changes arrive through Fast Refresh; rebuild when native
   dependencies or Expo config change.
4. In the headset, check: panel opens at a readable landscape size, board
   and coach are legible, laser pointer and look-and-pinch both hit every
   control (48dp minimum), a full game plays offline, bgsage analysis
   returns, sound works, and the system back gesture behaves.
5. Also verify the mobile flavor still installs on a phone or emulator
   with `pnpm android`, and the web build shows no VR offer in a desktop
   browser but does in Quest Browser.

Expo Go on the headset can preview JS, but it does not contain the custom
`expo-bgsage` native module, so the dev client build is the honest test.

## Build a store APK

```sh
pnpm build:production:quest
```

That runs the `production-quest` EAS profile (APK,
`:app:assembleQuestRelease`, production environment, `production-quest`
OTA channel). Download the APK from EAS; signing is handled by EAS with
the existing Android keystore. Nothing is submitted automatically.

## Meta store submission (manual, not done yet)

1. Create a Meta developer account and organization, and complete the
   regulatory, tax, and banking actions in the Meta Horizon Developer
   Dashboard.
2. Create the app in the dashboard to get the Horizon App ID. Put it in
   the EAS environment as `HORIZON_APP_ID` for `production-quest`; never
   commit it or the app secret.
3. Upload the production APK with Meta Quest Developer Hub to an internal
   or alpha release channel first, install it on the Quest 3 from that
   channel, and repeat the headset checklist above on the release build.
4. Prepare the store listing: description, category, age rating, privacy
   policy URL, support contact, and screenshots captured in-headset or via
   Developer Hub casting (2D app view frames cleanest).
5. Pricing can mirror mobile: one-time purchase, with Try Before You Buy
   available on Horizon if wanted.
6. Submit for review against the VRC guidelines. Review can take up to
   two weeks; plan releases accordingly.

## Known risks to verify on device

- `expo-bgsage`: the custom native module and its weights must compile and
  load in the quest flavor, and analysis must stay fast enough on Quest 3.
- Horizon OS has no Google Mobile Services. PostHog, MMKV/Nitro,
  edge-to-edge, and audio/haptics need a device pass; anything that quietly
  depends on GMS needs a Horizon fallback.
- The quest manifest overlay strips prohibited permissions, but the merged
  quest manifest should be eyeballed after prebuild before any submission.
- Panel ergonomics: text size, hit targets, keyboard entry, and scrolling
  with the laser pointer are unproven until the headset pass.

## Follow-ups

- Playable immersive 3D board, native or WebXR, with controller and hand
  input. The current WebXR scene is a static proof of presence.
- Meta Layout SDK spatial windows (for example coach analysis beside the
  board) without going fully immersive.
- Platform SDK features if wanted: user identity, notifications via
  `expo-horizon-notifications`, sharing, and Horizon billing via `expo-iap`.
- SDK 58 upgrade, which also moves `expo-horizon-core` to its 58.x line.
