# ADR 0002: Chat store and persistence

## Status
Accepted (W8 synthesis, 2026-12-02).

## Context
- The app stores threads, turns, items (messages, tool calls, GenUI messages), usage events and audit events locally (ADR 0008: local-first). It needs fast search over history, crash safety during streaming, and simple migrations.
- What the surveyed tools do:
  - Codex: thread/turn/item model exposed by `app-server` JSON-RPC; sessions persisted as "rollouts" (`RolloutBudgetConfig`, `core/src/config/mod.rs:1432` @ codex 76d282a). On-disk format JSONL [UNVERIFIED; validate: run one `codex exec "hi"` and `ls -R ~/.codex/sessions | head`]. Claude Code transcripts are `.jsonl` files resumable by session id (track-chat-b REPORT section 1.2, docs/headless).
  - OpenBot: SQLite through Node's built-in `node:sqlite` `DatabaseSync` (`src/backend/agent-data/agent-database-host.ts:4,113` @ openbot d423a107, track-chat-a).
  - Paperclip: PostgreSQL (embedded Postgres supervisor `server/src/embedded-postgres-supervisor*`; schema in `packages/db/src/schema/*`, e.g. `budget_policies.ts`) for a multi-user server; track-chat-a lists "Postgres requirement for a desktop app" under what to avoid.
  - Coucou: no chat database documented by track-chat-b [UNVERIFIED; validate: `rg -n "sqlite|GRDB|SwiftData|CoreData" NotchBuddy/` in coucou f374e781].
- AgentKit emits `item/started`, `item/delta`, `item/completed`, `turn/completed{stopReason, usage}` (`packages/agent/Sources/AgentKit/AgentEvent.swift:27-44`).

## Decision
1. SQLite through GRDB.swift (MIT), WAL journal mode, one database file at `~/Library/Application Support/KMPAIStudio/store.sqlite`.
2. Data model follows Codex thread/turn/item. Items are written on `item/completed`; deltas stay in memory (a crash mid-stream loses only the unfinished item, which the UI marks as interrupted on next launch).
3. Tables: `threads`, `turns`, `items`, `usage_events`, `audit_events`, `settings`. Money columns are INTEGER micro-USD; `usage_events` carries `price_table_version`, `usage_kind`, `fallback` (ADR 0009, M3).
4. Full-text search with an FTS5 virtual table over item text (GRDB supports FTS5 patterns, README "FTS5Pattern").
5. Migrations with GRDB `DatabaseMigrator`, one named migration per schema change, never edited after release.
6. Raw provider transcripts are not stored by default; the store keeps rendered items. A per-workspace "keep raw JSONL for debugging" toggle writes Codex-style rollouts to a separate folder, off by default.

## Considered alternatives
- SwiftData / Core Data: native and integrated with SwiftUI; rejected because the store must be testable from Foundation-only packages on Linux, FTS5 is not exposed, and migrations are harder to review as SQL.
- JSONL files only (Codex rollouts / Claude Code transcripts): simple and append-only; rejected as the primary store because search, usage aggregation per workspace and audit queries need indexes.
- PostgreSQL (Paperclip): right for a multi-user server; wrong for a local desktop app. Team/Enterprise server sync sends metadata-only usage events (ADR 0008), so the server can use Postgres independently.
- Raw SQLite C API: no dependency, but more boilerplate and no migration helper.

## Consequences
- One third-party dependency (GRDB.swift) in the app target. AgentKit stays storage-agnostic: the app subscribes to events and writes rows.
- WAL allows the UI to read while the agent writes.
- FTS5 index grows with history; a "delete thread" removes rows and FTS entries in one transaction.
- Store schema becomes a public contract for M3 metering and M7 dashboards; changes require a migration and a test.

## Links to code and sources
- `packages/agent/Sources/AgentKit/AgentEvent.swift`, `UsageEvent.swift`, `Money.swift`
- GRDB.swift: https://github.com/groue/GRDB.swift (LICENSE: MIT, "Copyright (C) 2015-2025 Gwendal Roué"; README lists "Full-Text Search" and `FTS5Pattern`; accessed 2026-12-02)
- SQLite WAL: https://www.sqlite.org/wal.html; FTS5: https://www.sqlite.org/fts5.html
- agent-studio `track-chat-a/REPORT.md` sections 7.1-7.2; `track-chat-b/REPORT.md` section 2
- Spec: `specs/M1-chat.md` (store creation), `specs/M3-unified-billing.md` (usage tables)
