# M4: Android devices

**Depends on:** ADR 0005; Android SDK on the dev Mac

**Files touched:**
- `packages/devices/Sources/DeviceKit/AndroidController.swift`
- `packages/devices/Tests/DeviceKitTests/**`
- `app: Android device tab`

**Estimated effort:** 5 days (week-1 MVP: 2 days)

## Goal
Boot a headless AVD, see logs, polled screenshots, taps, deep links, install and launch from the app.

## Prerequisites
Android SDK with `emulator`, `platform-tools`, a system image. Commands from track-devices section 3.1 (verified on Linux; macOS not run).

## Steps
1. `sdkmanager "system-images;android-34;google_apis;arm64-v8a"` (use `x86_64` on Intel).
2. `avdmanager create avd -n dev -k "system-images;android-34;google_apis;arm64-v8a"`.
3. Boot headless: `emulator -avd dev -no-window -no-audio -no-boot-anim -gpu swiftshader_indirect -grpc 8554`. `AndroidCommands.emulator` builds the subset `-avd -no-window -no-audio -no-boot-anim -grpc`; add `-gpu swiftshader_indirect` via a new argument if the device is slow.
4. Wait for boot: `adb wait-for-device`, then poll `adb shell getprop sys.boot_completed` until it prints `1`.
5. Run `docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp -v "$PWD":/w -w /w/packages/devices swift:latest swift test 2>&1 | tail -40`. Expect `Executed 9 tests, with 0 failures`.
6. In the app create `SystemProcessRunner(toolPaths: ["adb": "<sdk>/platform-tools/adb", "emulator": "<sdk>/emulator/emulator"])` and `AndroidController(runner:)`.
7. Tab UI: device list from `list()`; Boot, Shutdown; a 1 fps timer calling `screenshot(id)` and showing the PNG; click maps to `inject(.tap)` after scaling image coordinates to device pixels (`adb shell wm size`).
8. Frame state: publish `DeviceState(state: .streaming, frame: ...)`. The contract has no Android polling source; ask the design owner to add one (ADR 0005). Until then leave `frame` nil.
9. Replace the synthetic fixture `adb-devices-l.txt` with real output: `adb devices -l > packages/devices/Tests/DeviceKitTests/Fixtures/adb-devices-l.txt` on a machine with a device, and re-run step 5.
10. Stretch: gRPC `streamScreenshot` from `emulator_controller.proto` (`2d138df`) on port 8554; physical devices: `adb exec-out screenrecord --output-format=h264 --bit-rate=4M`.

## Expected result
Android tab: boot, logs (`logcat -v threadtime`), screenshot refresh, tap, deep link (`am start -a android.intent.action.VIEW -d <url>`), install, launch work on one AVD.

## Troubleshooting
- Emulator stuck `offline` (seen on the research host): `adb kill-server && adb start-server`; check for stale `emulator` processes; `-wipe-data` for a corrupted AVD.
- gRPC port not listening: the port is taken or `-grpc` is missing; check emulator console output.
- Text with spaces: `input text` needs `%s`; handled by `escapeInputText`.

## Definition of Done
- Unit tests pass
- Manual DoD on one AVD: boot, screenshot, install, launch, openUrl, startLogStream
- Real adb fixture replaces the synthetic one
