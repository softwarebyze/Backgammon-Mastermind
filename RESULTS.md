# PR #401 — published preview APK includes arm64-v8a and x86_64

CI PR: https://github.com/softwarebyze/Backgammon-Mastermind/pull/401
Head: `d72e356ea7eba6063322ea9fa3fff912ef46143a`
Published asset: https://github.com/softwarebyze/Backgammon-Mastermind/releases/download/pr-test-builds/pr-401-preview.apk
Published: 2026-12-01 9:54 AM ET (14:54:04Z)
SHA-256: `f9dddd383bd4eecfb0f4f9fe66e4e837392f059b3b6e1d1dfeb149d6c47e6dcd`
Size: 100,802,056 bytes (97 MiB)

## ABI proof (this APK)

`aapt dump badging` reports both ABIs:

```
package: name='com.backgammonmastermind.preview' versionCode='1' versionName='1.2.0'
native-code: 'arm64-v8a' 'x86_64'
```

Full dump: `aapt-dump-badging.txt`.

`unzip -l | grep lib/` lists 30 `.so` files under `lib/arm64-v8a/` and the same 30 names under `lib/x86_64/`. No `armeabi` / `armeabi-v7a` / `x86` dirs. Listing: `unzip-lib.txt`.

## Contrast with the current #385 preview APK

`pr-385-preview.apk` (still built before this change, 57,856,082 bytes, updated 2026-11-23) is x86_64-only:

```
native-code: 'x86_64'
```

ABI dirs: `lib/x86_64/` only. That is why the Galaxy S22 install failed with `INSTALL_FAILED_NO_MATCHING_ABIS`. See `aapt-dump-badging-pr-385-before.txt`.

## Generate-APK time

- Dual-ABI generate job on this PR: 18m 33s (9:35–9:54 AM ET), well under the 60-minute budget.
- Last successful x86_64-only generate on main (run 46540515021): 11m 45s.
- Roughly 1.6x, not the ~4x cost of building all four ABIs.

## Emulator smoke

Passed. [Run backgammon smoke (emulator)](https://github.com/softwarebyze/Backgammon-Mastermind/actions/runs/46669098693/job/142732089186) on the dual-ABI APK finished in 47m 30s (9:54–10:41 AM ET), conclusion `success`. The full Android E2E workflow is green: https://github.com/softwarebyze/Backgammon-Mastermind/actions/runs/46669098693

## #385 republish after merging main (includes #401)

#385 head after a normal merge of `origin/main`: `a1a8749a33db622d60a3f7b132af6050617049b1`.
`pr-385-preview.apk` was republished at 2026-12-01 11:33 AM ET (16:33:35Z).

- URL: https://github.com/softwarebyze/Backgammon-Mastermind/releases/download/pr-test-builds/pr-385-preview.apk
- Size: 85,951,549 bytes (82 MiB); previously 57,856,082 bytes and x86_64-only
- SHA-256: `05bdecc16f304d5cfb4361b13547f7e827478de6c8cf21a85bfc853bb296514b`
- `aapt dump badging`: `native-code: 'arm64-v8a' 'x86_64'`
- `unzip -l | grep lib/`: 33 `.so` files under `lib/arm64-v8a/` and the same 33 names under `lib/x86_64/`

Dumps: `aapt-dump-badging-pr-385-after.txt`, `unzip-lib-pr-385-after.txt`.
Generate Test APK on this SHA passed in 23m 29s. #385 was not merged.
