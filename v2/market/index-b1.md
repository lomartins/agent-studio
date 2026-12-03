# Market comparison b1
Accessed 2026-12-02. Tags: [INFERENCE] = reasoned, not sourced; [UNVERIFIED] = not confirmed on a live primary page.

| Product | Status 2026-12-02 | Where | Price (source) | Device/emulator loop | iOS side | KMP aware | BYOK/local | Biggest opening |
|---|---|---|---|---|---|---|---|---|
| Gemini in Android Studio | Active, Rabbit 2 stable | Android Studio | Free tier / AI Pro / Ultra / Enterprise; $ not captured | Yes (Logcat, screenshots, adb input) | No | No documented | Yes (API key, Ollama, LM Studio) | no iOS; IDE-bound; tier confusion |
| JetBrains AI / Junie | Active, 2026.3 | JetBrains IDEs, CLI, CI | Free 3 / Pro $10 / Ultimate $30 credits (two tables on page) | Yes via Junie CLI Android (AVD, install, logcat) | Not documented | Tooling only (kotlin-lsp, Amper) | Not confirmed | credits anxiety; no iOS run |
| GitHub Copilot | Active; Xcode native preview from 27.3 beta | JetBrains, Xcode, others | $0 / $10 / $39 / $100; Biz $19; Ent $39 | Not documented | Chat/agent in Xcode | No | Not confirmed | two disjoint integrations |
| Apple Xcode intelligence | Active, 27.3 beta | Xcode | Free + provider accounts | Previews/build/run; iOS devices | Yes (native) | No (Swift only) | ACP/MCP custom agents | no Android/Kotlin |
| Alex Sidebar | Closed to new users (acquired by OpenAI Codex team) | Mac app beside Xcode | not captured | No | Yes | No | Yes | category vacated |
| Firebender | Ended 2026-10-31 | Android Studio plugin | n/a | was emulator verify | No | No | n/a | niche vacated |
| kotlin-lsp / Amper | Active | VS Code, CLI, JetBrains IDE | free | n/a | n/a | Kotlin/KMP project model | n/a | substrate to build on |

Sources: per-product files in this folder; screenshots indexed in shots/raw/index-b1.json (21 images).
Not verified: Fleet status, Xcode 27 stable date, Copilot/Junie BYOK, JetBrains Marketplace compatibility with Android Studio.
**Cross-product table stakes:** approve/reject diffs, parallel sessions, plan mode, model picker, ACP/MCP, rules file, build-fix loop, history/rename.
**Gap no one fills:** one agent that reads shared Kotlin plus Android and iOS targets, and runs both device loops from outside an IDE.
