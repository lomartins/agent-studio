import Foundation

/// Minimal JSON tree (no NSNumber ambiguity).
public enum JSONValue: Equatable, Sendable, Codable {
    case null, bool(Bool), int(Int), double(Double), string(String), array([JSONValue]), object([String: JSONValue])

    public init(from decoder: Decoder) throws {
        let c = try decoder.singleValueContainer()
        if c.decodeNil() { self = .null }
        else if let v = try? c.decode(Bool.self) { self = .bool(v) }
        else if let v = try? c.decode(Int.self) { self = .int(v) }
        else if let v = try? c.decode(Double.self) { self = .double(v) }
        else if let v = try? c.decode(String.self) { self = .string(v) }
        else if let v = try? c.decode([JSONValue].self) { self = .array(v) }
        else { self = .object(try c.decode([String: JSONValue].self)) }
    }
    public func encode(to encoder: Encoder) throws {
        var c = encoder.singleValueContainer()
        switch self {
        case .null: try c.encodeNil()
        case .bool(let v): try c.encode(v)
        case .int(let v): try c.encode(v)
        case .double(let v): try c.encode(v)
        case .string(let v): try c.encode(v)
        case .array(let v): try c.encode(v)
        case .object(let v): try c.encode(v)
        }
    }
    public var objectValue: [String: JSONValue]? { if case .object(let o) = self { return o } else { return nil } }
    public var stringValue: String? { if case .string(let s) = self { return s } else { return nil } }
}

public enum MessageState: String, Codable, Sendable { case partial, complete }

/// Envelope v1 (schema/genui-message.schema.json).
public struct GenUIMessage: Codable, Equatable, Sendable {
    public var version: Int
    public var id: String
    public var threadId: String?
    public var turnId: String?
    public var component: String
    public var props: [String: JSONValue]
    public var state: MessageState
    public var a11yLabel: String

    public init(version: Int = 1, id: String, threadId: String? = nil, turnId: String? = nil, component: String,
                props: [String: JSONValue], state: MessageState, a11yLabel: String) {
        self.version = version; self.id = id; self.threadId = threadId; self.turnId = turnId
        self.component = component; self.props = props; self.state = state; self.a11yLabel = a11yLabel
    }
}
