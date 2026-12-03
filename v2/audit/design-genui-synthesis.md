# Audit: DESIGN + GenUI + i18n and integrity of the v1 synthesis

Date: 2026-12-02. Repo `agent-studio` (v1) was read only. All paths are repo-relative to `agent-studio/` unless prefixed `runtime/`.
Not audited: `kmp-ai-studio/apps/macos/mockup/index.html` (being rebuilt by another agent).
Tags: [MEASURED] I ran it, [INFERENCE] reasoning plus a validation, [UNVERIFIED] not checked.

## 0. Verdict in six lines

1. Mechanical compliance with the brief is high (13 sections, 12 ADRs, 10 specs, numbers largely consistent, tests really pass).
2. The headline "78 tests" is true [MEASURED] but depth is uneven. Mutation testing found two real safety gaps (§3).
3. The v1 design system is one palette in two modes. The owner now requires 9 themes, and v1 has no semantic token layer or per-theme contrast gate for them (§6).
4. The GenUI choice (closed native catalog plus a locked-down HTML escape hatch) is still defensible in Dec 2026, but v1 never mentions A2UI or AG-UI, and its MCP Apps pin is a stale `draft` path (§5).
5. 40-47 junior-days is a package-ready number, not a product estimate. A realistic range is 110-170 person-days for a closed beta (§7).
6. The executive summary describes the repo, not the product. It never says why a KMP developer would switch (§8).

## 1. Scorecard vs brief

Depth: 0 absent, 1 named only, 2 specified, 3 specified and exercised by code/tests/measurement.

| Brief item | Covered | Depth | Evidence and gap |
|---|---|---|---|
| F: modern chat study (hierarchy, spacing, type, radius, shadow, empty/error/loading) | yes | 2 | `synth/sections/09-design.md` covers tokens and states. It is a design write-up, not a study of named competitors' UI. |
| F: palette, stone/jewel, CSS tokens, AA contrast | yes | 3 | `track-design/contrast-report.json` has 58 pairs, 0 AA fails. `scripts/test-all.sh` re-ran it [MEASURED] `contrast PASS FAILS: 0`. Only one palette in two modes. |
| F: layout (sidebar, chat, devices, code panel, bars, shortcuts, 1440px, responsive) | yes | 2 | Code panel is in the v1 layout. The owner has since made code an on-demand read-only review step (CONTEXT product truth #2). The v1 layout conflicts. |
| F: single HTML mockup | yes (not audited here) | n/a | Excluded from scope. |
| F: mascot, 3 moods, voice guide | yes | 2 | v1 mascot is a stone. The owner now wants Berilo/Beryl, with idle/thinking/success. Renaming is not enough, because v1 mood names are neutral/thinking/success. |
| G: pt-BR default, en, es, no code change per locale | yes | 3 | 226 keys in each of the 3 files [MEASURED]. 17 L10nKit tests pass. |
| G: ICU plurals, Intl dates/numbers/currency, fallback chain | partial | 2 | Plurals: 6 plural keys. Currency and date formatting are specified, but there is no Swift test with real `FormatStyle` (Foundation on Linux differs). |
| G: switcher in Settings, system auto-detect, per-workspace override | spec only | 1 | Specified in `kmp-ai-studio/specs/M9-ui-i18n.md`. No code. |
| G: mascot copy native per locale | yes | 2 | Documented. Native-speaker review is a milestone step, not done. |
| G: add a language in under 30 minutes | claimed | 3 | `synth/sections/10-i18n.md:89` records a throwaway `fr.json` build. See mismatch N6 (byte counts). |
| GenUI: message format, catalog, validator, renderer, event bridge, themes, streaming, security | yes | 3 for validator/bridge/streaming; 1 for renderer | Validator, EventBridge and partial streaming have real tests. The SwiftUI renderer and WKWebView are macOS-only and untested. `SandboxPolicy` is only tested as constants. |
| Round limit (configurable) | yes | 3 | 30 AgentKit tests. Mutation M1 was caught (§3). |
| Junior-friendly specs (goal, prereqs, numbered steps with commands, expected, troubleshooting, DoD) | yes | 2 | Headings present in the specs I sampled (M6 `kmp-ai-studio/specs/M6-genui.md:13-39`). Spec size is 41-86 lines. M4 (41 lines) and M5 (42 lines) are thin for "zero questions", given two device pipelines. |
| 11 mandatory ADRs | yes, 12 delivered | 2 | `kmp-ai-studio/docs/adr/README.md:5` and `synth/sections/12-adrs-and-files.md:7` say 11 mandated plus 0012. Matches the brief list. |
| Final format, 13 sections | yes | 3 | `synth/FINAL-REPORT.md` headings 1-13 (lines 5, 18, 93, 551, 679, 826, 933, 1109, 1293, 1433, 1545, 1697, 1853) plus Appendix A. |
| Exec summary max 20 lines | yes, but gamed | 2 | `synth/sections/01-executive-summary.md` is 18 lines, but each item holds 34-72 words (212-479 chars). Readable length is about 520 words. It meets the letter, not the intent. |

## 2. Cross-section consistency

Grepped across `synth/sections`, `kmp-ai-studio/docs`, `specs`, `README.md`.

Consistent [MEASURED]:
- Sonnet worked example $5.64: `synth/sections/04-business.md:~70`, `synth/sections/08-cost-performance.md:~100`, `kmp-ai-studio/docs/mvp-1000-devs.md:60`. Arithmetic checked. Haiku 0.075+0.014+0.20 = $0.289. Opus 3.00+0.28+8.00 = $11.28. Fable 6.00+0.28+16.00 = $22.28.
- Seats: Starter $19 (1-5), Team $39 (2-50), Enterprise $79 from 20 seats (`kmp-ai-studio/docs/adr/0007-business-plans-and-byok.md:14`, `kmp-ai-studio/docs/business-plans.md:18`, `synth/sections/04-business.md:44`).
- Cache multipliers: 0.05x Sonnet/Opus 5.5, 0.025x Fable, 0.1x Haiku. The price table (`kmp-ai-studio/packages/agent/Sources/AgentKit/Resources/price-table.json`) uses permille 50/50/25/100. Matches `kmp-ai-studio/docs/business-plans.md:32-33` and `synth/sections/08-cost-performance.md:98`.
- 226 keys x 3 locales: measured by JSON load. `synth/sections/01-executive-summary.md:14`, `synth/sections/12-adrs-and-files.md:69-71` and `kmp-ai-studio/docs/adr/0011-ui-i18n-strategy.md:35` agree.
- Effort sum: M0 1, M1 6, M2 2, M3 5-7, M4 5, M5 5, M6 5, M7 4, M8 4, M9 3 gives 40-42, plus provider billing 3-5 gives 43-47. `kmp-ai-studio/docs/milestones.md:18` says 40-47, which is right as a range, but the "40" lower bound drops provider billing (3-5) and `synth/sections/11-macos-blueprint.md:105` repeats it.

Mismatches and weak spots:

| # | Where | Problem | Severity |
|---|---|---|---|
| N1 | `synth/sections/01-executive-summary.md:15`, `README.md:99` ("78 tests") | True in total (30+22+9+17 = 78 [MEASURED]) but the README says 78 tests across "4 Swift packages". The 4 packages are agent, genui, devices, i18n, and that is consistent. Sub-claim "Swift 6.4.3" was not rechecked [UNVERIFIED]. | Low |
| N2 | `synth/sections/07-genui.md` (catalog "11 components") vs `kmp-ai-studio/packages/genui/Tests/.../*.swift` `testCatalogHasAtLeast8Components` | The test only asserts a floor of 8, so deleting 3 components would pass. | Medium |
| N3 | `synth/sections/04-business.md:75` "superseded" Fable $21.08 vs $22.28 | Documented as superseded, fine. But 4 other tracks' figures are quoted as "losers" in-line, which makes grep-based checks noisy. Keep a single conflict register. | Low |
| N4 | `synth/sections/04-business.md:66-70` | $5.64 assumes the whole 0.6M uncached input is written to cache once at 1.25x. The doc tags [INFERENCE], but the exec summary and `docs/mvp-1000-devs.md:60` quote $5.64 as a plain number. The Haiku default is $0.289, so the headline is a 20x range depending on model. | Medium |
| N5 | `docs/mvp-1000-devs.md:60` | Overage "$44.40 billed as $51.06 (x1.15)" is arithmetically right (44.40 x 1.15 = 51.06). But "list + 15%" is called a managed-pool policy in `docs/business-plans.md:20` and "policy to confirm with counsel" in the doc. That is a pricing guess presented in a table. | Low |
| N6 | `synth/sections/10-i18n.md:89` (fr.json build 151,178 bytes) vs `synth/sections/13-sources.md:261` (index.html 142,917 bytes) | Different byte counts for different runs, not a conflict. But the mockup is being rebuilt, so both numbers are obsolete. | Info |
| N7 | `synth/sections/01-executive-summary.md` "25 rounds read/chat, 80 write" (`README.md:35`) | Brief example says 25 default. 80 for write is a v1 choice. I did not find a source that justifies 80. Mark it [INFERENCE] with a measured distribution of rounds per task from real traces. | Medium |
| N8 | v1 vs owner truth | Everything v1 says about GenUI playground, code panel, 4 mood names and stone mascot conflicts with owner truth #1, #2, #8. The synthesis cannot be quoted as current without the override list. | High for v2 |

## 3. Real test run [MEASURED]

Method: `rsync` of `kmp-ai-studio` (excluding `.build`) into `runtime/kmp-ai-studio-copy`, then `bash scripts/test-all.sh` there (docker `swift:latest`). Log: `runtime/test-all.log`. Nothing was run in the repo.

| Package | Claimed | Actual | Result |
|---|---|---|---|
| agent | 30 | 30 | PASS, 0 failures |
| genui | 22 | 22 | PASS |
| devices | 9 | 9 | PASS |
| i18n (L10nKit) | 17 | 17 | PASS |
| contrast check | 0 AA fails | FAILS: 0 | PASS |
| mockup-i18n parity | OK | OK | PASS |
| Total | 78 | 78 | exit 0 |

Claim confirmed. Quality was tested by mutation (edit in the copy only; script `runtime/mutate.sh`, each run restores the file):

| Mutation | Expected to break | Result |
|---|---|---|
| M1 `>=` to `>` on the round limit (`AgentLoop.swift`) | round-cap tests | Caught: 6 failures in `testStopsAtMaxRoundsThenWrapsUp`, `testWrapUpIsCappedAtThreeRoundsAndIgnoresTools`. Good. |
| M3 Android screencap via `shell` instead of `exec-out` (the known CRLF corruption bug) | argv test | Caught, but only by an exact-argv string test (`DeviceKitTests.swift:58`). It checks the command string, not behavior. |
| M2 remove `href` from the forbidden-key list in the GenUI validator | forbidden-key test | Survived: 22 tests, 0 failures. Either `href` is covered by another rule (then the line is dead) or the test does not exercise it. |
| M4 approval handler missing means allow instead of deny (fail-open) | approval tests | Survived: 30 tests, 0 failures. A fail-open permission default is not covered. This is the most serious gap. [INFERENCE] The mutation applied (the script aborts on no-change); confirm by diffing the copy in a rerun. |

Judgement:
- Real behavior: agent loop round/wrap-up logic, cost arithmetic (micro-USD, exact value 5 640 000 asserted), L10n fallback and plurals, GenUI size/depth/URL/ID validation, EventBridge source/gesture/rate checks, streaming partial type checks. These are meaningful.
- Trivial or tautological: Android/iOS controllers only build argv arrays. They never run `adb` or `xcrun simctl`. `testSandboxPolicy` asserts constants. `testSchemaFilesMatchCatalog` is a consistency check. Nothing exercises SwiftUI, WKWebView, or process execution (macOS-only, untested).
- Gaps to add: fail-closed approvals test, `href`/forbidden-key test per key, an exact catalog count (11), a golden-image or byte test for screencap with CRLF bytes, a real `adb` smoke test behind a flag.

## 4. Errors and weak claims

| Sev | Location | Issue | Fix |
|---|---|---|---|
| High | `kmp-ai-studio/packages/agent/Sources/AgentKit/AgentLoop.swift` (approval path) | Fail-open default is untested (M4). | Add test: no handler means deny. Keep deny the default. |
| High | `synth/sections/07-genui.md:14,175`, `synth/sections/02-methodology.md:61` | MCP Apps cited from `specification/draft/apps.mdx` at ext-apps `87bcdc8`. The live spec has a versioned file `specification/2026-01-26/apps.mdx` [checked 2026-12-02, github.com/modelcontextprotocol/ext-apps]. v1 itself says method names are not validated (`07-genui.md:168`). | Re-pin to the dated spec and validate each method name. |
| Medium | `synth/sections/07-genui.md:145-146` | Sandbox security rows are [UNVERIFIED], pending a macOS test. The CSP is a `<meta>` tag injected into HTML, and the MCP Apps spec expects the host to enforce CSP from the resource `_meta.ui.csp`, so a model-authored `<meta>` is weak. | Enforce CSP with `WKContentRuleList` or a custom URL scheme handler. Test it on macOS. |
| Medium | `07-genui.md:16` "Claude Desktop, Codex: No GenUI mechanism found" | Negative claim from tracks, no date, no URL. | Re-verify with the MCP Apps client matrix (§5). |
| Medium | `synth/sections/01-executive-summary.md` | Dense, no competitive thesis (§8). | Rewrite. |
| Medium | `kmp-ai-studio/specs/M4-*.md` (41 lines), `M5-*.md` (42 lines) | Too thin for a junior to run two device pipelines with zero questions. The Android and iOS device work is the hardest part of the product. | Expand to 120+ lines with failure tables (see §7). |
| Medium | `kmp-ai-studio/docs/design-system.md`, `packages/*` | The design system has one palette. See §6. | Theme layer. |
| Low | `synth/sections/04-business.md:66-75` | Single workload assumption (2.0M in, 70% cache hit, 0.4M out) is invented. Tagged [INFERENCE], but not validated against any real KMP session. | Measure on `JetBrains/kotlinconf-app` sessions. |
| Low | `synth/progress.md` / CONTEXT call counts | Business track had 10 API calls and cost 5, devices 28. Pricing and device claims rest on thin primary research. | Re-verify prices live (v2 `market/`). |

## 5. GenUI: standards in Dec 2026 and the catalog decision

Live checks, access date 2026-12-02:
- MCP Apps (SEP-1865): spec in `github.com/modelcontextprotocol/ext-apps`, dated file `specification/2026-01-26/apps.mdx`. It defines `ui://` resources with `text/html;profile=mcp-app`, a double-iframe sandbox with `allow-scripts allow-same-origin`, JSON-RPC over postMessage (`ui/initialize`, `ui/message`, `ui/open-link`, `ui/update-model-context`, `ui/request-display-mode`, `ui/notifications/size-changed`), `hostContext` with `theme` (light/dark) and `styles` variables, `displayMode` (inline/fullscreen/pip), and CSP domains per resource. App-originated `tools/call` is gated by tool `visibility`. Note this is a web iframe model, while v1 uses a WKWebView message handler named `genui`. v1 is therefore not MCP Apps compatible on the wire unless a JSON-RPC shim is written.
- OpenAI Apps SDK, Google A2UI, AG-UI (CopilotKit): I searched and fetched announcement pages, but I did not obtain a primary page I could quote for version or adoption numbers in this run. Treat their maturity and adoption as [UNVERIFIED]. Validation: open `developers.openai.com/apps-sdk`, `github.com/google/A2UI`, `docs.ag-ui.com`, and the MCP Apps client matrix at `modelcontextprotocol.io/extensions/client-matrix`, and record version, date, and which clients render them. v1 does not cite A2UI or AG-UI at all (grep over `synth/sections`, `kmp-ai-studio`: no hits).
- Relevance: A2UI is the closest design to v1's choice (declarative component catalog, native rendering, no arbitrary code). AG-UI is an agent-to-frontend event transport, orthogonal to the catalog. MCP Apps is what third-party MCP servers will ship if they want UI.

Is "11-component closed catalog + WKWebView escape hatch" still right? Yes for the product as the owner now defines it, with changes:
1. The owner removed the GenUI playground, so the catalog should be framed as the rendering layer for first-party result cards only: device-run card (building/installing/launching with progress), test results, diff summary, cost card, Gradle failure card, approval card. v1's catalog already has fixtures such as `gradle`, `logcat`, `screenshot`, `install`, `launch`, `progress`, `table`, `form` (names in `kmp-ai-studio/packages/genui/Sources/GenUIKit/Catalog.swift`), so about 8 of the 11 map directly. A diff summary and cost card need checking.
2. Do not let the model emit these as free JSON. The agent loop should emit typed tool results, and the host should map them to cards. Model-authored GenUI becomes optional, which cuts security surface and tokens.
3. Make the catalog schema A2UI-shaped (component tree with ids, data model binding), so a future A2UI renderer is a mapping, not a rewrite. [INFERENCE] validate against the A2UI spec once read.
4. Keep the `ui://` path off by default. It matters only if the product hosts third-party MCP servers. Ship it behind a setting after the CSP test passes on macOS.
5. Themes: GenUI components must read the same semantic tokens as chat (§6) and `hostContext.theme`/`styles` equivalents should be derived from the active theme.

## 6. Design system vs the owner's theme requirement

Owner truth #6: default dark/light plus Dracula, Nord, One Dark, GitHub Dark/Light, Solarized Dark, Tokyo Night, re-skinning chat, code and device preview.

v1 state: `synth/sections/09-design.md` and `track-design/contrast-report.json`: one "stone + jewel" palette, dark and light, 58 contrast pairs, 0 failures. Greps for dracula, nord, solarized, tokyo, one dark in `synth`, `kmp-ai-studio`, `track-design/REPORT.md` found no theme definitions (`PRODUCT.md` is the owner source).

Gap: v1 tokens are a palette, not a semantic map. To support 10 themes you need:
1. A semantic token contract (about 40 roles): `bg.app`, `bg.surface`, `bg.elevated`, `fg.primary/secondary/muted`, `border`, `accent`, `accent.fg`, `state.ok/warn/err/info`, `selection`, `focus-ring`, plus `code.*` roles (keyword, string, number, comment, type, function, annotation, KDoc tag, link) and `device.bezel`/`device.chrome`. Everything in chat, GenUI cards, the code viewer and device frame references only these.
2. A per-theme file (JSON) that fills each role, validated by schema, so adding a theme is one file plus one test, the same promise as i18n.
3. A contrast gate per theme: reuse the `contrast-report` method for each theme across the required pairs (text on surface, accent on surface, state on surface, every syntax role on the code background, selection). Official palettes (Dracula comment, Solarized muted tones, Nord `nord3` comment) fail AA in places [INFERENCE: validate by running the existing script over each palette]. Decide per theme: fix the role mapping, or declare an exception list, instead of silently shipping.
4. Code highlighting: the owner needs Kotlin syntax colors and KDoc quick-doc. Syntax roles must come from the theme, not a separate highlighter theme. Practical route: use Tree-sitter Kotlin or a TextMate grammar and map scopes to the roles.
5. Import as a feature: VS Code themes are JSON with `colors` and `tokenColors`, JetBrains themes are `.theme.json`/`.icls`. A mapper to the semantic roles would let users bring their own Android Studio scheme, which matters for a KMP developer coming from IntelliJ. This is optional and not in v1. [INFERENCE] The schemas are public. Validate on a sample of the official Dracula and Nord VS Code JSON.
6. Device preview re-skin means the app chrome and frame color change, but the simulator pixels do not. Only the bezel, toolbar and background can follow the theme.
7. Mascot: moods idle/thinking/success must use roles, not hex, or it breaks on themes. This also conflicts with v1's stone mascot colors.
8. Persist theme in Settings (owner #4), plus follow-system for default dark/light.

## 7. Estimate realism

v1: 40-47 junior-days (`kmp-ai-studio/docs/milestones.md:18`). The "effort" column is the cost to finish the spec on top of "package ready" Swift libraries, and M1 (6 days) covers an entire macOS chat app shell.

What is in the scope: a native SwiftUI app (chat, persistence, streaming, settings, file explorer, rules, code viewer with Kotlin highlighting and KDoc hover, 10 themes), an agent loop with tools, approvals and cancellation, unified billing with a backend, two device pipelines (Android emulator streaming plus input, iOS simulator with `simctl` and no official frame stream), GenUI renderer, i18n, notarized distribution.

Why it is too low [INFERENCE]:
- M4 5 days and M5 5 days for embedded device views. v1's own devices section (`synth/sections/06-devices.md`) lists mirroring as a difficulty matrix item. The hard part, getting frames of the iOS simulator into your own window at usable latency, has no 5-day answer. Embedding is not scrcpy-in-a-window. My v2 runtime folder already contains emulator measurements (see `runtime/android-measurements*.json`) for a separate task.
- M3 billing at 5-7 days for a product with seats, pools and caps involves a backend, auth, Stripe, tax. It is weeks, not days, and v1 itself says it needs partner agreements.
- No time for notarization, auto-update, crash reporting, accessibility, or QA across macOS versions.
- Junior-day assumes the junior has no unknowns. Tests exist only for pure Swift logic, so most of the integration risk sits in untested macOS code.

Corrected estimate (person-days, one competent macOS developer, closed beta):

| Milestone | v1 | Proposed | Reason |
|---|---|---|---|
| M0 | 1 | 2 | CI, signing identity, repo setup |
| M1 chat + settings + explorer + code viewer | 6 | 25-30 | The product shell. Includes persistence, streaming, rules, viewer and hover docs |
| M2 agent | 2 | 8-12 | Tool execution sandbox, approvals UI, cancellation |
| M3 billing | 5-7 (+3-5) | 15-25 | Backend, Stripe, tax. Or defer by shipping BYOK only |
| M4 Android | 5 | 12-18 | Frame stream, input, build/install/run flow, errors |
| M5 iOS | 5 | 15-25 | Highest risk. Needs a spike first |
| M6 cards | 5 | 6-8 | Smaller if the catalog is restricted to first-party cards |
| M7 cost | 4 | 4-6 | Plausible |
| M8 design and themes | 4 | 10-14 | 10 themes, contrast gates, mascot animation |
| M9 i18n | 3 | 4-5 | Native review, pluralization edge cases |
| Release, notarization, QA | 0 | 8-12 | Missing |
| Total | 40-47 | about 110-165 (plus risk) | |

With two developers, a 10-12 week closed beta is plausible, not 8-10 days of calendar time. Re-estimate after a 3-day iOS frame spike.

## 8. Executive summary critique

`synth/sections/01-executive-summary.md` (18 lines) lists decisions (rounds, money in micro-USD, i18n keys, tests, effort) in an engineering voice. It does not state: the target user, the pain, what Android Studio plus Gemini, Cursor, Claude Code or Codex fail to do for a KMP developer, and why a user would pay or switch. `synth/sections/03b-competitors.md` covers Continue, Open WebUI, LibreChat. Android Studio, Gemini, Junie, Cursor and Claude Code get no comparison table (grep on 01 and 03b shows no matches for Android Studio/Gemini/Cursor).

v2 summary must contain:
1. One sentence on the user and job: KMP developer who needs to change shared Kotlin and see it on iOS and Android without opening two IDEs.
2. Table-stakes list for Dec 2026 (what every incumbent already does) so the reader knows what is not a differentiator.
3. Three evidenced incumbent weaknesses with URLs and dates (from `market/` and `verify/`).
4. The winning capability, concretely: a single chat-driven agent loop that builds, installs, launches and checks both platforms with embedded device views and structured result cards, working from pinned files and project rules without reading the whole tree.
5. What is not promised: not an IDE, no editor.
6. The cost per developer per month at the default model, with its assumption and range across models ($0.29 to $22.28 for the same workload).
7. What is proven (78 tests, mutation-checked) versus unproven (device streaming, notarization, sandbox).
8. Risks and the top three spikes. Estimate range from §7.

## 9. Decision review

| ADR | Verdict | Reasoning |
|---|---|---|
| 0001 native SwiftUI vs Tauri vs Electron | KEEP | Embedded simulator views, WKWebView control and macOS-only toolchain support native. Cost: macOS-only market, no Windows/Linux Android developers. State that explicitly. Re-check the estimate (§7). |
| 0002 chat store and persistence | REVISE | Must support multiple conversations with distinct states (owner #7) and a file explorer separate from the chat list (#3). Confirm the store schema holds per-conversation state (device run, review), not only messages. |
| 0004 GenUI protocol | REVISE | Keep closed catalog. Re-pin MCP Apps to the dated spec, add A2UI shape alignment, make first-party cards come from typed tool results, `ui://` off by default (§5). |
| 0008 telemetry and privacy | KEEP, with a check | Privacy-first default is right for a tool that reads private code. Check it against the cost ledger (opt-in medians) and BYOK paths. [UNVERIFIED: I read the filename only, not the whole ADR body in this pass.] |
| 0010 design system, layout, mascot | REVERSE in parts | Stone mascot and single palette are superseded by Berilo/Beryl and 10 themes. The code panel in the layout conflicts with on-demand read-only review. Rewrite as a semantic-token ADR. |
| 0011 UI i18n | KEEP | Strongest delivered area: flat keys, CLDR plurals, fallback, parity test, 17 tests. Add `es` and `pt-BR` mascot names Berilo/Beryl, theme names, and Settings language persisted. Keep add-a-locale test. |

## 10. Keep list and ideas to beat the market

Keep (strongest findings):
1. Money as int64 micro-USD with a versioned price table (`kmp-ai-studio/packages/agent/Sources/AgentKit/Resources/price-table.json`). Worked example asserted exactly at 5 640 000 micro-USD.
2. Five-bucket token cost model (uncached, cache read, cache write, output, plus reasoning) in `kmp-ai-studio/docs/adr/0009-cost-and-performance-optimization.md:7`. Cache break-even analysis is correct arithmetic (1.25 + 0.05 < 2.0 for two uses).
3. Agent loop that counts rounds in the host with a capped wrap-up and per-session `/rounds N` (mutation M1 caught).
4. Layered config with admin ceiling (`AgentKit/Config.swift:94-97`).
5. GenUI validator: size cap before parsing, depth cap, URL policy by type, rejected raw HTML, ID rules (22 tests).
6. EventBridge: source check, user-gesture requirement, rate limit, path traversal check.
7. Streaming partial-to-complete with type checks on partials, which most chat UIs skip.
8. i18n: 226 keys x 3 locales, parity script, CLDR plural keys, add-a-locale in one file plus one test.
9. 58-pair contrast report with a runnable check inside `test-all.sh`.
10. One-command Docker test pipeline that works on Linux (re-run cleanly [MEASURED]).
11. Conflict register in `synth/decisions.md` that shows superseded figures and why.
12. License hygiene: OpenBot is PolyForm Noncommercial, so copy ideas and constants only (`synth/sections/07-genui.md:18`).

Ideas to beat the market from this area:
- Result cards instead of walls of text. A device-run card (build, install, launch, screenshot, logcat tail, "retry on other device") is something Cursor, Claude Code and Codex do not present natively for mobile. Android Studio has the runner, but not as an agent-readable, chat-embedded artifact. [INFERENCE] validate in v2 `market/` with a feature check of each.
- Theme import from the user's Android Studio/IntelliJ scheme and VS Code, so the app feels like their IDE on day one.
- KDoc hover and Kotlin highlighting in a read-only review view, tied to the agent's diff, with "accept/reject" on hunks. That gives review without being an editor.
- Cost card per run with the estimate shown before running (v1 already designs the estimator), a visible differentiator against subscription tools with opaque limits.
- Locale-native mascot voice and full pt-BR/es UI. Incumbents ship English-first, which is a real gap for Brazilian and Latin American teams (needs market evidence in v2).
- A2UI-shaped catalog so the same cards can render in other hosts later.
