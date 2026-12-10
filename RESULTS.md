# PR #385: Position editor can't scroll after a stack drag (iOS)

Bug reported by Zack on his iPhone 17 Pro, on EAS build baaa3555 (989fe38).

## Root cause
`position-screen.tsx` turns off the editor page's `scrollEnabled` on iOS while a stack stroke is active (`scrollEnabled={Platform.OS !== 'ios' || !strokeActive}`). The stroke is closed by the gesture hook's `onEnd`. On iOS with react-native-gesture-handler 3.3, the Manual gesture finishes from BEGAN without ever reaching ACTIVE. In RNGH's `eventReceiver`, `onEnd` is only dispatched when `oldState === ACTIVE`, but `onFinalize` always runs. So `onEnd` never fired, the stroke never closed, and scrolling stayed locked.
Proof from instrumentation on a local Release simulator build: after the drag the UI tree showed `ev:SUf`, which is start, touches-up, then onFinalize with success=true. There was no `onEnd`, and the marker read `stroke:true`.

## Fix
dca17a960eca1e22706f5ade86250b2038e308a8 ends the stroke from `onFinalize`, which runs on every exit path (normal end, cancel, fail). `success` decides between `onEnd` and `onCancel`.

## Does main have it?
No. main (the ios-sim-app-pr-403 artifact, run 46702587481) scrolls after a stack drag. The scroll lock is #385's iOS-only addition, and main still uses RNGH 2.x.

## Simulator runs (iPhone 17 Pro simulator, iOS 26.5)
Maestro flow: `.maestro/app/position-preview-ios.yaml`, with a new step that drags point 6 and then swipe-scrolls the page, asserting that `position-saved-toggle` comes into view.

| App | Result |
|---|---|
| #385 before fix (ios-sim-app-pr-385, 989fe38) | FAIL: after the drag the page doesn't scroll; `position-saved-toggle` never appears |
| #385 after fix (local Release build of dca17a9) | PASS: the page scrolls after the drag and shows Saved / Import-share / Play |
| main (ios-sim-app-pr-403) | PASS: the page scrolls after the drag |

## Files
- `before-fix-989fe38.mp4`: recording of the before-fix run. The edge swipes after the drag don't move the page.
- `after-fix-dca17a9.mp4`: recording of the fixed build. The page scrolls after the drag, and the rest of the flow passes.
- `main-no-bug.mp4`: recording of main. The page scrolls after the drag.
- `before-fix-fail-screenshot.png`, `after-fix-scrolled.png`, `main-scrolled-after-drag.png`: stills.
