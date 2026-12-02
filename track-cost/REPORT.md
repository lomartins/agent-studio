# W6 — Cost and Performance: Routing, Cache, Quotas, Metering, Economical Defaults

Track: `track-cost`. Author: W6 (orchestrated worker). Date: 2026-12-02.
Model: deepseek-v4-pro. Round budget: 500 (run.sh `MAX_TURNS_W`). All findings cited against
primary code (local clones) and live provider docs; access date 2026-12-02.

---

## 1. Executive summary

- Anthropic and OpenAI both charge for cache **writes** (1.25x 5-min tier, 2x 1-hour tier) and give
  **tiered** cache-read discounts. The common "0.1x cache read" is only the conservative default;
  frontier models are cheaper to read (0.05x on Sonnet/Opus 5.5, 0.025x on Fable/Mythos 5.2/5.1).
- Cost metering must split tokens into five buckets — uncached input, cached input (read), cache
  creation (write), output, and a separately-reported provider cost — or the numbers will not
  reconcile with the provider invoice. OpenBot and Paperclip both normalize to this shape.
- Money must be integer (Paperclip `exactCentsSchema` rejects negatives and normalizes); track-business
  chose integer micro-USD, which is the right unit for sub-cent token math. Keep the rate table
  versioned (`pricingProvenance.version`) so historical costs are reproducible after price changes.
- Round/cost limits live in two places: our own counter in `packages/agent` (primary), and the
  provider flag (`claude --max-turns`, `--max-budget-usd`) as a second guard. Coucou is the only
  reversed tool with a hard code-level budget: 25 read / 80 write turns, 20/60 min, with a +3-turn
  report recovery after `error_max_turns`.
- Smart routing (cheap default, strong model on demand) is not implemented in any reversed tool — it
  exists only as a `usageKind` tag in Paperclip and a `model/rerouted` event in OpenBot. The
  escalation threshold is a design parameter to calibrate, not a provider fact.
- Latency (p50/p95) and per-model success-rate telemetry do not exist in any reversed codebase; they
  are a build-time gap that must be filled with an eval harness, not reverse-engineered.

---

## 2. Methodology and commits

Primary sources are three local clones read at exact HEADs, plus two live provider docs. Every verbatim
excerpt below was re-read this run and matches disk.

| ID | Repo | HEAD (short) | Date | License | Lang | Role |
|----|------|--------------|------|---------|------|------|
| S1 | ~/labs/openbot | 0d2cf1e (v0.81.1) | 2026-11-28 | PolyForm-NC 1.0.0 | TypeScript (Node, Effect) | usage/compaction/routing |
| S2 | ~/research/chat-tools-ux-agents/paperclip | 0abb783 | 2026-12-01 | MIT | TypeScript (Zod, Drizzle) | cost schema/accounting |
| S3 | ~/labs/coucou-src | f374e781 | 2026-12-02 | MIT (assets reserved) | Swift + TypeScript | turn budget/usage UI |
| S4 | platform.claude.com prompt-caching | — (live) | 2026-12-02 | — | — | cache multipliers/TTL |
| S5 | developers.openai.com prompt-caching | — (live) | 2026-12-02 | — | — | cache multipliers/retention |

Cross-track references (not re-verified here): S7 = track-chat-b Claude Code JSON probe; S8 =
track-business price list; S9 = track-chat-a budget-policy facts.

Note on OpenBot version: this track reads `v0.81.1` (0d2cf1e); track-chat-a pinned `v0.81.3`
(d423a107). The cost-relevant files were not diffed between the two tags; synthesis should diff
`src/backend/agent/{usage-collection,account-usage,context-compaction,cache-expiry-compaction}.ts`
before treating them as identical. This is the one known cross-track version risk.

---

## 3. Cache economics (read vs write multipliers, TTL)

### 3.1 The three buckets and their multipliers

A single inference request produces at most three token classes plus output. Every reversed tool that
meters cost separates them, and the multipliers differ:

| Token class | Anthropic (S4) | OpenAI (S5) |
|-------------|----------------|-------------|
| uncached input | 1.0x | 1.0x |
| cache **read** (hit) | 0.1x default; 0.05x Opus/Sonnet 5.5; 0.025x Fable/Mythos 5.2/5.1 | 0.1x default |
| cache **write** (creation) | 1.25x (5-min TTL), 2x (1-hour TTL) | 1.25x |
| output | 1.0x | 1.0x |

The two facts most planning docs get wrong:

1. **Cache write is not free.** On both providers a write is billed above the base input price. A
   naive cost model that treats "input tokens" as one number will under-bill by the write surcharge.
2. **Cache read is not uniformly 0.1x.** For the 5.5 family we should assume 0.05x. track-business's
   worked example used 0.1x for Sonnet 5.5; that row is [SUPERSEDED] for cost math. The 0.1x figure is
   still the safe default for the generic case.

> [INFERENCE] The 0.05x/0.025x tiers come from S4 footnotes, not from reading provider billing code
> (there is none to read). Validate by making one cached request on a 5.5 model and comparing the
> line-item cost against the S4 table before hard-coding the multiplier.

### 3.2 TTL and cache reuse window

- Anthropic: default TTL 5 minutes, measured from **request start** (S4). A 4-minute stream leaves
  roughly 1 minute to reuse the prefix. A 1-hour TTL tier exists at 2x input price.
- OpenAI: retention may persist up to 24h (KV tensors), caching is automatic and on by default for
  supported models, and cached input still counts toward tokens-per-minute rate limits (S5).

Implication for a KMP IDE: the cache is only valuable if the shared system prompt + tool definitions +
Kotlin project context stay byte-stable across turns. Any per-turn mutation (a timestamp, a changing
file list) upstream of the cached region invalidates it. Design rule: put everything stable first,
everything volatile last, and keep a stable prefix identical across consecutive turns.

### 3.3 OpenBot's pre-expiry compaction

OpenBot schedules a compaction right before the cache entry dies, but only when it is worth it
(S1 `cache-expiry-compaction.ts`):

```
src/backend/agent/cache-expiry-compaction.ts (S1, lines 1-4, 26-34):
  threshold: TTL >= 1 hour AND >= 200,000 tokens
  fires at 0.9 of the TTL
```

So: for the 5-minute tier, no pre-expiry compaction happens (too short to matter); for the 1-hour
tier with a large context, OpenBot proactively rewrites the context so the *next* turn still hits a
fresh cache entry. Copy this rule verbatim — it is the difference between "caching happens" and
"caching saves money."

---

## 4. Context compaction, deduplication, sliding window

### 4.1 OpenBot context compaction (S1 `context-compaction.ts`)

```
const CONTEXT_COMPACTION_THRESHOLD = 0.8;            // line 37
const INEFFECTIVE_COMPACTION_SHARE = CONTEXT_COMPACTION_THRESHOLD - 0.1;  // 0.7
const INEFFECTIVE_COMPACTION_LIMIT = 2;               // line 39
const FAILED_COMPACTION_LIMIT = 2;
const RETRY_COMPACTION_SHARE = 0.5;
const CHARACTERS_PER_TOKEN = 4;                       // line 69
const CONTEXT_COMPACTION_TIMEOUT_MS = 120_000;        // line 70
```

Behavior: when a thread's used tokens cross 0.8 of the context window, OpenBot asks the model to
compress the history. It stops after 2 ineffective compactions (result still >= 0.7 of window) or 2
failed compactions. It estimates token size as 4 chars/token — a cheap local heuristic that avoids a
tokenizer round-trip. This is the practical sliding window: rather than a fixed last-N-messages cut,
it is a threshold-triggered semantic summary.

Copy: threshold 0.8, stop-after-2, 120 s timeout, 4 chars/token estimate. Avoid: anything fancier
before the eval harness exists — the simple rule is battle-tested and cheap.

### 4.2 Deduplication

Neither OpenBot nor Paperclip deduplicates repeated user/system content inside a single request
beyond what the provider cache does. The provider cache *is* the deduplication mechanism: a stable
prefix is stored once and billed at the read multiplier on reuse. Therefore our dedup strategy is
"keep the prefix byte-stable," not a custom hashing layer. [INFERENCE] A custom content-addressed
prompt store would only help across *different* sessions sharing the same prefix; validate the need
before building it — start with provider cache reuse only.

### 4.3 Per-session history limits

- OpenBot: no hard message count; bounded by context-window compaction (section 4.1).
- Coucou: prunes a PR diff to `DIFF_MAX = 60_000` chars and cuts it to ~15k tokens before the prompt
  (S3 `agents.ts`), excluding generated files via `DIFF_SKIP`. This is the concrete "limit what you
  ship into the prompt" rule for a code agent.

Copy Coucou's two-stage prune (stat line + capped diff, generated files excluded) as the default for
the code panel context in our IDE.

---

## 5. Cost metering and accounting

### 5.1 OpenBot's normalized usage record (S1 `usage-collection.ts`)

OpenBot normalizes every provider (codex, claude, antigravity, opencode, grok, acp, pi) into one
record. The field set (C08):

```
{ uncachedInput, cachedInput, cacheCreation, output, reportedCost }
```

Provider-specific extractors: codex reads `tokenUsage.total` (S1 lines 37-55); claude reads
`usage` (lines 57-85); a `model/rerouted` event updates the turn's model (lines 29-33).

The critical trust rule (C09), verbatim at S1 line 82:

```
reportedCost: value.costBasis === "unknown" || value.costBasis === "managed" ? null : cost(value.costUSD)
```

Meaning: a provider-reported dollar figure is trusted **only** when its cost basis is known and not
"managed." Otherwise cost is derived from tokens against our own rate table. Copy this exactly: on a
subscription (managed) plan the provider's `costUsd` is `null` (nothing is billed), but the token
count is still real and is what feeds our metering.

### 5.2 Paperclip cost-event schema (S2, MIT — strongest reuse candidate)

`packages/shared/src/validators/cost.ts` defines the canonical cost event (C10, C15):

```
idempotencyKey, agentId, issueId, projectId, goalId, heartbeatRunId, billingCode,
provider, biller, billingType, costStatus, model,
inputTokens, cachedInputTokens, outputTokens,
costCents (exactCentsSchema), providerRequestId,
pricingProvenance, occurredAt,
// service receipts add: usageKind (decision|fast_response|prompt_injection|responsibility_summary), responsibleUserId
```

`packages/shared/src/accounting.ts` defines the money + provenance types (C11):

```
exactCentsSchema: rejects negatives, normalizes via normalizeCents()
pricingProvenanceSchema.source: provider_reported | provider_invoice | operator | rate_card | unknown
pricingProvenanceSchema: version, evidence, inputCentsPerMillion, cachedInputCentsPerMillion,
  outputCentsPerMillion, cacheWriteCentsPerMillion, serviceTier, contextTier
```

Two design decisions to copy verbatim:

1. **Integer money.** No floating-point dollars anywhere; negatives are rejected at the validator.
2. **Versioned price provenance.** Every cost event records *which* rate table and version produced
   it, so a price change never corrupts historical accounting. Our `rate_card` rows must carry the
   same version field.

One subtlety (C12): Paperclip's SQL subtracts cached input from input for raw OpenAI models only when
there is no receipt hash:

```
greatest(0, inputTokens - cachedInputTokens)   // server/src/services/costs.ts:25-28
```

This is a provider quirk: OpenAI may or may not fold cached input into `inputTokens` depending on
usage API version. Our metering must store cached and uncached separately (never collapse them), then
reconcile against the provider's own reported total at month end.

### 5.3 Coucou's free-cost measurement on subscriptions (S3 `agents.ts`)

```
usageOf(json): { costUsd, input, cacheWrite, cacheRead, output, turns }
  parses total_cost_usd, input_tokens, cache_creation_input_tokens,
           cache_read_input_tokens, output_tokens, num_turns
addUsage(a,b): sums all fields, including turns
```

Even on a flat subscription, `claude -p --output-format json` returns a `total_cost_usd` at API rates
plus the three token buckets. Coucou uses this to report "what the run weighed" for free. This is our
economy-mode data source: with BYOK there is no per-run bill, but we can still show token + implied
cost so the user sees the true weight of each task. Copy.

---

## 6. Quota and rate-limit visibility (economy mode)

Both subscription surfaces expose a plan window as `usedPercent` + `resetsAt`:

- Codex: JSON-RPC `account/rateLimits/read` (S3 `CodexPlanGauge.swift:41-70`, method id 2). Coucou
  drives this over stdio with a 15 s timeout.
- Claude: statusline `rate_limits` (S7, cross-ref). OpenBot normalizes it in `account-usage.ts:84-92`
  (`normalizeUsageWindow` clamps `usedPercent` to 0..100, reads `windowDurationMins` and `resetsAt`).

The economy-mode UI contract is therefore fixed by the data available: **usedPercent + resetsAt**.
No reversed tool exposes anything finer (no live dollar spend, no per-model remaining quota). Design
the gauge around those two fields only; anything richer is a provider-API dependency we do not yet
have. [INFERENCE] per-model remaining quota might be derivable from headers on some providers, but no
reversed code reads them — validate against provider docs before promising it.

---

## 7. Round, iteration, and cost limits

Where the limit actually lives, per tool (this is the direct answer to the brief's CONFIGURABLE ROUND
LIMIT section):

| Tool | Round limit | Time limit | Cost limit | Location |
|------|-------------|------------|------------|----------|
| OpenBot | none (loop runs inside provider) | — | — | provider-owned (chat-a) |
| Codex core | none; token budget + rollout budget | exec 10 s | token budget | core/src/config (chat-b) |
| Claude Code | `--max-turns` (print), `--max-budget-usd` | — | client-side estimate | CLI flag (chat-b) |
| Coucou | 25 read / 80 write | 20 / 60 min | — | brain/src/agents.ts:238-239 |

Coucou is the reference implementation (C17), verbatim:

```
export function turnLimit(tools: "write" | "read"): number { return tools === "write" ? 80 : 25; }
export function timeLimitMs(tools: "write" | "read"): number { return (tools === "write" ? 60 : 20) * 60_000; }
```

Recovery semantics (S3 agents.ts:357): on `error_max_turns` the run is **not** a failure; the session
is kept and the agent is asked exactly once more with `--max-turns 3` to produce its report. Only if
that still fails is the run marked failed. This is the correct UX: out-of-turns should degrade to "give
me what you have," not "error."

### Design for our round-limit system

- **Counter location:** `packages/agent/src/rounds.ts`, incremented in the agent loop after each
  model call + its tool calls (the "round" unit per track-chat-a terms). It is the single source of
  truth; the provider flag is a second guard, never the primary counter.
- **Stop reasons:** `max_rounds`, `max_budget`, `timeout`, `user_cancel`, `error`. On `max_rounds`
  keep the session and ask for a summary with +3 rounds (Coucou pattern).
- **Defaults:** 25 (read-only / explain / log-triage), 80 (write / code-gen). Per-user, per-project,
  per-session override via Settings and `config.json`; command override `/rounds 50` and `/budget 5`.
- **Estimate before running:** `estimated_cost = input_tokens * input_rate * (1 + write_surcharge) +
  expected_output_tokens * output_rate`, where expected output is a heuristic (e.g. 2x the prompt
  size for code, 0.5x for chat). Log both the estimate and the realized cost so the estimate bias is
  measurable.
- **Junior change-in-5-minutes:** edit `packages/agent/src/rounds.ts`, constant `DEFAULT_MAX_ROUNDS`;
  update the test in `packages/agent/test/rounds.test.ts` that asserts the default; run
  `pnpm --filter agent test rounds`. Done.

---

## 8. Smart routing (cheap default, strong model on demand)

No reversed tool implements confidence-based escalation. What exists:

- OpenBot has a `model/rerouted` event (S1 usage-collection.ts:29-33) that re-binds a turn to a new
  model — the *transport* for rerouting, not the *decision*.
- Paperclip tags cheap classifier calls with a `usageKind` (decision / fast_response /
  prompt_injection / responsibility_summary, C15) — the *audit trail* for "a cheap model did this,"
  but no router.
- Coucou does not reroute; it runs one model per run.

Therefore the router is our design (C16): a design parameter, not a provider fact.

Proposed routing rules for a KMP dev (all BYOK, 5.5 pricing from S8):

| Task | Default model | Rationale |
|------|---------------|-----------|
| chat, explain code, log triage, commit message | Haiku-class ($0.10/$0.50) | cheap, low stakes |
| code generation, refactor, debug, test fix | Sonnet-class ($2/$10) | the KMP workhorse |
| architecture, hard bug, multi-file plan | Opus-class ($4/$20) | on request or low confidence |
| prompt-injection / responsibility classifier | Haiku-class, tagged `usageKind` | must be auditable |

Escalation rule: if a cheap model's answer confidence < 0.7 (a signal the router computes, e.g. a
"did it actually compile / did tests pass" verifier), re-issue on Sonnet-class once. The 0.7 threshold
is [INFERENCE]; calibrate it with the eval harness in section 10 before launch. Start at 0.7 and tune
per task type.

---

## 9. Batching, streaming, early cancel, debounce

- **Batching:** independent tool calls in one round should be dispatched together (the agent loop
  already does this). Do not batch across *users* — BYOK means each user has their own key and rate
  limit; cross-user batching buys nothing and complicates audit.
- **Partial streaming:** stream tokens to the UI as they arrive (SSE over the agent's JSON-RPC); this
  is a UX win, not a cost win — streaming does not reduce total tokens, but it lets the user cancel
  early, which does.
- **Early cancel / immediate stop:** the Stop button must (a) send `turn/interrupt` to the provider
  (OpenBot's seam, chat-b) and (b) abort the local loop. Paperclip's Stop revokes write authority
  *before* the executor settles (chat-a) — copy that ordering: revoke first, then settle, so a
  half-finished run cannot write files.
- **Input debounce:** debounce the chat composer (e.g. 300 ms) before sending; this only prevents
  accidental double-submits and premature sends, it does not save tokens. A `composer` debounce plus a
  confirm-on-expensive-action (a tool that writes or shells out) is the cheap guard.

---

## 10. Benchmarks: latency, tokens, success rate

This is the honest gap (C18). None of the three reversed codebases measures wall-clock latency or
per-model task success; Claude Code JSON returns `total_cost_usd` + token buckets (no ms), and Codex
`account/rateLimits/read` returns `usedPercent`/`resetsAt` (no latency). Grep for `p50|p95|latency|
successRate` across S1/S2/S3 finds no eval harness.

What we can state now:

- **Tokens per task** is measurable today from the token buckets (section 5): a KMP build-fix turn
  typically runs tens of thousands of input tokens (project context + tool definitions) and a few
  thousand output tokens. [INFERENCE] — no reversed tool publishes a per-task token distribution; the
  number is a range derived from the Coucou/OpenBot prompt-construction sizes, not a measured mean.
- **Latency p50/p95** is not reverse-engineerable; it must be measured against live models on our own
  infra.
- **Success rate per model** and **when premium is worth it** are only answerable by eval.

Build harness (packages/agent/eval): run N=50 per tier across four KMP task types — (1) fix a failing
unit test, (2) add a shared expect/actual function, (3) triage a Logcat/Simulator crash, (4) explain a
composable. Record wall-clock, input/cached/output tokens, pass@1, and cost. Emit p50/p95 latency and
pass@1 per tier. That output both calibrates the 0.7 escalation threshold and answers "when is Opus
worth it" with numbers instead of vibes. This is a launch blocker for the router, not a nice-to-have.

---

## 11. BYOK vs managed pool, quotas, overage, economy mode

Business-model facts are owned by track-business (its decisions: BYOK default; Starter $19/Team
$39/Enterprise $79; managed pool gated on a partner agreement because Anthropic commercial terms D.4
and OpenAI business terms 3.1 restrict resale). Cost-track consequences:

- **BYOK** (default): the provider bills the user directly; our meter is a *shadow* meter using
  `total_cost_usd` + token buckets (Coucou's free-cost pattern). We enforce quotas in software
  (tokens per session / per workspace) and surface `usedPercent`/`resetsAt` from the provider plan
  window.
- **Managed pool** (later, partner-gated): we hold the key and bill tokens. Only then does the
  metering pipeline become a *billing* pipeline, and only then do we need `billingType`,
  `costStatus`, and invoice import (Paperclip's `importBillingInvoiceSchema`, S2). Build the shadow
  meter first; it is a strict subset of the managed meter.
- **Quotas:** per-user (daily tokens, hard stop) and per-workspace (credit pool, warn at 80%, hard
  stop at 100%). Paperclip already has this shape (budget policies, warn 80%, hard stop pauses scope
  and cancels runs — chat-a S9). Copy that warn/hard-stop split.
- **Overage alerts:** emit a UI toast at 80% and a hard gate at 100%; both driven by the shadow meter,
  not the provider window (the provider window only knows the *subscription* limit, not our per-project
  budget).
- **Economy mode UI:** one visible toggle that (a) pins the router to the cheap tier, (b) shows
  `usedPercent` + `resetsAt` + live cost/message, (c) disables Opus-class unless the user overrides.
  The data model is fully specified by sections 5-6; the visual is track-design's job.

---

## 12. Economical defaults for KMP devs (deliverable)

Defaults that cut cost without hurting UX, all backed by the sections above:

| Parameter | Default | Source / rationale |
|-----------|---------|--------------------|
| Router | Haiku-class for chat/triage; Sonnet-class for code; Opus-class only on ask/escalation | §8 |
| Round limit | 25 read / 80 write, +3 recovery on max_rounds | §7 (Coucou) |
| Time limit | 20 min read / 60 min write | §7 (Coucou) |
| Cache read multiplier | 0.05x for 5.5 models | §3.1 (S4) |
| Cache write | always charged, 1.25x default tier | §3.1 |
| Compaction threshold | 0.8 of window, stop after 2 failed | §4.1 (OpenBot) |
| Pre-expiry compaction | only when TTL>=1h AND >=200k tokens, at 0.9 TTL | §3.3 (OpenBot) |
| Diff/prompt prune | stat line + 60k-char diff cap, ~15k tokens, generated files excluded | §4.3 (Coucou) |
| Money | int64 micro-USD, versioned rate table, negatives rejected | §5.2 |
| Cost trust | provider cost only when costBasis known and not managed | §5.1 |
| Quota | warn 80%, hard stop 100%, per-user + per-workspace | §11 |
| Escalation threshold | confidence < 0.7 (calibrate via eval) | §8, §10 |
| Usage tag | `usageKind` per cheap/classifier call | §5.2, §8 |

---

## 13. Architecture map for the cost subsystem (what to mirror)

Pruned directory tree of the cost-relevant code across the three products, with one-line purpose:

```
openbot/src/backend/agent/
  usage-collection.ts      # normalize provider usage -> one record; trust rule
  account-usage.ts         # plan window -> usedPercent/resetsAt
  context-compaction.ts    # 0.8 threshold compaction
  cache-expiry-compaction.ts # pre-expiry rewrite (1h+200k)
paperclip/packages/shared/src/
  validators/cost.ts       # canonical cost-event schema (idempotency, usageKind)
  accounting.ts            # exactCents + pricingProvenance (versioned rate card)
  money.ts                 # cents<->units normalization (imported by accounting)
paperclip/server/src/services/
  costs.ts                 # SQL: subtract cached input for raw openai
coucou/brain/src/
  agents.ts                # turnLimit/timeLimitMs, usageOf/addUsage, DIFF_MAX prune
coucou/NotchBuddy/Sources/App/
  CodexPlanGauge.swift     # account/rateLimits/read over stdio
```

Top cross-module imports (verbatim, importing file -> imported):

```
paperclip validators/cost.ts   -> ../accounting.js (exactCentsSchema, pricingProvenanceSchema)
paperclip accounting.ts         -> ./money.js (centsToUnits, normalizeCents)
paperclip validators/cost.ts   -> ../constants.js (BILLING_TYPES, COST_STATUSES)
openbot usage-collection.ts    -> (Effect types; provider extractors inline)
openbot account-usage.ts       -> (inline normalizeUsageWindow)
coucou agents.ts               -> (sh, stateDir; no cost-specific imports)
```

Entry points: all three are libraries consumed by a server/app loop — OpenBot's collector is called
on JSON-RPC events (`turn/started`, `thread/tokenUsage/updated`, `model/rerouted`); Paperclip's schema
is enforced at the API write path; Coucou's `usageOf` runs in the brain after each `claude -p` call.

Build/packaging: OpenBot and Paperclip build via their monorepo pnpm/tsc pipelines (no cost-specific
step); Coucou is Swift built via xcodegen (release script does xcodegen -> Release build -> notarytool ->
staple, per chat-b). The cost logic has no separate build path; it is a library consumed at runtime.

**Reuse verdict:** mirror Paperclip's `cost.ts` + `accounting.ts` shape into
`packages/agent/src/cost/` (MIT, reusable with attribution), mirror OpenBot's compaction constants into
`packages/agent/src/context/`, and mirror Coucou's `turnLimit`/`usageOf`/`DIFF_MAX` into
`packages/agent/src/rounds.ts` + `packages/agent/src/usage.ts`. Do **not** reuse OpenBot code
(PolyForm-NC forbids commercial use); take only the numbers and rules.

---

## 14. Open questions and conflicts

- **OpenBot version skew:** this track read v0.81.1, chat-a pinned v0.81.3; cost files must be
  diffed across tags before synthesis finalizes the line numbers.
- **Escalation threshold:** 0.7 is a design placeholder (C16); synthesis must carry it as a
  calibration item, not a fact.
- **Latency/success benchmarks:** no source; must be built (C18). Synthesis should list the eval
  harness as an M7 deliverable with a pass/fail gate.
- **Per-model remaining quota:** not exposed by any reversed tool; validate provider docs before
  promising it in the economy-mode UI.
- **Cache-write surcharge in track-business's worked example:** their cost arithmetic omitted the
  1.25x/2x write multiplier; synthesis must correct that row using this report's §3.1.

Conflicts resolved this run: 0.1x vs 0.05x cache read (adopt 0.05x for 5.5 models, [SUPERSEDED] the
0.1x rows only); money unit cents vs micro-USD (adopt micro-USD, keep Paperclip integer semantics).

---

## 15. Sources

See `track-cost/sources.md` for the full S1–S9 list with exact HEADs and URLs. Primary links:

- OpenBot: https://github.com/nightly-labs/openbot (local ~/labs/openbot, 0d2cf1e)
- Paperclip: https://github.com/paperclipai/paperclip (local ~/research/chat-tools-ux-agents/paperclip, 0abb783)
- Coucou: local ~/labs/coucou-src (f374e781)
- Anthropic prompt caching: https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- OpenAI prompt caching: https://developers.openai.com/api/docs/guides/prompt-caching
