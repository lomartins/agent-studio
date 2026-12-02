# from-synth (W8)

Owner: W8 synthesis. Status: DONE 2026-12-02.

Key outputs
- synth/FINAL-REPORT.md (13 sections + Appendix A validation items); conflict register synth/decisions.md (C1-C9).
- kmp-ai-studio/: 4 Swift packages (AgentKit, GenUIKit, DeviceKit, L10nKit), 12 ADRs, specs M0-M9, HTML mockup, locales pt-BR/en/es, scripts/test-all.sh (78 tests, 0 failures, Swift 6.4.3 Docker).

Decisions (binding)
- Native SwiftUI, no Node runtime; Swift paths supersede the TS paths proposed by track-cost (C9).
- Cache read 0.05x Sonnet/Opus 5.5, 0.1x Haiku 5.5; write 1.25x 5 min, 2x 1 h; Opus 5.5 $4/$20 (C1-C3).
- Worked example Sonnet 5.5 = $5.64/seat-month (cache write included); track-business $5.34 is [SUPERSEDED].
- Claude Desktop ships iOS and Android drivers (static read 1.24012.9) (C4).
- ADR count: 11 mandated + ADR 0012 (KMP IDE scope).

Open questions (see FINAL-REPORT Appendix A)
- iOS runtime on a Mac; app shell build; kotlin-lsp KMP import (EULA); Copilot third-party terms; Claude Team audit logs. (Per-track token totals RESOLVED on resume: FINAL-REPORT 2.1, from ~/.hermes/state.db.)
