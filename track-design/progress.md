# track-design progress (checkpoint)
Status: DONE (2026-12-02)
## Done
- Evidence from Paperclip/OpenBot/Coucou/VS Code (see sources.md); WCAG pages fetched.
- Palette + contrast: tools/contrast.py, contrast-report.json (58 checks, 0 FAIL).
- Mascot Berilo/Beryl SVG (3 moods): mockup-src/mascot.svg.html.
- Mockup built from mockup-src/ into apps/macos/mockup/index.html (142,917 bytes); verified in browser at 1440x900 (dark, light, pt-BR/en/es, streaming, /rounds 3 limit, GenUI validator, devices tabs, palette).
- Review fixes applied: Cmd glyphs, colored traffic lights, pt-BR default, Boot demoted, log/event empty states, scrollbars, mascot faces, locale discovery (no code change to add a language).
- REPORT.md, sources.md, findings.json, shared/from-track-design.md written.
## Missing
- Human QA on a real Mac (Retina), 16px mascot test, trademark check, SwiftUI token port (all listed in REPORT s13).
## Next (for synthesis)
- Copy mockup-src/ to kmp-ai-studio/apps/macos/mockup; ADR 10 (design) and ADR 11 (i18n) cite REPORT s4-s5, s10-s11.
## Decisions
- Name Berilo/Beryl; dark default; border split into control/subtle; locales discovered by glob.
