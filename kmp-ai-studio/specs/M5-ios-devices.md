# M5: iOS Simulator devices

**Depends on:** ADR 0006; macOS with Xcode

**Files touched:**
- `packages/devices/Sources/DeviceKit/IOSSimulatorController.swift`
- `packages/devices/Tests/DeviceKitTests/**`
- `app: iOS device tab, onboarding for permissions`

**Estimated effort:** 5 days (week-1 MVP: 3 days)

## Goal
Boot a simulator, polled screenshot, taps, deep links, logs, install and launch; optional live view.

## Prerequisites
macOS 14+, Xcode with an iOS runtime (`xcodebuild -downloadPlatform iOS`), `brew tap facebook/fb && brew install idb-companion && pip3 install fb-idb`. None of the iOS commands were run by the research team (Linux host): every command here is [UNVERIFIED] until step 8.

## Steps
1. Run `docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp -v "$PWD":/w -w /w/packages/devices swift:latest swift test 2>&1 | tail -40` (on Linux in Docker, or `swift test` on the Mac). Expect `Executed 9 tests, with 0 failures`.
2. `xcrun simctl list devices available -j` and save the output; replace `Fixtures/simctl-list-devices.json` (currently synthetic).
3. Boot: `xcrun simctl boot <UDID>` then `xcrun simctl bootstatus <UDID> -b`.
4. Create `IOSSimulatorController(runner: SystemProcessRunner())`.
5. Screenshot poll at 1-2 fps: `xcrun simctl io <UDID> screenshot <path>`; the controller reads and deletes the temp file.
6. Input: `idb ui tap --udid <UDID> X Y`, `idb ui swipe`, `idb ui text`, `idb ui button`. Confirm the exact idb option names with `idb ui tap --help` [UNVERIFIED: argv in `IOSCommands` follows track-devices section 4.2].
7. Deep link: `xcrun simctl openurl <UDID> myapp://x`. Logs: `xcrun simctl spawn <UDID> log stream` (add a `--predicate` filter later).
8. On the Mac, run every command above by hand once and fix `IOSCommands` where the real CLI differs; add the real outputs as fixtures.
9. Stretch (live view): ScreenCaptureKit `SCStream` of the Simulator window to `AVSampleBufferDisplayLayer`; needs Screen Recording and Accessibility permissions; show an onboarding screen. Reference: SimStream `e42485c`.
10. Delete `packages/devices/.build`.

## Expected result
iOS tab: boot, polled screenshot, tap, deep link, logs, install, launch on one simulator.

## Troubleshooting
- idb cannot reach companion: set `IDB_COMPANION` or run `idb connect <UDID>`.
- No frames from VideoToolbox in a VM: use software encode (SimStream note).
- Permission prompts missing: grant Screen Recording and Accessibility manually in System Settings.
- Notarization: Developer ID sign and `notarytool submit` (ADR 0001).

## Definition of Done
- Unit tests pass
- Manual DoD on one simulator: boot, screenshot, inject, openUrl, startLogStream
- Real simctl fixture replaces the synthetic one
