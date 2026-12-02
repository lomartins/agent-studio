import Foundation

/// One ledger row per model call (table `usage_events`, ADR 0002/0009).
public struct UsageEvent: Codable, Equatable, Sendable {
    public var id: String
    public var threadId: String
    public var turnId: String
    public var model: String
    public var usage: TokenUsage
    public var costMicro: MicroUSD
    public var priceTableVersion: String
    public var usageKind: UsageKind
    /// true when this call was a retry on another model/provider after 429/5xx (track-business section 5).
    public var fallback: Bool
    /// false when the model key was not in the price table (cost counted as 0, flagged).
    public var priceKnown: Bool
    public var occurredAtMs: Int64

    enum CodingKeys: String, CodingKey {
        case id, threadId = "thread_id", turnId = "turn_id", model, usage
        case costMicro = "cost_micro", priceTableVersion = "price_table_version"
        case usageKind = "usage_kind", fallback, priceKnown = "price_known", occurredAtMs = "occurred_at_ms"
    }

    public init(id: String, threadId: String, turnId: String, model: String, usage: TokenUsage,
                costMicro: MicroUSD, priceTableVersion: String, usageKind: UsageKind = .main,
                fallback: Bool = false, priceKnown: Bool = true, occurredAtMs: Int64 = 0) {
        self.id = id; self.threadId = threadId; self.turnId = turnId; self.model = model; self.usage = usage
        self.costMicro = costMicro; self.priceTableVersion = priceTableVersion; self.usageKind = usageKind
        self.fallback = fallback; self.priceKnown = priceKnown; self.occurredAtMs = occurredAtMs
    }

    /// Trust rule: provider-reported cost only when basis is `.known`; otherwise derive from tokens.
    public static func resolveCost(reported: MicroUSD?, basis: CostBasis, derived: MicroUSD) -> MicroUSD {
        if basis == .known, let r = reported { return r }
        return derived
    }
}
