# KMP IDE blueprint

Status: product document derived from FINAL-REPORT section 5. Evidence date 2026-12-02. Pins: microsoft/vscode `045ab5fb`, Kotlin/kotlin-lsp `012a02c9`. Decision record: ADR 0012. Xcode and iOS runtime statements are [INFERENCE] (no macOS on the research host).

## 1. Scope

kmp-ai-studio is a chat-first studio with device panes. It is not an editor. A KMP developer edits Kotlin in Android Studio, IntelliJ or any editor and uses the studio to ask the agent to change code, run Android and iOS targets, read logs, and preview results.

## 2. What the developer does 90 % of the time [INFERENCE]

Edit `commonMain`; run Android; run iOS; read logs; set a JVM/Android breakpoint; look at a Compose UI; fix Gradle or Xcode build errors. Validation: interview 5 KMP developers or read the JetBrains Developer Ecosystem survey.

## 3. Minimal UX

| Feature | Behavior | Milestone |
|---|---|---|
| Create project | Download a template from https://kmp.jetbrains.com into a chosen folder. Preflight: `java -version`, `adb version`, `xcodebuild -version`, `./gradlew --version`. | M1 |
| Target dropdown | Android from `adb devices -l`; iOS from `xcrun simctl list devices available -j`. | M4, M5 |
| Run Android | `./gradlew :composeApp:installDebug`, then `adb shell am start -n <pkg>/.MainActivity` [UNVERIFIED task name; depends on template]. | M4 |
| Run iOS | Gradle `embedAndSignAppleFrameworkForXcode` via `xcodebuild`, then `xcrun simctl install booted <app>` and `xcrun simctl launch booted <bundleId>` [UNVERIFIED; validate on a Mac]. | M5 |
| Unified logs | One panel. Android: `adb logcat -v threadtime`; iOS: `xcrun simctl spawn booted log stream --predicate 'process == "iosApp"'` [UNVERIFIED flags]. Filter subset from Logcat: `tag:`, `level:`, `package:`, `age:`, `message:`, `is:crash`. | M4, M5 |
| Breakpoints | Buttons "Open in Android Studio" and "Open in Xcode". No debugger in MVP. | M4, M5 |
| Preview | Device screenshot pipeline; Compose Hot Reload desktop window later [UNVERIFIED: `./gradlew hotRunJvm`]. | M6 |
| Chat build card | GenUI card with build result, Run and Stop; events return to the agent. | M6 |

## 4. Not built

Embedded editor, Swift support (JetBrains discontinued it in the KMP plugin, blog 2026-10-05), Instruments, Layout Inspector, remote development, settings sync, marketplace.

## 5. Reference tools

- VS Code: layered TypeScript; 11 layout parts (`layoutService.ts:21-32`); extension host with lazy activation (`extHostExtensionActivator.ts:217`); DAP adapters as child processes (`debugAdapter.ts:113-119,286-290`). Copy vocabulary only.
- kotlin-lsp (Alpha): VS Code extension `jetbrains.kotlin-server`; JVM-only debuggers `intellij_jvm`, `intellij_gradle`; standalone 375 MB packed, 1.2 GB unpacked; requires `--eula=<hash>`; KMP import in `RELEASES.md:124` while the Marketplace says "coming". Repo wins; quality [UNVERIFIED]. No process-spawn code for adb, simctl, xcodebuild or gradlew was found in the clone (`rg` returned no matches).
- Android Studio: KMP plugin auto-generates per-target run configurations; Device Manager; Logcat query keys `tag`, `package`, `process`, `message`, `level`, `age`, `line`, `name`, `is:crash`, `is:stacktrace`. Reference and "Open in" target.
- Xcode: Run Script phase `./gradlew :<module>:embedAndSignAppleFrameworkForXcode`; license restricts execution to Apple-branded hardware running macOS, so iOS needs a real Mac.

## 6. Preflight checklist (M1)

1. `java -version` reports 17 or later. 2. `adb version` works. 3. `xcodebuild -version` reports Xcode 26 or later. 4. `./gradlew --version` works in the project. A failed check shows the exact install hint and blocks only the affected target.

## 7. Validation items

1. kotlin-lsp trace in `iosMain` after accepting the EULA yourself.
2. `./gradlew :composeApp:assembleDebug --console=plain` on a generated project.
3. On a Mac: `xcrun simctl help io`, `list devices available -j`, `boot`, `io booted screenshot /tmp/a.png`.
4. Template endpoint stability at kmp.jetbrains.com.
5. Interview 5 KMP developers.
