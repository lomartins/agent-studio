import Foundation

public enum PluralCategory: String, Sendable, CaseIterable {
    case zero, one, two, few, many, other
}

/// CLDR cardinal plural rules for the shipped languages.
/// Source: unicode-org/cldr main, common/supplemental/plurals.xml (fetched 2026-12-02):
///   pt, fr:            one: i = 0..1;          many: e = 0 and i != 0 and i % 1000000 = 0 and v = 0 or e != 0..5
///   es:                one: n = 1;             many: (same as pt)
///   pt_PT, it, ca, gl: one: i = 1 and v = 0;   many: (same as pt)
///   en, de, nl, sv...: one: i = 1 and v = 0
/// Operands: n = absolute value, i = integer digits, v = count of visible fraction digits,
/// e = compact exponent (always 0 here: we never format compact numbers in messages).
/// To add a language: add one `case` below and one test in PluralRulesTests. Unknown languages
/// return `.other`, so a missing rule degrades to the `other` branch, never to a crash.
public enum PluralRules {
    public static func category(locale: String, n: Double, visibleFractionDigits v: Int = 0) -> PluralCategory {
        let absN = abs(n)
        let i = Int(absN.rounded(.towardZero))
        let manyMillions = i != 0 && i % 1_000_000 == 0 && v == 0
        let lower = locale.replacingOccurrences(of: "_", with: "-").lowercased()
        let language = lower.split(separator: "-").first.map(String.init) ?? lower

        if lower == "pt-pt" { return (i == 1 && v == 0) ? .one : (manyMillions ? .many : .other) }
        switch language {
        case "pt", "fr":
            if i == 0 || i == 1 { return .one }
            return manyMillions ? .many : .other
        case "es":
            if absN == 1 && v == 0 { return .one }
            return manyMillions ? .many : .other
        case "it", "ca", "gl":
            if i == 1 && v == 0 { return .one }
            return manyMillions ? .many : .other
        case "en", "de", "nl", "sv", "fi", "et":
            return (i == 1 && v == 0) ? .one : .other
        default:
            return .other
        }
    }
}
