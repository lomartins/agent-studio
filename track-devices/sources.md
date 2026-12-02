# track-devices — Sources

All sources verified 2026-12-02 unless noted. Primary sources (code/CLI output) first, web second.

## Local tool output (executed on the Linux research host)
- S-L1  `adb version`  -> Android Debug Bridge 1.0.41, Version 37.0.0-14910828 (path /home/lomartins/Android/Sdk/platform-tools/adb)
- S-L2  `scrcpy --version` -> 5.0.1 <https://github.com/Genymobile/scrcpy>
- S-L3  `emulator -version` -> Android emulator version 36.5.11.0 (build_id 15261927)
- S-L4  `emulator -help` / `-help-all` -> gRPC/WebRTC/headless flag reference (captured; see findings A7-A10)
- S-L5  `scrcpy --help` -> codec/audio/tunnel flag reference (captured; see findings A5-A6)
- S-L6  `ls ~/.android/avd` -> one AVD present (`owo_dev`); `adb devices -l` -> emulator-5554 offline

## scrcpy (reverse-engineered, cloned 2026-12-02)
- S-1  Repo: https://github.com/Genymobile/scrcpy  Commit c939183a7cdca4599cee337e60bc0e147b6c9828 (2026-11-19), tag v5.0.1, language C (app) + Java (server), license Apache-2.0. Active.
- S-2  `README.md:28` low latency 35~70ms (PR #646)
- S-3  `app/src/server.c:21` SC_DEVICE_SERVER_PATH = "/data/local/tmp/scrcpy-server.jar"
- S-4  `app/src/server.c:209-300` execute_server (CLASSPATH + app_process command build)
- S-5  `app/src/adb/adb.c:249-297` sc_adb_forward (localabstract socket)
- S-6  `app/src/adb/adb_tunnel.c:88-104` reverse-first / forward-fallback
- S-7  `server/src/main/java/com/genymobile/scrcpy/video/SurfaceEncoder.java:312,316,128` MediaCodec + COLOR_FormatSurface
- S-8  `server/src/main/java/com/genymobile/scrcpy/video/ScreenCapture.java:133-134` createVirtualDisplay
- S-9  `server/src/main/java/com/genymobile/scrcpy/control/Controller.java:443,470,512` injectKeycode/injectText/injectTouch
- S-10 `doc/video.md:47,81,272` bitrate 8 Mbps, h264 default, no buffering
- S-11 `doc/connection.md:56-119` TCP/IP wireless, adb tcpip
- S-12 `doc/tunnels.md:44` default tunnel port 27183

## Android emulator
- S-20 Repo: https://android.googlesource.com/platform/external/qemu (AOSP), gRPC module android/android-grpc/android/emulation/control
- S-21 `emulator_controller.proto` https://github.com/google/android-emulator-webrtc/blob/master/proto/emulator_controller.proto (commit 2d138df, 2026-06-28). RPCs: getScreenshot:300, streamScreenshot:323, streamAudio:332, streamLogcat:374, streamNotification:479, sendKey:172, sendTouch:180, sendMouse:188, sendFingerprint:159, setBattery:118, setGps:136, streamClipboard:111, getDisplayMode:548.
- S-22 Emulator release notes (gRPC streaming `-grpc <port>`): https://developer.android.com/studio/releases/emulator
- S-23 WebRTC sample repo: https://github.com/google/android-emulator-webrtc

## iOS Simulator (simctl) and IDB
- S-30 Apple archive: "Interacting with Simulator" https://developer.apple.com/library/archive/documentation/IDEs/Conceptual/iOS_Simulator_Guide/InteractingwiththeiOSSimulator/InteractingwiththeiOSSimulator.html  (screenshot, recordVideo, `simctl io help`)
- S-31 Andy Ibanez, "Getting to know the Simulator better" (2020) https://www.andyibanez.com/posts/getting-to-know-the-simulator-better/  (boot/shutdown/erase/list --json, openurl, privacy grant/revoke/reset, push, status_bar override, keychain add-root-cert, addmedia, recordVideo --codec h264 --mask ignored --display external)
- S-32 dasdom.dev: `simctl io booted recordVideo --codec="h264"` https://dasdom.dev/record_video_of_simulator/
- S-33 IDB repo: https://github.com/meta/idb (FBControlCore, MIT; commit 50f93425ca152b32b9ad18b181d758d697c34f4b, 2026-11-10)
- S-34 IDB command reference: https://fbidb.io/idb/commands/  (screenshot, video, video-stream H264/mjpeg, ui describe-all/tap/swipe/scroll/button/text/key/set-value/quiet, debugserver start, dap, boot/create/clone/erase/delete, companion gRPC + notifier)

## macOS streaming / Apple limits (third-party reference implementation)
- S-40 SimStream repo: https://github.com/EliotAndres/SimStream  commit e42485cf8f277761a4c047be836894b363bf51a1 (2026-05-23), Swift. Pipeline SCStream -> VTCompressionSession H.264 -> WebSocket -> VideoDecoder; permissions Screen Recording + Accessibility; VideoToolbox VM failure + software fallback.
- S-41 Apple: Notarizing macOS software https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution

## Cross-track
- S-50 track-chat-b/REPORT.md section 1.6: Claude Desktop 1.24012.9 app.asar static read -> Android `adb exec-out screenrecord --output-format=h264 --bit-rate=4M`, `screencap -p`, `adb input tap|swipe|motionevent`, `emulator -avd`, no scrcpy; iOS `xcrun simctl boot` + `simctl io recordVideo --codec h264`.
