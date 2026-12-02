# M3: Unified billing and metering

## Depends on

M0 (repo, ADRs), M1 (chat + GRDB store, ADR 0002), M2 (AgentKit loop emits usage), M7 price/cost estimator. Reads `packages/agent` (AgentKit: `Money.swift`, `PriceTable.swift`, `UsageEvent.swift`, `CostEstimator.swift`).

## Files touched

- `packages/agent/Sources/AgentKit/Resources/price-table.json` (read; edit only to add OpenAI rows in step 1)
- `apps/macos/KMPAIStudio/Store/Migrations/0003_usage_audit.swift` (new) [INFERENCE: path follows M1 layout; confirm with `ls apps/macos` before starting]
- `apps/macos/KMPAIStudio/Billing/UsageRecorder.swift`, `WorkspaceMeter.swift`, `AlertEngine.swift`, `CsvExporter.swift`, `AdminCaps.swift`, `AuditLog.swift` (new)
- `apps/macos/KMPAIStudioTests/Billing/*Tests.swift` (new)
- `docs/business-plans.md` (update if prices change)

## Estimated effort

5 to 7 working days for one developer. Step 9 (provider billing integration) adds 3 to 5 days and is not part of the MVP definition of done.

## Goal

Every model call produces one append-only `usage_events` row in int64 micro-USD with its `price_table_version`. Workspaces see aggregated spend, receive alerts at 75/90/100 % of the pool, can export CSV, and admins can set caps that stop the agent. All admin changes are written to a hash-chained `audit_events` table. No provider is billed by us in the MVP (BYOK shadow meter).

## Prerequisites

1. macOS 14+, Xcode 26, Swift 6 toolchain: `swift --version` prints 6.x; `xcodebuild -version` prints Xcode 26 or later.
2. Packages build: `cd packages/agent && swift test` passes.
3. M1 store exists with GRDB and a migrator; threads, turns, items tables present.
4. Decisions read: ADR 0007, ADR 0002, `docs/business-plans.md`.

## Steps

1. Price table check. `cd packages/agent && swift test --filter CostTests`. Open `Resources/price-table.json` and confirm `"version": "2026-12-02"` and rows haiku-5.5, sonnet-5.5, opus-5.5, fable-5.2. OpenAI rows are [UNVERIFIED]; to add them, open https://openai.com/business/pricing/#api, copy per-MTok prices for each model into new rows with the same fields, bump `version` to the access date, and add a test in `CostTests.swift` that asserts one OpenAI cost by hand.
2. Migration. Create `0003_usage_audit.swift` registering with the GRDB `DatabaseMigrator`:
   ```
   CREATE TABLE usage_events(id TEXT PRIMARY KEY, thread_id TEXT NOT NULL, turn_id TEXT NOT NULL,
     workspace_id TEXT NOT NULL, user_id TEXT NOT NULL, provider TEXT NOT NULL, model TEXT NOT NULL,
     input_uncached INTEGER NOT NULL, input_cached_read INTEGER NOT NULL, input_cache_write INTEGER NOT NULL,
     output INTEGER NOT NULL, cost_micro INTEGER NOT NULL, price_table_version TEXT NOT NULL,
     usage_kind TEXT NOT NULL, fallback INTEGER NOT NULL DEFAULT 0, price_known INTEGER NOT NULL DEFAULT 1,
     occurred_at_ms INTEGER NOT NULL);
   CREATE INDEX usage_ws_time ON usage_events(workspace_id, occurred_at_ms);
   CREATE TABLE audit_events(id TEXT PRIMARY KEY, workspace_id TEXT NOT NULL, actor TEXT NOT NULL,
     action TEXT NOT NULL, before_json TEXT, after_json TEXT, ip TEXT, occurred_at_ms INTEGER NOT NULL,
     prev_hash TEXT, hash TEXT NOT NULL);
   CREATE TABLE workspace_caps(workspace_id TEXT PRIMARY KEY, pool_micro INTEGER NOT NULL DEFAULT 0,
     hard_cap_micro INTEGER, user_daily_tokens INTEGER, model_allowlist_json TEXT, updated_at_ms INTEGER NOT NULL);
   ```
   Add triggers that `RAISE(ABORT)` on UPDATE and DELETE of `usage_events` and `audit_events` (append-only). Run the app once; verify with `sqlite3 ~/Library/Application\ Support/KMPAIStudio/studio.sqlite ".schema usage_events"` [INFERENCE: DB file name; use the name chosen in M1].
3. `UsageRecorder`. Subscribe to AgentKit `AgentEvent` usage events. Build a `UsageEvent` with `UsageEvent.resolveCost(reported:basis:derived:)`, where `derived = priceTable.cost(model:usage:cacheTTL:)`. If the model key is missing set `price_known = 0` and `cost_micro = 0`. Insert in the same transaction that persists the completed item. Do not record device streaming.
4. Fallback rows. When AgentKit retries on 429 or 5xx on another model or provider, record both calls; the second has `fallback = 1`.
5. `WorkspaceMeter`. Query: `SELECT model, usage_kind, SUM(cost_micro), SUM(input_uncached), SUM(input_cached_read), SUM(input_cache_write), SUM(output) FROM usage_events WHERE workspace_id=? AND occurred_at_ms BETWEEN ? AND ? GROUP BY model, usage_kind`. Expose per day, model, user, session. Month window uses UTC calendar month.
6. `AlertEngine`. After each insert compute `spent / pool_micro`. Fire once per threshold per month at 0.75, 0.90, 1.00 (store fired thresholds in `settings`). At 0.90 switch the workspace router to economy mode (M7). At 1.00 block Opus-class and Fable models until a cap raise. Also enforce `user_daily_tokens` as a hard stop before the next round (AgentKit `RoundPolicy` hook `beforeRound`). Hard cap `hard_cap_micro` stops the run with `StopReason` cost-limit.
7. `CsvExporter`. Export `usage_events` for a window: header `id,occurred_at_utc,workspace_id,user_id,provider,model,input_uncached,input_cached_read,input_cache_write,output,cost_usd,price_table_version,usage_kind,fallback`. `cost_usd` formatted from micro with 6 decimals. Menu item: File > Export Usage CSV.
8. Admin caps and audit. `AdminCaps` edits `workspace_caps`; each change calls `AuditLog.append(actor:action:before:after:ip:)`, which sets `hash = SHA256(prev_hash || canonical_json)` (CryptoKit). Actions logged: role change, key add/rotate, cap change, allowlist change, export. Add a `verifyChain(workspace:)` function and a Settings > Audit "Verify" button.
9. Billing provider integration [INFERENCE]. Not in MVP. Select a hosted billing service, then verify its metered-usage and seat-based docs before writing code (for example https://docs.stripe.com/billing/subscriptions/usage-based). Map: seats -> subscription quantity, managed overage -> usage records from `WorkspaceMeter`. Keep behind the `MANAGED_POOL` build flag until a partner agreement exists (ADR 0007).
10. Tests (XCTest, `apps/macos/KMPAIStudioTests/Billing/`):
    - `UsageRecorderTests`: Sonnet 5.5 with 0.6M uncached/0.6M write-5m, 1.4M read, 0.4M output records `cost_micro == 5_640_000`; Haiku `289_000`; Opus `11_280_000`; Fable `22_280_000`.
    - `AppendOnlyTests`: UPDATE and DELETE on both tables fail.
    - `AlertEngineTests`: crossing 75/90/100 % fires exactly once each.
    - `AuditChainTests`: altering one row makes `verifyChain` fail.
    - `CsvExporterTests`: golden file compare.
    Run: `xcodebuild test -scheme KMPAIStudio -destination 'platform=macOS'`.

## Expected result

- `xcodebuild test` passes all Billing tests.
- After one chat turn with a priced model, `sqlite3 <db> "select model,cost_micro,price_table_version from usage_events"` shows one row with a non-zero cost.
- The workspace panel shows spend and the three alert thresholds; the CSV opens in a spreadsheet with one row per model call.
- Setting `hard_cap_micro` below current spend stops the next agent round.

## Troubleshooting

- `cost_micro = 0` and `price_known = 0`: the model key is missing from `price-table.json`; add the row and bump `version`.
- Totals differ from the provider invoice: compare buckets; cached and uncached input must stay separate; check the TTL tier (1.25x vs 2x).
- Migration fails with "table exists": a previous dev DB; delete `~/Library/Application Support/KMPAIStudio/` in dev only.
- Alerts fire twice: thresholds are not persisted in `settings`; check step 6 storage.
- Month-end delta > 2 % vs provider: check `price_table_version` of the affected rows and the free-tier or promo credits [INFERENCE: threshold].

## Definition of Done

- [ ] Migration 0003 applied; append-only triggers verified.
- [ ] Usage rows for all providers in the price table; unknown model flagged.
- [ ] Alerts at 75/90/100 %, economy switch at 90 %, hard stop at 100 % or cap.
- [ ] CSV export and audit chain verification work.
- [ ] Billing tests green on macOS; `swift test` in `packages/agent` green.
- [ ] Step 9 recorded as a follow-up with the selected provider's doc URL; no managed pool code enabled.
