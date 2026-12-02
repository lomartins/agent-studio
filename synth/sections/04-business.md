## 4. Unified business model plus plan table

Data date: 2026-12-02 (all vendor pages accessed that day, per track-business section 9a). Confidence: Anthropic and GitHub price rows = high (live-verified); OpenAI API rows = low (not mapped); legal readings = medium (quoted clauses, no counsel review). Decision source: `synth/decisions.md` B7, B10, B11, C1-C3, C7, C8.

### 4.1 Provider plan map

| Vendor | Plan | Price (list, USD) | Seats / minimum | Usage limits | SSO | Audit | Retention / training | Compliance | Source (accessed 2026-12-02) |
|---|---|---|---|---|---|---|---|---|---|
| Anthropic | Pro | $17 annual / $20 monthly | individual | dynamic 5-hour and weekly caps | no | no | consumer terms [UNVERIFIED] | none stated | claude.com/pricing (S1) |
| Anthropic | Max | $100 | individual | 5x Pro; $100/mo API credits | no | no | [UNVERIFIED] | none | S1 |
| Anthropic | Ultra | $200 | individual | no 5-hour limit, 10x Pro weekly | no | no | [UNVERIFIED] | none | S1 |
| Anthropic | Team standard | $20 annual / $25 monthly | 2 to 150 | more than Pro; up to $500/mo pooled API credits | listed on plan page [C7; SUPERSEDED: "no SSO on Team" from the S1 matrix, which describes Individual columns] | [UNVERIFIED] | no training by default | none stated | claude.com/pricing/team (V1) |
| Anthropic | Team premium | $100 annual / $125 monthly | per seat, mixable | 5x standard | as Team | [UNVERIFIED] | as Team | none | V1 |
| Anthropic | Enterprise | $20/seat/mo + usage at API rates, billed annually | 20-seat minimum | spend limits per user and org | SSO + SCIM | audit logs + Compliance API | retention controls | Compliance API | claude.com/pricing/enterprise (V2) |
| Anthropic | API | Sonnet 5.5 $2 in / $10 out; Opus 5.5 $4 / $20; Haiku 5.5 $0.10 / $0.50; Fable 5.2 $8 / $40 per MTok | metered | rate limits per tier | n/a | n/a | zero-retention by contract [UNVERIFIED] | n/a | platform.claude.com/docs/en/about-claude/pricing (S4/V3) |
| OpenAI | Plus | $20/mo | individual | expanded messages, Codex | no | no | consumer terms | none | S8 |
| OpenAI | Pro | from $100/mo | individual, 3 tiers | up to $500/mo API credits | no | no | [UNVERIFIED] | none | S8 |
| OpenAI | Business standard | $20 annual / $25 monthly | 2 to 200 | up to $500/mo API credits per workspace | SAML SSO, MFA | [UNVERIFIED] | no training by default | none stated | chatgpt.com/business/pricing (V4) |
| OpenAI | Business premium | $100 annual / $125 monthly | per seat | higher usage | as Business | [UNVERIFIED] | as Business | none | V4 |
| OpenAI | Enterprise | quote | per seat | custom | SCIM, EKM, RBAC | user analytics | custom retention | domain verification | S9 |
| OpenAI | API | per token; row-to-model mapping [UNVERIFIED] | metered | tiered | n/a | n/a | [UNVERIFIED] | n/a | openai.com/business/pricing/#api (V6) |
| GitHub | Copilot Pro | $10/mo | individual | 1,000 credits | no | no | per GitHub terms | none | docs.github.com/en/copilot/get-started/plans (V5) |
| GitHub | Copilot Pro+ | $39/mo | individual | 3,900 credits | no | audit logs [UNVERIFIED: S14 lists, S13 does not] | as above | none | V5 |
| GitHub | Copilot Max | $100/mo | individual | 10,000 credits | no | no | as above | none | V5 |
| GitHub | Copilot Business | $19 per granted seat/mo | per seat | 1,900 credits/user/mo | via GitHub org | yes (S13) | policy controls | none stated | V5 |
| GitHub | Copilot Enterprise | $39 per granted seat/mo | per seat | 3,900 credits/user/mo | via GitHub enterprise | yes | enterprise controls | none stated | V5 |

Notes: headline "unlimited" or usage-based allowances are dynamic; no quota design uses them (track-business section 2 note). Extra Copilot credits cost $0.01 each (V5). Anthropic prior-generation rows (Sonnet 5, Opus 5 at $5/$25) are [SUPERSEDED] for new work (C3).

### 4.2 Per seat vs per token vs credits; resale; BYOK vs managed

- Per seat: predictable, cross-subsidises heavy users. Claude Team, ChatGPT Business and Copilot Business sit at $19-$25 for a standard seat; premium seats $100-$125 (track-business section 1).
- Per token: exact; our meter must mirror it. Credits: pooled and expiring each cycle (OpenAI API credits, S9 footnote) which makes overage explainable.
- Resale margin: provider list price plus a fee is the usual shape; any figure is [INFERENCE] until a partner contract states it.
- BYOK: the provider bills the user; we bill a platform fee; lowest legal exposure; we still need admin-visible usage, so a shadow meter reads usage from our own ledger (track-cost 11).
- Managed key: we hold the key and bill tokens; highest exposure (Anthropic commercial terms D.4, OpenAI business terms 3.1, section 4.7). Gate: written partner agreement.
- Build order (B11): shadow meter first; it is a strict subset of a billing meter.

### 4.3 Our plans (decisions B7, exact)

| | Starter | Team | Enterprise |
|---|---|---|---|
| Price | $19/seat/month | $39/seat/month annual; $45 monthly | from $79/seat/month, annual |
| Seats | 1 to 5 | 2 to 50 | 20-seat minimum |
| Keys | BYOK only | BYOK at launch; managed pool only after the partner gate ($12/seat/month pooled credit at provider list price when open) | BYOK mandatory; negotiated pool not offered before the gate |
| Overage | none; provider bills the user; platform shows estimates | managed only: list + 15 %; alerts at 75/90/100 % of pool; hard stop at admin cap | contractual; limits per user, workspace, org |
| Admin | none | per-user limit, model allowlist, economy-mode toggle | SAML SSO, SCIM, RBAC, retention 0-365 days, SIEM export |
| Audit | 30 days usage events | 90 days, CSV export | 365 days audit |
| SSO | no | Google or Microsoft OIDC | SAML |
| Support | community, email | email | contract |

Seat = one named human with login; service accounts are not seats; viewers without model calls are free [INFERENCE]. SOC 2 is not claimed [UNVERIFIED]. Data residency follows the customer's provider region keys [UNVERIFIED per provider].

### 4.4 Routing, fallback, overage

1. Classify with a cheap model; rule-set fallback if the classifier fails.
2. Default tier: Haiku 5.5 for short edits and lookup, Sonnet 5.5 for most coding.
3. Escalate to Opus 5.5 when classifier confidence < 0.7 or the task touches more than 3 files [INFERENCE; tune with track-cost benchmarks].
4. Fable runs only on explicit user request (B9).
5. Fallback: on 429 or 5xx retry the same model once with backoff, then the next provider in workspace order. Both attempts are logged; the second row has `fallback = 1`.
6. Overage: at 90 % of the pool switch the workspace to economy mode and show a banner; at 100 % pause premium tiers and ask the admin to raise the cap.
7. Economy mode (B10): pins the router to the cheap tier, shows `usedPercent`, `resetsAt` and live cost per message, disables Opus-class unless overridden.

### 4.5 Corrected worked example

Workload per seat per month: 2.0M input tokens, 70 % cache hit, 0.4M output. Split: 1.4M cache read, 0.6M uncached input. Assumption [INFERENCE]: the 0.6M uncached input is written to cache once at the 5-minute tier (1.25x input price, C2). Multipliers: cache read 0.05x for Sonnet 5.5 and Opus 5.5 (C1); Haiku 5.5 read $0.01 on $0.10 = 0.1x per the price table; Fable 5.2 read 0.025x = $0.20 on $8 (C1). Prices from `packages/agent/Sources/AgentKit/Resources/price-table.json` version `2026-12-02` (reference only).

| Model | Uncached + write (0.6M x in x 1.25) | Cache read (1.4M) | Output (0.4M) | Total |
|---|---|---|---|---|
| Haiku 5.5 | 0.6 x $0.10 x 1.25 = $0.075 | 1.4 x $0.01 = $0.014 | 0.4 x $0.50 = $0.20 | **$0.289** |
| Sonnet 5.5 | 0.6 x $2 x 1.25 = $1.50 | 1.4 x $0.10 = $0.14 | 0.4 x $10 = $4.00 | **$5.64** |
| Opus 5.5 | 0.6 x $4 x 1.25 = $3.00 | 1.4 x $0.20 = $0.28 | 0.4 x $20 = $8.00 | **$11.28** |
| Fable 5.2 | 0.6 x $8 x 1.25 = $6.00 | 1.4 x $0.20 = $0.28 | 0.4 x $40 = $16.00 | **$22.28** |

Superseded figures (quoted): "Sonnet 5.5 ... total $5.34", "Opus 5.5 ... $10.68", "Haiku 5.5: $0.27", "Fable 5.2 ... $21.08" (track-business section 5) [SUPERSEDED: they omit the cache-write premium, C2]. "Earlier cost example (Sonnet 5, $5.48)" is [SUPERSEDED] by 5.5 prices. The first 5.5 table used 0.1x for cache read [SUPERSEDED] by 0.05x (C1).

Margin check: at Team $39/seat, Sonnet 5.5 provider cost $5.64 is 14 % of seat price; Opus 5.5 $11.28 is 29 %; Fable $22.28 is 57 % [INFERENCE: arithmetic on the list prices above]. These are BYOK costs the customer pays the provider, not our cost; they matter once a managed pool exists ($12/seat pooled credit covers ~2.1 Sonnet-equivalent workloads, 1.06 Opus).

### 4.6 Billing, per-workspace metering, reports, audit

Money is int64 micro-USD with a versioned price table (C8; `MicroUSD` in `packages/agent/Sources/AgentKit/Money.swift`). `usage_events` (ADR 0002, 0007; Swift type `UsageEvent` in `UsageEvent.swift`):

```
usage_events(id TEXT PK, thread_id, turn_id, workspace_id, user_id, provider, model,
  input_uncached INTEGER, input_cached_read INTEGER, input_cache_write INTEGER, output INTEGER,
  cost_micro INTEGER NOT NULL, price_table_version TEXT NOT NULL,
  usage_kind TEXT NOT NULL,         -- main | classifier | compaction | ...
  fallback INTEGER NOT NULL DEFAULT 0, price_known INTEGER NOT NULL DEFAULT 1,
  occurred_at_ms INTEGER NOT NULL)
audit_events(id TEXT PK, workspace_id, actor, action, before_json, after_json, ip, occurred_at_ms,
  prev_hash TEXT, hash TEXT)       -- hash chain per workspace [INFERENCE: design choice]
```
`workspace_id`, `user_id`, `provider` and the three input buckets are added to the SQLite table; `UsageEvent` today carries `thread_id`, `turn_id`, `usage` and `usage_kind`, and workspace/user are resolved by joining `threads` [INFERENCE; validate by reading `Usage.swift` and ADR 0002 schema]. Cached and uncached input are stored separately and never collapsed (B11). Provider-reported `costUsd` is trusted only when `costBasis` is known and not "managed" (`UsageEvent.resolveCost`; OpenBot `usage-collection.ts:82`). Device streaming never writes a usage event (B5).

- Billing cycle: monthly. Invoice = seats x price + pool overage + managed usage at list + margin (only when the gate is open). The UI shows a running estimate before each run (`CostEstimator`).
- Reconcile against provider totals at month end (B11); a delta above 2 % opens an incident [INFERENCE: threshold to tune].
- Reports: per workspace per day, per model, per user; cost per message, session and tool call.
- Admin controls: caps for org/workspace/user, model allowlist, economy default, key-rotation reminder at 90 days, audit trail of role, key, cap, allowlist and export changes.
- Quotas (B12): per-user daily tokens with hard stop; per-workspace pool warn 80 %, hard stop 100 % (Paperclip `budgets.ts:99-103`); plan alerts at 75/90/100 % for the managed pool.
- Billing provider (invoices, seats, taxes): [INFERENCE] a hosted subscription-billing service is required; none selected. Validation: compare Stripe Billing's metered-usage docs (https://docs.stripe.com/billing/subscriptions/usage-based) against seat + pool lines before M3 step 9.

### 4.7 Risks

- Anthropic commercial terms D.4: "no reselling the Services 'except as expressly approved by Anthropic'" (S6, https://www.anthropic.com/legal/commercial-terms). Action: no managed Claude pool before written approval.
- OpenAI business terms 3.1: no sharing or reselling access to the Account (S11, https://openai.com/policies/business-terms/). Same action.
- Copilot is not a backend: product terms page has no resale/BYOK clause in the extract, the docs.github.com terms URL returned 404 (V7); VS Code's own Copilot-routed Claude transport is Copilot-internal (`claudeProxyService.ts:62-72`, track-ide). Excluded from BYOK at launch (B7).
- Headless use of a user's own `claude`/`codex` CLI subscription (Coucou `CLIRelay.swift:130-178`) is an open legal item; consumer-plan use through third-party apps is [UNVERIFIED]; do not design around it. Validation: read current Anthropic consumer terms and OpenAI terms for "automated" access, counsel sign-off.
- Privacy: Claude Fable 5/5.1/5.2 via Copilot has default Anthropic retention for safety classifiers unless opted out (Copilot terms page, V7). Fable stays explicit-request only (B9).
- Data residency and SOC 2: [UNVERIFIED]; not claimed in sales material.
- Price drift: price table is versioned; re-check monthly (`curl -s https://platform.claude.com/docs/en/about-claude/pricing`).

### Conflicts resolved in this section

- C1: cache read 0.05x on 5.5 Sonnet/Opus. Loser quoted: "0.1x for 5.5 rows" [SUPERSEDED].
- C2: cache write 1.25x / 2x. Loser: worked example that ignored cache write [SUPERSEDED] (figures quoted in 4.5).
- C3: Opus 5.5 $4/$20. Loser: "Gen-5 Opus $5 / $25" [SUPERSEDED].
- C7: Team SSO listed. Loser: "no SSO on Team" [SUPERSEDED].
- C8: micro-USD storage. Loser: "integer cents as storage unit" (Paperclip) [SUPERSEDED].

### Sources used in this section

- `/home/lomartins/research/agent-studio/track-business/REPORT.md` sections 1-9a, `sources.md` S1-S18
- `/home/lomartins/research/agent-studio/track-cost/REPORT.md` sections 5.1, 5.2, 11
- `/home/lomartins/research/agent-studio/track-chat-b/REPORT.md` (Coucou `CLIRelay.swift:130-178`, BYOK facts)
- `/home/lomartins/research/agent-studio/track-ide/REPORT.md` (`claudeProxyService.ts:62-72`)
- `kmp-ai-studio/packages/agent/Sources/AgentKit/{Money,UsageEvent,PriceTable,CostEstimator}.swift`, `Resources/price-table.json`
- URLs accessed 2026-12-02: claude.com/pricing, claude.com/pricing/team, claude.com/pricing/enterprise, platform.claude.com/docs/en/about-claude/pricing, chatgpt.com/business/pricing, docs.github.com/en/copilot/get-started/plans, anthropic.com/legal/commercial-terms, openai.com/policies/business-terms

<!-- section complete -->
