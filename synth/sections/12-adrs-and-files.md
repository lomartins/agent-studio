## 12. List of generated ADRs and new repo files

Repo root: `/home/lomartins/research/agent-studio/kmp-ai-studio/` (generated, not committed; `git init` is M0 step 1). File list produced by `find . -type f` on 2026-12-02 (GenUI test fixtures under `packages/genui/Tests/GenUIKitTests/Fixtures/` omitted: 19 files).

### 12.1 ADRs

The brief mandates 11 ADRs (0001-0011). ADR 0012 was added because the KMP IDE scope decision constrains M1-M5. Every ADR has the sections Status, Context, Decision, Considered alternatives, Consequences, and Links to code and sources.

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

### 12.2 Specs (one per milestone)

Every spec has these sections: Goal, Prerequisites, numbered Steps with commands, Expected result, Troubleshooting, and Definition of Done. Order, dependencies and effort are in section 11.8 and `docs/milestones.md`.

### 12.3 All files (109)

| File | Purpose |
|---|---|
| `.github/workflows/ci.yml` | CI: test-all.sh on ubuntu-latest and macos-14 [UNVERIFIED until first push] |
| `.gitignore` | build outputs and Xcode artifacts |
| `README.md` | KMP AI Studio |
| `apps/macos/README.md` | apps/macos |
| `apps/macos/mockup/README.md` | HTML mockup (apps/macos/mockup) |
| `apps/macos/mockup/index.html` | built self-contained mockup (143,110 bytes) |
| `apps/macos/mockup/src/app.js` | mockup runtime: streaming, rounds, cost, devices, GenUI, i18n |
| `apps/macos/mockup/src/build.py` | inlines CSS/JS/SVG/locales into index.html; rejects external URLs |
| `apps/macos/mockup/src/mascot.svg.html` | mascot SVG symbols: neutral, thinking, success |
| `apps/macos/mockup/src/styles.css` | mockup layout and non-color tokens |
| `apps/macos/mockup/src/template.html` | mockup markup with data-i18n keys |
| `apps/macos/mockup/src/test_i18n.py` | locale parity, placeholder and plural test |
| `apps/macos/mockup/src/tokens.palette.css` | generated color tokens (light, dark) |
| `apps/macos/mockup/tools/contrast.py` | palette source of truth + WCAG contrast check (--emit-css) |
| `apps/macos/project.yml` | XcodeGen spec for app + tests [UNVERIFIED build] |
| `config/config.example.json` | example config |
| `config/config.schema.json` | config.json JSON Schema (rounds, budget, locale, telemetry, ...) |
| `docs/adr/0001-native-swiftui-vs-tauri-vs-electron.md` | ADR 0001: Native SwiftUI vs Tauri vs Electron |
| `docs/adr/0002-chat-store-and-persistence.md` | ADR 0002: Chat store and persistence |
| `docs/adr/0003-agent-loop-and-round-limit.md` | ADR 0003: Agent loop and configurable round limit |
| `docs/adr/0004-genui-protocol.md` | ADR 0004: GenUI protocol |
| `docs/adr/0005-android-device-strategy.md` | ADR 0005: Android device strategy |
| `docs/adr/0006-ios-device-strategy.md` | ADR 0006: iOS Simulator strategy |
| `docs/adr/0007-business-plans-and-byok.md` | ADR 0007: Business plans and BYOK |
| `docs/adr/0008-telemetry-and-privacy.md` | ADR 0008: Telemetry and privacy |
| `docs/adr/0009-cost-and-performance-optimization.md` | ADR 0009: Cost and performance optimization |
| `docs/adr/0010-design-system-layout-and-mascot.md` | ADR 0010: Design system, layout and mascot |
| `docs/adr/0011-ui-i18n-strategy.md` | ADR 0011: UI i18n strategy |
| `docs/adr/0012-kmp-ide-scope-no-embedded-editor.md` | ADR 0012: KMP IDE scope, no embedded editor |
| `docs/adr/README.md` | Architecture Decision Records |
| `docs/architecture.md` | Architecture |
| `docs/business-plans.md` | Business plans |
| `docs/design-system.md` | Design system |
| `docs/kmp-ide-blueprint.md` | KMP IDE blueprint |
| `docs/mascot.md` | Mascot: Berilo (pt-BR, es) / Beryl (en) |
| `docs/milestones.md` | Milestones M0-M9 |
| `docs/mvp-1000-devs.md` | MVP plan for 1000 developers |
| `locales/en.json` | UI dictionary, fallback locale (226 keys) |
| `locales/es.json` | UI dictionary (226 keys) |
| `locales/pt-BR.json` | UI dictionary, default locale (226 keys) |
| `packages/agent/Package.swift` | SwiftPM manifest (Foundation only) |
| `packages/agent/README.md` | AgentKit |
| `packages/agent/Sources/AgentKit/AgentEvent.swift` | "agent_message" / "tool_call" / "tool_result" |
| `packages/agent/Sources/AgentKit/AgentLoop.swift` | false during wrap-up: the provider must not offer tools. |
| `packages/agent/Sources/AgentKit/Config.swift` | Slash commands typed in the composer: `/rounds N`, `/budget X` (X in USD). |
| `packages/agent/Sources/AgentKit/CostEstimator.swift` | Prefix not cached: input is written to the cache once (5-minute or 1-hour tier). |
| `packages/agent/Sources/AgentKit/Money.swift` | Non-negative integer money, 1 USD = 1_000_000 micro-USD (decision C8; Paperclip exactCents semantics: no negat |
| `packages/agent/Sources/AgentKit/PriceTable.swift` | [UNVERIFIED] no track source lists API model id strings. Validate against the provider models endpoint. |
| `packages/agent/Sources/AgentKit/Resources/price-table.json` | versioned price table, micro-USD per MTok (2026-12-02) |
| `packages/agent/Sources/AgentKit/RoundPolicy.swift` | Single source of truth for the agent round limit (ADR 0003). |
| `packages/agent/Sources/AgentKit/StopReason.swift` | Why a turn ended. Raw values are the wire/UI strings (ADR 0003). |
| `packages/agent/Sources/AgentKit/Usage.swift` | Five-bucket token record (OpenBot usage-collection.ts normalized shape; track-cost REPORT section 5.1). |
| `packages/agent/Sources/AgentKit/UsageEvent.swift` | One ledger row per model call (table `usage_events`, ADR 0002/0009). |
| `packages/agent/Tests/AgentKitTests/AgentLoopTests.swift` | Scripted provider: `script(callIndex, request)` decides the response. |
| `packages/agent/Tests/AgentKitTests/ConfigTests.swift` | config precedence and `/rounds` override tests |
| `packages/agent/Tests/AgentKitTests/CostTests.swift` | 0.6M cache-write at 1.25x + 1.4M cache read at 0.05x + 0.4M output on Sonnet 5.5 = $5.64. |
| `packages/agent/Tests/AgentKitTests/RoundPolicyTests.swift` | round limit defaults and clamping tests |
| `packages/devices/Package.swift` | SwiftPM manifest (Foundation only) |
| `packages/devices/README.md` | DeviceKit |
| `packages/devices/Sources/DeviceKit/AndroidController.swift` | adb / emulator argv builders. Every string is a pure function so tests assert exact argv. |
| `packages/devices/Sources/DeviceKit/Device.swift` | Raw platform state: adb "device" / "offline" / "unauthorized"; simctl "Booted" / "Shutdown". |
| `packages/devices/Sources/DeviceKit/DeviceController.swift` | Android keycode name or number ("KEYCODE_BACK", "4"); iOS: idb button name ("HOME") or keycode. |
| `packages/devices/Sources/DeviceKit/DeviceState.swift` | Placeholder contract from track-design REPORT section 9: state idle/booting/streaming/error, |
| `packages/devices/Sources/DeviceKit/IOSSimulatorController.swift` | idb (track-devices REPORT section 5, fbidb.io/idb/commands). `--udid` selects the target. |
| `packages/devices/Sources/DeviceKit/ProcessRunner.swift` | Handle for a long-running process (log stream). `cancel()` terminates it. |
| `packages/devices/Tests/DeviceKitTests/DeviceKitTests.swift` | Records argv and returns scripted results. Fixtures under Fixtures/ are SYNTHETIC (modeled on the documented o |
| `packages/genui/Package.swift` | SwiftPM manifest (Foundation only) |
| `packages/genui/README.md` | GenUIKit |
| `packages/genui/Sources/GenUIKit/Catalog.swift` | closed 11-component catalog and per-prop rules (links https only) |
| `packages/genui/Sources/GenUIKit/EventBridge.swift` | What the webview or native component posts to the host. |
| `packages/genui/Sources/GenUIKit/GenUIMessage.swift` | v1 envelope types and a minimal JSON tree (no NSNumber ambiguity) |
| `packages/genui/Sources/GenUIKit/HostContext.swift` | Context delivered to every GenUI surface (native or MCP Apps iframe). Shape follows track-design REPORT sectio |
| `packages/genui/Sources/GenUIKit/Renderer.swift` | Native catalog renderer (stub). One SwiftUI view per catalog component; all text goes through `Text` |
| `packages/genui/Sources/GenUIKit/StreamingAssembler.swift` | Merges partial messages (same id) into one surface. Partial = shallow prop merge, later keys win. |
| `packages/genui/Sources/GenUIKit/Validator.swift` | Structural + semantic validator. No JSON Schema library: the catalog table is the schema. |
| `packages/genui/Sources/GenUIKit/WebViewConfig.swift` | Constants for the MCP Apps `ui://` escape hatch (ADR 0004). Values copied from OpenBot |
| `packages/genui/Tests/GenUIKitTests/GenUIKitTests.swift` | MARK: bridge |
| `packages/genui/schema/components/build_result.schema.json` | build_result |
| `packages/genui/schema/components/choice.schema.json` | choice |
| `packages/genui/schema/components/confirm.schema.json` | confirm |
| `packages/genui/schema/components/device_action.schema.json` | device_action |
| `packages/genui/schema/components/diff_summary.schema.json` | diff_summary |
| `packages/genui/schema/components/form.schema.json` | form |
| `packages/genui/schema/components/logs_excerpt.schema.json` | logs_excerpt |
| `packages/genui/schema/components/metric_row.schema.json` | metric_row |
| `packages/genui/schema/components/progress.schema.json` | progress |
| `packages/genui/schema/components/quick_replies.schema.json` | quick_replies |
| `packages/genui/schema/components/table.schema.json` | table |
| `packages/genui/schema/genui-message.schema.json` | GenUI message envelope v1 |
| `packages/i18n/Package.swift` | SwiftPM manifest (Foundation only) |
| `packages/i18n/README.md` | L10nKit (packages/i18n) |
| `packages/i18n/Sources/L10nKit/Formatters.swift` | Numbers, currency and dates always go through Foundation formatters with the active locale. |
| `packages/i18n/Sources/L10nKit/LocaleCatalog.swift` | One locale file: `locales/<bcp47>.json`, flat dot-keys, string values only. |
| `packages/i18n/Sources/L10nKit/Localizer.swift` | Resolves which locale is active. Precedence (ADR 0011): |
| `packages/i18n/Sources/L10nKit/MessageFormat.swift` | Argument value for a message. Literals work directly: `["count": 3, "name": "Ana"]`. |
| `packages/i18n/Sources/L10nKit/PluralRules.swift` | CLDR cardinal plural rules for the shipped languages. |
| `packages/i18n/Tests/L10nKitTests/L10nKitTests.swift` | CLDR plurals.xml (unicode-org/cldr main, fetched 2026-12-02): pt one = i = 0..1 |
| `packages/i18n/Tests/L10nKitTests/LocaleParityTests.swift` | Repo-root `locales/` (single source of truth for the app and the mockup). |
| `scripts/test-all.sh` | runs all package tests, i18n parity and contrast |
| `specs/M0-repo-and-adrs.md` | M0: Repo and ADRs |
| `specs/M1-chat.md` | M1: Chat |
| `specs/M2-agents-configurable-rounds.md` | M2: Agents with a configurable round limit |
| `specs/M3-unified-billing.md` | M3: Unified billing and metering |
| `specs/M4-android-devices.md` | M4: Android devices |
| `specs/M5-ios-devices.md` | M5: iOS Simulator devices |
| `specs/M6-genui.md` | M6: GenUI catalog, validator, renderer and bridge |
| `specs/M7-cost-and-performance.md` | M7: Cost metering, routing and performance |
| `specs/M8-design-mockup-mascot.md` | M8: Design system, HTML mockup and mascot |
| `specs/M9-ui-i18n.md` | M9: UI i18n (pt-BR default, plus en and es) |

### 12.4 Verification of the generated repo

`./scripts/test-all.sh` output on 2026-12-02 (Linux, Docker `swift:latest`, Swift 6.4.3):

```
agent        PASS  Executed 30 tests, with 0 failures
genui        PASS  Executed 22 tests, with 0 failures
devices      PASS  Executed 9 tests, with 0 failures
i18n         PASS  Executed 17 tests, with 0 failures
mockup-i18n  PASS  OK: i18n files consistent
contrast     PASS  FAILS: 0
```

Not verified on this host: `xcodegen generate` and `xcodebuild` for `apps/macos` (needs macOS), and GitHub Actions CI `.github/workflows/ci.yml` (needs the repo pushed).

<!-- section complete -->
