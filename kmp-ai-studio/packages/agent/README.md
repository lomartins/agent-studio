# AgentKit

Provider-agnostic agent loop, round counter, stop reasons, cost ledger and config resolution for KMP AI Studio. Foundation-only Swift; builds on Linux and macOS. See ADR 0003 (loop and round limit) and ADR 0009 (cost).

## Files

| File | Purpose |
|---|---|
| `Sources/AgentKit/RoundPolicy.swift` | `defaultMaxRounds = 25`, `defaultMaxRoundsWrite = 80`, `hardCap = 200`, `wrapUpRounds = 3`, `continueMultiplier = 1.5`, `clamp`, `continued()` |
| `StopReason.swift` | completed, max_rounds, max_budget, timeout, user_cancel, error |
| `AgentEvent.swift` | thread/started, turn/started, item/started, item/delta, item/completed, turn/completed, approval/requested |
| `AgentLoop.swift` | actor; `ModelProvider` + `ToolExecutor` protocols; budget, timeout, cancel, wrap-up |
| `Config.swift` | session > project > user > default; `/rounds N`, `/budget X` parser |
| `Money.swift`, `PriceTable.swift`, `CostEstimator.swift`, `UsageEvent.swift`, `Usage.swift` | int64 micro-USD, versioned price table (`Resources/price-table.json`), estimate, ledger row |

## Change the default round limit (5 minutes)

1. Edit `RoundPolicy.defaultMaxRounds` in `Sources/AgentKit/RoundPolicy.swift`.
2. Update the assertion in `Tests/AgentKitTests/RoundPolicyTests.swift` (`testDefaultMaxRoundsIs25`).
3. Run the tests (below). Update `config/config.schema.json` `agent.maxRounds.default` and `config/config.example.json`.

## Test

```
docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp -v "$PWD/../..":/w -w /w/packages/agent swift:latest swift test 2>&1 | tail -40
```
Pass criterion: `Executed N tests, with 0 failures`. On macOS: `swift test` in this directory.

## Open items

- `apiModelId` per price row is `null` ([UNVERIFIED]); fill from the provider models endpoint.
- OpenAI price rows are not included until verified.
- Wall-clock timeout is checked between rounds, not inside a provider call; a provider adapter must also honor Task cancellation.
