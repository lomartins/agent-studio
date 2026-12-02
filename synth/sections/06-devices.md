## 6. Android and iOS emulator specs plus difficulty matrix

Scope: how the app lists, boots, views and controls Android and iOS devices. Decisions: ADR 0005 (Android), ADR 0006 (iOS); specs M4, M5. Implementation: `kmp-ai-studio/packages/devices` (DeviceKit, 9 tests pass in Docker `swift:latest`, see final report). Pins: scrcpy `c939183a` (v5.0.1), emulator 36.5.11.0, `emulator_controller.proto` `2d138df`, idb `50f9342`, SimStream `e42485c`. Evidence tags: [MEASURED] observed on the research host (Linux); [INFERENCE] reasoning; [UNVERIFIED] needs the command shown. **No iOS command was run by any track: `simctl` is macOS only and the research host is Linux** (track-devices section 1). Every iOS row is therefore [UNVERIFIED] until M5 step 8.

### 6.1 Toolchain facts

[MEASURED] on the research host, 2026-12-02: adb 1.0.41 (37.0.0-14910828), scrcpy 5.0.1, emulator 36.5.11.0 (build 15261927), OpenJDK 17.0.21.1; AVD `owo_dev` present; `adb devices -l` showed `emulator-5554` as `offline` (track-devices S-L6). Hard fact for iOS: no public Apple API hosts the Simulator view in a third-party window (track-devices section 1); every path is file capture via simctl, ScreenCaptureKit window capture, or an idb stream.

### 6.2 Android approaches

| Approach | Prerequisites | Exact commands | Latency | CPU / RAM | Input | Audio | Deep link |
|---|---|---|---|---|---|---|---|
| A1 Headless AVD + adb | Android SDK (`emulator`, `platform-tools`, system image), AVD, acceleration (KVM on Linux, Hypervisor.framework on macOS; arm64 images on Apple Silicon) | `sdkmanager "system-images;android-34;google_apis;arm64-v8a"`; `avdmanager create avd -n dev -k "system-images;android-34;google_apis;arm64-v8a"`; `emulator -avd dev -no-window -no-audio -no-boot-anim -gpu swiftshader_indirect -memory 2048 -cores 2 -grpc 8554`; `adb wait-for-device`; `adb shell getprop sys.boot_completed` until `1`; `adb -s <serial> exec-out screencap -p` | poll: seconds-class per frame is not measured [UNVERIFIED: time `adb exec-out screencap -p > s.png` 20 times] | 2 vCPU + 2 GB floor, 4 GB comfortable (track-devices 3.1); snapshot boot ~5-10 s vs 30-60 s cold (track claim, not measured by us) | `adb -s <serial> shell input tap x y`, `input swipe x1 y1 x2 y2 [ms]`, `input text`, `input keyevent` | none in poll mode | `adb -s <serial> shell am start -a android.intent.action.VIEW -d <url>` |
| A2 Emulator gRPC (and WebRTC) | A1 plus `-grpc <port>`; JWT default (`-grpc-use-jwt`), `-grpc-use-token`, TLS flags (`-help`, S-L4) | `EmulatorController`: `streamScreenshot`, `streamAudio`, `streamLogcat`, `streamNotification`, `sendTouch`, `sendKey` (`emulator_controller.proto` `2d138df`). WebRTC: `-turncfg`, `-dump-audio` | low, streamed; number not measured | same VM cost | `sendTouch`, `sendKey`, no per-event process spawn | `streamAudio` | via adb |
| A3 scrcpy | `scrcpy` binary; device USB debugging | `scrcpy --serial <serial>`; wireless `scrcpy --tcpip` (`doc/connection.md:56-119`); internally `adb push server.jar /data/local/tmp/scrcpy-server.jar`, `CLASSPATH=... app_process / com.genymobile.scrcpy.Server` (`app/src/server.c:21,57,67,209-300`), tunnel `adb reverse` then `adb forward`, port 27183 (`adb_tunnel.c:88-104`, `doc/tunnels.md:44`) | 35-70 ms advertised (`README.md:28`), not measured by us | device encodes with MediaCodec surface input (`SurfaceEncoder.java:316,128`), default H.264 8 Mbps (`doc/video.md:47,81`); client decodes, macOS `--hwdec=videotoolbox` (`doc/video.md:129`) | server-side InputManager injection (`Controller.java:443,470,512`) | Opus optional | via adb |
| A4 `adb exec-out screenrecord` (Claude Desktop approach) | adb | `adb -s <serial> exec-out screenrecord --output-format=h264 --time-limit=86400 --bit-rate=4M --size=<WxH> -`; respawn when it exits 0 after >= 2 s (Claude Desktop `index.chunk-BxTLqf6I.js`@39266, static read of 1.24012.9, conflict C4) | not measured | low on host, device encodes | `adb shell input tap|swipe`, `input motionevent DOWN|UP|MOVE x y` | none | via adb |
| A5 Physical USB/WiFi | USB debugging on; WiFi: `adb tcpip 5555` then `adb connect <ip>:5555`, or Android 11+ wireless debugging (`doc/connection.md:100-119`) | `adb devices -l` | as A3/A4 | on-device | as A3/A4 | as A3 | via adb |

Notes: [SUPERSEDED] track-chat-b first note "Claude Desktop has no Android pane" is replaced by the code evidence of an Android driver (C4); Claude Desktop does not use scrcpy. TCC permissions, notarization and sandbox: none of A1-A5 needs a TCC permission; all need the app to spawn `adb`/`emulator`, which rules out the Mac App Store sandbox (ADR 0001, Developer ID + notarization). scrcpy is Apache-2.0 (track-devices 2.1); copy the architecture (injected server + single adb tunnel), not the SDL window.

### 6.3 iOS approaches (all [UNVERIFIED] on macOS)

| Approach | Prerequisites | Exact commands | Latency | CPU / RAM | TCC | Input | Audio | Deep link |
|---|---|---|---|---|---|---|---|---|
| I1 simctl screenshot poll | Xcode + runtime | `xcrun simctl list devices available -j`; `xcrun simctl boot <UDID>`; `xcrun simctl bootstatus <UDID> -b`; `xcrun simctl io <UDID> screenshot <path>` | ~1-3 fps (track claim) | Simulator.app ~1-2 GB | none | simctl has no touch; use idb | none | `xcrun simctl openurl <UDID> <url>` |
| I2 simctl recordVideo | same | `xcrun simctl io <UDID> recordVideo --codec h264 <file>` | file, not live | as I1 | none | via idb | recorded | same |
| I3 idb | I1 + `brew tap facebook/fb && brew install idb-companion && pip3 install fb-idb` (idb `50f9342`) | `idb screenshot -`; `idb video-stream`; `idb ui tap|swipe|text|button --udid <UDID> ...` | low (H.264 stream) | + companion ~50-150 MB (track estimate) | none (CLI) | `idb ui *` | via recordVideo | same |
| I4 ScreenCaptureKit window capture | macOS 12.3+, Xcode | `SCStream` of the Simulator window to `VTCompressionSession` (H.264 baseline, low-latency) to `AVSampleBufferDisplayLayer`; SimStream `e42485c` (WebSocket hop not needed natively) | low (hardware H.264) | + VT encode; VMs may need software encode (`SIMULATOR_STREAM_PREFER_SOFTWARE_ENCODER=1`) | **Screen Recording + Accessibility**, user-granted, no silent grant | capture only; forward touch to idb companion | window audio not required | same |
| I5 Mirrored window (zero code) | none | user drags Simulator beside the app | native | as I1 | none | native | native | native |
| I6 Physical iPhone | n/a | no sanctioned third-party live mirror; idb covers install/launch/logs only | n/a | n/a | n/a | n/a | n/a | n/a |

Logs: `xcrun simctl spawn <UDID> log stream` (DeviceKit builds it without a predicate; track-devices suggests `--predicate 'processImagePath CONTAINS "myapp"'`; track-ide gives `--predicate 'process == "iosApp"'`, UNVERIFIED on macOS). Notarization: the app is Developer ID signed and notarized (`notarytool submit`, S-41); I4 adds the Screen Recording usage description and cannot be sandboxed with simctl/idb spawning (ADR 0001).

### 6.4 Difficulty matrix

| Task | Difficulty | Basis |
|---|---|---|
| Android boot + logcat + install + `am start` | Easy | subprocess only |
| Android gRPC screenshot/logcat/input | Easy-Medium | one gRPC client, JWT/token |
| Android live H.264 into a native view | Medium | gRPC stream or screenrecord decode + render |
| Android physical via scrcpy window | Easy (window) / Medium (embedded stream) | scrcpy owns an SDL window |
| iOS boot/install/launch/openurl via simctl | Easy | subprocess only |
| iOS polled screenshots | Easy | timer + `simctl io screenshot` |
| iOS UI automation via idb | Medium | companion install |
| iOS live H.264 | Medium | idb video-stream or ScreenCaptureKit |
| iOS smooth preview with touch mapping | Medium-Hard | two TCC grants + coordinate mapping |
| iOS physical live mirror | Near impossible | no public API |
| Ship simulator runtimes / run without Xcode | Impossible | license |

### 6.5 Apple legal and platform blockers

| Blocker | Workaround |
|---|---|
| Simulator needs Xcode; runtimes are not redistributable | require Xcode, document `xcodebuild -downloadPlatform iOS` [INFERENCE: check the current Xcode license text] |
| Runtime architecture must match host on Apple Silicon | [INFERENCE] validate on an Apple Silicon Mac: `xcrun simctl list runtimes` |
| Screen Recording and Accessibility are user-granted | first-run onboarding; poll mode works without them |
| Developer ID distribution needs notarization | CI: `xcrun notarytool submit`, then staple (Coucou `scripts/release.sh` L93-131 as the reference flow, ADR 0001) |
| No public API to embed the Simulator view | ScreenCaptureKit capture or poll; mirrored window as escape hatch |

### 6.6 Final recommendation

Ship control, logs and polled screenshots on both platforms first, behind one `DeviceController` (DeviceKit implements it; UI never branches on platform). Then: Android live view through emulator gRPC for AVDs and `screenrecord` H.264 for physical devices; iOS live view through ScreenCaptureKit with idb input. Skip scrcpy's window. Mark iOS commands verified only after the manual run in M5 step 8.

State contract the UI consumes (track-design section 9, `DeviceState.swift`): `state` idle|booting|streaming|error; `frame.source` grpc|scrcpy|simctl-poll|screencapturekit. Gap: no value for Android adb polling (ADR 0005).

### 6.7 One-week junior MVP

Android (days 1-2): steps in spec M4 (create AVD, boot headless, wait for `sys.boot_completed`, screenshot via `exec-out screencap -p`, logcat, install, `am start`, `input tap`). DoD: boot, screenshot, install, launch, openUrl, startLogStream pass on one AVD.

iOS (days 3-5): steps in spec M5 (install Xcode runtime and idb, `simctl list/boot/bootstatus`, polled screenshot, `idb ui tap`, `simctl openurl`, `simctl spawn ... log stream`). DoD: boot, screenshot, inject, openUrl, startLogStream pass on one simulator. Days 6-7: unified panel, error states, replace synthetic fixtures with captured output.

Code delivered and tested here: `AndroidCommands` and `IOSCommands` argv builders, `AndroidParsing.parseDevices`, `IOSParsing.parseDevices`, `SystemProcessRunner`, state types. Fixtures `adb-devices-l.txt` and `simctl-list-devices.json` are synthetic (only the `emulator-5554 offline` line was observed, S-L6); the Android `exec-out screencap -p`, `input tap`, `am start`, `logcat -v threadtime` commands are cited from the track, not executed by DeviceKit tests (the fake runner asserts argv only).

### 6.8 Integration details a junior needs

**Process execution.** All commands go through `ProcessRunner`; `SystemProcessRunner` runs `argv[0]` through `toolPaths` (absolute path) or `/usr/bin/env`. A GUI app on macOS does not inherit the shell PATH, so pass absolute paths for `adb`, `emulator`, `xcrun` (`/usr/bin/xcrun`), and `idb`. `run` reads stdout before `waitUntilExit` to avoid a pipe-buffer deadlock on PNG output (a full-resolution screenshot exceeds the 64 KiB pipe buffer) [INFERENCE: standard pipe behavior; no test exercises a large payload]. `stream` returns a handle whose `cancel()` terminates the process; `LogStreamHandle.cancel()` wraps it.

**Error model.** Non-zero exit becomes `DeviceError.commandFailed(argv:exitCode:stderr:)`, tested with a fake runner. The UI shows the argv and stderr, because the most common failures (adb offline, idb missing, no runtime) are only diagnosable from them.

**Coordinates.** `adb shell input tap` takes device pixels; the preview image is scaled. Convert with the ratio `deviceWidth / imageViewWidth` using `adb shell wm size`. iOS `idb ui tap` takes points, not pixels [UNVERIFIED: confirm with `idb describe` on a booted simulator and compare against a 2x or 3x device].

**Boot sequencing.** Android: `boot(avdName)` only spawns the emulator; the caller polls `list()` until the serial reaches `device`, then polls `adb shell getprop sys.boot_completed` for `1`. iOS: `boot` returns after `simctl boot`; call `simctl bootstatus <UDID> -b` to block. DeviceKit does not hide this wait; M4/M5 put it in the view model.

**State machine.** `idle` -> `booting` (after `boot`) -> `streaming` (first frame or first successful poll) -> `error` (any `DeviceError`, with message) -> `idle` (after `shutdown`). `frame.source` is `simctl-poll` for I1, `screencapturekit` for I4, `grpc` for A2, `scrcpy` for A3.

**Resource budget.** One headless AVD (2 vCPU, 2 GB) plus one Simulator (1-2 GB) plus the app is a 6-8 GB working set before Gradle and Xcode builds [INFERENCE: sum of track estimates; measure with Activity Monitor]. Default policy: boot at most one device per platform; ask before booting a second.

**Security.** Strings reach adb as argv elements, never through a local shell. `adb shell` re-parses its command on the device, so `AndroidCommands.escapeInputText` escapes shell metacharacters and maps spaces to `%s` (tested). Deep-link URLs passed to `am start -d` come from the model: validate them with the GenUI URL policy (section 7.4) before calling `openUrl`, because a `device_action` component can carry one.

**Risks.** (1) Xcode releases can change simctl/idb behavior; pin tested Xcode versions in CI [INFERENCE]. (2) The emulator gRPC schema changes between SDK versions; pin `emulator_controller.proto` at `2d138df` and check emulator 36.5.11.0 compatibility with `emulator -version`. (3) idb is a Meta project installed through Homebrew and pip; its maintenance status was not assessed by the track [UNVERIFIED: check the repository's last commit date].

### Conflicts resolved in this section
- C4: [SUPERSEDED] "Claude Desktop has no Android pane" -> Android driver via `adb exec-out screenrecord` + `adb input`, no scrcpy (static read 1.24012.9).
- [SUPERSEDED] track-devices interface sketch that returned `isBooted(id)`: DeviceKit exposes `Device.isBooted` from `list()`.
- track-devices uses `idb ui tap X Y` without `--udid`; DeviceKit passes `--udid <UDID>` explicitly [UNVERIFIED: confirm with `idb ui tap --help`].

### Open validation items
- Every iOS command (macOS run required).
- Latency and CPU numbers: only scrcpy's 35-70 ms (advertised) exist; measure with M4/M5 step on real devices.
- gRPC client in Swift not implemented.
- Android polling frame source missing in the contract.

### Sources used in this section
- track-devices REPORT sections 1-9, sources S-L1..S-L6, S-4, S-5, S-23, S-40, S-41, S-50
- track-chat-b REPORT section 1.6; track-design REPORT section 9; track-ide REPORT section 8
- Repo: `packages/devices/**` (Docker `swift:latest` 6.4.3)

<!-- section complete -->
