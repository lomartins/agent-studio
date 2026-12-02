## 13. Sources with links

Primary sources first: repositories at the pins in section 2.3, then official docs and pricing pages. The access date is 2026-12-02 unless an entry says otherwise. Each track's source list is reproduced verbatim below; only the headings were demoted. Source IDs (S1, S-L1, ...) are the IDs used inside each track report.

### 13.1 Chat A: OpenBot, Paperclip (`track-chat-a/sources.md`)

#### sources (track-chat-a)
All paths are relative to the cloned trees (shallow clones, 2026-12-02) at ~/.hermes/cache/scratch/src/.

##### OpenBot @ d423a107d95c1c067b6501ab90f0e2b9d18bb513 (https://github.com/nightly-labs/openbot)
- README.md, LICENSE (PolyForm Noncommercial 1.0.0), package.json (v0.81.3), AGENTS.md
- docs/architecture/agents.md, providers.md, session-truth.md; docs/i18n.md
- src/backend/app-server-client.ts (turn/start, turn/steer, turn/interrupt)
- src/backend/acp-client.ts, acp-connection.ts, acp-session-steering.ts
- src/backend/agent-service.ts (userSendKey, receiptForKey)
- src/backend/agent/drain-scheduler.ts, context-compaction.ts, cache-expiry-compaction.ts, finish-check.ts, openbot-tool-router.ts, chat-visual-preview.ts
- src/backend/migrations/0008-baseline.ts
- packages/contracts/src/ui-blocks.ts, chat-visual.ts, chat-preview.ts
- packages/i18n/src/*, packages/i18n/untranslated.json

##### Paperclip @ debfa75a7a851efa92a3757572c1669008e73776 (https://github.com/paperclipai/paperclip)
- README.md, LICENSE (MIT)
- doc/acp-run-lifecycle.md, doc/architecture/durable-continuation-scheduler.md
- server/src/services/budgets.ts, heartbeat.ts, costs.ts, budget-reservations.ts
- server/src/agent-run-cancellation.ts
- packages/shared/src/constants.ts (budget scopes, run and wakeup statuses, adapter types)
- packages/db/src/schema/budget_policies.ts, automatic_run_brakes.ts
- packages/adapter-utils/src/types.ts (ServerAdapterModule, AdapterExecutionResult)
- packages/adapters/claude-local/src/server/execute.ts (lines 448, 897), src/index.ts, src/ui/build-config.ts
- ui/src/components/HtmlArtifactPreview.tsx
- ui/src/i18n/{index.ts,locales.ts,locales/*.json}

##### Added in hardening pass (2026-12-02)
- OpenBot: src/backend/agent-data/agent-database-host.ts, openbot-database.ts, src/main/content-security-policy.ts, src/main/start.ts, packages/ui/src/features/conversation/ChatVisual.tsx, CodePreview.tsx, src/backend/browser-tools.ts, browser-script.ts, package.json, .github/workflows/
- Paperclip: server/src/routes/board-chat.ts, ui/src/pages/BoardChat.tsx, ui/src/components/ChatComposer.tsx, pnpm-workspace.yaml, package.json scripts, .github/workflows/

##### Not read (flagged)
- OpenBot docs/architecture/events.md; Paperclip agent-chat-messages.ts beyond route signature; OpenBot visual bootstrap script body (BOOTSTRAP constant). No app was launched.

### 13.2 Chat B: Claude Desktop, Codex, Coucou (`track-chat-b/sources.md`)

#### sources (track-chat-b), accessed 2026-12-02

##### Code read locally
- S1 openai/codex @76d282a (shallow clone, ~/.hermes/cache/scratch/codex): codex-rs/core/src/session/turn.rs, core/src/config/mod.rs, core/src/exec.rs, core/src/tools/handlers/, app-server-protocol/src/protocol/common.rs, app-server-protocol/src/protocol/v2/turn.rs, app-server/README.md, exec/src/exec_events.rs, protocol/src/protocol.rs (AskForApproval), README.md. License Apache-2.0.
- S2 Louis-CFM/coucou @f374e781 (~/labs/coucou-src): CLAUDE.md, README.md, docs/AGENTS.md, docs/SPEC.md, NotchBuddy/Sources/App/{HookServer,ApprovalQueue,CLIRelay,CLIRelayRun,ClaudeService,ClaudePlanGauge,ClaudeDesktopChat,ClaudeDesktopChatWatcher,ClaudeHost,ClaudeSettingsFile,PillSessionRegistry}.swift, NotchBuddy/Sources/App/PhoneLink/InstructionRunner.swift, brain/src/agents.ts, brain/src/digest.ts. MIT code; LICENSE-ASSETS.md for assets.
- S3 modelcontextprotocol/ext-apps @87bcdc8 (2026-11-25), specification/draft/apps.mdx (SEP-1865).
- S4 local binaries: `claude --help` (2.1.333), `codex --version` (0.128.0), `codex app-server --help`.

##### Documentation (Claude)
- https://code.claude.com/docs/en/desktop
- https://code.claude.com/docs/en/desktop-ios-simulator
- https://code.claude.com/docs/en/hooks
- https://code.claude.com/docs/en/cli-reference
- https://code.claude.com/docs/en/headless
- https://code.claude.com/docs/en/agent-sdk/agent-loop
- https://github.com/modelcontextprotocol/mcpb (README, MANIFEST.md, src/index.ts)
- https://modelcontextprotocol.io/docs/develop/connect-local-servers
- https://github.com/modelcontextprotocol/ext-apps

##### Documentation (OpenAI)
- https://learn.chatgpt.com/docs/codex/ide.md
- https://learn.chatgpt.com/docs/app.md
- https://learn.chatgpt.com/docs/agent-approvals-security.md
- https://github.com/openai/codex

##### Not verified / not fetched
- Claude Desktop binary internals; Claude chat-tab storage; exact claude_desktop_config.json path; Claude/OpenAI pricing (track-business).

### 13.3 Business plans and terms (`track-business/sources.md`)

#### Sources (track-business, W3)

Retrieved 2026-12-02 (container clock, -03). Prices are list prices as published on that date, USD, excluding tax. Cache copies are under ~/.hermes/cache/web/ (not part of the repo).

##### Anthropic / Claude
- S1 https://claude.com/pricing (Individual, Team & Enterprise, API tabs). Plan prices, usage tiers, Fable usage credits, monthly API credits per plan, feature matrix (SSO, audit logs, data retention, usage analytics, model training opt-out).
- S2 https://claude.com/pricing/team. Team: standard seat $20/seat/mo annual ($25 monthly); premium seat $100 annual ($125 monthly); "for teams of 2 to 150"; up to $500/mo pooled API credits; SSO, audit logs, usage analytics, and custom retention listed as not included on Team in the matrix. Cached: ~/.hermes/cache/web/claude.com-91938da1376b2fe8.cache.md (lines 190-240).
- S3 https://claude.com/pricing/enterprise. Enterprise: $20/seat/mo + usage at API rates, 20-seat minimum, billed annually; SSO/SCIM, audit logs, Compliance API, spend limits per user/org; data retention controls and OTEL monitoring Enterprise-only. Cached: ~/.hermes/cache/web/claude.com-*.cache.md (lines 1-60 region).
- S4 https://platform.claude.com/docs/en/about-claude/pricing. Per-MTok API prices. Used: Sonnet 5 $2 in / $10 out; Opus 5 $5 / $25; Fable 5 $10 / $50; Haiku 4.5 $1 / $5. Cache-hit price shown as $0.20 for Sonnet 5 (0.1x base, see [INFERENCE] in REPORT). Sonnet 5.5, Opus 5.5, Haiku 5.5 rows were not captured in the extract; re-check before use.
- S5 https://support.claude.com/en/articles/11647753-how-do-usage-and-length-limits-work. Usage limits (5h and weekly windows) vs length limits. Page is short; the detailed limits table was not retrieved.
- S6 https://www.anthropic.com/legal/commercial-terms, section D.4 Use Restrictions: no access to build a competing product, no training competing models, no reselling the Services "except as expressly approved by Anthropic"; no reverse engineering.
- S7 Pro/Max/Ultra plans from S1 (Pro $17 annual / $20 monthly; Max $100; Ultra $200). Ultra was listed on the pricing page with "10x Pro usage every week".

##### OpenAI / ChatGPT
- S8 https://openai.com/chatgpt/pricing/. Individual: Free $0, Go $8, Plus $20, Pro from $100 (three usage tiers). Business and Enterprise tabs. Pro includes up to $500 monthly API credits (conditions apply).
- S9 https://chatgpt.com/business/pricing. Business: Standard seat $20/mo annual ($25 monthly); Premium seat $100/mo annual ($125 monthly); SAML SSO, MFA; no training on business data by default; up to $500/mo API credits per workspace. Enterprise: contact sales; SCIM, EKM, user analytics, domain verification, RBAC, custom retention.
- S10 https://openai.com/api/pricing/. Per-MTok API pricing (tiers not mapped to model names in this extract). Enterprise: data residency and Scale Tier via sales.
- S11 https://openai.com/policies/business-terms/. Section 3.1: no sharing or reselling access to the Account. Section 5.2: third-party audit reports on request. Definition of Usage Limits.
- S12 Help-center reference cited on S9: ChatGPT Team/Business is for "teams of 2 to 200 employees" (help.openai.com article 8792828, not fetched directly; quoted from S9 page footnote).

##### GitHub Copilot
- S13 https://docs.github.com/en/copilot/get-started/plans. Free, Pro $10, Pro+ $39, Max $100 (individual); Business $19 per granted seat per month (1,900 AI credits per user per month); Enterprise $39 per granted seat per month (3,900 credits). Copilot access for Enterprise Cloud: $0 for licensed users, $10/user/mo standalone.
- S14 https://github.com/features/copilot/plans. Pro/Pro+/Max feature list; Pro+ lists audit logs in the individual column (see Contradictions in REPORT). Footnote: SAML SSO for organizations on GitHub Enterprise Cloud.
- S15 https://docs.github.com/en/copilot/concepts/billing/copilot-requests. Legacy premium-request model: Pro 300 requests/mo, Pro+ 1,500/mo, additional requests $0.04 each. Coexists with "GitHub AI Credits" in S13. Treat as in transition.
- S16 https://docs.github.com/en/site-policy/github-terms/github-copilot-product-specific-terms. HTTP 404 at retrieval time. GitHub Copilot product terms NOT verified.

##### Not retrieved (gaps)
- Claude Team/Enterprise DPA and data-retention defaults beyond the pricing matrix.
- OpenAI Business data-residency and retention specifics (only S9 summary).
- GitHub Copilot resale, third-party client, and BYOK terms (S16 was 404).
- Consumer Terms (Claude Pro/Max, ChatGPT Plus/Pro) on using subscriptions through third-party apps. Must be checked before any design relies on it.


##### Re-verification (2026-12-02, second pass)
- S17 https://claude.com/pricing/team (re-fetched 2026-12-02): Standard $20/$25; Premium $100/$125; 2 to 150 teams; SSO listed; $500/mo pooled API credits. Supersedes S2 wording on SSO.
- S18 https://platform.claude.com/docs/en/about-claude/pricing (re-fetched 2026-12-02): 5.5 rows: Sonnet 5.5 $2/$10, cache read $0.10; Opus 5.5 $4/$20, cache read $0.20; Haiku 5.5 $0.10/$0.50, cache read $0.01; Fable 5.2 $8/$40, cache read $0.20. Batch rows at roughly half (Sonnet 5.5 $1/$5). Supersedes S4 for current models.
- S19 https://chatgpt.com/business/pricing (re-fetched 2026-12-02): as S9; promo banner dated Dec 7 / Dec 31.
- S20 https://docs.github.com/en/copilot/get-started/plans (re-fetched 2026-12-02): Pro/Pro+/Max/Business/Enterprise as in S13, plus Copilot access $10 standalone.
- S21 https://github.com/customer-terms/github-copilot-product-specific-terms (fetched 2026-12-02). Replaces S16 (404 on docs URL). Retention footnote for Claude Fable 5 family.
- S22 https://openai.com/business/pricing/#api (fetched 2026-12-02): per-1M rows; model names not mapped in extract [UNVERIFIED].
- Cached copy of re-verification extracts: ~/.hermes/cache/scratch/business-reverify.json (not part of repo).

### 13.4 IDEs: VS Code, Android Studio, Xcode, kotlin-lsp (`track-ide/sources.md`)

#### track-ide sources (access date 2026-12-02 unless noted)
##### Code (pinned)
S1 microsoft/vscode 045ab5fb232207890aef9104ebbb8a0efd271da1 (MIT) https://github.com/microsoft/vscode
S2 Kotlin/kotlin-lsp 012a02c980e041122f422a1cbb54b7b828fc89c9 (Apache-2.0 repo, partly closed server) https://github.com/Kotlin/kotlin-lsp
S3 microsoft/vscode-extension-samples ea85cf9 https://github.com/microsoft/vscode-extension-samples
S4 microsoft/vscode-js-debug d7d12d3 https://github.com/microsoft/vscode-js-debug
##### Runtime
S5 kotlin-lsp standalone https://download.jetbrains.com/language-server/kotlin-server/271.3588.0/kotlin-server-271.3588.0.tar.gz (375,052,873 bytes)
S6 npm view @vscode/vsce 4.1.1 MIT; vscode-languageclient 12.0.0; @vscode/debugadapter 1.68.0 (npm registry)
S7 host probes (code --version 1.147.0, adb version 37.0.0, java 17.0.21.1)
##### Web
S8 https://marketplace.visualstudio.com/items?itemName=JetBrains.kotlin-server (opened; says KMP "coming")
S9 https://blog.jetbrains.com/kotlin/2026/10/discontinuing-swift-language-ide-support-in-the-kotlin-multiplatform-plugin/ (opened; post 2026-10-05)
S10 https://code.visualstudio.com/docs/editor/extension-marketplace (opened; VSIX install)
S11 https://cdn.vsassets.io/v/M146_20190123.39/_content/Microsoft-Visual-Studio-Marketplace-Terms-of-Use.pdf (search snippet only)
S12 https://kotlinlang.org/docs/multiplatform/quickstart.html ; build-and-run-kmp.html ; multiplatform-plugin-releases.html ; compose-previews.html ; compose-hot-reload.html ; multiplatform-direct-integration.html ; multiplatform-spm-import.html ; native-swift-export.html (helper subagent opened)
S13 https://plugins.jetbrains.com/plugin/14936-kotlin-multiplatform (helper)
S14 https://developer.android.com/studio/releases ; /studio/run/managing-avds ; /studio/run/device ; /studio/debug/logcat ; /studio/debug ; /build/jdks ; /kotlin/multiplatform/migrate (helper)
S15 https://developer.apple.com/documentation/xcode/running-your-app-on-simulated-or-physical-devices ; /managing-your-simulated-and-physical-devices-in-device-hub ; /interacting-with-devices-using-the-command-line ; /xcode-command-line-tool-reference ; https://developer.apple.com/support/xcode/ ; https://developer.apple.com/programs/ (helper)
S16 https://www.apple.com/legal/sla/docs/xcode.pdf (helper, EA2002 dated 06/08/2026)
S17 notes/android-studio-factsheet.md, notes/xcode-factsheet.md (full helper output with per-fact URLs)
S18 shared/from-track-*.md (business, chat-a, chat-b, cost, devices) read before finalizing

### 13.5 Devices: Android, iOS (`track-devices/sources.md`)

#### track-devices — Sources

All sources verified 2026-12-02 unless noted. Primary sources (code/CLI output) first, web second.

##### Local tool output (executed on the Linux research host)
- S-L1  `adb version`  -> Android Debug Bridge 1.0.41, Version 37.0.0-14910828 (path /home/lomartins/Android/Sdk/platform-tools/adb)
- S-L2  `scrcpy --version` -> 5.0.1 <https://github.com/Genymobile/scrcpy>
- S-L3  `emulator -version` -> Android emulator version 36.5.11.0 (build_id 15261927)
- S-L4  `emulator -help` / `-help-all` -> gRPC/WebRTC/headless flag reference (captured; see findings A7-A10)
- S-L5  `scrcpy --help` -> codec/audio/tunnel flag reference (captured; see findings A5-A6)
- S-L6  `ls ~/.android/avd` -> one AVD present (`owo_dev`); `adb devices -l` -> emulator-5554 offline

##### scrcpy (reverse-engineered, cloned 2026-12-02)
- S-1  Repo: https://github.com/Genymobile/scrcpy  Commit c939183a7cdca4599cee337e60bc0e147b6c9828 (2026-11-19), tag v5.0.1, language C (app) + Java (server), license Apache-2.0. Active.
- S-2  `README.md:28` low latency 35~70ms (PR #646)
- S-3  `app/src/server.c:21` SC_DEVICE_SERVER_PATH = "/data/local/tmp/scrcpy-server.jar"
- S-4  `app/src/server.c:209-300` execute_server (CLASSPATH + app_process command build)
- S-5  `app/src/adb/adb.c:249-297` sc_adb_forward (localabstract socket)
- S-6  `app/src/adb/adb_tunnel.c:88-104` reverse-first / forward-fallback
- S-7  `server/src/main/java/com/genymobile/scrcpy/video/SurfaceEncoder.java:312,316,128` MediaCodec + COLOR_FormatSurface
- S-8  `server/src/main/java/com/genymobile/scrcpy/video/ScreenCapture.java:133-134` createVirtualDisplay
- S-9  `server/src/main/java/com/genymobile/scrcpy/control/Controller.java:443,470,512` injectKeycode/injectText/injectTouch
- S-10 `doc/video.md:47,81,272` bitrate 8 Mbps, h264 default, no buffering
- S-11 `doc/connection.md:56-119` TCP/IP wireless, adb tcpip
- S-12 `doc/tunnels.md:44` default tunnel port 27183

##### Android emulator
- S-20 Repo: https://android.googlesource.com/platform/external/qemu (AOSP), gRPC module android/android-grpc/android/emulation/control
- S-21 `emulator_controller.proto` https://github.com/google/android-emulator-webrtc/blob/master/proto/emulator_controller.proto (commit 2d138df, 2026-06-28). RPCs: getScreenshot:300, streamScreenshot:323, streamAudio:332, streamLogcat:374, streamNotification:479, sendKey:172, sendTouch:180, sendMouse:188, sendFingerprint:159, setBattery:118, setGps:136, streamClipboard:111, getDisplayMode:548.
- S-22 Emulator release notes (gRPC streaming `-grpc <port>`): https://developer.android.com/studio/releases/emulator
- S-23 WebRTC sample repo: https://github.com/google/android-emulator-webrtc

##### iOS Simulator (simctl) and IDB
- S-30 Apple archive: "Interacting with Simulator" https://developer.apple.com/library/archive/documentation/IDEs/Conceptual/iOS_Simulator_Guide/InteractingwiththeiOSSimulator/InteractingwiththeiOSSimulator.html  (screenshot, recordVideo, `simctl io help`)
- S-31 Andy Ibanez, "Getting to know the Simulator better" (2020) https://www.andyibanez.com/posts/getting-to-know-the-simulator-better/  (boot/shutdown/erase/list --json, openurl, privacy grant/revoke/reset, push, status_bar override, keychain add-root-cert, addmedia, recordVideo --codec h264 --mask ignored --display external)
- S-32 dasdom.dev: `simctl io booted recordVideo --codec="h264"` https://dasdom.dev/record_video_of_simulator/
- S-33 IDB repo: https://github.com/meta/idb (FBControlCore, MIT; commit 50f93425ca152b32b9ad18b181d758d697c34f4b, 2026-11-10)
- S-34 IDB command reference: https://fbidb.io/idb/commands/  (screenshot, video, video-stream H264/mjpeg, ui describe-all/tap/swipe/scroll/button/text/key/set-value/quiet, debugserver start, dap, boot/create/clone/erase/delete, companion gRPC + notifier)

##### macOS streaming / Apple limits (third-party reference implementation)
- S-40 SimStream repo: https://github.com/EliotAndres/SimStream  commit e42485cf8f277761a4c047be836894b363bf51a1 (2026-05-23), Swift. Pipeline SCStream -> VTCompressionSession H.264 -> WebSocket -> VideoDecoder; permissions Screen Recording + Accessibility; VideoToolbox VM failure + software fallback.
- S-41 Apple: Notarizing macOS software https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution

##### Cross-track
- S-50 track-chat-b/REPORT.md section 1.6: Claude Desktop 1.24012.9 app.asar static read -> Android `adb exec-out screenrecord --output-format=h264 --bit-rate=4M`, `screencap -p`, `adb input tap|swipe|motionevent`, `emulator -avd`, no scrcpy; iOS `xcrun simctl boot` + `simctl io recordVideo --codec h264`.

### 13.6 Cost, caching, routing (`track-cost/sources.md`)

#### track-cost — sources.md

All sources accessed 2026-12-02 unless noted. Commits are the exact HEAD read during this run.

##### Primary code (local clones, read directly)

- S1 — OpenBot. `~/labs/openbot`, HEAD `0d2cf1e6657d77f4abcae20c70c7602d7310b66c`
  (`0d2cf1e` "release: prepare v0.81.1 (#18562)", 2026-11-28). License: PolyForm
  Noncommercial 1.0.0. Language: TypeScript (Node, Effect). Relevant files read:
  `src/backend/agent/context-compaction.ts`,
  `src/backend/agent/cache-expiry-compaction.ts`,
  `src/backend/agent/usage-collection.ts`,
  `src/backend/agent/account-usage.ts`,
  `src/backend/agent/turn-lifecycle.ts` (region 1300–1390).
- S2 — Paperclip. `~/research/chat-tools-ux-agents/paperclip`, HEAD
  `0abb7834f71ca09fbb6c3f5214c66315eea18310` (`0abb783` "fix(opencode): attribute
  the memory that fills the sandbox before an OOM kill (#23391)", 2026-12-01).
  License: MIT. Language: TypeScript (Zod + Drizzle/Postgres). Files read:
  `packages/shared/src/validators/cost.ts`,
  `packages/shared/src/accounting.ts`,
  `server/src/services/costs.ts` (regions 1–145). Budget policy facts re-used from
  track-chat-a (see S9).
- S3 — Coucou. `~/labs/coucou-src`, HEAD `f374e781e21d2d5f06b79df843288be54ceddb22`
  (`f374e781` "Pill opens on hover on Hyprland…", 2026-12-02). License: MIT for code,
  assets reserved (`LICENSE-ASSETS.md`). Language: Swift (app) + TypeScript (brain).
  Files read: `brain/src/agents.ts` (regions 200–379),
  `brain/src/cloud-core.ts` (region 130–185),
  `NotchBuddy/Sources/App/CodexPlanGauge.swift`,
  `NotchBuddy/Sources/App/ClaudePlanCardView.swift`.

##### Provider docs (live web, accessed 2026-12-02)

- S4 — Anthropic prompt caching (pricing, TTL, multipliers):
  https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- S5 — OpenAI prompt caching (multipliers, minimum length, retention):
  https://developers.openai.com/api/docs/guides/prompt-caching
- S6 — OpenAI API pricing (flagship model cache rows):
  https://developers.openai.com/api/docs/pricing (via search snippet only; full page not extracted)

##### Cross-track references (not re-verified here, cited as such)

- S7 — Claude Code JSON usage fields (live probe): track-chat-b/REPORT.md — `claude -p
  --max-turns 1 --max-budget-usd 0.10 --output-format json` returned `total_cost_usd`,
  `usage.cache_creation_input_tokens`, `usage.cache_read_input_tokens`, `num_turns`,
  `subtype: error_max_turns`. Cross-checked against S3 `usageOf()` which parses the same keys.
- S8 — Model price list, plan seats, BYOK decision: track-business/REPORT.md (its S4 list
  prices; superseded in part by S4 cache columns — see REPORT §2).
- S9 — OpenBot compaction + Paperclip budget policies (warn 80 %, hard stop, scopes):
  track-chat-a/REPORT.md. Verified against S1 and S2 files here where cited.

##### Notes

- Local OpenBot HEAD is `v0.81.1` (0d2cf1e). track-chat-a pinned `v0.81.3` (d423a107).
  The compaction/usage files read here are from 0.81.1; synthesis should diff the two
  tags for the cost-relevant files before treating them as identical.

### 13.7 Design and accessibility (`track-design/sources.md`)

#### track-design sources (access date 2026-12-02)

##### Code (local clones, read-only)
- S1 Paperclip 0abb7834f71ca09fbb6c3f5214c66315eea18310 (2026-12-01, MIT), ~/research/chat-tools-ux-agents/paperclip: ui/src/index.css:157,227-251,513,681-724; ui/src/motion-tokens.css:4-8; ui/src/main.tsx:41; ui/src/components/HtmlArtifactPreview.tsx:12 (via track-chat-a)
- S2 OpenBot 0d2cf1e6657d77f4abcae20c70c7602d7310b66c (2026-11-28, PolyForm-NC 1.0.0), ~/labs/openbot: packages/brand/src/tokens.css:4-10,132; packages/brand/src/tokens-native.css; packages/contracts/src/chat-visual.ts:9-16; docs/i18n.md. Note: track-chat-a pinned d423a107; tokens read here only.
- S3 Coucou f374e781e21d2d5f06b79df843288be54ceddb22 (2026-12-02, MIT code; art reserved), ~/labs/coucou-src: NotchBuddy/Sources/App/BotCanvasView.swift:4,24,29; LICENSE-ASSETS.md
- S4 VS Code 045ab5fb (1.150.0, MIT), via track-ide REPORT.md: layoutService.ts:22-32; mcpToolCallUI.ts:313-345; chat.agent.maxRequests (chat.shared.contribution.ts:3115-3121)

##### Web
- S5 W3C WCAG 2.2 Understanding SC 1.4.3 Contrast (Minimum): https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html (text 4.5:1, large text 3:1)
- S6 W3C WCAG 2.2 Understanding SC 1.4.11 Non-text Contrast: https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html (UI components and graphics 3:1)

##### Own tooling and measurements
- S7 track-design/tools/contrast.py (WCAG relative-luminance formula), output track-design/contrast-report.json (58 checks, 0 FAIL)
- S8 track-design/mockup-src/build.py + test_i18n.py outputs: "OK: wrote .../index.html (142917 bytes); no external URLs"; "keys per locale: [226, 226, 226]; plural keys: 6"; "OK: i18n files consistent"
- S9 Browser verification (Chrome via CDP, 1440x900, file://): layout no overflow; /rounds 3 limit card; locale switch en/es/pt-BR; fallback and plural probe; validator probe; zero-code-change locale (fr) probe
- S10 Mockup subagent run: 23 API calls, 882 s, 2,417,673 in / 117,023 out tokens, est. $1.97

##### Cross-track inputs (shared/)
- S11 shared/from-track-business.md (prices: Sonnet 5.5 $2/$10, Haiku 5.5 $0.10/$0.50, Opus 5.5 $4/$20), from-track-cost.md (cache read 0.05x, usedPercent + resetsAt), from-track-devices.md (Android/iOS tabs), from-track-ide.md (--color-* host variables), from-track-chat-a.md (openbot-theme fragment), from-track-chat-b.md (Coucou draws in code)
- S12 shared/from-orchestrator.md (evidence standard)

### 13.8 Added during synthesis

- https://polyformproject.org/licenses/noncommercial/1.0.0 (cited in `synth/sections/03-tools.md`)
- https://learn.chatgpt.com/docs/app (cited in `synth/sections/03-tools.md`)
- https://docs.stripe.com/billing/subscriptions/usage-based (cited in `synth/sections/04-business.md`)
- https://developer.android.com/studio/debug/logcat (cited in `synth/sections/05-kmp-ide.md`)
- https://developer.apple.com/programs (cited in `synth/sections/05-kmp-ide.md`)
- https://kmp.jetbrains.com (cited in `synth/sections/05-kmp-ide.md`)
- https://github.com/unicode-org/cldr/blob/main/common/supplemental/plurals.xml (cited in `synth/sections/10-i18n.md`)
- https://github.com/groue/GRDB.swift (cited in `synth/sections/11-macos-blueprint.md`)
- https://github.com/sparkle-project/Sparkle (cited in `synth/sections/11-macos-blueprint.md`)
- https://github.com/yonaskolb/XcodeGen (cited in `synth/sections/11-macos-blueprint.md`)
- https://developer.apple.com/documentation/security/keychain_services (cited in `synth/sections/11-macos-blueprint.md`)

### 13.9 Local measurements (reproducible)

- `kmp-ai-studio/scripts/test-all.sh`: package tests, i18n parity and contrast (section 12.4).
- `python3 kmp-ai-studio/apps/macos/mockup/src/build.py`: mockup build, 143,110 bytes, no external URLs.
- Headless Chrome check of `apps/macos/mockup/index.html` at 1440x900: 0 console errors, 49 `data-i18n` nodes, locale switching works. Scripts are in `~/.hermes/cache/scratch/mockcheck/`.
- Foundation currency probe in Docker `swift:latest`: `NumberFormatter` vs `Decimal.FormatStyle.Currency` on Linux (section 10.4).
- `du -sh /opt/claude-desktop` = 214M (section 11.1).

<!-- section complete -->
