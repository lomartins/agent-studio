# KMP AI Studio: research synthesis (W8)

Date: 2026-12-02. Inputs: 7 track reports (`track-*/REPORT.md`), blackboard `shared/from-*.md`, conflict register `synth/decisions.md`. Output repo: `kmp-ai-studio/` (not committed). Language: direct technical English; product UI ships pt-BR (default), en, es.

## 1. Executive summary

1. Build a native SwiftUI macOS app (ADR 0001). Claude Desktop is Electron + Vite (static read of `app.asar`, 1.24012.9); its Linux repackage is 214 MB on disk. Coucou shows that SwiftUI covers this class of app.
2. Own the agent loop and count rounds in it (ADR 0003). Codex has no turns flag (`core/src/config/mod.rs:1323` @ 76d282a). Paperclip board chat runs `claude -p` without `--max-turns` (`board-chat.ts:255`). Default limits: 25 rounds for read/chat and 80 for write, set in `packages/agent/Sources/AgentKit/RoundPolicy.swift`. A user can override the limit for one session with `/rounds N`.
3. GenUI uses a versioned JSON envelope over a closed catalog of 11 native components, validated before render (ADR 0004). MCP Apps `ui://` HTML runs only in a sandboxed WKWebView, as an escape hatch.
4. Android week-1 path (ADR 0005): headless AVD, adb `screencap` polling, `input` and logcat. scrcpy and gRPC streaming come later. iOS week-1 path (ADR 0006): `xcrun simctl` screenshot polling, `openurl` and `log stream`, with input through idb. ScreenCaptureKit live view is a stretch goal. No public Apple API embeds the Simulator view.
5. Business (ADR 0007): BYOK on every plan. Starter $19/seat, Team $39/seat, Enterprise from $79/seat (20-seat minimum). A managed key pool exists only after a written agreement with each provider, because OpenAI business terms 3.1 forbid resale and Anthropic commercial terms D.4 restrict it.
6. Cost (ADR 0009): money is int64 micro-USD, prices come from a versioned table, Haiku 5.5 is the default model and escalation follows rules. Cache reads cost 0.05x on Sonnet and Opus 5.5 and 0.1x on Haiku 5.5; 5-minute cache writes cost 1.25x. Worked example per seat-month, cache write included: Sonnet 5.5 $5.64, Haiku 5.5 $0.289, Opus 5.5 $11.28.
7. Design (ADR 0010): stone + jewel tokens with 0 WCAG AA failures in light and dark (measured). The original mascot is Berilo (pt-BR, es) / Beryl (en), with 3 moods. The self-contained HTML mockup has 0 console errors and working pt-BR/en/es switching.
8. i18n (ADR 0011): one flat-key JSON file per locale (226 keys each), an ICU subset and CLDR plurals. Fallback order is active locale -> base language -> en -> key. A new language needs one file and one test.
9. The repo has 4 Swift packages that run without a Mac. `scripts/test-all.sh` passes 78 XCTest cases with 0 failures (Docker, Swift 6.4.3), plus the i18n parity and contrast checks. The SwiftUI app shell starts at M1. M0-M9 take about 40-47 junior-days.
10. Main gaps, carried as validation items: no Mac runtime was available (simctl, idb, ScreenCaptureKit, app build); kotlin-lsp needs EULA acceptance; Copilot third-party terms (docs URL returned 404); Claude Team audit logs are unverified. Run cost was measured from the Hermes session store (section 2.1): 665 API calls, ~70.3M input tokens (94% cache reads), 0.91M output, ~$26.7 API-equivalent for the Anthropic share; the DeepSeek share is token-exact but has no USD figure.

<!-- section complete -->
