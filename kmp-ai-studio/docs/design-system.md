# Design system

Status: accepted for M8 (see `docs/adr/0010-design-system-layout-and-mascot.md`). Source of truth for color values: the `PALETTE` dict in `apps/macos/mockup/tools/contrast.py`; `apps/macos/mockup/src/tokens.palette.css` is generated from it (`python3 tools/contrast.py --emit-css > src/tokens.palette.css`, run in `apps/macos/mockup/`). Non-color tokens: `apps/macos/mockup/src/styles.css:3-12`. Research: `track-design/REPORT.md` sections 2-9 (agent-studio, 2026-12-02).

## 1. Palette: stone + jewel

Neutrals: basalt (dark) and marble (light), tinted toward jade (hue ~165, chroma < 0.02). Primary jade, secondary amethyst, accent citrine. States: emerald (success), citrine (warning), ruby (error), sapphire (info).

| Token | Light | Dark | Use |
|---|---|---|---|
| `--c-bg` | #F3F6F5 | #0E1312 | window background |
| `--c-surface` | #FFFFFF | #151C1A | chat, panels |
| `--c-surface-2` | #E9EFED | #1D2724 | raised: composer, cards |
| `--c-surface-3` | #DCE5E2 | #26322F | hover, selected row |
| `--c-border` | #7C8E88 | #6B7F79 | control boundaries (>= 3:1) |
| `--c-border-subtle` | #CBD6D2 | #2A3733 | decorative dividers only |
| `--c-text` | #101A17 | #E8EFED | body text |
| `--c-text-muted` | #44564F | #A3B3AE | secondary text |
| `--c-text-faint` | #5C6E68 | #7F918B | timestamps, hints |
| `--c-primary` | #0B7A63 | #34D3A5 | primary action, links, focus |
| `--c-on-primary` | #FFFFFF | #04120D | text on primary |
| `--c-secondary` | #5B3FC4 | #B49CFF | secondary emphasis |
| `--c-accent` | #8A5A00 | #F3BE55 | mascot spark, highlights |
| `--c-success` | #1B7A2B | #6FD87A | |
| `--c-warning` | #8A5A00 | #F3BE55 | |
| `--c-error` | #B3263A | #FF7A88 | |
| `--c-info` | #1D5FBF | #79B2FF | |
| `--c-focus` | #0B7A63 | #7FE8C8 | focus ring |

Also in the token file (values there): `--c-primary-hover`, `--c-on-secondary` (#140B33 dark, #FFFFFF light), `--c-on-accent` (#1F1400 dark, #FFFFFF light). Total 21 `--c-*` tokens.

Measured contrast (run `python3 apps/macos/mockup/tools/contrast.py`, 2026-12-02: `FAILS: 0`). Thresholds: WCAG 2.2 SC 1.4.3 text 4.5:1, SC 1.4.11 UI 3:1.

| Pair | Dark | Light | Min |
|---|---|---|---|
| text / surface | 14.84 | 17.76 | 4.5 |
| text-muted / surface | 7.93 | 7.81 | 4.5 |
| text-faint / surface | 5.22 | 5.40 | 4.5 |
| on-primary / primary | 10.03 | 5.28 | 4.5 |
| primary / surface | 9.07 | 5.28 | 4.5 |
| error / surface | 6.92 | 6.45 | 4.5 |
| border / surface | 4.07 | 3.45 | 3.0 |
| primary icon / surface-2 (light) | n/a | 4.53 | 3.0 |

Rule: alpha borders are not allowed for control boundaries. Paperclip uses `--border: oklch(1 0 0 / 10%)` on dark (`ui/src/index.css:681-724` @ paperclip 0abb7834) which is below 3:1 after flattening [INFERENCE, track-design]; we use the opaque `--c-border`.

## 2. Non-color tokens

| Group | Tokens |
|---|---|
| Radius | `--r-sm 6px` (chips), `--r-md 10px` (controls, cards), `--r-lg 16px` (composer, bubbles; Paperclip composer radius is 16px, `index.css:513`) |
| Spacing | `--sp-1..8` on a 4px grid |
| Type | UI 13px, chat body 14.5px, line-height 1.55. Stack `-apple-system, 'SF Pro Text', system-ui`; mono `ui-monospace, 'SF Mono', Menlo`. No web fonts. |
| Elevation | dark: surface steps (`surface`, `-2`, `-3`); light: `--shadow-1`, `--shadow-2` |
| Motion | `--ease-out cubic-bezier(.16,1,.3,1)` (same as Paperclip `motion-tokens.css:4-8`), `--dur-instant 80ms`, `--dur-fast 160ms`, `--dur-base 240ms`. `prefers-reduced-motion` disables all of it (`styles.css:243`). |

## 3. Layout (1440x900 reference)

```
+------------------------------------------------------------------------------------+
| titlebar 40: traffic lights | workspace | Command palette (Cmd+Shift+P) | theme | lang |
+----+---------+----------------------------------------------+---------------------+
|rail|sidebar  | chat (flex, min 520)                         | right dock 440      |
| 56 | 264     |  transcript                                  | [Devices|Code|GenUI]|
|    |sessions |  round strip: Rounds 3/25 [====    ] Cancel  | Android | iOS       |
|    |         |  composer + model switcher + economy toggle  | screen, logs        |
|    |         |  cost line: message / session / estimate     |                     |
+----+---------+----------------------------------------------+---------------------+
| status bar 24: branch | target device | rounds | session cost | locale | economy    |
+------------------------------------------------------------------------------------+
```

Breakpoints (`styles.css:248,256,265`): <= 1199px dock becomes an overlay drawer; <= 899px sidebar collapses to the rail and the dock becomes a bottom sheet; <= 599px single column. Measured: no horizontal overflow at 1440, 1100, 800, 500 px (track-design; 1440 re-measured during synthesis).

SwiftUI mapping: `NavigationSplitView` (sidebar | chat) plus an `.inspector` for the dock (macOS 14). Rail = custom `VStack` of `Button`s with `.help` and accessibility labels from L10nKit.

## 4. States and micro-interactions

| State | Behavior |
|---|---|
| Empty chat | mascot neutral 80px + title + 3 suggestion chips |
| Waiting for first token | mascot thinking 28px + three citrine dots |
| Streaming | text appends per token; Send becomes Stop; `Esc` stops; `aria-live="polite"` |
| Done | mascot success toast, "Ficou redondo." (pt-BR) |
| Error | inline card, calm text, next action button (Retry) |
| Round limit reached | amber card: Continue (+50%, max 200) or Stop (ADR 0003) |
| Device loading | skeleton 1.2s, then placeholder "Simulação: nenhum dispositivo real conectado" in the mockup |
| Empty logs | `.log:empty::before` hint |

Color is never the only cue: log levels show V/D/I/W/E letters, errors carry text.

## 5. Keyboard shortcuts

`Cmd+Shift+P` palette, `Cmd+N` new chat, `Cmd+1`/`Cmd+2` Android/iOS tab, `Cmd+B` sidebar, `Cmd+J` dock, `Esc` stop/close, `Enter` send, `Shift+Enter` newline, `/rounds N`, `/budget X`.

## 6. Port plan to SwiftUI (M8)

1. Generate `Theme.swift` from `tokens.palette.css`: one `Color` per `--c-*` token with light/dark variants via an asset catalog or `Color(light:dark:)` helper. Do not hand-copy hex values.
2. Re-run `contrast.py` after any token change; CI fails on non-zero exit.
3. Typography: `Font.system(size: 13)` UI and `14.5` chat; respect Dynamic Type equivalents on macOS (`.controlSize`).
4. Motion: `Animation.timingCurve(0.16, 1, 0.3, 1, duration: 0.16)`; check `NSWorkspace.shared.accessibilityDisplayShouldReduceMotion`.
5. Mascot: SwiftUI `Canvas` port of `mascot.svg.html` (Coucou draws its mascot in code with `TimelineView` + `Canvas`, `NotchBuddy/Sources/App/BotCanvasView.swift:4,24,29` @ coucou f374e781; copy the technique, not the art). See `docs/mascot.md`.
