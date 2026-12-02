import Foundation

public enum AssemblyError: Error, Equatable, Sendable {
    case invalid(ValidationError)
    case componentChanged(id: String)
    case alreadyComplete(id: String)
}

/// Merges partial messages (same id) into one surface. Partial = shallow prop merge, later keys win.
/// `complete` replaces the merged props and must pass full validation. Frozen after complete.
public struct StreamingAssembler: Sendable {
    public private(set) var messages: [String: GenUIMessage] = [:]
    public private(set) var order: [String] = []
    private let validator: Validator
    public init(validator: Validator = Validator()) { self.validator = validator }

    /// Existing partial surface: the incoming frame (partial or complete) is checked as a delta, merged shallowly,
    /// and a `complete` result must pass full validation on the merged props.
    @discardableResult
    public mutating func ingest(_ incoming: GenUIMessage) -> Result<GenUIMessage, AssemblyError> {
        if var cur = messages[incoming.id] {
            if cur.state == .complete { return .failure(.alreadyComplete(id: incoming.id)) }
            if cur.component != incoming.component { return .failure(.componentChanged(id: incoming.id)) }
            var delta = incoming; delta.state = .partial
            if let e = validator.validate(delta) { return .failure(.invalid(e)) }
            for (k, v) in incoming.props { cur.props[k] = v }
            cur.state = incoming.state
            cur.a11yLabel = incoming.a11yLabel
            if let e = validator.validate(cur) { return .failure(.invalid(e)) }
            messages[cur.id] = cur
            return .success(cur)
        }
        if let e = validator.validate(incoming) { return .failure(.invalid(e)) }
        messages[incoming.id] = incoming
        order.append(incoming.id)
        return .success(incoming)
    }
}
