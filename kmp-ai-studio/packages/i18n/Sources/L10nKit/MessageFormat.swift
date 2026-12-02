import Foundation

/// Argument value for a message. Literals work directly: `["count": 3, "name": "Ana"]`.
public enum MessageValue: Sendable, Equatable, ExpressibleByStringLiteral, ExpressibleByIntegerLiteral, ExpressibleByFloatLiteral {
    case string(String)
    case number(Double)

    public init(stringLiteral value: String) { self = .string(value) }
    public init(integerLiteral value: Int) { self = .number(Double(value)) }
    public init(floatLiteral value: Double) { self = .number(value) }
}

/// ICU MessageFormat subset used by the dictionaries (same subset as the mockup `icu()` in app.js):
///   {name}                                   interpolation (numbers are locale-formatted)
///   {n, plural, =0 {..} one {# ..} other {..}} exact match first, then CLDR category, then `other`
///   {x, select, a {..} other {..}}           string selection
/// `#` inside a plural branch is the locale-formatted number. Unknown arguments render as "".
public struct MessageFormatter: Sendable {
    public let locale: String
    private let numbers: L10nFormatters

    public init(locale: String) {
        self.locale = locale
        self.numbers = L10nFormatters(locale: locale)
    }

    public func format(_ pattern: String, _ args: [String: MessageValue] = [:]) -> String {
        render(Array(pattern), args, pound: nil)
    }

    private func render(_ s: [Character], _ args: [String: MessageValue], pound: Double?) -> String {
        var out = ""
        var i = 0
        while i < s.count {
            let c = s[i]
            if c == "{", let end = Self.matchingBrace(s, from: i) {
                out += expression(String(s[(i + 1)..<end]), args)
                i = end + 1
            } else if c == "#", let n = pound {
                out += numbers.number(n)
                i += 1
            } else {
                out.append(c)
                i += 1
            }
        }
        return out
    }

    private func expression(_ body: String, _ args: [String: MessageValue]) -> String {
        let parts = body.split(separator: ",", maxSplits: 2, omittingEmptySubsequences: false)
            .map { $0.trimmingCharacters(in: .whitespacesAndNewlines) }
        let name = parts[0]
        let value = args[name]
        if parts.count == 1 {
            switch value {
            case .string(let s)?: return s
            case .number(let n)?: return numbers.number(n)
            case nil: return ""
            }
        }
        let kind = parts[1]
        let branches = Self.branches(parts.count > 2 ? parts[2] : "")
        if kind == "plural" {
            let n: Double
            switch value {
            case .number(let x)?: n = x
            case .string(let s)?: n = Double(s) ?? 0
            case nil: n = 0
            }
            let exact = n.rounded() == n ? "=\(Int(n))" : "=\(n)"
            let category = PluralRules.category(locale: locale, n: n).rawValue
            let pick = branches[exact] ?? branches[category] ?? branches["other"] ?? ""
            return render(Array(pick), args, pound: n)
        }
        if kind == "select" {
            var key = "other"
            if case .string(let s)? = value { key = s }
            let pick = branches[key] ?? branches["other"] ?? ""
            return render(Array(pick), args, pound: nil)
        }
        return "{\(body)}"
    }

    /// Parses `sel1 {text} sel2 {text}` into a map. Nested braces inside a branch are preserved.
    static func branches(_ text: String) -> [String: String] {
        let s = Array(text)
        var map: [String: String] = [:]
        var i = 0
        while i < s.count {
            while i < s.count, s[i].isWhitespace { i += 1 }
            var selector = ""
            while i < s.count, s[i] != "{", !s[i].isWhitespace { selector.append(s[i]); i += 1 }
            while i < s.count, s[i].isWhitespace { i += 1 }
            guard i < s.count, s[i] == "{", let end = matchingBrace(s, from: i) else { break }
            if !selector.isEmpty { map[selector] = String(s[(i + 1)..<end]) }
            i = end + 1
        }
        return map
    }

    static func matchingBrace(_ s: [Character], from start: Int) -> Int? {
        var depth = 0
        var i = start
        while i < s.count {
            if s[i] == "{" { depth += 1 }
            if s[i] == "}" { depth -= 1; if depth == 0 { return i } }
            i += 1
        }
        return nil
    }

    /// Argument names used by a pattern, plural/select selectors excluded. Used by the parity test.
    public static func argumentNames(_ pattern: String) -> Set<String> {
        var names = Set<String>()
        func walk(_ text: String) {
            let s = Array(text)
            var i = 0
            while i < s.count {
                if s[i] == "{", let end = matchingBrace(s, from: i) {
                    let body = String(s[(i + 1)..<end])
                    let parts = body.split(separator: ",", maxSplits: 2, omittingEmptySubsequences: false)
                    names.insert(parts[0].trimmingCharacters(in: .whitespaces))
                    if parts.count == 3 { for branch in branches(String(parts[2])).values { walk(branch) } }
                    i = end + 1
                } else { i += 1 }
            }
        }
        walk(pattern)
        return names
    }
}
