# W8 synthesis: binding decisions and conflict register

Status: binding for every synthesis sub-worker. Written by the W8 orchestrator on 2026-12-02 after reading all `shared/from-*.md`.
Rule: cited source code wins. The losing claim is quoted and marked [SUPERSEDED] in FINAL-REPORT. Design choices without a factual conflict are decided here and recorded in an ADR.

## A. Factual conflicts resolved

| ID | Topic | Winner (evidence) | Loser [SUPERSEDED] |
|---|---|---|---|
| C1 | Anthropic cache-read multiplier on 5.5 models | 0.05x for Sonnet/Opus 5.5; 0.025x Fable/Mythos 5.2/5.1; 0.1x default for other models (track-cost S4, track-business S18 re-verified live 2026-12-02) | 0.1x for 5.5 rows in the first track-business table |
| C2 | Cache write cost | Charged: 1.25x (5-min TTL) and 2x (1-h TTL), Anthropic and OpenAI (track-cost S4, S5) | track-business worked example that ignored cache write |
| C3 | Opus price for new work | Opus 5.5 $4 / $20 per MTok (track-business S18) | Gen-5 Opus $5 / $25 |
| C4 | Claude Desktop device support | Ships iOS AND Android drivers (static read of app.asar 1.24012.9; track-chat-b REPORT 1.6): Android = `adb exec-out screenrecord --output-format=h264` + `adb input`; no scrcpy | track-chat-b first note "no Android pane" |
| C5 | Turn/round flag in Codex | None: Codex core bounds by token budget, rollout budget, agent_max_threads=6, agent_max_depth=1 (codex-rs core/src/config/mod.rs:1323,1432) | Any assumption that Codex has max_turns |
| C6 | KMP in kotlin-lsp | Repo RELEASES.md:124 lists KMP Gradle import; Marketplace says "coming". Repo wins (track-ide) | Marketplace text |
| C7 | Claude Team SSO | Listed on live plan page (track-business S17) | Earlier "no SSO on Team" note |
| C8 | Money unit | int64 micro-USD with versioned price table, Paperclip exactCents semantics (no negatives, normalize) | Paperclip integer cents as storage unit |
| C9 | Round-limit file path | Swift package path below (ADR 0001 forces Swift) | track-cost `packages/agent/src/rounds.ts` + pnpm test |

## B. Product decisions (each lands in an ADR)

1. Shell: native SwiftUI macOS app, macOS 14+, Swift 6, distributed outside the Mac App Store as a Developer ID notarized app, hardened runtime, no App Sandbox (needs to spawn adb, emulator, xcrun, idb). Updates via Sparkle. Release path copied from Coucou scripts/release.sh L93-131 (xcodegen -> Release build -> notarytool -> staple). ADR 0001.
2. Packages are Swift Packages (SPM), Foundation-only where possible so they build and test on Linux in Docker (`swift:latest`) and on macOS:
   - `packages/agent` (AgentKit): agent loop, round counter, stop reasons, provider adapters, usage ledger, config resolution.
   - `packages/genui` (GenUIKit): message schema (JSON Schema files in `packages/genui/schema/`), catalog, validator, event bridge types. SwiftUI renderer behind `#if canImport(SwiftUI)`.
   - `packages/devices` (DeviceKit): `DeviceController` protocol, Android adapter (adb/emulator), iOS adapter (simctl/idb), `Process` runner injectable for tests.
   - `packages/i18n` (L10nKit): JSON dictionary loader, ICU-subset plural formatter, fallback chain.
   No Node or Electron runtime in the shipped app. Coucou's TS `brain/` sidecar is a considered alternative, rejected for footprint.
3. Store: SQLite via GRDB.swift, WAL, in `~/Library/Application Support/KMPAIStudio/`. Model = Codex thread/turn/item, items persisted on `completed` (deltas only in memory). Tables: threads, turns, items, usage_events, audit_events, settings. FTS5 for search. ADR 0002.
4. Agent loop (ADR 0003):
   - Term: turn = one user prompt to final answer. Round = one model call plus the tool calls it requested. The limit counts rounds.
   - Counter lives in AgentKit `RoundPolicy` (file `packages/agent/Sources/AgentKit/RoundPolicy.swift`, constant `RoundPolicy.defaultMaxRounds = 25`, test `packages/agent/Tests/AgentKitTests/RoundPolicyTests.swift`).
   - Defaults: 25 rounds read/chat, 80 rounds write mode (Coucou agents.ts:238-239), hard cap 200 (VS Code autopilot cap), time limit 20 min read / 60 min write.
   - At the limit: stop issuing tool calls, run one wrap-up of up to 3 rounds asking for a summary (Coucou agents.ts:357), then show "Continue" which sets max = min(ceil(max * 1.5), 200) (VS Code toolCallingLoop.ts:1446-1455).
   - Stop reasons enum: completed, max_rounds, max_budget, timeout, user_cancel, error.
   - Provider flags (`claude -p --max-turns`, `--max-budget-usd`) are a second guard only.
   - Override precedence: session (`/rounds N`, `/budget X`) > project `.kmp-ai-studio/config.json` > user `~/Library/Application Support/KMPAIStudio/config.json` > built-in default; result clamped to [1, min(200, workspace admin ceiling)].
5. Engine seam: UI talks to AgentKit through a typed event stream modeled on Codex app-server and VS Code AHP: thread/started, turn/started, item/started, item/delta, item/completed, turn/completed{stopReason, usage}, approval/requested. Codex `app-server` (JSON-RPC) and `claude -p --output-format stream-json` are provider adapters, alongside direct BYOK HTTP adapters (Anthropic Messages, OpenAI Responses).
6. Approvals: blocking request with enumerated answers, queue cap 5, timeout 115 s that fails closed to "deny and tell the agent" (Coucou HookServer.swift pattern; we deny on timeout instead of falling through).
7. Business (ADR 0007): BYOK default. Starter $19/seat/mo (1-5 seats, BYOK only), Team $39/seat/mo annual ($45 monthly, 2-50 seats), Enterprise from $79/seat/mo (20-seat minimum, annual, SAML/SCIM). Managed key pool blocked until a signed provider partner agreement (Anthropic commercial terms D.4, OpenAI business terms 3.1). Copilot is not used as a backend (no evidence of a third-party right; VS Code proxy mode uses Copilot CAPI internally only). Fable runs only on explicit user request.
8. Telemetry (ADR 0008): local-first. Usage ledger and audit log stay on device for Starter. Product telemetry opt-in, counters only, never prompt text, code, file paths or keys. Keys in macOS Keychain. Team/Enterprise sync metadata-only usage events to the workspace server.
9. Cost (ADR 0009): routing default Haiku 5.5 for lookup/log triage/short answers, Sonnet 5.5 for code generation and debugging, Opus 5.5 only on explicit ask or classifier confidence < 0.7 (design parameter, calibrate with eval), Fable 5.2 only on explicit ask. Prompt caching on by default (5-min tier), compaction at 0.8 of context window (OpenBot context-compaction.ts:39), economy mode auto-on at 90% of pool or plan window. Device streaming CPU is a local cost, shown on a separate "device" line, never in the AI cost meter.
10. Prices used everywhere (per MTok in/out, Anthropic, track-business S18, 2026-12-02): Haiku 5.5 0.10/0.50; Sonnet 5.5 2/10; Opus 5.5 4/20; Fable 5.2 8/40. OpenAI rows: copy only what track-business verified, else [UNVERIFIED].
11. Design (ADR 0010): palette stone neutrals + jade primary + amethyst secondary + citrine accent, CSS tokens `--c-*` (track-design REPORT s4, contrast.py 0 failures). Dark default, light and auto. Layout 1440x900: titlebar 40 | activity rail 56 | sidebar 264 | chat flex | right dock 440 (Devices/Code/GenUI) | status bar 24. Mascot: Berilo (pt-BR, es) / Beryl (en), hex beryl crystal, moods neutral/thinking/success, min size 24 px, trademark [UNVERIFIED].
12. i18n (ADR 0011): pt-BR default; en, es at launch. One flat-key JSON per locale (`locales/<bcp47>.json`, `meta.name` names the locale, discovered by glob). Missing key chain: active -> base language (es-MX -> es) -> en -> key literal. Locale resolution: workspace override > user setting > system locale (if shipped) > pt-BR. ICU-style plural syntax `{count, plural, one {...} other {...}}`. GenUI receives locale in host context. New locale = one JSON file + one parity test run.
13. Devices (ADR 0005/0006): one `DeviceController` protocol (list, boot, shutdown, screenshot, inject, openUrl, startLogStream, install, launch). Week-1 MVP = control + logs + polled screenshots on both platforms. Android live view (M4): emulator gRPC `streamScreenshot` for AVDs (`-grpc <port>`), scrcpy protocol for physical devices. iOS live view (M5): ScreenCaptureKit capture of the Simulator window; input via idb (`idb ui tap/swipe/text`). Device state contract from track-design REPORT s9 (state idle|booting|streaming|error; frame.source grpc|scrcpy|simctl-poll|screencapturekit) is adopted.
14. GenUI (ADR 0004): typed component catalog rendered natively is the default path (OpenBot ui-blocks style); MCP Apps (SEP-1865) `ui://` HTML is the escape hatch, rendered in a WKWebView with sandbox equivalent of `allow-scripts` only and CSP `default-src 'none'`; host drops messages whose source is not the frame and gates open-link/open-file on a user gesture (OpenBot ChatVisual.tsx:185-204). Host context = {theme, locale, displayMode, platform, styles.variables(--color-*), tokens}.
15. IDE scope (ADR 0012): no embedded editor and no bundled kotlin-lsp in MVP. KMP UX = template wizard + target dropdown + run + unified logs + "Open in Android Studio / Xcode" for debugging.

## C. Fixed file map for kmp-ai-studio (owner sub-worker in brackets)

- README.md, docs/architecture.md, docs/milestones.md, docs/mvp-1000-devs.md, specs/M0, specs/M1, ADR 0001, 0002, 0008, apps/macos/README.md, apps/macos/project.yml [S9]
- docs/business-plans.md, specs/M3, ADR 0007 [S3]
- docs/kmp-ide-blueprint.md, ADR 0012 [S4]
- packages/devices/**, specs/M4, specs/M5, ADR 0005, 0006 [S5]
- packages/agent/**, config/config.schema.json, config/config.example.json, specs/M2, specs/M7, ADR 0003, 0009 [S6]
- packages/genui/**, specs/M6, ADR 0004 [S7]
- apps/macos/mockup/**, packages/i18n/**, locales/**, docs/mascot.md, specs/M8, specs/M9, ADR 0010, 0011 [S8]

ADR file names: 0001-native-swiftui-vs-tauri-vs-electron.md, 0002-chat-store-and-persistence.md, 0003-agent-loop-and-round-limit.md, 0004-genui-protocol.md, 0005-android-device-strategy.md, 0006-ios-device-strategy.md, 0007-business-plans-and-byok.md, 0008-telemetry-and-privacy.md, 0009-cost-and-performance-optimization.md, 0010-design-system-layout-and-mascot.md, 0011-ui-i18n-strategy.md, 0012-kmp-ide-scope-no-embedded-editor.md.

Spec file names: specs/M0-repo-and-adrs.md, M1-chat.md, M2-agents-configurable-rounds.md, M3-unified-billing.md, M4-android-devices.md, M5-ios-devices.md, M6-genui.md, M7-cost-and-performance.md, M8-design-mockup-mascot.md, M9-ui-i18n.md.

## D. Templates

ADR: `# ADR NNNN: Title` then sections Status, Context, Decision, Considered alternatives, Consequences, Links to code and sources.
Spec: `# MN: Title` then Goal, Prerequisites, Steps (numbered, exact commands), Expected result, Troubleshooting, Definition of Done. Also list Depends on, Files touched, Estimated effort.
Evidence: cite `path:line` from the track reports or a URL with access date. Unverified items keep [UNVERIFIED] or [INFERENCE] plus the exact validation command.
