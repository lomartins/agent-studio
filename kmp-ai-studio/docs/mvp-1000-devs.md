# MVP plan for 1000 developers

Goal: 1000 KMP developers use the app weekly on macOS with BYOK keys, with measured stability and cost. Plans and prices: `docs/business-plans.md` (ADR 0007). All money in USD. Numbers marked [INFERENCE] are planning estimates with the arithmetic shown; replace them with measurements as each phase runs.

## 1. Scope of the MVP

In: M0-M9 (`docs/milestones.md`). Chat with BYOK Anthropic + OpenAI, round limit and Stop, cost meter, Android emulator (poll + input + logcat), iOS Simulator (screenshot poll + idb input + log), GenUI native catalog, pt-BR/en/es UI, Starter plan billing.

Out: managed key pool (gated on partner agreements), embedded editor or kotlin-lsp (ADR 0012), Windows/Linux, physical iOS devices, live H.264/WebRTC streaming (stretch).

## 2. Phases and gates

| Phase | Users | Length | Entry gate | Exit gate |
|---|---|---|---|---|
| 0. Internal alpha | ~20 (team + friends, KMP devs) | 2 weeks | M0, M1, M2, M4 done; `scripts/test-all.sh` green | crash-free sessions >= 98%; zero data-loss bugs open; Stop works within 1 s in 100% of manual checks |
| 1. Closed beta | ~200 (invite list, mixed pt-BR/en/es) | 4 weeks | M5, M6, M8, M9 done; notarized build; Sparkle updates work; opt-in telemetry screen | crash-free sessions >= 99%; p95 app overhead on first token < 50 ms; median cost per active dev visible in their own ledger; NPS-style survey done; top 10 issues fixed |
| 2. GA to 1000 | 1000 | ongoing | M3 (Starter billing) + M7 dashboards done; support runbook; privacy page | weekly active >= 60% of seats; crash-free >= 99.5%; refund rate < 3% [targets] |

"Crash-free sessions" is measured from opt-in crash reports divided by opt-in session counters (ADR 0008). With opt-in data, report the opt-in rate next to every metric.

## 3. Server components (small on purpose)

| Component | Purpose | Notes |
|---|---|---|
| Website + checkout | sell Starter seats | merchant-of-record or Stripe; choose in M3 |
| License/seat service | validates a seat token at launch, offline grace 14 days | holds no prompts, no keys |
| Update feed | Sparkle appcast + DMG on static hosting/CDN | EdDSA-signed |
| Opt-in telemetry endpoint | counters only (ADR 0008) | can be skipped in alpha |
| Crash reports | opt-in, symbolicated stacks | vendor choice pending its retention terms |
| Team workspace service (Team plan, after GA) | seats, metadata-only usage events, audit export | Postgres is fine server-side |

Model traffic never passes through our servers under BYOK: the app calls providers directly.

## 4. Cost model at 1000 developers

### 4.1 BYOK (MVP default)

Our variable cost is infrastructure only; tokens are on the user's provider bill.

Update egress [INFERENCE]: DMG size target 40 MB (unmeasured until M7) x 1000 users x 2 releases/month = 80 GB/month. Cost = 80 GB x the CDN's per-GB price (get a quote; static hosts often include this volume). License checks: 1000 users x ~30 launches/month = 30,000 small requests/month, negligible on any serverless tier. Fixed: Apple Developer Program membership for Developer ID signing (fee listed at https://developer.apple.com/programs/ [re-check price before budgeting]).

Revenue at 1000 Starter seats: 1000 x $19 = $19,000/month (list, before payment fees and taxes).

### 4.2 What a developer spends on tokens (shown in their ledger)

Worked example per seat-month (section 4.5 of the synthesis report, C2-corrected; prices from `packages/agent/Sources/AgentKit/Resources/price-table.json`, version 2026-12-02). Assumed usage: 2.0M input tokens with a 70% cache hit rate and 0.4M output tokens. The 0.6M uncached input tokens are written to the cache once at the 5-minute tier, which costs 1.25x the input price.

| Model | Uncached input + cache write | Cache read | Output | Total |
|---|---|---|---|---|
| Haiku 5.5 | 0.6M x $0.10 x 1.25 = $0.075 | 1.4M x $0.01 = $0.014 | 0.4M x $0.50 = $0.20 | $0.289 |
| Sonnet 5.5 | 0.6M x $2 x 1.25 = $1.50 | 1.4M x $0.10 = $0.14 | 0.4M x $10 = $4.00 | $5.64 |
| Opus 5.5 | 0.6M x $4 x 1.25 = $3.00 | 1.4M x $0.20 = $0.28 | 0.4M x $20 = $8.00 | $11.28 |

`CostTests.testSonnet55Example` asserts the Sonnet 5.5 figure. The usage volume above is an assumption, not a measurement. The closed beta replaces it with the median and p90 from the ledgers of users who opted in.

### 4.3 Managed-pool exposure (Team, only after partner agreements)

Team includes a $12/seat/month pooled credit at list price. Overage is billed at list + 15%, with admin caps (`docs/business-plans.md`).
- At the Sonnet example ($5.64/seat), 1000 Team seats consume $5,640 of the $12,000 pooled credit. That is inside the pool.
- A heavy user at 10x volume on Sonnet costs $56.40. The first $12 comes from the pool, and the remaining $44.40 is billed as overage at $51.06 (x1.15). Our exposure is the credit we pay out before we collect the overage; the admin hard cap bounds it.
- Risk: provider price changes. Mitigation: every usage row stores `price_table_version`; the pool is re-priced by table version, and customers get 30 days notice [policy to confirm with counsel].

## 5. Support load [INFERENCE]

Assume 5% of active users open a ticket per month: 50 tickets/month at 1000 users. Expected top categories from the track evidence: emulator/Simulator setup (Xcode, `adb`, ANDROID_HOME), TCC Screen Recording prompt, API key errors (401/429), Gradle sync failures. Mitigations: preflight checks in the KMP wizard (ADR 0012), copyable fix commands in error cards, docs in pt-BR/en/es.

## 6. Success metrics

- Weekly active developers / seats.
- Turns per active developer per week, and share ending in `completed` vs `round_limit` vs `user_cancel` (stop reasons, ADR 0003).
- Median and p90 cost per active developer per month (from opted-in ledgers).
- Time from "new KMP project" to app running on Android and iOS (target < 10 minutes on a prepared Mac).
- Crash-free sessions; p95 app overhead on first token.

## 7. Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Provider terms forbid resale or subscription reuse | managed pool blocked | BYOK default; pool only with written agreements (ADR 0007) |
| Apple changes Simulator/ScreenCaptureKit behavior | iOS live view breaks | screenshot polling fallback (ADR 0006) |
| Xcode-only features (signing, Instruments) | iOS debug gaps | "Open in Xcode" path (ADR 0012) |
| Opt-in telemetry too low | weak beta data | ask beta testers to opt in, show the field list |
| Price table drift | wrong estimates | versioned table, monthly re-verification against provider pricing pages |
| Mascot trademark conflict | rename before launch | INPI/USPTO search before GA (`docs/mascot.md`) |
