## 5. KMP IDE blueprint

Scope: what VS Code, Android Studio and Xcode do for a Kotlin Multiplatform (KMP) developer, and the smallest UX our macOS-native product needs. Pins: microsoft/vscode `045ab5fb232207890aef9104ebbb8a0efd271da1` (1.150.0, MIT), Kotlin/kotlin-lsp `012a02c980e041122f422a1cbb54b7b828fc89c9` (Alpha, repo Apache-2.0, server partly closed), 2026-12-02. Confidence: VS Code = high (code read, one `vsce` probe); kotlin-lsp = medium (probe stopped at EULA); Android Studio and Xcode = medium (helper-sourced fact sheets, `track-ide/notes/*.md`); no macOS or Xcode on the research host, so every Xcode/iOS runtime claim is [INFERENCE]. Decision: ADR 0012, no embedded editor.

### 5.1 VS Code in depth (one row per subsystem)

All paths in microsoft/vscode @ `045ab5fb`.

| Subsystem | Evidence (file:line) | What it does | Verdict for us |
|---|---|---|---|
| Layout parts | `src/vs/workbench/services/layout/browser/layoutService.ts:21-32` (11 `Parts`), `browser/layout.ts:188,104`, `browser/workbench.ts:66,172,300,352`, toggles `workbench.contribution.ts:610,622,668` | 11 named parts (titlebar, banner, activitybar, sidebar, panel, auxiliarybar, sessions, customViewGrid, chat, editor, statusbar); startup = services, then parts, then restore | Copy vocabulary; our shell needs 5 regions (sidebar, chat/editor, panel, device pane, status bar). Persist sizes per workspace |
| Command palette | `contrib/quickaccess/browser/commandsQuickAccess.ts:45` | `>` prefixed quick access listing registered commands | Copy: Cmd+Shift+P with fuzzy filter over registered `Command` values |
| Settings and keybindings | `platform/keybinding/common/keybindingResolver.ts:43`; `platform/configuration/common/configurationRegistry.ts:24,193` | chords resolved against context keys (`when` clauses); settings schema registry with scopes | Copy `when`-context idea; map scopes to user/workspace/session for round limit (ADR 0003) |
| Extensions API: activation | `workbench/api/common/extHostExtensionActivator.ts:166,217` (`activateByEvent`); kotlin-vscode `activationEvents`: `onCommand:jetbrains.activateLsp`, `onLanguage:kotlin`, `workspaceContains:{,*/}{build,settings}.gradle{,.kts}`, `workspaceContains:{,*/}pom.xml` | lazy activation by event string | Copy lazy activation for tools/adapters; no plugin API in MVP |
| Contribution points | `workbench/services/extensions/common/extensionsRegistry.ts`; 58 `registerExtensionPoint` sites (`rg -c`); `debugSchemas.ts:19`, `languageModelToolsContribution.ts:42` | manifests declare commands, debuggers, taskDefinitions | Avoid in MVP; static Swift registries |
| Extension host process | `services/extensions/common/extensionHostKind.ts:10-11` (LocalProcess=1, LocalWebWorker=2, Remote) | extension code outside UI process | Adapt: agent tools and device adapters run as child processes |
| Public API | `src/vscode-dts/vscode.d.ts` (21,518 lines): `createWebviewPanel:11547`, `registerWebviewViewProvider:11752`, `createTerminal:11665`, `registerTaskProvider:9359`, `createSourceControl:16954`, `registerDebugAdapterDescriptorFactory:17652` | public surface | Reference only |
| LSP | none embedded; extensions use npm `vscode-languageclient` 12.0.0 (`npm view`, 2026-12-02); kotlin-lsp exposes `--stdio`, `--socket=127.0.0.1:9999`, `--unix-socket` (probe F15) | out-of-process JSON-RPC | Adapt later (post-MVP optional, user-installed) |
| DAP | `contrib/debug/node/debugAdapter.ts:113-119` (Content-Length framing), `:286-290` (`cp.fork`); `contrib/debug/common/debugProtocol.d.ts` (2492 lines); `@vscode/debugadapter` 1.68.0 | adapters are child processes speaking framed JSON | Adapt: own DAP client in Swift, JVM only, later milestone |
| Terminal | `platform/terminal/node/terminalProcess.ts:23` (node-pty), `ptyHostService.ts:34`; `package.json:153-155,168` (xterm 6.1.0-beta, node-pty 1.2.0-beta) | pty in separate host process, xterm in renderer | Adapt: `forkpty` + SwiftTerm [INFERENCE; validate by building the SwiftTerm sample] |
| Tasks | `contrib/tasks/common/taskDefinitionRegistry.ts:110`; kotlin-vscode task type `intellij_build` | extension-contributed task types with problem matchers | Adapt: Run Android / Run iOS = tasks with output parsing |
| SCM API | `vscode.d.ts:16954`; built-in `extensions/git` | source-control providers | Avoid; shell out to `git status --porcelain=v2` |
| Webviews | `contrib/webview/browser/webviewElement.ts:436`; `pre/index.html:7-8,1079-1087`; product.json:39 `https://{{uuid}}.vscode-cdn.net/...` | double iframe, CSP `default-src 'none'` | Adapt stricter (below) |
| Settings sync | `platform/userDataSync/common/userDataSync.ts:181` (`ALL_SYNC_RESOURCES`), `userDataSyncService.ts:64` | typed resources with merge logic | Avoid in MVP |
| Remote | `services/extensions/...` host kinds; `src/vs/server` (33 files); `cli/src/commands/args.rs:167-168` `code tunnel` | remote host, SSH, tunnels | Avoid; local macOS only. Builders over SSH are post-MVP |
| Marketplace / VSIX | Code-OSS `product.json` has no `extensionsGallery` (F06); Marketplace terms limit use to Visual Studio family (F23); install-from-VSIX documented at https://code.visualstudio.com/docs/editor/extension-marketplace (2026-12-02) | gallery and sideload | Avoid the Marketplace (ADR 0012). Open VSX terms [UNVERIFIED] |

Webview sandbox strings, verbatim:
```
webviewElement.ts:436   element.sandbox.add('allow-scripts', 'allow-same-origin', 'allow-forms', 'allow-pointer-lock', 'allow-downloads');
pre/index.html:1079     const sandboxRules = new Set(['allow-same-origin', 'allow-pointer-lock']);
pre/index.html:1080-1087 if (options.allowScripts) { sandboxRules.add('allow-scripts'); sandboxRules.add('allow-downloads'); }
                         if (options.allowForms) { sandboxRules.add('allow-forms'); }
pre/index.html:7-8      Content-Security-Policy: default-src 'none'; script-src 'sha256-97WX...' 'self'; frame-src 'self'; style-src 'unsafe-inline';
```
Reading: the outer frame has `allow-same-origin` to host an inner frame on a unique CDN origin; the content frame gets scripts only when `enableScripts`. For us: `allow-scripts` only, no same-origin (ADR 0004).

Measured packaging probe (real run, track-ide 4.12): `npx -y @vscode/vsce package --allow-missing-repository --skip-license` on helloworld-sample, `@vscode/vsce 4.1.1`: first run `ERROR  It's not allowed to use the 'vscode-samples' publisher.`; after `publisher=kmpstudio-probe`: `DONE  Packaged: helloworld-sample-0.0.1.vsix (13 files, 659.6 KB)`, 2.78 s real.

### 5.2 VS Code architecture map (verbatim excerpt, 31 lines)

```
src/vs/
  base/ (513 ts)   code/ (22 ts)   editor/ (918 ts)   platform/ (3879 ts)   server/ (33 ts)
  sessions/ (800 ts)   workbench/ (6077 ts)
src/vs/workbench/
  api/ (386 ts)  browser/ (169 ts)  common/ (42 ts)  contrib/ (4499 ts)  electron-browser/ (10 ts)  services/ (742 ts)
src/vs/workbench/browser/parts/
  activitybar/ (2)  auxiliarybar/ (2)  banner/ (1)  chat/ (1)  dialogs/ (3)  editor/ (56)  notifications/ (10)
  panel/ (2)  partGrid/ (7)  sessions/ (13)  sidebar/ (2)  statusbar/ (4)  titlebar/ (7)  views/ (9)
Top cross-layer imports (8369 non-test .ts files):
14698 workbench/contrib -> base         13520 workbench/contrib -> platform
 4978 platform -> base                   2935 workbench/contrib -> workbench/services
 2498 workbench/contrib -> editor        2266 workbench/services -> platform
 2012 editor -> base                     1952 workbench/services -> base
 1879 sessions -> platform               1657 workbench/contrib -> nls
 1657 sessions -> workbench/contrib      1597 sessions -> base
 1253 workbench/contrib -> workbench/common   1125 workbench/browser -> base
Most imported modules: 3648 vs/base/common/lifecycle | 2675 vs/nls | 2441 vs/base/common/uri
 2216 vs/platform/instantiation/common/instantiation | 1977 vs/base/common/event | 1323 vs/platform/log/common/log
```
(Condensed to fit; full lists in `track-ide/REPORT.md` section 2.) Entries: `src/main.ts`, `src/cli.ts`, `src/bootstrap-fork.ts`, `src/bootstrap-server.ts`, Rust `cli/`. Build/packaging: `package.json:7` runtime electron; CI `.github/workflows/pr-darwin-test.yml`, `build/azure-pipelines/darwin/product-build-darwin-cli.yml:161` (ESRP signing). Layering rule to mirror: platform services have no UI imports; contrib depends on services, never on each other. Mapping: `packages/agent`, `packages/devices` = platform; `packages/genui` = contrib-like; `apps/macos` = workbench.

### 5.3 Android Studio with a KMP lens (helper sheet, medium confidence)

Stable "Rabbit 2 | 2026.2.2", AGP 9.5.3; KMP plugin build `262.10968.206-AS` (2026-11-30) (`notes/android-studio-factsheet.md`).
- New project: KMP option from the JetBrains plugin (modules `androidApp`, `desktopApp`, `iosApp`, `shared`, `webApp`); Google's "Kotlin Multiplatform Shared Module" template adds KMP to an existing project (AGP 8.8.0+).
- Run/Debug: plugin generates per-target run configurations that "only trigger builds for the corresponding targets"; iOS simulator through Device Hub; physical iOS needs a Team ID.
- Device Manager: AVD create/launch, Wi-Fi pairing (Android 11+), Running Devices mirroring.
- Logcat query keys: `tag`, `package`, `process`, `message`, `level`, `age`, `line`, `name`, `is:crash`, `is:stacktrace`; `package:mine`; regex `tag~:` (https://developer.android.com/studio/debug/logcat, 2026-12-02). Buffer size and default filter: no numeric limit documented [UNVERIFIED]. Logcat is Android-only; no iOS log equivalent verified [UNVERIFIED].
- Debugger: line/method/field/exception/conditional/logging breakpoints; Attach to process (Java, Native LLDB, Dual).
- Gradle sync: JDK from `gradleJvm` in `.idea/gradle.xml`; sync-time numbers not documented [UNVERIFIED].
- Compose Preview: `@Preview` in `commonMain` from CMP 1.10.0; Hot Reload desktop JVM only.
- Verdict: Android Studio is the reference for KMP and stays the "Open in" target for debugging.

### 5.4 Xcode with a KMP lens (helper sheet, medium confidence, all runtime claims [INFERENCE])

- Xcode 27.2 is the latest non-beta by inference; requires macOS Tahoe 26.6. Simulators managed in Device Hub; CLI is `xcrun simctl`, physical devices `devicectl`.
- KMP integration: Run Script phase `./gradlew :<module>:embedAndSignAppleFrameworkForXcode`; "Based on dependency analysis" off; phase before Compile Sources; User Script Sandboxing off; IDE sets `OVERRIDE_KOTLIN_BUILD_IDE_SUPPORTED=YES`. Swift Export Beta (Kotlin 2.5.0+), SPM import Alpha.
- Signing: automatic with a team; paid program $99/yr (https://developer.apple.com/programs); simulator signing [UNVERIFIED].
- Legal: Xcode SLA (EA2002) "AUTHORIZED ONLY FOR EXECUTION ON AN APPLE-BRANDED PRODUCT RUNNING MACOS"; section 2.7 forbids non-Apple hardware. iOS build/run needs a real Mac; macOS-in-VM [UNVERIFIED].
- Validate on a Mac: `xcrun simctl help io`; `xcrun simctl list devices available -j`.
- JetBrains discontinued Swift IDE support in the KMP plugin (blog 2026-10-05, F18): iOS side stays in Xcode.

### 5.5 KMP 90 % workflow, VS Code flow, gaps

[INFERENCE] (no telemetry source; validate by interviewing 5 KMP developers or reading the JetBrains Developer Ecosystem survey): edit `commonMain`; run Android; run iOS; read logs; set a JVM/Android breakpoint; look at a Compose UI; fix Gradle/Xcode build errors. Everything else is rare.

VS Code KMP flow today: install `jetbrains.kotlin-server` (kotlin-lsp, Alpha). Debuggers `intellij_jvm`, `intellij_debugger` (deprecated), `intellij_gradle`; JVM only, no Kotlin/Native or iOS debug type (F08). Standalone server: 375,052,873 bytes packed, 1.2 GB unpacked; `./bin/intellij-server --version` returned `271.3588.0-EAP`; `--show-eula` returned `Bundle is malformed: EULA.txt is missing.`; `--eula=<hash>` required (probe, 2026-12-02). We did not accept the EULA, so the LSP trace stops there.

Conflict F09 (KMP support): README/RELEASES at the pinned commit list KMP Gradle import (`RELEASES.md:124`, LSP-1904, LSP-2237; `:351` AGP ClassCastException fix; `:550` Android import LSP-842). Marketplace page (2026-12-02) says "Support for Kotlin Multiplatform (KMP) projects is coming in the future releases." Repo wins (C6); the Marketplace sentence is [SUPERSEDED]. Practical KMP quality [UNVERIFIED]; validate: `./bin/intellij-server --stdio --eula=<hash>` on a project from https://kmp.jetbrains.com, send `initialize`, then `textDocument/hover` in `iosMain`.

Does VS Code KMP tooling shell out to gradle/emulator/simctl? (question from track-devices) Answer: no evidence it does. `rg -c -i "simctl|\badb\b|xcodebuild|gradlew|xcrun"` over the kotlin-lsp clone returned no matches; `rg -l simctl src extensions` over the vscode clone returned none. The only task type is `intellij_build` (via the LSP's own Gradle import). Gradle is driven inside the closed server [INFERENCE]. Run-on-device is therefore manual in VS Code. Validation: run the server with `--stdio` and trace spawned processes with `dtruss`/`strace -f`.

Gap table (VS Code + kotlin-lsp vs Android Studio + KMP plugin):

| Capability | VS Code + kotlin-lsp | Android Studio + KMP plugin |
|---|---|---|
| Kotlin completion/diagnostics in `commonMain` | yes | yes |
| JVM/Android debugging | `intellij_jvm` | native |
| Kotlin/Native iOS debugging | none (F08) | via plugin |
| Run configs per target | none (manual tasks) | auto-generated, simulator list |
| Logcat, Device Manager, Layout Inspector | absent | present |
| Compose Preview | absent [UNVERIFIED] | `@Preview` in `commonMain` (CMP 1.10.0) |
| Swift editing | absent | discontinued (F18) |
| Maturity | Alpha, partly closed, "read-only mirror" | stable |

### 5.6 Minimal KMP UX and milestone map

1. Create project (M1/M4 prerequisite): wizard downloads a template from https://kmp.jetbrains.com into a chosen folder. Preflight checks `java -version`, `adb version`, `xcodebuild -version`, `./gradlew --version` (the four checks of the KMP plugin 0.9 preflight, helper sheet). Template download endpoint not documented as a stable API [UNVERIFIED]; validate in a browser network trace.
2. Run Android and iOS (M4, M5): target dropdown from `adb devices -l` and `xcrun simctl list devices available -j`. Android: `./gradlew :composeApp:installDebug` then `adb shell am start -n <pkg>/.MainActivity`. iOS: build with `xcodebuild` or Gradle `embedAndSignAppleFrameworkForXcode`, then `xcrun simctl install booted <app>` and `xcrun simctl launch booted <bundleId>`. Exact flags [UNVERIFIED]; validate on a Mac with `xcrun simctl help`. Gradle task names depend on the template (`composeApp`).
3. Unified logs (M4/M5): one panel. Android `adb logcat -v threadtime` with the filter subset `tag:`, `level:`, `package:`, `age:`, `message:`, `is:crash`. iOS `xcrun simctl spawn booted log stream --predicate 'process == "iosApp"'` [UNVERIFIED flags]. Query syntax copied from Logcat (5.3).
4. Breakpoints: MVP = "Open in Android Studio" and "Open in Xcode" buttons. DAP client for JVM later; Kotlin/Native iOS debugging not attempted.
5. Shared preview: Compose Hot Reload desktop window (JVM, Kotlin 2.1.20+) or a screenshot from the device pipeline; Hot Reload from VS Code [UNVERIFIED]; validate `./gradlew hotRunJvm`.
6. Chat-first: the agent edits code, calls Gradle as a tool, GenUI card shows build result with Run/Stop buttons whose events return to the agent (M2, M6).
Not built: editor, Swift support, Instruments, Layout Inspector, remote dev, settings sync, marketplace.

| Piece | Milestone |
|---|---|
| Preflight, create project | M1 |
| Run, logs on Android | M4 |
| Run, logs on iOS | M5 |
| Build-result card, Run/Stop | M6 |
| JVM DAP, Hot Reload | post-MVP |

### Validation items

1. Accept the kotlin-lsp EULA yourself, run the `initialize`/`hover` trace in `iosMain` (5.5).
2. `./gradlew :composeApp:assembleDebug --console=plain` on a generated KMP project (Gradle missing on the research host).
3. Mac: `xcrun simctl help io`, `list devices available -j`, `boot`, `io booted screenshot /tmp/a.png`.
4. Trace child processes of `intellij-server --stdio` to settle the shell-out question.
5. Interview 5 KMP developers to validate the 90 % workflow.
6. Copilot third-party backend use: read GitHub Copilot product terms (not done).
7. Track-devices vs track-ide disagreement about Claude Desktop's `simctl io recordVideo`: no Apple-primary doc found; `xcrun simctl help io` on a Mac.

### Conflicts resolved in this section

- F09/C6: KMP in kotlin-lsp; repo (`RELEASES.md:124`) wins; Marketplace "coming" text [SUPERSEDED].
- Webview sandbox: VS Code includes `allow-same-origin`; we adopt `allow-scripts` only. Not a conflict of facts, a divergence by design (ADR 0004).

### Sources used in this section

- `/home/lomartins/research/agent-studio/track-ide/REPORT.md` (sections 0-11), `findings.json`, `notes/android-studio-factsheet.md`, `notes/xcode-factsheet.md`
- `/home/lomartins/research/agent-studio/track-devices/REPORT.md` section 8
- Local clones `~/.hermes/cache/scratch/ide-src/{vscode,kotlin-lsp}` (searches 2026-12-02)
- URLs accessed 2026-12-02: https://developer.android.com/studio/debug/logcat, https://code.visualstudio.com/docs/editor/extension-marketplace, https://kmp.jetbrains.com, https://developer.apple.com/programs

<!-- section complete -->
