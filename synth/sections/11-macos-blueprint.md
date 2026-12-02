## 11. macOS blueprint plus phased MVP

Repo docs: `kmp-ai-studio/docs/architecture.md`, `docs/milestones.md`, `docs/mvp-1000-devs.md`. Decisions: ADR 0001 (native SwiftUI), 0002 (store), 0008 (telemetry and privacy). Specs: `specs/M0-repo-and-adrs.md`, `specs/M1-chat.md`.

### 11.1 Why native SwiftUI (ADR 0001)

| Evidence | Source |
|---|---|
| Claude Desktop is Electron + Vite: `resources/app.asar` with `.vite/build/index.pre.js` main and a 5.2 MB shared chunk | track-chat-b section 1.2, static read of 1.24012.9 |
| Linux repackage of Claude Desktop on this host: 214 MB on disk | `du -sh /opt/claude-desktop`, synthesis, 2026-12-02 (macOS bundle [UNVERIFIED]: `du -sh /Applications/Claude.app`) |
| Coucou: Swift 6 SwiftUI + AppKit, XcodeGen `NotchBuddy/project.yml`; Tauri 2 only for Windows/Linux | track-chat-b section 3, coucou f374e781 |
| Coucou release: XcodeGen -> Release build -> `notarytool` -> staple | `scripts/release.sh` L93-131 (track-chat-b section 10.3) |
| Paperclip and OpenBot are web stacks; Paperclip needs Postgres (embedded supervisor), listed by track-chat-a as "avoid for a desktop app" | track-chat-a sections 2.2, 2.5 |

Decision: one SwiftUI process, macOS 14+, Foundation-only Swift packages for all logic. Alternatives rejected: Electron (footprint, native modules needed anyway for ScreenCaptureKit, Keychain, TCC), Tauri 2 (still a web UI plus a Rust side for macOS-only features; kept as the Windows/Linux path), Compose Multiplatform desktop (JVM startup and memory [INFERENCE; validate with a packaged hello-world]), Coucou-style TypeScript sidecar (second runtime to sign and update).

### 11.2 Process model and modules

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

| Module | Path | Tests (Docker swift:latest 6.4.3, 2026-12-02) |
|---|---|---|
| AgentKit | `packages/agent` | `Executed 30 tests, with 0 failures` |
| GenUIKit | `packages/genui` | `Executed 22 tests, with 0 failures` |
| DeviceKit | `packages/devices` | `Executed 9 tests, with 0 failures` |
| L10nKit | `packages/i18n` | `Executed 17 tests, with 0 failures` |
| App | `apps/macos` (`project.yml`, XcodeGen) | not built yet; needs a Mac [UNVERIFIED] |

Provider adapters behind `ModelProvider` (`packages/agent/Sources/AgentKit/AgentLoop.swift:34`, `func complete(_ request: ModelRequest) async throws -> ModelResponse`):
1. Direct BYOK HTTPS (default). We own the loop, so the round counter and stop reasons are ours (ADR 0003).
2. `claude -p --output-format stream-json` subprocess for users on a Claude plan; `--max-turns` is a second guard (track-chat-a: Paperclip spawns `claude -p ... --dangerously-skip-permissions` without `--max-turns`, `board-chat.ts:255`; we pass it).
3. `codex app-server` JSON-RPC; Codex has no turns flag, bounded by token budget (`core/src/config/mod.rs:1323` @ codex 76d282a) and exec timeout; our round counter wraps it.

### 11.3 One message and one tool call through our stack

Event names are the real cases of `packages/agent/Sources/AgentKit/AgentEvent.swift` (wire methods in parentheses).

1. User presses Enter. `ChatViewModel` resolves limits (`Config.swift`: command > session > project > user > default 25), estimates cost with `CostEstimator` and the active `PriceTable` row, shows the estimate under the composer.
2. `AgentLoop.run` emits `turnStarted` (`turn/started`) -> store inserts a `turns` row; mascot switches to thinking.
3. Round 1: provider streams text. `itemStarted` (`item/started`) then `itemDelta` (`item/delta`) events; the view model batches deltas every 30-50 ms on the main actor; nothing is written yet.
4. Model requests `run_gradle(:composeApp:assembleDebug)`. If the tool needs approval, `approvalRequested` (`approval/requested`) shows a card; the decision is written to `audit_events`.
5. `ToolExecutor.execute` runs `./gradlew` through `Process`; output streams into a tool item. `itemCompleted` (`item/completed`) -> store inserts the `items` row (FTS updated by trigger).
6. Round counter increments after the model call and its tool calls finish (ADR 0003). If `rounds == maxRounds`, the loop stops with `round_limit` and the UI offers Continue (+50%, max 200) or Stop.
7. Round 2: model answers with a GenUI `build_result` envelope. GenUIKit validates (64 KiB cap, depth <= 6, closed catalog, ADR 0004) and the native view renders with the host context (theme, locale).
8. `turnCompleted(turnId, stopReason, usage, rounds)` (`turn/completed`) -> store updates `turns`, inserts one `usage_events` row (int64 micro-USD, `price_table_version`, `usage_kind`, `fallback`); cost meter and status bar update; mascot success toast.
9. Stop/Esc at any point cancels the Swift `Task`; `AgentLoop` maps cancellation to `user_cancel` (`StopReason.swift:9`, `AgentLoop.swift:84,110`); the partial item is saved as interrupted.

### 11.4 Persistence (ADR 0002)

GRDB.swift (MIT, "Copyright (C) 2015-2025 Gwendal Roué", https://github.com/groue/GRDB.swift LICENSE, accessed 2026-12-02), SQLite WAL at `~/Library/Application Support/KMPAIStudio/store.sqlite`. Tables `threads`, `turns`, `items`, `items_fts` (FTS5), `usage_events`, `audit_events`, `settings`. Items are written on `item/completed`; deltas stay in memory. Migrations via `DatabaseMigrator`, never edited after release. Raw provider transcripts are not stored by default (optional per-workspace debug JSONL).

Compared: Codex thread/turn/item over app-server with persisted rollouts (`RolloutBudgetConfig` L1432; on-disk format [UNVERIFIED]); Claude Code `.jsonl` transcripts resumable by session id (track-chat-b 1.2); OpenBot `node:sqlite` `DatabaseSync` (`agent-database-host.ts:4,113`); Paperclip Postgres. SwiftData/Core Data rejected: not testable from Foundation-only packages on Linux, no FTS5.

### 11.5 Security, permissions, privacy (ADR 0008)

- Keys in Keychain only (`kSecClassGenericPassword`, service `KMPAIStudio`), never in config, logs or the store. Coucou does the same for BYOK (track-chat-b section 3).
- Telemetry opt-in, off by default, counters only; no prompt, output, code, path, screenshot or key leaves the Mac except to the user's chosen model provider. Team/Enterprise sync metadata-only usage events.
- Hardened runtime, Developer ID, notarized (`xcrun notarytool submit --wait`, `xcrun stapler staple`).
- No App Sandbox: the app spawns `adb`, `emulator`, `xcrun`, `idb_companion`, `./gradlew` and user CLIs [INFERENCE; validate by enabling `com.apple.security.app-sandbox` in a test build and running `Process` on `/usr/bin/xcrun simctl list`].
- TCC: Screen Recording for ScreenCaptureKit Simulator capture (M5 live view; `NSScreenCaptureUsageDescription` in `apps/macos/project.yml`). Accessibility not needed when input goes through idb. Apple Events optional (raise the Simulator window).
- GenUI HTML escape hatch: WKWebView, no network, CSP `default-src 'none'` (ADR 0004).

### 11.6 Packaging and updates

XcodeGen spec `apps/macos/project.yml` (XcodeGen license MIT per GitHub license API, accessed 2026-12-02) -> `xcodebuild archive` -> Developer ID export -> notarize -> staple -> DMG -> Sparkle 2 appcast. Sparkle README: "Updates are verified using EdDSA signatures and Apple Code Signing" (https://github.com/sparkle-project/Sparkle, accessed 2026-12-02). `locales/` is bundled as a folder resource so adding a locale needs no code change (ADR 0011).

### 11.7 Performance targets (targets, not measurements)

| Metric | Target | Measure in M7 with |
|---|---|---|
| Cold start to interactive | < 1.0 s, Apple silicon | `os_signpost` main -> first chat frame; Instruments App Launch |
| Idle RSS, one empty thread | < 150 MB | `footprint KMPAIStudio` |
| App overhead on first token | < 50 ms over provider TTFT | signpost send -> first `itemDelta` rendered |
| Transcript scroll | 60 fps at 2,000 items | Instruments Animation Hitches |
| Device frames (poll MVP) | Android ~5 fps, iOS ~2-4 fps | DeviceKit frame counter; track-devices section 8 estimates [INFERENCE] |

### 11.8 Milestones M0-M9

| # | Milestone | Spec | Depends on | Effort (junior-days) | State at generation |
|---|---|---|---|---|---|
| M0 | Repo and ADRs | `specs/M0-repo-and-adrs.md` | none | 1 | ADRs 0001-0012 written; `scripts/test-all.sh` all PASS |
| M1 | Chat | `specs/M1-chat.md` | M0 | 6 | app shell not started |
| M2 | Agents with configurable rounds | `specs/M2-agents-configurable-rounds.md` | M1 | 2 | AgentKit ready |
| M3 | Unified billing | `specs/M3-unified-billing.md` | M1, M2, M7 estimator | 5-7 (+3-5 provider billing) | price table + usage events ready |
| M4 | Android devices | `specs/M4-android-devices.md` | M1 | 5 (week-1 MVP 2) | DeviceKit Android adapter ready |
| M5 | iOS devices | `specs/M5-ios-devices.md` | M1, M4 protocol | 5 (week-1 MVP 3) | DeviceKit iOS adapter ready |
| M6 | GenUI | `specs/M6-genui.md` | M1, M2 | 5 | GenUIKit ready |
| M7 | Cost and performance | `specs/M7-cost-and-performance.md` | M2, M3 | 4 | estimator ready |
| M8 | Design, mockup, mascot | `specs/M8-design-mockup-mascot.md` | M1 | 4 | mockup done; SwiftUI port pending |
| M9 | UI i18n | `specs/M9-ui-i18n.md` | M1, M8 | 3 | L10nKit + 3 dictionaries ready |

Total about 40-47 junior-days. Critical path to closed beta: M0 -> M1 -> M2 -> M4 -> M5 -> M8 -> M9; M3 and M6 in parallel by a second developer.

### 11.9 MVP plan for 1000 developers

Full plan: `kmp-ai-studio/docs/mvp-1000-devs.md`.

| Phase | Users | Length | Exit gate |
|---|---|---|---|
| Internal alpha | ~20 | 2 weeks | crash-free sessions >= 98%; no data-loss bug open; Stop within 1 s |
| Closed beta | ~200 | 4 weeks | crash-free >= 99%; p95 app overhead on first token < 50 ms; ledger cost visible; top 10 issues fixed |
| GA | 1000 | ongoing | weekly active >= 60% of seats; crash-free >= 99.5%; refund rate < 3% |

All gates are targets. Crash-free comes from opt-in data; report the opt-in rate with it.

Server side stays small: website + checkout, license/seat service (offline grace 14 days), Sparkle feed on static hosting, opt-in telemetry and crash endpoints, Team workspace service after GA. Under BYOK, model traffic never passes through our servers.

Cost at 1000 developers [INFERENCE, arithmetic shown]:
- BYOK infra: update egress = 40 MB DMG target x 1000 users x 2 releases/month = 80 GB/month, priced at the CDN's per-GB rate (quote needed); license checks about 30,000 small requests/month; Apple Developer Program fee (https://developer.apple.com/programs/, re-check before budgeting).
- Revenue at 1000 Starter seats: 1000 x $19 = $19,000/month list.
- Token spend per seat-month (the user's bill under BYOK). Worked example from section 4.5: 2.0M input at 70% cache hit plus 0.4M output, with the 0.6M uncached input written once at the 5-minute tier (1.25x). Prices from `price-table.json` 2026-12-02. Results: Haiku 5.5 $0.289; Sonnet 5.5 0.6M x $2 x 1.25 + 1.4M x $0.10 + 0.4M x $10 = $5.64; Opus 5.5 $11.28.
- Managed pool (Team, only after partner agreements): $12/seat/month pooled credit. At the Sonnet example, 1000 seats consume $5,640 of the $12,000 pool. A user at 10x volume costs $56.40: $12 comes from the pool and the remaining $44.40 is overage, billed at list + 15% = $51.06. The admin hard cap bounds our exposure.

Support: assume 5% of active users open a ticket per month = 50/month [INFERENCE]; expected top causes are emulator/Simulator setup, TCC Screen Recording, API 401/429 and Gradle sync. Mitigation: preflight checks (ADR 0012) and error cards with copyable fix commands, docs in pt-BR/en/es.

Success metrics: weekly active / seats; turns per active dev; stop-reason mix (`completed`, `round_limit`, `user_cancel`); median and p90 cost per active dev; time from new KMP project to running on Android and iOS (target < 10 minutes on a prepared Mac); crash-free sessions.

### Conflicts resolved in this section

- An early synthesis draft of 11.9 and of `docs/mvp-1000-devs.md` used the track-business figures "Sonnet 5.5 $5.34, Haiku 5.5 $0.27, Opus 5.5 $10.68". These are [SUPERSEDED] by section 4.5 (C2): they leave out the 1.25x cache-write premium on the 0.6M uncached input. The current figures are $5.64, $0.289 and $11.28, and `CostTests.testSonnet55Example` asserts $5.64.
- Coucou persistence: an early ADR 0002 draft said "no chat database; state in memory and settings files" [SUPERSEDED]. Track-chat-b does not document it; now marked [UNVERIFIED] with the validation grep.
- Codex persistence: an early ADR 0002 draft stated "JSONL rollout files" as fact [SUPERSEDED]; track-chat-b cites only `RolloutBudgetConfig`; format marked [UNVERIFIED] with `ls -R ~/.codex/sessions`.

### Validation items

- Build the app shell on a Mac: `cd kmp-ai-studio/apps/macos && xcodegen generate && xcodebuild -scheme KMPAIStudio -destination 'platform=macOS' build`.
- CI runner label and Swift version on GitHub Actions `macos-14` (first CI run of `scripts/test-all.sh`).
- App Sandbox inference (11.5) and every performance target (11.7) need measurement in M7.
- Claude Desktop macOS bundle size.

### Sources used in this section

- agent-studio `track-chat-b/REPORT.md` sections 1.2, 2, 3, 10.3; `track-chat-a/REPORT.md` sections 2.2, 2.5, 7.1-7.2; `track-devices/REPORT.md` sections 6, 8; `track-business/REPORT.md` sections 4-6 (2026-12-02)
- GRDB.swift: https://github.com/groue/GRDB.swift (LICENSE, README; accessed 2026-12-02)
- Sparkle: https://github.com/sparkle-project/Sparkle (README; accessed 2026-12-02)
- XcodeGen: https://github.com/yonaskolb/XcodeGen (license via GitHub API; accessed 2026-12-02)
- Apple notarization: https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution ; Keychain Services: https://developer.apple.com/documentation/security/keychain_services
- Synthesis measurements: `scripts/test-all.sh` summary, `du -sh /opt/claude-desktop` (2026-12-02)

<!-- section complete -->
