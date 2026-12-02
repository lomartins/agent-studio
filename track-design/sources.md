# track-design sources (access date 2026-12-02)

## Code (local clones, read-only)
- S1 Paperclip 0abb7834f71ca09fbb6c3f5214c66315eea18310 (2026-12-01, MIT), ~/research/chat-tools-ux-agents/paperclip: ui/src/index.css:157,227-251,513,681-724; ui/src/motion-tokens.css:4-8; ui/src/main.tsx:41; ui/src/components/HtmlArtifactPreview.tsx:12 (via track-chat-a)
- S2 OpenBot 0d2cf1e6657d77f4abcae20c70c7602d7310b66c (2026-11-28, PolyForm-NC 1.0.0), ~/labs/openbot: packages/brand/src/tokens.css:4-10,132; packages/brand/src/tokens-native.css; packages/contracts/src/chat-visual.ts:9-16; docs/i18n.md. Note: track-chat-a pinned d423a107; tokens read here only.
- S3 Coucou f374e781e21d2d5f06b79df843288be54ceddb22 (2026-12-02, MIT code; art reserved), ~/labs/coucou-src: NotchBuddy/Sources/App/BotCanvasView.swift:4,24,29; LICENSE-ASSETS.md
- S4 VS Code 045ab5fb (1.150.0, MIT), via track-ide REPORT.md: layoutService.ts:22-32; mcpToolCallUI.ts:313-345; chat.agent.maxRequests (chat.shared.contribution.ts:3115-3121)

## Web
- S5 W3C WCAG 2.2 Understanding SC 1.4.3 Contrast (Minimum): https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html (text 4.5:1, large text 3:1)
- S6 W3C WCAG 2.2 Understanding SC 1.4.11 Non-text Contrast: https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html (UI components and graphics 3:1)

## Own tooling and measurements
- S7 track-design/tools/contrast.py (WCAG relative-luminance formula), output track-design/contrast-report.json (58 checks, 0 FAIL)
- S8 track-design/mockup-src/build.py + test_i18n.py outputs: "OK: wrote .../index.html (142917 bytes); no external URLs"; "keys per locale: [226, 226, 226]; plural keys: 6"; "OK: i18n files consistent"
- S9 Browser verification (Chrome via CDP, 1440x900, file://): layout no overflow; /rounds 3 limit card; locale switch en/es/pt-BR; fallback and plural probe; validator probe; zero-code-change locale (fr) probe
- S10 Mockup subagent run: 23 API calls, 882 s, 2,417,673 in / 117,023 out tokens, est. $1.97

## Cross-track inputs (shared/)
- S11 shared/from-track-business.md (prices: Sonnet 5.5 $2/$10, Haiku 5.5 $0.10/$0.50, Opus 5.5 $4/$20), from-track-cost.md (cache read 0.05x, usedPercent + resetsAt), from-track-devices.md (Android/iOS tabs), from-track-ide.md (--color-* host variables), from-track-chat-a.md (openbot-theme fragment), from-track-chat-b.md (Coucou draws in code)
- S12 shared/from-orchestrator.md (evidence standard)
