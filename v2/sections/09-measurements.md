## 9. Measurements

All numbers below were measured on 2026-12-02 on one Linux host (x86_64, 16 cores, 31 GB RAM, KVM). Raw data and scripts:
`runtime/android-measurements.md`, `runtime/android-measurements*.json`, `runtime/run-loop.txt`, `runtime/measure_android*.py`,
`runtime/run_loop.sh`. Emulator 36.5.11, AVD Pixel 7 (1080x2400), Android 15 (API 35), x86_64 image, SwiftShader software
rendering (no host GPU), scrcpy 5.0.1.

### 9.1 Getting frames out of the Android emulator

| Path | p50 | p95 | Payload | Verdict |
|---|---|---|---|---|
| `adb exec-out screencap -p` (v1 week-1 plan) | 756 ms | 1176 ms | 1.37 MB PNG | about 1.3 fps; evidence shots only |
| `adb exec-out screencap` raw | 343 ms | 642 ms | 10.4 MB | about 3 fps; not live |
| gRPC `getScreenshot` PNG, 540x1200 | 18.8 ms | 21.1 ms | 125 KB | agent "eyes": cheap enough after every step |
| gRPC `streamScreenshot` RGB888, 540x1200, under continuous swipes | 19.5 ms gap | 31.5 ms gap | 1.94 MB/frame | 363 frames in 8 s, about 45 fps |
| gRPC `sendTouch` swipe to next streamed frame (n=15) | 31 ms | 43 ms | | interactive |
| `adb shell input tap` round trip | 24 ms | 27 ms | | fine for agent taps, not for drags |
| `screenrecord --output-format=h264` | TTFB 818 ms | | 3.5 Mbit/s | slow start; stops at 180 s |
| scrcpy `--no-window --record`, H.264, max 1200 | 254 frames in 6 s | | 2.5 Mbit/s | about 43 fps; the path for physical devices |

Resource use: emulator RSS 3.1-3.8 GB. Implication: the live Android view is a day-one feature at the same
implementation cost as polling (one proto file, one gRPC client). v1's ADR 0005 ordering was wrong (section 13 E12).

### 9.2 Run on device, on a real KMP app

Target: `JetBrains/kotlinconf-app` @146e891, `:app:androidApp:assembleDebug`; Java 21; Gradle daemon `-Xmx4g`, Kotlin
daemon `-Xmx3g`; dependency cache warm.

| Step | Result |
|---|---|
| Cold build (`clean`, `--no-build-cache`) | 68.2 s, 129 tasks |
| Incremental build after editing one commonMain file | 10.7 s |
| No-change build | 1.5 s |
| `adb install -r` (51.1 MB debug APK) | 0.4-0.5 s |
| Cold start, `am start -W` TotalTime | 1157 ms first, 988 ms after the incremental install |
| Peak memory of the build (systemd MemoryPeak, includes page cache) | 6.10 GB |

One edit-build-install-launch cycle on Android costs about 12-13 s on this host. With the emulator (3.1-3.8 GB) the
Android side alone needs about 10 GB; the iOS simulator and Xcode build come on top. A 16 GB Mac will be tight; the
product needs a memory budget view and a one-platform-at-a-time mode [INFERENCE: measure on Apple Silicon].

Failure found while measuring: the first three builds died with "exit 1" and no Gradle error. The kernel had OOM-killed
the Gradle daemon inside a 4 GiB process scope (`dmesg`, CONSTRAINT_MEMCG). The Run plan must detect and name this.

### 9.3 Not measured (needs a Mac)

iOS: `xcodebuild` time for the shared framework and the app, `simctl install` and launch, frame rate and latency of
`idb video-stream`, ScreenCaptureKit capture of a Device Hub window, `simctl io screenshot` cost, idb input latency on
Xcode 27, and the whole loop on Apple Silicon. `runtime/mac-validate.sh` collects these (`--with-idb`, `--kotlinconf
<clone>`) into `~/kmp-mac-validate/summary.json`; it collects no personal data. Until it runs, every iOS number in v1
and v2 is an estimate.
