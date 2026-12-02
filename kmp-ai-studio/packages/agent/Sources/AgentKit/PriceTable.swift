import Foundation

public struct PriceRow: Codable, Equatable, Sendable {
    public var key: String
    public var displayName: String
    public var provider: String
    /// [UNVERIFIED] no track source lists API model id strings. Validate against the provider models endpoint.
    public var apiModelId: String?
    public var inputMicroPerMTok: Int64
    public var outputMicroPerMTok: Int64
    /// Multipliers in permille of the input price: 50 = 0.05x.
    public var cacheReadPermille: Int64
    public var cacheWrite5mPermille: Int64
    public var cacheWrite1hPermille: Int64
}

/// Versioned rate table. `version` is stored on every UsageEvent so history stays reproducible.
public struct PriceTable: Codable, Equatable, Sendable {
    public var version: String
    public var rows: [PriceRow]

    public init(version: String, rows: [PriceRow]) { self.version = version; self.rows = rows }

    public static func load(from data: Data) throws -> PriceTable {
        try JSONDecoder().decode(PriceTable.self, from: data)
    }

    /// Bundled table (Resources/price-table.json).
    public static func bundled() throws -> PriceTable {
        guard let url = Bundle.module.url(forResource: "price-table", withExtension: "json") else {
            throw CocoaError(.fileNoSuchFile)
        }
        return try load(from: Data(contentsOf: url))
    }

    public func row(for key: String) -> PriceRow? { rows.first { $0.key == key } }

    /// Integer cost. Single division at the end, rounded half up:
    /// (u*pIn*1000 + r*pIn*rp + w*pIn*wp + o*pOut*1000) / (1000 * 1_000_000).
    public func cost(model: String, usage: TokenUsage, cacheTTL: CacheTTL = .fiveMinutes) -> MicroUSD? {
        guard let r = row(for: model) else { return nil }
        let wp = cacheTTL == .fiveMinutes ? r.cacheWrite5mPermille : r.cacheWrite1hPermille
        let num = Int64(usage.uncachedInput) * r.inputMicroPerMTok * 1000
            + Int64(usage.cachedInput) * r.inputMicroPerMTok * r.cacheReadPermille
            + Int64(usage.cacheCreation) * r.inputMicroPerMTok * wp
            + Int64(usage.output) * r.outputMicroPerMTok * 1000
        let den: Int64 = 1000 * 1_000_000
        return MicroUSD(clamping: (num + den / 2) / den)
    }
}
