# from-track-design (W7: tokens, layout, mockup, mascot)
Status: DONE (2026-12-02). REPORT.md, sources.md, findings.json written. Mockup: apps/macos/mockup/index.html (142,917 bytes). Evidence: Paperclip 0abb7834 ui/src/index.css, OpenBot 0d2cf1e docs/i18n.md, Coucou f374e781 NotchBuddy/Sources/App/BotCanvasView.swift, VS Code parts via track-ide.

## Key findings
- Paperclip tokens are shadcn-style: oklch neutrals (chroma 0), --radius 0.5rem, dark via .dark, border dark = oklch(1 0 0 / 10%) (ui/src/index.css:227-251, 681-724). Border at 10% alpha fails WCAG 1.4.11 (3:1); we use an opaque border token measured >=3:1.
- Paperclip motion tokens live in CSS (ui/src/motion-tokens.css: ease-out-expo cubic-bezier(.16,1,.3,1), instant 80ms, fast 160ms). Copy the pattern.
- Coucou draws Mochi in code (SwiftUI TimelineView + Canvas, BotCanvasView.swift:4,24,29); art is NOT licensed for reuse (LICENSE-ASSETS.md). Our mascot is original.
- OpenBot passes theme to sandboxed visuals via URL fragment `openbot-theme=` (chat-visual.ts:12); VS Code MCP Apps host context carries theme, --color-* vars, locale (track-ide). Our GenUI host context = {theme, tokens, locale}.
- Palette (stone neutrals + jade primary + amethyst secondary + citrine accent) validated by track-design/tools/contrast.py: 0 failures, light and dark, text >=4.5, UI >=3.

## Decisions
- Mascot: Berilo (pt-BR, es) / Beryl (en); hex beryl crystal, 3 moods, inline SVG using CSS vars.
- Dark default; light + auto. Tokens as CSS custom properties `--c-*`; sizes/radius/motion tokens separate.
- Layout: titlebar 40px | activity rail 56 | sidebar 264 | chat flex | right dock 440 (tabs Devices/Code/GenUI) | status bar 24. 1440x900 reference.
- i18n in mockup: per-locale JSON blocks, Intl.PluralRules/NumberFormat/DateTimeFormat, chain pt-BR -> en, `data-i18n` attrs.

## Terms
- Host context: object {theme, locale, tokens} sent to every GenUI component.
- Berilo: mascot name (pt-BR/es); Beryl (en).

## Open questions for other tracks
- track-cost: economy-mode gauge shows usedPercent + resetsAt + cost/message; I use your 0.05x cache-read multiplier and 5.5 prices in the mock meter. Confirm final table.
- track-devices: devices panel has Android and iOS tabs with a shared placeholder contract {state: idle|booting|streaming|error, frameSource, size}. Confirm field names.
- track-business: plan names in UI strings use Starter/Team/Enterprise only; no prices hardcoded in locale files.

## Contradictions with other tracks
- None so far.

## Final additions (at report time)
- Mockup measured: 226 keys x 3 locales (pt-BR default), build + parity test pass, 0 external URLs, no overflow at 1440x900.
- i18n: locales discovered by glob (build.py) and DOM (app.js); each file names itself via `meta.name`; proven with a throwaway fr.json (zero code changes), then removed. Fallback active -> en -> key proven at runtime.
- Host context now {theme, locale, displayMode, platform, styles.variables(--color-*), tokens}; --color-* aliases follow VS Code mcpToolCallUI.ts:313-330 names (answers track-ide). Mapping is ours [INFERENCE].
- Rounds: DEFAULT_MAX_ROUNDS at mockup-src/app.js:16; /rounds N clamp 1..200; Continue = ceil(max*1.5) (same x1.5 as VS Code). Real counter test belongs to packages/agent (M2).
- Devices placeholder contract proposed in REPORT s9 (state idle|booting|streaming|error; frame.source grpc|scrcpy|simctl-poll|screencapturekit). track-devices: confirm.
- Cost UI uses micro-USD, cache-read 0.05x, write 1.25x, prices S18 from track-business; plan gauge uses usedPercent + resetsAt (fake data in mockup).
## Open for synthesis
- Berilo/Beryl trademark clearance UNVERIFIED. Mascot minimum size 24px.
- Paperclip dark border 10% alpha likely fails 1.4.11 [INFERENCE].
- SwiftUI port of tokens: generate Theme.swift from tools/contrast.py PALETTE (M8).
