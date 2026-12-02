import Foundation

/// One locale file: `locales/<bcp47>.json`, flat dot-keys, string values only.
/// The file names itself through the `meta.name` key (shown in the language switcher).
public struct LocaleDictionary: Sendable, Equatable {
    public let code: String
    public let name: String
    public let entries: [String: String]

    public init(code: String, entries: [String: String]) {
        self.code = code
        self.entries = entries
        self.name = entries["meta.name"] ?? code
    }
}

public enum L10nError: Error, Equatable {
    case noLocaleFiles(String)
    case invalidFile(String, reason: String)
    case missingMetaName(String)
}

/// All shipped dictionaries. Locales are discovered by glob, never listed in code:
/// adding `locales/fr.json` is enough to ship French (ADR 0011).
public struct LocaleCatalog: Sendable {
    /// Product default (ADR 0011). Change here only if the product default locale changes.
    public static let defaultLocale = "pt-BR"
    /// Last dictionary in every fallback chain before the key literal.
    public static let fallbackLocale = "en"

    public let dictionaries: [String: LocaleDictionary]

    public init(_ dictionaries: [LocaleDictionary]) {
        var map: [String: LocaleDictionary] = [:]
        for d in dictionaries { map[d.code] = d }
        self.dictionaries = map
    }

    /// Codes with the default locale first, then alphabetical (same order as the mockup switcher).
    public var codes: [String] {
        dictionaries.keys.sorted { a, b in
            if a == Self.defaultLocale { return b != Self.defaultLocale }
            if b == Self.defaultLocale { return false }
            return a < b
        }
    }

    /// Loads every `*.json` file in `directory`. The file stem is the BCP-47 code.
    public static func load(directory: URL) throws -> LocaleCatalog {
        let files = try FileManager.default
            .contentsOfDirectory(at: directory, includingPropertiesForKeys: nil)
            .filter { $0.pathExtension == "json" }
            .sorted { $0.lastPathComponent < $1.lastPathComponent }
        guard !files.isEmpty else { throw L10nError.noLocaleFiles(directory.path) }
        var dicts: [LocaleDictionary] = []
        for file in files {
            let code = file.deletingPathExtension().lastPathComponent
            let data = try Data(contentsOf: file)
            guard let object = try JSONSerialization.jsonObject(with: data) as? [String: Any] else {
                throw L10nError.invalidFile(code, reason: "top level is not an object")
            }
            var entries: [String: String] = [:]
            for (key, value) in object {
                guard let s = value as? String else {
                    throw L10nError.invalidFile(code, reason: "value of \(key) is not a string")
                }
                entries[key] = s
            }
            guard let name = entries["meta.name"], !name.isEmpty else { throw L10nError.missingMetaName(code) }
            dicts.append(LocaleDictionary(code: code, entries: entries))
        }
        return LocaleCatalog(dicts)
    }

    /// Fallback chain for missing keys: active -> base language -> en. Only shipped codes appear.
    /// Example: "es-MX" -> ["es"] + ["en"] when only es and en ship. The key literal is the final fallback.
    public func chain(for code: String) -> [String] {
        var out: [String] = []
        func add(_ c: String) { if dictionaries[c] != nil && !out.contains(c) { out.append(c) } }
        add(code)
        if let base = code.split(separator: "-").first.map(String.init) { add(base) }
        add(Self.fallbackLocale)
        return out
    }
}
