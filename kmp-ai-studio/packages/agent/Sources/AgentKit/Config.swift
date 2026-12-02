import Foundation

public enum AgentMode: String, Sendable { case read, write }

/// Slash commands typed in the composer: `/rounds N`, `/budget X` (X in USD).
public enum SessionCommand: Equatable, Sendable {
    case rounds(Int)
    case budget(MicroUSD)

    public static func parse(_ line: String) -> SessionCommand? {
        let parts = line.trimmingCharacters(in: .whitespacesAndNewlines).split(whereSeparator: { $0 == " " || $0 == "\t" }).map(String.init)
        guard parts.count == 2 else { return nil }
        switch parts[0].lowercased() {
        case "/rounds": return Int(parts[1]).map { .rounds($0) }
        case "/budget": return MicroUSD(usd: parts[1]).map { .budget($0) }
        default: return nil
        }
    }
}

/// One config layer; nil = not set at this layer.
public struct AgentConfigLayer: Equatable, Sendable {
    public var maxRounds: Int?
    public var maxRoundsWrite: Int?
    public var maxBudget: MicroUSD?
    public var timeoutSecondsRead: Int?
    public var timeoutSecondsWrite: Int?
    public init(maxRounds: Int? = nil, maxRoundsWrite: Int? = nil, maxBudget: MicroUSD? = nil,
                timeoutSecondsRead: Int? = nil, timeoutSecondsWrite: Int? = nil) {
        self.maxRounds = maxRounds; self.maxRoundsWrite = maxRoundsWrite; self.maxBudget = maxBudget
        self.timeoutSecondsRead = timeoutSecondsRead; self.timeoutSecondsWrite = timeoutSecondsWrite
    }

    /// Parses the `agent` object of config.json (see config/config.schema.json).
    public static func fromConfigJSON(_ data: Data) throws -> AgentConfigLayer {
        guard let root = try JSONSerialization.jsonObject(with: data) as? [String: Any] else { throw CocoaError(.coderReadCorrupt) }
        guard let agent = root["agent"] as? [String: Any] else { return AgentConfigLayer() }
        var l = AgentConfigLayer()
        l.maxRounds = agent["maxRounds"] as? Int
        l.maxRoundsWrite = agent["maxRoundsWrite"] as? Int
        l.timeoutSecondsRead = agent["timeoutSecondsRead"] as? Int
        l.timeoutSecondsWrite = agent["timeoutSecondsWrite"] as? Int
        if let d = agent["maxBudgetUsd"] as? Double { l.maxBudget = MicroUSD(usd: String(format: "%.6f", d)) }
        else if let s = agent["maxBudgetUsd"] as? String { l.maxBudget = MicroUSD(usd: s) }
        return l
    }

    /// A session command overrides both modes.
    public func applying(_ cmd: SessionCommand) -> AgentConfigLayer {
        var l = self
        switch cmd {
        case .rounds(let n): l.maxRounds = n; l.maxRoundsWrite = n
        case .budget(let b): l.maxBudget = b
        }
        return l
    }
}

public enum ConfigSource: String, Sendable { case session, project, user, builtIn = "default" }

public struct ResolvedAgentConfig: Equatable, Sendable {
    public var maxRounds: Int
    public var maxRoundsSource: ConfigSource
    public var maxBudget: MicroUSD?
    public var timeoutSeconds: Int
    public var adminCeiling: Int

    public var policy: RoundPolicy { RoundPolicy(maxRounds: maxRounds, adminCeiling: adminCeiling) }
    public var limits: AgentLoop.Limits {
        AgentLoop.Limits(policy: policy, maxBudget: maxBudget, timeoutSeconds: TimeInterval(timeoutSeconds))
    }
}

/// Precedence: session > project > user > built-in default; result clamped to [1, min(200, adminCeiling)].
public struct ConfigResolver: Sendable {
    public var session: AgentConfigLayer
    public var project: AgentConfigLayer
    public var user: AgentConfigLayer
    /// Workspace admin ceiling (Team/Enterprise); nil = hard cap only.
    public var adminCeiling: Int?

    public init(session: AgentConfigLayer = .init(), project: AgentConfigLayer = .init(), user: AgentConfigLayer = .init(), adminCeiling: Int? = nil) {
        self.session = session; self.project = project; self.user = user; self.adminCeiling = adminCeiling
    }

    public func resolve(mode: AgentMode) -> ResolvedAgentConfig {
        let ceiling = RoundPolicy.effectiveCeiling(adminCeiling ?? RoundPolicy.hardCap)
        let layers: [(ConfigSource, AgentConfigLayer)] = [(.session, session), (.project, project), (.user, user)]
        func rounds(_ l: AgentConfigLayer) -> Int? { mode == .read ? l.maxRounds : l.maxRoundsWrite }
        func timeout(_ l: AgentConfigLayer) -> Int? { mode == .read ? l.timeoutSecondsRead : l.timeoutSecondsWrite }
        var n = mode == .read ? RoundPolicy.defaultMaxRounds : RoundPolicy.defaultMaxRoundsWrite
        var src = ConfigSource.builtIn
        if let hit = layers.first(where: { rounds($0.1) != nil }) { n = rounds(hit.1)!; src = hit.0 }
        let t = layers.compactMap { timeout($0.1) }.first
            ?? (mode == .read ? RoundPolicy.defaultTimeoutSecondsRead : RoundPolicy.defaultTimeoutSecondsWrite)
        return ResolvedAgentConfig(maxRounds: RoundPolicy.clamp(n, adminCeiling: ceiling), maxRoundsSource: src,
                                   maxBudget: layers.compactMap { $0.1.maxBudget }.first, timeoutSeconds: max(1, t), adminCeiling: ceiling)
    }
}
