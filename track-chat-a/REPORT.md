# REPORT track-chat-a: OpenBot and Paperclip

## 0. Methodology
| Item | OpenBot | Paperclip |
|---|---|---|
| Repo | github.com/nightly-labs/openbot | github.com/paperclipai/paperclip |
| Commit analyzed | d423a107d95c1c067b6501ab90f0e2b9d18bb513 (2026-12-02, shallow clone of default branch) | debfa75a7a851efa92a3757572c1669008e73776 (2026-12-02, shallow clone) |
| Version | 0.81.3 (package.json) | not read (see server/CHANGELOG.md) |
| Language/stack | TypeScript, Electron, SolidJS, Bun, Effect (package.json keywords; `Schema`/`Effect` imports in src/backend) | TypeScript, pnpm monorepo, Postgres via drizzle (packages/db), React + i18next UI (ui/src) |
| License | PolyForm Noncommercial 1.0.0 (LICENSE). Not reusable in a commercial product | MIT (LICENSE) |
| Maintenance | Releases "almost every day" (README); last commit on analysis day | Last commit on analysis day |

Method: static reading of source and docs in the cloned trees plus grep verification (section 7, 2026-12-02 hardening pass). Neither app was run; no live traces. Runtime gap closed only by exact validation commands in section 7.6. Flows in sections 1.4 and 2.4 are assembled from cited fragments; gaps are marked [INFERENCE]. Paperclip board-chat path is now traced end to end in section 7.2.
Cost log: rounds and tokens are not exposed to the worker process; see `logs/track-chat-a.log` and `progress.md`. Rounds used: budget was 40 tool rounds; exact count and token/cost totals are not available to the worker (this attempt used about 25 calls after recovering the earlier clone step).

---
## 1. OpenBot

### 1.1 UX
- Desktop workspace of persistent agents; each agent has own workspace, conversation, queue (README "What works"). Shared channel chats with one task owner and Stop/Resume/Reassign/Archive controls.
- Agent actions are not confirmed per tool: README warning states agents run with `danger-full-access` and `approvalPolicy: never` after first-launch consent. Do not copy this default.
- Context meter per agent with automatic compaction (README).
- Rich replies: typed UI blocks (confirm, quick replies, choice, form) and sandboxed HTML "visual replies". Mermaid and HTML code fences get a preview (`packages/contracts/src/chat-preview.ts`).
- Quiet runs: scheduled/script runs can end silently via `routine_no_update` tool so the chat is not filled with filler (docs/architecture/agents.md "Quiet routine runs").

### 1.2 System design
- Electron main/preload/renderer split with sandbox, context isolation, IPC sender validation as non-negotiable rules (AGENTS.md "Non-negotiable").
- Backend in `src/backend` (agent-service.ts 8240 lines, acp-client.ts 5719 lines, app-server-client.ts 1211 lines). Contracts shared in `packages/contracts`, strings in `packages/i18n`.
- Persistence: local database file `openbot.db` (AGENTS.md; engine CONFIRMED SQLite via Node built-in `node:sqlite` `DatabaseSync` (src/backend/agent-data/agent-database-host.ts:4,113; openbot-database.ts:2); see 7.1); event-sourced style tables `orchestration_events`, `orchestration_command_receipts`, `projection_threads`, `projection_turns`, `projection_thread_messages`, `projection_deliveries`, `projection_queue_state`, etc. (`src/backend/migrations/0008-baseline.ts`). Migrations are irreversible by policy; no pre-upgrade backup.
- Remote/mobile: local-first; phone keeps an encrypted read-only cache (AGENTS.md "Product constraints"); Team API with 60-day wire-compat window.
- Local automation: loopback HTTP listener with bearer token, refuses requests with `Origin`, rate limited by `automationRunsPerHour` (default 30) (docs/architecture/agents.md, "Local scripts API").

### 1.3 Agent architecture
- OpenBot does not implement a model loop. It drives provider runtimes: Codex App Server via JSON-RPC (`turn/start`, `turn/steer`, `turn/interrupt`; `src/backend/app-server-client.ts:98,432,898`), ACP agents via `@agentclientprotocol/sdk` (`src/backend/acp-client.ts`, `acp-connection.ts`), Claude via `claude-client.ts`, plus Pi/Muse/custom endpoints (`pi-client.ts`, `agent/custom-endpoints.ts`).
- Steering a running turn: ACP extension `_session/steering` when advertised (`src/backend/acp-session-steering.ts:12`).
- Scheduling: `agent/drain-scheduler.ts` drains per-agent queues by "lane" (main lane, task lane, messaging lane; lines 140-172). Busy-session retry 15 s up to 2 min (lines 98-99).
- Idempotent user sends: `userSendKey` + `mailbox.receiptForKey` (`agent-service.ts:7319-7321`).
- Tool surface: 11 direct tools + 3 discovery tools (`tool_search`, `tool_describe`, `tool_call`) from `agent/tool-catalog.ts`; rationale: every model step resends full context, so fewer round trips beat smaller schemas (docs/architecture/providers.md "Built-in tool discovery").
- Context control: `agent/context-compaction.ts` (threshold `CONTEXT_COMPACTION_THRESHOLD = 0.8`, line 39; timeout 120 s; stops after 2 failed/ineffective compactions, lines 40-43,72); `agent/cache-expiry-compaction.ts` (fires at 0.9 of cache TTL, only if >= 200 000 tokens and TTL >= 1 h, lines 1-4). Compaction modes per client: `native | events | request | handoff` (context-compaction.ts:99-113).
- Completion guard: `agent/finish-check.ts` runs a bounded review of the final answer (deadline 30 s, line 4).
- Round/iteration limit: none found. Grep for maxSteps/maxTurns/maxIterations in `src/backend` returned only `timeoutMs` style values. [INFERENCE] limits are delegated to each provider CLI. Validate: grep provider adapters for `--max-turns` equivalents; none found in `src/backend`.
- Usage: per-provider usage readers (`agent/account-usage.ts`, `cursor-usage.ts`, `kimi-usage.ts`, `opencode-usage.ts`) show provider quota windows, not per-message cost. Credits for media in `agent/credit-media-tools.ts`.

### 1.4 One message, one tool call
1. UI sends message with `clientMessageId`; `AgentService.sendMessage` derives `userSendKey` and returns the stored receipt if already seen (`agent-service.ts:7319`).
2. Message is persisted and enqueued as a delivery (`projection_deliveries`, `projection_queue_state`).
3. `DrainScheduler` picks the lane; if provider session busy it retries with backoff.
4. Provider client opens/resumes session and sends `turn/start` (Codex) or ACP prompt (`app-server-client.ts:432,590`).
5. Provider streams events; OpenBot buffers deltas (`agent/delta-buffer.ts`) and projects them to messages/activities.
6. Tool call: provider calls an MCP/dynamic tool; `agent/openbot-tool-router.ts` resolves `tool_call{name,arguments}`, keeps request/thread/turn/call ids and the abort signal, dispatches to the same handler as a direct call (docs/architecture/providers.md).
7. Interactive tool (`ask_user`, UI block): block stored with status `pending`; answer from desktop/phone/script resumes the turn; status `answered|expired|closed` (`ui-blocks.ts:153-158`).
8. Turn completes; `finish-check` may run; compaction checked against 0.8 threshold; `turn-completed` event emitted.
9. Stop: `turn/interrupt` with threadId and turnId (`app-server-client.ts:898,965`).
Gaps: exact event names between steps 5 and 8 not traced. [INFERENCE] Validate by running with logging and reading `docs/architecture/events.md`.

### 1.5 Copy / avoid
Copy: idempotent send keys; lane-based FIFO queue with crash-safe persistence; compaction thresholds and "stop after 2 ineffective compactions"; small tool catalog plus search/describe/call; typed UI blocks with status lifecycle; quiet-run marker; per-locale typed catalogs checked in CI.
Avoid: `danger-full-access` + no approvals by default; 8k-line service classes; irreversible migrations without backup; PolyForm-NC code (do not copy source).

---
## 2. Paperclip

### 2.1 UX
Company-style control plane: agents with roles (ceo, cto, cmo, cfo ...; `packages/shared/src/constants.ts:55`), issues/tasks, projects, budgets, approvals, artifacts panel (`ui/src/components/ArtifactsPanel.tsx`), chat channels and connectors (`ChatComposer.tsx`, `AgentChatSidebar.tsx`, doc/CHANNELS.md). HTML artifacts render in a sandboxed iframe (`HtmlArtifactPreview.tsx`). UI is not a coding chat first; it is an orchestration dashboard. [INFERENCE from file names; validate by running `pnpm dev`.]

### 2.2 System design
- Monorepo: `server/`, `ui/`, `packages/{db,shared,adapter-utils,adapters/*,mcp-server,paperclip-runner,plugins}`.
- Postgres with drizzle schema (`packages/db/src/schema/*`), including `agent_wakeup_requests`, `heartbeat_runs` (referenced in `agent-run-cancellation.ts`), `budget_policies`, `budget_incidents`, `automatic_run_brakes`. Embedded Postgres supervisor exists (`server/src/embedded-postgres-supervisor.ts`).
- Server modules in hexagonal style: `server/src/modules/run-dispatch/{domain,application,adapters}`, `agent-lifecycle`.
- Secrets, redaction, auth in `server/src/{secrets,redaction.ts,log-redaction.ts,auth}`.
- Large legacy files: `server/src/services/heartbeat.ts` 4914 lines, `budgets.ts` 1405, `costs.ts` 689.

### 2.3 Agent architecture
- Runs are finite. "Paperclip does not keep an agent process alive between turns. A heartbeat run is finite: it starts, performs work, records a terminal result, and exits" (doc/architecture/durable-continuation-scheduler.md). Continuation = new run created from DB state. Scheduler interval default 30 000 ms, min 10 000 ms (same file).
- Statuses: wakeup `queued|deferred_issue_execution|claimed|coalesced|skipped|completed...` and run `queued|scheduled_retry|running|succeeded|interrupted|failed...` (`packages/shared/src/constants.ts:1088-1110`).
- Adapter contract: `ServerAdapterModule { execute(ctx): Promise<AdapterExecutionResult>; testEnvironment() }` (`packages/adapter-utils/src/types.ts:508-511`). Result carries `usage`, `usageByModel`, `usageBasis: per_run|session_cumulative`, `costUsd`, `costUsdExact`, `sessionId` (types.ts:102-149). Adapters: claude-local, codex-local, cursor-local/cloud, gemini-local, grok-local, hermes, kimi-local, opencode-local, pi-local, openclaw-gateway.
- ACP run: coordinator with 4 fixed steps (startup, turn, settlement, result) and a 6-resource ledger so cleanup always happens (doc/acp-run-lifecycle.md).
- Round limits: `maxTurnsPerRun` adapter config; for Claude `if (maxTurns > 0) args.push("--max-turns", String(maxTurns))` (`packages/adapters/claude-local/src/server/execute.ts:448,897`). UI default 1000 (`claude-local/src/ui/build-config.test.ts:32`), 0 means no flag. Time: `timeoutSec` (0 = none in UI build-config.ts:42), `graceSec` 15 for SIGTERM (`index.ts:94-95`).
- Cost limits: `budget_policies` columns `scopeType` (company|agent|project), `windowKind` (calendar_month_utc|lifetime), `amount` (cents), `warnPercent` default 80, `hardStopEnabled` default true; metric `billed_cents` (`packages/shared/src/constants.ts:1056-1066`, `budget_policies.ts:10-17`). `budgets.ts:99-103`: observed >= amount gives `hard_stop`, >= warn% gives `warning`. Hard stop pauses the scope and cancels running work (`pauseAndCancelScopeForBudget`, `budgets.ts:407`); admission recheck before starting runs (`evaluateAdmissionInTransaction`, `budgets.ts:805`); reservations in `budget-reservations.ts`.
- Circuit breaker: `automatic_run_brakes` state `closed|open|half_open` per company (`packages/db/src/schema/automatic_run_brakes.ts`).
- Stop: cancellation sets `executionCancellation.state = "requested"`; `agentRunWritesRevoked` makes all further writes by that run fail with `agent_run_superseded`/forbidden, before the process is confirmed dead (`server/src/agent-run-cancellation.ts:6-47`).

### 2.4 One message, one tool call
1. Trigger (user comment, chat inbound, schedule, callback) creates an `agent_wakeup_requests` row; duplicates coalesce (`status coalesced`).
2. Budget admission check for company/agent/project scopes; hard stop refuses start (`budgets.ts:805`).
3. Heartbeat scheduler (or immediate dispatch) claims the wakeup and creates `heartbeat_runs` row, status `queued` -> `running`.
4. Adapter `execute(ctx)` spawns the CLI/runtime in a workspace (cwd/worktree from `paperclipWorkspace` context, `execute.ts:450-455`), passing `--max-turns` if set.
5. Tools are called by the CLI itself; Paperclip tools reach the server through a runtime tools token (`server/src/runtime-tools-token.ts`) and agent JWT (`agent-auth-jwt.ts`). Every write checks `assertAgentRunWriteAllowed` inside the write transaction.
6. Adapter returns `AdapterExecutionResult` with usage/cost; `costs.ts` records cost events; `budgets.evaluateAffectedScopes` may open a soft or hard incident.
7. Run ends `succeeded|failed|interrupted`; liveness classified (`RUN_LIVENESS_STATES`: completed, advanced, plan_only, empty_response ...); continuation may queue a new run.
Board chat path traced in 7.2: it does NOT use heartbeat wakeups for the reply; it spawns `claude -p` directly over SSE. Agent chats and issue comments use the heartbeat path above.

### 2.5 Copy / avoid
Copy: budget policy table shape (scope, window, amount, warnPercent, hardStop) and the admission-before-run check; run result contract with `usageBasis` (avoids double counting cumulative sessions); revoke write authority at Stop before process death; resource ledger for guaranteed cleanup; circuit breaker per workspace; `testEnvironment()` preflight per adapter.
Avoid: round default 1000 (effectively unlimited); 4.9k-line `heartbeat.ts`; Postgres requirement for a desktop app; company/CEO metaphor for a KMP dev tool.

---
## 3. Round limit design (input for track synthesis and ADR 3)
Facts: OpenBot has none; Paperclip forwards `--max-turns` (default 1000) and adds money budgets. Neither gives a per-session UI limit.
Proposal for `packages/agent`:
- Config precedence (low to high): built-in default 25 < `config.json` `agent.maxRounds` < project `.kmpstudio/config.json` < workspace/user settings < session override (`/rounds N`).
- Counter: local variable `round` in the loop function (`packages/agent/src/loop.ts`), incremented once per model call. Check at top of each iteration: `if (round >= limits.maxRounds) return stop("max_rounds")`.
- Stop: `AbortController` passed to model stream and to tool executors; on abort, emit `run.stopped{reason}`, persist partial usage.
- Also enforce: `maxTokens` budget, `timeoutSec`, `maxCostUsd`; first to trigger wins; reason logged in the usage record.
- Pre-run estimate: `estimatedCost = rounds * (avgInputTokens*priceIn + avgOutputTokens*priceOut)` using the session's running average; show before sending when `/rounds` raises above default. [INFERENCE] needs calibration by track-cost.
- UI: progress `round/maxRounds`, cost meter, Cancel button bound to the AbortController.
- Junior path: change `DEFAULT_MAX_ROUNDS` in `packages/agent/src/limits.ts`; test `packages/agent/test/limits.test.ts`.
- Provider-delegated mode: if a provider CLI is driven (Claude CLI), also pass `--max-turns` (Paperclip precedent), but count rounds ourselves from stream events.

## 4. GenUI findings
OpenBot typed blocks (`ui-blocks.ts`): types `confirm | quick_replies | choice | form`; form field kinds `text|textarea|select|segmented|date`; ids must match a pattern and not start with `_`; size limits in `UI_BLOCK_LIMITS`; status lifecycle `pending|answered|expired|closed`; secret fields flagged. Paperclip is not GenUI; only HTML sandbox.
OpenBot HTML visual: `CHAT_VISUAL_FRAME_SANDBOX = "allow-scripts allow-forms"`, `CHAT_VISUAL_HTML_LIMIT = 512000`, height clamp 80..2000, host theme passed in URL fragment `openbot-theme=`, bridge methods named `ui/message`, `ui/update-model-context`, `ui/open-link`, `ui/notifications/size-changed` (chat-visual.ts:12-24). [INFERENCE] naming follows the MCP Apps convention; validate against the MCP Apps spec (track-chat-b or synthesis).
CSP for static previews (packages/contracts/src/chat-preview.ts:16-24) and exact sandbox strings: see 7.3 (verbatim). The earlier [INFERENCE] is RESOLVED: the interactive visual document (`chatVisualDocument`, chat-visual.ts:561) injects NO CSP meta tag; only the static path (chat-visual.ts:598) prepends `CHAT_HTML_PREVIEW_POLICY`. Interactive visuals therefore depend on the iframe sandbox plus the host window CSP.
Recommendation: typed catalog as primary renderer (native SwiftUI views for KMP studio), HTML iframe/WKWebView only as opt-in escape hatch with the same constraints (opaque origin, no same-origin, CSP none, size cap, no network).

## 5. i18n findings
- OpenBot: `packages/i18n/src/messages/<locale>/<area>.ts`; English is source; keys written as literals so `bun run i18n:check` can find them; plural = object `{one, other}`; `defineMessages(prefix, ...)` enforces key prefix; untranslated keys must be listed in `packages/i18n/untranslated.json` or CI fails; missing key shows English; keep button labels short (1.5x rule) (docs/i18n.md). pt-BR is stored as `pt`.
- Paperclip: `ui/src/i18n/locales/*.json` auto-discovered by `import.meta.glob` (locales.ts), `assertValidLocaleMessages` at load, `DEFAULT_LOCALE = "en"`, i18next `fallbackLng` (index.ts:9). 40 locale files including pt-BR.json and es.json. This is the closest model to "add a language = one file + one test".
- Gap vs our brief: neither defaults to pt-BR. Our fallback chain pt-BR -> en must be explicit.

## 6. Source-conflict and validation notes
- Reread of shared/from-*.md on 2026-12-02 (after orchestrator depth note): no conflicts with track-chat-b or track-business. Consistent: Codex has no turns flag (chat-b), Claude CLI --max-turns exists (Paperclip uses it for agent runs; board chat does not). License claims (PolyForm-NC, MIT) recorded; track-business has not verified them: LICENSE files cited here are the evidence.
- To validate [INFERENCE] items: run both apps locally, capture a message with logging, compare to sections 1.4 and 2.4.

---
## 7. Hardening addendum (evidence pass, 2026-12-02)
All paths relative to the pinned trees: OpenBot d423a107, Paperclip debfa75a.

### 7.1 OpenBot persistence engine: SQLite (confirmed by grep)
```
src/backend/agent-data/agent-database-host.ts:4   import { constants, DatabaseSync, type StatementSync } from "node:sqlite";
src/backend/agent-data/agent-database-host.ts:113 const database = new DatabaseSync(request.databasePath, {
  readOnly: request.mode === "read", allowExtension: false,
  enableForeignKeyConstraints: true, enableDoubleQuotedStringLiterals: false,
  timeout: request.limits.busyTimeoutMs });
:122  database.exec("PRAGMA trusted_schema = OFF");
:123  database.exec(`PRAGMA max_page_count = ${request.limits.maxPageCount}`);
```
Behavior: per-agent SQLite files opened through Node's built-in sqlite (no native addon), extensions off, schema trust off, page cap, authorizer required (`setAuthorizer` check at :124), `PRAGMA user_version` gate (:139-147). Main store `src/backend/openbot-database.ts:2` also imports `DatabaseSync` type from `node:sqlite`. Relevance: copy the idea (embedded SQLite, versioned schema, event-sourced projections) for `packages/agent` store; on macOS use GRDB/SQLite.swift or SQLDelight (KMP-friendly). Avoid: irreversible migrations without backup.

### 7.2 Paperclip board chat: ChatComposer to server, traced
Flow (each step has the line that proves it):
1. `ui/src/components/ChatComposer.tsx:48,146,174` props `onSubmit`; `canSend = !disabled && !submitting && value.trim().length > 0`; default `submitKey = "mod-enter"` (:119). No stop prop: composer only has submit.
2. `ui/src/pages/BoardChat.tsx:548-560`: `new AbortController()`, `setTimeout(() => controller.abort(), 130000)`, `fetch("/api/board/chat/stream", {method:"POST", body:{companyId, message, taskId}, signal})`.
3. Server `server/src/routes/board-chat.ts:99` `router.post("/board/chat/stream")`. Guards: experimental flag `enableConferenceRoomChat` else 403 FEATURE_DISABLED; `deploymentMode !== "local_trusted"` -> 403 DEPLOYMENT_MODE_UNSUPPORTED; `assertCompanyAccess`; `MAX_CONCURRENT_BOARD_CHATS = 3` (:65) -> 429 BOARD_CHAT_BUSY.
4. Persist: find or create standing issue "Board Operations", `issueSvc.addComment(...)` stores the human message, `enqueueFastResponse(...)` (heartbeat side effect), history = last 20 comments (`comments.slice(-20)`).
5. Spawn (:255): `spawn("claude", args, {cwd:"/tmp", env:{PAPERCLIP_API_URL, PAPERCLIP_COMPANY_ID}})` with args (:228-245):
```
"-p","-","--output-format","stream-json","--include-partial-messages","--verbose",
"--append-system-prompt", systemPrompt, "--model","sonnet","--dangerously-skip-permissions"
```
   No `--max-turns`, no `--max-budget-usd`. Round bound = wall clock only: `setTimeout(..., 120000)` -> `proc.kill("SIGTERM")` (:273), and `res.on("close")` kills the child when the browser disconnects (:280). SSE headers `Content-Type: text/event-stream` (:215).
6. SSE events (server writes `data: {json}\n\n`): `start{issueId}`, `chunk{text}`, `status{text}`, `error{message}`, `done{issueId}`; UI parses line by line (`BoardChat.tsx:577-600`) and appends `chunk` text to `streamingText`.
Behavior vs structure: reply is a CLI subprocess stream, not an in-process loop. Cancel = close the HTTP connection (UI has no Stop button in BoardChat.tsx: `grep -n "stop\|Stop"` returns nothing). Relevance: copy SSE event vocabulary (`start/chunk/status/error/done`), concurrency cap and kill-on-disconnect; avoid `--dangerously-skip-permissions` and the lack of a visible Stop and round limit.

### 7.3 Sandbox and CSP strings, verbatim
OpenBot (packages/contracts):
```
chat-visual.ts:38  export const CHAT_VISUAL_HTML_LIMIT = 512_000;
chat-visual.ts:40  export const CHAT_VISUAL_FRAME_SANDBOX = "allow-scripts allow-forms";
chat-visual.ts:577 export const CHAT_VISUAL_STATIC_SANDBOX = "";
chat-preview.ts:16 export const CHAT_HTML_PREVIEW_POLICY = [
  "default-src 'none'", "style-src 'unsafe-inline'", "img-src data:", "font-src data:",
  "media-src data:", "form-action 'none'", "base-uri 'none'" ].join("; ");
```
Renderer `packages/ui/src/features/conversation/ChatVisual.tsx:138-141`: `<iframe sandbox={isStatic ? CHAT_VISUAL_STATIC_SANDBOX : CHAT_VISUAL_FRAME_SANDBOX} referrerpolicy="no-referrer" loading="lazy" ...>`. Host bridge `:185-186`: `if (!page || event.source !== page) return;` then `parseChatVisualMessage(event.data)`; `open-link` requires `userActed()` and `safeBrowserUrl()` (:197-204). Theme pushed by `postMessage(chatVisualThemeMessage(...), "*")` (:147).
Host window CSP (src/main/content-security-policy.ts:15-27): `default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; ... object-src 'none'; frame-src 'self' openbot-attachment: openbot-remote-attachment: openbot-visual: openbot-remote-visual: https://*.openbot.run http://127.0.0.1:* http://localhost:*; base-uri 'none'`.
Other iframes: `CodePreview.tsx:366 sandbox="allow-same-origin"`, `RemoteDesktopWorkspace.tsx:244 sandbox="allow-scripts allow-forms allow-same-origin allow-pointer-lock"` (remote desktop, not AI-generated content).
Paperclip: `ui/src/components/HtmlArtifactPreview.tsx:5-12` `srcDoc = htmlPreviewDocument(html)`, `sandbox="allow-scripts"`, with the comment "Never add allow-same-origin: the opaque origin is the cookie/storage" boundary.
Findings: (a) interactive OpenBot visuals carry no CSP of their own (`preamble()` chat-visual.ts:551-559 emits meta charset, viewport, style, bootstrap script only). [INFERENCE] network egress from a srcdoc visual is limited by the inherited host CSP `connect-src` (srcdoc documents inherit the embedder policy); validate by loading a visual that runs `fetch("https://example.com")` and reading the console. (b) The `ui/*` method names in the bridge match the MCP Apps vocabulary used by track-chat-b (ext-apps SEP-1865); that gives us one protocol for the escape hatch. For our product: sandbox `allow-scripts` only (Paperclip) plus a CSP meta (OpenBot static policy) is stricter than either alone; WKWebView equivalent: no `allow-same-origin`, `WKContentRuleList` blocking all network, no navigation delegate beyond `about:srcdoc`.

### 7.4 Architecture map: OpenBot (pruned, verbatim from `ls`)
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
```
Top cross-module imports (counted with `grep -rhoE 'from "(@openbot/[a-z-]+|\.\./(backend|main|renderer|preload))'`):
```
[backend]  684 @openbot/contracts | 159 @openbot/i18n | 102 @openbot/logging | 13 telemetry | 12 whatsapp | 12 team-client | 5 user-errors
[main]    1888 @openbot/contracts | 419 ../backend | 368 @openbot/i18n | 145 logging | 57 team-client | 5 telemetry | 3 brand
[renderer]1604 @openbot/ui | 1287 @openbot/contracts | 160 team-client | 107 i18n | 36 telemetry | 21 user-errors | 16 brand
[preload]   88 @openbot/contracts
```
Reading: `contracts` is the hub (schemas shared by all layers); main depends on backend; renderer depends on ui and contracts, never on backend (IPC only). Entry: `src/main/start.ts` (built to `out/main/start.js`), bootstrapped in `src/main/application-services.ts`. Build: electron-vite (`electron.vite.config.ts`), electron-builder (`electron-builder.yml`, `electron-builder.windows-signing.yml`), CI `.github/workflows/ci.yml`. Mirror in our repo: one `contracts` package (Kotlin multiplatform module `shared-contracts` + generated Swift types) that every layer imports; UI never imports agent code directly.

### 7.5 Architecture map: Paperclip (pruned)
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
```
Top cross-module imports (`grep -rhoE 'from "@paperclipai/[a-z-]+'`):
```
[server/src] 2935 @paperclipai/db | 1550 shared | 381 adapter-utils | 96 plugin-sdk | 55 adapter-codex-local | 39 paperclip-runner | 25 adapter-claude-local | 18 adapter-opencode-local
[ui/src]     1303 @paperclipai/shared | 28 adapter-utils | 15 adapter-codex-local | 6 adapter-claude-local | 5 adapter-kimi-local | 5 adapter-cursor-local
```
Reading: server is DB-centric (db, shared, adapter-utils); UI imports only shared plus adapter UI helpers, talks to server over HTTP/SSE. Entry: `pnpm dev` -> `server exec tsx ../scripts/dev-runner.ts watch` (package.json scripts.dev); server bootstrap `server/src/index.ts`, app wiring `server/src/app.ts`. Build: `pnpm run build` = `preflight:workspace-links && pnpm -r build`; CI `.github/workflows/pr.yml`, `release.yml`. Mirror: adapter interface (`packages/adapter-utils/src/types.ts`) as our `ProviderAdapter` (Claude CLI, Codex app-server, API key) so provider swap = new adapter package.

### 7.6 Validation commands for items that remain [INFERENCE]
- Visual egress: run OpenBot dev build, ask the agent for a visual containing `fetch("https://example.com")`; read renderer console for CSP violations. Expected if inherited: blocked by `connect-src`.
- Paperclip board chat live: `pnpm install && pnpm dev`, enable experimental flag `enableConferenceRoomChat`, `curl -N -X POST localhost:3100/api/board/chat/stream -H 'content-type: application/json' -d '{"companyId":"<id>","message":"ping"}'`; expect `start`, `chunk`..., `done`. Requires `claude` CLI on PATH and a company id.
- Round count in OpenBot: no counter exists (grep of `max.?(turns|steps|iterations)` in src/backend (non-test) returns only the browser-script cap `BROWSER_SCRIPT_MAX_STEPS = 200` (src/backend/browser-tools.ts:179, enforced in browser-script.ts:508-509 with result `step_limit`); no agent-loop cap. Re-run to confirm: `grep -rniE "max.?(turns|steps|iterations)" src/backend | grep -v test`).
- Not executed in this pass: any app launch (no GUI toolchain budget). Everything above is static plus grep, with line numbers.

### 7.7 Annotated key files (purpose / IO / side effects / lines / relevance)
| File | Purpose | Key lines | Relevance |
|---|---|---|---|
| openbot src/backend/app-server-client.ts | JSON-RPC client to Codex app-server | 98 `turn/start`, 432 steer, 459 interrupt | Copy: turn/steer/interrupt seam |
| openbot src/backend/agent/context-compaction.ts | Auto compaction | 39 threshold 0.8, 378 pressure check | Adapt: our compaction trigger |
| openbot src/backend/agent/drain-scheduler.ts | Lane queues per agent | lane key per agent | Adapt: serial queue per session |
| openbot packages/contracts/src/ui-blocks.ts | Typed GenUI blocks and validators | confirm/quick_replies/choice/form | Copy idea: typed catalog |
| openbot packages/contracts/src/chat-visual.ts | Sandboxed HTML visual and bridge | 38, 40, 561, 577, 598 | Adapt: escape hatch |
| openbot packages/ui/.../ChatVisual.tsx | Iframe host and message handler | 138-141, 185-204 | Copy: source check, userActed gate |
| openbot src/backend/agent-data/agent-database-host.ts | Sandboxed SQLite host | 4, 113-124 | Adapt: store hardening |
| paperclip server/src/routes/board-chat.ts | SSE chat relay over claude CLI | 65, 99, 215, 255, 273, 280 | Copy: SSE vocabulary, cap; avoid skip-permissions |
| paperclip ui/src/pages/BoardChat.tsx | SSE client | 548-600 | Copy: line parser; add Stop |
| paperclip server/src/services/budgets.ts | Budget policy evaluation | warn 80 percent, hard stop | Copy: budget scopes |
| paperclip packages/adapters/claude-local/src/server/execute.ts | Claude CLI adapter | 448, 897 `--max-turns` | Adapt: second guard |
| paperclip server/src/agent-run-cancellation.ts | Stop revokes write authority | whole file | Copy: stop semantics |
| paperclip ui/src/components/HtmlArtifactPreview.tsx | HTML artifact iframe | 5-12 | Copy: sandbox rule |
| paperclip ui/src/i18n/locales.ts | Locale auto-discovery | import.meta.glob | Copy: add-a-locale = one file |
Round and cost log for this pass: about 11 tool rounds in this session (limit 40 for the track); provider tokens and cost are not exposed to the worker process, so they are not reported (not estimated).

Note: OpenBot does enforce a step cap for agent-authored browser scripts (200 steps, `step_limit` result). Pattern to copy for our own tool-level caps (per tool call, separate from the round limit).
