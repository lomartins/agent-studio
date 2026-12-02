# M2: Agents with a configurable round limit

**Depends on:** none (AgentKit is standalone); ADR 0003

**Files touched:**
- `packages/agent/Sources/AgentKit/RoundPolicy.swift`
- `packages/agent/Sources/AgentKit/AgentLoop.swift`
- `packages/agent/Sources/AgentKit/Config.swift`
- `packages/agent/Tests/AgentKitTests/*.swift`
- `config/config.schema.json`
- `config/config.example.json`

**Estimated effort:** 2 days (package exists; wiring into the app is the remaining work)

## Goal
A user prompt runs at most N rounds (default 25), can be cancelled, wraps up for up to 3 tool-less rounds at the limit, and offers Continue (x1.5, cap 200).

## Prerequisites
Docker with image `swift:latest` (Swift 6.4.3). Repo at `kmp-ai-studio/`. Read ADR 0003.

## Steps
1. Run the existing tests from `kmp-ai-studio/`: `docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp -v "$PWD":/w -w /w/packages/agent swift:latest swift test 2>&1 | tail -40`. Expect `Executed 30 tests, with 0 failures`.
2. Open `packages/agent/Sources/AgentKit/RoundPolicy.swift`; confirm `defaultMaxRounds = 25`, `defaultMaxRoundsWrite = 80`, `hardCap = 200`, `wrapUpRounds = 3`, `continueMultiplier = 1.5`.
3. Open `AgentLoop.swift`; find the `rounds` counter. It increments after the model call and its tool calls complete. Do not move it.
4. Implement a `ModelProvider` adapter for your provider in the app target (not in AgentKit): `func complete(_ request: ModelRequest) async throws -> ModelResponse` (see `AgentLoop.swift`). Set a URLRequest timeout (AgentKit only checks timeouts between rounds).
5. Implement `ToolExecutor` for the app tools. Return an error result instead of throwing for tool failures so the loop continues.
6. Bind the composer: a message starting with `/rounds N` is parsed with `SessionCommand.parse(_:)` and stored via `AgentConfigLayer.applying(_:)` as a session override; `/budget X` likewise. Verify with `ConfigTests`.
7. UI: show `used/max` from `RoundCounter.fraction`, a Cancel button that cancels the Swift `Task` running `AgentLoop.run`, and on `turn/completed` with `max_rounds` a Continue button calling `RoundPolicy.continued()`.
8. Provider-delegated mode (`claude -p`): pass `--max-turns` as an outer guard and count rounds from stream events. [INFERENCE] The CLI reported `num_turns: 2` for `--max-turns 1` (track-chat-b section 8a), so do not equate its count with ours. Validation: run `claude -p "say hi" --max-turns 1 --output-format json` and record `num_turns`.
9. Add the layered config files (`~/Library/Application Support/KMPAIStudio/config.json`, `<project>/.kmp-ai-studio/config.json`) and validate against `config/config.schema.json` with any 2020-12 validator.
10. Re-run step 1. Delete `packages/agent/.build`.

## Expected result
Tests pass; in the app, `/rounds 3` makes a looping fake provider stop after 3 rounds plus wrap-up, with `stopReason = max_rounds` in the usage ledger.

## Troubleshooting
- `swift test` cannot find Resources: check `resources: [.process("Resources")]` in `Package.swift`.
- Cancel does nothing: the provider adapter must call `try Task.checkCancellation()` or use cancellable URLSession async calls.
- Round count off by one: the wrap-up rounds are not counted in `rounds`; they are reported separately.

## Definition of Done
- `swift test` prints `Executed N tests, with 0 failures`
- `RoundPolicyTests.testDefaultMaxRoundsIs25` passes
- Cancel, budget stop, timeout and wrap-up tests pass
- Config validates against the schema
