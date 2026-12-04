# PROGRESS-HIG (stage B)

Repo: ~/research/agent-studio, branch hig-macos. Mockup M = apps/macos/mockup. Build: `python3 M/tools/build-mockup.py`.

## Steps
- [x] 1. DESIGN-HIG.md written (2026-12-03). Nothing in the repo changed in step 1, so no commit.
- [x] 2a. P0 (C01 to C12, C14 toolbar, C16, C18 tokens, C28 with minors, C32 menu, C33 menu, C41 menus). Commits 7de8484 (chrome tokens, contrast gate), 3b3f046 (frame, menu bar, shortcuts, context menus, undo, Settings window, sidebar areas), 6121449 (minors M1 M4 M5 M7). interact 123/123 en studio-light after each.
- [~] 2b. P1: C13 done (63cefcd, check added). R14 to R34 otherwise open; stopped at week 92% to leave quota for stages C and D.
- [ ] 2c. P2
- [x] 3. interact.py: 38 new HIG checks (hig_checks, C01 to C41; 161/161 en studio-light, 160/160 pt-BR studio-dark). shots.py: emulation suffixes (dark, light, rt, hc, fc, rm, inactive). tools/gates-b.sh runs every gate. Commits dc8d798, 7e55483.
- [x] 4. Gates green (logs/gates-b.log): shots/after 16 configs, shots/after/emu 9, vision passes 1 and 2 fixed (commits 7968bbf, eeea093); docs rebuilt (033c958). Compare images: shots/after/compare-*.png, shots/after/emu/compare-emulation*.png.
- [x] 5. docs rebuilt (033c958); README prints retaken with the Android live view card whole and caption updated (50f9a1a, T/tools/readme-shots.py).
- [x] 6. VERIFY-HIG.md, HANDOFF-HIG.md, report section 9 (RELATORIO-HIG.md, relatorio-hig.html re-rendered). P1, P2 and step 5 listed as open.

## Implementation notes (for resuming)
- Glass numbers: light tint #E8E8EA a .92, dark #2A2A2D a .94; overlays light hover .05 black, unemph sel .08 black; dark hover .06 white, sel .10 white.
- Light tokens passing over black/white: ink #1D1D1F 9.7, ink2 #45464A 5.43, ink3 #4C4D51 4.86, ctl #66686C 3.22. Dark: ink #F5F5F7 8.0, ink2 #D2D3D7 5.83, ink3 #C3C5C9 5.05, ctl #979AA0 3.09, accent-ink #7FE0D6 5.62. Light accent-ink, status inks and dark err need darker/lighter values (check in contrast.py).
- Selection fill: light #0A5F58 + white (7.6); dark #5FD4C8 + #0B1F1D (9.6).
- Code facts: ui.js menu component openMenu(trig, focus) uses MENUS[name](trig) -> {label, wide, groups:[{head, note, items:[{label, checked, icon, danger, disabled, mono, tag, sub, kbd, run, keepFocus}]}], foot}. Global keydown (capture) in ui.js ~line 345: Cmd/Ctrl+K palette, Cmd/Ctrl+B toggles (to replace). COL in ui.js: side 220-440 def 280; right 300-640 def 360; RAIL=52 used in layout() and splitter drag. views.js renderTop/renderRail/renderStatus/renderMbar/renderRight at lines 15-73; onClick 273; onKey 349; init 374. closePalette falls back to `.top .cmdk`.
- interact.py: F4 clicks visible [data-act=settings]; F6 expects reset (280, 360); F8/F9 use [data-act=view][data-v=agent|bots]; menu_cycle covers every [aria-haspopup=menu] trigger.
