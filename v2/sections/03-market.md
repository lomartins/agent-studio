## 3. Market map, December 2026

Scope: 25 products in four groups, plus two that exited in 2026 (Firebender, Gemini Code Assist), read live on 2026-12-02. Per-product detail: `market/*.md`; prices: `verify/pricing-landscape.md`; claim checks: `verify/claims.md`. Tags: [INFERENCE] reasoned, not sourced; [UNVERIFIED] not confirmed on a live primary page. "Price" cells cite a source key S1..S24 (list at the end; every source accessed 2026-12-02). Column "v1 gap" = what the product does better than v1 assumed.

### 3.1 (a) IDE-native agents

| product | status 2026-12-02 · runs in | price | device loop · iOS · KMP | BYOK/local | v1 gap |
|---|---|---|---|---|---|
| Gemini in Android Studio | Active (Android Studio Rabbit 2 Stable, blog 2026-10-28)<br>**Runs in:** Android Studio | Prices not captured [UNVERIFIED] (S1) | **Loop:** Yes: deploy, screenshots, Logcat, `adb shell input`<br>**iOS:** No<br>**KMP:** No documented [INFERENCE] | Yes: API key, Ollama, LM Studio (`gemini-android-studio-5.png`) | Per-change approve, parallel sessions, role-based model assignment (`gemini-android-studio-7.png`) |
| JetBrains AI / Junie / Air | Active (AI Assistant 2026.3); Fleet became Air<br>**Runs in:** JetBrains IDEs, Air, CLI, CI | Free 3 credits/30 d; Pro $10; Ultimate $30; orgs $20/$60; 1 credit = $1 (S2) | **Loop:** Junie CLI Android: AVD, install, logcat, headless `@Preview`<br>**iOS:** [UNVERIFIED]<br>**KMP:** Tooling only (Amper schema, kotlin-lsp) | [UNVERIFIED] | ACP hub for Claude Agent, Codex, Copilot; best session board (`jetbrains-ai-junie-7.png`) |
| Xcode 26.3 / 27 agents | Active; 27.3 beta (stable date [UNVERIFIED])<br>**Runs in:** Xcode (macOS) | Xcode free; provider accounts (S3) | **Loop:** Previews, build, run, Device Hub<br>**iOS:** Yes, native<br>**KMP:** No (Swift/ObjC) | ACP agents, MCP "Xcode Tools" | Chat window with transcript + artifacts panes (`xcode-intelligence-4.png`) |
| GitHub Copilot in JetBrains / Xcode | Active; Xcode native assistant preview from 27.3 beta (2026-11-04)<br>**Runs in:** JetBrains, Xcode, VS Code | Free $0; Pro $10; Pro+ $39; Max $100; 1 credit = $0.01 (S4) | **Loop:** Not documented<br>**iOS:** Chat and agent in Xcode<br>**KMP:** No | [UNVERIFIED] | Only vendor in both Xcode and Android Studio |

### 3.2 (b) Agent desktops

| product | status · runs in | price | device loop · iOS · KMP | BYOK/local | v1 gap |
|---|---|---|---|---|---|
| Codex app | CLI 0.173.0; app macOS 2026-02-02<br>**Runs in:** macOS, Windows, CLI, IDE | Included in ChatGPT Free/Go/Plus ($20)/Pro/Business/Edu/Enterprise; usage-based API billing also listed (S5) | **Loop:** In-app browser only<br>**iOS:** No<br>**KMP:** No | API-key sessions billed separately | Comment-on-preview (`codex-2.webp`) |
| Claude Code desktop | Claude Code 2.1.334 (2026-12-01)<br>**Runs in:** macOS, Windows, Linux beta | Free $0; Pro $17/mo annual ($20 monthly); Max from $100/mo (S6) | **Loop:** Browser pane; iOS Simulator pane (docs S7)<br>**iOS:** Simulator pane<br>**KMP:** No | Via API/Console | Permission-mode ladder; queue message while running (`claude-desktop-1.webp`) |
| Cursor (Agents window) | 3.x<br>**Runs in:** macOS, Windows, Linux | **UNVERIFIED**: pricing page serves Grok Build content (S8) | **Loop:** Cloud agents, demo screenshots<br>**iOS:** No<br>**KMP:** No | Third-party models at API price | Result = screenshot + tests (`cursor-3.png`) |
| Conductor | 0.102.0 (2026-12-01)<br>**Runs in:** macOS | App price not extracted [UNVERIFIED]; uses your own agent subscriptions or keys | **Loop:** Run pane = terminal<br>**iOS:** No<br>**KMP:** No | Uses your agent subscriptions | Worktree per task, PR panel, Checks tab |
| Devin Desktop (ex-Windsurf) | Renamed 2026-06-02<br>**Runs in:** macOS, Windows, Linux | Third-party summary only [UNVERIFIED vs official]: Free $0, Pro $20, Max $200, Teams from $80 (S9) | **Loop:** No<br>**iOS:** No<br>**KMP:** No | "Use your ChatGPT plan" | Sessions board with status (`windsurf-1.png`) |
| Kiro (AWS) | Version [UNVERIFIED]<br>**Runs in:** IDE, CLI, web | Teams $20/seat, 500 credits, $0.04/extra credit (S10) | **Loop:** No<br>**iOS:** No<br>**KMP:** No | [UNVERIFIED] | Credits and rules applied per turn (`kiro-1.png`) |
| Warp | Weekly releases<br>**Runs in:** macOS, Linux, Windows | Start $0 + usage ($3.50/agent hour); Scale $250/mo/team (S11) | **Loop:** No<br>**iOS:** No<br>**KMP:** No | Own keys limited (issue warp#7961) | Review actions with printed shortcuts (`warp-1.png`) |
| Cline desktop | v4.1.28 (2026-11-26)<br>**Runs in:** VS Code, JetBrains, CLI, desktop | Open source BYOK; "Usage-Billing" label, $ [UNVERIFIED] | **Loop:** No<br>**iOS:** No<br>**KMP:** No | Yes | Marketplace of skills/MCP (`cline-2.png`) |
| Zed | Stable 1.31.0<br>**Runs in:** macOS, Windows, Linux | Free; Pro $10 incl. $5 tokens; Business $30/seat (S12) | **Loop:** No<br>**iOS:** No<br>**KMP:** No | Yes, Ollama (`zed-2.webp`) | ACP registry (`zed-1.webp`) |

### 3.3 (c) Companions and chat apps

| product | status · runs in | price | device loop · iOS · KMP | BYOK/local | v1 gap |
|---|---|---|---|---|---|
| Coucou | 0.9.1 (2026-12-01), MIT<br>**Runs in:** macOS notch, iPhone app | Open source; hosted plans Solo/Pro/Max, prices not read [UNVERIFIED] (S13) | **Loop:** No<br>**iOS:** iPhone approvals, not simulators<br>**KMP:** No | Cloud needs own Anthropic key | Cross-agent approval card with key hints (`coucou-4.png`) |
| Alex Sidebar | Closed to new users (team joined OpenAI Codex)<br>**Runs in:** macOS beside Xcode | Not captured (S14) | **Loop:** No<br>**iOS:** Xcode only<br>**KMP:** No | Yes: OpenRouter, Ollama | Checkpoint per turn (`alex-sidebar-2.png`) |
| Paperclip | Active, MIT (commits 2026-12-02)<br>**Runs in:** Self-hosted | Open source (S15) | **Loop:** No<br>**iOS:** No<br>**KMP:** No | Yes | Reviewers/approvers as fields (`paperclip-1.png`) |
| OpenBot | Active (daily releases)<br>**Runs in:** Electron, iPhone | Source-available noncommercial licence (PolyForm NC, `audit/chat.md`) (S16) | **Loop:** No<br>**iOS:** No<br>**KMP:** No | Yes | Role-tagged agent rooms |
| LibreChat | v0.8.9<br>**Runs in:** Self-hosted web | Open source (S17) | **Loop:** No<br>**iOS:** No<br>**KMP:** No | Yes | Projects, pinned chats |
| Open WebUI | v0.13.5<br>**Runs in:** Self-hosted web | Open source (S18) | **Loop:** No<br>**iOS:** No<br>**KMP:** No | Yes | Artifact pane with browser (`owui-1.png`) |
| Continue | v2.0.0 (2026-06-19); acquired by Cursor, hosted billing disabled<br>**Runs in:** VS Code, JetBrains | n/a (S19) | **Loop:** No<br>**iOS:** No<br>**KMP:** No | Yes | Collapsed resolved approvals (`continue-2.png`) |

### 3.4 (d) KMP plumbing

| product | status · runs in | price | device loop · iOS · KMP | BYOK/local | v1 gap |
|---|---|---|---|---|---|
| KMP IDE plugin | Current 262.10968.206-AS (2026-11-30); Swift language IDE support discontinued, "Open in Xcode" added<br>**Runs in:** IntelliJ, Android Studio | Free [price not stated on page; INFERENCE] (S20) | **Loop:** Run/debug iOS kept<br>**iOS:** Yes, run only<br>**KMP:** Yes | n/a | Ships "Spawn DeviceHub for Xcode 27" (KMT-2719) |
| kotlin-lsp | Alpha; v271.3588.0<br>**Runs in:** VS Code, CLI | Free (S21) | **Loop:** n/a<br>**iOS:** n/a<br>**KMP:** JVM Gradle yes; KMP "under development" | n/a | Official LSP for agents |
| Amper / Kotlin Toolchain | Usable now (KotlinConf'26)<br>**Runs in:** CLI, IDE | Free (S22) | **Loop:** n/a<br>**iOS:** n/a<br>**KMP:** Project model | n/a | JSON-schema'd `module.yaml` (`kmp-tooling-1.png`) |
| `kdoc.jar` | Announced KotlinConf'26<br>**Runs in:** Any consumer | Free (S22) | **Loop:** n/a<br>**iOS:** n/a<br>**KMP:** Docs model "consumed by IDEs and AI agents" | n/a | Version-exact API docs for agents |
| Google `android` CLI | Stable (I/O 2026); local 0.7.x<br>**Runs in:** Terminal | Free (S23) | **Loop:** screen capture, `layout` UI tree, `run`, emulator<br>**iOS:** No<br>**KMP:** No | Any agent | Free agent-facing Android loop |

### 3.5 Exits and shifts in 2026

- **Firebender ended 2026-10-31**; annual subscribers prorated; vendor points to Codex, Claude Code, OpenCode (S24). Android-native third-party niche is vacant.
- **Alex Sidebar closed to new users** after its founders joined OpenAI's Codex team (https://www.alexcodes.app/blog/alex-team-joins-openai); post year not shown, [INFERENCE] 2025. r/iOSProgramming 2026-03-29 title: "AI in Xcode sucks, Alex Sidebar is gone" (`market/pains.md` section 3).
- **Gemini Code Assist Standard/Enterprise closed to new buyers** after 2026-10-09; agentic work moves to Antigravity (https://docs.cloud.google.com/gemini/docs/codeassist/sunset; `verify/claims.md` K05).
- **Fleet became Air** (JetBrains blog, May 2026; `audit/ide-devices.md`); Air pricing/features beyond the headline [UNVERIFIED].
- **Cursor pricing page anomaly, UNVERIFIED**: `cursor.com/pricing` served grok.com/pricing content and the site shows "Cursor is now Grok Build" (`verify/claims.md` K07). Do not quote Cursor prices before a real-browser check.
- **Copilot product-terms page deprecated** effective 2026-03-05 (https://github.com/customer-terms/github-copilot-product-specific-terms; `verify/claims.md` K01).
- Windsurf rebranded Devin Desktop (2026-06-02); Continue acquired and wound down (`market/continue.md`).

### 3.6 Table stakes in December 2026

- Changed-files card with +/- counts, Undo/Review: `codex-2.webp`, `codex-3.webp`, `cursor-4.png`, `jetbrains-ai-junie-7.png`, `conductor-1.webp`.
- Per-change accept/reject, with shortcut hints in the best cases: `gemini-android-studio-1.png`, `warp-1.png`, `jetbrains-ai-junie-6.png`.
- Parallel sessions with a status per session ("Input required", "Waiting for approval"): `jetbrains-ai-junie-7.png`, `windsurf-1.png`, `gemini-android-studio-2.png`.
- Agent hosting (ACP/MCP): `jetbrains-ai-junie-2.png`, `xcode-intelligence-6.png`, `xcode-intelligence-5.png`, `zed-1.webp`. "Supports Claude/Codex" is not a differentiator.
- Model picker grouped by provider, local models included: `gemini-android-studio-5.png`, `zed-3.webp`, `alex-sidebar-1.png`.
- Mode/permission chip in the composer (plan, ask before editing): `claude-desktop-1.webp`, `jetbrains-ai-junie-4.png`, `codex-1.webp`.
- Permissions and sandbox as first-class settings: `gemini-android-studio-7.png`.
- Context or usage indicator (tokens or quota ring): `gemini-android-studio-6.webp`, `jetbrains-ai-junie-7.png`.
- Checkpoint/restore per user turn: `alex-sidebar-2.png`.
- Build card with pass/fail: `gemini-android-studio-3.png`.

### 3.7 Open gaps

1. **No Android and iOS preview together.** Xcode shows only a SwiftUI canvas (`xcode-intelligence-2.jpg`); Android Studio only a Pixel selector (`gemini-android-studio-6.webp`); Claude Code docs describe only an iOS Simulator pane (S7).
2. **Money before the run is invisible**: 0 of 51 screenshots show currency per turn; closest is `kiro-1.png` ("Est. Credits Used: 1.65"). Plan prices moved to credit pools (S2, S4), so subscription users cannot see cost. BYOK tools show it only as it is spent: Cline's task header adds up a task's API cost (https://github.com/cline/cline/issues/8771, accessed 2026-12-02). None of the 51 screenshots shows an estimate before a run.
3. **Run surfaces are terminals**: `conductor-1.webp` (empty Run pane, "Start Dev"), `cline-1.png` ("Command Output"). No screenshot shows an app running on a device as the run result.
4. **Rules and context used are not shown**: only `kiro-1.png` ("Applied steering files").
5. **No scoped always-allow**: `coucou-4.png` ("Toujours autoriser" next to `npx prisma migrate deploy`), `continue-1.png` (no path named).
6. **Result evidence is web-only**: `cursor-3.png` and `codex-2.webp` attach screenshots of web pages; no mobile equivalent.
7. **KMP grounding is absent in every agent product**; kotlin-lsp says KMP support "under development" (`audit/ide-devices.md` E13). Community patches (ksrc, Spyglass, Specter MCP) show demand (`market/pains.md` sections 1, 2).
8. **Legibility**: tiny low-contrast metadata in `codex-1.webp`, `jetbrains-ai-junie-7.png`, `conductor-1.webp`.
9. **The model is not the moat.** On JetBrains' Kotlin Benchmark (real open-source issues), the top five agent setups score 69.7% to 75.3% at $0.35 to $3.13 per task. The cheapest, Junie at 69.7% for $0.35, is 5.6 points behind the best, Claude Code with Opus 5.5 at 75.3% for $0.84 (`market/kmp-market.md:62`). The benchmark is run by JetBrains, which owns Junie, and its tasks are JVM-style, not KMP or iOS [INFERENCE]. Cost varies ninefold while the score varies by under six points, so the value sits in grounding, verification and cost control, not in the choice of model.

### 3.8 Sources (all accessed 2026-12-02)

S1 https://developer.android.com/studio/gemini/feature-comparison · S2 https://www.jetbrains.com/help/ai-assistant/licensing-and-subscriptions.html · S3 https://developer.apple.com/documentation/xcode/setting-up-coding-intelligence · S4 https://docs.github.com/en/copilot/get-started/plans · S5 https://developers.openai.com/codex/pricing · S6 https://claude.com/pricing · S7 https://code.claude.com/docs/en/desktop-ios-simulator · S8 https://cursor.com/pricing · S9 https://usepoly.co/windsurf-pricing (third-party; official page redirects to Devin and was not read) · S10 https://kiro.dev/pricing · S11 https://warp.dev/pricing · S12 https://zed.dev/pricing · S13 `market/coucou.md` (local clone CHANGELOG.md, HEAD f374e781, 2026-12-02) · S14 https://www.alexcodes.app/ · S15 https://github.com/paperclipai/paperclip · S16 https://github.com/nightly-labs/openbot (`market/openbot.md`) · S17 https://www.librechat.ai/changelog/v0.8.9 · S18 https://github.com/open-webui/open-webui · S19 https://github.com/continuedev/continue · S20 https://plugins.jetbrains.com/plugin/14936-kotlin-multiplatform · S21 https://github.com/Kotlin/kotlin-lsp/releases · S22 https://blog.jetbrains.com/kotlin/2026/05/kotlinconf26-keynote-highlights/ · S23 https://android-developers.googleblog.com/2026/05/17-things-android-developers-google-io.html · S24 https://firebender.com/pricing
