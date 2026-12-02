import Foundation

public struct ItemSummary: Codable, Equatable, Sendable {
    public var id: String
    /// "agent_message" | "tool_call" | "tool_result"
    public var kind: String
    public var name: String?
    public var text: String?
    public init(id: String, kind: String, name: String? = nil, text: String? = nil) {
        self.id = id; self.kind = kind; self.name = name; self.text = text
    }
}

public struct ApprovalRequest: Codable, Equatable, Sendable {
    public var id: String
    public var toolName: String
    public var summary: String
    public var choices: [String]
    public init(id: String, toolName: String, summary: String, choices: [String] = ["allow", "deny"]) {
        self.id = id; self.toolName = toolName; self.summary = summary; self.choices = choices
    }
}

public enum ApprovalDecision: Sendable, Equatable { case allow, deny }

/// UI <-> engine event stream modeled on Codex app-server / VS Code AHP (ADR 0003).
public enum AgentEvent: Equatable, Sendable {
    case threadStarted(threadId: String)
    case turnStarted(threadId: String, turnId: String)
    case itemStarted(turnId: String, item: ItemSummary)
    case itemDelta(turnId: String, itemId: String, text: String)
    case itemCompleted(turnId: String, item: ItemSummary)
    case turnCompleted(turnId: String, stopReason: StopReason, usage: TokenUsage, rounds: Int)
    case approvalRequested(turnId: String, request: ApprovalRequest)

    public var method: String {
        switch self {
        case .threadStarted: return "thread/started"
        case .turnStarted: return "turn/started"
        case .itemStarted: return "item/started"
        case .itemDelta: return "item/delta"
        case .itemCompleted: return "item/completed"
        case .turnCompleted: return "turn/completed"
        case .approvalRequested: return "approval/requested"
        }
    }
}

extension AgentEvent: Codable {
    private struct Wire: Codable {
        var method: String
        var threadId: String?
        var turnId: String?
        var itemId: String?
        var item: ItemSummary?
        var text: String?
        var stopReason: StopReason?
        var usage: TokenUsage?
        var rounds: Int?
        var request: ApprovalRequest?
    }

    public func encode(to encoder: Encoder) throws {
        var w = Wire(method: method)
        switch self {
        case .threadStarted(let t): w.threadId = t
        case .turnStarted(let t, let u): w.threadId = t; w.turnId = u
        case .itemStarted(let u, let i): w.turnId = u; w.item = i
        case .itemDelta(let u, let id, let tx): w.turnId = u; w.itemId = id; w.text = tx
        case .itemCompleted(let u, let i): w.turnId = u; w.item = i
        case .turnCompleted(let u, let s, let us, let r): w.turnId = u; w.stopReason = s; w.usage = us; w.rounds = r
        case .approvalRequested(let u, let r): w.turnId = u; w.request = r
        }
        try w.encode(to: encoder)
    }

    public init(from decoder: Decoder) throws {
        let w = try Wire(from: decoder)
        func need<T>(_ v: T?, _ name: String) throws -> T {
            guard let v = v else { throw DecodingError.dataCorrupted(.init(codingPath: decoder.codingPath, debugDescription: "missing \(name) for \(w.method)")) }
            return v
        }
        switch w.method {
        case "thread/started": self = .threadStarted(threadId: try need(w.threadId, "threadId"))
        case "turn/started": self = .turnStarted(threadId: try need(w.threadId, "threadId"), turnId: try need(w.turnId, "turnId"))
        case "item/started": self = .itemStarted(turnId: try need(w.turnId, "turnId"), item: try need(w.item, "item"))
        case "item/delta": self = .itemDelta(turnId: try need(w.turnId, "turnId"), itemId: try need(w.itemId, "itemId"), text: try need(w.text, "text"))
        case "item/completed": self = .itemCompleted(turnId: try need(w.turnId, "turnId"), item: try need(w.item, "item"))
        case "turn/completed": self = .turnCompleted(turnId: try need(w.turnId, "turnId"), stopReason: try need(w.stopReason, "stopReason"), usage: try need(w.usage, "usage"), rounds: w.rounds ?? 0)
        case "approval/requested": self = .approvalRequested(turnId: try need(w.turnId, "turnId"), request: try need(w.request, "request"))
        default: throw DecodingError.dataCorrupted(.init(codingPath: decoder.codingPath, debugDescription: "unknown method \(w.method)"))
        }
    }
}
