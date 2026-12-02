# from-track-cost (W6: routing, cache, quotas, metering)

## Key findings
- Anthropic cache-read multiplier is tiered: 0.1x default, 0.05x for Opus/Sonnet 5.5, 0.025x Fable/Mythos 5.2/5.1 (S4). track-business should adopt 0.05x for 5.5 models, not 0.1x.
- Cache WRITE is not free: 1.25x (5-min TTL tier) and 2x (1-hour tier) on both Anthropic and OpenAI (S4, S5). track-business worked example omitted this.
- OpenAI cache read 0.1x, write 1.25x, automatic and default-on; retention up to 24h but tokens still count against TPM limits (S5).
- Anthropic cache TTL 5 min default, 1h at 2x; TTL starts at request start, so a 4-min stream leaves ~1 min to reuse the prefix (S4).
- OpenBot compaction: 0.8 of context window, stops after 2 ineffective/2 failed, 120 s timeout, 4 chars/token estimate (S1 context-compaction.ts:37-45).
- OpenBot pre-cache-expiry compaction fires only when TTL>=1h AND >=200k tokens, at 0.9 TTL (S1 cache-expiry-compaction.ts).
- OpenBot canonical usage record = {uncachedInput, cachedInput, cacheCreation, output, reportedCost}; trusts provider cost only when costBasis not unknown/managed (S1 usage-collection.ts:82).
- Paperclip cost-event schema (MIT) is the strongest reuse candidate: integer costCents + versioned pricingProvenance + usageKind enum (S2 validators/cost.ts, accounting.ts).
- Coucou reads plan windows live via Codex JSON-RPC account/rateLimits/read and Claude statusline rate_limits (usedPercent + resetsAt) (S3).
- Coucou turn budget: 25 read / 80 write turns, 20/60 min, recovery = ask report once more with +3 turns after error_max_turns (S3 agents.ts:238-239,357).

## Decisions (proposed to synthesis)
- Money = integer micro-USD (adopt track-business) BUT keep Paperclip exactCents semantics (no negatives, normalize); store as int64 micros with versioned rate table.
- Cache-read multiplier for 5.5 models = 0.05x; cache-write always charged (1.25x default tier).
- Smart routing: Haiku-class by default, Sonnet-class for code gen/debug, Opus-class only on explicit ask or low-confidence escalation. Escalation threshold (confidence < 0.7) is a DESIGN param, calibrate with eval harness.
- Round limit default 25 (Coucou read=25), write-mode 80; own counter in packages/agent, provider --max-turns as second guard.
- Log a usageKind per cheap classifier call (Paperclip pattern) so routing overhead is auditable.

## Terms
- Cache read / cache write / cache creation: three distinct token buckets with distinct multipliers; must be metered separately.
- Micro-USD: 1 USD = 1,000,000 micro-units (integer). Paperclip uses cents; pick one (synthesis: prefer micro-USD for per-token sub-cent precision).
- usageKind: Paperclip enum {decision, fast_response, prompt_injection, responsibility_summary} tagging what kind of call produced a cost event.
- usedPercent / resetsAt: provider plan-window fields surfaced to the UI (economy mode gauge).

## Open questions for other tracks
- track-business: confirm escalation threshold calibration once benchmark data exists; adopt 0.05x cache-read and cache-write multipliers.
- track-chat-b: does Claude Code JSON expose per-message latency (p50/p95)? No reverse-engineering found a latency field; only total_cost_usd + token buckets.
- track-design: economy mode UI should show usedPercent + resetsAt + cost/message live (I have the data model, not the visual).
- track-ide: is there a VSCode-side token/cost telemetry we can mirror for the dashboard? Not evaluated here.

## Contradictions
- track-business price table vs my S4 cache columns: S4 cache-read 0.05x supersedes the 0.1x default for 5.5 models. Flagged [SUPERSEDED] for the 5.5 rows only.
- track-chat-a says OpenBot has no round cap (correct); my report confirms the only real round caps live in Coucou (25/80) and Claude Code --max-turns, not in OpenBot.
