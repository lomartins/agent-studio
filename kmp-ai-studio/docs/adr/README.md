# Architecture Decision Records

Template: Status, Context, Decision, Considered alternatives, Consequences, Links to code and sources. Accepted ADRs are not edited; a new ADR supersedes an old one and the old one's Status becomes "Superseded by ADR NNNN".

The brief mandates 11 ADRs (0001-0011). ADR 0012 is an extra one recorded because the KMP IDE scope decision (no embedded editor) constrains M1-M5.

| ADR | File | Decision (one line) |
|---|---|---|
| 0001 | `0001-native-swiftui-vs-tauri-vs-electron.md` | Native SwiftUI, macOS 14+, Foundation-only Swift packages; no Electron/Node; Developer ID + notarization, no App Sandbox, Sparkle updates. |
| 0002 | `0002-chat-store-and-persistence.md` | GRDB SQLite (WAL) with Codex-style thread/turn/item tables, FTS5 search, int64 micro-USD money columns, numbered migrations. |
| 0003 | `0003-agent-loop-and-round-limit.md` | Own agent loop in AgentKit; counts rounds (model call + its tools), default 25, precedence command > session > project > user > default; stop reasons are a closed enum. |
| 0004 | `0004-genui-protocol.md` | Versioned JSON envelope over a closed 11-component native catalog, validated before render; MCP Apps `ui://` HTML only in a sandboxed WKWebView escape hatch. |
| 0005 | `0005-android-device-strategy.md` | Headless AVD + adb (screencap polling, input, logcat) in week 1; scrcpy/gRPC live stream later; one `DeviceController` protocol. |
| 0006 | `0006-ios-device-strategy.md` | `xcrun simctl` (screenshot polling, openurl, log stream) + idb for input in week 1; ScreenCaptureKit live view as stretch. |
| 0007 | `0007-business-plans-and-byok.md` | BYOK default on all plans; Starter $19, Team $39, Enterprise from $79 per seat; managed pool only under a partner agreement. |
| 0008 | `0008-telemetry-and-privacy.md` | Local-first ledger; telemetry opt-in and counters only; no content leaves the Mac except to the chosen model provider; keys in Keychain. |
| 0009 | `0009-cost-and-performance-optimization.md` | int64 micro-USD, versioned price table, economy defaults (Haiku 5.5 first, escalate by rule), cache-aware estimates, measured p50/p95 per model. |
| 0010 | `0010-design-system-layout-and-mascot.md` | Stone + jewel tokens with measured AA contrast, 5-region layout, original mascot Berilo/Beryl with 3 moods. |
| 0011 | `0011-ui-i18n-strategy.md` | Flat-key JSON per locale at `locales/`, ICU subset, CLDR plurals, fallback active -> base -> en -> key, pt-BR default; add a locale with one file and one test. |
| 0012 | `0012-kmp-ide-scope-no-embedded-editor.md` | No embedded editor or kotlin-lsp in MVP; wizard, preflight, run on Android/iOS, unified logs, "Open in Android Studio/Xcode" for debugging. |
