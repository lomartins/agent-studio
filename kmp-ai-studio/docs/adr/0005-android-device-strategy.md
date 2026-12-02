# ADR 0005: Android device strategy

## Status
Accepted (W8 synthesis, 2026-12-02).

## Context
Android is the easy platform (track-devices section 7). Local toolchain observed on the research host: adb 1.0.41, scrcpy 5.0.1, emulator 36.5.11.0. scrcpy streams H.264 over an adb tunnel from an injected Java server and needs its own SDL window (`app/src/server.c:209-300`, `app/src/adb/adb_tunnel.c:88-104`; latency 35-70 ms per `README.md:28`, advertised, not measured by us). The emulator exposes a gRPC `EmulatorController` (`emulator_controller.proto` at `2d138df`) with `streamScreenshot`, `streamLogcat`, `sendTouch`, `sendKey`. Claude Desktop uses `adb exec-out screenrecord --output-format=h264 --bit-rate=4M` plus `adb input` for its Android driver (static read of app.asar 1.24012.9; conflict C4: no scrcpy, and the earlier "no Android pane" note is superseded).

## Decision
1. One `DeviceController` protocol shared with iOS. Android adapter `AndroidController` shells out through an injected `ProcessRunner`.
2. Week 1 (M4): headless AVD (`emulator -avd <name> -no-window -no-audio -no-boot-anim -grpc <port>`), `adb devices -l`, `exec-out screencap -p` polling, `adb shell input`, `am start -a android.intent.action.VIEW -d`, `logcat -v threadtime`, install, launch.
3. Live view for AVDs (M4 stretch): gRPC `streamScreenshot` on the `-grpc` port. Physical devices: `adb exec-out screenrecord` H.264 as the Claude Desktop reference does; scrcpy protocol only if latency demands it.
4. Do not depend on the scrcpy SDL window. Do not use `adb shell input` for latency-sensitive input once gRPC is available.
5. Frame source values in the UI state contract: `grpc`, `scrcpy`, `simctl-poll`, `screencapturekit` (track-design section 9). The contract has no value for an adb screencap poll; see Consequences.

## Considered alternatives
- scrcpy embedded: needs raw-stream handling of its private protocol; Apache-2.0 allows it, effort medium.
- WebRTC emulator path (`-turncfg`): targets browsers; unnecessary for a native app.
- Android Studio mirroring: not scriptable.

## Consequences
- Contract gap: no frame source for "adb screencap poll". Do not report `simctl-poll` for Android. M4 step 8 asks the design owner to add one (e.g. `adb-poll`); until then Android polling leaves `frame` nil. [UNVERIFIED contract gap]
- Headless emulator costs 2 vCPU and 2 GB RAM minimum (track-devices section 3.1).
- Emulator on the research host stayed `offline` (S-L6); troubleshooting in M4.

## Links to code and sources
- `packages/devices/Sources/DeviceKit/AndroidController.swift`, tests `DeviceKitTests`, spec `M4-android-devices.md`
- track-devices sections 2.1, 2.2, 3; track-chat-b section 1.6
