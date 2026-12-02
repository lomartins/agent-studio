# M9: UI i18n (pt-BR default, plus en and es)

**Depends on:** ADR 0011; M1 (app shell); M8 (layout strings exist)

**Files touched:**
- `locales/*.json`
- `packages/i18n/**` (L10nKit, already implemented with tests)
- `apps/macos/project.yml` (bundle `locales/` as a resource folder)
- `apps/macos/KMPAIStudio/L10n/L10n.swift` (new: app-wide `Localizer` environment value)
- `apps/macos/KMPAIStudio/Settings/LanguageSettingsView.swift` (new)

**Estimated effort:** 3 junior-days

## Goal
Every user-facing string in the app comes from `locales/<code>.json` through L10nKit; pt-BR is the default; en and es ship; users switch language in Settings, override per workspace, and the app follows the system language when it is shipped.

## Prerequisites
- macOS 14+ with Xcode 16+, or Docker on Linux for the package tests.
- Read `docs/adr/0011-ui-i18n-strategy.md` and `packages/i18n/README.md`.

## Steps
1. Confirm the package passes:
   ```
   cd packages/i18n && swift test            # macOS
   # Linux, from repo root:
   docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp -v "$PWD":/w -w /w/packages/i18n swift:latest swift test
   ```
   Expected: `Executed 17 tests, with 0 failures`.
2. Bundle dictionaries: in `apps/macos/project.yml` under the app target add `resources: - path: ../../locales, type: folder` and regenerate (`cd apps/macos && xcodegen generate`). In the built app check `Contents/Resources/locales/pt-BR.json` exists.
3. Create `L10n.swift`: load `LocaleCatalog.load(directory: Bundle.main.url(forResource: "locales", withExtension: nil)!)` once at launch; compute the active code with `LocaleResolver.resolve(workspaceOverride:userSetting:systemPreferred: Locale.preferredLanguages, available: catalog.codes)`; expose a `Localizer` through a SwiftUI `EnvironmentValues` key `\.l10n`; add `func t(_ key: String, _ args: [String: MessageValue] = [:]) -> String`.
4. Replace every literal in views with `l10n.t("key")`. Use the same keys as the mockup (`apps/macos/mockup/src/template.html` `data-i18n` attributes). New strings: add the key to all three JSON files in the same commit.
5. Settings > General > Language: `Picker` with `System (auto)` + one row per `catalog.codes` showing `meta.name`. Store in `UserDefaults` key `locale` (`"auto"` or a code). Workspace settings: `Picker` with `Inherit` + codes, stored in `.kmp-ai-studio/config.json` key `locale`.
6. Re-render on change: hold the active `Localizer` in an `@Observable` object; changing language replaces it, which re-renders all views (no restart).
7. Pass the locale to GenUI: set `HostContext.locale` (packages/genui) to the active code on every render and on change.
8. Grep gate for hardcoded strings: `rg -n 'Text\("[A-Za-z]' apps/macos/KMPAIStudio` must return 0 lines (use `Text(verbatim:)` only for code, paths and model output). Add it to CI.
9. Add a language end-to-end once to prove the path (then delete it): `cp locales/en.json locales/fr.json`, set `"meta.name": "Français"`, run step 1 and `python3 apps/macos/mockup/src/test_i18n.py`, launch the app, see "Français" in the picker.

## Expected result
- Fresh install on a pt-BR or unsupported-language Mac shows pt-BR. On an es-AR Mac shows es. Workspace override beats user setting.
- Switching language updates every visible string immediately, including GenUI built-in labels, dates, numbers and costs (`US$ 5,64` in pt-BR, `$5.64` in en).
- Missing key in pt-BR shows the en text and logs one warning.

## Troubleshooting
- `noLocaleFiles` at launch: the `locales` folder was not copied; check the XcodeGen resource entry is `type: folder` and regenerate.
- Parity test fails with "missing keys": add the key to every locale file; the error lists the key names.
- Plural shows the wrong form for a new language: add the CLDR rule to `PluralRules.swift` and a test; unknown languages always use `other`.
- Currency shows `$0.00` for tiny amounts: use `L10nFormatters.currency(micro:)`, not `NumberFormatter`.

## Definition of Done
- [ ] Package tests: `Executed 17 tests, with 0 failures` (or more), parity test included.
- [ ] Hardcoded-string grep gate returns 0 and runs in CI.
- [ ] Language picker (user) and workspace override work; system auto-detect verified with `defaults write -g AppleLanguages '("es-AR")'` and relaunch (restore afterwards).
- [ ] GenUI receives the locale in the host context.
- [ ] "Add a language" walkthrough in `packages/i18n/README.md` executed once in under 30 minutes.
