import Foundation

/// Non-negative integer money, 1 USD = 1_000_000 micro-USD (decision C8; Paperclip exactCents semantics: no negatives).
public struct MicroUSD: Hashable, Comparable, Codable, Sendable, CustomStringConvertible {
    public let micros: Int64
    public static let zero = MicroUSD(clamping: 0)

    /// Fails on negative input (rejected, never normalized silently).
    public init?(micros: Int64) {
        guard micros >= 0 else { return nil }
        self.micros = micros
    }
    public init(clamping value: Int64) { self.micros = max(0, value) }

    /// Parses a decimal USD string such as "5", "5.64", "$0.0016" (max 6 fraction digits).
    public init?(usd text: String) {
        var s = text.trimmingCharacters(in: .whitespaces)
        if s.hasPrefix("$") { s.removeFirst() }
        let parts = s.split(separator: ".", maxSplits: 1, omittingEmptySubsequences: false).map(String.init)
        guard !parts.isEmpty, parts.count <= 2 else { return nil }
        let whole = parts[0], frac = parts.count == 2 ? parts[1] : ""
        guard !(whole.isEmpty && frac.isEmpty), whole.count <= 12, frac.count <= 6 else { return nil }
        guard whole.allSatisfy({ $0.isASCII && $0.isNumber }), frac.allSatisfy({ $0.isASCII && $0.isNumber }) else { return nil }
        let padded = frac + String(repeating: "0", count: 6 - frac.count)
        guard let w = Int64(whole.isEmpty ? "0" : whole), let f = Int64(padded) else { return nil }
        self.micros = w * 1_000_000 + f
    }

    public static func + (a: MicroUSD, b: MicroUSD) -> MicroUSD { MicroUSD(clamping: a.micros &+ b.micros) }
    public static func < (a: MicroUSD, b: MicroUSD) -> Bool { a.micros < b.micros }

    /// "5.64", "0.0016": at least 2 fraction digits, trailing zeros trimmed beyond that.
    public var usdString: String {
        let whole = micros / 1_000_000, frac = micros % 1_000_000
        var f = String(frac)
        f = String(repeating: "0", count: 6 - f.count) + f
        while f.count > 2 && f.hasSuffix("0") { f.removeLast() }
        return "\(whole).\(f)"
    }
    public var description: String { "$" + usdString }

    public init(from decoder: Decoder) throws {
        let v = try decoder.singleValueContainer().decode(Int64.self)
        guard v >= 0 else { throw DecodingError.dataCorrupted(.init(codingPath: decoder.codingPath, debugDescription: "negative micro-USD")) }
        self.micros = v
    }
    public func encode(to encoder: Encoder) throws {
        var c = encoder.singleValueContainer()
        try c.encode(micros)
    }
}
