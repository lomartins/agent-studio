# Android device pipeline: measured on a headless AVD (v2 runtime pass)

Date: 2026-12-02 14:46-14:49 -03. Host: Linux x86_64, 16 cores, 31 GB RAM, KVM. Emulator 36.5.11 (build 15261927),
system image `android-35;google_apis;x86_64` (Android 15, API 35), device profile pixel_7 (1080x2400), flags
`-no-window -no-audio -no-boot-anim -no-snapshot -gpu swiftshader_indirect -grpc 8554`. scrcpy 5.0.1. adb from
platform-tools. Scripts: `measure_android.py`, `measure_android_2.py` (raw JSON next to them).

Caveat: `swiftshader_indirect` is software GPU rendering. CPU numbers under UI churn are dominated by SwiftShader, not by
frame transport. On an Apple Silicon Mac the emulator renders on the host GPU, so CPU will be lower [INFERENCE: validate
with the Mac script]. Latencies are wall-clock from a Python client on the same host (localhost).

| Path | What was measured | p50 | p95 | Payload | Verdict for the embedded preview |
|---|---|---:|---:|---|---|
| `adb exec-out screencap -p` | one PNG frame 1080x2400 | 756 ms | 1176 ms | 1.37 MB | ~1.3 fps. Unusable as a "live" view; fine for agent evidence shots |
| `adb exec-out screencap` (raw) | one RGBA frame | 343 ms | 642 ms | 10.4 MB | ~3 fps. Still not live |
| emulator gRPC `getScreenshot` PNG full | one frame 1080x2400 | 68 ms | 139 ms | 275 KB | 11x faster than adb PNG |
| emulator gRPC `getScreenshot` RGB888 540x1200 | one scaled frame | 6.5 ms | 9.7 ms | 1.94 MB | width AND height must be set; width alone returns full size |
| emulator gRPC `getScreenshot` PNG 540x1200 | one scaled frame | 18.8 ms | 21.1 ms | 125 KB | good for agent screenshots (vision input) |
| emulator gRPC `streamScreenshot` RGB888 540x1200 | frame cadence under continuous swipes, 8 s | 19.5 ms gap | 31.5 ms gap | 1.94 MB/frame | 363 frames in 8 s, ~45 fps: live view is real on day one |
| gRPC `sendTouch` swipe -> next streamed frame | input-to-frame latency, n=15 | 31 ms | 43 ms | - | interactive feel (< 50 ms) |
| `adb shell input tap` | process round trip | 24 ms | 27 ms | - | OK for agent-driven input, not for drag gestures |
| `adb exec-out screenrecord --output-format=h264` | time to first byte, bitrate under churn | TTFB 818 ms | - | 3.5 Mbit/s | what Claude Desktop uses (track-chat-b 1.6); slow start, 3-min cap per run |
| scrcpy 5.0.1 `--no-window --record` (H.264, max 1200) | 6 s under churn | 254 frames | ~43 fps | 2.5 Mbit/s | works headless on an emulator; the path for physical devices |
| `am start -W` Settings | activity TotalTime, n=3 | 844 ms | 1330 ms | - | launch step of the Run flow |
| logcat `-v threadtime` | lines in 5 s with swipes | 643 lines | - | - | stream volume the agent must filter |
| Cold boot (`-no-snapshot`) | emulator log "Boot completed" | 26.4 s | - | - | snapshot boot should be used for the Run flow |

Resource use: emulator RSS 3.1-3.8 GB. CPU idle after boot 8.4% of one core; under continuous swipes with gRPC streaming
824% (SwiftShader software rendering, see caveat).

## What this changes in v1

1. v1 ADR 0005 picked `adb screencap` polling for week 1 and gRPC/scrcpy "later". Measured: polling is 1.3 fps; gRPC
   `streamScreenshot` gives ~45 fps with 31 ms input-to-frame at the same implementation cost (one proto file, one
   client). For AVDs, use gRPC from day one; keep adb screencap only as a fallback for agent evidence. scrcpy is the
   path for physical devices (verified headless recording at ~43 fps).
2. Agent "eyes": a scaled PNG via gRPC costs 19 ms and ~125 KB, small enough to attach to a vision model call after every
   UI change. This makes device-in-the-loop verification cheap in time; the token cost is the image input.
3. gRPC scaling gotcha (new fact): `ImageFormat.width` alone is ignored; set width and height.

## Not measured here

iOS: no Mac. See `mac-validate.sh` for the commands the owner can run (simctl screenshot latency, recordVideo, log stream,
ScreenCaptureKit window capture fps, idb input).

## Run-on-device loop on a real KMP app (JetBrains/kotlinconf-app @146e891), 2026-12-02 15:01-15:04

Script: `runtime/run_loop.sh` (raw: `run-loop.txt`, `gradle-*.log`). Target `:app:androidApp:assembleDebug`, AVD `kmpv2`
(pixel_7, API 35, x86_64, SwiftShader). Host: Linux x86_64, 16 cores, 31 GB RAM. Java 21, Gradle daemon -Xmx4g,
Kotlin daemon -Xmx3g, dependency cache warm, `clean` + `--no-build-cache` for the cold build.

| Step | Result |
|---|---|
| Cold build (clean, no build cache) | 68.2 s, 129 tasks, rc 0 |
| APK size (debug) | 51.1 MB |
| `adb install -r` | 0.4 s (cold), 0.5 s (incremental); confirmed by `dumpsys package` (firstInstallTime 15:02:43, lastUpdateTime 15:03:01) |
| Cold app start (`am start -W`, after force-stop) | TotalTime 1157 ms (first), 988 ms (after incremental) |
| Incremental build (one comment appended to a commonMain file) | 10.7 s, rc 0 |
| No-change build | 1.5 s (105 tasks UP-TO-DATE) |
| Peak memory of the build unit (systemd MemoryPeak, includes page cache) | 6.10 GB |
| Evidence | `shots/runtime/kotlinconf-android-emulator.png` (first-launch privacy screen of the app) |

Operational finding: three earlier attempts failed with exit 1 and no Gradle error. Cause: the agent's background-process
scope had MemoryMax 4 GiB and the kernel OOM-killed the Gradle daemon (dmesg 14:54:00, `CONSTRAINT_MEMCG`). The user's
`~/.gradle*/gradle.properties` asks `-Xmx8g` and the project asks Kotlin daemon `-Xmx4G`. Product implication: a Run
button must surface OOM kills and daemon deaths as a named failure ("Gradle daemon killed: out of memory, 4 GiB limit"),
not as "exit 1", and must budget RAM for Gradle (about 6 GB) plus the AVD (3.1-3.8 GB RSS measured) plus the app itself.

What the numbers mean for the agent loop [INFERENCE]: on this host one "edit shared code, rebuild, reinstall, relaunch"
cycle costs about 12-13 s for Android (10.7 + 0.5 + 1.0). An agent that verifies on device after each edit adds that per
round; with a 25-round cap that is up to about 5 minutes of build time per run, so verification should run per plan step,
not per tool call. iOS numbers are pending (`runtime/mac-validate.sh --kotlinconf <clone>`).
