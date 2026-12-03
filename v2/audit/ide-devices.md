# v2 audit: IDE + DEVICES (v1 track-ide, track-devices, ADR 0005/0006/0012, M4/M5)

Date: 2026-12-02. Repo paths are relative to the repo root (read-only during the audit). Access date for all URLs: 2026-12-02.
Tags: [INFERENCE] = reasoned, not run; [UNVERIFIED] = no source or run seen by this audit.
Host: Linux, no macOS/Xcode. No emulator was launched by this audit (one headless AVD was already running, started by the parent; this audit only read `ps` and `getprop`).

## 0. Verdict in five lines
1. Android embedding research is sound in direction (emulator gRPC, scrcpy for physical) but has zero measured numbers, no build/install/run flow, and omits `screenrecord`'s 180 s cap.
2. The iOS plan is the weakest part: it assumes capturing `Simulator.app`, which Xcode 27 retired in favour of Device Hub. Every iOS command is unrun (ADR 0006, `kmp-ai-studio/specs/M5-ios-devices.md` line 5).
3. `track-devices/REPORT.md` has 0 URLs; sourcing lives in `track-devices/sources.md` (45 lines) only. It was written by a weaker model and its numbers (35-70 ms, 1-3 fps, 2 GB floor) are copied or guessed.
4. ADR 0012 (no embedded editor) matches the owner, but it has no answer for the new read-only code viewer with KDoc hover.
5. v1 misses three 2026 facts: JetBrains Swift IDE discontinuation is in effect in the shipped plugin, Fleet became Air, and Google ships an agent-facing `android` CLI.

## 1. Scorecard vs brief (depth 0-3; M = measured, I = inferred/secondary)

| Brief item | Covered | Depth | Basis |
|---|---|---|---|
| VS Code layout, extension host, APIs | yes | 3 | M: static read of pinned source `045ab5fb` (1.150.0) (`track-ide/REPORT.md` §1-5) |
| VS Code LSP / DAP | yes | 3 | M static (`debugAdapter.ts`, DAP Content-Length JSON) |
| VS Code webviews, remote | yes | 2-3 | M static; not run |
| Android Studio features | partial | 1-2 | I: `track-ide/notes/android-studio-factsheet.md` (105 lines), helper-sourced, medium confidence per `track-ide/findings.json` |
| Xcode features | partial | 2 | I: `notes/xcode-factsheet.md` from Apple docs; Device Hub detail thin (Apple page extract was nav-only for this audit too) |
| KMP 90% workflow, VS Code + KMP plugin gaps | partial | 2 | M static for kotlin-lsp (`track-ide/REPORT.md:300-310`); trace stopped at EULA, never run |
| Minimal KMP UX | yes | 2 | design only (ADR 0012; `docs/kmp-ide-blueprint.md`) |
| Android headless AVD / adb | yes | 2 | I: flags from `emulator -help` (`track-devices/REPORT.md:139-147`); not run |
| scrcpy | yes | 3 | M static source read (`server.c`, `adb_tunnel.c:88-104`); latency advertised only (`REPORT.md:165`) |
| WebRTC / H.264 streaming | partial | 1 | `-turncfg`, `-dump-audio` named (`REPORT.md:175`); no working recipe or frame rate |
| Logcat | yes | 2 | argv only (`AndroidController.swift:19`) |
| iOS simctl screenshot/recordVideo | partial | 1 | I: unrun; recordVideo reasoning relies on Claude Desktop static read |
| IDB | yes | 2 | M static (`50f9342`); maintenance status re-checked below |
| Apple virtualization/distribution limits | partial | 1 | notarization yes (`REPORT.md:304`); simulator runtime licence/VM limits shallow (`xcode-factsheet.md:74`) |
| Alternatives (mirrored window, Simulator capture, USB/WiFi) | yes | 2 | table `REPORT.md:294-304` |
| Per-approach prereq / commands / latency / CPU-RAM / perms / input / audio / deep links | yes | 2 | table exists; latency and CPU cells are advertised or guessed (see §2) |
| Difficulty matrix | yes | 2 | `REPORT.md:320-321` |
| 1-week junior MVP path | yes | 2 | M4/M5 specs; steps not runnable on iOS side |

## 2. Errors, contradictions, defects

| # | Finding | Location | Sev | Fix |
|---|---|---|---|---|
| E1 | iOS live view designed around capturing the `Simulator.app` window and using Accessibility to find the device rect. Xcode 27 retired Simulator.app for Device Hub. v1's own factsheet says simulators are managed in Device Hub. The JetBrains KMP plugin shipped "Spawn DeviceHub for Xcode 27" (KMT-2719). SimStream `e42485c` (2026-05-23) predates WWDC 2026. | `track-devices/REPORT.md:120,272`; `kmp-ai-studio/specs/M5-ios-devices.md` step 9; ADR 0006; vs `track-ide/notes/xcode-factsheet.md:23` | High | Re-spec iOS live view on a frame source that does not depend on a specific app window: idb video-stream / CoreSimulator framebuffer [INFERENCE: idb uses private CoreSimulator display ports], or SCStream of the Device Hub window as fallback. Validate with §8 script. |
| E2 | `screenrecord` fallback (ADR 0005) omits the default 180 s limit: `screenrecord --time-limit TIME ... Default is 180` (verified on the running emulator, `adb shell screenrecord --help`). Fallback must restart every <180 s. | `kmp-ai-studio/docs/adr/0005-android-device-strategy.md`; Claude Desktop reference in `shared/from-track-devices.md` | Med | Document the cap; prefer scrcpy server (no cap) for physical, gRPC for emulator. |
| E3 | `AndroidController.boot` omits the flags v1's own report calls "matter for embedding": `-gpu swiftshader_indirect -memory 2048 -cores 2` (`REPORT.md:139-147`); code has only `-no-window -no-audio -no-boot-anim -grpc` | `kmp-ai-studio/packages/devices/Sources/DeviceKit/AndroidController.swift:26-28` vs `REPORT.md:139` | Med | Add flags; note swiftshader is wrong on Apple Silicon hosts where `-gpu host` is normally better [INFERENCE]. The running AVD here uses `-gpu` and `-no-snapshot`, so parent runtime data exists in `runtime/`. |
| E4 | `boot(id)` takes an AVD name but `shutdown(id)` runs `adb -s <id> emu kill`, which needs a serial like `emulator-5554`. Process handle from `runner.stream` is discarded. Boot cannot be tied to a serial. | `AndroidController.swift:73-77` | Med | Return a handle/serial mapping (the code comment at :67 promises it, but no field exists). |
| E5 | Screenshot path is `exec-out screencap -p` per frame; `DeviceState` has no `frame` source for it (ADR 0005 consequences, "contract gap"). iOS screenshot writes to disk per frame (`IOSSimulatorController.swift:55-59`). | ADR 0005; `IOSSimulatorController.swift:55-60` | Low | Add `adb-poll` source; don't ship disk round-trips as the default path. |
| E6 | Input over `adb shell input` per event (process spawn) is in code, while ADR 0005 itself says avoid it for latency-sensitive input. Fine as week-1 shim, wrong for drag/scroll feel. | `AndroidController.swift:7-9,81-84` | Med | Route taps/drags via gRPC `sendTouch` or the scrcpy control socket. |
| E7 | No build step. `install(path:)`/`launch(appId:)` exist but nothing produces the APK/.app. The owner's "Run on device" flow (build → install → launch) has no controller API or spec step. | `DeviceController.swift`, specs M4/M5 | High (owner requirement) | Add `RunPlan`: Android `./gradlew :<module>:installDebug` or `android run --apks=...` (local CLI help verified); iOS `xcodebuild ... -destination 'platform=iOS Simulator,id=<UDID>' -derivedDataPath <dir>` then `simctl install/launch`. Module/scheme names for kotlinconf-app [UNVERIFIED]. |
| E8 | `streamScreenshot` described as "H.264/PNG/other via ImageFormat". The only format fact this audit found in `emulator_controller.proto` is a comment that PNG is CPU-intensive; enum values not confirmed. | `track-devices/REPORT.md:173` | Med | Confirm with `grep -n "enum ImageFormat" -A12` on the proto (see §7). If H.264 is not offered, "gRPC = low latency" is unproven; a Mac-side decode of RGB888 raw frames costs bandwidth. |
| E9 | Latency table: gRPC "low", simctl "~1-3 fps", scrcpy "35-70 ms" are advertised or guessed, not measured. Same for "2 vCPU + 2 GB floor" and "boot ~5-10 s from snapshot". | `REPORT.md:147,165,297` | Med | Use the parent's `runtime/` measurements; else §7 commands. One local data point: the running headless AVD showed ~3.9 GB RSS (`ps`, one sample; `%CPU` from ps is lifetime-average and includes boot). |
| E10 | M4 spec uses `system-images;android-34;google_apis;arm64-v8a`; local SDK has android-35 and android-37.0 x86_64 images only (verified `sdkmanager --list_installed`). Image choice is host-specific; spec should say so. | `specs/M4-android-devices.md` | Low | Parameterize the image. |
| E11 | Fixtures are synthetic (`Fixtures/simctl-list-devices.json`, `adb-devices-l.txt`, see `packages/devices/README.md:7`), so "9 tests pass" proves parsing of invented text only. | M5 step 2; M4 DoD | Med | Replace with captured output (§7/§8). |
| E12 | v1 never mentions Fleet's successor (Air), the JetBrains Swift-IDE discontinuation as already shipped, or Google's `android` CLI. Fleet/Air grep in `synth/sections/05-kmp-ide.md` and `track-ide/REPORT.md`: no hit. | `synth/sections/05-kmp-ide.md` | Med | See §3. |
| E13 | kotlin-lsp KMP support is a three-way conflict: repo `RELEASES.md:124` says Gradle KMP import; docs say "under development" (page last modified 19 Aug 2026); Marketplace says "coming in future releases". v1 resolves "repo wins"; no hover trace on `commonMain`/`iosMain` was ever run (`track-ide/REPORT.md:310`). | `synth/sections/05-kmp-ide.md:91`; `track-ide/REPORT.md:300-310` | Med | Treat KMP hover as unproven. Run the trace (§7). |

## 3. Stale or weak decision-driving claims (live-checked where marked LIVE)

| Claim | Location | How to verify | Risk |
|---|---|---|---|
| LIVE. KMP IntelliJ plugin current: `262.10968.206-AS`, notes "2026.2.2: Swift language IDE support is discontinued starting with AS Rabbit 2 2026.2.2", adds Xcode 27.2 support, "Open in Xcode" action, "Spawn DeviceHub for Xcode 27" (KMT-2719). Updated 2026-11-30 (cdate 1796032408000). Run/debug on iOS remain supported. | v1 F18 cites the blog only | `curl -s "https://plugins.jetbrains.com/api/plugins/14936/updates?size=4"`; blog: https://blog.jetbrains.com/kotlin/2026/10/discontinuing-swift-language-ide-support-in-the-kotlin-multiplatform-plugin (2026-10-05, Anton Makeev) | Confirms v1 F18; strengthens "open Swift in Xcode" in ADR 0012 |
| LIVE. kotlin-lsp: latest release v271.3588.0 with VS Code extension 0.0.162; repo Apache-2.0 but Marketplace points to "JetBrains Free Plugin License Agreement"; docs (modified 19 Aug 2026): JVM Gradle/Maven, experimental AGP, "Support for Kotlin Multiplatform projects is under development". Debugger JVM only (v1). | https://github.com/Kotlin/kotlin-lsp/releases; https://kotlinlang.org/docs/kotlin-lsp.html; Marketplace `JetBrains.kotlin-server` | `gh release view -R Kotlin/kotlin-lsp`; read licence text before bundling | Licence/EULA (v1 F15) blocks silent bundling; KMP gap blocks hover in `commonMain` [INFERENCE] |
| LIVE. Fleet: "Fleet has evolved into Air — our new Agentic Development Environment" (update May '26). | JetBrains blog (Fleet post) | open URL, search "Fleet has evolved into Air" | v1 has no competitor entry for Air; it is a direct agent-IDE competitor, [UNVERIFIED] on pricing/features beyond the headline |
| LIVE. Xcode 27 retired Simulator.app for Device Hub; `devicectl` extended to simulators; `simctl` kept for compatibility. Sources: slekens.dev blog, bitrise.io (2026-06-18), mjtsai.com 2026-06-25, WWDC26 session 260. Apple's own Device Hub page extract was navigation only, so the claim is secondary. | slekens.dev/en/blog/xcode-27-device-hub-goodbye-simulator-app/ ; https://developer.apple.com/documentation/xcode/device-hub | On a Mac: `ls /Applications/Xcode.app/Contents/Developer/Applications/` and `xcrun devicectl list devices --help` | E1 above. High |
| LIVE. Android CLI exists: local `android` 0.7.15217673 with `screen capture|resolve`, `layout` (JSON UI tree, `-d` diff), `run --apks --activity --device --debug`, `emulator create|start|stop|list|remove`, `docs`, `skills`, `sdk`. | not in v1 | `android --help`; `android layout --help` | Free agent-facing device loop (screenshot + UI tree + run) that v1 never compared against idb `ui describe-all`. Version is 0.x: churn risk |
| LIVE. scrcpy 5.0.1 locally. `--help` shows `--new-display[=WxH/dpi]` (virtual display), `--video-source`, `--audio-source`, `--otg`, `--v4l2-sink`, `--no-playback`, `--start-app`, `--tcpip`, `--max-fps`. v1 mentions virtual display/camera/audio only partly. | `track-devices/REPORT.md:162-167` | `scrcpy --help` | Virtual display (`--new-display`) lets the agent run an app on a secondary display without disturbing the user's screen [INFERENCE: needs Android 10+ device]; v1 missed this as a differentiator |
| LIVE. idb: PyPI fb-idb 1.7.7; repo releases v1.7.7 (22 Oct) and v1.7.8 (01 Nov 2026). Still maintained. Deps `grpclib>=0.4.0`, `protobuf>=7.35.1`. Whether idb-companion works with Xcode 27 Device Hub/macOS 26.6: [UNVERIFIED]. | `REPORT.md:251`; ADR 0006 | `brew install idb-companion && idb --version && idb list-targets` | Medium: private-framework dependence is the failure mode on each Xcode major |
| Emulator gRPC docs: official console page states gRPC gives logcat streaming, bi-directional audio capture/injection, host GUI modifications, and shell that Telnet lacks. Frame format/rate not confirmed. | https://developer.android.com/studio/run/emulator-console | proto grep (§7) | E8 |
| "No public Apple API to embed Simulator view" (v1 F, `findings.json:108`). Still plausible; Device Hub does not change it [INFERENCE]. | ADR 0006 | WWDC26 session 260 transcript, https://developer.apple.com/videos/play/wwdc2026/260/ | Low-Med |
| Xcode agent tooling (`xcrun mcpbridge`, "giving agentic coding tools access to Xcode"): Apple page extract was an index only; capabilities [UNVERIFIED]. | not in v1 beyond factsheet headline | https://developer.apple.com/documentation/xcode/giving-agentic-coding-tools-access-to-xcode ; `xcrun --find mcpbridge` on a Mac | Possible free build/test/preview tooling for the agent on Mac; also a competitor surface |
| Claude Desktop uses `simctl io recordVideo` for iOS. Only a static read; no Apple doc for streaming use. | `track-chat-b` via `shared/from-track-devices.md` | n/a | Don't cite as proof of feasibility |
| Xcode 27.2 is "latest" (27.3 beta 2 listed). Helper inference. | `xcode-factsheet.md:7` | https://developer.apple.com/support/xcode/ | Low |

## 4. Gaps vs brief and best-in-market
- Gemini in Android Studio (device/Logcat/Journeys/Running Devices features): v1 does not compare; this audit's search results were not read in depth, so concrete feature claims are [UNVERIFIED]. Verify at https://developer.android.com/studio/gemini and the Android CLI docs.
- Xcode agentic features and Device Hub (simulated shake/fall/memory pressure, screenshot menu: `xcode-factsheet.md:29`): a Mac-native incumbent now covers "embedded device + agent". The product's differentiator must be KMP-wide (one agent, both platforms, rules/pinned files), not "has a simulator view".
- No Run flow (E7); no crash/ANR capture; no UI-tree access for the agent (Android `layout`, idb `ui describe-all`); no screenshot-to-agent loop spec; no multi-device-size spec (Android: AVD profiles or `wm size`; iOS: several simulators booted in parallel, memory cost unmeasured).
- Compose Hot Reload exists in the KMP plugin (0.9 release notes, desktop JVM target only): cheaper than rebuild for the Run flow on desktop; Android/iOS hot reload status [UNVERIFIED].
- Audio: gRPC `streamAudio` and scrcpy `--audio-source` exist; iOS simulator audio capture not researched.
- Physical iOS devices: v1 says "near impossible"; `devicectl` can install/launch on physical devices (`xcode-factsheet.md:27`) but no mirror API. Fine; scope out.
- Code viewer + KDoc hover: v1 has no research (see §6).

## 5. Keep list (strongest v1 findings)
1. scrcpy architecture: injected server over one adb tunnel, raw H.264, `adb reverse` first with forward fallback (`track-devices/REPORT.md:162`, `adb_tunnel.c:88-104`).
2. Emulator `EmulatorController` gRPC service: `streamScreenshot`, `streamLogcat`, `sendTouch`, `sendKey` as one control plane (`emulator_controller.proto` `2d138df`; confirmed by Android docs page).
3. Headless flag set `-no-window -no-audio -no-boot-anim -grpc` (`REPORT.md:139`).
4. No public Apple API to host simulator view in a third-party window (`findings.json:108`).
5. TCC reality: Screen Recording and Accessibility cannot be granted silently; onboarding needed (`REPORT.md:272,328`).
6. Notarization with Developer ID for outside-store distribution (`REPORT.md:304`).
7. Single `DeviceController` abstraction with UI never branching on backend (ADR 0005/0006; `DeviceController.swift`).
8. Pure-function argv builders with exact-argv tests (`AndroidController.swift:4-28`).
9. VS Code facts: extension host split, DAP framing, webview sandbox, round limit `chat.agent.maxRequests` default 50 / autopilot cap 200 (`chat.shared.contribution.ts:3115-3121`).
10. JetBrains Swift IDE discontinuation (F18): now confirmed in the plugin changelog (§3).
11. kotlin-lsp EULA/footprint (375 MB packed, 1.2 GB unpacked, F15/F16) and "debuggers JVM only".
12. KMP SwiftPM import Alpha / Swift export Beta setup caveats (`xcode-factsheet.md`; version claims [UNVERIFIED] by this audit).
13. Honest marking that all iOS commands are unrun (M5 line 5).
14. ADR 0012 minimal KMP UX: template + target dropdown + logs + "Open in Android Studio/Xcode".

## 6. Decision review

**ADR 0005 Android: KEEP direction, REVISE details.** gRPC for emulator, scrcpy for physical, screenrecord as last resort. Revise: (a) add Run flow (`installDebug` or `android run`), (b) screenrecord 180 s cap, (c) frame-format confirmation before claiming low latency (E8), (d) input via gRPC/scrcpy control not `adb shell input`, (e) boot flags and handle ownership (E3/E4), (f) gRPC auth: JWT by default; the app must read the token/key file the emulator writes [UNVERIFIED location; check `emulator.log`], (g) one `-no-snapshot` AVD per size or `wm size/density` overrides for "several sizes" [INFERENCE].
Feasibility: high. Expected cost per headless AVD: roughly 2-4 GB RAM and 2+ vCPU (one measured RSS of ~3.9 GB on this host). Apple Silicon needs arm64 images and Hypervisor.framework (no KVM). Latency unmeasured by v1; parent's `runtime/` files should replace this.

**ADR 0006 iOS: REVISE (significant).** Week-1 polled `simctl io screenshot` + `idb ui` stays as the degraded path (1-3 fps is [INFERENCE]). Live path must be re-chosen after E1: rank (1) idb `video-stream` (no Screen Recording prompt expected, depends on companion working with Xcode 27 [UNVERIFIED]); (2) SCStream on Device Hub/Simulator window via `SCContentSharingPicker` or `SCShareableContent` (needs Screen Recording TCC; macOS may re-prompt periodically [UNVERIFIED], so onboarding must handle revocation); (3) polled screenshot. Accessibility is only needed if mapping touches onto a captured window; with idb coordinates in device points it can be avoided [INFERENCE]. Several sizes: boot several simulators (`simctl create`/`boot`); each costs RAM [UNVERIFIED number]. Run flow: `xcodebuild` build is the slow step (minutes, cold), so show phases building/installing/launching. KMP caveat: the iOS app project is Xcode-based, and KMP builds the shared framework through the Xcode build phase (`embedAndSign`); calling `xcodebuild` triggers Gradle itself [INFERENCE from KMP docs; verify on kotlinconf-app].
Feasibility: Medium for polled preview (high), Medium-Hard for smooth live view. No Mac, so unrun.

**ADR 0012 no embedded editor: KEEP, with an amendment.** The owner's truth (no editor; agent works from pinned files; on-demand read-only viewer) agrees with ADR 0012. Add a "read-only viewer" decision: syntax highlight + KDoc hover without a language server in the MVP.
KDoc hover options without an editor:
| Option | KDoc quality | Cost | KMP | Verdict |
|---|---|---|---|---|
| tree-sitter-kotlin (fwcd grammar; native Swift bindings exist) | Parses KDoc comment attached to the declaration; no symbol resolution | KB-size, ms per file, offline | Parses `expect/actual` syntactically | **MVP**: highlighting + hover for declarations in the open file and a project name index (simple-name + import heuristic). Wrong on overloads/shadowing [INFERENCE] |
| kotlin-lsp `textDocument/hover` | Resolved, precise | JVM + ~1.2 GB unpacked, EULA, Alpha | KMP "under development" (docs, 2026-08-19) | Optional "precise mode" later; needs a hover trace in `commonMain` first |
| Dokka 2.2.0 (K2 analysis) | Resolved for public API, incl. library docs | Gradle run, minutes, per module | Supports KMP source sets | Good for library KDoc (build once, cache JSON/MD); not interactive |
| Kotlin Analysis API standalone | Precise | Embeds Kotlin compiler JVM; heavy to package | via K2 | Reject for MVP |
Recommend tiered: tree-sitter now, Dokka-cached docs for dependencies, kotlin-lsp later behind a toggle. Highlight themes must map to the owner's list (Dracula, Nord, One Dark, GitHub, Solarized, Tokyo Night) through tree-sitter capture names [INFERENCE].

## 7. Local validations on this Linux host (do not launch an emulator here; parent runs runtime)
Env: `ANDROID_HOME=~/Android/Sdk`, `/dev/kvm` present, scrcpy 5.0.1, `android` CLI 0.7.15217673, `ffprobe`, python `grpc` 1.84.0; no `grpcurl`.
```
# image/AVD state
~/Android/Sdk/cmdline-tools/latest/bin/sdkmanager --list_installed
~/Android/Sdk/emulator/emulator -list-avds
# proto format enum (E8): download proto then inspect
curl -sL https://raw.githubusercontent.com/google/android-emulator-webrtc/main/proto/emulator_controller.proto | grep -n -A14 "enum ImageFormat"
curl -sL <same> | grep -n -B2 -A12 "rpc streamScreenshot"
# screenrecord cap (E2) -- read-only, already verified
adb -s <serial> shell screenrecord --help | grep -i -A1 time-limit
# frame rate over gRPC: with an AVD started with -grpc <port>, use python grpc + generated stubs (runtime/grpcgen exists in the parent workspace)
# screencap poll latency
python3 - <<'E'
import subprocess,time
t=time.time();n=20
for _ in range(n): subprocess.run(["adb","-s","SERIAL","exec-out","screencap","-p"],capture_output=True)
print((time.time()-t)/n,"s/frame")
E
# scrcpy headless frame stream, record 10 s without window, then measure
scrcpy -s SERIAL --no-playback --no-control --record="$TMPDIR/t.mkv" --time-limit=10 --max-fps=60
ffprobe -v error -show_entries stream=codec_name,avg_frame_rate,width,height -of csv "$TMPDIR/t.mkv"
# virtual display
scrcpy -s SERIAL --list-displays; scrcpy -s SERIAL --new-display=1080x2400/420 --no-playback --record="$TMPDIR/vd.mkv" --time-limit=5
# android CLI loop
android emulator list; android screen capture --help; android layout -p --device SERIAL; android run --help
# kotlin-lsp hover trace (needs you to accept the EULA): follow track-ide/REPORT.md:310
# Run flow dry run on kotlinconf-app clone
./gradlew tasks --all | grep -i installDebug
# CPU/RAM sample (use pidstat or top, not ps lifetime-average)
top -b -n 5 -d 2 -p $(pgrep -f qemu-system-x86_64-headless | head -1)
```
Adjust `SERIAL`; for `runtime/` data reuse the parent's measurements first.

## 8. macOS-only validations (script for the owner's Mac; save as `mac-validate.sh`)
```
#!/bin/zsh
set -u; out=~/kmp-mac-validate; mkdir -p $out
sw_vers | tee $out/os.txt; xcodebuild -version | tee -a $out/os.txt
ls /Applications/Xcode.app/Contents/Developer/Applications/ | tee $out/xcode-apps.txt   # is Simulator.app still there?
xcrun simctl help > $out/simctl-help.txt 2>&1
xcrun devicectl list devices --help > $out/devicectl-help.txt 2>&1
xcrun --find mcpbridge | tee $out/mcpbridge.txt
xcrun simctl list devices available -j > $out/simctl-list.json     # replaces synthetic fixture
UDID=$(python3 -c "import json;d=json.load(open('$out/simctl-list.json'))['devices'];print(next(s['udid'] for k,v in d.items() if 'iOS' in k for s in v))")
xcrun simctl boot $UDID; xcrun simctl bootstatus $UDID -b
time xcrun simctl io $UDID screenshot $out/s.png                    # per-frame cost
xcrun simctl io $UDID recordVideo --codec h264 $out/r.mov & sleep 5; kill -INT $!   # does it stream or finalize on exit?
xcrun simctl io $UDID enumerate > $out/io-enumerate.txt
brew tap facebook/fb && brew install idb-companion && pip3 install fb-idb
idb list-targets; idb --version
idb ui describe-all --udid $UDID > $out/ui-tree.json
idb ui tap --udid $UDID 200 400; echo "tap rc=$?"
idb video-stream --udid $UDID --format h264 --fps 30 > $out/idb.h264 & sleep 10; kill $!   # then: ffprobe $out/idb.h264
xcrun simctl openurl $UDID https://example.com
xcrun simctl spawn $UDID log stream --style compact & sleep 3; kill $!
# Screen Recording permission behaviour: run the SimStream sample / a 20-line SCStream tool; note prompt text, and whether it re-prompts after relaunch
# Device Hub: open it, check window title/owner via: osascript -e 'tell application "System Events" to get name of every process whose background only is false'
# KMP run flow on kotlinconf-app: time `xcodebuild -project <iosApp>.xcodeproj -scheme <scheme> -destination "platform=iOS Simulator,id=$UDID" -derivedDataPath $out/dd build`
# Resource use: boot 3 simulators of different sizes, check `top -l 2 -pid $(pgrep -f CoreSimulator | head -1)`
```
Record for each: exit code, wall time, whether a permission dialog appeared.

## 9. Ideas to beat the market (from this area)
1. One agent loop across both platforms: after each edit, build → install → launch → screenshot + UI tree (`android layout`, `idb ui describe-all`) → agent verifies against the pinned rule/spec. Xcode and Android Studio each cover one platform only.
2. Several-size preview strip (small phone / large phone / tablet; Android + iOS side by side) with synchronized deep link (`am start -a VIEW -d` and `simctl openurl`).
3. Visible Run phases with real error surfacing: parse Gradle/xcodebuild failure and hand a trimmed log to the agent, which no incumbent chat tool does with a device attached.
4. Use scrcpy `--new-display` to run the app on a virtual display so the agent can test without stealing the user's device screen [INFERENCE].
5. Logcat/`log stream` as agent context: "this crash just happened" button that attaches the last N lines plus screenshot.
6. Read-only code viewer driven by agent references: click a file/line in the chat answer to open it with KDoc hover (tree-sitter tier).
7. Honest onboarding for Screen Recording (and avoid the prompt where idb stream works).
8. "Open in Xcode / Android Studio" at the exact file:line, matching what the JetBrains plugin shipped (KMT-3146) now that Swift IDE support is discontinued, so the product is the Kotlin-side companion to Xcode.
9. Cheap record/replay of a test flow as a rule artifact (gRPC/scrcpy input log) [INFERENCE].
