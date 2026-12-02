## 3. Deep dive per tool

Scope: Claude Desktop, OpenBot, Paperclip, Codex (CLI, IDE extension, app), Coucou, and VS Code as an AI-chat host. Competitors Continue, Open WebUI and LibreChat are in 3.7. All pins and dates are 2026-12-02. Confidence: Codex, Coucou, OpenBot, Paperclip = high (code read, grep-verified); Claude Desktop = high for argv/strings (static read of the minified 1.24012.9 bundle), low for internal architecture; nothing was run except the Codex `app-server` handshake and one `claude -p` probe (track-chat-b 8b). "Our product" below means the macOS-native SwiftUI + KMP-packages app of decisions.md.

### 3.0 Comparison table

| Dimension | Claude Desktop | OpenBot | Paperclip | Codex | Coucou | VS Code agent host |
|---|---|---|---|---|---|---|
| Repo @ commit | closed; app 1.24012.9 (Linux repackage `claude-desktop-appimage 3.2.1+claude1.24012.9`) | nightly-labs/openbot @ `d423a107` (v0.81.3) | paperclipai/paperclip @ `debfa75a` | openai/codex @ `76d282a` (`codex-rs/`) | Louis-CFM/coucou @ `f374e781` | microsoft/vscode @ `045ab5fb` (1.150.0) |
| Date | 2026-12-02 | 2026-12-02 | 2026-12-02 | 2026-12-02 | 2026-12-02 | 2026-12-02 |
| Main language | TypeScript/JS (minified, Electron) [INFERENCE] | TypeScript (Electron, SolidJS, Bun, Effect) | TypeScript (pnpm monorepo, React UI, Express server) | Rust core; TS/Python SDKs | Swift 6 (~93k LOC) + TS `brain/` | TypeScript |
| License | proprietary; MCPB Apache-2.0/MIT | PolyForm Noncommercial 1.0.0 (`LICENSE:1`) | MIT (`LICENSE:1-3`) | Apache-2.0 | code MIT; name, Mochi, sounds reserved (`LICENSE-ASSETS.md`) | MIT |
| Maintenance | active (vendor) | releases "almost every day" (README) | last commit on analysis day | daily commits | very active | very active |
| Stack | Electron + Vite, node-pty, MCP runtime, Agent SDK embedded | Electron main/preload/renderer, SolidJS, Bun | Express + Postgres (drizzle) + React + i18next | cargo workspace (131 top-level dirs) + Bazel | SwiftUI + AppKit, XcodeGen, Tauri 2 for Win/Linux | Electron, layered TS, extension host process |
| Persistence | Claude Code `.jsonl` transcripts (docs); Chat tab storage undocumented | SQLite via `node:sqlite` `DatabaseSync` (`src/backend/agent-data/agent-database-host.ts:4,113`) | Postgres via drizzle (`packages/db/src/schema/*`) | `rollout`, `thread-store`, `history` crates; engine [UNVERIFIED] (`grep -n rusqlite codex-rs/thread-store/Cargo.toml`) | Keychain for keys; `brain/` SQLite FTS5 (`brain/src/fts.ts`) | workbench storage + extension state |
| Who owns the agent loop | embedded Claude Agent SDK spawning `claude` (`index.chunk-41sTXhtI.js`@879545-882074) | provider runtimes (Codex app-server, ACP, Claude CLI); OpenBot only turn/start, steer, interrupt (`app-server-client.ts:98,898`) | provider CLI per heartbeat run (`claude-local/src/server/execute.ts:448,897`) | Codex core `run_turn` (`core/src/session/turn.rs:229`, `loop {` L558) | none for coding (observes via hooks); Mochi agents spawn `claude --print` (`brain/src/agents.ts`) | agent host harnesses over Claude Agent SDK 0.3.304, Codex 0.170.0, Copilot (`platform/agentHost`) |
| Round/iteration/cost limit | none documented in UI; SDK forwards `--max-turns`/`--max-budget-usd` when set (`index.chunk-41sTXhtI.js`@880528) | none in agent loop; only `BROWSER_SCRIPT_MAX_STEPS = 200` (`src/backend/browser-tools.ts:179`, enforced `browser-script.ts:508-509`) | `--max-turns` forwarded (`execute.ts:448,897`, UI default 1000, 0 = unset); money: `budget_policies` warn 80 %, hard stop (`server/src/services/budgets.ts:99-103,407,805`) | none by design: token budget `core/src/config/mod.rs:1323`, rollout budget `:1432`, `agent_max_threads` 6 `:285`, `agent_max_depth` 1 `:295` | Mochi: 25 read / 80 write turns, 20/60 min (`brain/src/agents.ts:238-240`); relay 180 s (`ClaudeService.swift:282`) | `chat.agent.maxRequests` default 50 (`chat.shared.contribution.ts:3115-3121`); Continue prompt at x1.5; autopilot cap 200 (`toolCallingLoop.ts:1446-1455`) |
| GenUI approach | built-in panes (chat, diff, browser, terminal, editor, iOS Simulator); MCP Apps rendering in Desktop [UNVERIFIED] | typed blocks `confirm/quick_replies/choice/form` (`packages/contracts/src/ui-blocks.ts`) + sandboxed HTML visual (`chat-visual.ts:40`) | not GenUI; HTML artifact iframe `sandbox="allow-scripts"` (`ui/src/components/HtmlArtifactPreview.tsx:12`) | none; client dynamic tools via `item/tool/call` (`common.rs:1987`) | native approval/question cards (`ApprovalQueue`, `AskQuestion.swift`) | MCP Apps `ui://` in chat (`mcpToolCallUI.ts:313-345`) + webview double iframe |
| Approval mechanism | 5 permission modes; stdio permission-prompt tool to UI (`--permission-prompt-tool stdio`) | none by default: `danger-full-access` + `approvalPolicy: never` after consent (README) | board chat `--dangerously-skip-permissions` (`board-chat.ts:228-245`); issue runs via approvals routes (`server/src/routes/approvals.ts`) | server requests `item/commandExecution/requestApproval` L1956 etc.; answers accept/decline/cancel | hook -> unix socket, fd held until click, 115 s, queue 5 (`HookServer.swift:1053-1200`, `ApprovalQueue.swift:37`) | AHP `ChatToolCallReady/Approved/Denied` (`channels-chat/actions.ts:51-470`) |
| i18n | UI localized (Coucou matches "Stop response" in 16 languages, `ClaudeDesktopChat.swift:7-20`) | typed catalogs per locale/area, English source, pt-BR stored as `pt` (`docs/i18n.md`) | i18next, 40 locale JSON incl. `pt-BR.json`, `fallbackLng` en (`ui/src/i18n/index.ts:9`) | not covered [UNVERIFIED] | `whats-new.json` in 16 languages + CI test; English error strings hardcoded in services | `vs/nls` (2675 imports, track-ide section 2) |

### Conflicts resolved in this section

- **C4 (Claude Desktop device support).** Winner: static read of `app.asar` 1.24012.9, which ships an iOS AND an Android driver (`index.chunk-BxTLqf6I.js`@46234-46689; track-chat-b REPORT 1.6). Loser quoted: "no Android pane" (track-chat-b first note, and the public iOS-only docs) [SUPERSEDED].
- **C5 (Codex turn flag).** Winner: Codex core has no `max_turns`/`max_steps`; it bounds by token budget `codex-rs/core/src/config/mod.rs:1323`, rollout budget `:1432`, `agent_max_threads=6`, `agent_max_depth=1`. Loser: "any assumption that Codex has max_turns" [SUPERSEDED]. Our counter is therefore our own (ADR 0003).
- **License claim "OpenBot / Paperclip licenses not verified by track-business".** Resolved by fetching the files (below), not by a track assertion.

### License reuse rules (evidence)

Command run 2026-12-02: `curl -sL https://raw.githubusercontent.com/<owner>/<repo>/<commit>/LICENSE | head -5`.

| Repo | First lines (verbatim) | Rule for us |
|---|---|---|
| nightly-labs/openbot @ `d423a107` | `# PolyForm Noncommercial License 1.0.0` / `<https://polyformproject.org/licenses/noncommercial/1.0.0>` / `## Acceptance` | Ideas only. No source copy, no translated port of files. A paid product is not "noncommercial". |
| paperclipai/paperclip @ `debfa75a` | `MIT License` / `Copyright (c) 2025 Paperclip AI` / `Permission is hereby granted, free of charge...` | Code reuse allowed with the copyright notice kept. TypeScript, so reuse = port the schemas/semantics to Swift with attribution in `THIRD_PARTY_NOTICES.md`. |
| openai/codex @ `76d282a` | `Apache License` / `Version 2.0, January 2004` | Reuse allowed with notice; we use the protocol, not the code. Schema export via `codex app-server generate-json-schema` (234 JSON files, track-chat-b 8b). |
| Louis-CFM/coucou @ `f374e781` | `MIT License` / `Copyright (c) 2026 Louis Raillé`; `LICENSE-ASSETS.md`: "Coucou — name, character and artwork ... All rights reserved" | Swift code copy allowed with notice. Never reuse the name, Mochi or sounds. |
| microsoft/vscode @ `045ab5fb` | MIT (track-ide section 0) | Reuse allowed; we copy vocabulary only. Marketplace terms are separate (3.6). |
| Claude Desktop | proprietary | No reuse. Only documented interfaces (CLI flags, hooks, MCPB, MCP Apps). |

---

### 3.1 Claude Desktop (Anthropic, closed source)

**UX.** One app with Chat, Cowork and Code modes; the Code tab is Claude Code with a GUI. Sessions listed in a sidebar run in parallel, each with its own folder and optional git worktree (default off). A row under the prompt box holds environment (local/cloud/SSH), folder, permission mode, model. Panes sit side by side: chat, diff, Browser, terminal, file editor, iOS Simulator (public beta, macOS, local sessions only, not on third-party providers). Permission modes: Manual, Accept edits, Plan, Auto, Bypass. Stop interrupts a reply (track-chat-b 1.1; docs code.claude.com/docs/en/desktop, 2026-12-02).

**System design.** Electron app (`app.asar`: `.vite/build/index.pre.js` main, `index.chunk-BOXWZA6T.js` 5.2 MB shared kernel, `index.chunk-41sTXhtI.js` embeds the Claude Agent SDK, `index.chunk-BxTLqf6I.js` simulator/emulator module, `heavy-work-worker`, `pty-host`, `file-index-worker`, `transcript-search-worker`, `mcp-runtime/directMcpHost.js`). Extensions are MCPB (`.mcpb` zip with `manifest.json` + local MCP server). Config is `claude_desktop_config.json` in the Electron userData dir (override `CLAUDE_USER_DATA_DIR`; third-party mode uses `Claude-3p`) (track-chat-b 1.6).

**Agent architecture.** The embedded SDK builds the `claude` argv: `--max-turns`, `--max-budget-usd`, `--task-budget`, `--permission-mode`, `--permission-prompt-tool stdio`, `--include-partial-messages`, `--include-hook-events`, `--fallback-model`, `--resume=<id>` (`index.chunk-41sTXhtI.js`@879545-882074). Verbatim: `d&&Y.push("--max-turns",d.toString()), f!==void 0&&Y.push("--max-budget-usd",f.toString())` (@880528). Limits are unset in normal use [INFERENCE; validate: search the main bundle for callers that set `maxTurns`]. Probe: `claude -p ... --max-turns 1` ended `error_max_turns`, `num_turns 2`, exit 1, `total_cost_usd 0.00076` (track-chat-b 8b); N does not mean N model calls.

**Device module (C4).** One driver interface for `ios` and `android`: `listDevices, boot, describe, supportsTouchStreaming, openFrameStream, dispatchGesture, screenshot, installAndLaunch, detach, validateId, unavailableMessage`. Android: `adb -s <serial> exec-out screenrecord --output-format=h264 --time-limit=86400 --bit-rate=4M --size=<WxH> -` (@39266), `screencap -p` (@46689), `input tap|swipe|motionevent` (@40764), `emulator -avd <name>` detached; physical devices rejected ("Only Android emulators are supported", @28624); no scrcpy (0 matches). iOS: `xcrun simctl boot` (120 s, @18000) and `simctl io <udid> recordVideo --codec h264 --force <file>` (@20606); live frame source is native (`@ant/claude-native`) [INFERENCE, validate with `strings` on the macOS binding].

**BYOK build-level facts.** 3p mode `inferenceProvider` in {anthropic, gateway, vertex, bedrock, mantle, foundry}; Desktop injects `ANTHROPIC_API_KEY` or `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_BASE_URL`, `CLAUDE_CODE_USE_BEDROCK|VERTEX|MANTLE` into the engine (`index.chunk-BOXWZA6T.js`, flatKey `inferenceProvider`). Feeds ADR 0007.

**One message and one tool call** (documented lifecycle, wire format not public; docs.hooks):
1. User submits in Code tab; `UserPromptSubmit` hook fires (can block).
2. Engine streams the model call; `MessageDisplay` fires with text.
3. Model emits `tool_use` (for example Bash); `PreToolUse` fires (can block or rewrite).
4. If the mode does not auto-allow, `PermissionRequest`; Desktop shows a diff or command card (stdio permission prompt). A hook answer is `hookSpecificOutput.decision.behavior` allow|deny (used by Coucou, `HookServer.swift:4215-4233`).
5. Tool runs; `PostToolUse` or `PostToolUseFailure`; `PostToolBatch` for parallel batches.
6. Loop to step 2 until a text-only answer; `Stop` fires (`StopFailure` on API error).

**Architecture map** (verbatim from track-chat-b 10.3, 10 lines; minified, no source names recoverable):
```
app.asar
  .vite/build/                      98 files, 16.6 MB   Electron main process (Vite output); index.pre.js 4.68 MB = entry, index.chunk-BOXWZA6T.js 5.2 MB = shared core
  .vite/build/mcp-runtime/          2 files, 695 KB     directMcpHost.js (690 KB): hosts MCP servers/MCPB extensions
  .vite/build/heavy-work-worker/    3 files, 1.1 MB     CPU-heavy tasks off main thread
  .vite/build/pty-host/             ptyHostWorker.js 3.9 KB   node-pty terminal host
  .vite/build/file-index-worker/    59 KB               file indexer
  .vite/build/transcript-search-worker/  16 KB          transcript search
  .vite/build/shell-path-worker/    13 KB               resolves login-shell PATH
  .vite/renderer/{main_window,quick_window,about_window,buddy_window,find_in_page}/assets/main-*.js   ~300 KB each: one renderer bundle per window
  node_modules/{node-pty,ws,agent-base,@ant/claude-native,@ant/claude-swift}   native/runtime deps (macOS uses @ant/claude-swift)
```
Import list: not recoverable (minified). Substitute measure: 82 of 87 `index.chunk-*.js` files `require("./index.chunk-BOXWZA6T.js")` (track-chat-b 10.3). Entry: `index.pre.js` requires `./index.js`. Build/packaging: Electron + Vite; macOS signing path [UNVERIFIED]; validate with `codesign -dvv /Applications/Claude.app`.

**Key files** (all inside `app.asar`, byte offsets in minified files):

| Path:offset | Purpose | Verdict |
|---|---|---|
| `.vite/build/index.chunk-BxTLqf6I.js`@39266 | Android `screenrecord` H.264 stream + respawn rule | adapt (our fallback path for emulator when gRPC is off) |
| same @40764 | Android `input motionevent` touch | adapt (prefer gRPC `sendTouch`, track-devices) |
| same @46234-46689 | driver interface + Android `screencap` | copy the interface shape into `DeviceController` |
| same @18000, @20606 | iOS `simctl boot` / `recordVideo` | adapt |
| `index.chunk-41sTXhtI.js`@879545-882074 | SDK argv builder | copy flag set for the `claude -p` adapter |
| `index.chunk-BOXWZA6T.js`@4643571 | built-in MCP servers "Claude Code iOS Simulator", "Claude Code Android Emulator" | adapt: expose our devices as MCP tools |
| `index.chunk-BOXWZA6T.js`@1652445-1747363 | `claude_desktop_config.json` loader, invalid-entry dialog | adapt |
| `.vite/build/pty-host/ptyHostWorker.js` | terminal in its own process | adapt (SwiftTerm + forkpty child) |
| `.vite/build/mcp-runtime/directMcpHost.js` | MCP host isolation | copy idea |

**Copy / adapt / avoid for our product.** Copy: the 5-mode permission ladder with per-folder memory (decisions B6), per-session worktree toggle, `error_max_turns`/budget stop subtypes as our `StopReason` enum (B4), `--permission-prompts none` for headless adapters. Adapt: iOS/Android panes as one `DeviceController` (B13) and the agent-callable `control` tool; process isolation (pty, file-index) as child processes/XPC. Avoid: closed-engine coupling, 5 MB shared chunk, emulator-only Android (our gap to close, M4), undocumented labels. Differentiator (track-chat-b section 6): not "Android too", but KMP-aware flow plus physical devices.

---

### 3.2 OpenBot (nightly-labs/openbot @ `d423a107`, PolyForm-NC)

**UX.** Desktop workspace of persistent agents, each with workspace, conversation and queue; shared channel chats with one task owner and Stop/Resume/Reassign/Archive. Context meter with automatic compaction. Rich replies: typed UI blocks and sandboxed HTML "visual replies"; mermaid/HTML fences get previews (`packages/contracts/src/chat-preview.ts`). Quiet runs end silently via `routine_no_update` (`docs/architecture/agents.md`). Warning: after first-launch consent agents run `danger-full-access` + `approvalPolicy: never` (README). Do not copy that default.

**System design.** Electron main/preload/renderer split; non-negotiables in `AGENTS.md`: sandbox, context isolation, IPC sender validation. Backend `src/backend` (`agent-service.ts` 8240 lines, `acp-client.ts` 5719, `app-server-client.ts` 1211). Persistence: SQLite via Node built-in `node:sqlite`; verbatim:
```
src/backend/agent-data/agent-database-host.ts:4   import { constants, DatabaseSync, type StatementSync } from "node:sqlite";
src/backend/agent-data/agent-database-host.ts:113 const database = new DatabaseSync(request.databasePath, {
  readOnly: request.mode === "read", allowExtension: false,
  enableForeignKeyConstraints: true, enableDoubleQuotedStringLiterals: false,
  timeout: request.limits.busyTimeoutMs });
:122  database.exec("PRAGMA trusted_schema = OFF");
:123  database.exec(`PRAGMA max_page_count = ${request.limits.maxPageCount}`);
```
Event-sourced tables `orchestration_events`, `projection_threads`, `projection_turns`, `projection_deliveries`, `projection_queue_state` (`src/backend/migrations/0008-baseline.ts`); migrations irreversible, no pre-upgrade backup (policy). Local automation: loopback HTTP + bearer token, rate limit 30 runs/hour (`docs/architecture/agents.md`).

**Agent architecture.** No model loop of its own. Drives Codex App Server over JSON-RPC (`turn/start` `app-server-client.ts:98`, steer `:432`, interrupt `:898,965`), ACP agents (`acp-client.ts`), Claude CLI (`claude-client.ts`), Pi/custom endpoints. Lanes (main/task/messaging) in `agent/drain-scheduler.ts:140-172`, busy retry 15 s up to 2 min (`:98-99`). Idempotent sends: `userSendKey` + `mailbox.receiptForKey` (`agent-service.ts:7319-7321`). Tool surface: 11 direct + 3 discovery tools (`tool_search`, `tool_describe`, `tool_call`; `agent/tool-catalog.ts`). Compaction: `CONTEXT_COMPACTION_THRESHOLD = 0.8` (`agent/context-compaction.ts:39`), 120 s timeout, stop after 2 failed/ineffective; pre-expiry compaction at 0.9 of cache TTL if >= 200k tokens and TTL >= 1 h (`agent/cache-expiry-compaction.ts:1-4`). Finish review deadline 30 s (`agent/finish-check.ts:4`). Round limit: none; grep `max.?(turns|steps|iterations)` in non-test `src/backend` returns only `BROWSER_SCRIPT_MAX_STEPS = 200` (`browser-tools.ts:179`, result `step_limit` at `browser-script.ts:508-509`).

**One message and one tool call.**
1. UI sends with `clientMessageId`; `AgentService.sendMessage` derives `userSendKey`, returns stored receipt if seen (`agent-service.ts:7319`).
2. Message persisted and enqueued as a delivery (`projection_deliveries`, `projection_queue_state`).
3. `DrainScheduler` picks the lane; busy provider session retries with backoff (`drain-scheduler.ts:98-99`).
4. Provider client resumes session and sends `turn/start` (`app-server-client.ts:432,590`) or ACP prompt.
5. Deltas buffered (`agent/delta-buffer.ts`) and projected to messages/activities.
6. Tool call: `agent/openbot-tool-router.ts` resolves `tool_call{name,arguments}` keeping request/thread/turn/call ids and the abort signal, then dispatches as a direct call.
7. Interactive tool (`ask_user`, UI block): stored `pending`; answer resumes the turn; status `answered|expired|closed` (`ui-blocks.ts:153-158`).
8. Turn completes; finish-check may run; compaction checked against 0.8; `turn-completed` emitted.
9. Stop = `turn/interrupt` with threadId + turnId (`app-server-client.ts:898,965`). Event names between steps 5 and 8 not traced [INFERENCE; read `docs/architecture/events.md`].

**GenUI strings (verbatim).**
```
chat-visual.ts:38  export const CHAT_VISUAL_HTML_LIMIT = 512_000;
chat-visual.ts:40  export const CHAT_VISUAL_FRAME_SANDBOX = "allow-scripts allow-forms";
chat-visual.ts:577 export const CHAT_VISUAL_STATIC_SANDBOX = "";
chat-preview.ts:16 export const CHAT_HTML_PREVIEW_POLICY = ["default-src 'none'", "style-src 'unsafe-inline'", "img-src data:", "font-src data:", "media-src data:", "form-action 'none'", "base-uri 'none'"].join("; ");
```
Interactive visuals carry no CSP of their own (`preamble()` `chat-visual.ts:551-559`); only the static path prepends the policy (`chat-visual.ts:598`). Host bridge drops messages with `event.source !== page` and gates `open-link` on `userActed()` (`packages/ui/src/features/conversation/ChatVisual.tsx:185-204`).

**Architecture map** (verbatim, track-chat-a 7.4):
```
openbot/ (Electron + SolidJS + Bun; package.json main = ./out/main/start.js)
  src/main/       Electron main process: windows, IPC handlers, CSP, local servers, remote gateway
  src/preload/    contextBridge surface (88 imports from @openbot/contracts)
  src/renderer/   SolidJS app shell
  src/backend/    agent services: acp-*, app-server-client.ts, agent-service.ts, agent/ (compaction, drain-scheduler), browser-* tools, channel-*, SQLite stores, migrations
  packages/contracts/  Effect schemas, IPC types, ui-blocks.ts, chat-visual.ts, chat-preview.ts
  packages/ui/    shared SolidJS components (features/conversation/ChatVisual.tsx)
  packages/i18n/  per-locale typed message catalogs
  packages/{brand,logging,telemetry,team-client,user-errors,whatsapp}/
  apps/ remote/api/ docker/ marketplace/ plans/ docs/ scripts/ build/ native-runtime.lock.json
  .github/workflows/ ci.yml changelog.yml cla.yml cloudflare-preview.yml mobile-ota.yml ...
[backend]  684 @openbot/contracts | 159 @openbot/i18n | 102 @openbot/logging | 13 telemetry | 12 whatsapp | 12 team-client | 5 user-errors
[main]    1888 @openbot/contracts | 419 ../backend | 368 @openbot/i18n | 145 logging | 57 team-client | 5 telemetry | 3 brand
[renderer]1604 @openbot/ui | 1287 @openbot/contracts | 160 team-client | 107 i18n | 36 telemetry | 21 user-errors | 16 brand
[preload]   88 @openbot/contracts
```
Entry: `src/main/start.ts` (-> `out/main/start.js`), bootstrapped in `src/main/application-services.ts`. Build: electron-vite (`electron.vite.config.ts`), electron-builder (`electron-builder.yml`), CI `.github/workflows/ci.yml`. Hub = `packages/contracts`; renderer never imports backend (IPC only).

**Key files.**

| Path:line | Purpose | Verdict |
|---|---|---|
| `src/backend/app-server-client.ts:98,432,898` | JSON-RPC client turn/start, steer, interrupt | copy the seam (protocol, not code) |
| `src/backend/agent/context-compaction.ts:39` | threshold 0.8, stop after 2 ineffective | copy numbers |
| `src/backend/agent/drain-scheduler.ts:140-172` | lane FIFO queues | adapt: one serial queue per session |
| `packages/contracts/src/ui-blocks.ts:153-158` | typed GenUI blocks + status | copy idea (own schema, `packages/genui/schema/`) |
| `packages/contracts/src/chat-visual.ts:38-40,577,598` | HTML visual limits + sandbox | adapt stricter |
| `packages/ui/.../ChatVisual.tsx:185-204` | source check + userActed gate | copy rule |
| `src/backend/agent-data/agent-database-host.ts:4,113-124` | hardened SQLite | adapt (GRDB, same PRAGMAs: foreign keys on, trusted_schema off) |
| `src/backend/agent-service.ts:7319-7321` | idempotent send key | copy |
| `src/backend/browser-tools.ts:179` | per-tool step cap 200 | copy as tool-level caps beside the round limit |
| `src/main/content-security-policy.ts:15-27` | host CSP | avoid for iframes (frame-src allows localhost) |

**Copy / adapt / avoid.** Copy: idempotent send keys, compaction numbers, small tool catalog + discovery, typed blocks with status lifecycle, per-tool caps, quiet-run marker, per-locale catalogs checked in CI (B9, B12, B14). Avoid: `danger-full-access` + no approvals default (B6), 8k-line service classes, irreversible migrations without backup, any PolyForm-NC source (ADR 0004 and 0002 cite OpenBot as idea source only).

---

### 3.3 Paperclip (paperclipai/paperclip @ `debfa75a`, MIT)

**UX.** Company-style control plane: agents with roles (`packages/shared/src/constants.ts:55`), issues, projects, budgets, approvals, artifacts panel (`ui/src/components/ArtifactsPanel.tsx`), chat channels (`ChatComposer.tsx`, `AgentChatSidebar.tsx`). An orchestration dashboard, not a coding chat [INFERENCE from file names; validate with `pnpm dev`].

**System design.** pnpm + turbo monorepo; Express `server/`, React `ui/`, `packages/{db,shared,adapter-utils,adapters/*,mcp-server,paperclip-runner,plugins}`. Postgres via drizzle (`budget_policies`, `heartbeat_runs`, `agent_wakeup_requests`, `automatic_run_brakes`); embedded Postgres supervisor (`server/src/embedded-postgres-supervisor.ts`). Large legacy files: `heartbeat.ts` 4914 lines, `budgets.ts` 1405, `costs.ts` 689.

**Agent architecture.** Runs are finite: "Paperclip does not keep an agent process alive between turns. A heartbeat run is finite" (`doc/architecture/durable-continuation-scheduler.md`); scheduler 30 s default, min 10 s. Adapter contract `ServerAdapterModule { execute(ctx); testEnvironment() }` (`packages/adapter-utils/src/types.ts:508-511`); result carries `usage`, `usageByModel`, `usageBasis: per_run|session_cumulative`, `costUsd` (`types.ts:102-149`). Round limit: `if (maxTurns > 0) args.push("--max-turns", String(maxTurns))` (`claude-local/src/server/execute.ts:448,897`); UI default 1000 (`build-config.test.ts:32`); `timeoutSec` 0 = none, `graceSec` 15 (`index.ts:94-95`). Cost limit: `budget_policies` scope company|agent|project, window `calendar_month_utc|lifetime`, `amount` cents, `warnPercent` 80, `hardStopEnabled` true (`packages/shared/src/constants.ts:1056-1066`, `budget_policies.ts:10-17`); `budgets.ts:99-103` warning/hard_stop; `pauseAndCancelScopeForBudget` `:407`; admission check `evaluateAdmissionInTransaction` `:805`. Circuit breaker `automatic_run_brakes` closed|open|half_open. Stop revokes write authority first: `agentRunWritesRevoked` (`server/src/agent-run-cancellation.ts:6-47`).

**One message (board chat) and one tool call** (traced, track-chat-a 7.2, 2.4):
1. `ui/src/components/ChatComposer.tsx:119,146,174`: submit key `mod-enter`, `canSend` rule; no stop prop.
2. `ui/src/pages/BoardChat.tsx:548-560`: `AbortController`, 130 s timeout, `fetch("/api/board/chat/stream", {method:"POST", body:{companyId, message, taskId}})`.
3. `server/src/routes/board-chat.ts:99` route; guards: flag `enableConferenceRoomChat`, `deploymentMode == local_trusted`, `assertCompanyAccess`, `MAX_CONCURRENT_BOARD_CHATS = 3` (`:65`) -> 429.
4. Persist human message as comment on issue "Board Operations"; history = last 20 comments.
5. `spawn("claude", args, {cwd:"/tmp"})` (`:255`), args `-p - --output-format stream-json --include-partial-messages --verbose --append-system-prompt <...> --model sonnet --dangerously-skip-permissions` (`:228-245`). No `--max-turns`.
6. 120 s `SIGTERM` timer (`:273`); child killed on client disconnect (`:280`).
7. SSE `start{issueId}`, `chunk{text}`, `status{text}`, `error{message}`, `done{issueId}` (`:215`), parsed line by line at `BoardChat.tsx:577-600`.
Tool call in an issue run: wakeup row (coalesce duplicates) -> budget admission (`budgets.ts:805`) -> `heartbeat_runs` queued->running -> adapter `execute(ctx)` spawns CLI in workspace -> CLI calls tools; Paperclip-side writes pass `assertAgentRunWriteAllowed` in the write transaction -> result recorded in `costs.ts`, `budgets.evaluateAffectedScopes` may open an incident -> run `succeeded|failed|interrupted`.

**GenUI (verbatim).** `ui/src/components/HtmlArtifactPreview.tsx:5-12`: `srcDoc = htmlPreviewDocument(html)`, `sandbox="allow-scripts"`, comment "Never add allow-same-origin: the opaque origin is the cookie/storage" boundary.

**Architecture map** (verbatim, track-chat-a 7.5):
```
paperclip/ (pnpm workspace + turbo; MIT)
  server/src/         Express app: routes/ (board-chat.ts, agent-chat-messages.ts, agents.ts, approvals.ts ...), services/ (heartbeat.ts, budgets.ts, costs.ts ...), realtime/, secrets/, storage/
  ui/src/             React app: pages/ (BoardChat.tsx, IssueDetail.tsx), components/ (ChatComposer.tsx, HtmlArtifactPreview.tsx, IssueChatThread.tsx), i18n/
  cli/                paperclip CLI
  packages/db/        drizzle schema (Postgres) incl. budget_policies
  packages/shared/    constants, types, validators shared by server+ui
  packages/adapter-utils/  ServerAdapterModule, AdapterExecutionResult
  packages/adapters/  claude-local codex-local cursor-local gemini-local grok-local hermes kimi-local opencode-local openclaw-gateway pi-local ...
  packages/paperclip-runner/  isolated run executor
  packages/plugins/ mcp-server/ skills-catalog/ ...
  doc/ docs/ evals/ tests/ docker/ Dockerfile
  .github/workflows/ pr.yml e2e.yml release.yml docker.yml runner-*.yml storybook-*.yml ...
[server/src] 2935 @paperclipai/db | 1550 shared | 381 adapter-utils | 96 plugin-sdk | 55 adapter-codex-local | 39 paperclip-runner | 25 adapter-claude-local | 18 adapter-opencode-local
[ui/src]     1303 @paperclipai/shared | 28 adapter-utils | 15 adapter-codex-local | 6 adapter-claude-local | 5 adapter-kimi-local | 5 adapter-cursor-local
```
Entry: `pnpm dev` -> `server exec tsx ../scripts/dev-runner.ts watch`; bootstrap `server/src/index.ts`, wiring `server/src/app.ts`. Build: `pnpm run build` = `preflight:workspace-links && pnpm -r build`; CI `pr.yml`, `release.yml`.

**Key files.**

| Path:line | Purpose | Verdict |
|---|---|---|
| `server/src/services/budgets.ts:99-103,407,805` | thresholds, hard stop, admission | adapt to Swift `BudgetPolicy` in AgentKit (MIT: port with notice) |
| `packages/db/src/schema/budget_policies.ts:10-17` | policy table shape | adapt (amount in micro-USD, C8) |
| `packages/shared/src/validators/cost.ts`, `accounting.ts` | cost event + `exactCents` + pricing provenance | adapt: `usage_events` (ADR 0007) |
| `packages/adapter-utils/src/types.ts:102-149,508-511` | adapter contract, `usageBasis` | copy as `ProviderAdapter` protocol |
| `packages/adapters/claude-local/src/server/execute.ts:448,897` | `--max-turns` second guard | adapt |
| `server/src/agent-run-cancellation.ts:6-47` | revoke writes before process dies | copy semantics |
| `server/src/routes/board-chat.ts:65,215,228-280` | SSE relay, cap, kill-on-disconnect | copy vocabulary; avoid skip-permissions |
| `ui/src/pages/BoardChat.tsx:548-600` | SSE client | copy parser; add Stop button |
| `ui/src/components/HtmlArtifactPreview.tsx:5-12` | sandbox rule | copy |
| `ui/src/i18n/locales.ts` | glob-discovered locales, `assertValidLocaleMessages` | copy idea (B12: one file + parity test) |

**Copy / adapt / avoid.** Copy: budget policy shape, admission-before-run, `usageBasis`, revoke-then-kill stop, resource ledger for cleanup, per-workspace circuit breaker, `testEnvironment()` preflight (B6, B9, ADR 0007). Avoid: round default 1000, 4.9k-line `heartbeat.ts`, Postgres for a desktop app, company/CEO metaphor, `--dangerously-skip-permissions`, a chat with no Stop button.

---

### 3.4 Codex (openai/codex @ `76d282a`, Apache-2.0): CLI, IDE extension, app

**UX.** Three surfaces on one engine: CLI/TUI (`codex-rs/tui`), IDE extension (`openai.chatgpt` for VS Code/Cursor/Windsurf; Xcode and JetBrains integrations separate), desktop app (`codex app`; docs now fold it into the ChatGPT desktop app; learn.chatgpt.com/docs/app, 2026-12-02). IDE passes open files/selection into the prompt and shows a focused diff review. Approval policy `on-request` default (`protocol/src/protocol.rs:~1180`), sandbox modes read-only, workspace-write, danger-full-access, network off by default. Managed "human command checkpoints" via `requirements.toml` (`codex-rs/app-server/README.md`).

**System design.** Cargo workspace; client contract is `codex app-server` JSON-RPC: `thread/start` L583, `thread/resume` L589, `thread/fork` L595, `thread/compact/start` L785, `turn/start` L1145, `turn/steer` L1158, `turn/interrupt` L1164 (`app-server-protocol/src/protocol/common.rs`). Server->client requests: `item/commandExecution/requestApproval` L1956, `item/fileChange/requestApproval` L1963, `item/tool/requestUserInput` L1969, `item/permissions/requestApproval` L1981, `item/tool/call` L1987. Notifications: `turn/started` L2135, `turn/completed` L2137, `item/started` L2141, `item/completed` L2146, `item/agentMessage/delta` L2151, `item/commandExecution/outputDelta` L2164. Types export to TS and JSON schema; probe: `codex app-server generate-json-schema` produced 234 files (track-chat-b 8b). Sandbox is OS-enforced (Seatbelt on macOS; bwrap/landlock on Linux). Config `~/.codex/config.toml`, `AGENTS.md`.

**Agent architecture (C5).** `run_turn` `core/src/session/turn.rs:229`, `loop {` L558: drain steered input, build step context, `run_sampling_request` L2132, handle output items (`stream_events_utils.rs` L352), route tools (`core/src/tools/router.rs`, `parallel.rs`, `orchestrator.rs`), auto-compaction inside the loop. No step counter; bounds: `TokenBudgetConfig` `core/src/config/mod.rs:1323`, `RolloutBudgetConfig` `:1432`, `sess.work_budget()` `turn.rs:564`, `agent_max_threads` default 6 (`:285`), `agent_max_depth` 1 (`:295`), exec timeout 10 s (`core/src/exec.rs:67`). Auth modes `ApiKey | Chatgpt | ChatgptAuthTokens | Headers` (`codex-rs/protocol/src/auth.rs:9-21`): a host app can feed ChatGPT tokens, relevant to the ToS item in ADR 0007.

**One message and one tool call** (track-chat-b 2.4, handshake probed live; model streaming not, token expired):
1. Client `thread/start` once, then `turn/start {threadId, input[]}`.
2. Server `turn/started`, `item/started` + `item/completed` (userMessage).
3. `run_turn` samples; `item/agentMessage/delta` and `item/reasoning/*` stream.
4. Model emits a shell call: `item/started` (commandExecution). If policy requires: server request `item/commandExecution/requestApproval`; client answers accept, decline or cancel.
5. Sandboxed exec streams `item/commandExecution/outputDelta`; `item/completed` with exit code; output returns to history.
6. Loop repeats; edits arrive as `item/fileChange/*` and `turn/diff/updated`; `turn/completed`.
7. `turn/interrupt` at any time; mid-run user input goes to `turn/steer`.
Headless variant: `codex exec --json` emits `thread.started`, `turn.completed`, `item.completed`, `turn.failed`, `error` (`exec/src/exec_events.rs:13-32`).

**Architecture map** (verbatim, track-chat-b 10.1, 24 lines):
```
codex-rs/
  cli/                 bin `codex` (src/main.rs): clap multiplexer, login flows, dispatches to exec/tui/app-server/mcp
  core/                agent loop: src/session/turn.rs (4097 L), stream_events_utils.rs, exec.rs, compact*.rs, agents_md.rs, context_manager/
  protocol/            shared types; src/protocol.rs (7010 L): Op, EventMsg, AskForApproval, SandboxPolicy
  app-server/          bin `codex-app-server`: JSON-RPC server used by IDE extension and desktop app
  app-server-protocol/ JSON-RPC method/notification catalog: src/protocol/common.rs (4776 L); schema export
  exec/                bin `codex-exec`: headless `codex exec --json` (src/lib.rs, 2776 L)
  tui/                 bin `codex-tui`: ratatui terminal UI
  config/ + config-schema/   config.toml loading and JSON schema
  tools/ mcp/ rmcp-client/ codex-mcp/   built-in tools and MCP client
  sandboxing/ linux-sandbox/ bwrap/ windows-sandbox-rs/ execpolicy/   OS sandboxes and command rules
  hooks/ skills/ plugin/ memories/ rollout/ thread-store/ history/   extension points and persistence
  otel/ analytics/ feedback/   telemetry
sdk/typescript/        @openai/codex-sdk: spawns `codex exec --json`; src/{codex,thread,exec,events,items}.ts
sdk/python/            Python SDK
codex-cli/             npm wrapper (`bin/codex.js`, package @openai/codex) that launches the Rust binary
.github/workflows/     rust-ci.yml, rust-release.yml (+ macOS provisioned, windows), bazel.yml, sdk.yml, cargo-deny.yml
2882 use codex_protocol      423 use codex_config        305 use codex_tools
 166 use codex_features      159 use codex_history       149 use codex_extension_api
 141 use codex_exec_server   132 use codex_mcp           124 use codex_otel
 124 use codex_network_proxy 113 use codex_analytics     112 use codex_sandboxing
 105 use codex_login          95 use codex_utils_path_uri 84 use codex_thread_store
```
(Counts: `grep -rhoE '^use codex_[a-z_]+' core/src | sort | uniq -c | sort -rn | head -15`.) 17 crates depend on `codex-core`; `protocol` is the leaf. Entry points: `codex` (`cli/src/main.rs`), `codex-exec`, `codex-tui`, `codex-app-server` (`app-server/src/main.rs`, 178 L). Build: cargo + Bazel (`MODULE.bazel`), `justfile`; release `rust-release.yml`, `rust-release-provisioned-macos.yml`; signing details [INFERENCE; `grep -n 'codesign\|notar' .github/workflows/rust-release-provisioned-macos.yml`].

**Key files.**

| Path:line | Purpose | Verdict |
|---|---|---|
| `app-server-protocol/src/protocol/common.rs:583-2183` | method + notification catalog | copy naming for our typed event stream (B5) |
| `core/src/session/turn.rs:229,558,564` | loop, budget gate | adapt loop shape; count rounds, not tokens |
| `core/src/config/mod.rs:1323,1432,285,295` | budgets and sub-agent caps | adapt idea of ceilings |
| `protocol/src/protocol.rs` (`AskForApproval`, `SandboxPolicy`) | approval/sandbox enums | copy as config enums |
| `protocol/src/auth.rs:9-21` | `AuthMode` | adapt (host-supplied tokens; legal gate) |
| `exec/src/exec_events.rs:13-32` | headless JSON events | copy for the `codex exec` adapter |
| `core/src/exec.rs:67` | default exec timeout 10 s | copy as a tool-level default |
| `app-server/README.md` (top) | approval answers, human checkpoints | copy enumerated answers |
| `sdk/typescript/src/{exec,thread,events}.ts` | thin child-process client | adapt to Swift `Process` |
| `execpolicy/` | rule engine | avoid for MVP; 3-value prefix list |

**Copy / adapt / avoid.** Copy: app-server JSON-RPC as the UI/agent seam, thread/turn/item with started/delta/completed, approvals as server requests with enumerated answers, steering queue, schema-generated types (Swift Codable from `generate-json-schema`, [INFERENCE; validate by running it). Avoid: no step counter (we need one), a config surface of hundreds of keys, policy retirements that break clients, doc URLs that moved (pin by date). KMP lens: no KMP-specific flow found in the pages read (track-chat-b section 6).

---

### 3.5 Coucou (Louis-CFM/coucou @ `f374e781`, MIT code)

**UX.** A notch companion that watches agent sessions (Claude Code, Codex, Gemini CLI, Cursor, Copilot CLI, OpenCode, Amp, Hermes and others) and surfaces approvals, questions and a small chat; also Mac window, iOS/Android apps, Tauri for Win/Linux (`README.md`, `CLAUDE.md`). Approval card: one at a time, queue max 5, allow/deny, allow may carry `updatedPermissions` (`HookServer.swift:4215`). Plan gauge: five-hour and seven-day windows (`ClaudePlanGauge.swift`). Character drawn in code (`Canvas` + `TimelineView`), no Rive/Lottie. Rules (`CLAUDE.md`): never block the agent; never overwrite `~/.claude/settings.json` without dated backup, merge, diff and confirmation; no telemetry; keys in Keychain; never approve without an explicit click.

**System design.** SwiftUI + AppKit, Swift 6, XcodeGen (`NotchBuddy/project.yml`), shared `CoucouKit`. IPC: unix socket `nb.sock` (`HookServer.swift:22-25`; `chmod 0600`, same-UID `getpeereid`, 32 connection ceiling L36, L530); shell wrapper + embedded Python relay `nb-hook`. Third-party agents join by adding `coucou_agent` matching `^[a-z0-9-]{1,24}$` (`docs/AGENTS.md`). Hook installer previews the merge, backs up, refuses if the file changed since preview (`ClaudeSettingsFile.swift:5-60`, `HookServer.swift:1817-1870`); hook timeouts 10 s, `PermissionRequest` 120 s (L1852). Subscription relay runs the user's installed CLIs headless (`CLIRelay.swift:130-178`) found by `CLILocator`; BYOK direct chat in `ClaudeService.swift` (Keychain L6, `chat` L325, `chatOpenAICompatible` L399, nine providers). Large files (lesson, not to copy): `IslandViewContent.swift` 5444 LOC, `HookServer.swift` 4747, `SettingsView.swift` 2779.

**Agent architecture.** No own coding loop. Mochi repo agents call `claude --print` with limits `turnLimit` write 80 / read 25 (`brain/src/agents.ts:239`), `timeLimitMs` write 60 min / read 20 min (`:240`), tool flags (`:243-255`: `--permission-mode acceptEdits|default`, `--allowedTools Read,Edit,Write,Glob,Grep,Bash`, `--disallowedTools` denying WebFetch, WebSearch, `git push`, `gh`, `curl`, `wget`, `ssh`, `scp`, `npm publish`, `git remote`, `--strict-mcp-config`), one `git worktree` per run on `mochi/<id>/<stamp>`, removed in `finally`. On `error_max_turns` it keeps the session and asks once more for a report limited to 3 turns (`REPORT_AGAIN`, `:336-350,370`). Usage per run `{costUsd, input, cacheWrite, cacheRead, output, turns}`, failed runs counted (`addUsage` `:225-233`). Relay hardening (`CLIRelay.swift:130-178`): Claude `-p --output-format json --tools <...> --setting-sources "" --strict-mcp-config --no-session-persistence --disable-slash-commands`; Codex `exec --json --skip-git-repo-check --ephemeral --ignore-user-config --ignore-rules --sandbox read-only`.

**One message and one tool call (observed Claude Code agent).**
1. Prompt in terminal; `UserPromptSubmit` hook; `nb-hook` relays JSON over `nb.sock`; pill goes to thinking.
2. Model requests Bash; `PreToolUse`; ticker shows the step (`localizedStep`, `HookServer.swift:1579`).
3. `PermissionRequest` blocks; `processPermissionRequest` L1053 builds `QueuedApproval`, keeps the socket fd open, plays sound, shows the card (L1100-1200).
4. Click -> `sendApprovalDecision` L1311 -> relay prints `{hookSpecificOutput:{hookEventName:"PermissionRequest",decision:{behavior:"allow"}}}` (L4218) and Claude Code continues. If the agent answers first, the fd closes and the card drops (L1170-1180). After 115 s the card drops and the agent re-asks in its terminal (L1190).
5. `PostToolUse` removes the matching entry by `inputKey` (`ApprovalQueue.resolved`); `Stop` sets the pill to finished for 5 s.
Chat case: query -> `ClaudeService.chat` -> API (Keychain key) or `CLIRelay.ask` subprocess -> `state.chatHistory`.

**Architecture map** (verbatim, track-chat-b 10.2):
```
NotchBuddy/                    macOS app (Swift 6, SwiftUI+AppKit); project.yml -> xcodegen -> NotchBuddy.xcodeproj; deployment target macOS 15, xcodeVersion 27.0
  Sources/App/        77586 L  155 entries: HookServer.swift, ClaudeService.swift, CLIRelay.swift, IslandViewContent.swift, SettingsView.swift, FlowHub*.swift, Voice/, PhoneLink/
  Sources/CoucouKit/   6177 L  shared UI + engine: BotEngine.swift (1945 L), MochiOutfitDrawing.swift (1987 L)
  Sources/Phone/       8315 L  iOS companion (HomeView.swift ...)
  Sources/Widgets/      835 L  WidgetKit
  Sources/NotificationContent|NotificationService/   iOS notification extensions (95 and 38 L)
brain/      TypeScript CLI (tsx src/cli.ts): agents.ts, config.ts, fts.ts, mask.ts, records.ts, mcp/ ; vitest
cloud/      Cloudflare Worker + schema.sql (wrangler.toml)
relay/      Cloudflare Worker relay (wrangler.toml)
windows/ linux/ android/   Tauri 2 / native ports
scripts/    70 entries: release.sh (sign, notarize, staple), test-*.sh (hook, approval, cli-relay), cloud-test-build.sh
.github/workflows/  build.yml (macos-latest: brew install xcodegen; xcodegen; shell tests), release.yml, android*.yml, linux.yml, windows*.yml, phone-link.yml
128 Foundation  100 SwiftUI  73 AppKit  21 Combine  14 UIKit  14 CloudKit  14 AVFoundation
  9 CryptoKit    6 UserNotifications  6 Speech  6 CoreGraphics  5 WidgetKit  5 AppIntents  4 Security  4 QuartzCore
```
(Single Swift target, so the import list is framework counts: `grep -rhE '^import ' NotchBuddy/Sources --include=*.swift | sort | uniq -c | sort -rn | head -15`.) Entry: SwiftUI app target `NotchBuddy` in `Sources/App`; `brain/src/cli.ts`. Build/packaging: `project.yml` -> `xcodegen generate` -> Release build with `ENABLE_HARDENED_RUNTIME: YES`, `CODE_SIGN_STYLE: Manual`, `-strict-concurrency=complete`; `scripts/release.sh` finds the "Developer ID Application" identity (L66), xcodegen (L93), `xcrun notarytool submit "$ZIP" --keychain-profile coucou-notary --wait` (L121), staple (L131). This is the release path of ADR 0001.

**Key files.**

| Path:line | Purpose | Verdict |
|---|---|---|
| `scripts/release.sh:66,93,121,131` | sign, xcodegen, notarize, staple | copy (rename identity/profile) |
| `NotchBuddy/project.yml` | xcodegen spec, hardened runtime | copy |
| `Sources/App/HookServer.swift:1053-1200,1311,4215-4233` | fd-held approvals, decision JSON | adapt, split into files < 500 LOC; deny on timeout (B6) |
| `Sources/App/ApprovalQueue.swift:37` | queue cap 5, `inputKey` | copy |
| `Sources/App/CLIRelay.swift:130-178` | headless read-only flag sets | adapt for the CLI adapters; ToS open item |
| `Sources/App/ClaudeService.swift:6-25,130-215,325` | Keychain BYOK, model lists | adapt (add streaming for all providers) |
| `Sources/App/ClaudePlanGauge.swift:20-50` | `rate_limits` parsing, clamps | copy |
| `Sources/App/ClaudeSettingsFile.swift:5-60` | safe settings merge | copy pattern |
| `brain/src/agents.ts:225-400` | limits, worktree, recovery, usage | copy numbers (B4) |
| `scripts/test-*.sh` | shell tests with fake sockets | copy idea for AgentKit integration tests |

**Copy / adapt / avoid.** Copy: fd-held approvals with queue cap and timeout (we deny on timeout), settings-merge discipline, read-only headless flag sets, worktree per autonomous run, `error_max_turns` then report recovery (+3 rounds), usage accounting including failed runs, plan gauge from `rate_limits`, whats-new locale gate, drawn-in-code mascot. Avoid: 4-5k LOC files, non-streaming Google/OpenAI chat (`ClaudeService.swift` L558), hardcoded English errors in services, AX polling of Claude Desktop (`ClaudeDesktopChatWatcher.swift`, fragile, needs Accessibility permission), fixed `max_tokens` 4096, any reuse of name/Mochi/sounds.

---

### 3.6 VS Code as an AI-chat host (microsoft/vscode @ `045ab5fb`, MIT)

Short form; the IDE subsystems are in section 5.

- **UX/system.** Chat is a workbench part (`workbench.parts.chat`, `layoutService.ts:21-32`). Agent host `src/vs/platform/agentHost` (AGENTS.md 1203 lines) runs harnesses for Claude Agent SDK 0.3.304 (`package.json:184`), Codex 0.170.0 (`:187`) and Copilot over the "AHP" state protocol: `ChatTurnStarted`, `ChatDelta`, `ChatToolCallStart/Delta/Ready/Approved/Denied/Complete`, `ChatTurnComplete/Cancelled`, `ChatError` (`common/state/protocol/channels-chat/actions.ts:51-470`).
- **Transport (BYOK vs managed).** `claudeProxyService.ts:62-72`: `proxy` = Copilot-routed Claude via Copilot CAPI (default); `native` = BYO Anthropic with `ANTHROPIC_API_KEY` or `CLAUDE_CODE_OAUTH_TOKEN`. Proxy mode strips the user's `ANTHROPIC_API_KEY` (`claudeSdkOptions.ts:387-395`); spend is `copilot_usage.total_nano_aiu` (`claudeProxyService.ts:74-76`). Third-party use of CAPI: [UNVERIFIED], no public API evidence; decision B7 keeps Copilot out of our backend.
- **Round limit.** `chat.agent.maxRequests` default 50 (`chat.shared.contribution.ts:3115-3121`; agents window default 1000). In `toolCallingLoop.ts:1446-1455`, at the limit autopilot extends by `round(limit*3/2)` up to 200 silently; otherwise `hitToolCallLimit` asks "Continue to iterate?" with `round(limit*1.5)` (`:1702-1705`). Adopted in B4.
- **GenUI.** MCP Apps host context `theme`, `styles.variables` (`--color-*` mapped to `--vscode-*`), `displayMode`, `locale`, `platform` (`mcpToolCallUI.ts:313-345`); per-resource CSP `default-src 'none'; script-src 'self' 'unsafe-inline' 'unsafe-eval' ...; connect-src 'self' ...; object-src 'none'` (`chatMcpAppModel.ts:545-556`).
- **Key files.** `agentHost/node/claude/claudeProxyService.ts:62-76` (transport, copy the two-transport idea), `contrib/chat/browser/chat.shared.contribution.ts:3115-3121` (limit setting, copy), `extensions/copilot/.../toolCallingLoop.ts:1446-1455,1693-1706` (soft stop, copy), `contrib/mcp/browser/mcpToolCallUI.ts:313-345` (host context, copy), `channels-chat/actions.ts:51-470` (event vocabulary, copy), `contrib/webview/browser/webviewElement.ts:436` (sandbox, avoid: it includes `allow-same-origin`), `chatMcpAppModel.ts:545-556` (CSP, adapt stricter).
- **Architecture map.** See section 5.2 (excerpt verbatim, shared with the IDE blueprint); not duplicated here.
- **Copy/adapt/avoid.** Copy the event vocabulary, Continue-at-limit UX and the host-context contract (theme variables + locale) (B4, B5, B14). Adapt the webview sandbox to `allow-scripts` only. Avoid the Marketplace (terms) and the Copilot proxy path.

### 3.x Validation items carried from tracks

| # | Item | Command / action | Source |
|---|---|---|---|
| V1 | Claude Desktop sets `maxTurns` anywhere? | search main bundle for `maxTurns:` callers | track-chat-b 1.3 |
| V2 | Desktop iOS live frame source | `strings` on the macOS `@ant/claude-native` binding | track-chat-b 1.6 |
| V3 | Desktop macOS signing path | `codesign -dvv /Applications/Claude.app` | track-chat-b 10.3 |
| V4 | Codex persistence engine | `grep -n rusqlite codex-rs/thread-store/Cargo.toml` | this section |
| V5 | Codex schema -> Swift codegen | `codex app-server generate-json-schema` then a Swift generator | track-chat-b 2.2 |
| V6 | Codex macOS signing | `grep -n 'codesign\|notar' .github/workflows/rust-release-provisioned-macos.yml` | track-chat-b 10.1 |
| V7 | OpenBot event names between turn/start and turn-completed | read `docs/architecture/events.md`, run with logging | track-chat-a 1.4 |
| V8 | OpenBot visual network egress | visual with `fetch("https://example.com")`, read console | track-chat-a 7.3 |
| V9 | Paperclip board chat live | `pnpm install && pnpm dev`, `curl -N -X POST localhost:3100/api/board/chat/stream ...` | track-chat-a 7.6 |
| V10 | Coucou host detection of Android Studio/Xcode | check `TERM_PROGRAM` values | track-chat-b 6 |
| V11 | Headless subscription CLI use (Coucou pattern) vs provider ToS | legal read, ADR 0007 open item | track-chat-b 7 |
| V12 | Copilot CAPI third-party use | read Copilot product terms | track-ide 5.2 |
| V13 | Neither OpenBot nor Paperclip was launched; UX claims from file names are [INFERENCE] | `pnpm dev` / OpenBot dev build | track-chat-a 0 |

### Sources used in this section

- `/home/lomartins/research/agent-studio/track-chat-a/REPORT.md` (sections 0-7), `shared/from-track-chat-a.md`
- `/home/lomartins/research/agent-studio/track-chat-b/REPORT.md` (sections 0-10, probes 8a/8b), `shared/from-track-chat-b.md`
- `/home/lomartins/research/agent-studio/track-ide/REPORT.md` sections 2, 3, 4.6, 5
- `/home/lomartins/research/agent-studio/synth/decisions.md` (B4-B7, B9, B12-B14, C4, C5, C8)
- License files fetched 2026-12-02 with `curl -sL https://raw.githubusercontent.com/<owner>/<repo>/<commit>/LICENSE | head -5` for nightly-labs/openbot, paperclipai/paperclip, openai/codex, Louis-CFM/coucou (+ `LICENSE-ASSETS.md`)
- https://code.claude.com/docs/en/desktop and `.../hooks` (as cited by track-chat-b, accessed 2026-12-02); https://learn.chatgpt.com/docs/app (accessed 2026-12-02 via track-chat-b)

<!-- section complete -->
