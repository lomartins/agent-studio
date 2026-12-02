# M7: Cost metering, routing and performance

**Depends on:** M2; ADR 0009

**Files touched:**
- `packages/agent/Sources/AgentKit/{Money,PriceTable,CostEstimator,UsageEvent}.swift`
- `packages/agent/Sources/AgentKit/Resources/price-table.json`
- `packages/agent/Tests/AgentKitTests/CostTests.swift`
- `app: usage_events table, cost dashboard view`

**Estimated effort:** 4 days

## Goal
Every model call writes a usage event with micro-USD cost from a versioned price table; the UI shows estimate before and cost after; routing defaults are economical.

## Prerequisites
M2 done. Read ADR 0009 and FINAL-REPORT section 8.

## Steps
1. Run `docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp -v "$PWD":/w -w /w/packages/agent swift:latest swift test 2>&1 | tail -40` and confirm `CostTests` pass, including `testSonnet55Example` (5 640 000 micro-USD = $5.64).
2. Open `Resources/price-table.json`; confirm `version` is `2026-12-02` and cache multipliers: read 0.05 (Sonnet/Opus 5.5), 0.025 (Fable 5.2), 0.1 (Haiku 5.5, default); write 1.25 (5 m) and 2 (1 h).
3. When a provider changes prices: add a new table file with a new `version`, never edit old rows in place; keep old versions loadable.
4. Create the SQLite `usage_events` table (ADR 0002) with columns: id, turn_id, model, input_tokens, cache_read_tokens, cache_write_tokens, output_tokens, cost_micro (INTEGER), price_table_version, usage_kind, fallback, price_known, created_at.
5. After every model call build a `UsageEvent` with `CostEstimator` and insert it. Use `UsageEvent.resolveCost` so provider-reported dollars are used only when basis is known.
6. Show the pre-run estimate (`CostEstimator.estimateRun`) beside the rounds field; store estimate and actual per turn to measure bias.
7. Implement routing from `config.routing`: chat to haiku-5.5, code to sonnet-5.5, escalate once to opus-5.5 on verifier failure (mark `fallback = true`). API model id strings are [UNVERIFIED]: fill `routing.apiModelIds` from the provider models endpoint.
8. Implement budget policy: warn at 80 percent of the pool, hard stop at 100 percent; per-turn `/budget X` maps to `max_budget`.
9. Build the eval harness (`packages/agent` executable target `agent-eval`, not yet created): N = 50 per tier over four KMP tasks; record wall-clock, tokens, pass@1, cost; print p50/p95. Command to run once built: `swift run agent-eval --tier haiku-5.5 --n 50 --suite kmp-4` [UNVERIFIED].
10. Dashboard: cost per day/model/usage kind, cache hit ratio = cacheRead / (cacheRead + uncached + cacheWrite), stop-reason histogram.
11. Re-run step 1; delete `.build`.

## Expected result
Ledger rows with micro-USD costs; dashboard totals equal the sum of rows; eval output exists for each tier before the router ships.

## Troubleshooting
- Cost mismatch vs provider invoice: check `price_table_version` of the rows and the cache TTL used.
- Unknown model: `price_known = false`, cost 0; add a price row.
- Do not store floats; use `Int64` micro-USD only.

## Definition of Done
- CostTests pass
- Every usage row has a price_table_version
- Eval harness output (p50/p95, pass@1) committed for all three tiers or the router ships disabled
- No OpenAI price row unless verified
