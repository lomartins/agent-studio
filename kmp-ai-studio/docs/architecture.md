# Architecture

Decisions: `docs/adr/`. Milestones: `docs/milestones.md`. Design: `docs/design-system.md`. Report: agent-studio `synth/FINAL-REPORT.md` section 11.

## 1. Process model

One SwiftUI app process. Everything else is a child process or an HTTPS call. No local server, no Node runtime.

```
+---------------------------------------- KMPAIStudio.app (SwiftUI, macOS 14+) ----------------------------------------+
|  Views (Chat, Sidebar, Dock: Devices/Code/GenUI, Settings)  <- L10nKit (locales/*.json)  <- Theme.swift (tokens)       |
|        |  @Observable view models (MainActor)                                                                         |
|        v                                                                                                              |
|  AgentKit (actor AgentLoop) ---- events ----> Store (GRDB SQLite WAL)    GenUIKit (validate -> native view | WKWebView)|
|   | ModelProvider               ToolExecutor                                    DeviceKit (DeviceController)          |
+---|-----------------------------|-------------------------------------------------------|------------------------------+
    | HTTPS (BYOK, Keychain)      | Process (Foundation)                                  | Process / ScreenCaptureKit
    v                             v                                                       v
 api.anthropic.com           claude -p --output-format stream-json                    adb, emulator -no-window -grpc
 api.openai.com              codex app-server (JSON-RPC over stdio)                   xcrun simctl, idb / idb_companion
                             ./gradlew, xcodebuild                                    Simulator.app window (capture)
```

Provider adapters behind `ModelProvider` (`packages/agent/Sources/AgentKit/AgentLoop.swift:34`):
- Direct BYOK HTTPS (default; we own the loop and the round counter).
- `claude -p --output-format stream-json` subprocess (user's Claude plan; provider max-turns is a second guard) [subscription use subject to provider terms, see `docs/business-plans.md`].
- `codex app-server` JSON-RPC subprocess (Codex has no turns flag; bounded by token budget and exec timeout, track-chat-b `core/src/config/mod.rs:1323`).

## 2. Modules

| Module | Path | Owns | Depends on |
|---|---|---|---|
| AgentKit | `packages/agent` | agent loop, round policy, stop reasons, events, price table, cost estimator, usage events, config resolution | Foundation |
| GenUIKit | `packages/genui` | envelope schema, catalog, validator, host context, event bridge, partial-stream assembly | Foundation |
| DeviceKit | `packages/devices` | `DeviceController` protocol, Android adapter (adb/emulator), iOS adapter (simctl/idb), command builders, state machine | Foundation |
| L10nKit | `packages/i18n` | locale catalog, resolver, ICU subset, CLDR plurals, formatters | Foundation |
| App | `apps/macos` | SwiftUI views, view models, GRDB store, Keychain, providers, ScreenCaptureKit, Sparkle | the 4 packages, GRDB, Sparkle |

Rule: packages never import SwiftUI/AppKit, so they test on Linux (Docker `swift:latest`) and macOS.

## 3. Event protocol (UI <-> engine)

Modeled on Codex app-server and VS Code Agent Host Protocol (track-chat-b, track-ide). Cases in `packages/agent/Sources/AgentKit/AgentEvent.swift`:

| Wire method | Case | Store write |
|---|---|---|
| `thread/started` | `threadStarted(threadId)` | insert `threads` |
| `turn/started` | `turnStarted(threadId, turnId)` | insert `turns` |
| `item/started` | `itemStarted(turnId, item)` | none (in memory) |
| `item/delta` | `itemDelta(turnId, itemId, text)` | none (in memory, batched UI updates) |
| `item/completed` | `itemCompleted(turnId, item)` | insert `items` (+ FTS) |
| `approval/requested` | `approvalRequested(turnId, request)` | insert `audit_events` on decision |
| `turn/completed` | `turnCompleted(turnId, stopReason, usage, rounds)` | update `turns`, insert `usage_events` |

## 4. Persistence

ADR 0002. `~/Library/Application Support/KMPAIStudio/store.sqlite`, WAL. Tables `threads`, `turns`, `items`, `items_fts` (FTS5), `usage_events`, `audit_events`, `settings`. Config files: user `~/Library/Application Support/KMPAIStudio/config.json`, project `<repo>/.kmp-ai-studio/config.json`, schema `config/config.schema.json`.

## 5. Security and permissions

- Keys: Keychain only (ADR 0008).
- Hardened runtime on; Developer ID signing; notarized with `xcrun notarytool submit --wait` then `xcrun stapler staple` (same path as Coucou `scripts/release.sh` L93-131, track-chat-b).
- No App Sandbox: the app must spawn `adb`, `emulator`, `xcrun`, `idb_companion`, `./gradlew` and user CLIs from arbitrary paths; a sandboxed app cannot exec binaries outside its container without user-selected access to each [INFERENCE; validate by enabling `com.apple.security.app-sandbox` in a test build and running `Process` on `/usr/bin/xcrun simctl list`].
- TCC: Screen Recording (ScreenCaptureKit Simulator capture, M5 live view). Accessibility only if we synthesize input into the Simulator window instead of idb (not planned). Automation (Apple Events) only to raise the Simulator window, optional.
- GenUI HTML escape hatch: WKWebView with no network, no file access, CSP `default-src 'none'` (ADR 0004).

## 6. Performance targets (targets, not measurements)

| Metric | Target | How to measure (M7) |
|---|---|---|
| Cold start to interactive window | < 1.0 s on Apple silicon | `os_signpost` from `main` to first chat frame; Instruments App Launch |
| Idle RSS, one empty thread | < 150 MB | `footprint KMPAIStudio` or Activity Monitor "Memory" |
| First token latency overhead added by the app | < 50 ms over provider TTFT | signpost request send -> first `itemDelta` rendered, minus provider-reported TTFT |
| Transcript scroll | 60 fps with 2,000 items | Instruments Animation Hitches |
| Device frame (poll MVP) | Android ~5 fps, iOS ~2-4 fps | DeviceKit frame counter (track-devices section 8 estimates) |

## 7. Packaging and updates

XcodeGen (`apps/macos/project.yml`) -> `xcodebuild archive` -> export Developer ID -> notarize -> staple -> DMG -> Sparkle 2 appcast signed with EdDSA (`generate_appcast`). Release checklist lives in M0/M7 follow-ups.
