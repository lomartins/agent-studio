# L10nKit (packages/i18n)

Localization runtime for the macOS app. Foundation only; builds and tests on macOS and on Linux (Docker).
Decision record: `docs/adr/0011-ui-i18n-strategy.md`. Milestone: `specs/M9-ui-i18n.md`.

## What it does

| File | Purpose |
|---|---|
| `Sources/L10nKit/LocaleCatalog.swift` | Loads every `locales/*.json` (glob, no list in code). `meta.name` names each locale. `defaultLocale = "pt-BR"`, `fallbackLocale = "en"`. `chain(for:)` = active -> base language -> en. |
| `Sources/L10nKit/Localizer.swift` | `LocaleResolver.resolve(...)`: workspace override > user setting > system preferred languages > pt-BR. `Localizer.string(key, args)` looks up through the chain, last fallback is the key literal. |
| `Sources/L10nKit/MessageFormat.swift` | ICU subset: `{name}`, `{n, plural, =0 {..} one {# ..} other {..}}`, `{x, select, a {..} other {..}}`. Same subset as the mockup `icu()` (`apps/macos/mockup/src/app.js:38-70`). |
| `Sources/L10nKit/PluralRules.swift` | CLDR cardinal rules for pt, pt-PT, es, en, fr, it, ca, gl, de, nl, sv, fi, et (source: unicode-org/cldr `common/supplemental/plurals.xml`, fetched 2026-12-02). Unknown language -> `other`. |
| `Sources/L10nKit/Formatters.swift` | Numbers, currency from int64 micro-USD (2 to 4 fraction digits), dates. Uses the active locale. |
| `Tests/L10nKitTests/LocaleParityTests.swift` | Reads repo-root `locales/` by glob: same key set as `en.json`, same placeholders, plural keys keep an `other` branch, every plural renders without a leftover brace. |

## Run the tests

macOS: `cd packages/i18n && swift test`

Linux (Docker, from the repo root):

```
docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp -v "$PWD":/w -w /w/packages/i18n swift:latest swift test
rm -rf packages/i18n/.build
```

Pass criterion: `Executed 17 tests, with 0 failures` (measured 2026-12-02, Swift 6.4.3, Linux x86_64).

## Add a language (under 30 minutes)

1. `cp locales/en.json locales/fr.json`
2. Translate every value. Set `"meta.name": "Français"`. Keep `{placeholders}` and the plural `other {...}` branch.
3. If the language is not in `PluralRules.swift`, add one `case` from CLDR `plurals.xml` and one test in `L10nKitTests.swift` (French is already covered: same rule as `pt`).
4. Run the parity test (command above) and `python3 apps/macos/mockup/src/test_i18n.py`.
5. Rebuild the mockup: `python3 apps/macos/mockup/src/build.py`. The language select now lists `Français`. No code change.

## Known platform difference

On swift-corelibs-foundation (Linux, Swift 6.4.3) `NumberFormatter` with `.currency` ignored `maximumFractionDigits` and printed `$0.00` for 1,100 micro-USD. `currency(micro:)` therefore uses `Decimal.FormatStyle.Currency` with `.precision(.fractionLength(2...4))`, which printed `$0.0011` on Linux. Re-check on macOS with the same test (`testCurrencyFromMicroUSD`).
