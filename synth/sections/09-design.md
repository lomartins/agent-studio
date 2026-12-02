## 9. Design system, layout, HTML mockup and stone mascot

Source track: `track-design/` (W7, DONE 2026-12-02). Synthesis re-ran every check on the copy in `kmp-ai-studio/apps/macos/mockup/` and fixed three defects (9.6). Full token and layout detail: `kmp-ai-studio/docs/design-system.md`; decision: ADR 0010.

### 9.1 What makes the chat feel modern (evidence-backed rules)

Each rule is tied to measured reference code or a measured value (track-design REPORT section 3):

1. One accent hue over neutral surfaces. OpenBot: `--openbot-bg-native-canvas: #141414; --openbot-accent: #007cf7` (`packages/brand/src/tokens.css:4-10,132` @ openbot d423a107). Paperclip: chroma-0 neutrals plus one primary (`ui/src/index.css:227-251` @ paperclip 0abb7834). Ours: jade-tinted neutrals plus jade primary; primary on surface 9.07:1 dark, 5.28:1 light.
2. Elevation by surface steps in dark mode (`--c-surface`, `-2`, `-3`), shadows only in light mode.
3. Radius scale 6 / 10 / 16. Composer and bubbles 16, matching Paperclip `--radius-task-composer: 16px` (`index.css:513`) and OpenBot `--openbot-radius-grouped: 16px`.
4. System font first (`-apple-system, 'SF Pro Text', system-ui`), UI 13px, chat 14.5px, line-height 1.55 (`styles.css:5-7`). No web font: Paperclip ships Inter (`index.css:157`); a macOS app does not need it.
5. Streaming is the primary micro-interaction: thinking mascot until the first token, token append at ~30 ms, Send becomes Stop, `Esc` stops, `aria-live="polite"`, reduced motion honored (`styles.css:243`).
6. Designed states: empty (mascot + 3 suggestions), loading (device skeleton 1.2 s), error (inline card, Retry), limit reached (Continue +50% / Stop), empty logs, empty event log.
7. Cost and rounds visible without a menu: strip above the composer (`Rodadas 3/25` + bar + Cancel), cost line under the composer, status bar repeats both.
8. Shortcuts shown as glyphs; handlers accept Cmd or Ctrl (`app.js:934` `e.metaKey || e.ctrlKey` in the track copy).
9. Color is never the only cue (V/D/I/W/E letters on log levels, text on errors).

Motion tokens copied as numbers, not code: Paperclip `--motion-ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1); --motion-duration-instant: 80ms; --motion-duration-fast: 160ms` (`ui/src/motion-tokens.css:4-8`). Ours: `--ease-out cubic-bezier(.16,1,.3,1)`, 80 / 160 / 240 ms.

### 9.2 Palette (stone + jewel) and measured contrast

Neutrals basalt (dark) and marble (light); primary jade; secondary amethyst; accent citrine; states emerald, citrine, ruby, sapphire. Verbatim excerpt of the generated tokens (`apps/macos/mockup/src/tokens.palette.css`, 21 `--c-*` tokens):

```css
:root[data-theme="dark"] { --c-bg:#0E1312; --c-surface:#151C1A; --c-surface-2:#1D2724; --c-surface-3:#26322F;
  --c-border:#6B7F79; --c-border-subtle:#2A3733; --c-text:#E8EFED; --c-text-muted:#A3B3AE; --c-text-faint:#7F918B;
  --c-primary:#34D3A5; --c-on-primary:#04120D; --c-secondary:#B49CFF; --c-accent:#F3BE55;
  --c-success:#6FD87A; --c-warning:#F3BE55; --c-error:#FF7A88; --c-info:#79B2FF; --c-focus:#7FE8C8; }
```

Measured, synthesis re-run 2026-12-02: `python3 kmp-ai-studio/apps/macos/mockup/tools/contrast.py` -> last line `FAILS: 0` (closest pass: `primary #0B7A63 on surface-2 #E9EFED` = 4.53 against a 3.0 UI minimum).

| Pair | Dark | Light | Min |
|---|---|---|---|
| text / surface | 14.84 | 17.76 | 4.5 |
| text-faint / surface | 5.22 | 5.40 | 4.5 |
| on-primary / primary | 10.03 | 5.28 | 4.5 |
| error / surface | 6.92 | 6.45 | 4.5 |
| border / surface (control) | 4.07 | 3.45 | 3.0 |

Thresholds: WCAG 2.2 SC 1.4.3 (4.5:1 text) and SC 1.4.11 (3:1 UI components), w3.org Understanding pages, accessed 2026-12-02 by track-design.

Border decision: the first track draft used a dark border `#3B4B47` at 1.88:1 (FAIL); the token was split into `--c-border` (>= 3:1, controls) and `--c-border-subtle` (decorative). Paperclip's dark `--border: oklch(1 0 0 / 10%)` (`index.css:681-724`) is below 3:1 after alpha flattening [INFERENCE; validate: flatten 10% white over oklch(0.205 0 0) and run the pair through `contrast.py`].

### 9.3 Layout

Verbatim grid (`apps/macos/mockup/src/styles.css:57-58`):

```css
.app { display:grid; height:100vh; grid-template-columns:56px 264px minmax(520px,1fr) var(--dock-w); grid-template-rows:40px minmax(0,1fr) 24px;
  grid-template-areas:"title title title title" "rail side chat dock" "status status status status"; }
```

| Region | Size | Content | VS Code part (`layoutService.ts:22-32` @ vscode 045ab5fb) |
|---|---|---|---|
| Titlebar | 40 | workspace, palette `⌘⇧P`, theme, language | titlebar |
| Activity rail | 56 | chat, files, devices, GenUI, settings | activitybar |
| Sidebar | 264 | workspace switcher, New chat `⌘N`, sessions by day | sidebar |
| Chat | flex, min 520 | transcript, round strip, composer, model switcher, economy toggle, cost | editor |
| Right dock | 440, resizable | Devices (Android/iOS), Code, GenUI | auxiliarybar |
| Status bar | 24 | branch, target, rounds, session cost, locale, economy | statusbar |

Breakpoints `styles.css:248,256,265`: <=1199 dock overlay; <=899 sidebar to rail, dock bottom sheet; <=599 single column. Measured in synthesis with headless Chrome 1440x900: `scrollWidth > innerWidth` = false.

SwiftUI mapping: `NavigationSplitView` + `.inspector` (macOS 14) + 24pt status `HStack`. Tokens become a generated `Theme.swift` (M8 step 2), never hand-copied.

### 9.4 HTML mockup: required features and where they live

File: `kmp-ai-studio/apps/macos/mockup/index.html`, 143,110 bytes, built by `src/build.py` (inline CSS/JS/SVG + all locale JSON). Build output (measured): `OK: wrote .../index.html (143110 bytes); no external URLs`.

| Required feature | Code (in `apps/macos/mockup/src/`) | Runtime check (headless Chrome 1440x900, 2026-12-02) |
|---|---|---|
| Chat with fake streaming | `app.js:293` `streamInto()` | prompt "Rodar no Android" streamed a plan, a `gradle :composeApp:assembleDebug` tool row and a code block |
| Model switcher | `app.js:147-152` `MODELS`, `app.js:166` | Haiku 5.5 default with prices shown |
| Round control | `app.js:16` `DEFAULT_MAX_ROUNDS = 25`; `/rounds` parser `app.js:411` | strip read "Rondas 3/25" (es) after the run |
| Cost meter | `app.js:158` `costMicro()`, `app.js:184` `updateCost()` | "Mensaje 0,0011 US$ / Sesión 0,0011 US$", estimate for remaining rounds |
| Android + iOS tabs, mirroring placeholder | `app.js:485-550` | Android tab, "Pixel 8 API 35", placeholder "not running", Logcat chips V/D/I/W/E |
| GenUI panel, 3 sample components | `app.js:716` `renderGenUIInto()`, presets `app.js:734-741` (choice; form + metric + progress; table + metrics) | rendered in the GenUI tab |
| Theme toggle | `app.js:140` `data-theme` | dark/light/auto |
| pt-BR/en/es toggle | `template.html:49` `#sel-lang`; `app.js:812, 892` | 49 `data-i18n` nodes; 43 differ en vs pt-BR, 44 en vs es (rest are shared terms such as "GenUI", "Logcat") |
| Mascot, 3 moods, inline SVG | `mascot.svg.html` symbols `mascot-neutral`, `mascot-thinking` (line 27), `mascot-success` | 3 symbols present in DOM |

Console errors after the synthesis fix: 0 (before: 6, see 9.6).

### 9.5 Mascot: Berilo (pt-BR, es) / Beryl (en)

Original hexagonal beryl crystal: 6 facets with white/black overlays over `--c-primary`, face plate at 12% white (`mascot.svg.html`). Moods: neutral (round eyes, small smile), thinking (eyes up-right, raised brow, three animated citrine dots), success (arc eyes, open smile, citrine cheeks and spark). Colors are tokens, so the mascot follows the theme. Eye contrast 10.03:1 dark, 5.28:1 light.

Coucou is the charisma reference only. Coucou draws its mascot in code (`NotchBuddy/Sources/App/BotCanvasView.swift:4,24,29` @ coucou f374e781: `TimelineView(.animation(minimumInterval:...))` driving a `Canvas`); we copy the technique for the SwiftUI port, not the art; Coucou's `LICENSE-ASSETS.md` reserves name, art and sounds.

Usage guide (full: `kmp-ai-studio/docs/mascot.md`):

| Where | Mood | Size |
|---|---|---|
| Empty chat | neutral | 80 |
| Waiting for first token | thinking | 28 |
| Run finished toast | success | 28 |
| Error / limit card | neutral | 24-28 |
| Sidebar header | neutral | 24-28 |
| Popover (voice sheet) | all 3 | 56 |

Never in GenUI components, code blocks or destructive confirmations. Minimum 24px with face [INFERENCE: below 24 the face collapses; validate by rendering at 16 and 24px].

Voice per locale (native copy from `locales/*.json`, verbatim):

| Locale | Name | Voice | Line | Done |
|---|---|---|---|---|
| pt-BR | Berilo | direto, caloroso, um trocadilho de gema no máximo | "Se o código estiver bruto, a gente lapida junto." | "Ficou redondo." |
| en | Beryl | dry, concise, no exclamation marks | "Your code is fine. Mostly." | "Done. Nothing exploded." |
| es | Berilo | amable, neutro latinoamericano | "Si hay algo por mejorar, vamos a pulir esto juntos." | "Listo, quedó bien." |

### 9.6 Changes made during synthesis

1. SVG defect: `mascot.svg.html:14` used `<polyline points="48,10 48,49 81.9,29.5 M48,49 ...">`. `M` is not valid in `points`; Chrome logged 6 errors (`<polyline> attribute points: Expected number`). Replaced with `<path d="M48,10 L48,49 L81.9,29.5 M48,49 L48,88 M48,49 L14.1,29.5">`. After rebuild: 0 console errors.
2. Cost meter: `costMicro()` applied cache read 0.05x to every model. Price table (`packages/agent/Sources/AgentKit/Resources/price-table.json`, version 2026-12-02) sets Haiku 5.5 `cacheReadPermille: 100` (0.1x) and Sonnet/Opus 5.5 `50`. Now each model carries `crPermille` (`app.js:147-158`).
3. Single source of truth for strings: dictionaries moved from `mockup-src/locales/` to repo-root `kmp-ai-studio/locales/`; `build.py` and `test_i18n.py` read them there, the same files the Swift L10nKit tests read.

### Conflicts resolved in this section

- Cache read multiplier in the mockup cost meter: track-design `app.js` "cache read = 0.05x input price" for all models [SUPERSEDED] by the per-model price table (decisions.md C1/B10; Haiku 5.5 0.1x per track-cost section 3.1).
- Token count: an early synthesis draft of the M8 DoD said 18 tokens [SUPERSEDED]; measured 21 `--c-*` tokens in `tokens.palette.css`.

### Validation items

- Paperclip dark alpha border contrast after flattening (command in 9.2).
- Mascot legibility at 16px vs 24px (render test).
- Trademark search "Berilo"/"Beryl" (INPI, USPTO; classes 9 and 42).
- SwiftUI parity with the mockup: screenshots at 1440x900, dark and light (M8 step 8). Needs a Mac.

### Sources used in this section

- agent-studio `track-design/REPORT.md` sections 2-5, 10; `track-design/contrast-report.json`; `track-design/mockup-src/*` (2026-12-02)
- paperclipai/paperclip @ 0abb7834: `ui/src/index.css`, `ui/src/motion-tokens.css`, https://github.com/paperclipai/paperclip
- nightly-labs/openbot @ d423a107: `packages/brand/src/tokens.css`, https://github.com/nightly-labs/openbot
- coucou @ f374e781: `NotchBuddy/Sources/App/BotCanvasView.swift`, `LICENSE-ASSETS.md`
- microsoft/vscode @ 045ab5fb: `layoutService.ts` (via track-ide REPORT section 2)
- WCAG 2.2 Understanding 1.4.3 and 1.4.11: https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html, https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html (accessed 2026-12-02)
- Synthesis measurements: `contrast.py`, `build.py`, `test_i18n.py`, headless Chrome (playwright-core + google-chrome-stable), 2026-12-02

<!-- section complete -->
