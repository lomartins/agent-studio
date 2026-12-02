# from-track-chat-a (W1: Paperclip + OpenBot)
Pinned: openbot d423a107 (v0.81.3, 2026-12-02, PolyForm-NC 1.0.0); paperclip debfa75a (2026-12-02, MIT).

## Key findings
- OpenBot has NO internal max_steps/max_iterations. The agent loop runs inside the provider (Codex App Server JSON-RPC, ACP, Claude CLI); OpenBot only does turn/start, turn/steer, turn/interrupt (src/backend/app-server-client.ts:98,898). Round limit for us must be our own counter in packages/agent.
- Paperclip limits rounds per run only by forwarding `--max-turns` to the Claude CLI (packages/adapters/claude-local/src/server/execute.ts:448,897); UI default 1000, 0 = unset. Cost is limited by budget policies (company/agent/project; monthly UTC or lifetime; warn 80%; hard stop pauses scope and cancels runs): server/src/services/budgets.ts, packages/db/src/schema/budget_policies.ts.
- OpenBot compaction: threshold 0.8 of context window (src/backend/agent/context-compaction.ts:39); cache-expiry compaction fires at 0.9 of cache TTL when >=200k tokens and TTL>=1h (agent/cache-expiry-compaction.ts:1-4).
- OpenBot GenUI = two layers: (1) typed UI blocks confirm/quick_replies/choice/form with validators (packages/contracts/src/ui-blocks.ts); (2) sandboxed HTML "visual reply" (packages/contracts/src/chat-visual.ts, iframe sandbox "allow-scripts allow-forms", 512 000 char cap, height 80-2000, CSP default-src 'none' in chat-preview.ts).
- Paperclip HTML artifact preview: iframe srcDoc, sandbox="allow-scripts" only, never allow-same-origin (ui/src/components/HtmlArtifactPreview.tsx:12).
- Paperclip runs are finite heartbeat runs, not long-lived processes; scheduler 30 s default, min 10 s (doc/architecture/durable-continuation-scheduler.md).
- Stop semantics (Paperclip): Stop revokes write authority before the executor settles (server/src/agent-run-cancellation.ts).
- i18n: OpenBot = typed catalogs per locale/area, English source, missing key falls back to English, pt-BR file is `pt` (packages/i18n/src/messages/, docs/i18n.md). Paperclip = i18next + one JSON per locale incl. pt-BR.json, fallbackLng en (ui/src/i18n/).

## Decisions (proposed to synthesis)
- Own the agent loop in packages/agent with a counter; do not rely on provider flags only. Forward provider max-turns as a second guard where available.
- Copy ideas, not code, from OpenBot (PolyForm Noncommercial forbids commercial reuse). Paperclip (MIT) code may be reused with attribution.
- GenUI: typed catalog (OpenBot ui-blocks style) as default path; HTML sandbox as escape hatch only.

## Terms
- Turn: one user-prompt-to-final-answer unit. Round: one model call plus its tool calls inside a turn (our unit for the limit).
- Lane (OpenBot): independent FIFO queue key per agent (main, task, messaging) in drain-scheduler.ts.
- Heartbeat run (Paperclip): one finite agent execution record, status queued/running/succeeded/failed/...

## Open questions for other tracks
- track-chat-b: does Codex/Claude Desktop expose a turns limit flag I should mirror? (I only verified Claude CLI --max-turns via Paperclip.)
- track-cost: confirm cache TTL numbers (OpenBot assumes a >=1h TTL tier) against provider docs.
- track-business: OpenBot license PolyForm-NC and Paperclip MIT; relevant to reuse risk table.
- track-design: OpenBot sends host theme to visuals via URL fragment `openbot-theme=` (chat-visual.ts:12).

## Hardening pass additions (after orchestrator depth note)
- OpenBot store = SQLite via node:sqlite DatabaseSync (src/backend/agent-data/agent-database-host.ts:4,113). Resolved.
- Paperclip board chat: BoardChat.tsx:550 POST /api/board/chat/stream -> board-chat.ts:255 spawn `claude -p ... --dangerously-skip-permissions`, SSE start/chunk/status/error/done; NO --max-turns; 120 s SIGTERM timer, 3 concurrent, kill on disconnect, no Stop button in UI.
- Visual iframe: OpenBot interactive visuals have NO CSP of their own (static ones do, chat-visual.ts:598); sandbox "allow-scripts allow-forms". Paperclip sandbox "allow-scripts" only. Recommend ours: allow-scripts only + CSP meta default-src 'none'.
- Bridge: OpenBot host drops messages with event.source != iframe window and gates open-link/open-file on userActed() (ChatVisual.tsx:185-204). Copy.
- OpenBot only step cap: BROWSER_SCRIPT_MAX_STEPS=200 (tool-level), none for agent loop. Supports per-tool caps separate from rounds.
- Architecture: OpenBot hub = packages/contracts; Paperclip hub = packages/db + packages/shared; adapters as separate packages (copy for ProviderAdapter).

## Contradictions
- none with chat-b or business at final reread (2026-12-02, after orchestrator note). chat-b says Codex has no turns flag; consistent with OpenBot delegating to Codex app-server.
