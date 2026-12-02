import Foundation
import XCTest
@testable import L10nKit

final class PluralRulesTests: XCTestCase {
    // CLDR plurals.xml (unicode-org/cldr main, fetched 2026-12-02): pt one = i = 0..1
    func testPortugueseBrazil() {
        XCTAssertEqual(PluralRules.category(locale: "pt-BR", n: 0), .one)
        XCTAssertEqual(PluralRules.category(locale: "pt-BR", n: 1), .one)
        XCTAssertEqual(PluralRules.category(locale: "pt-BR", n: 1.5, visibleFractionDigits: 1), .one)
        XCTAssertEqual(PluralRules.category(locale: "pt-BR", n: 2), .other)
        XCTAssertEqual(PluralRules.category(locale: "pt-BR", n: 1_000_000), .many)
    }

    // pt_PT differs from pt: one = i = 1 and v = 0
    func testPortuguesePortugal() {
        XCTAssertEqual(PluralRules.category(locale: "pt-PT", n: 0), .other)
        XCTAssertEqual(PluralRules.category(locale: "pt-PT", n: 1), .one)
    }

    // en one = i = 1 and v = 0
    func testEnglish() {
        XCTAssertEqual(PluralRules.category(locale: "en", n: 0), .other)
        XCTAssertEqual(PluralRules.category(locale: "en", n: 1), .one)
        XCTAssertEqual(PluralRules.category(locale: "en", n: 1.0, visibleFractionDigits: 1), .other)
        XCTAssertEqual(PluralRules.category(locale: "en", n: 1_000_000), .other)
    }

    // es one = n = 1; many = millions
    func testSpanish() {
        XCTAssertEqual(PluralRules.category(locale: "es", n: 0), .other)
        XCTAssertEqual(PluralRules.category(locale: "es", n: 1), .one)
        XCTAssertEqual(PluralRules.category(locale: "es", n: 2), .other)
        XCTAssertEqual(PluralRules.category(locale: "es", n: 1_000_000), .many)
    }

    func testUnknownLanguageFallsBackToOther() {
        XCTAssertEqual(PluralRules.category(locale: "xx", n: 1), .other)
    }
}

final class MessageFormatTests: XCTestCase {
    func testInterpolationAndPluralWithPound() {
        let pt = MessageFormatter(locale: "pt-BR")
        let p = "Terminou em {rounds, plural, one {# rodada} other {# rodadas}}. Custo: {cost}."
        XCTAssertEqual(pt.format(p, ["rounds": 1, "cost": "US$ 0,01"]), "Terminou em 1 rodada. Custo: US$ 0,01.")
        XCTAssertEqual(pt.format(p, ["rounds": 3, "cost": "US$ 0,01"]), "Terminou em 3 rodadas. Custo: US$ 0,01.")
        XCTAssertEqual(pt.format(p, ["rounds": 0, "cost": "x"]), "Terminou em 0 rodada. Custo: x.")
    }

    func testExactMatchBeatsCategory() {
        let en = MessageFormatter(locale: "en")
        let p = "{count, plural, =0 {No sessions} one {# session} other {# sessions}}"
        XCTAssertEqual(en.format(p, ["count": 0]), "No sessions")
        XCTAssertEqual(en.format(p, ["count": 1]), "1 session")
        XCTAssertEqual(en.format(p, ["count": 4]), "4 sessions")
    }

    func testPoundUsesLocaleDigitGrouping() {
        XCTAssertEqual(MessageFormatter(locale: "en").format("{n, plural, other {# x}}", ["n": 1500]), "1,500 x")
        XCTAssertEqual(MessageFormatter(locale: "pt-BR").format("{n, plural, other {# x}}", ["n": 1500]), "1.500 x")
    }

    func testSelect() {
        let f = MessageFormatter(locale: "en")
        let p = "{platform, select, android {Android device} ios {iOS simulator} other {device}}"
        XCTAssertEqual(f.format(p, ["platform": "ios"]), "iOS simulator")
        XCTAssertEqual(f.format(p, ["platform": "web"]), "device")
    }

    func testArgumentNamesIgnoreSelectors() {
        XCTAssertEqual(MessageFormatter.argumentNames("{a} {n, plural, one {# {b}} other {#}}"), ["a", "n", "b"])
    }
}

final class FallbackAndResolverTests: XCTestCase {
    private let catalog = LocaleCatalog([
        LocaleDictionary(code: "pt-BR", entries: ["meta.name": "Português (Brasil)", "a": "A-pt"]),
        LocaleDictionary(code: "en", entries: ["meta.name": "English", "a": "A-en", "b": "B-en"]),
        LocaleDictionary(code: "es", entries: ["meta.name": "Español", "a": "A-es"]),
    ])

    func testFallbackChain() {
        XCTAssertEqual(catalog.chain(for: "pt-BR"), ["pt-BR", "en"])
        XCTAssertEqual(catalog.chain(for: "es-MX"), ["es", "en"])
        let pt = Localizer(catalog: catalog, locale: "pt-BR")
        XCTAssertEqual(pt.string("a"), "A-pt")
        XCTAssertEqual(pt.lookup("b").source, "en")       // missing in pt-BR -> en
        XCTAssertEqual(pt.string("nope.key"), "nope.key") // missing everywhere -> key literal
        XCTAssertNil(pt.lookup("nope.key").source)
    }

    func testResolverPrecedence() {
        let avail = catalog.codes
        XCTAssertEqual(avail, ["pt-BR", "en", "es"])
        XCTAssertEqual(LocaleResolver.resolve(workspaceOverride: "es", userSetting: "en", systemPreferred: ["pt-BR"], available: avail), "es")
        XCTAssertEqual(LocaleResolver.resolve(workspaceOverride: "inherit", userSetting: "en", systemPreferred: ["es"], available: avail), "en")
        XCTAssertEqual(LocaleResolver.resolve(workspaceOverride: nil, userSetting: "system", systemPreferred: ["es-AR", "en"], available: avail), "es")
        XCTAssertEqual(LocaleResolver.resolve(workspaceOverride: nil, userSetting: "auto", systemPreferred: ["pt_PT"], available: avail), "pt-BR")
        XCTAssertEqual(LocaleResolver.resolve(workspaceOverride: nil, userSetting: nil, systemPreferred: ["de-DE"], available: avail), "pt-BR")
        XCTAssertEqual(LocaleResolver.resolve(workspaceOverride: "fr", userSetting: nil, systemPreferred: [], available: avail), "pt-BR")
    }

    func testCurrencyFromMicroUSD() {
        // 5_640_000 micro-USD = $5.64 (Sonnet 5.5 worked example, decisions.md / ADR 0009)
        XCTAssertEqual(L10nFormatters(locale: "en").currency(micro: 5_640_000), "$5.64")
        XCTAssertEqual(L10nFormatters(locale: "pt-BR").currency(micro: 5_640_000), "US$\u{00A0}5,64")
        XCTAssertEqual(L10nFormatters(locale: "en").currency(micro: 1_100), "$0.0011")
    }
}
