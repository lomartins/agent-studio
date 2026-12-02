# ADR 0009: Cost and performance optimization

## Status
Accepted (W8 synthesis, 2026-12-02).

## Context
- Cost is driven by five token buckets, not two: uncached input, cache read, cache write, output (track-cost section 5.1). Cache-read multiplier: 0.05x for Sonnet/Opus 5.5, 0.025x Fable/Mythos 5.2/5.1, 0.1x default (conflict C1). Cache write is charged at 1.25x (5-minute TTL) and 2x (1-hour TTL) (C2). Opus 5.5 is $4 / $20 per MTok (C3).
- No reversed product implements smart model routing or publishes latency p50/p95 (track-cost section 1). Routing and latency targets are therefore design choices, marked [INFERENCE].
- Paperclip budget policy: warn at 80 percent, hard stop at 100 percent (`server/src/services/budgets.ts`). OpenBot compaction threshold 0.8 (`context-compaction.ts:39`).

## Decision
1. Money is `int64` micro-USD (C8). Prices live in a versioned table (`Resources/price-table.json`, version `2026-12-02`); every `usage_events` row stores `price_table_version`, `usage_kind` and a `fallback` flag.
2. Cost is derived from tokens with one integer division at the end. A provider-reported dollar value is trusted only when its basis is `known` (OpenBot `usage-collection.ts:82` rule); otherwise the derived value is stored.
3. Defaults: chat/explain/log triage on Haiku 5.5 [display key; API id UNVERIFIED], code generation on Sonnet 5.5, escalation to Opus 5.5 on low confidence or user request, Fable 5.2 only when the user selects it. Prompt cache on, 5-minute TTL.
4. Context: compact at 0.8 of the window; stop after 2 ineffective compactions; 120 s compaction timeout (OpenBot constants). History sent per call is capped by sliding window plus summary.
5. Budgets: per-turn `maxBudgetUsd` (stop reason `max_budget`), per-workspace pool with warn 80 percent / hard stop 100 percent, economy mode auto-enabled at 90 percent.
6. Telemetry is off by default (`telemetry.enabled = false`); local usage ledger always on.
7. Pre-run estimate = input x rate x (1 + write surcharge) + expected output x rate, where expected output = 2x prompt for code and 0.5x for chat (track-cost section 7). Estimate and realized cost are both logged to measure bias.

## Considered alternatives
- Store float dollars: rejected (rounding drift across thousands of rows).
- Paperclip integer cents as the unit: rejected (C8); a Haiku-class call costs a fraction of a cent.
- Router model that classifies each prompt: rejected for MVP (extra call, extra cost); rule-based by task kind first.
- OpenAI price rows: not included until track-business verifies them.

## Consequences
- Price table must be refreshed when providers change prices; old rows stay reproducible through the version stamp.
- Routing thresholds are unmeasured; M7 includes an eval harness step.
- Unknown model key yields cost 0 with `price_known = false`, surfaced in the UI as "cost unknown" rather than hidden.

## Links to code and sources
- `packages/agent/Sources/AgentKit/{Money,PriceTable,CostEstimator,UsageEvent,Usage}.swift`, `Resources/price-table.json`
- `packages/agent/Tests/AgentKitTests/CostTests.swift` (Sonnet 5.5 example, $5.64)
- track-cost REPORT sections 3, 5, 7, 14; track-business REPORT S18; specs `M7-cost-and-performance.md`
