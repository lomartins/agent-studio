# Audit: business + cost + agent loop (v1 -> v2)

Date: 2026-12-02. Repo paths are relative to the repo root. Live URLs accessed 2026-12-02.
Evidence tags: `[LIVE]` fetched today, `[REPO]` read in repo, `[INFERENCE]` with validation, `[UNVERIFIED]`.
Limits of this audit: not every v1 file was re-read line by line; some reads were truncated, so line numbers marked (~) are approximate. No live check of Cursor's current plan prices was completed (only its docs snippets).

## 0. Verdict in five lines
1. v1's price arithmetic is correct (recomputed below). The weakness is the model, not the math: a $19/$39/$79 per-seat BYOK/managed-pool product is NOT competitive with what KMP developers already get in Dec 2026 (JetBrains AI Pro $100/yr incl. Claude Agent/Codex/Gemini; Android Studio agent free + BYOK; Copilot $10; ACP lets any IDE host any agent).
2. The "resell managed-pool credit" path is contractually blocked for Claude Code/Agent SDK flows (Anthropic: customers may not "pay for, resell, or intermediate Claude usage on their end users' behalf") [LIVE]. v1 gated it behind `MANAGED_POOL`, which is right, but it still anchors the revenue model on it.
3. The better model is: host the user's existing agents (Claude Code CLI, Codex app-server, Copilot CLI ACP, Gemini CLI) unmodified + BYOK/local, charge flat or open-core. ToS is workable ONLY via unmodified binaries or API keys; consumer-subscription OAuth in own harness is not.
4. v1's 25/80-round hard counter is a reasonable default but is not market-differentiating: VS Code Copilot uses `chat.agent.maxRequests` default 25 [LIVE]; Claude Code `--max-turns` has no default limit and `--max-budget-usd` exists [LIVE]. Budget in money is the better primary guard.
5. Evidence base is thin as expected (business track: 10 calls, cost track: 5 calls). Many "competitor" facts are single-fetch.

## 1. Scorecard vs brief items
Depth 0 none, 1 mention, 2 reasoned with sources, 3 reasoned + verified/implemented. Evidence quality: A primary live/code, B secondary, C inference.

| Brief item | Covered | Depth | Evidence | Note |
|---|---|---|---|---|
| Plans map (limits/seats/SSO/audit/retention) | yes | 2 | A (S17-S22 live re-verified) | Claude Team/Ent, ChatGPT Business, Copilot Business/Ent covered; Cursor, JetBrains AI, Android Studio/Gemini, Windsurf absent from the plan map (`synth/sections/04-business.md:15` table has Anthropic API rows only for APIs). |
| Per-seat vs per-token vs credits | yes | 2 | A/B | Copilot credits ($0.01 each) captured. Cursor usage-pool model and JetBrains credit model not compared. |
| Resale margins | partial | 1 | C | Margin check is one Sonnet/Opus/Fable cost over $39 only (`04-business.md:77`). No gross-margin after payment fees, support, infra, no heavy-user tail. |
| BYOK vs managed | yes | 2 | B | ADR 0007 decides BYOK default. No test of whether BYOK at $19-79 is paid-for value (see section 6). |
| 3 plans | yes | 2 | C | Starter $19 / Team $39 annual ($45 monthly) / Enterprise from $79 (`kmp-ai-studio/docs/business-plans.md`). Price points justified by competitor anchoring, not willingness-to-pay. |
| Billing/metering/admin | yes | 2 | A (code) | int64 micro-USD, versioned price table (`packages/agent/Sources/AgentKit/Money.swift`, `Resources/price-table.json`). Tests pass (see section 2.5). Server-side metering/admin not built. |
| ToS risks | partial | 1 | B | v1 flags Copilot resale `[UNVERIFIED]` (V7). Does not cite Anthropic's Claude Code legal page, which directly governs this product. Closed in section 6. |
| Routing | yes | 1 | C | Rule-based by task kind; confidence <0.7 escalation labelled [INFERENCE]; no reversed tool implements it (`track-cost/REPORT.md` section 8). No eval data. |
| Caching | yes | 3 | A | Write 1.25x/2x, read 0.05x etc. re-verified live (C1/C2). Best part of v1. |
| Compaction | weak | 1 | B | Only mentioned. Market now has agent-callable compaction and auto-compact thresholds (Codex issue refs [LIVE-ish], e.g. openai/codex#21777). |
| Batching/streaming/cancel | partial | 1-2 | A (code) | Cancel handled in `AgentLoop.swift` (`CancellationError` -> `.userCancel`). Batch API discount not costed. |
| Quotas | yes | 2 | C | alerts 75/90/100%, hard stop at admin cap (`business-plans.md`). |
| Measurement | partial | 1 | C | Brief asked for p50/p95; v1 reports "latency/success telemetry absent" in all reversed tools (`track-cost/REPORT.md` section 1) and provides no measurement. |
| Benchmarks p50/p95 | no | 0 | - | None measured. |
| Economical defaults | yes | 2 | C | Haiku short edits, Sonnet coding, Opus on low confidence. 25/80 rounds. |

## 2. Errors and contradictions

### 2.1 Recomputed worked cost examples (workload: 2.0M input, 70% cache hit -> 1.4M read, 0.6M uncached written once, 0.4M output)
Formula: write = 0.6 x in x 1.25; read = 1.4 x in x readMult; out = 0.4 x outPrice.

| Model | write | read | output | total | v1 says | match | % of $39 | v1 % |
|---|---|---|---|---|---|---|---|---|
| Haiku 5.5 ($0.10/$0.50, read 0.1x) | 0.6x0.10x1.25 = 0.075 | 1.4x0.01 = 0.014 | 0.4x0.50 = 0.20 | 0.289 | $0.289 | yes | 0.74% | - |
| Sonnet 5.5 ($2/$10, read 0.05x) | 0.6x2x1.25 = 1.50 | 1.4x0.10 = 0.14 | 0.4x10 = 4.00 | 5.64 | $5.64 | yes | 14.46% | 14% ok |
| Opus 5.5 ($4/$20, 0.05x) | 3.00 | 1.4x0.20 = 0.28 | 8.00 | 11.28 | $11.28 | yes | 28.92% | 29% ok |
| Fable 5.2 ($8/$40, 0.025x) | 6.00 | 1.4x0.20 = 0.28 | 16.00 | 22.28 | $22.28 | yes | 57.13% | 57% ok |

Evidence: `synth/sections/04-business.md:70-73,77`; `kmp-ai-studio/docs/business-plans.md:44-47`; computed by script today. Test expectation `CostTests.testSonnet55Example` = 5_640_000 micro-USD matches (section 2.5).
Mismatches found in the arithmetic: none. Superseded values ($5.34, $10.68, $0.27, $21.08) are correctly marked [SUPERSEDED] at `04-business.md:75`; verify no residue (grep of `business-plans.md`, ADR 0009, M3, M7 and `findings.json` showed only corrected figures).

### 2.2 Arithmetic is right, assumptions are weak (severity: High)
- The workload (2.0M input + 0.4M output per seat per month) is tiny for agentic use. A single multi-round coding run re-sends context every round; Claude Code docs describe sessions "chain dozens of tool calls across many turns" [LIVE https://code.claude.com/docs/en/agent-sdk/agent-loop]. 0.4M output tokens/month = ~13k/day. [INFERENCE] Real heavy users exceed this by 10-50x; validate with Claude Code `ResultMessage` token usage on a real kotlinconf-app session.
- Margin is computed against list price with no discount, 100% adoption of a model, no payment fees, no support or infra cost, and ignores that Team managed credit is only $12/seat/mo (`business-plans.md`): Sonnet's $5.64 fits; Opus $11.28 barely; Fable $22.28 exceeds the $12 credit by $10.28 per seat per month before overage (overage at list +15% pushes it to the user). Fix: state the plan promise as credit-in-dollars and show the sensitivity table (usage x 1/2/5/10).
- "Opus when confidence <0.7 or >3 files" (`business-plans.md:51`) is tagged [INFERENCE] and unvalidated. A router that escalates to Opus 5.5 (2x Sonnet price) pushes margin down on exactly the hard tasks. Severity Medium.

### 2.3 Contradictions / stale items
| # | Location | Issue | Sev | Fix |
|---|---|---|---|---|
| 1 | `track-cost/REPORT.md` (round-limit design; path `packages/agent/src/rounds.ts`) vs code `packages/agent/Sources/AgentKit/RoundPolicy.swift` | TypeScript path superseded by Swift (C9). Report still carries the old path. | Low | Add [SUPERSEDED] banner at the design section. |
| 2 | `kmp-ai-studio/config/config.schema.json` `timeoutSeconds` default 120 vs `timeoutSecondsRead` 1200 / `timeoutSecondsWrite` 3600 | Three timeouts with unclear precedence. | Low-Med | Document precedence in ADR 0003 or M2. |
| 3 | `track-business` REPORT has 0 URLs; evidence lives in `sources.md` | Report claims not traceable inline. | Med | Inline URL + date per claim before it drives a decision. |
| 4 | `Resources/price-table.json` Haiku `apiModelId` null | Pricing keyed by internal key; actual API id `[UNVERIFIED]`. M7 troubleshooting: missing key => `cost_micro = 0`, `price_known = 0` (silently zero cost). | Med | Fail closed in budget enforcement when `price_known = 0`. |
| 5 | OpenAI price rows (S22) unmapped to model names | Rows exist, names unmapped (V6). | Med | Map or drop OpenAI from price table. |
| 6 | C5: "Codex has no round limit" | Plausible and cited to `codex-rs core/src/config/mod.rs:1323,1432` [REPO per v1]; I did not re-open that source. Codex bounds by token/rollout budget and `agent_max_threads`/`agent_max_depth`. | Info | [UNVERIFIED] by me. |
| 7 | Coucou limits (25/80 rounds, 20/60 min) | Reverse-engineered from one private-ish app (`brain/src/agents.ts:238-239`); the same 25 equals VS Code Copilot default (below), so it is a convention, not a derived optimum. | Low | Say so in ADR 0003. |

### 2.4 Live check: pricing facts
- Cache multipliers (C1/C2): v1 recorded as re-verified on https://platform.claude.com/docs/en/about-claude/pricing (2026-12-02). I fetched the same page today (result stored in the session, not reproduced here); I did not re-diff every row. Treat as [LIVE per v1 S18, re-fetched, not re-diffed].
- JetBrains: AI Free $0 (3 credits, unlimited completion, not for Android Studio); AI Pro $100/user/year, 10 credits; AI Ultimate $300/user/year, 35 credits; agents listed: Junie, Claude Agent, Codex, Gemini; "Connect your own AI providers and agents" with Cursor, Codex, GitHub Copilot via ACP [LIVE https://www.jetbrains.com/ai-ides/buy/, 2026-12-02]. v1 plan map has none of this => HIGH gap.
- Android Studio: built-in agent; Free tier (lightweight Gemini, small context), API key, Google One; "Bring your own API keys" for Anthropic, OpenAI, Google AI Studio or compatible; validates changes in the Android emulator [LIVE https://developer.android.com/gemini-in-android, https://developer.android.com/studio/gemini/overview]. KMP shared-code coverage by that agent is [UNVERIFIED].
- Claude Team/Max/Ultra now include monthly API credits (update 2026-10-07) usable with Agent SDK / `claude -p` via a linked Console key [LIVE https://support.claude.com/en/articles/15036540-use-the-claude-agent-sdk-with-your-claude-plan]. Plan-signed-in usage of SDK and `claude -p` still draws on subscription limits.
- Copilot (S20 per v1, not re-fetched): Pro $10, Pro+ $39, Max $100; Business $19; Enterprise $39. I did not re-verify today [UNVERIFIED today].

### 2.5 Code check (runtime copy, repo untouched)
`docker run swift:latest swift test` on `runtime/pkg-agent` (copy of `kmp-ai-studio/packages/agent`): **30 tests executed, 0 failures** (CostTests 9, RoundPolicyTests 6, others 15) in 0.066 s; log at `runtime/pkg-agent-test.log`. This confirms the $5.64 example, 1h-write = 2x, and round constants (25/80/200/3/1.5) in code. It does not exercise the live loop against any provider. `AgentLoop.swift` is only checked for cancel/wrap-up behaviour by reading plus unit tests of `RoundCounter`.

## 3. Decision-driving claims that are stale/weak
| Claim | Location | How to verify | Risk |
|---|---|---|---|
| Managed pool can resell provider usage | `business-plans.md`, ADR 0007 | Anthropic legal page: customers "may not pay for, resell, or intermediate Claude usage on their end users' behalf" for Claude Code; API-direct resale requires commercial agreement [LIVE https://code.claude.com/docs/en/legal-and-compliance]. Check Commercial Terms for API resale clause (https://www.anthropic.com/legal/commercial-terms) [UNVERIFIED by me] | High (revenue model) |
| $19/$39/$79 is competitive | `business-plans.md` | Section 6 comparison | High |
| Router "confidence <0.7" | `business-plans.md:51`, M7 | Replay 50 kotlinconf tasks per tier, measure pass rate and cost | Med |
| 70% cache hit | `04-business.md:66` | Measure `cache_read_input_tokens` / total in a real session | Med |
| "No reversed tool bounds by rounds except Coucou" | `track-cost/REPORT.md` section 7 | Done today for products (section 7) | Low now |
| Copilot BYOK/resale unknown | V7 | GitHub Copilot ACP docs now state ACP sessions can run with BYOK provider env vars, no GitHub login [LIVE https://docs.github.com/en/copilot/reference/copilot-cli-reference/acp-server]. Resale still [UNVERIFIED]. | Med |
| Cursor comparison | absent | Cursor pricing is usage-based pooled credits; legacy request plans billed API rate +20% for Max mode [LIVE-snippet https://cursor.com/docs/models-and-pricing]. Plan prices not captured. | Med |

## 4. Gaps vs brief and vs best-in-market
- Competitors missing from plans map: Cursor, JetBrains AI (Air), Android Studio agent, Windsurf, Zed/ACP clients.
- No ToS analysis for "host the user's own agent" path: Anthropic, OpenAI SIWC, Copilot ACP (closed in section 6).
- No measurement: p50/p95 latency, cache hit rate, task success per tier. Brief asked; v1 cost track says no reversed tool had such telemetry.
- Compaction not designed (auto-compact threshold, summary cost). Market: Codex has `model_auto_compact_token_limit`-style behaviour and agent-triggered compaction proposals [LIVE-snippet openai/codex issues #21777/#26783].
- Batch API / flex discounts not costed.
- Budget guard in money: Claude Code `--max-budget-usd` exists (client-side estimate, can overshoot, subagent spend counted) [LIVE https://code.claude.com/docs/en/cli-reference]. v1 has `maxBudgetUsd` default null in schema, i.e. off by default.
- No handling of Fable-class cost warnings at selection time (22.28 vs 5.64 example is 4x).
- Enterprise "from $79" has no cost model (SSO/SCIM/SIEM/retention are engineering cost).

## 5. Keep list (strongest v1 findings)
1. Cache economics: read 0.05x for Sonnet/Opus 5.5, 0.025x Fable, write 1.25x/2x (`synth/decisions.md` C1/C2; live pricing page).
2. Integer micro-USD money type, versioned price table, negative rejection (`Money.swift`, `CostTests`).
3. Worked example $5.64 locked by a unit test (`CostTests.testSonnet55Example`, passes: 30/30).
4. Single round counter in `packages/agent`, hard cap 200, wrap-up 3 rounds, continue x1.5 (`RoundPolicy.swift`, `RoundPolicyTests`).
5. Distinct read/write limits (25/80) and time limits (20/60 min) from a working agent (Coucou `brain/src/agents.ts:238-239`).
6. Recovery call on max-turns instead of dropping the result (`track-cost/REPORT.md` section 7).
7. Corrected superseded numbers are labelled, not silently overwritten (`04-business.md:75`).
8. Cost shown as estimate vs billed distinction (matches Claude Code's "estimates, not billing" docs) [LIVE].
9. Hard stop at admin cap + 75/90/100% alerts (`business-plans.md`).
10. BYOK default; managed pool behind `MANAGED_POOL` build flag until agreements exist (ADR 0007) - right call given section 6.
11. Caveats kept: Copilot resale [UNVERIFIED], OpenAI mapping [UNVERIFIED].
12. Rule-based routing first, no router model for MVP (ADR 0009) - avoids extra call.

## 6. Decision review

### 6.1 Market snapshot (all [LIVE] 2026-12-02 unless noted)
| Product | What KMP dev gets | Price signal |
|---|---|---|
| Android Studio agent | Built-in agent, Gemini free tier, BYOK (Anthropic/OpenAI/Google), emulator validation, Android skills; bring other agents | Free; API key pay-per-token |
| JetBrains AI | Junie, Claude Agent, Codex, Gemini CLI in Air; ACP for Cursor/Copilot/Codex | Free (3 credits), Pro $100/yr, Ultimate $300/yr (not for Android Studio free tier) |
| GitHub Copilot | Agent mode, Copilot CLI with ACP + BYOK | $10 Pro, $19 Business (v1 S20, not re-fetched) |
| Cursor | Usage pool at API list price on Premium+ | plan prices not captured |
| Claude / ChatGPT plans | Claude Code / Codex included in subscription; Max/Ultra/Team include API credits | Team std $20-25, premium $100-125 (v1 S17) |

### 6.2 Is BYOK at $19/$39/$79 per seat competitive?
No, not as a pure per-seat BYOK tool. [INFERENCE from table above; validate by interviewing 5 KMP teams on what they pay today.] Reasons: (a) JetBrains ACP and Android Studio already host multiple agents/BYOK at $0-100/year; (b) a seat fee on top of the developer's own token bill buys only the UI; (c) the differentiator must be KMP-specific workflow (pinned files + rules, iOS/Android preview, read-only review step), which is valuable but small relative to a $39/month recurring price. $19/seat/month is 2.3x JetBrains AI Pro per month ($100/yr = $8.33/mo) and 1.9x Copilot Pro.

### 6.3 Alternative: host existing subscription agents + BYOK/local, flat/open-core
ToS findings:
- Anthropic [LIVE https://code.claude.com/docs/en/legal-and-compliance]: you may run the **unmodified Claude Code binary** in your product; you may not remove/disable its auth methods; you may not pay for, resell or intermediate usage; each end user authenticates with their own API key, subscription credentials, or Bedrock/Vertex/Foundry. "Anthropic does not permit third-party developers to offer Claude.ai login into their own applications, or to route requests through Free, Pro, Max, or Ultra plan credentials on behalf of their users" and developers must not "collect, store, or intermediate Claude.ai credentials". Interpretation: spawn `claude` CLI and let the user log in via Anthropic's flow = allowed; embed Agent SDK with subscription token = not allowed; Agent SDK with user's API key = allowed. Support page also says linked billing (beta) lets customers be billed directly without you holding their key [LIVE https://support.claude.com/en/articles/18467110]. Secondary coverage shows the policy text has changed twice in 2026 (Feb, Oct) [secondary: theregister.com 2026-02-20; autonomee.ai], so pin and re-check at release.
- OpenAI: app-server (JSON-RPC over stdio/ws/unix) is the embedding interface; "App-server authentication has never been permitted for commercial or hosted services"; for commercial/hosted use OpenAI offers Sign in with ChatGPT (SIWC) with partner waitlist and open-source route; plan usage drawn from user's Codex/ChatGPT allowance [LIVE https://developers.openai.com/codex/app-server, https://help.openai.com/en/articles/20001542-using-your-chatgpt-plan-in-partner-tools]. A local desktop tool (macOS app) using app-server auth is in the tolerated "local or open-source" band, but a paid commercial app should apply to SIWC.
- Copilot: CLI ACP server (public preview) supports stdio/port, tool filtering, effort, and BYOK without GitHub login [LIVE https://docs.github.com/en/copilot/reference/copilot-cli-reference/acp-server]. Third-party client commercial terms for Copilot subscription [UNVERIFIED].
- ACP: open protocol (JSON-RPC stdio local, HTTP/WebSocket remote WIP), backed by Zed and JetBrains [LIVE https://agentclientprotocol.com/overview/introduction]. Implementing an ACP client gives access to the agent ecosystem without per-vendor harnesses.
Recommendation: **REVERSE the revenue model, KEEP the engine.** Make ACP client + Claude Code CLI + Codex app-server + Copilot CLI + local/BYOK models the default; keep `packages/agent` as the BYOK/local harness; charge flat per-seat for team features only (rules sync, audit, SSO) or open-core. Never touch subscription tokens.

### 6.4 How market products bound agent runs vs v1 25/80
| Product | Bound | Source |
|---|---|---|
| Claude Code | `--max-turns` (print mode, no limit by default; exits with error), `--max-budget-usd` (estimate, may overshoot, subagents counted) | [LIVE https://code.claude.com/docs/en/cli-reference] |
| VS Code Copilot agent | `chat.agent.maxRequests` default 25 | [LIVE https://code.visualstudio.com/docs/agents/reference/ai-settings] |
| Cursor | older: ask to continue after 25 tool calls (forum, historical) | [LIVE-snippet forum.cursor.com thread 72553]; current behaviour [UNVERIFIED] |
| Codex | token/rollout budget, thread/depth limits (per v1 C5) | [REPO per v1] |
| Copilot CLI / ACP | per-session options at server start (effort, tools) | [LIVE ACP docs] |
| v1 | 25 read / 80 write rounds, hard cap 200, wrap-up 3, continue x1.5, time 20/60 min | `RoundPolicy.swift`, `config.schema.json` |

### 6.5 Decisions
- **ADR 0003 (rounds): KEEP with REVISE.** The 25 default matches Copilot and Coucou. Add a primary dollar budget (`maxBudgetUsd` on by default, e.g. a visible per-run cap), keep rounds as the secondary guard. Hosted agents (Claude/Codex) use their own flags (`--max-turns`, `--max-budget-usd`), so the counter applies only to the BYOK harness. Document precedence of the three timeouts.
- **ADR 0007 (plans + BYOK): REVISE substantially.** Keep BYOK default and `MANAGED_POOL` flag. Replace "seat price on top of BYOK" with: free/open core (chat + agent + rules + iOS/Android preview) and a paid team tier priced against JetBrains AI Pro/Copilot Business (<= ~$10-20/seat) for rules sync, audit, SSO. Drop Enterprise $79 until a cost model exists. Treat managed pool as a partner/linked-billing project, not a margin source.
- **ADR 0009 (cost/perf): KEEP.** Cache math, micro-USD and price table are sound and tested. REVISE: fail closed when `price_known = 0`; add measured cache hit rate and p50/p95 telemetry; add compaction threshold; cost warning when selecting Opus/Fable.

## 7. Ideas to beat the market on price and cost transparency
1. **Pre-run cost envelope**: show min/likely/max dollars before an agent run from the price table x pinned-file tokens x round cap; Claude Code only offers a post hoc client estimate [LIVE "estimates, not billing"].
2. **One ledger across agents**: normalize Claude Code, Codex, Copilot CLI and BYOK usage into micro-USD per conversation and per rule file; show "estimated vs billed" gap.
3. **Rule-level cost attribution**: which pinned files/rules inflate input tokens (unique to the pinned-files design).
4. **Budget as primary stop** with 75/90/100% in-app and a "continue x1.5" button that shows the added dollar cost, not rounds.
5. **Cache-aware warnings**: tell user when a prompt edit invalidates the 5-minute cache (write 1.25x vs read 0.05x makes this the largest controllable cost).
6. **Honest model chooser**: show price per task from the user's own history; mark Fable-class as 4x Sonnet on the reference workload.
7. **Local/free path**: ACP + local models + Android Studio-style free Gemini key so the product is useful at $0 and wins on KMP-specific review/rules/preview.
8. **Publish a benchmark** on kotlinconf-app tasks: cost, rounds, success per model tier, p50/p95. No competitor publishes this per KMP workflow [INFERENCE; validate by searching vendor docs].
9. **Linked billing** (Anthropic beta) so the user pays Anthropic directly without the product holding keys [LIVE support article 18467110].

## Files
- Written: `audit/business-cost.md`
- Created: `runtime/pkg-agent/` (copy), `runtime/pkg-agent-test.log`
