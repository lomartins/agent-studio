# ADR 0007: Business plans and BYOK

## Status

Accepted (W8 synthesis, 2026-12-02). Reopen when a provider partner agreement exists.

## Context

Claude Team, ChatGPT Business and Copilot Business price a standard seat at $19 to $25 per month, and premium seats at $100 to $125 (track-business section 1, pages accessed 2026-12-02). Anthropic commercial terms D.4 bar reselling "except as expressly approved by Anthropic" (https://www.anthropic.com/legal/commercial-terms). OpenAI business terms 3.1 bar sharing or reselling account access (https://openai.com/policies/business-terms/). Coucou ships BYOK with keys in Keychain (`ClaudeService.swift:6`) and Claude Desktop injects `ANTHROPIC_API_KEY`/`ANTHROPIC_BASE_URL` for 3p mode (track-chat-b 1.6). Paperclip shows the budget model: warn at 80 %, hard stop (`server/src/services/budgets.ts:99-103`). Cache pricing changed on 5.5 models: read 0.05x, write 1.25x/2x (decisions C1, C2).

## Decision

1. BYOK is the default on all plans. Keys are stored in macOS Keychain.
2. Plans: Starter $19/seat (1-5 seats), Team $39/seat (2-50), Enterprise from $79/seat (20-seat minimum, annual). Details in `docs/business-plans.md`.
3. A managed key pool is allowed only on Team and Enterprise, and only after a written partner agreement. Behind a build flag until then.
4. Money is int64 micro-USD. Each usage event stores `price_table_version`, cached read, cache write and uncached input separately, `usage_kind` and `fallback`.
5. Build the shadow meter before billing. Provider `costUsd` is trusted only when `costBasis` is known and not "managed".
6. Quotas: per-user daily tokens (hard stop); per-workspace pool warn 80 %, hard stop 100 %; plan alerts 75/90/100 %.
7. Fable only on explicit request. Copilot is not a backend. Device streaming is outside the AI cost meter.

## Considered alternatives

- Managed key by default: rejected, resale clauses (D.4, 3.1).
- Integer cents (Paperclip `exactCents`): rejected, sub-cent token costs lose precision (C8).
- Per-token markup only, no seats: rejected, no predictable revenue for BYOK [INFERENCE].
- Use consumer subscriptions of users as backend: rejected, [UNVERIFIED] legality.
- Float USD: rejected, rounding drift.

## Consequences

- Revenue in the BYOK case is seats only; cost visibility needs our own meter and month-end reconciliation.
- Price table updates are a release artifact; reports stay reproducible by `price_table_version`.
- Open items: counsel on headless CLI-subscription use; billing provider selection; OpenAI prices not in table.

## Links to code and sources

- `packages/agent/Sources/AgentKit/{Money,UsageEvent,PriceTable}.swift`, `Resources/price-table.json`
- `track-business/REPORT.md` sections 4-7; `track-cost/REPORT.md` sections 5, 11
- Paperclip `server/src/services/budgets.ts:99-103` @ `debfa75a` (MIT)
- OpenBot `usage-collection.ts:82` (idea only, PolyForm-NC)
- Coucou `NotchBuddy/Sources/App/ClaudeService.swift:6` @ `f374e781`
- `docs/business-plans.md`, `specs/M3-unified-billing.md`
