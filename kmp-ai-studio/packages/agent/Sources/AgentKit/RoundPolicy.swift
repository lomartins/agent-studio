import Foundation

/// Single source of truth for the agent round limit (ADR 0003).
/// A round = one model call plus the tool calls that call requested.
/// Junior change-in-5-minutes: edit `defaultMaxRounds` below, update
/// `RoundPolicyTests.testDefaultMaxRoundsIs25`, run `swift test --filter RoundPolicyTests`.
public struct RoundPolicy: Equatable, Sendable {
    /// Read / chat / explain / log-triage default (Coucou agents.ts:238-239 read = 25).
    public static let defaultMaxRounds = 25
    /// Write / code-generation default (Coucou agents.ts:238-239 write = 80).
    public static let defaultMaxRoundsWrite = 80
    /// Absolute ceiling (VS Code toolCallingLoop.ts:1450-1451 autopilot cap 200).
    public static let hardCap = 200
    /// Extra tool-less rounds allowed to produce a summary at the limit (Coucou agents.ts:357).
    public static let wrapUpRounds = 3
    /// "Continue" multiplier (VS Code toolCallingLoop.ts:1451 `toolCallLimit * 3 / 2`).
    public static let continueMultiplier = 1.5
    /// Wall-clock defaults, seconds (Coucou agents.ts:238-239: 20 min read / 60 min write).
    public static let defaultTimeoutSecondsRead = 20 * 60
    public static let defaultTimeoutSecondsWrite = 60 * 60

    public private(set) var maxRounds: Int
    public let adminCeiling: Int

    /// `maxRounds` is clamped into [1, min(hardCap, adminCeiling)].
    public init(maxRounds: Int = RoundPolicy.defaultMaxRounds, adminCeiling: Int = RoundPolicy.hardCap) {
        let ceiling = RoundPolicy.effectiveCeiling(adminCeiling)
        self.adminCeiling = ceiling
        self.maxRounds = RoundPolicy.clamp(maxRounds, adminCeiling: ceiling)
    }

    public static func effectiveCeiling(_ adminCeiling: Int) -> Int {
        max(1, min(hardCap, adminCeiling))
    }

    /// Clamp to [1, min(200, adminCeiling)].
    public static func clamp(_ n: Int, adminCeiling: Int = RoundPolicy.hardCap) -> Int {
        max(1, min(n, effectiveCeiling(adminCeiling)))
    }

    /// Policy after the user presses "Continue": min(ceil(max * 1.5), ceiling). Always >= current when below ceiling.
    public func continued() -> RoundPolicy {
        let next = Int((Double(maxRounds) * RoundPolicy.continueMultiplier).rounded(.up))
        return RoundPolicy(maxRounds: max(next, maxRounds + 1), adminCeiling: adminCeiling)
    }

    public var canContinue: Bool { maxRounds < RoundPolicy.effectiveCeiling(adminCeiling) }
}

/// Counts rounds. Increment once per model call AFTER its tool calls finished.
public struct RoundCounter: Equatable, Sendable {
    public private(set) var used = 0
    public let policy: RoundPolicy
    public init(policy: RoundPolicy) { self.policy = policy }
    public mutating func increment() { used += 1 }
    public var isExhausted: Bool { used >= policy.maxRounds }
    /// 0...1 for the UI progress bar.
    public var fraction: Double { Double(used) / Double(policy.maxRounds) }
}
