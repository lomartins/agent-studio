## 8. Cost and performance strategy with economical defaults

Scope: how the app limits agent work (rounds, tokens, dollars, time), routes models, caches, measures cost, and which defaults a KMP developer gets. Implementation: `kmp-ai-studio/packages/agent` (AgentKit). Binding decisions: ADR 0003 (loop and round limit), ADR 0009 (cost). Evidence tags: `path:line` = code read at the pinned commit; [INFERENCE] = reasoning without a measurement; [UNVERIFIED] = needs the stated command; [MEASURED] = observed output.

### 8.1 Configurable round limit

#### 8.1.1 How each product limits work

| Product (pin) | Rounds / iterations | Cost | Time | Evidence |
|---|---|---|---|---|
| OpenBot (v0.81.1 `0d2cf1e`; chat-a pin v0.81.3 `d423a107`, not diffed) | None in the loop; the provider owns it | usage normalized to 5 buckets; provider cost trusted only if basis known and not managed | finish-check deadline 30 s; compaction timeout 120 s | `agent/finish-check.ts:4`, `agent/context-compaction.ts:39-43,72`, `agent/usage-collection.ts:82`; track-chat-a section 1.3 |
| Paperclip (`0abb783`) | Claude adapter passes `--max-turns`, UI build-config default **1000** | budget policy: warn 80 percent, hard stop 100 percent | `timeoutSec` 0 = none; `graceSec` 15 before SIGKILL after SIGTERM | `packages/adapters/claude-local/src/ui/build-config.test.ts:32`, `src/server/execute.ts:448,897`, `build-config.ts:42`, `index.ts:94-95`, `server/src/services/budgets.ts` |
| Codex (`76d282a`) | **No turn limit** (conflict C5). Bounded by token budget, rollout budget, `agent_max_threads = 6`, `agent_max_depth = 1` | token budget | exec 10 s per command (track-cost section 7) | `codex-rs/core/src/config/mod.rs:1323,1432` |
| Claude Code / Claude Desktop (1.24012.9) | `--max-turns` (print mode); stop subtype `error_max_turns` | `--max-budget-usd`; result carries `total_cost_usd` | none observed | Desktop `index.chunk-41sTXhtI.js`@880528; headless trace below |
| Coucou (`f374e781`) | `turnLimit`: write **80**, read **25**; on `error_max_turns` one more call with `--max-turns 3` to get a report | none | `timeLimitMs`: write 60 min, read 20 min | `brain/src/agents.ts:238-240,357` |
| VS Code Copilot (`045ab5fb`) | `chat.agent.maxRequests` default 50 (`agentsWindow` default 1000); "Continue" raises limit x 3/2, capped at 200 in autopilot | none | none | `chat.shared.contribution.ts:3115-3121`; `extensions/copilot/src/extension/intents/node/toolCallingLoop.ts:1446-1455,1702-1705` |

[MEASURED] Claude headless probe (track-chat-b section 8a): `result{subtype:"error_max_turns", num_turns:2, terminal_reason:"max_turns", total_cost_usd:0.00076}`. The probe reports `num_turns: 2` for a limit of 1, so the CLI counter is not our round counter. We keep our own counter and treat `--max-turns` only as a second guard [INFERENCE, validate in M2 step 8].

Conflict resolved: [SUPERSEDED] "track-cost proposes `packages/agent/src/rounds.ts` and a pnpm test" is replaced by the Swift path below (C9, ADR 0001: no Node runtime in the shipped app).

#### 8.1.2 Our design

Definitions: a **turn** is one user prompt up to the final answer; a **round** is one model call plus the tool calls it requested.

| Item | Value | Where |
|---|---|---|
| Counter location | `AgentLoop.run` loop; `rounds += 1` after the model call and its tools finish | `packages/agent/Sources/AgentKit/AgentLoop.swift` |
| Default | `RoundPolicy.defaultMaxRounds = 25` (chat/read) ; `defaultMaxRoundsWrite = 80` | `RoundPolicy.swift` |
| Hard cap | `hardCap = 200`; admin ceiling lowers it: `[1, min(200, adminCeiling)]` | `RoundPolicy.clamp` |
| Wrap-up | at the limit, up to `wrapUpRounds = 3` model calls with `toolsEnabled = false`; tool calls returned there are never executed; usage logged with `usage_kind = wrap_up` | `AgentLoop.run` |
| Continue | `max = min(ceil(max x 1.5), cap)`; at least +1 | `RoundPolicy.continued()` |
| Cancel | Swift `Task` cancellation; checked before each round, before each tool, and inside provider/tool awaits; stop reason `user_cancel` | `AgentLoop.hardStop` |
| Stop reasons | `completed`, `max_rounds`, `max_budget`, `timeout`, `user_cancel`, `error` | `StopReason.swift` |
| Budget stop | cost >= `maxBudget` checked after each model call; reason `max_budget` | `AgentLoop` |
| Timeout | read 20 min, write 60 min, checked between rounds | `RoundPolicy.defaultTimeoutSeconds*` |
| Approvals | fail closed: no handler or 115 s timeout = deny | `AgentLoop.decide` |
| Usage logging | one `UsageEvent` per model call (tokens in 4 buckets, `cost_micro`, `price_table_version`, `usage_kind`, `fallback`, `price_known`) | `UsageEvent.swift` |

Precedence (high to low): session `/rounds N` and `/budget X` > project `.kmp-ai-studio/config.json` > user `config.json` > default. `/rounds` applies to both read and write mode. The result is clamped, so `/rounds 0` becomes 1 and `/rounds 999` becomes 200 (mockup uses the same 1..200 clamp, `track-design/mockup-src/app.js`, `set-rounds`).

Pre-run cost estimate (UI shows it next to the rounds field): `CostEstimator.estimateRun = rounds x (avgInput x inRate + avgOutput x outRate)`, no cache discount, i.e. an upper bound. Example from the tests: Sonnet 5.5, 25 rounds, 10 000 input and 1 000 output tokens per round = 25 x $0.03 = $0.75. The averages are inputs the user or the history provides; the formula is unvalidated against real runs [INFERENCE]. Log estimate and realized cost on every turn so the bias is measurable.

UI contract: a progress bar `used / max` (`RoundCounter.fraction`), a **Cancel** button bound to Task cancellation, and on `max_rounds` a card with the wrap-up summary plus **Continue**. Provider-delegated runs (e.g. `claude -p`) pass `--max-turns` as an outer guard and count rounds from stream events.

#### 8.1.3 Five-minute guide for a junior

1. Open `packages/agent/Sources/AgentKit/RoundPolicy.swift`, change `defaultMaxRounds` (variable name is exact).
2. Update `testDefaultMaxRoundsIs25` in `packages/agent/Tests/AgentKitTests/RoundPolicyTests.swift`.
3. Update `agent.maxRounds.default` in `config/config.schema.json` and the value in `config/config.example.json`.
4. Run: `docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp -v "$PWD":/w -w /w/packages/agent swift:latest swift test 2>&1 | tail -40` from `kmp-ai-studio/`. Expect `Executed N tests, with 0 failures`.
5. Delete `packages/agent/.build`.

#### 8.1.4 Requirement-to-test map and failure modes

| Requirement | Test (packages/agent/Tests/AgentKitTests) | Observed |
|---|---|---|
| Default is 25 | `RoundPolicyTests.testDefaultMaxRoundsIs25` | pass |
| Clamp to [1, min(200, ceiling)] | `RoundPolicyTests.testClamp`, `ConfigTests.testClampLowHighAndAdminCeiling` | pass |
| Continue x1.5 (3 -> 5, 25 -> 38, 150 -> 200) | `RoundPolicyTests.testContinuedMultipliesBy1_5AndCaps` | pass |
| Precedence session > project > user > default | `ConfigTests.testPrecedenceSessionProjectUser` | pass |
| `/rounds 50`, `/budget $0.25` parsing | `ConfigTests.testParseRoundsCommand`, `testParseBudgetCommand` | pass |
| Stops at max, one wrap-up round without tools | `AgentLoopTests.testStopsAtMaxRoundsThenWrapsUp` | pass |
| Wrap-up capped at 3 and ignores tool calls | `AgentLoopTests.testWrapUpIsCappedAtThreeRoundsAndIgnoresTools` | pass |
| User cancel | `AgentLoopTests.testUserCancel` | pass |
| Budget stop ($0.50 budget, $0.20 per call -> stop after 3) | `AgentLoopTests.testBudgetStop` | pass |
| Timeout | `AgentLoopTests.testTimeoutStop` (injected clock) | pass |
| Approval fails closed | `AgentLoopTests.testApprovalDeniedOnTimeoutFailsClosed` | pass |
| Cost $5.64 example, 1 h write = 2x | `CostTests.testSonnet55Example`, `testOneHourWriteIsDouble` | pass |

Known limits of this implementation (carry as validation items): (1) the timeout is not enforced inside a single hung provider call; the provider adapter must set a request timeout. (2) A budget stop happens after the call that crossed the budget, so the overshoot is at most one model call. (3) Rounds in provider-delegated mode are counted from stream events that no adapter emits yet. (4) The wrap-up prompt text is English only; localize it via L10nKit when the i18n package is wired in (ADR 0011).

#### 8.1.5 Example layered config

```json
{ "schemaVersion": 1,
  "agent": { "maxRounds": 25, "maxRoundsWrite": 80, "adminCeiling": 200, "maxBudgetUsd": 2.5 },
  "routing": { "default": "haiku-5.5", "code": "sonnet-5.5" } }
```
Project file `.kmp-ai-studio/config.json` with `{"agent":{"maxRounds":40}}` raises the read limit to 40 for that repo; typing `/rounds 10` in the composer lowers it to 10 for the session and both modes. The Team admin ceiling (`agent.adminCeiling`) always wins over every layer. Full schema: `config/config.schema.json` (JSON Schema 2020-12; validated against `config/config.example.json` with Python `jsonschema` Draft202012Validator, no errors).

### 8.2 Smart routing

No reversed product decides a model per task. OpenBot has the transport (`model/rerouted` event, `usage-collection.ts:29-33`); Paperclip has the audit tag (`usageKind` decision / fast_response / prompt_injection / responsibility_summary); Coucou runs one model per run (track-cost section 8). The router is therefore our design, not a copied behavior.

| Task | Default | Per MTok in/out | Why |
|---|---|---|---|
| chat, explain code, log triage, commit message | Haiku 5.5 | $0.10 / $0.50 | low stakes |
| code generation, refactor, debug, test fix | Sonnet 5.5 | $2 / $10 | KMP workhorse |
| architecture, hard bug, multi-file plan | Opus 5.5 | $4 / $20 | on request or escalation |
| injection / responsibility classifier | Haiku 5.5 tagged `usageKind` | $0.10 / $0.50 | must be auditable |
| explicit only | Fable 5.2 | $8 / $40 | never automatic |

Prices: Opus 5.5 $4/$20 wins over the Gen-5 $5/$25 value (C3, track-business S18, re-verified 2026-12-02); Haiku row from track-cost section 8 table. Escalation: if a verifier signal (did it compile, did tests pass) says confidence < 0.7, re-issue once on Sonnet class; log the retry with `fallback = true`. The 0.7 threshold is [INFERENCE]; calibrate with the harness in 8.7. Config keys: `routing.default`, `routing.code`, `routing.escalation`, `routing.explicitOnly` (`config/config.schema.json`). API model id strings are [UNVERIFIED] (no track lists them); `routing.apiModelIds` maps display keys to ids and ships empty. Validation: list models with the provider's models endpoint using the user's key and fill the map.

### 8.3 Caching, dedup, compaction, windows

Cache economics (C1, C2): read 0.05x input price for Sonnet/Opus 5.5, 0.025x for Fable/Mythos 5.2/5.1, 0.1x default for other models; write 1.25x for the 5-minute TTL and 2x for the 1-hour TTL. The [SUPERSEDED] claim "0.1x for 5.5 rows" (first track-business table) and the track-business worked example that ignored cache write are replaced by these values.

[MEASURED by unit test] Worked example, Sonnet 5.5: 0.6M tokens written at 1.25x ($2 x 1.25 = $2.50/MTok) = $1.50; 1.4M read at 0.05x ($0.10/MTok) = $0.14; 0.4M output at $10 = $4.00; total **$5.64**. `CostTests.testSonnet55Example` asserts 5 640 000 micro-USD. Without cache the same 2.0M input tokens would cost $4.00 plus output $4.00 = $8.00; the cache saving here is $2.36, but only because 1.4M of 2.0M tokens were reads. A prefix used once pays 1.25x and loses; the break-even is one read per write: 1.25 + 0.05 = 1.30 < 2.00 for two uses [derived, arithmetic only].

Rules:
- Dedup is the provider cache: keep a stable prefix (system prompt, tool definitions, project summary) first and append volatile content last (track-cost section 4.2: neither OpenBot nor Paperclip dedups beyond the provider cache).
- Compaction: threshold 0.8 of context window; give up after 2 ineffective compactions; 120 s timeout (OpenBot `context-compaction.ts:39-43,72`). Pre-expiry compaction at 0.9 of TTL only if TTL >= 1 h and >= 200 000 tokens (`cache-expiry-compaction.ts:1-4`). Config: `compaction.*`.
- Sliding window: not a fixed last-N cut; summarize the head and keep the tail (OpenBot approach, track-cost section 4.1).
- Per-session limits: diff context = stat line + 60k-char diff cap (~15k tokens) with generated files excluded (Coucou, track-cost section 4.3). Tool output stored in the UI in full, sent to the model truncated with a marker [INFERENCE].
- Cache TTL default 5 m; 1 h is opt-in per session because the write costs 2x.

### 8.4 Batching, streaming, early cancel, debounce

- Batch independent tool calls of one round and run them concurrently; never batch across users (BYOK: each user has own key and rate limit; track-cost section 9).
- Stream partial output: `item/delta` events for text; GenUI partial frames (section 7). Persist only on `item/completed` (ADR 0002).
- Early cancel: Task cancellation stops the next round immediately; an in-flight provider request is cancelled through `URLSession` task cancellation, so tokens already generated are billed but no new round starts [INFERENCE: provider billing on aborted streams is not verified; validate by aborting a streamed call and comparing the usage record].
- Debounce the composer 300 ms to prevent double submit; it saves no tokens (track-cost section 9).
- Immediate stop: Cancel button and `Esc`; stop reason `user_cancel` always lands in the ledger.

### 8.5 BYOK vs managed pool, quotas, overage, economy mode

- BYOK is the default for all plans; the provider bills the user, our meter is a shadow meter (track-cost section 11). Managed pool is gated on a provider partner agreement because Anthropic commercial terms D.4 bar resale (track-business S6) and OpenAI business terms 3.1 bar reselling account access (S11).
- Plans (track-business section 5): Starter $19, Team $39, Enterprise from $79 per seat. Team managed pool, when the gate opens: $12 per seat per month of pooled credit, no rollover; overage at list price plus 15 percent; alerts at 75, 90, 100 percent; admin hard cap. These prices are track-business proposals, not provider facts, and are not hardcoded in locale files.
- Quotas: per-user daily token hard stop and per-workspace pool; warn 80 percent, hard stop 100 percent (Paperclip `budgets.ts`). `economy.warnPercent = 80`, `hardStopPercent = 100`.
- Economy mode (`economy.mode`: auto | on | off): when on, routing drops one tier (Sonnet to Haiku), rounds default to 10 [INFERENCE: value not sourced], cache TTL stays 5 m, escalation disabled. Auto turns it on at 90 percent of pool or plan window. Per-model remaining quota is not exposed by any reversed tool (track-cost section 6, section 14); Codex exposes `usedPercent` / `resetsAt` only for its own account.

### 8.6 Measurement

- Per model call: `usage_events` row with four token buckets, `cost_micro`, `price_table_version`, `usage_kind`, `fallback`, `price_known`. Per turn: sum, plus rounds and stop reason. Per session: sum over turns. Per tool call: attribute the following model call's input growth is **not** measured; only tool duration and output size are recorded [INFERENCE].
- Dashboard (M7): cost by day, by model, by usage kind, cache hit ratio = cacheRead / (cacheRead + uncached + cacheWrite), p50/p95 rounds per turn, stop-reason histogram, estimate-vs-actual error.
- Audit: `audit_events` for approvals, limit changes (`/rounds`, `/budget`), key use, with workspace id and actor.
- Trust rule: provider-reported dollars only when basis is `known` (`UsageEvent.resolveCost`, tested); managed or unknown basis uses the derived value.
- Money: int64 micro-USD, negative rejected (`Money.swift`, C8). [SUPERSEDED] Paperclip integer cents as the storage unit.

### 8.7 Benchmarks

| Quantity | Status | Evidence |
|---|---|---|
| Claude `--max-turns 1` stop behavior and cost of a trivial run | [MEASURED] `error_max_turns`, 2 turns reported, $0.00076 | track-chat-b section 8a |
| Cost of the $5.64 example | [MEASURED by unit test], arithmetic on list prices | `CostTests` |
| AgentKit unit tests | [MEASURED] 30 tests, 0 failures, Docker `swift:latest` | see test log in final report |
| Latency p50/p95 per model | **not measured**; no reversed product has it (track-cost section 10) | |
| Tokens per KMP build-fix turn | [INFERENCE] tens of thousands in, thousands out; no per-task distribution exists | track-cost section 10 |
| Success rate per tier, value of Opus | **not measured** | |

Eval harness plan (M7 step 7, launch blocker for the router): N = 50 per tier over four KMP tasks (fix a failing unit test; add a shared expect/actual function; triage a Logcat or Simulator crash; explain a composable). Record wall-clock, input/cached/output tokens, pass@1 and cost. Output p50/p95 and pass@1 per tier. Command shape: `swift run agent-eval --tier haiku-5.5 --n 50 --suite kmp-4` [UNVERIFIED: the executable is not built yet].

### 8.8 Economical defaults for KMP developers

| Parameter | Default | Source |
|---|---|---|
| Rounds read / write | 25 / 80, hard cap 200 | Coucou `agents.ts:238-239`; ADR 0003 |
| Wrap-up | 3 tool-less rounds | Coucou `agents.ts:357` |
| Continue | x1.5 | VS Code `toolCallingLoop.ts:1451` |
| Time limit read / write | 20 / 60 min | Coucou `agents.ts:239-240` |
| Router | Haiku chat; Sonnet code; Opus on ask or confidence < 0.7; Fable explicit | 8.2 |
| Cache | on, 5 m TTL; read 0.05x (5.5) | C1, C2 |
| Compaction | 0.8 window; stop after 2 ineffective | OpenBot |
| Diff context | stat + 60k-char cap | Coucou |
| Budget per turn | none by default; `/budget X` sets it | design |
| Quota | warn 80 percent, stop 100 percent | Paperclip |
| Economy mode | auto at 90 percent | design [INFERENCE] |
| Telemetry | off | ADR 0009 |
| Money | int64 micro-USD, versioned table | C8 |

### Conflicts resolved in this section
- C1 [SUPERSEDED] "cache read 0.1x for 5.5 rows" -> 0.05x Sonnet/Opus 5.5, 0.025x Fable/Mythos, 0.1x default.
- C2 [SUPERSEDED] "worked example without cache write" -> write charged 1.25x (5 m) / 2x (1 h).
- C3 [SUPERSEDED] "Opus $5 / $25" -> Opus 5.5 $4 / $20.
- C5 [SUPERSEDED] "Codex has max_turns" -> none; token and thread bounds.
- C8 [SUPERSEDED] "integer cents as storage" -> int64 micro-USD.
- C9 [SUPERSEDED] "`packages/agent/src/rounds.ts` + pnpm test" -> Swift `RoundPolicy.swift` + `swift test`.

### Open validation items
- Provider API model id strings: UNVERIFIED.
- Escalation threshold 0.7, economy-mode round value 10, estimate formula bias: need the M7 eval harness.
- OpenBot v0.81.1 vs v0.81.3 cost files not diffed: `git diff v0.81.1 v0.81.3 -- <cost files>`.
- Billing of aborted streams: UNVERIFIED.
- OpenAI cache multipliers and price rows: not copied (not verified by track-business).

### Sources used in this section
- track-cost REPORT sections 3-14, sources S1-S9; track-business REPORT section 5, S6, S11, S17, S18
- track-chat-a REPORT section 3, 1.3; track-chat-b REPORT sections 4, 8a; track-ide REPORT section 5
- track-design `mockup-src/app.js` (`/rounds` clamp)
- Code: `packages/agent/**` in this repo (tests run in Docker, `swift:latest` 6.4.3)
- Provider docs: https://platform.claude.com/docs/en/build-with-claude/prompt-caching ; https://developers.openai.com/api/docs/guides/prompt-caching (accessed 2026-12-02 by track-cost)

<!-- section complete -->
