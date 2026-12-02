import Foundation

public enum TaskKind: String, Sendable { case chat, code }
public enum CacheState: Sendable, Equatable {
    /// Prefix not cached: input is written to the cache once (5-minute or 1-hour tier).
    case cold(CacheTTL)
    /// Prefix cached: `readFraction` (0...1) of input tokens are cache reads, the rest uncached.
    case warm(readFraction: Double)
    case disabled
}

/// Pre-run estimate, track-cost REPORT section 7:
/// estimated = input * inRate * (1 + writeSurcharge) + expectedOutput * outRate,
/// expectedOutput = 2x prompt for code, 0.5x for chat. Heuristic: log estimate AND realized cost to measure bias.
public struct CostEstimator: Sendable {
    public let table: PriceTable
    public init(table: PriceTable) { self.table = table }

    public func expectedOutputTokens(inputTokens: Int, kind: TaskKind) -> Int {
        kind == .code ? inputTokens * 2 : inputTokens / 2
    }

    /// Single model call.
    public func estimate(model: String, inputTokens: Int, kind: TaskKind, cache: CacheState = .cold(.fiveMinutes)) -> MicroUSD? {
        let out = expectedOutputTokens(inputTokens: inputTokens, kind: kind)
        var u = TokenUsage(output: out)
        var ttl = CacheTTL.fiveMinutes
        switch cache {
        case .disabled: u.uncachedInput = inputTokens
        case .cold(let t): u.cacheCreation = inputTokens; ttl = t
        case .warm(let f):
            let read = Int(Double(inputTokens) * min(1, max(0, f)))
            u.cachedInput = read; u.uncachedInput = inputTokens - read
        }
        return table.cost(model: model, usage: u, cacheTTL: ttl)
    }

    /// Upper bound for a whole run (chat-a section 3): rounds * (avgIn * pIn + avgOut * pOut), no cache discount.
    public func estimateRun(model: String, rounds: Int, avgInputTokens: Int, avgOutputTokens: Int) -> MicroUSD? {
        guard let one = table.cost(model: model, usage: TokenUsage(uncachedInput: avgInputTokens, output: avgOutputTokens)) else { return nil }
        return MicroUSD(clamping: one.micros * Int64(max(0, rounds)))
    }
}
