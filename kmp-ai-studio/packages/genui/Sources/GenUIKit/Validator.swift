import Foundation

public enum ValidationError: Error, Equatable, Sendable, CustomStringConvertible {
    case payloadTooLarge(bytes: Int, max: Int)
    case notJSON
    case unsupportedVersion(Int)
    case badId(String)
    case unknownComponent(String)
    case missingRequired(path: String)
    case unknownProp(path: String)
    case forbiddenProp(path: String)
    case typeMismatch(path: String, expected: String)
    case tooLong(path: String, max: Int)
    case outOfRange(path: String)
    case badEnum(path: String)
    case tooDeep(max: Int)
    case badURL(path: String, reason: String)
    case rawHTML(path: String)
    case emptyA11yLabel

    public var description: String { String(describing: self) }
}

/// Structural + semantic validator. No JSON Schema library: the catalog table is the schema.
public struct Validator: Sendable {
    public struct Limits: Sendable {
        public var maxPayloadBytes = 64 * 1024
        public var maxDepth = 6
        public var maxA11yLabel = 200
        public init() {}
    }
    public static let deniedDeepLinkSchemes: Set<String> = ["javascript", "data", "file", "vbscript", "blob", "about"]
    /// Prop names that can carry code or markup (mirror of the mockup GU_FORBIDDEN regex, app.js:~620).
    public static func isForbiddenKey(_ k: String) -> Bool {
        let l = k.lowercased()
        return l.hasPrefix("on") || l == "href" || l == "src" || l == "style" || l == "html" || l == "srcdoc"
    }

    public let catalog: Catalog
    public let limits: Limits
    public init(catalog: Catalog = .mvp, limits: Limits = Limits()) { self.catalog = catalog; self.limits = limits }

    /// Decode and validate raw bytes. Size is checked BEFORE parsing.
    public func validate(data: Data) -> Result<GenUIMessage, ValidationError> {
        if data.count > limits.maxPayloadBytes { return .failure(.payloadTooLarge(bytes: data.count, max: limits.maxPayloadBytes)) }
        guard let msg = try? JSONDecoder().decode(GenUIMessage.self, from: data) else { return .failure(.notJSON) }
        if let e = validate(msg) { return .failure(e) }
        return .success(msg)
    }

    /// Returns nil when valid. `partial` messages skip the required-prop check but every present prop is still type- and cap-checked.
    public func validate(_ m: GenUIMessage) -> ValidationError? {
        if m.version != 1 { return .unsupportedVersion(m.version) }
        if m.id.isEmpty || m.id.count > 64 || m.id.hasPrefix("_") || !m.id.allSatisfy({ $0.isASCII && ($0.isLetter || $0.isNumber || "._-".contains($0)) }) { return .badId(m.id) }
        if m.a11yLabel.isEmpty { return .emptyA11yLabel }
        if m.a11yLabel.count > limits.maxA11yLabel { return .tooLong(path: "a11yLabel", max: limits.maxA11yLabel) }
        guard let spec = catalog[m.component] else { return .unknownComponent(m.component) }
        if depth(of: .object(m.props)) > limits.maxDepth { return .tooDeep(max: limits.maxDepth) }
        return checkObject(m.props, fields: spec.props, path: "props", requireAll: m.state == .complete)
    }

    private func depth(of v: JSONValue) -> Int {
        switch v {
        case .array(let a): return 1 + (a.map(depth).max() ?? 0)
        case .object(let o): return 1 + (o.values.map(depth).max() ?? 0)
        default: return 0
        }
    }

    private func checkObject(_ o: [String: JSONValue], fields: [String: PropField], path: String, requireAll: Bool) -> ValidationError? {
        for k in o.keys.sorted() {
            if Validator.isForbiddenKey(k) { return .forbiddenProp(path: "\(path).\(k)") }
            guard let f = fields[k] else { return .unknownProp(path: "\(path).\(k)") }
            if let e = check(o[k]!, f.type, path: "\(path).\(k)", requireAll: requireAll) { return e }
        }
        if requireAll {
            for (k, f) in fields.sorted(by: { $0.key < $1.key }) where f.required && o[k] == nil { return .missingRequired(path: "\(path).\(k)") }
        }
        return nil
    }

    private func check(_ v: JSONValue, _ t: PropType, path: String, requireAll: Bool) -> ValidationError? {
        switch t {
        case .string(let max):
            guard case .string(let s) = v else { return .typeMismatch(path: path, expected: "string") }
            if s.count > max { return .tooLong(path: path, max: max) }
            if looksLikeHTML(s) { return .rawHTML(path: path) }
        case .enumeration(let allowed):
            guard case .string(let s) = v else { return .typeMismatch(path: path, expected: "string") }
            if !allowed.contains(s) { return .badEnum(path: path) }
        case .integer(let lo, let hi):
            guard case .int(let n) = v else { return .typeMismatch(path: path, expected: "integer") }
            if n < lo || n > hi { return .outOfRange(path: path) }
        case .number(let lo, let hi):
            let d: Double
            switch v { case .int(let n): d = Double(n); case .double(let x): d = x; default: return .typeMismatch(path: path, expected: "number") }
            if d.isNaN || d < lo || d > hi { return .outOfRange(path: path) }
        case .boolean:
            guard case .bool = v else { return .typeMismatch(path: path, expected: "boolean") }
        case .scalar:
            switch v {
            case .string(let s): if s.count > 500 { return .tooLong(path: path, max: 500) }; if looksLikeHTML(s) { return .rawHTML(path: path) }
            case .int, .double, .bool: break
            default: return .typeMismatch(path: path, expected: "scalar")
            }
        case .url(let policy):
            guard case .string(let s) = v else { return .typeMismatch(path: path, expected: "string") }
            if s.count > 2000 { return .tooLong(path: path, max: 2000) }
            if let e = checkURL(s, policy: policy, path: path) { return e }
        case .array(let item, let max):
            guard case .array(let a) = v else { return .typeMismatch(path: path, expected: "array") }
            if a.count > max { return .tooLong(path: path, max: max) }
            for (i, el) in a.enumerated() { if let e = check(el, item, path: "\(path)[\(i)]", requireAll: requireAll) { return e } }
        case .object(let fields):
            guard case .object(let o) = v else { return .typeMismatch(path: path, expected: "object") }
            return checkObject(o, fields: fields, path: path, requireAll: requireAll)
        }
        return nil
    }

    /// Plain-text fields must not carry markup. Rendering is native Text anyway; this rejects model attempts early.
    private func looksLikeHTML(_ s: String) -> Bool {
        let l = s.lowercased()
        return l.contains("<script") || l.contains("<iframe") || l.contains("<img") || l.contains("<svg") || l.contains("<a ") || l.contains("javascript:")
    }

    public func checkURL(_ s: String, policy: URLPolicy, path: String) -> ValidationError? {
        guard let colon = s.firstIndex(of: ":") else { return .badURL(path: path, reason: "no scheme") }
        let scheme = String(s[s.startIndex..<colon]).lowercased()
        guard !scheme.isEmpty, scheme.first!.isLetter, scheme.allSatisfy({ $0.isASCII && ($0.isLetter || $0.isNumber || "+.-".contains($0)) }) else { return .badURL(path: path, reason: "bad scheme") }
        if s.unicodeScalars.contains(where: { $0.value < 0x20 || $0.value == 0x7f }) { return .badURL(path: path, reason: "control character") }
        switch policy {
        case .httpsLink: if scheme != "https" { return .badURL(path: path, reason: "https required") }
        case .deepLink: if Validator.deniedDeepLinkSchemes.contains(scheme) { return .badURL(path: path, reason: "scheme denied: \(scheme)") }
        }
        return nil
    }
}
