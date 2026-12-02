# ADR 0011: UI i18n strategy

## Status
Accepted (W8 synthesis, 2026-12-02).

## Context
- The product UI must ship with pt-BR as default plus en and es, and accept new locales with no code change (brief PART G).
- References: OpenBot documents its i18n approach in `docs/i18n.md` (openbot d423a107; ideas only, PolyForm Noncommercial); VS Code uses NLS message bundles per extension (track-ide). Track-design implemented flat-key JSON dictionaries with an ICU subset in the mockup and proved "add a locale" with a throwaway `fr.json` (build 151,178 bytes, test OK, zero code changes; track-design REPORT section 11).
- The app is SwiftUI (ADR 0001). Apple's String Catalogs (`.xcstrings`) are the platform default, but they are Xcode-centric, are not shared with the HTML mockup and GenUI hosts, and cannot be tested on Linux CI.

## Decision
1. One flat-key JSON file per locale at repo root: `locales/<bcp47>.json` (`pt-BR.json`, `en.json`, `es.json`). Each file names itself with `meta.name`. Files are discovered by glob in L10nKit, the mockup build and both tests.
2. Message syntax: ICU subset `{name}`, `{n, plural, =N {..} one {# ..} other {..}}`, `{x, select, .. other {..}}`. Plural categories follow CLDR (`PluralRules.swift`, sourced from unicode-org/cldr `plurals.xml`, fetched 2026-12-02).
3. Numbers, currency and dates are formatted by the runtime with the active locale (Foundation in Swift, `Intl` in the mockup). Dictionaries never contain formatted numbers. Money is int64 micro-USD and is shown with 2 to 4 fraction digits.
4. Missing key fallback: active -> base language (es-MX -> es) -> en -> key literal (logged once).
5. Locale resolution: workspace override > user setting > system preferred languages (exact tag, then language; pt-BR wins a Portuguese tie) > pt-BR.
6. Settings has a language switcher (user level) and a per-workspace override; `config.json` key `locale` accepts `"auto"` or a BCP-47 tag (`config/config.schema.json`).
7. GenUI components receive the locale in the host context (`packages/genui/Sources/GenUIKit/HostContext.swift`); built-in labels (Cancel, Submit) come from the dictionary; agent-authored text is shown as authored.
8. Mascot copy (`mascot.*`) is written natively per locale, not translated (`docs/mascot.md`).
9. Parity test is the gate: same key set as `en.json`, same placeholders, plural keys keep `other` (`packages/i18n/Tests/L10nKitTests/LocaleParityTests.swift`, `apps/macos/mockup/src/test_i18n.py`).

## Considered alternatives
- Apple String Catalogs only: rejected for the shared source of truth and Linux testability; can be generated from the JSON later if Xcode tooling (export for translators) is needed.
- Full ICU MessageFormat library: rejected for MVP; the subset covers the 6 plural keys and all interpolations measured in the mockup. Revisit if translators need `selectordinal` or nested formats.
- Nested JSON keys: rejected; flat dot-keys make parity diffs and grep simpler.
- Fallback pt-BR -> en -> key: kept for pt-BR (the brief's chain); generalized to active -> base -> en.

## Consequences
- Adding a language = one JSON file plus one test run (plus one plural rule case if the language is new to `PluralRules.swift`). Documented in `packages/i18n/README.md`.
- The Swift app bundles `locales/*.json` as resources; the build phase must copy the repo-root folder (XcodeGen `resources` entry in M9).
- Translators work in JSON, not XLIFF; a converter is a later task.
- `NumberFormatter` currency formatting differed on Linux (ignored max fraction digits); L10nKit uses `Decimal.FormatStyle.Currency` and tests exact strings.

## Links to code and sources
- `locales/pt-BR.json`, `locales/en.json`, `locales/es.json` (226 keys each, 6 plural keys; measured 2026-12-02)
- `packages/i18n/Sources/L10nKit/*.swift`, tests: 17 tests, 0 failures (Docker swift:latest 6.4.3, 2026-12-02)
- `apps/macos/mockup/src/app.js:37-70` (lookup + ICU subset), `app.js:874, 892` (workspace override, effective locale)
- CLDR plural rules: https://github.com/unicode-org/cldr/blob/main/common/supplemental/plurals.xml (accessed 2026-12-02)
- agent-studio `track-design/REPORT.md` section 11; `track-chat-a/REPORT.md` section 5 (OpenBot i18n)
- Spec: `specs/M9-ui-i18n.md`
