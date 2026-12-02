# ADR 0003: Agent loop and configurable round limit

## Status
Accepted (W8 synthesis, 2026-12-02).

## Context
- The product needs a user-visible, configurable limit on agent work per user prompt. Without a limit a looping agent spends money unbounded.
- Surveyed products limit in different units (see FINAL-REPORT section 8.1): Claude CLI `--max-turns` and `--max-budget-usd` (Claude Desktop `index.chunk-41sTXhtI.js`@880528), Paperclip `--max-turns` default 1000 (`packages/adapters/claude-local/src/ui/build-config.test.ts:32`), Coucou `turnLimit` write 80 / read 25 (`brain/src/agents.ts:239-240`), VS Code `chat.agent.maxRequests` default 50 (`chat.shared.contribution.ts:3115-3121`) with Continue = limit x 3/2 capped at 200 (`toolCallingLoop.ts:1446-1455`). OpenBot has no round limit (track-chat-a section 1.3). Codex has no turn limit and bounds by token budget and thread depth (`core/src/config/mod.rs:1323,1432`, conflict C5).
- Decision C9: the implementation path is Swift (ADR 0001), not the TypeScript `packages/agent/src/rounds.ts` proposed in track-cost.

## Decision
1. Definitions. A **turn** is one user prompt up to the final answer. A **round** is one model call plus the tool calls that call requested.
2. The limit counts rounds. The counter lives in `RoundPolicy` / `RoundCounter` and is incremented in `AgentLoop.run` after the model call and its tool calls finish (`packages/agent/Sources/AgentKit/RoundPolicy.swift`, `AgentLoop.swift`).
3. Constants: `RoundPolicy.defaultMaxRounds = 25` (chat/read), `defaultMaxRoundsWrite = 80`, `hardCap = 200`, `wrapUpRounds = 3`, `continueMultiplier = 1.5`.
4. Stop reasons (closed set): `completed`, `max_rounds`, `max_budget`, `timeout`, `user_cancel`, `error`. Every turn ends with exactly one `turn/completed{stopReason, usage, rounds}` event.
5. At the limit the loop does not cut the model off. It runs up to 3 wrap-up model calls with tools disabled and a fixed summary prompt, then ends with `max_rounds`. Tool calls returned during wrap-up are never executed.
6. Continue: UI offers "Continue" which sets `max = min(ceil(max x 1.5), min(200, adminCeiling))`. Same factor as VS Code.
7. Config precedence, high to low: session (`/rounds N`, `/budget X`) > project `.kmp-ai-studio/config.json` > user `config.json` > built-in default. Result clamped to `[1, min(200, adminCeiling)]`.
8. Parallel guards, first one wins: `maxRounds`, `maxBudget` (micro-USD, checked after each model call), `timeoutSeconds` (read 1200, write 3600; checked between rounds), user cancel (Swift `Task` cancellation).
9. Provider-delegated mode (e.g. `claude -p`): pass `--max-turns` as a second guard, but count rounds from stream events in our own counter [INFERENCE: not yet exercised, see M2 step 8].
10. Tool approvals fail closed: no handler or 115 s timeout means deny.
11. Event vocabulary is Codex/AHP style: `thread/started`, `turn/started`, `item/started`, `item/delta`, `item/completed`, `turn/completed`, `approval/requested`.

## Considered alternatives
- Count tool calls (VS Code). Rejected: a single round can fan out into many parallel tool calls, so cost per unit varies more than per round.
- Count tokens only (Codex). Kept as the budget guard, not the user-facing knob; users reason about "how many steps".
- Default 1000 (Paperclip). Rejected: no economic brake. A 25-round default is Coucou's read limit (cited) and the mockup default (`track-design/mockup-src/app.js:16`, per decisions.md).
- Hard stop with no wrap-up. Rejected: user receives no state summary, and the next Continue loses context. Coucou does a +3-turn report recovery after `error_max_turns` (track-chat-b section 4), which this mirrors.

## Consequences
- Pro: one counter across providers; limit is testable without network (`AgentLoopTests` use a fake provider).
- Con: wrap-up costs up to 3 extra model calls without tools; they are logged with `usage_kind = wrap_up`.
- Con: timeout is checked between rounds; an adapter must propagate cancellation inside a long provider call.
- Validation items: calibrate the default 25 and the 0.7 escalation threshold with the M7 eval harness; no source measures how many rounds typical KMP tasks need.

## Links to code and sources
- `packages/agent/Sources/AgentKit/{RoundPolicy,AgentLoop,Config,StopReason,AgentEvent}.swift`
- `packages/agent/Tests/AgentKitTests/{RoundPolicyTests,AgentLoopTests,ConfigTests}.swift`
- `config/config.schema.json`, specs `M2-agents-configurable-rounds.md`
- track-chat-a REPORT section 3; track-chat-b REPORT section 4; track-ide REPORT section 5; track-design `mockup-src/app.js` (`/rounds` clamp 1..200)
