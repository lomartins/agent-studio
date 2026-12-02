# W5 — Embedding Android and iOS devices in a macOS-native KMP IDE

Track: `track-devices` · Author: W5 · Date: 2026-12-02
Scope: reverse-engineer the practical paths to mirror and control Android (emulator + physical) and iOS (Simulator) inside a native macOS app, and produce a junior-executable MVP plan.

Evidence standard: every claim carries `path:line` (cloned code / local CLI output) or a source id `S-n` (see `sources.md`). Inference is tagged `[INFERENCE]` with a validation command.

---

## 1. Method and versions

Local toolchain (executed on the research Linux host, 2026-12-02):

```
adb        1.0.41 (37.0.0-14910828)   /home/lomartins/Android/Sdk/platform-tools/adb
scrcpy     5.0.1                      /usr/bin/scrcpy
emulator   36.5.11.0 (build 15261927) /home/lomartins/Android/Sdk/emulator/emulator
java       OpenJDK 17.0.21.1
```

`simctl` is macOS-only and was NOT run locally; its behaviour is cited from Apple's archive docs and cross-checked against the Claude Desktop static read in `track-chat-b/REPORT.md` (S-50). scrcpy was cloned at commit `c939183a7cdca4599cee337e60bc0e147b6c9828` (2026-11-19, v5.0.1) and reverse-engineered. The emulator gRPC surface is cited from `emulator_controller.proto` (commit `2d138df`, 2026-06-28). iOS streaming is cross-checked against the SimStream reference implementation (commit `e42485c`, 2026-05-23).

One hard environment fact that shapes the whole recommendation: **there is no public Apple API to host the iOS Simulator's view inside a third-party window.** Every viable iOS path is either (a) a file-based capture via `simctl`, (b) a window capture via ScreenCaptureKit, or (c) an IDB stream. This asymmetry is why Android is easy and iOS is medium-to-hard to embed natively.

---

## 2. Architecture maps

### 2.1 scrcpy (cloned, v5.0.1, Apache-2.0)

Pruned directory tree (purpose per directory):

```
scrcpy/
  app/            C client: decode + render + input; talks adb, runs the server
    src/adb/      adb subprocess wrapper (push, forward, reverse, tunnel)
    src/uhid/     USB-HID keyboard/mouse/gamepad injection (OTG path)
    src/util/     logging, ticks, timeouts, string helpers
  server/         Java server injected into the device (app_process)
    src/.../scrcpy/
      audio/      AudioCapture, AudioEncoder (playback + mic sources)
      control/    ControlChannel, Controller (inject touch/key/text)
      display/    DisplayInfo, DisplayMonitor (rotation, resize)
      video/      SurfaceEncoder, ScreenCapture, CameraCapture, VideoCodec
      wrappers/   thin reflection wrappers over hidden Android APIs
      device/     Device, Streamer (byte-stream sinks)
      Server.java entry point
  doc/            connection.md, video.md, tunnels.md, control.md, audio.md
  release/        packaging scripts (verify-release.sh, etc.)
  config/         checkstyle
```

Entry points:
- App: `app/src/main.c` (SDL event loop + composition in `scrcpy.c`).
- Server: `server/src/main/java/com/genymobile/scrcpy/Server.java` (run as `app_process`).

Top cross-module imports (verbatim, from the cloned tree):

```
server/.../Server.java, Controller.java, SurfaceEncoder.java (most-imported, sorted):
  3 com.genymobile.scrcpy.util.Ln
  3 com.genymobile.scrcpy.util.LogUtils
  2 com.genymobile.scrcpy.video.{SurfaceCapture,NewDisplayCapture,CameraCapture,VideoSource}
  2 com.genymobile.scrcpy.device.{Device,Streamer}
  2 com.genymobile.scrcpy.Options
  2 com.genymobile.scrcpy.wrappers.{ServiceManager,InputManager}   <- hidden-API access
  2 com.genymobile.scrcpy.AsyncProcessor
  2 com.genymobile.scrcpy.model.Size
app/src/scrcpy.c composition root (verbatim include list):
  #include "audio_player.h" "controller.h" "decoder.h" "demuxer.h" "events.h"
  #include "file_pusher.h" "hwdec.h" "keyboard_sdk.h" "mouse_sdk.h" "recorder.h"
  #include "screen.h" "sdl_hints.h" "server.h"
  #include "uhid/{gamepad,keyboard,mouse}_uhid.h"
  #include "video_regulator.h"
```

Dependency shape: `app -> adb (subprocess) -> device server (localabstract socket)`, and inside the app `scrcpy.c` wires `server -> receiver -> demuxer -> decoder -> screen` plus `controller -> input`. The server module is pushed to the device and has no compile-time dependency on the app; they meet only over the adb-tunneled socket. This split is exactly what our `packages/devices` should copy: a host-side controller plus a small injected remote agent.

Build/packaging path: Gradle builds the server JAR (`server/build.gradle`), it is embedded into the app binary as a resource, then pushed to `/data/local/tmp` at runtime (`app/src/server.c:57 push_server`, `:21 SC_DEVICE_SERVER_PATH`). `release/verify-release.sh` reproduces the release artifact. Relevance: our repo should ship a pinned scrcpy (or its server JAR) as a bundled resource, not require a system install.

### 2.2 Android emulator (36.5.11.0, AOSP)

The emulator is QEMU-derived (`emulator -version`: "a derivative of the QEMU CPU emulator"). Two control surfaces matter:

- Console/ADB: the classic `adb` transport + the telnet console (`-report-console`).
- gRPC bridge: `EmulatorController` service, OFF by default, enabled with `-grpc <port>`.

`emulator_controller.proto` service (verbatim RPC surface, from the proto, source S-21):

```
service EmulatorController {
  rpc streamScreenshot(ImageFormat) returns (stream Image)        // :323
  rpc getScreenshot(ImageFormat) returns (Image)                  // :300
  rpc streamAudio(AudioFormat) returns (stream AudioPacket)       // :332
  rpc streamLogcat(LogMessage) returns (stream LogMessage)        // :374
  rpc streamNotification(google.protobuf.Empty) returns (stream Notification) // :479
  rpc sendKey(KeyboardEvent) returns (google.protobuf.Empty)      // :172
  rpc sendTouch(TouchEvent) returns (google.protobuf.Empty)       // :180
  rpc sendMouse(MouseEvent) returns (google.protobuf.Empty)       // :188
  rpc sendFingerprint(Fingerprint) returns (google.protobuf.Empty) // :159
  rpc setBattery(BatteryState) returns (google.protobuf.Empty)    // :118
  rpc setGps(GpsState) returns (google.protobuf.Empty)            // :136
  rpc streamClipboard(google.protobuf.Empty) returns (stream ClipData) // :111
  rpc getDisplayMode(google.protobuf.Empty) returns (DisplayMode) // :548
  ...
}
```

Entry point: `emulator -avd <name> -grpc <port> ...`. Build/packaging: AOSP `external/qemu`; distributed via the Android SDK emulator package. WebRTC media uses `-turncfg` (TURN config command) and `-dump-audio` (S-L4); gRPC auth is JWT by default, or token, or TLS via `-grpc-tls-key/cer/ca`.

Relevance: the emulator's gRPC bridge is the cleanest embedded-Android path — one authenticated gRPC connection gives screenshot, logcat, audio, input, battery/GPS in a single protocol, no scrcpy, no window.

### 2.3 iOS tooling (simctl + IDB + ScreenCaptureKit)

```
CoreSimulator (private framework, no public SDK for view hosting)
  simctl (CLI, xcrun)   boot/shutdown/erase/list/io screenshot/recordVideo/openurl/privacy/push/status_bar/keychain
  idb_companion (daemon)  FBControlCore -> CoreSimulator; gRPC server + notify; per-target
    idb (Python CLI)      boot/create/clone/launch/terminate/screenshot/video/video-stream/ui/debugserver/dap
ScreenCaptureKit (macOS 12.3+)  SCStream -> CVPixelBuffer (capture Simulator.app window)
  VideoToolbox              VTCompressionSession -> H.264
```

Entry points: `xcrun simctl ...` and `idb ...`; companion auto-spawned by `idb` or started as `idb_companion --udid <UDID>` / `--notify`. No build path of our own — these are preinstalled (Xcode) or Homebrew-installed (`brew tap facebook/fb && brew install idb-companion`; `pip3 install fb-idb`).

---

## 3. Android deep dive

### 3.1 Headless AVD emulator + ADB

Prerequisites: Android SDK (`emulator`, `platform-tools`, a system image), a created AVD (`avdmanager create avd`), and hardware acceleration. On Linux/macOS acceleration is KVM/Hypervisor.framework; on Apple Silicon the arm64 system images run natively. The local host already has an AVD (`owo_dev`) but the running emulator was in `offline` state during this run (S-L6).

Exact commands (flag reference verified locally, S-L4):

```
sdkmanager "system-images;android-34;google_apis;arm64-v8a"
avdmanager create avd -n dev -k "system-images;android-34;google_apis;arm64-v8a"
emulator -avd dev -no-window -no-audio -no-boot-anim -gpu swiftshader_indirect \
         -memory 2048 -cores 2 -grpc 8554
adb wait-for-device
adb shell getprop sys.boot_completed          # poll until "1"
```

Headless flags that matter for embedding (all from `emulator -help`, S-L4): `-no-window` (no Qt UI), `-no-audio`, `-no-boot-anim`, `-gpu swiftshader_indirect` (software GPU, reliable in headless/CI), `-memory`/`-cores` (resource cap), `-accel off|on|auto`, `-read-only` (multiple instances), `-snapshot`/`-no-snapshot` (boot cache), `-grpc <port>`.

Expected CPU/RAM: a headless AVD is the dominant cost — 2 vCPU + 2 GB RAM is the practical floor for a responsive device; 4 GB is comfortable. GPU mode is the biggest lever: `swiftshader_indirect` (software) avoids a window but costs CPU; `-gpu host` is faster on a desktop with a window. Boot from snapshot is ~5-10 s vs 30-60 s cold.

### 3.2 scrcpy — the physical-device / windowed path

What it is (code-verified): scrcpy is **not WebRTC**. It pushes a Java server to the device and streams raw H.264 over an adb tunnel.

End-to-end flow (structure + behaviour, from source):

1. Push + launch server (app side):
   - `push_server` -> `adb push server.jar /data/local/tmp/scrcpy-server.jar` (`app/src/server.c:21,57,67`).
   - `execute_server` builds `CLASSPATH=/data/local/tmp/scrcpy-server.jar app_process / com.genymobile.scrcpy.Server ...` and runs it over `adb shell` (`app/src/server.c:209-300`).
   - Side effect: a Java process runs on-device under the shell UID; it does **not** install an APK.
2. Capture: `ScreenCapture` obtains a `MediaProjection`-backed surface via `DisplayManager.createVirtualDisplay("scrcpy", w, h, displayId, surface)` (`ScreenCapture.java:133-134`). `SurfaceEncoder` configures `MediaCodec` with `KEY_COLOR_FORMAT = COLOR_FormatSurface` and `createInputSurface()` (`SurfaceEncoder.java:316,128`) — frames go GPU-to-encoder with no readback.
3. Encode: H.264 by default (`doc/video.md:81`), default bit rate 8 Mbps (`:47`), no buffering (`:272`). Alternatives h265/av1/vp8/vp9 (`:82-89`); H264 chosen for latency (`:92`).
4. Transport: raw stream over a localabstract socket. The tunnel tries `adb reverse` first, falls back to `adb forward` (`app/src/adb/adb_tunnel.c:88-104`); forward maps `tcp:<local>` to `localabstract:scrcpy_<serial>` (`adb.c:249-257`). Default forward port 27183 (`doc/tunnels.md:44`).
5. Decode + render: client demuxes and decodes with hardware decode; on macOS that is `--hwdec=videotoolbox` (`doc/video.md:129`). Rendered with SDL.
6. Input (reverse direction): client sends control messages -> `Controller` injects via the Android `InputManager` wrapper as `MotionEvent`/`KeyEvent` (`Controller.java:512 injectTouch`, `:443 injectKeycode`, `:470 injectText`) — server-side injection, NOT `adb shell input`.

Latency: **35-70 ms** advertised (`README.md:28`, PR #646). Audio default codec opus, optional (`--help`). Recording: `--record=file.mkv` (mkv/mp4/m4a/mka/opus/aac/flac/wav). Wireless: `scrcpy --tcpip` auto-enables adb-over-TCP/IP (`doc/connection.md:56-119`).

What to copy: the **host-controller + injected-server split**, the surface-based zero-copy encode, and the adb tunnel (single socket carrying everything). What to avoid for our product: scrcpy requires its own window (SDL); for an embedded panel we want the raw stream, not a window. Two clean ways to get that:
- Launch scrcpy in a hidden window and capture its window (wasteful).
- Skip scrcpy and use the emulator gRPC `streamScreenshot` / `streamAudio`, or `adb exec-out screenrecord` for physical devices.

### 3.3 Emulator gRPC / WebRTC — the recommended embedded path

The emulator's `EmulatorController` gRPC service is a single, authenticated control plane for headless use. `streamScreenshot` returns a server-streaming `Image` (H.264/PNG/other via `ImageFormat`); `streamAudio` streams `AudioPacket`; `streamLogcat` streams `LogMessage`; `streamNotification` delivers boot state; `sendTouch/sendKey/sendMouse/sendFingerprint` inject input (`emulator_controller.proto:323,332,374,479,172,180,188,159`).

For a live H.264 frame stream to a web surface, the emulator also has a native WebRTC path: `-turncfg` supplies TURN config for the WebRTC connection and `-dump-audio` dumps audio for it (S-L4). This is what Android Studio "Device Streaming" and the `android-emulator-webrtc` repo (S-23) use.

Auth (all from `-help`, S-L4): gRPC is off unless `-grpc <port>`; JWT is the default (`-grpc-use-jwt`), `-grpc-use-token` uses the console token, `-grpc-tls-key/cer/ca` enable TLS. A local, single-user app can use JWT or even the console token; a multi-tenant/remote app needs the token flow.

Logcat capture: `adb logcat` (transport) or gRPC `streamLogcat` (no adb dependency). For our app, prefer gRPC `streamLogcat` so the whole device feature rides one connection.

### 3.4 Physical Android devices (USB / WiFi)

- USB: `adb devices` auto-detects; scrcpy `--serial`/`-d` selects it (`doc/connection.md:5-21`).
- WiFi: `adb tcpip 5555` then `adb connect <ip>:5555`, or Android 11+ wireless debugging (`doc/connection.md:100-119`).
- The Claude Desktop reference uses `adb exec-out screenrecord --output-format=h264 --bit-rate=4M` (streaming H.264 to stdout) + `screencap -p` + `adb input tap|swipe|motionevent` for physical/emulator devices and rejects physical devices for some flows (S-50, track-chat-b 1.6). That is the fallback if we cannot use scrcpy's window.

---

## 4. iOS deep dive

### 4.1 simctl — the baseline (file capture + control)

All commands below are `xcrun simctl`. Booting and identity:

```
xcrun simctl list --json          # devices, runtimes, pairs
xcrun simctl boot <UDID>          # or "booted"
xcrun simctl bootstatus <UDID> -b # block until booted
xcrun simctl shutdown <UDID>
xcrun simctl erase <UDID>
```

Frame capture (file-based, not a stream — Apple archive doc S-30; S-31):

```
xcrun simctl io booted screenshot shot.png
xcrun simctl io booted recordVideo --codec h264 --mask ignored out.mp4   # Ctrl-C to stop
xcrun simctl io booted recordVideo --display external ext.mp4             # external display
```

Deep links, permissions, push (S-31):

```
xcrun simctl openurl booted "myapp://route"            # deep link
xcrun simctl privacy booted grant all com.acme.app     # grant/revoke/reset
xcrun simctl push booted com.acme.app payload.json
xcrun simctl status_bar booted override --time 07:00 --batteryLevel 100
xcrun simctl keychain booted add-root-cert myCert.cer
xcrun simctl addmedia booted pic.jpg
```

The critical limitation: `recordVideo` writes a **file** and is terminated by SIGINT. It is not a long-lived frame stream. `[INFERENCE]` it may accept `-` for stdout (validate: `xcrun simctl io booted recordVideo --codec h264 - | ffprobe -`); Apple documents only a file target.

### 4.2 IDB — the automation + streaming layer (S-33, S-34)

IDB is a thin CLI over a per-target `idb_companion` daemon. It gives what `simctl` lacks: real H.264/MJPEG streaming and structured UI automation.

Streaming (verbatim from `fbidb.io/idb/commands`):

```
idb screenshot OUTPUT_PNG          # or "idb screenshot -" (stdout)
idb video OUTPUT_MP4               # file
idb video-stream OUTPUT_FILE       # Stream H264 to a file
idb video-stream --format mjpeg --fps 30   # MJPEG to stdout
```

UI automation (structured, reads accessibility tree + synthesizes HID):

```
idb ui describe-all                # accessibility snapshot
idb ui tap X Y | idb ui tap MARKER
idb ui swipe X1 Y1 X2 Y2
idb ui scroll down
idb ui button HOME                 # HOME/LOCK/SIDE_BUTTON/SIRI/...
idb ui text "some text"
idb ui key 4
idb ui set-value MARKER --value VALUE
idb ui quiet 30                    # wait up to 30 s for UI to settle
```

Lifecycle + debug: `idb boot/create/clone/erase/delete <UDID>`, `idb launch/terminate/install`, `idb debugserver start <bundle>` (then `lldb`), `idb dap <pkg>` (Debug Adapter Protocol over stdio — the hook our IDE needs for breakpoints) (S-34).

Architecture: `idb` (Python) addresses a companion via `IDB_COMPANION=localhost:<port>` or a unix socket, or auto-spawns one per UDID; the companion exposes a gRPC server and a notifier (`idb_companion --notify`). This is the cleanest programmatic seam for iOS in a macOS app: run one companion per simulator, talk gRPC.

### 4.3 Live frame streaming on macOS — ScreenCaptureKit (SimStream reference, S-40)

Because neither `simctl` nor IDB offers a first-party, low-latency "give me frames" API suitable for a smooth embedded preview, the practical native path is to capture the Simulator.app window with ScreenCaptureKit and encode with VideoToolbox. SimStream (S-40) is a working reference:

```
Pipeline (from SimStream README, commit e42485c):
  SCStream CVPixelBuffer
    -> VTCompressionSession (H.264 Baseline, low-latency rate control,
       MaxFrameDelayCount=0, MTU-sized slices)
    -> Annex-B over WebSocket
    -> browser VideoDecoder (prefer-hardware, optimizeForLatency)
    -> canvas.drawImage
Binary frame: [1 byte key flag][8 bytes pts µs BE][Annex-B]
```

For a native SwiftUI app we do not need the WebSocket hop: capture `SCStream` -> `VTCompressionSession` -> feed `AVSampleBufferDisplayLayer` (or `VideoToolbox` decode then draw). SimStream's constraints still apply verbatim:

- macOS permissions: **Screen Recording** (to capture the window) and **Accessibility** (to locate the device-screen rect inside the Simulator window and map touches). Both are TCC-gated, user-granted, not silently grantable (S-40).
- On macOS VMs, VideoToolbox may create an H.264 session but never deliver frames (`kVTVideoEncoderNotAvailableNowErr`); fall back to software H.264 (`SIMULATOR_STREAM_PREFER_SOFTWARE_ENCODER=1`) (S-40).
- Touch is forwarded to `idb_companion` over a gRPC bridge, because ScreenCaptureKit only captures; it does not inject.

This is the "medium difficulty" iOS path and the honest MVP ceiling for a junior.

---

## 5. Alternatives without native embedding

Three lower-effort fallbacks, in increasing fidelity:

1. Mirrored window (macOS only, zero code): launch the Simulator normally, let it float; the user drags it next to our app. No capture, no input forwarding, but zero permission surface. Good as a day-0 escape hatch.
2. Polled screenshots: `simctl io booted screenshot` (or `idb screenshot -`) on a timer into an `<img>`. 1-3 fps, cheap, works headless and sandboxed. Input via `idb ui tap`. This is the week-1 MVP (see §8).
3. Remote/physical device: `adb` over USB/WiFi for Android (§3.4); for iOS physical devices there is no sanctioned live-mirror API comparable to scrcpy — IDB targets devices for app install/launch/tests/logs but live screen mirroring of a physical iOS device requires Apple's own tools (QuickTime, or Xcode's Devices window) and is effectively out of scope for a third-party IDE [INFERENCE: confirm current idb physical-device screenshot support before relying on it].

---

## 6. Cross-cutting requirements (per approach)

| Axis | Android emulator (gRPC) | Android physical (scrcpy/ADB) | iOS Simulator (simctl) | iOS Simulator (IDB) | iOS Simulator (ScreenCaptureKit) |
|---|---|---|---|---|---|
| Prerequisites | SDK, AVD, `-grpc` | SDK + adb, device | Xcode + a runtime | Xcode + `brew install idb-companion` + `pip3 install fb-idb` | macOS 12.3+, Xcode, Screen Recording + Accessibility |
| Capture command | `streamScreenshot` | `adb exec-out screenrecord --output-format=h264 --bit-rate=4M` / scrcpy | `simctl io booted screenshot` | `idb screenshot -` / `idb video-stream` | `SCStream` -> `VTCompressionSession` |
| Input command | `sendTouch/sendKey` | `adb input tap/swipe` / scrcpy ControlChannel | none (simctl has no touch) | `idb ui tap/swipe/text/key` | capture only; forward to `idb_companion` |
| Latency | low (gRPC stream) | scrcpy 35-70 ms | ~1-3 fps poll | low (H264 stream) | low (hardware H.264) |
| CPU/RAM | 2-4 GB + 2 vCPU for the VM | low (device does the work) | Simulator.app ~1-2 GB | + companion (~50-150 MB) | + VT encode (GPU or CPU fallback) |
| macOS permissions | none | none | none | none (CLI) | Screen Recording + Accessibility |
| Audio | `streamAudio` | scrcpy opus/aac | recordVideo only | recordVideo | in-window capture (mic optional) |
| Deep link | `adb shell am start -a VIEW -d <url>` | same | `simctl openurl booted <url>` | same | same |
| Notarization/sandbox | unaffected | unaffected | unaffected | unaffected | needs entitlements; notarize for distribution |

Notarization/sandbox notes: the app must be Developer ID-signed + notarized to distribute outside the App Store (S-41, macOS 10.15+). Screen Recording and Accessibility cannot be granted by the app itself; request them via the standard TCC prompt. If the app targets the Mac App Store, App Sandbox is mandatory and ScreenCaptureKit requires the Screen Recording entitlement; Accessibility-driven input synthesis is generally incompatible with App Sandbox, so input forwarding should go through `idb_companion` (a separate process) rather than our own accessibility calls [INFERENCE: validate Accessibility + App Sandbox interaction on a sandboxed build].

---

## 7. Difficulty matrix

| Task | Difficulty | Notes |
|---|---|---|
| Android headless emulator boot + `adb logcat` + install APK + `am start` | Easy | pure subprocess, no permissions |
| Android emulator gRPC screenshot/logcat/input | Easy-Medium | one gRPC client; JWT/token auth |
| Android live video (H.264) into a web/native view | Medium | gRPC `streamScreenshot` or WebRTC; decode + render |
| Android physical device via scrcpy window | Easy (window) / Medium (embed stream) | scrcpy is a separate window; embedding needs the raw stream |
| iOS boot/erase/install/launch/openurl/privacy via simctl | Easy | pure subprocess |
| iOS screenshot polling into a panel | Easy | `simctl io screenshot` loop |
| iOS structured UI automation + input | Medium | `idb ui *` (needs companion) |
| iOS live H.264 streaming | Medium | `idb video-stream` or ScreenCaptureKit |
| iOS smooth in-app preview (window capture + touch mapping) | Medium-Hard | Screen Recording + Accessibility + coordinate mapping |
| iOS physical device live mirror | Near impossible (third-party) | no sanctioned public API |
| Redistributing iOS Simulator runtimes / running without Xcode | Impossible (license) | see §7.1 |

### 7.1 Apple legal blockers and workarounds

- Simulator requires Xcode and its runtimes; runtimes live under `/Applications/Xcode.app/.../CoreSimulator/Profiles/Runtimes` (S-31 JSON) and are not redistributable. Workaround: require Xcode + the desired runtime (document as a prerequisite), and download runtimes via `xcodebuild -downloadPlatform iOS`. `[INFERENCE]` validate against the current Xcode SLA.
- Apple Silicon runs iOS Simulator natively; x86_64 iOS runtimes are not usable on Apple Silicon [INFERENCE: validate on an Apple Silicon host; the runtime must match host arch].
- Screen Recording + Accessibility are user-granted; there is no silent grant (S-40). Workaround: first-run onboarding that walks the user through the two prompts; on VMs force software encode.
- Notarization is required for Developer ID distribution (S-41). Workaround: sign + notarize in CI with `notarytool submit`.

---

## 8. Final recommendation — MVP a junior can ship in 1 week

Principle: **do not build a frame pipeline in week 1.** Ship control + logs + polled screenshots first; treat live 30-60 fps streaming as a later milestone (M4/M5 stretch). Both platforms share one interface so the UI never cares which backend is active.

### packages/devices interface (the only new code)

```
Device { id, name, platform: "android" | "ios", status }
DeviceController {
  list(), boot(id), shutdown(id), isBooted(id) -> bool
  screenshot(id) -> PNG bytes            // Android: gRPC getScreenshot / adb screencap; iOS: simctl io screenshot
  inject(id, event: tap|swipe|text|key)  // Android: gRPC sendTouch/sendKey; iOS: idb ui tap/swipe/text
  openUrl(id, url)                        // Android: am start -a VIEW -d; iOS: simctl openurl
  startLogStream(id, onLine) -> cancel    // Android: streamLogcat / adb logcat; iOS: simctl spawn log stream
  install(id, apkOrApp), launch(id, bundleIdOrActivity)
}
```

### Week-1 plan (numbered, junior-executable)

Android (days 1-2):
1. `sdkmanager "system-images;android-34;google_apis;arm64-v8a"` then `avdmanager create avd -n dev -k ...`.
2. Boot headless: `emulator -avd dev -no-window -no-audio -no-boot-anim -gpu swiftshader_indirect -grpc 8554`.
3. Wait: `adb wait-for-device && adb shell getprop sys.boot_completed` until `1`.
4. Screenshot: `adb exec-out screencap -p > shot.png` (day-1 path; gRPC is day-2 polish).
5. Logs: `adb logcat` piped into the panel.
6. Install/launch: `adb install app.apk` + `adb shell am start -n pkg/.MainActivity`.
7. Input: `adb shell input tap X Y` and `input swipe` (day-1) or gRPC `sendTouch` (day-2).

Expected result: the Android tab boots an emulator, shows logs, a polled screenshot updates, taps and deep links work. DoD: `boot`, `screenshot`, `install`, `launch`, `openUrl`, `startLogStream` pass on one AVD; a `curl`/gRPC smoke test against `:8554` returns a screenshot.

iOS (days 3-5):
1. Prereq: Xcode + a runtime (`xcodebuild -downloadPlatform iOS` if needed); `brew tap facebook/fb && brew install idb-companion && pip3 install fb-idb`.
2. List: `xcrun simctl list --json`; pick a device UDID.
3. Boot: `xcrun simctl boot <UDID>` then `xcrun simctl bootstatus <UDID> -b`.
4. Screenshot poll: `xcrun simctl io booted screenshot shot.png` into the panel (1-2 fps timer).
5. Input: `idb ui tap X Y` / `idb ui text "..."` (companion auto-spawns).
6. Deep link: `xcrun simctl openurl booted "myapp://x"`.
7. Logs: `xcrun simctl spawn booted log stream --predicate 'processImagePath CONTAINS "myapp"'`.

Expected result: the iOS tab boots a simulator, shows a polled screenshot, taps and deep links work. DoD: `boot`, `screenshot`, `inject`, `openUrl`, `startLogStream` pass on one simulator. Live streaming (ScreenCaptureKit or `idb video-stream`) is explicitly out of week-1 scope and lands in M5.

### Troubleshooting
- Emulator stuck `offline` (observed locally, S-L6): `adb kill-server && adb start-server`; confirm no stale `emulator` process; add `-wipe-data` for a corrupted AVD.
- gRPC "port not available on startup" (S-L4): the port is taken or `-grpc` missing; the service silently does not start — check the emulator console output.
- VideoToolbox no frames on VM: set software encoder (S-40).
- `idb` can't reach companion: pass `IDB_COMPANION` explicitly or `idb connect <UDID>`.
- Screen Recording/Accessibility prompts missing: open System Settings and grant manually (S-40).

---

## 9. Copy / adapt / avoid

- Copy from scrcpy: the host-controller + injected-server split; surface-based MediaCodec capture (zero readback); single adb-tunnel socket; reverse-first/forward-fallback.
- Copy from emulator gRPC: one authenticated RPC surface for screenshot + logcat + audio + input + device state; use it for the embedded Android panel.
- Copy from IDB: companion-as-daemon architecture and the structured `ui` automation vocabulary; `idb dap` as the iOS debugger seam.
- Adapt: ScreenCaptureKit + VideoToolbox for iOS live frames (native AVSampleBufferDisplayLayer, drop the WebSocket); polled screenshots as the degraded mode.
- Avoid: depending on scrcpy's SDL window (need the raw stream); assuming a public iOS view-embedding API (none exists); shipping simulator runtimes (license); using `adb shell input` for anything latency-sensitive (prefer server-side `InputManager` injection or gRPC `sendTouch`).
