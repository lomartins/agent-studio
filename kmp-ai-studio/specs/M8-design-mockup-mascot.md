# M8: Design system, HTML mockup and mascot

**Depends on:** ADR 0010; M1 (SwiftUI shell exists)

**Files touched:**
- `apps/macos/mockup/**` (reference only; change only to fix bugs)
- `apps/macos/KMPAIStudio/Theme/Theme.swift` (new, generated)
- `apps/macos/KMPAIStudio/Theme/generate_theme.py` (new)
- `apps/macos/KMPAIStudio/Mascot/MascotView.swift` (new)
- `.github/workflows/ci.yml` (add contrast gate)

**Estimated effort:** 4 junior-days

## Goal
The SwiftUI app uses the same tokens, layout and mascot as the HTML mockup, with measured WCAG AA contrast in light and dark.

## Prerequisites
- macOS 14+, Xcode 16+ (for the app part), Python 3.10+.
- Read `docs/design-system.md` and `docs/mascot.md`.
- Open the mockup once: `open apps/macos/mockup/index.html`.

## Steps
1. Verify the reference still builds and passes:
   ```
   cd apps/macos/mockup
   python3 src/build.py && python3 src/test_i18n.py && python3 tools/contrast.py; echo "exit=$?"
   ```
   Expected: `OK: wrote ... no external URLs`, `OK: i18n files consistent`, `FAILS: 0`, `exit=0`.
2. Write `apps/macos/KMPAIStudio/Theme/generate_theme.py`: parse `apps/macos/mockup/src/tokens.palette.css` (two blocks: `:root, :root[data-theme="light"]` and `:root[data-theme="dark"]`), and emit `Theme.swift` with one `static let` per `--c-*` token, e.g. `static let primary = Color(light: 0x0B7A63, dark: 0x34D3A5)`. Add the `Color(light:dark:)` helper using `NSColor(name:dynamicProvider:)` and `NSAppearance.bestMatch(from: [.darkAqua, .aqua])`.
3. Run it: `python3 apps/macos/KMPAIStudio/Theme/generate_theme.py > apps/macos/KMPAIStudio/Theme/Theme.swift`. Commit both files; never edit `Theme.swift` by hand (add a header comment saying so).
4. Add spacing/radius/type constants to `Theme.swift` from `styles.css:3-12` (`r-sm 6`, `r-md 10`, `r-lg 16`, 4px grid, UI 13, chat 14.5, line spacing for 1.55).
5. Build the layout in the app shell: `NavigationSplitView` (sidebar 264) + chat + `.inspector` (dock, default 440, min 320, persisted with `@AppStorage("dockWidth")`). Titlebar items: workspace name, palette button, theme menu (Dark/Light/Auto), language menu. Status bar as a 24pt `HStack` pinned at the bottom.
6. Port the mascot to `MascotView.swift`: `Canvas` drawing the 6 facets and the face from `apps/macos/mockup/src/mascot.svg.html` (same coordinates, viewBox 96x96 scaled to the frame). `enum Mood { case neutral, thinking, success }`. Thinking dots animate with `TimelineView(.animation)`; disable when `NSWorkspace.shared.accessibilityDisplayShouldReduceMotion` is true. Enforce `size >= 24`.
7. Add the contrast gate to CI: a step `python3 apps/macos/mockup/tools/contrast.py` (non-zero exit fails the build).
8. Snapshot check: take screenshots of the app in dark and light at 1440x900 (`Cmd+Shift+4`, or `screencapture -R0,0,1440,900 dark.png`) and compare side by side with the mockup at the same size.

## Expected result
- App windows in dark and light match the mockup colors (same hex per token) and layout regions.
- Mascot appears in empty state (80pt neutral), thinking while waiting for the first token, success toast on completion.
- CI fails if any palette pair drops below its threshold.

## Troubleshooting
- `contrast.py` reports `FAIL`: the token changed; edit `PALETTE` in `tools/contrast.py` (darker for light theme, lighter for dark theme), regenerate with `python3 tools/contrast.py --emit-css > src/tokens.palette.css`, rebuild the mockup.
- Colors do not switch with the system theme: the `Color(light:dark:)` helper must use a dynamic `NSColor`, not a static one resolved at init.
- Mascot face unreadable in the sidebar: the size is below 24; use the silhouette variant.
- Mockup build prints an external URL error: a `http(s)://` string was added to app.js/styles.css; inline the asset or remove it (xmlns attributes are allowed).

## Definition of Done
- [ ] `python3 apps/macos/mockup/tools/contrast.py` exits 0 locally and in CI.
- [ ] `Theme.swift` is generated, has the "do not edit" header and covers all 21 `--c-*` tokens for light and dark (`grep -o -- '--c-[a-z0-9-]*:' apps/macos/mockup/src/tokens.palette.css | sort -u | wc -l` = 21).
- [ ] App layout regions and sizes match `docs/design-system.md` section 3 at 1440x900.
- [ ] `MascotView` renders the 3 moods; Reduce Motion stops the animation; minimum 24pt enforced.
- [ ] Dark/Light/Auto theme menu works and persists.
