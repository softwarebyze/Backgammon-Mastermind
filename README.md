# Web browser Back skips the game exit cleanup (#385 review thread)

Thread: https://github.com/softwarebyze/Backgammon-Mastermind/pull/385#discussion_r4895667084

Builds are local `expo export -p web` of:
- `before-385/`: b48f87724, main's first parent before the #385 merge
- `main/`: 55d38d86e, main after #385
- `fix/`: b08098f1e, fix/web-back-exit-cleanup

Each build was instrumented with a temporary `console.log` in the exit cleanup (`finishGame`, or `leaveGame` before #385). The logs are not committed. `exitCleanupRuns` in each `summary.json` counts those logs after leaving `/game`.

| Build | In-app Leave | Browser Back |
|---|---|---|
| Before #385 | 1 | 0 |
| main after #385 | 1 | 0 |
| fix | 1 | 1 |

On main, the browser Back unmount check logged `stillPresent: true` with the detached nested stack's routes `["index:index:0-1-0"]`, and `finishGame` never ran. With the fix, Back runs it once, the same as in-app Leave. A language switch while on `/game` (Deutsch) does not run it.

Player-visible effect: none found. The session is saved on every state change (`usePersistActiveGame`), and the computer pauses whenever the path is not `/game` (`useGameActive`). After Back during the computer's turn, the saved game did not change for 8 s, the same as after in-app Leave (`main/computer-turn-*.json`). Home shows Resume either way. The skipped part is the `game_exited` analytics event, plus a redundant save and AI-timer clear.

`contact-sheet.png` shows the screens. Home looks the same after both exits on every build.

Scripts: `proof.mjs` / `proof-before.mjs` (Leave vs Back), `nav.mjs` (settings, Back, Forward), `lang.mjs` (language remount), `probe.mjs`.
