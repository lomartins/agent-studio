import Foundation
import XCTest
@testable import L10nKit

/// Repo-root `locales/` (single source of truth for the app and the mockup).
/// This file: packages/i18n/Tests/L10nKitTests/LocaleParityTests.swift; 5 deletingLastPathComponent = repo root.
let repoLocales = URL(fileURLWithPath: #filePath)
    .deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent()
    .deletingLastPathComponent().deletingLastPathComponent()
    .appendingPathComponent("locales")

/// The "one test" of the add-a-language recipe. It discovers locale files by glob, so a new
/// `locales/<code>.json` is checked with no code change.
final class LocaleParityTests: XCTestCase {
    func testShippedLocalesIncludeDefaultAndRequiredOnes() throws {
        let catalog = try LocaleCatalog.load(directory: repoLocales)
        for required in ["pt-BR", "en", "es"] {
            XCTAssertNotNil(catalog.dictionaries[required], "missing locales/\(required).json")
        }
        XCTAssertEqual(catalog.codes.first, LocaleCatalog.defaultLocale)
    }

    func testEveryLocaleHasSameKeySetAsEnglish() throws {
        let catalog = try LocaleCatalog.load(directory: repoLocales)
        let reference = Set(try XCTUnwrap(catalog.dictionaries["en"]).entries.keys)
        for (code, dict) in catalog.dictionaries {
            let keys = Set(dict.entries.keys)
            XCTAssertEqual(keys.subtracting(reference).sorted(), [], "\(code): extra keys")
            XCTAssertEqual(reference.subtracting(keys).sorted(), [], "\(code): missing keys")
            XCTAssertFalse(dict.name.isEmpty, "\(code): meta.name empty")
        }
    }

    func testPlaceholdersAndPluralArgumentsMatchEnglish() throws {
        let catalog = try LocaleCatalog.load(directory: repoLocales)
        let en = try XCTUnwrap(catalog.dictionaries["en"]).entries
        for (code, dict) in catalog.dictionaries where code != "en" {
            for (key, value) in dict.entries {
                guard let reference = en[key] else { continue }
                XCTAssertEqual(MessageFormatter.argumentNames(value), MessageFormatter.argumentNames(reference),
                               "\(code) \(key): placeholder mismatch")
                if reference.contains(", plural,") {
                    XCTAssertTrue(value.contains(", plural,"), "\(code) \(key): plural missing")
                    XCTAssertTrue(value.contains("other {"), "\(code) \(key): plural needs an `other` branch")
                }
            }
        }
    }

    func testEveryPluralKeyRendersInEveryLocale() throws {
        let catalog = try LocaleCatalog.load(directory: repoLocales)
        for code in catalog.codes {
            let l = Localizer(catalog: catalog, locale: code)
            for (key, value) in catalog.dictionaries[code]!.entries where value.contains(", plural,") {
                for n in [0, 1, 2, 5, 1_000_000] {
                    let args: [String: MessageValue] = ["count": .number(Double(n)), "rounds": .number(Double(n)),
                                                        "cost": "US$ 0,01", "max": 25, "n": .number(Double(n))]
                    let out = l.string(key, args)
                    XCTAssertFalse(out.contains("{"), "\(code) \(key) n=\(n) left a brace: \(out)")
                }
            }
        }
    }
}
