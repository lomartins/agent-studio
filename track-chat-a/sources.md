# sources (track-chat-a)
All paths are relative to the cloned trees (shallow clones, 2026-12-02) at ~/.hermes/cache/scratch/src/.

## OpenBot @ d423a107d95c1c067b6501ab90f0e2b9d18bb513 (https://github.com/nightly-labs/openbot)
- README.md, LICENSE (PolyForm Noncommercial 1.0.0), package.json (v0.81.3), AGENTS.md
- docs/architecture/agents.md, providers.md, session-truth.md; docs/i18n.md
- src/backend/app-server-client.ts (turn/start, turn/steer, turn/interrupt)
- src/backend/acp-client.ts, acp-connection.ts, acp-session-steering.ts
- src/backend/agent-service.ts (userSendKey, receiptForKey)
- src/backend/agent/drain-scheduler.ts, context-compaction.ts, cache-expiry-compaction.ts, finish-check.ts, openbot-tool-router.ts, chat-visual-preview.ts
- src/backend/migrations/0008-baseline.ts
- packages/contracts/src/ui-blocks.ts, chat-visual.ts, chat-preview.ts
- packages/i18n/src/*, packages/i18n/untranslated.json

## Paperclip @ debfa75a7a851efa92a3757572c1669008e73776 (https://github.com/paperclipai/paperclip)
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

## Added in hardening pass (2026-12-02)
- OpenBot: src/backend/agent-data/agent-database-host.ts, openbot-database.ts, src/main/content-security-policy.ts, src/main/start.ts, packages/ui/src/features/conversation/ChatVisual.tsx, CodePreview.tsx, src/backend/browser-tools.ts, browser-script.ts, package.json, .github/workflows/
- Paperclip: server/src/routes/board-chat.ts, ui/src/pages/BoardChat.tsx, ui/src/components/ChatComposer.tsx, pnpm-workspace.yaml, package.json scripts, .github/workflows/

## Not read (flagged)
- OpenBot docs/architecture/events.md; Paperclip agent-chat-messages.ts beyond route signature; OpenBot visual bootstrap script body (BOOTSTRAP constant). No app was launched.
