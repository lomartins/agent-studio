import Foundation

/// Resolves which locale is active. Precedence (ADR 0011):
/// workspace override > user setting > system preferred languages (exact, then language prefix) > pt-BR.
/// "inherit" (workspace) and "system"/"auto" (user) mean "no explicit choice at this level".
public enum LocaleResolver {
    public static func resolve(workspaceOverride: String?, userSetting: String?, systemPreferred: [String],
                               available: [String], defaultLocale: String = LocaleCatalog.defaultLocale) -> String {
        func shipped(_ tag: String?) -> String? {
            guard let tag, !["", "inherit", "system", "auto"].contains(tag) else { return nil }
            return available.first { $0.caseInsensitiveCompare(tag) == .orderedSame }
        }
        if let w = shipped(workspaceOverride) { return w }
        if let u = shipped(userSetting) { return u }
        for tag in systemPreferred {
            let normalized = tag.replacingOccurrences(of: "_", with: "-")
            if let exact = shipped(normalized) { return exact }
            let language = normalized.split(separator: "-").first.map(String.init) ?? normalized
            // Default locale wins a language tie (pt-PT system -> pt-BR shipped).
            let candidates = available.filter { ($0.split(separator: "-").first.map(String.init) ?? $0).caseInsensitiveCompare(language) == .orderedSame }
            if let pick = candidates.first(where: { $0 == defaultLocale }) ?? candidates.sorted().first { return pick }
        }
        return available.contains(defaultLocale) ? defaultLocale : (available.sorted().first ?? defaultLocale)
    }
}

/// Lookup + formatting for one active locale. Missing keys walk `catalog.chain(for:)`
/// (active -> base language -> en) and finally render the key literal, reported via `onMissing`.
public struct Localizer: Sendable {
    public let catalog: LocaleCatalog
    public let locale: String
    private let formatter: MessageFormatter

    public init(catalog: LocaleCatalog, locale: String) {
        self.catalog = catalog
        self.locale = locale
        self.formatter = MessageFormatter(locale: locale)
    }

    /// Returns the raw pattern and the locale it came from (nil = key literal fallback).
    public func lookup(_ key: String) -> (pattern: String, source: String?) {
        for code in catalog.chain(for: locale) {
            if let value = catalog.dictionaries[code]?.entries[key] { return (value, code) }
        }
        return (key, nil)
    }

    public func string(_ key: String, _ args: [String: MessageValue] = [:]) -> String {
        let (pattern, _) = lookup(key)
        return args.isEmpty && !pattern.contains("{") ? pattern : formatter.format(pattern, args)
    }

    public var formatters: L10nFormatters { L10nFormatters(locale: locale) }
}
