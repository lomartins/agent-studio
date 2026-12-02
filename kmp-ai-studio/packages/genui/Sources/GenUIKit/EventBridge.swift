import Foundation

public enum BridgeEventType: String, Codable, Sendable, CaseIterable {
    case action          // button / confirm / quick reply / device_action
    case formSubmit = "form_submit"
    case choice
    case openLink = "open-link"
    case openFile = "open-file"
    case sizeChanged = "size-changed"
    case message         // MCP Apps ui/message -> new user turn
}

/// What the webview or native component posts to the host.
public struct BridgeEvent: Codable, Equatable, Sendable {
    public var type: BridgeEventType
    public var messageId: String
    public var payload: [String: JSONValue]
    public init(type: BridgeEventType, messageId: String, payload: [String: JSONValue] = [:]) {
        self.type = type; self.messageId = messageId; self.payload = payload
    }
}

public enum BridgeRejection: Error, Equatable, Sendable {
    case wrongSource
    case unknownMessage
    case gestureRequired
    case rateLimited
    case payloadTooLarge
    case badURL(String)
    case badEvent
}

/// How the host acts on an accepted event.
public enum BridgeDisposition: Equatable, Sendable {
    /// Returned to the model as the tool result of the call that rendered the component.
    case toolResult(messageId: String, json: String)
    /// Appended as a new user turn.
    case newUserTurn(text: String)
    case openLink(URL)
    case openFile(path: String)
    case resize(height: Int)
}

/// Host-side gatekeeper. Source identity is an opaque token of the frame/component that was handed out at render time.
public struct EventBridge: Sendable {
    public var maxEventBytes = 16 * 1024
    public var maxEventsPerWindow = 20
    public var windowSeconds: TimeInterval = 10
    public static let minHeight = 80, maxHeight = 2000

    private let expectedSource: String
    private let knownMessageIds: Set<String>
    private let validator: Validator
    private var stamps: [Date] = []

    public init(expectedSource: String, knownMessageIds: Set<String>, validator: Validator = Validator()) {
        self.expectedSource = expectedSource; self.knownMessageIds = knownMessageIds; self.validator = validator
    }

    /// `hasUserGesture` must come from the UI layer (click/keyDown on the host view), never from the payload.
    public mutating func accept(_ event: BridgeEvent, source: String, hasUserGesture: Bool, now: Date = Date()) -> Result<BridgeDisposition, BridgeRejection> {
        if source != expectedSource { return .failure(.wrongSource) }          // OpenBot ChatVisual.tsx:185-204: event.source check
        if !knownMessageIds.contains(event.messageId) { return .failure(.unknownMessage) }
        stamps = stamps.filter { now.timeIntervalSince($0) < windowSeconds }
        if stamps.count >= maxEventsPerWindow { return .failure(.rateLimited) }
        stamps.append(now)
        guard let data = try? JSONEncoder().encode(event), data.count <= maxEventBytes else { return .failure(.payloadTooLarge) }

        switch event.type {
        case .openLink:
            guard hasUserGesture else { return .failure(.gestureRequired) }
            guard let s = event.payload["url"]?.stringValue else { return .failure(.badEvent) }
            if validator.checkURL(s, policy: .httpsLink, path: "url") != nil { return .failure(.badURL(s)) }
            guard let u = URL(string: s) else { return .failure(.badURL(s)) }
            return .success(.openLink(u))
        case .openFile:
            guard hasUserGesture else { return .failure(.gestureRequired) }
            guard let p = event.payload["path"]?.stringValue, !p.isEmpty, !p.contains("\0"), !p.split(separator: "/").contains("..") else { return .failure(.badEvent) }
            return .success(.openFile(path: p))
        case .sizeChanged:
            guard case .int(let h)? = event.payload["height"] else { return .failure(.badEvent) }
            return .success(.resize(height: min(max(h, EventBridge.minHeight), EventBridge.maxHeight)))
        case .message:
            guard let t = event.payload["text"]?.stringValue, !t.isEmpty, t.count <= 4000 else { return .failure(.badEvent) }
            return .success(.newUserTurn(text: t))
        case .action, .choice, .formSubmit:
            // Native components answer the pending tool call: the rendering call (e.g. ask_user) receives this JSON.
            guard let out = try? JSONEncoder().encode(event.payload), let json = String(data: out, encoding: .utf8) else { return .failure(.badEvent) }
            return .success(.toolResult(messageId: event.messageId, json: json))
        }
    }
}
