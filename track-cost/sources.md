# track-cost — sources.md

All sources accessed 2026-12-02 unless noted. Commits are the exact HEAD read during this run.

## Primary code (local clones, read directly)

- S1 — OpenBot. `~/labs/openbot`, HEAD `0d2cf1e6657d77f4abcae20c70c7602d7310b66c`
  (`0d2cf1e` "release: prepare v0.81.1 (#18562)", 2026-11-28). License: PolyForm
  Noncommercial 1.0.0. Language: TypeScript (Node, Effect). Relevant files read:
  `src/backend/agent/context-compaction.ts`,
  `src/backend/agent/cache-expiry-compaction.ts`,
  `src/backend/agent/usage-collection.ts`,
  `src/backend/agent/account-usage.ts`,
  `src/backend/agent/turn-lifecycle.ts` (region 1300–1390).
- S2 — Paperclip. `~/research/chat-tools-ux-agents/paperclip`, HEAD
  `0abb7834f71ca09fbb6c3f5214c66315eea18310` (`0abb783` "fix(opencode): attribute
  the memory that fills the sandbox before an OOM kill (#23391)", 2026-12-01).
  License: MIT. Language: TypeScript (Zod + Drizzle/Postgres). Files read:
  `packages/shared/src/validators/cost.ts`,
  `packages/shared/src/accounting.ts`,
  `server/src/services/costs.ts` (regions 1–145). Budget policy facts re-used from
  track-chat-a (see S9).
- S3 — Coucou. `~/labs/coucou-src`, HEAD `f374e781e21d2d5f06b79df843288be54ceddb22`
  (`f374e781` "Pill opens on hover on Hyprland…", 2026-12-02). License: MIT for code,
  assets reserved (`LICENSE-ASSETS.md`). Language: Swift (app) + TypeScript (brain).
  Files read: `brain/src/agents.ts` (regions 200–379),
  `brain/src/cloud-core.ts` (region 130–185),
  `NotchBuddy/Sources/App/CodexPlanGauge.swift`,
  `NotchBuddy/Sources/App/ClaudePlanCardView.swift`.

## Provider docs (live web, accessed 2026-12-02)

- S4 — Anthropic prompt caching (pricing, TTL, multipliers):
  https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- S5 — OpenAI prompt caching (multipliers, minimum length, retention):
  https://developers.openai.com/api/docs/guides/prompt-caching
- S6 — OpenAI API pricing (flagship model cache rows):
  https://developers.openai.com/api/docs/pricing (via search snippet only; full page not extracted)

## Cross-track references (not re-verified here, cited as such)

- S7 — Claude Code JSON usage fields (live probe): track-chat-b/REPORT.md — `claude -p
  --max-turns 1 --max-budget-usd 0.10 --output-format json` returned `total_cost_usd`,
  `usage.cache_creation_input_tokens`, `usage.cache_read_input_tokens`, `num_turns`,
  `subtype: error_max_turns`. Cross-checked against S3 `usageOf()` which parses the same keys.
- S8 — Model price list, plan seats, BYOK decision: track-business/REPORT.md (its S4 list
  prices; superseded in part by S4 cache columns — see REPORT §2).
- S9 — OpenBot compaction + Paperclip budget policies (warn 80 %, hard stop, scopes):
  track-chat-a/REPORT.md. Verified against S1 and S2 files here where cited.

## Notes

- Local OpenBot HEAD is `v0.81.1` (0d2cf1e). track-chat-a pinned `v0.81.3` (d423a107).
  The compaction/usage files read here are from 0.81.1; synthesis should diff the two
  tags for the cost-relevant files before treating them as identical.
