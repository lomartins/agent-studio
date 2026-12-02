# ADR 0012: KMP IDE scope, no embedded editor

## Status

Accepted (W8 synthesis, 2026-12-02). Revisit after M6 if user interviews show editing inside the studio is a top-3 request.

## Context

- VS Code is a layered TypeScript monolith of about 8,369 non-test files under `src/vs` (track-ide section 2). Its editor is Monaco; its Marketplace terms limit use to Visual Studio family products (track-ide F23) and Code-OSS ships no gallery (`product.json` has no `extensionsGallery`, F06).
- kotlin-lsp (`012a02c9`) is Alpha, partly closed source. Standalone bundle 375,052,873 bytes packed, 1.2 GB unpacked; it refuses to start without `--eula=<hash>` (probe 2026-12-02: `Bundle is malformed: EULA.txt is missing.`). Debuggers are JVM-only (`intellij_jvm`, `intellij_gradle`). KMP import is in `RELEASES.md:124`, while the Marketplace says KMP "is coming" (conflict C6, repo wins).
- JetBrains discontinued Swift IDE support in the KMP plugin (blog 2026-10-05, F18).
- Xcode's license restricts execution to Apple-branded hardware running macOS (Xcode SLA EA2002; helper-sourced, medium confidence).
- Android Studio plus the KMP plugin already provide run configurations, Logcat, Device Manager and debuggers.
- Our value is the chat-first workflow and device panes (decisions B5, B13), not text editing.

## Decision

1. The app has no embedded code editor and bundles no kotlin-lsp in the MVP.
2. KMP UX = project template wizard (https://kmp.jetbrains.com), preflight (java, adb, Xcode, Gradle), target dropdown, run on Android and iOS, unified logs, "Open in Android Studio" and "Open in Xcode" for debugging.
3. The agent edits files through its own file tools and shows diffs as GenUI cards; users edit in their IDE.
4. kotlin-lsp may be used later only as a user-installed, user-accepted optional integration, never redistributed.
5. No VS Code Marketplace use. No extension API in the MVP.

## Considered alternatives

- Monaco in WKWebView: rejected; a JS editor inside a native app adds a runtime and still lacks Kotlin semantics without an LSP.
- Embedded kotlin-lsp: rejected; EULA hash gate (legal read required), 1.2 GB footprint, Alpha status, JVM-only debug.
- A VS Code extension instead of an app: rejected; loses native macOS integration (Keychain, notarized adb/simctl process control, ScreenCaptureKit) and ties distribution to the Marketplace terms.
- Native Swift editor: rejected; JetBrains dropped Swift support, large effort.
- Fork Code-OSS: rejected; 8,369-file TypeScript tree, no gallery, Electron runtime contradicts ADR 0001.

## Consequences

- Smaller scope: no language server lifecycle, no debugger UI in the MVP.
- Debugging leaves the app (Open in Android Studio/Xcode). Users need those tools installed; preflight reports it.
- iOS targets require a real Mac (Xcode SLA); documented in the setup spec.
- Revisit points: a DAP client for JVM, optional kotlin-lsp integration, Compose Hot Reload window.
- Open items: validate kotlin-lsp KMP quality [UNVERIFIED]; interview KMP developers on the 90 % workflow [INFERENCE].

## Links to code and sources

- microsoft/vscode `045ab5fb`: `src/vs/workbench/services/layout/browser/layoutService.ts:21-32`; `src/vs/workbench/contrib/debug/node/debugAdapter.ts:113-119,286-290`; `src/vs/workbench/api/common/extHostExtensionActivator.ts:217`
- Kotlin/kotlin-lsp `012a02c9`: `RELEASES.md:124,351,550`; `kotlin-vscode/package.json`
- `track-ide/REPORT.md` sections 4.12, 6, 7, 8; `track-ide/notes/{android-studio,xcode}-factsheet.md`
- https://code.visualstudio.com/docs/editor/extension-marketplace (accessed 2026-12-02)
- `docs/kmp-ide-blueprint.md`, `docs/adr/0001-native-swiftui-vs-tauri-vs-electron.md`
