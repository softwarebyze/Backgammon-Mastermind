#!/usr/bin/env bash
# Build the preview app with its embedded bundle and no development runtime.
set -euo pipefail
WORKSPACE="${1:?workspace root required}"
cd "$WORKSPACE/android"
chmod +x ./gradlew
# PostHog source-map and native-symbol uploads fail closed on an empty
# POSTHOG_CLI_API_KEY, and CI has none for this throwaway test APK. Drop the
# upload wiring from this build only; EAS store builds are untouched.
posthog_key="${POSTHOG_CLI_API_KEY:-}"
if [[ -z "$posthog_key" && -f "$WORKSPACE/.env" ]]; then
  posthog_key="$(sed -n 's/^[[:space:]]*POSTHOG_CLI_API_KEY[[:space:]]*=//p' "$WORKSPACE/.env" | tail -n 1 | tr -d "\"' \r")"
fi
if [[ -z "$posthog_key" && -f app/build.gradle ]]; then
  echo "No POSTHOG_CLI_API_KEY: skipping PostHog uploads for this test APK"
  # `-i.bak` works on both GNU and BSD sed; plain `-i -e` reads "-e" as the
  # backup suffix on macOS and fails.
  sed -i.bak -e '/posthog\.gradle/d' -e 's/uploadNativeSymbols = true/uploadNativeSymbols = false/' app/build.gradle
  rm -f app/build.gradle.bak
fi
build_log="$(mktemp)"
trap 'rm -f "$build_log"' EXIT
for attempt in 1 2 3; do
  # Avoid a second Kotlin JVM inheriting the old 512 MiB metaspace ceiling.
  if ./gradlew assembleRelease --no-daemon --build-cache --stacktrace --max-workers=2 \
    -Pkotlin.compiler.execution.strategy=in-process \
    '-Dorg.gradle.jvmargs=-Xmx4096m -XX:MaxMetaspaceSize=1024m -XX:+UseParallelGC -Dfile.encoding=UTF-8' \
    2>&1 | tee "$build_log"; then
    break
  fi
  if [[ "$attempt" == 3 ]] || ! grep -Eq 'repo[.]maven[.]apache[.]org.*(status code 429|429 Too Many Requests)' "$build_log"; then
    exit 1
  fi
  echo "::warning::Maven Central rate-limited the Gradle build. Retrying attempt $attempt after a cooldown."
  sleep "$((attempt * 30))"
done
cp app/build/outputs/apk/release/app-release.apk "$WORKSPACE/android-test.apk"
