import Foundation

/// Five-bucket token record (OpenBot usage-collection.ts normalized shape; track-cost REPORT section 5.1).
public struct TokenUsage: Codable, Equatable, Sendable {
    public var uncachedInput: Int
    public var cachedInput: Int      // cache read
    public var cacheCreation: Int    // cache write
    public var output: Int
    public static let zero = TokenUsage()
    public init(uncachedInput: Int = 0, cachedInput: Int = 0, cacheCreation: Int = 0, output: Int = 0) {
        self.uncachedInput = uncachedInput; self.cachedInput = cachedInput
        self.cacheCreation = cacheCreation; self.output = output
    }
    public static func + (a: TokenUsage, b: TokenUsage) -> TokenUsage {
        TokenUsage(uncachedInput: a.uncachedInput + b.uncachedInput, cachedInput: a.cachedInput + b.cachedInput,
                   cacheCreation: a.cacheCreation + b.cacheCreation, output: a.output + b.output)
    }
}

public enum CacheTTL: String, Codable, Sendable { case fiveMinutes = "5m", oneHour = "1h" }

/// Provider cost basis. Provider-reported dollars are trusted only when known and not managed
/// (OpenBot usage-collection.ts:82).
public enum CostBasis: String, Codable, Sendable { case known, unknown, managed }

/// What produced the usage (Paperclip usageKind enum + `main`/`wrap_up` added by us).
public enum UsageKind: String, Codable, Sendable {
    case main
    case wrapUp = "wrap_up"
    case decision
    case fastResponse = "fast_response"
    case promptInjection = "prompt_injection"
    case responsibilitySummary = "responsibility_summary"
}
