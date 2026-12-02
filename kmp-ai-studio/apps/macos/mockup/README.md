# HTML mockup (apps/macos/mockup)

Single self-contained file `index.html` (inline CSS, JS, SVG and the three locale dictionaries; no network requests). It is a design and interaction reference for the SwiftUI app, not product code.

Origin: copied from `track-design/mockup-src/` (agent-studio research, 2026-12-02). Changes made during synthesis:
- Dictionaries moved to repo-root `locales/` (single source of truth shared with `packages/i18n`). `src/build.py` and `src/test_i18n.py` now read `../../../../locales`.
- Cost meter uses the per-model cache-read multiplier from `packages/agent/Sources/AgentKit/Resources/price-table.json` (Haiku 5.5 0.1x, Sonnet/Opus 5.5 0.05x). The track version applied 0.05x to every model (`src/app.js:147-158`).
- Mascot facet lines: `<polyline>` with `M` commands (invalid SVG, 6 console errors in Chrome) replaced by `<path>` (`src/mascot.svg.html:14`).

## Build, test, open

```
cd apps/macos/mockup
python3 src/build.py          # writes index.html; fails if any external URL is found
python3 src/test_i18n.py      # key parity, placeholders and plurals across locales/*.json
python3 tools/contrast.py     # WCAG contrast for every palette pair, light and dark; exit 0 = all pass
open index.html               # macOS; on Linux: xdg-open index.html
```

Measured 2026-12-02: build wrote 143,110 bytes, "no external URLs"; i18n test "keys per locale: [226, 226, 226]; plural keys: 6; OK"; contrast "FAILS: 0". Headless Chrome at 1440x900: 0 console errors, no horizontal overflow, 49 `data-i18n` nodes (43 differ between en and pt-BR, 44 between en and es; the rest are identical words such as "GenUI" and "Logcat").

## Where each required feature lives (src/)

| Feature | Location |
|---|---|
| Chat with fake streaming | `app.js:293` `streamInto()` |
| Model switcher | `app.js:147-152` `MODELS`, `app.js:166` |
| Round control (`/rounds N`, strip, Cancel) | `app.js:16` `DEFAULT_MAX_ROUNDS = 25`, `app.js:411` |
| Cost meter (integer micro-USD) | `app.js:158` `costMicro()`, `app.js:184` `updateCost()` |
| Android and iOS tabs with mirroring placeholder | `app.js:485-550` |
| GenUI panel, 3 sample components | `app.js:716` `renderGenUIInto()`, `app.js:734-741` presets, `app.js:755` |
| Theme toggle (dark, light, auto) | `app.js:140` |
| pt-BR / en / es toggle | `template.html:49` `#sel-lang`, `app.js:812`, `app.js:892` |
| Per-workspace locale override | `template.html:152` `#set-wslang`, `app.js:874` |
| Mascot, 3 moods, inline SVG | `mascot.svg.html` symbols `mascot-neutral`, `mascot-thinking` (line 27), `mascot-success` |
