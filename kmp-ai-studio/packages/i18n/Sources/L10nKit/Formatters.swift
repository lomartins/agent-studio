import Foundation

/// Numbers, currency and dates always go through Foundation formatters with the active locale.
/// Dictionaries never contain pre-formatted numbers (ADR 0011, rule "no concatenated numbers").
public struct L10nFormatters: Sendable {
    public let locale: String

    public init(locale: String) { self.locale = locale }

    private var foundationLocale: Locale { Locale(identifier: locale.replacingOccurrences(of: "-", with: "_")) }

    public func number(_ value: Double, maxFractionDigits: Int = 2) -> String {
        let f = NumberFormatter()
        f.locale = foundationLocale
        f.numberStyle = .decimal
        f.maximumFractionDigits = maxFractionDigits
        return f.string(from: NSNumber(value: value)) ?? String(value)
    }

    /// Money is stored as int64 micro-USD (ADR 0007/0009). 2 to 4 fraction digits so sub-cent
    /// per-message costs stay visible (same rule as the mockup cost meter).
    /// Uses FormatStyle, not NumberFormatter: on swift-corelibs-foundation (Linux, Swift 6.4.3)
    /// NumberFormatter.currency ignored maximumFractionDigits and printed $0.00 for 1_100 micro-USD.
    public func currency(micro: Int64, code: String = "USD", maxFractionDigits: Int = 4) -> String {
        let amount = Decimal(micro) / Decimal(1_000_000)
        let style = Decimal.FormatStyle.Currency(code: code, locale: foundationLocale)
            .precision(.fractionLength(2...max(2, maxFractionDigits)))
        return amount.formatted(style)
    }

    public func date(_ date: Date, dateStyle: DateFormatter.Style = .medium, timeStyle: DateFormatter.Style = .none,
                     timeZone: TimeZone = .current) -> String {
        let f = DateFormatter()
        f.locale = foundationLocale
        f.timeZone = timeZone
        f.dateStyle = dateStyle
        f.timeStyle = timeStyle
        return f.string(from: date)
    }
}
