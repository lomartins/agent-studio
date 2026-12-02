# Business plans

Status: product document, derived from FINAL-REPORT section 4. Price data accessed 2026-12-02. Decision source: `synth/decisions.md` B7, B10, B11, C1-C3, C7, C8. See ADR 0007 for the decision record and `specs/M3-unified-billing.md` for the build steps.

## 1. Principles

1. BYOK is the default for every plan. The provider bills the customer; we bill a platform fee.
2. A managed key pool exists only on Team and Enterprise, and only after a written partner agreement with each provider (Anthropic commercial terms D.4; OpenAI business terms 3.1 forbid resale). Until then the pool code path is compiled out of the release build flag `MANAGED_POOL`.
3. Money is int64 micro-USD with a versioned price table (`packages/agent/Sources/AgentKit/Resources/price-table.json`, version `2026-12-02`).
4. The shadow meter ships before any billing feature. Device streaming is not AI cost and writes no usage event.
5. Fable models run only on explicit user request.

## 2. Plans

| | Starter | Team | Enterprise |
|---|---|---|---|
| Price | $19/seat/month | $39/seat/month annual, $45 monthly | from $79/seat/month, annual |
| Seats | 1 to 5 | 2 to 50 | 20 minimum |
| Keys | BYOK | BYOK; managed pool after gate ($12/seat/month pooled credit at list) | BYOK mandatory |
| Overage | provider bills the user; platform shows estimate | managed only: list + 15 %; alerts 75/90/100 %; hard stop at admin cap | contractual |
| Admin | none | per-user limit, model allowlist, economy toggle | SAML SSO, SCIM, RBAC, retention 0-365 days, SIEM export |
| Audit | 30 days usage events | 90 days, CSV | 365 days |
| SSO | none | Google or Microsoft OIDC | SAML |

Seat = one named human with login. Service accounts are not seats. SOC 2 is not claimed. [UNVERIFIED] data residency per provider region.

## 3. Provider reference prices (list, per MTok, 2026-12-02)

| Model | Input | Output | Cache read | Cache write 5 min | Cache write 1 h |
|---|---|---|---|---|---|
| Haiku 5.5 | $0.10 | $0.50 | $0.01 | 1.25x | 2x |
| Sonnet 5.5 | $2 | $10 | $0.10 (0.05x) | 1.25x | 2x |
| Opus 5.5 | $4 | $20 | $0.20 (0.05x) | 1.25x | 2x |
| Fable 5.2 | $8 | $40 | $0.20 (0.025x) | 1.25x | 2x |

Source: https://platform.claude.com/docs/en/about-claude/pricing, accessed 2026-12-02. OpenAI rows are not in the price table until verified ([UNVERIFIED], see M3 step 1).

## 4. Worked example (per seat per month)

2.0M input tokens, 70 % cache hit (1.4M read, 0.6M uncached written once at 5 min), 0.4M output. [INFERENCE] arithmetic:

| Model | Uncached + write | Read | Output | Total |
|---|---|---|---|---|
| Haiku 5.5 | $0.075 | $0.014 | $0.20 | $0.289 |
| Sonnet 5.5 | $1.50 | $0.14 | $4.00 | $5.64 |
| Opus 5.5 | $3.00 | $0.28 | $8.00 | $11.28 |
| Fable 5.2 | $6.00 | $0.28 | $16.00 | $22.28 |

## 5. Routing and overage

Classifier (cheap model) picks the tier; default Haiku 5.5 for short edits, Sonnet 5.5 for coding; Opus 5.5 when confidence < 0.7 or more than 3 files [INFERENCE, tune]. On 429/5xx: retry once, then the next provider; both calls are logged, second with `fallback = 1`. At 90 % of the pool: economy mode with banner. At 100 %: premium tiers paused until the admin raises the cap.

## 6. Metering and audit

Tables `usage_events` and `audit_events` (ADR 0002 store). One usage row per model call: cached read, cache write and uncached input are separate columns; `cost_micro`, `price_table_version`, `usage_kind`, `fallback`, `price_known`. Provider `costUsd` is trusted only when `costBasis` is known and not "managed". Month-end reconciliation against provider totals. Admin actions (role, key, cap, allowlist, export) go to `audit_events` with actor, before, after, IP, hash chain.

## 7. Open legal items

- Managed resale: Anthropic D.4, OpenAI 3.1. Needs written approval.
- Headless use of a user's own `claude` or `codex` subscription (Coucou `CLIRelay.swift:130-178` pattern): open; excluded from MVP.
- Copilot as backend: not supported (terms not confirmed).
- Billing provider: not selected [INFERENCE].
