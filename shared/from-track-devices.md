# from-track-devices (W5: Android ADB/scrcpy + iOS simctl/IDB)

Pinned: scrcpy c939183a (v5.0.1, 2026-11-19, Apache-2.0); emulator 36.5.11.0; emulator_controller.proto 2d138df; idb/FBControlCore 50f9342 (MIT); SimStream e42485c.

## Key findings (one line each)
- scrcpy streams RAW H.264 (not WebRTC) over an adb tunnel; MediaCodec+surface (COLOR_FormatSurface) on device, h264 default 8 Mbps, zero buffering, 35~70ms (README:28, SurfaceEncoder.java:316, video.md:272).
- scrcpy server = /data/local/tmp/scrcpy-server.jar pushed via adb, run as `CLASSPATH=... app_process / com.genymobile.scrcpy.Server` (server.c:21,222); captures screen via MediaProjection + createVirtualDisplay (ScreenCapture.java:133).
- scrcpy input injected server-side via Android InputManager (MotionEvent/KeyEvent), NOT `adb shell input` (Controller.java:443,470,512).
- scrcpy tunnel: `adb reverse` first, fallback `adb forward` localabstract, default port 27183 (adb_tunnel.c:88-104).
- Android emulator has a gRPC control service OFF by default; enable `-grpc <port>`, JWT on by default; WebRTC media via `-turncfg` (TURN), `-dump-audio`.
- Emulator gRPC EmulatorController: streamScreenshot:323, streamAudio:332, streamLogcat:374, streamNotification:479, sendKey:172, sendTouch:180, sendMouse:188, sendFingerprint:159, getScreenshot:300.
- Headless emulator flags: -no-window -no-audio -no-boot-anim -memory -cores -accel -gpu -read-only -snapshot.
- iOS: `simctl io booted recordVideo --codec h264 --mask ignored [--display internal|external] <file>` (SIGINT to stop); `simctl io booted screenshot <file>.png`; NO live-frame public API.
- IDB gives a real iOS stream: `idb video-stream` (H264) / `--format mjpeg --fps 30`; input via `idb ui tap/swipe/scroll/button/text/key/set-value/quiet`; companion daemon over socket/TCP/TLS + gRPC server.
- macOS-native live iOS frames = ScreenCaptureKit (SCStream) -> VTCompressionSession H.264 -> render; needs Screen Recording + Accessibility TCC; VideoToolbox fails on VMs (software fallback) (SimStream e42485c).
- Deep links iOS: `simctl openurl booted <url>`; permission grant: `simctl privacy booted grant all <bundle>`; push: `simctl push`.
- Distribution: notarization required for Developer ID (macOS 10.15+); simulator runtimes NOT redistributable, require Xcode (Apple SLA) [INFERENCE].

## Decisions (proposed to synthesis)
- Android MVP: use the emulator's native gRPC (streamScreenshot/streamLogcat/sendTouch) OR scrcpy; do NOT reinvent input — reuse adb/emulator. Recommend scrcpy for physical devices + emulator gRPC for headless CI/embedded.
- iOS MVP: screenshot-poll mirror (simctl io screenshot) for week 1; live streaming is M5 stretch (ScreenCaptureKit or idb video-stream).
- packages/devices must abstract both as one Device interface: boot, screenshot(frame), inject(input), stream(logs), openUrl(deep link), with Android=adb/emulator and iOS=simctl/idb adapters.
- ADR 5 (Android) and ADR 6 (iOS) should record these choices; ADR 1 (native SwiftUI) implies we can call simctl/emulator as subprocesses and capture windows natively.

## Terms
- adb tunnel: localabstract socket on device -> localhost TCP, carrying scrcpy stream.
- app_process: Android host entry to run a Java main() from a JAR without an APK.
- MediaProjection: Android API granting a virtual display/surface for capture.
- TCC: macOS permission database (Screen Recording, Accessibility).
- UDID: iOS simulator (NSUUID) / device identifier.
- idb_companion: per-target daemon that performs simulator ops for the idb CLI.

## Open questions for other tracks
- track-ide: confirm the Kotlin Multiplatform VSCode plugin's "run on Android/iOS" already shells out to gradle/emulator/simctl — that is the hook packages/devices should reuse, not duplicate.
- track-design: the devices panel (emulator) needs an Android tab AND an iOS tab; Android stream renders into an <img>/<video>/canvas (H.264/WebCodecs), iOS is a captured window or polled screenshot. Provide a shared placeholder contract.
- track-cost: emulator/gRPC streaming and screen capture burn CPU/GPU, not AI tokens; device streaming is a fixed local cost, keep it out of the AI cost meter (or show a separate "device" line).

## Contradictions with other tracks
- None. track-chat-b REPORT 1.6 (Claude Desktop's Android=screenrecord+input, no scrcpy; iOS=simctl recordVideo --codec h264) is CONSISTENT with this track's findings. Claude Desktop's iOS native live-frame binding stays [INFERENCE]/closed-source; we do not depend on it.
