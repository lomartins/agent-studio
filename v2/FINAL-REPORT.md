# agent-studio v2: final report

Date: 2026-12-02. Supersedes `synth/FINAL-REPORT.md` (v1) where they conflict; v1 stays in the repo as the record.
Workspace evidence lives under `v2/` (audits, live checks, 51 screenshots, runtime measurements). Paths below are
relative to `v2/` unless they start with a v1 folder name.

Reading guide: section 1 is the decision summary. Sections 3 to 5 are the market evidence (tables, screenshots, pains).
Section 6 is the product thesis, 7 the architecture changes, 8 the business model, 9 the measurements, 10 the ADR
verdicts, 11 the plan, 12 the risks, 13 the v1 errata.

## 1. Executive summary

**User and job.** A Kotlin Multiplatform developer, usually Android-first and on a Mac, changes shared Kotlin and has to
see the result on Android and on iOS. In December 2026 that takes Android Studio with its agent, Xcode 27 with its
agents, and often a terminal agent (Claude Code or Codex). Each verifies one platform or none.

**No longer a differentiator (table stakes, December 2026).** Agent chat with a tool timeline; inline change card with
+/- counts and Undo, Keep or Revert; approvals with auto-approve; plan mode; model picker with BYOK and local models;
parallel sessions with status; hosting third-party agents over ACP (JetBrains, Zed, Xcode 27); rules files; a
build-and-fix loop. Evidence: 51 official screenshots in section 4 (for example `jetbrains-ai-junie-2.png`,
`xcode-intelligence-5.png`, `zed-1.webp`, `gemini-android-studio-1.png`).

**Three evidenced weaknesses of the incumbents.**
1. *Verification is single-platform.* The Android Studio agent verifies on Android only; Xcode 27 agents and the
   Claude Code desktop simulator pane are iOS only (Android is an open request,
   https://github.com/anthropics/claude-code/issues/102400, accessed 2026-12-02); Junie CLI drives AVDs only; the Codex
   app previews a web page (`codex-2.webp`). None of the 51 screenshots shows Android and iOS together. Developer pain
   sample: "agent cannot run or verify on a device" 5 sources, "iOS side blind spot" 7 sources (`market/pains.md`).
2. *Agents write stale Kotlin, Compose and Gradle APIs.* The most frequent pain in the sample (9 sources, 5 of them
   KMP-specific; `market/pains.md` section 1). Incumbents rely on model memory; users patch it with skills and MCP servers.
3. *Money is invisible before the run.* 0 of 51 screenshots show currency per turn or per run. The closest is Kiro, "Est. Credits
   Used: 1.65" (`kiro-1.png`). Plans moved to credit pools: JetBrains credits at $1, Copilot "AI credits" with a
   "flex allotment" that "may change over time" (`verify/pricing-landscape.md`, `verify/claims.md` K02). BYOK tools show money only as it is spent: Cline's task header adds up a task's API cost (https://github.com/cline/cline/issues/8771, accessed 2026-12-02).

**What agent-studio is in v2.** A native macOS studio that turns a chat request into a KMP change that is:
- **Grounded**: the agent works from pinned files and project rules plus a version index of the project (version
  catalog, resolved library versions, their sources and KDoc, the expect/actual map, the Swift-visible API of the shared
  framework). It does not read the whole tree.
- **Verified on both platforms**: one Run plan builds, installs, launches and captures evidence on an Android emulator and
  an iOS simulator, returns a structured result to the agent, and shows it as a card. Measured on JetBrains/kotlinconf-app
  (Linux host, section 9): Android edit-to-running-app about 12 s incremental (10.7 s build, 0.5 s install, about 1 s
  start), 68 s from clean; live emulator frames at about 45 fps over gRPC versus 1.3 fps with the `adb screencap` path
  v1 planned for week 1. iOS numbers need a Mac (`runtime/mac-validate.sh`).
- **Reviewed by source set**: changes grouped as commonMain, androidMain, iosMain and tests, with expect/actual pairs
  side by side, a read-only viewer with Kotlin highlighting and KDoc quick-doc, and a checkpoint per user turn.
- **Costed**: a dollar range before the run, spend per turn after it, and a budget cap as the primary guard.
- **Agent-neutral**: a built-in BYOK and local-model harness, plus an ACP client for agents the developer already has
  (Claude Agent, Codex, Copilot CLI, Gemini CLI, OpenCode; `zed-1.webp`, `jetbrains-ai-junie-3.png`). The app never stores or routes subscription credentials.

**What it is not.** Not an IDE and not an editor ("Open in Android Studio" and "Open in Xcode" hand-offs). macOS only,
because the iOS toolchain is. No token resale. No GenUI or code-playground menus (owner decision, `PRODUCT.md`).

**Business model: reversed.** v1 priced $19/$39/$79 per seat on top of the user's own token bill, with a managed credit
pool as margin. In December 2026 JetBrains AI Pro is $10/month with credits and hosts Claude Agent, Codex and Junie; Copilot
Pro is $10 base; the Android Studio agent is free with BYOK; Coucou Cloud is $9/month on the user's own Anthropic key; and
Anthropic's terms bar paying for, reselling or intermediating Claude usage for end users (`verify/terms.md`). v2 ships a
free beta (BYOK + ACP), then tests an individual Pro at about $8-10/month and a Team tier at about $15-20 per seat for
shared rules, policies, audit and budgets. Those prices are hypotheses until 5 to 10 KMP teams confirm them (section 8).

**Effort.** v1's 40-47 junior-days was the cost of finishing specs on top of package stubs, not a product estimate.
v2: 125-168 person-days to a closed beta without billing for a team that does not use coding agents (billing +15-25 if
the pilot validates it). Built with coding agents, the four-layer model gives 230-375 agent rounds and about 41-51 hours
of the builder's attention, with constants not yet calibrated for this kind of work. Start with two weeks of spikes (iOS
frames, grounding, ACP hosting) and a benchmark of 10 KMP tasks against a terminal agent and the JetBrains or Android
Studio agent, before building the shell (section 11).

**Decisions that changed.** ADR 0007 business model reversed; ADR 0006 iOS frame source re-chosen after Xcode 27 replaced
Simulator.app with Device Hub; ADR 0005 Android uses gRPC from day one; ADR 0003 budget first, rounds second; ADR 0010
rebuilt on semantic tokens for 10 themes; ADR 0004 cards from typed tool results; ADR 0012 gains a read-only viewer.
New: ADR 0013 agent hosting over ACP, ADR 0014 Run plan, ADR 0015 grounding index, ADR 0016 review by source set,
ADR 0017 approvals fail closed (section 10). The 26 errors and gaps found in v1 are listed in section 13.

## 2. What v2 did, and its limits

v1 (harness and brief set up with the Muse Spark agent; seven tracks plus a synthesis, 665 API calls) produced a long report built mostly from documentation and source code.
The owner's critique: no screenshot analysis of the products studied, an executive summary without a product argument,
and a mockup that missed several requirements (files panel, settings, themes, device preview, more chats, install flow;
rebuilt in parallel by a separate agent). v2 was run with Claude Opus 5.5 as reviewer and
Claude Sonnet 5.5 subagents, on 2026-12-02:

| Step | Output (under `v2/`) | Notes |
|---|---|---|
| Critical audit of every v1 track and the synthesis, 4 parallel auditors | `audit/chat.md`, `audit/business-cost.md`, `audit/ide-devices.md`, `audit/design-genui-synthesis.md` | Re-ran the 78 Swift tests in a copy (all pass) plus mutation tests (2 of 4 mutations survive, section 13 E6, E21) |
| Live re-check of v1 claims, prices and terms | `verify/claims.md`, `verify/pricing-landscape.md`, `verify/terms.md` | Every row has a URL and access date |
| Market and pains scan | `market/*.md`, `market/pains.md` (22 pages read, 38 URLs cited), `market/kmp-market.md` | Pain frequencies are a small sample, directional only |
| Official screenshots, vision teardown | `shots/web/` (51 images, reduced; sources in `shots/raw/index-b1.json`, `index-b2.json`), `teardown/notes-b1.md`, `notes-b2.md`, `shots/annotated/` | Marketing images, not runs of the products |
| Runtime measurements on a real KMP app | `runtime/android-measurements.md`, `runtime/run-loop.txt`, scripts | Linux host with KVM; Android only |
| iOS and macOS validation script | `runtime/mac-validate.sh` | Not run: no Mac was reachable from the study host |

Limits that matter for decisions:
- No product was run except the Android emulator path and the Gradle build of `JetBrains/kotlinconf-app` @146e891.
  Competitor UX conclusions come from vendor screenshots and docs, so they show the best case of each product.
- Every iOS number in this report is still unmeasured. The iOS frame source (ADR 0006) is a spike, not a decision.
- The Android emulator ran with SwiftShader software rendering on Linux. CPU numbers do not transfer to Apple Silicon;
  latencies and frame rates are an upper bound for the gRPC path, not a promise [INFERENCE].
- Pain frequencies come from 22 pages read, not a survey. Willingness to pay is untested.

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

## 4. Visual teardown (51 official screenshots)

### 4.1 Method and limits

- **Sources**: 51 images from vendor docs, product pages, newsroom posts and project READMEs, downloaded 2026-12-02. 21 in batch b1 (IDE-native tools), 30 in b2 (agent desktops, companions, chat apps). Per-image page URL and image URL: `shots/raw/index-b1.json`, `shots/raw/index-b2.json`; full table in Appendix B. Four Coucou images come from the project's own repo docs (`docs/media`, `design/captures`).
- **Vision pass**: one model pass per image on 2026-12-02, recorded in `teardown/notes-b1.md` and `teardown/notes-b2.md` (what is visible in the pixels, plus copy/avoid judgement). Contact sheets and full-size raw files stay out of the repo (size, copyright); reduced copies are in `shots/web/`. Annotated figures were drawn after a second, region-level check of each box.
- **Limits**: (1) marketing images, not runs: data is staged, states are curated, no latency or error paths are visible. (2) Crops and composites (`gemini-android-studio-6.webp`, `claude-desktop-1.webp`). (3) Counts of "0 of 51" mean absent from this sample, not absent from the product. (4) Internal inconsistencies seen in staged data, e.g. `jetbrains-ai-junie-7.png` card says "5 files changed" and lists 3, with totals that differ from the activity line. (5) The b1 index captions for `jetbrains-ai-junie-1/2/3.png` and `xcode-intelligence-2.jpg` did not match the pixels; they were corrected on 2026-12-02 after an OCR pass (tesseract 5.5.4) and a region-level vision check. This section follows the pixels. (6) Single-viewer judgement; no user test.

### 4.2 Eight cross-cutting findings

Figures are annotated copies (pink boxes, numbered); reduced originals in `shots/web/`.

1. **Review has converged.** "N files changed +A -D" card with Undo/Review in the thread, step-through or PR-style diff in a side pane. Evidence: `codex-2.webp`, `codex-3.webp`, `cursor-2.png`, `cursor-4.png`, `conductor-1.webp`, `claude-desktop-1.webp`, `xcode-intelligence-4.png`, `jetbrains-ai-junie-7.png`, `gemini-android-studio-1.png`. Table stakes, not a differentiator. Approval scope is the weak point: Auto-Approve has no visible scope.
   ![Proposed-change card with Accept, Reject, Auto-Approve](shots/annotated/fig-6-gemini-accept.jpg)
2. **Preview-next-to-thread is the new frontier, web only.** Codex in-app browser with comment-on-preview (`codex-2.webp`), Open WebUI artifact pane (`owui-1.png`), Cursor demo screenshot in the summary (`cursor-3.png`). Mobile exists per platform only: Xcode SwiftUI canvas (`xcode-intelligence-2.jpg`), Android Studio. No screenshot shows Android and iOS together.
   ![Codex preview pane and Commenting mode](shots/annotated/fig-2-codex-preview.jpg)
   ![Xcode chat beside SwiftUI canvas](shots/annotated/fig-8-xcode-canvas.jpg)
3. **Run surfaces are terminals.** Conductor "Run" pane is empty with "Start Dev" (`conductor-1.webp`, `conductor-2.webp`); Cline shows "Command Output" (`cline-1.png`). None shows an app running on a device as the run result.
   ![Conductor empty Run pane and Ready to merge header](shots/annotated/fig-3-conductor-run.jpg)
4. **Money is invisible before the run.** 0 of 51 screenshots show currency per turn or run; an OCR pass (tesseract 5.5.4) over all 51 agrees, and its only currency strings are app content (`codex-2.webp`, `owui-1.png`). Closest: Kiro "Est. Credits Used: 1.65" (`kiro-1.png`), JetBrains "AI Usage" ring (`jetbrains-ai-junie-7.png`), Android Studio context counter "72.3K / 1M" (`gemini-android-studio-6.webp`), Cline "Usage-Billing" label without amount (`cline-1.png`). Outside the sample, Cline's task header adds up a task's API cost as it runs (https://github.com/cline/cline/issues/8771, accessed 2026-12-02), so the open gap is an estimate before the run and a visible dollar budget for it.
   ![Kiro credits footer](shots/annotated/fig-1-kiro-credits.jpg)
   ![Android Studio context counter and Keep All / Revert All](shots/annotated/fig-7-gemini-context.jpg)
5. **Rules are mostly invisible.** Only Kiro shows "Applied steering files" (`kiro-1.png`); JetBrains shows attachment counts without saying read/edited/referenced (`jetbrains-ai-junie-3.png`). No product shows which rule changed the agent's behaviour.
6. **Approvals: best = exact command plus key hints; worst = unscoped.** Best: `coucou-4.png`, `warp-1.png`. Weakest: "always allow" with no scope next to a deploy command (`coucou-4.png`); "Continue wants to read the current file" without a path (`continue-1.png`). No product shows a scoped always-allow ("this command in this repo").
   ![Coucou approval card](shots/annotated/fig-4-coucou-approval.jpg)
7. **Session supervision is table stakes for parallel agents.** Status per session ("Input required", "Waiting for approval", "Running 2"): `jetbrains-ai-junie-7.png`, `windsurf-1.png`, `conductor-1.webp`, `codex-1.webp`, `gemini-android-studio-2.png` (only "Active").
   ![Air-style session list](shots/annotated/fig-5-air-sessions.jpg)
8. **Legibility is a common weakness.** Tiny low-contrast metadata in `codex-1.webp`, `cursor-4.png`, `conductor-1.webp`, `jetbrains-ai-junie-7.png`, `zed-3.webp`. High-contrast density is an achievable visual differentiator [INFERENCE: not tested with users].

b1 addendum (agent hosting): ACP/MCP hosting exists in all three IDE families: JetBrains (`jetbrains-ai-junie-2.png`), Xcode 27 (`xcode-intelligence-5.png`, `xcode-intelligence-6.png`), Android Studio BYOK providers (`gemini-android-studio-5.png`), plus Zed (`zed-1.webp`). "Bring your own agent" alone does not differentiate.
![Zed ACP registry](shots/annotated/fig-9-zed-acp.jpg)
![Cursor summary with demo screenshot and Testing checklist](shots/annotated/fig-10-cursor-summary.jpg)

### 4.3 Key screens

| product | file | what it shows | copy | avoid |
|---|---|---|---|---|
| Gemini in Android Studio | `gemini-android-studio-1.png` | Proposed-change card, -0/+19 diff, Accept/Reject/Auto-Approve, blocking banner with Stop | Blocking banner naming what it waits for | ~10-line diff viewport, no line numbers, Auto-Approve scope hidden |
| | `gemini-android-studio-6.webp` | Changes (2 files) Keep All/Revert All, "Gemini 3.7 Flash", "72.3K / 1M" | Per-file +N, counter near composer | All-or-nothing revert, unexplained counter |
| | `gemini-android-studio-7.png` | Settings: Agent Permissions, Shell Sandbox, Fast/Thinking model roles with "used for" captions | Role-based model assignment | n/a |
| JetBrains / Air | `jetbrains-ai-junie-7.png` | Sessions by project/branch, status glyph, "Input required", AI Usage ring, "5 files changed . Since last turn" | Best parallel-agent supervision | Tiny metadata; card count mismatch; cryptic "6.1 Sol Medium" |
| | `jetbrains-ai-junie-2.png` | Agent picker: Chat, Junie, Claude Agent, Codex, Copilot, "Install From ACP Registry..." | One picker for agents | Modes and providers mixed; no auth/cost per agent |
| | `jetbrains-ai-junie-6.png` | Junie CLI review: findings as risk + verification, "Accept all ctrl+a / Accept selected ctrl+s" | Findings with path:line and shortcuts | No explicit Reject, no severity |
| Xcode 27 | `xcode-intelligence-4.png` | Conversation window: sidebar, transcript ("18s . 1 file edited"), artifacts diff pane | Three togglable panes; per-turn footer | n/a |
| | `xcode-intelligence-2.jpg` | Chat left, editor, SwiftUI canvas right ("Message Codex") | Cause and effect visible together | Narrow chat; iOS only |
| | `xcode-intelligence-6.png` | "Add an ACP Agent" sheet: name, executable, interpreter | Plain 3-field setup | No browse, env/args or connection test |
| Copilot for Xcode | `github-copilot-1.png` | Agent chat with named tools, `get_errors` self-check, floating Diff View | Named tools build trust | Floating diff over the work; bare "Done" |
| Alex Sidebar | `alex-sidebar-2.png` | "Restore Checkpoint" per user turn, bordered tool cards, "Cmd-Backspace stop" | Checkpoint per turn | Faint restore control; no composer while running |
| | `alex-sidebar-1.png` | OpenRouter key, custom models, "Test Model", capability flags | Test Model button | Copy says no localhost, example is localhost |
| Amper | `kmp-tooling-1.png` | Hover diagnostic with template provenance and valid values | Error provenance + valid values | Not a KMP target demo |
| Claude Code | `claude-desktop-1.webp` | Tool log, "Queue another message...", "Ask before editing" chip | Queue while running | No visible approve on Write |
| | `claude-desktop-2.webp` | Repo + branch picked before the run | Repo/branch up front | Dropdown hides sessions |
| Codex | `codex-2.webp` | Thread + in-app browser, "Commenting", "2 files changed +32 -3" Undo | Comment on rendered preview | No cost |
| | `codex-1.webp` | Strip: permissions, model, effort, "Work locally", branch | All run settings in one strip | Tiny low-contrast text |
| | `codex-3.webp` | IDE "Codex Diff", "Edited 3 files" Undo/Review | Screenshots as artifacts | No cost/time |
| Cursor | `cursor-3.png` | Summary with demo screenshot, Testing checklist, "Create PR" | Result = evidence + one action | Web-only evidence |
| | `cursor-4.png` | PR bar, "21 Files Changed +6234 -1008", Squash & Merge | PR state above diff | No cost/time |
| Conductor | `conductor-1.webp` | "Ready to merge" + Merge, Checks tab, empty Run pane "Start Dev ⌘R" | Merge-readiness header; run pane per workspace | Run pane is a terminal |
| Coucou | `coucou-4.png` | Approval: command chip, Refuser [N] / Toujours autoriser / Autoriser [Y] | Exact command + key hints | Unscoped always-allow |
| | `coucou-3.png` | Notch checklist Read/Edit/Bash/Done + live diff | Progress + diff together | No stop/approve |
| Zed | `zed-1.webp` | ACP registry cards with version, ID, Install | Registry as list | No trust/permission info |
| | `zed-3.webp` | Searchable model picker, "Configure" | n/a | No price/context hints |
| Kiro | `kiro-1.png` | "Applied steering files", "Est. Credits Used: 1.65  Elapsed Time: 2m 4s" | Spend and rules per turn | Credits are not currency |
| Devin Desktop | `windsurf-1.png` | Sessions board: "Waiting for approval", "Working..." | Board grouped by status | Unexplained dot colours |
| Warp | `warp-1.png` | Diff card: Cancel ^C, Refine R, Edit E, Apply Changes ↵ | "Refine" as first-class action | n/a |
| Continue | `continue-1.png` | "Continue wants to read the current file" | n/a | No tool or path named |
| Cline | `cline-1.png` | "Worked for 6s and made 2 tool calls", billing/model/effort | Turn summary line | No amount shown |
| Paperclip | `paperclip-2.png` | MCP gateway "Who can use it" | Plain-language access rule | Tool counts inconsistent (15 vs 10) |

Remaining files (`cline-2`, `coucou-1/2`, `continue-2`, `cursor-1/2`, `librechat-1`, `openbot-1`, `owui-1`, `paperclip-1`, `conductor-2`, `zed-2`, `gemini-android-studio-2/3/5`, `jetbrains-ai-junie-1/3/4`, `xcode-intelligence-3/5`) are described in Appendix B and the notes files.

### 4.4 What agent-studio copies

- Changed-files card with +/- and Undo/Review per turn, scoped "since last turn" (`jetbrains-ai-junie-7.png`, `codex-2.webp`).
- Exact command plus key hints on approvals (`coucou-4.png`, `warp-1.png`); named tools in the transcript (`github-copilot-1.png`).
- Merge/ready header and per-workspace run pane (`conductor-1.webp`); status per session (`jetbrains-ai-junie-7.png`, `windsurf-1.png`).
- Preview beside the thread with tap-to-comment, mapped to Android and iOS device frames (`codex-2.webp`) [INFERENCE: feasibility measured in `runtime/`, not here].
- Result as evidence: device screenshot plus test list plus one action (`cursor-3.png`).
- Spend and applied-rules footer per turn, in currency (`kiro-1.png`).
- Checkpoint per user turn (`alex-sidebar-2.png`); role-based model assignment (`gemini-android-studio-7.png`); Test Model button (`alex-sidebar-1.png`).

### 4.5 What agent-studio avoids

- Unscoped "always allow" (`coucou-4.png`); permission text without the path (`continue-1.png`); invisible Auto-Approve scope (`gemini-android-studio-1.png`).
- Floating diff windows over the work (`github-copilot-1.png`); popovers that hide the transcript (`gemini-android-studio-2.png`).
- Credits or counters without currency (`kiro-1.png`, `gemini-android-studio-6.webp`).
- Terminal-only run panes (`conductor-1.webp`); all-or-nothing revert (`gemini-android-studio-6.webp`).
- Tiny low-contrast metadata (`codex-1.webp`, `jetbrains-ai-junie-7.png`); three overlapping selectors for mode, autonomy and agent (`jetbrains-ai-junie-1.png`).
- Staged-looking inconsistencies in our own mockups: counts must match lists (`jetbrains-ai-junie-7.png`).

## 5. Developer pains (KMP and mobile, Dec 2026)

Source: `market/pains.md` (22 pages, all accessed 2026-12-02), `market/kmp-market.md`. Quotes are verbatim from fetched pages.

### 5.1 Method and limits

- 22 pages read: Reddit threads (r/androiddev, r/KotlinMultiplatform, r/Kotlin, r/iOSProgramming, r/Jetbrains, r/cursor, r/vibecoding, r/AI_Agents), one HN thread, dev.to, vendor/community GitHub repos, JetBrains and Google blogs.
- Not covered: X/Twitter, Google Issue Tracker, most YouTrack issues, r/ClaudeAI, Copilot/Codex issue trackers. Skewed to Reddit.
- "Sources" is the count of distinct pages read, not market frequency. Few threads are KMP-specific (5 flagged KMP); most complaints are Android-only or iOS-only, so KMP demand is an [INFERENCE] from the intersection. Dates marked "~" are derived from Reddit relative age or thread ID [UNVERIFIED].
- Demand signal: community tools that patch one pain (ksrc, kotlin-lib-mcp, Library-Insight, AndroJack MCP, compose-skill, kmp-skills, Spyglass, Specter MCP, XcodeBuildMCP/MobileBuildMCP).

### 5.2 Ranked table

| # | pain | sources | severity | incumbents failing | implication for agent-studio |
|---|---|---|---|---|---|
| 1 | Obsolete or wrong KMP/Compose/Gradle APIs | 9 (5 KMP) | High | Gemini in Android Studio, Junie (`build.gradle.kts`), Cursor/Claude Code without grounding | Ground the agent in the project's lockfile/catalog, library sources and `kdoc.jar`; pre-seed KMP rules. Measure compile-pass rate |
| 2 | Agent cannot run or verify on a device | 5 + 3 tools | High | Xcode agents (iOS only), Android CLI (Android only), Claude Code simulator pane (iOS only), Spyglass (JVM previews only) | One verify loop: build, install, launch, screenshot on iOS Simulator and Android emulator; make it agent-callable |
| 3 | iOS blind spot for KMP (Swift/Kotlin boundary, iOS build loop) | 7 | High | Xcode AI, Android Studio, Junie | Show the Swift-visible API of shared Kotlin; run iOS tests on simulator; diagnose link/heap failures |
| 4 | Gradle failures and slow loops | 6 (4 KMP) | High | Junie, Gemini, agents in Linux sandboxes | Drive Gradle safely (targeted tasks, `--continue`); diff approval on `build.gradle.kts`; cache dependency sources |
| 5 | Cost and rate-limit surprises | 6 | Medium-high | Junie credits, Gemini tiers, Claude weekly caps | Per-turn and per-run cost in currency, budget guard (0 of 51 screenshots show it, see section 4) |
| 6 | Context limits on large projects | 4 | Medium-high | Gemini (4 MB, one-file conventions), Xcode | Pinned files and rules by default (owner decision). [INFERENCE] No evidence yet that developers want pinning, only that whole-project reading fails; validate with a user test |
| 7 | IDE lock-in, Xcode/Studio switching | 5 | Medium | Xcode agents, Android Studio Gemini | App outside both IDEs, opens them only when needed. Weakens as Android Studio adds bring-your-own-agent |
| 8 | Privacy / company code policy | 3 | Medium (high if regulated) | Gemini free tier (training), cloud-only tools | Per-project egress controls, local model option, audit log. LGPD angle [UNVERIFIED] |
| 9 | Slowness / timeouts | 4 | Medium | Gemini agent, Xcode AI | Mostly table stakes; streaming, resumable runs |
| 10 | Destructive edits / trust | 3 | Medium | Gemini agent, Junie | Per-hunk review, checkpoints, protected-file list |
| 11 | UI/UX friction in IDE chats | 3 | Low | Android Studio tool window, Xcode | Low moat; keyboard-first, wide code view |

### 5.3 Representative evidence

- "Either this is almost no documentation or what is there is out of date and the sample code will not compile." u/MKevin3, r/KotlinMultiplatform, 2025-09-17. https://reddit.com/r/KotlinMultiplatform/comments/1njoeqr/i_get_ai_is_great_but_it_is_less_than_helpful
- "it writes a screen, says "done", and then I open Android Studio and the padding is off, text is clipped, or the dark theme is broken. It never saw the UI." Spyglass author, r/Kotlin (date not in extract). https://www.reddit.com/r/Kotlin/comments/1x7e998/i_got_tired_of_my_ai_agent_writing_compose_ui_it/
- "the agent writes Swift, can't run xcodebuild or the Simulator, and hands back code it never compiled." r/AI_Agents, ~Nov-Dec 2026 [UNVERIFIED date]. https://www.reddit.com/r/AI_Agents/comments/1y6omf0/coding_agents_fail_quietly_when_they_cant_run_the/
- "how are you going to tell me that all my credits are used up for this big project I was doing?" u/CamelSmall7104, r/Jetbrains, 2026-04-12. https://www.reddit.com/r/Jetbrains/comments/1sj4ldc/jetbrains_junie_need_to_fix_their_credit_system/
- "he tries to delete all my depedencies and configurations for build.gradle.kts files" (Junie, KMP/CMP project), r/Jetbrains, ~2026-02. https://reddit.com/r/Jetbrains/comments/1qv0mrf/why_junie_hates_my_buildgradlekts_files

Counterpoint: Anthropic ships an iOS Simulator pane in Claude Code Desktop (https://code.claude.com/docs/en/desktop-ios-simulator); docs describe only iOS [INFERENCE]. JetBrains answered pain 1 with `kdoc.jar` (KotlinConf'26); Google answered Android-only pain 2 with Android CLI preview rendering (I/O 2026).

### 5.4 Adoption numbers (`market/kmp-market.md` section 1)

| metric | value | source (accessed 2026-12-02) |
|---|---|---|
| Developers with Kotlin experience | 8.1M worldwide (2025) | https://kotlinlang.org/state-of-kotlin-2026/ |
| Older, narrower figure | 2.5M "regularly write Kotlin" (different measure; cite both, never mix) | https://kotlinlang.org/docs/kotlin-foundation.html |
| KMP share among cross-platform developers | 7% (2024) to 18% (2025) | https://kotlinlang.org/state-of-kotlin-2026/ |
| KMP apps in App Store top 10,000 | nearly tripled since early 2024 (JetBrains claim) | same page |
| Community libraries | 4,000+ | same page |
| Professional Android developers using Kotlin | 92% | https://blog.jetbrains.com/kotlin/2026/05/kotlinconf26-keynote-highlights/ |

**Caveat: the number of KMP developers is not published.** 18% is a share of cross-platform developers, not of Kotlin developers; never multiply it by 8.1M. [INFERENCE] The upper bound is far below 8.1M; validate against the JetBrains Developer Ecosystem 2025 raw tables. Size the beachhead as Android developers adding iOS plus teams already on KMP.

## 6. Product thesis

**One line.** The KMP change you can trust: grounded in your versions, verified on Android and iOS, reviewed by source
set, with the cost shown before you run it.

### 6.1 Who switches, from what, and why

| Today (Dec 2026) | What breaks for a KMP developer | What agent-studio offers instead |
|---|---|---|
| Android Studio + its agent (Gemini or BYOK, `gemini-android-studio-*`) | Verifies Android only; iOS is out of scope; agent proposes stale Compose and Gradle APIs (pains 1, 2) | Same agents via ACP or BYOK, plus iOS in the same run and a version index |
| Xcode 27 + Claude Agent or Codex (`xcode-intelligence-2/4/5`) | Swift-first; the shared Kotlin module is a binary framework to it; no Android | Kotlin-side change and the Swift-visible API delta in one review |
| Claude Code or Codex desktop (`claude-desktop-1`, `codex-2`) | General-purpose; preview is a browser or the iOS simulator; no KMP structure in review | Device evidence on both platforms; review grouped by source set |
| JetBrains IDE + Junie/Air (`jetbrains-ai-junie-7`) | Strongest overall; KMP plugin runs iOS targets, but agent-driven iOS verification is not documented (`market/index-b1.md`) | Narrower but complete loop outside the IDE, any agent |

The beachhead is Android developers who already ship or are adding an iOS target with KMP, on macOS. Their number is not
published; KMP is 18% of cross-platform developers in JetBrains' 2025 data and 8.1M developers have Kotlin experience,
but multiplying the two is wrong (`market/kmp-market.md` section 1).

### 6.2 Five pillars and how defensible each is

| Pillar | Evidence it matters | Who could copy it, and how fast [INFERENCE] |
|---|---|---|
| Verify on both platforms (Run plan, device frames, evidence cards) | Pains 2 and 3 (12 sources); no screenshot shows both platforms | JetBrains is closest (KMP plugin + ACP agents). Google and Apple have no reason to cover the other platform. Window: months, not years |
| Grounding in the project's versions | Pain 1 (9 sources); JetBrains ships kdoc.jar and kotlin-lsp, Google ships the Android CLI (`market/kmp-market.md`) | Anyone can consume the same plumbing; value is in packaging it per project, for any agent |
| Review by source set (expect/actual pairs, Swift-visible API delta) | Review UX is table stakes but file-based everywhere (section 4) | Cheap to copy; nobody has a reason to unless KMP is their focus |
| Cost before and after the run | 0 of 51 screenshots show money; credit pools confuse (pain 5, 6 sources) | Easy to copy; a trust signal more than a moat |
| Agent neutrality (BYOK harness + ACP host) | JetBrains, Zed and Xcode 27 already host ACP agents | Not unique; required so the developer keeps the agent and plan they pay for |

None of the five is a moat alone. The bet is focus: the only tool whose whole surface is the KMP change loop. If the
benchmark in section 11 does not show a clear gain in device-verified pass rate or time to a verified
change, the thesis fails and the project should stop or narrow to a plugin.

### 6.3 What we copy (table stakes) and what we avoid

Copy, with the source that does it best:
- Change card in the thread with "N files changed +A -D", Undo and Review (`codex-2.webp`, `codex-3.webp`,
  `jetbrains-ai-junie-7.png`); step-through review (`cursor-2.png` "Review Next File").
- Per-turn footer with duration and files edited (`xcode-intelligence-4.png` "18s . 1 file edited"; `cline-1.png`
  "Worked for 6s and made 2 tool calls"); add dollars, which none of them show.
- Session list with live status, including "Input required" (`jetbrains-ai-junie-7.png`), "Waiting for approval"
  (`windsurf-1.png`).
- Composer strip with permission mode, model, effort and branch in one row (`codex-1.webp`); "Queue another message"
  while running (`claude-desktop-1.webp`).
- Approval card with the exact command and keyboard hints (`coucou-4.png`, `warp-1.png`).
- Result summary that carries evidence and one action (`cursor-3.png`: screenshot, test checklist, Create PR).
- Model assignment by role with "used for" captions (`gemini-android-studio-7.png`); "Test Model" for custom
  endpoints (`alex-sidebar-1.png`); checkpoint per user turn (`alex-sidebar-2.png`).

Avoid:
- Tiny, low-contrast metadata (Codex, Cursor, Conductor, Air, Zed). Legible density is an achievable visual difference.
- Unscoped "always allow" next to a risky command (`coucou-4.png`); permission prompts that do not name the path
  (`continue-1.png`).
- Floating diff windows over the work (`github-copilot-1.png`); all-or-nothing Keep All/Revert All only
  (`gemini-android-studio-6.webp`).
- Run panes that are empty terminals (`conductor-1.webp`): the run result should be the app on the device.
- Usage shown as tokens or credits without currency (`gemini-android-studio-6.webp` "72.3K / 1M", `kiro-1.png`).

### 6.4 Owner requirements that stay fixed

From `PRODUCT.md` and the owner's mockup feedback: chat + agent + rules; no GenUI or code-playground menus; read-only
code view with Kotlin highlighting and KDoc quick-doc, no editor; files panel separate from the chat list; several
chats; settings for model, theme, language and mascot, persisted; device preview for iOS and Android; themes including
Dracula, Nord, One Dark, GitHub Dark and Light, Solarized Dark and Tokyo Night; an install flow; pt-BR by default with en
and es; the mascot Berilo (Beryl in English).

## 7. Architecture changes from v1

v1's split stays: SwiftUI shell, `packages/agent` (AgentKit), `packages/devices` (DeviceKit), `packages/genui`,
`packages/i18n`, typed event stream (decision B5). v2 changes what plugs into it.

### 7.1 Agent hosting: built-in harness plus ACP host (new ADR 0013)

```
ConversationEngine ── AgentHost (protocol)
                        ├─ BuiltInHarness   BYOK HTTP: Anthropic, OpenAI, Gemini, OpenAI-compatible local (Ollama, LM Studio)
                        └─ ACPHost          JSON-RPC over stdio to an ACP agent process the user installed and signed in to:
                                            Claude Agent adapter, Codex, Copilot CLI (ACP server), Gemini CLI, OpenCode
both ──> normalised AgentEvent stream (v1 B5) ──> approvals, cost ledger, cards, transcript
```

- The app never reads, stores or proxies subscription credentials. Each ACP agent runs its own login. This follows
  Anthropic's Claude Code terms (no third-party claude.ai login, no routing of Free/Pro/Max credentials, no
  intermediating usage; https://code.claude.com/docs/en/legal-and-compliance, accessed 2026-12-02) and OpenAI's rule
  that app-server authentication was never allowed for commercial or hosted services (`verify/terms.md` T4-T6).
- Hosting the user's own unmodified Claude Code is likely inside the terms' carve-out but not explicitly confirmed for a
  local desktop host: get written confirmation before release (V11).
- Direct Codex app-server integration with "Sign in with ChatGPT" needs an OpenAI client ID; paid closed-source apps go
  through an interest form. Until then Codex is reached over ACP or BYOK.
- Gemini CLI OAuth tokens must not be reused by third-party tools (`verify/terms.md` T10).
- Bounds: hosted agents get their own flags where they exist (`--max-turns`, `--max-budget-usd` for Claude Code); the
  v1 round counter applies to the built-in harness only.

### 7.2 Run plan (new ADR 0014)

A `RunPlan` is one observable unit per platform: `resolve -> build -> install -> launch -> capture -> report`. Each phase
records start, duration, exit cause and artifacts. The agent calls one tool, `run_on_devices(platforms, checks)`, and
receives a compact structured result (status per phase, first error with file:line, screenshot ids, UI tree summary),
not raw logs, to keep tokens down.

| Platform | Build | Install and launch | Evidence |
|---|---|---|---|
| Android | Gradle `:<app>:installDebug` or Google's Android CLI (`android run`, stable since I/O 2026) | `adb install -r`, `am start -W` (TotalTime recorded) | gRPC screenshot, logcat slice, UI tree |
| iOS | `xcodebuild -scheme <s> -destination 'platform=iOS Simulator,id=<udid>' build` (runs the Gradle framework task) | `simctl install`, `simctl launch` | frame capture (7.3), `simctl` log slice, idb UI tree if present |

Measured constraints (section 9): about 12 s per incremental Android cycle and about 6 GB of build memory. Verification
runs once per plan step, not per tool call. Failures must be named: an OOM-killed Gradle daemon surfaces as "Gradle daemon
killed: out of memory", not "exit 1" (seen during this study).

### 7.3 Device frames and input (ADR 0005 revised, ADR 0006 re-chosen)

| Target | Live frames | Input | Fallbacks |
|---|---|---|---|
| Android emulator | emulator gRPC `streamScreenshot` (measured about 45 fps, touch-to-frame p50 31 ms) | gRPC `sendTouch`, `sendKey` | `screencap` for evidence only (1.3 fps); `screenrecord` stops at 180 s |
| Android device | scrcpy 5.x (`--video-source`, `--new-display`) | scrcpy control | `screencap` |
| iOS simulator | Spike decides, in this order: (1) `idb video-stream` h264 (idb 1.7.8 is maintained; Xcode 27 Device Hub compatibility unverified), (2) ScreenCaptureKit capture of the Device Hub window (needs Screen Recording permission), (3) polled `simctl io screenshot` | idb `ui tap/swipe`, or `simctl io` where available | (3) is the degraded path |

v1 designed iOS around capturing the `Simulator.app` window. Xcode 27 replaced it with Device Hub (JetBrains KMP plugin
issue KMT-2719 "Spawn DeviceHub for Xcode 27"; https://developer.apple.com/documentation/xcode/device-hub). The
3-day spike runs `runtime/mac-validate.sh` first.

### 7.4 Grounding index (new ADR 0015)

Built on project open and refreshed on Gradle sync:
1. Versions: parse `gradle/libs.versions.toml` and the resolved dependency graph (Gradle tooling API) per source set.
2. Library knowledge: download `-sources` artifacts and KDoc for the resolved versions (kdoc.jar where JetBrains
   publishes it); index symbols with signatures and KDoc.
3. KMP structure: targets, source sets, expect/actual pairs, and after an iOS build the Swift-visible API of the shared
   framework (from the generated header).
4. Agent tools: `project_versions()`, `kotlin_api(symbol)`, `expect_actual(symbol)`, `swift_api(symbol)`.

kotlin-lsp is not the base: its KMP support is still "under development" (https://kotlinlang.org/docs/kotlin-lsp.html,
checked 2026-12-02). The index is what the pinned-files design needs: precise context instead of whole-tree reads.
Success metric for the spike: compile-pass rate on 10 KMP tasks with and without the index (pain 1).

### 7.5 Review by source set (new ADR 0016) and the read-only viewer (ADR 0012 amended)

- `ChangeSet` per turn, grouped by source set (commonMain, androidMain, iosMain, test sets), expect and actual
  declarations adjacent, plus the Swift-visible API delta when the iOS build ran.
- Per-file Keep or Revert; checkpoint per user turn (git snapshot in a worktree); "since last turn" scope.
- Read-only viewer: tree-sitter-kotlin highlighting and syntactic KDoc hover, with library KDoc from the grounding index.
  kotlin-lsp hover is an optional later mode. "Open in Android Studio" and "Open in Xcode" for editing.

### 7.6 Approvals (new ADR 0017, decision B6 revised)

- Fail closed: no handler, a crash or a timeout means deny and tell the agent. v1's suite lets a fail-open mutation
  survive (section 13 E6); the test is a release blocker.
- The card shows the exact command or path, cwd, and the files it touches; Y and N shortcuts.
- "Always allow" is scoped and visible: tool + command pattern + repository, listed in Settings, revocable.
- Timeout: for hosted agents, the host's hook timeout minus a margin (Coucou: 115 s for Claude, 110 s for others,
  under a 120 s hook); none for the in-process harness.

### 7.7 Cost ledger (ADR 0003 and 0009 revised)

int64 micro-USD as in v1. New: a pre-run envelope (min, likely, max) from the price table, the pinned context size and
the round cap; spend per turn in the turn footer; a per-run budget cap on by default as the primary guard, rounds as the
secondary guard; unknown price fails closed. For hosted agents the ledger records what the agent reports and labels it
"estimate"; one ledger across agents, exportable.

### 7.8 Cards (ADR 0004 revised)

Closed native catalog. First-party cards come from typed tool results: `RunResult` (both platforms, screenshots),
`TestResult`, `ChangeSet`, `CostEnvelope`, `ApprovalRequest`. MCP Apps `ui://` content is off by default and pinned to
the dated spec (2026-01-26) if enabled. No GenUI menu.

### 7.9 Themes (ADR 0010 rebuilt)

A semantic token layer of about 40 roles (surfaces, text, borders, accents, status, diff, syntax), one JSON file per
theme, a contrast gate per theme in CI, and optional import of VS Code or JetBrains themes. The v1 palette becomes one
theme among about ten.

## 8. Business model (reversed)

### 8.1 What v1 proposed and why it no longer holds

v1 (ADR 0007): Starter $19, Team $39, Enterprise from $79 per seat per month, BYOK on every plan, plus a managed credit
pool as a margin source. The arithmetic is correct (re-computed in `audit/business-cost.md`: $5.64 Sonnet, $0.289 Haiku,
$11.28 Opus, $22.28 Fable per seat-month on v1's workload; the Haiku figure holds only for prompts up to 100K tokens, above which Haiku 5.5 costs five times as much; see E26), but three facts break the model:

1. The workload behind those numbers (2.0M input and 0.4M output tokens per seat-month) is small for agentic use, and
   Fable already exceeds the $12 managed credit (`audit/business-cost.md`).
2. Reselling or intermediating model usage is barred or needs partner approval: Anthropic (no claude.ai login for third
   parties, no routing of Free/Pro/Max credentials, no paying for or intermediating usage; resale barred without express
   approval), OpenAI (app-server auth never permitted for commercial or hosted services; account resale barred). Gemini
   CLI OAuth tokens may not be reused by third-party tools (`verify/terms.md`, Answer first and T1-T10).
3. Incumbent prices, live on 2026-12-02 (`verify/pricing-landscape.md`):

| Offer | Entry price | What the developer gets | Limits and catches |
|---|---|---|---|
| Android Studio agent | Free (API key, Google One AI Pro or Ultra raise limits) | Agent Mode, MCP, Skills, Compose preview generation, Journeys | Android only; Free tier data used for training (developer.android.com/studio/gemini/feature-comparison, updated 2026-11-05) |
| JetBrains AI | Pro $10/mo = 10 credits at $1; Ultimate $30 = 35 credits | AI chat, Junie, ACP agents (Claude Agent, Codex) in the IDE | Credits run out; IDE-bound (jetbrains.com/help/ai-assistant/licensing-and-subscriptions.html) |
| GitHub Copilot | Pro $10 (1,000 base + 500 flex credits at $0.01) | Agent mode in VS Code, JetBrains, Xcode; CLI with ACP | "Flex allotment" can change; Pro+ $39 for third-party agents (docs.github.com, Copilot billing) |
| ChatGPT with Codex | Free (limited), Go $8, Plus $20 | Codex app, CLI, IDE extension | Per-5-hour message estimates "not fixed" (chatgpt.com/pricing) |
| Claude with Claude Code | Pro $20 monthly ($17 annual), Max $100 | Claude Code CLI and desktop, iOS simulator pane | Weekly and 5-hour limits (claude.com/pricing) |
| Coucou Cloud | $9/mo on the user's own Anthropic key | Companion app, phone approvals; Solo/Pro/Max "coming" | v0.9.1, 2026-12-01 (github.com/Louis-CFM/coucou) |
| Devin Desktop (Windsurf) | Free; Pro $20; Teams $80 flat up to 100 members | Agent IDE, parallel sessions | (windsurf.com/pricing) |

A KMP developer already pays $10-20 a month for an agent and its tokens. v1 asked $19-39 more for a shell around the
same tokens. That is about 2x JetBrains AI Pro and Copilot Pro, for less breadth.

### 8.2 v2 model

Principle: the developer keeps the agent and the plan they already pay for; agent-studio charges for the KMP
verification loop and for team control, never for tokens.

| Plan | Price (hypothesis) | Killer feature | Includes |
|---|---|---|---|
| Free | $0 | Verify a KMP change on Android and iOS in one run, with your own agent | BYOK and local models, ACP agents, one project open, one Android and one iOS target, review by source set, cost ledger, pt-BR/en/es |
| Pro | about $8-10 per month | Parallel agents in worktrees, each verified on devices, with evidence history | Unlimited projects and targets, physical devices (scrcpy), run history and evidence export, scheduled verification runs |
| Team | about $15-20 per seat per month | Shared rules and policies with per-person budgets and an audit trail | Shared rules and scoped allowlists, budget caps per member and per run, audit log export, central billing; SSO later |

No managed provider pool; the v1 `MANAGED_POOL` flag stays off unless a provider partnership allows it.

Unit economics. With BYOK our token cost is zero. Assumptions, to validate: payment processing plus merchant-of-record
tax handling 10% [ASSUMPTION], infrastructure (update feed, crash reports, license and policy sync) $0.50 per paying user
per month [ASSUMPTION].

| Plan | Price | Fees | Infra | Contribution | Margin | Paying users per $100k of annual cost |
|---|---|---|---|---|---|---|
| Pro | $9.00 | $0.90 | $0.50 | $7.60 | 84% | about 1,100 |
| Team | $18.00 | $1.80 | $0.50 | $15.70 | 87% | about 530 seats |

Arithmetic: 100,000 / (7.60 x 12) = 1,096; 100,000 / (15.70 x 12) = 531. The KMP developer population is not published
(`market/kmp-market.md`), so these counts cannot be checked against a market size yet. Read them as the bar the beta must
show a path to, not as a forecast.

### 8.3 Distribution option [INFERENCE]

Developers patch stale-API and device blind spots with skills and MCP servers today (`market/pains.md`). Publishing the
device and grounding tools as a free MCP server for Claude Code, Codex and Junie would put agent-studio's core capability
where developers already work and make the app the best interface to it. Trade-off: it gives away part of the free tier's
value. Decide after the benchmark in section 11: ship it if the app's review, live frames and cost ledger are what beta
users value most; keep the tools in the app if verification itself is the reason they come.

### 8.4 Pilot playbook

- Cohort: 10 KMP developers or 3-5 teams, macOS with Xcode 27, a real KMP app with Android and iOS targets.
- Pilot: 14 days, one project, free, with a 30-minute onboarding call and a feedback form at day 7 and day 14.
- Activation within 48 hours: app installed (notarized), project detected (targets, source sets), AVD and simulator found,
  BYOK key or ACP agent connected, first Run plan green on both platforms, first change reviewed and kept.
- Success: at least 3 device-verified changes per developer per week; at least half of runs use both platforms; at least
  6 of 10 say they would pay about $9 a month.
- Cut: if fewer than 3 of 10 developers run both platforms weekly after two cohorts, or the benchmark in section 11 shows
  no gain, stop or narrow to the MCP server.

## 9. Measurements

All numbers below were measured on 2026-12-02 on one Linux host (x86_64, 16 cores, 31 GB RAM, KVM). Raw data and scripts:
`runtime/android-measurements.md`, `runtime/android-measurements*.json`, `runtime/run-loop.txt`, `runtime/measure_android*.py`,
`runtime/run_loop.sh`. Emulator 36.5.11, AVD Pixel 7 (1080x2400), Android 15 (API 35), x86_64 image, SwiftShader software
rendering (no host GPU), scrcpy 5.0.1.

### 9.1 Getting frames out of the Android emulator

| Path | p50 | p95 | Payload | Verdict |
|---|---|---|---|---|
| `adb exec-out screencap -p` (v1 week-1 plan) | 756 ms | 1176 ms | 1.37 MB PNG | about 1.3 fps; evidence shots only |
| `adb exec-out screencap` raw | 343 ms | 642 ms | 10.4 MB | about 3 fps; not live |
| gRPC `getScreenshot` PNG, 540x1200 | 18.8 ms | 21.1 ms | 125 KB | agent "eyes": cheap enough after every step |
| gRPC `streamScreenshot` RGB888, 540x1200, under continuous swipes | 19.5 ms gap | 31.5 ms gap | 1.94 MB/frame | 363 frames in 8 s, about 45 fps |
| gRPC `sendTouch` swipe to next streamed frame (n=15) | 31 ms | 43 ms | | interactive |
| `adb shell input tap` round trip | 24 ms | 27 ms | | fine for agent taps, not for drags |
| `screenrecord --output-format=h264` | TTFB 818 ms | | 3.5 Mbit/s | slow start; stops at 180 s |
| scrcpy `--no-window --record`, H.264, max 1200 | 254 frames in 6 s | | 2.5 Mbit/s | about 43 fps; the path for physical devices |

Resource use: emulator RSS 3.1-3.8 GB. Implication: the live Android view is a day-one feature at the same
implementation cost as polling (one proto file, one gRPC client). v1's ADR 0005 ordering was wrong (section 13 E12).

### 9.2 Run on device, on a real KMP app

Target: `JetBrains/kotlinconf-app` @146e891, `:app:androidApp:assembleDebug`; Java 21; Gradle daemon `-Xmx4g`, Kotlin
daemon `-Xmx3g`; dependency cache warm.

| Step | Result |
|---|---|
| Cold build (`clean`, `--no-build-cache`) | 68.2 s, 129 tasks |
| Incremental build after editing one commonMain file | 10.7 s |
| No-change build | 1.5 s |
| `adb install -r` (51.1 MB debug APK) | 0.4-0.5 s |
| Cold start, `am start -W` TotalTime | 1157 ms first, 988 ms after the incremental install |
| Peak memory of the build (systemd MemoryPeak, includes page cache) | 6.10 GB |

One edit-build-install-launch cycle on Android costs about 12-13 s on this host. With the emulator (3.1-3.8 GB) the
Android side alone needs about 10 GB; the iOS simulator and Xcode build come on top. A 16 GB Mac will be tight; the
product needs a memory budget view and a one-platform-at-a-time mode [INFERENCE: measure on Apple Silicon].

Failure found while measuring: the first three builds died with "exit 1" and no Gradle error. The kernel had OOM-killed
the Gradle daemon inside a 4 GiB process scope (`dmesg`, CONSTRAINT_MEMCG). The Run plan must detect and name this.

### 9.3 Not measured (needs a Mac)

iOS: `xcodebuild` time for the shared framework and the app, `simctl install` and launch, frame rate and latency of
`idb video-stream`, ScreenCaptureKit capture of a Device Hub window, `simctl io screenshot` cost, idb input latency on
Xcode 27, and the whole loop on Apple Silicon. `runtime/mac-validate.sh` collects these (`--with-idb`, `--kotlinconf
<clone>`) into `~/kmp-mac-validate/summary.json`; it collects no personal data. Until it runs, every iOS number in v1
and v2 is an estimate.

## 10. Decision register (ADR verdicts)

v1 ADRs live in `kmp-ai-studio/docs/adr/`. Verdicts come from the four audits (`audit/*.md`), the live checks (`verify/`)
and the measurements (section 9). KEEP = stands; REVISE = direction stands, details change; REVERSE = replaced.

| ADR | v1 decision | v2 verdict | What changes | Evidence |
|---|---|---|---|---|
| 0001 | Native SwiftUI app (not Tauri, not Electron) | KEEP, conditional | Spike: streaming markdown with code blocks at agent output rates before M1 | `audit/chat.md`, `audit/design-genui-synthesis.md` |
| 0002 | Chat store and persistence | REVISE | Store per-conversation state (run results, review state, checkpoints), several chats, files panel separate from chat list | `audit/design-genui-synthesis.md` |
| 0003 | Agent loop, 25 read / 80 write rounds | REVISE | Dollar budget per run on by default is the primary guard; rounds secondary; hosted agents use their own flags (`--max-turns`, `--max-budget-usd`) | `audit/business-cost.md`; VS Code `chat.agent.maxRequests` default 25 |
| 0004 | GenUI protocol, closed catalog + HTML escape hatch | REVISE | First-party cards from typed tool results (RunResult, TestResult, ChangeSet, CostEnvelope, ApprovalRequest); MCP Apps pinned to spec 2026-01-26, `ui://` off by default; no GenUI menu | `audit/design-genui-synthesis.md` section 5 |
| 0005 | Android: `adb screencap` first, gRPC later | REVISE | gRPC stream and input from day one (45 fps measured); scrcpy for physical devices; `screencap` for evidence; `screenrecord` last (180 s cap); fix boot flags and AVD-name vs serial | section 9; `audit/ide-devices.md` |
| 0006 | iOS: capture the Simulator.app window, find the device by Accessibility | REVISE, re-choose after spike | Xcode 27 replaced Simulator.app with Device Hub; spike order idb `video-stream`, ScreenCaptureKit on Device Hub, polled `simctl io screenshot` | `audit/ide-devices.md`; KMT-2719 |
| 0007 | $19/$39/$79 per seat over BYOK, managed credit pool | REVERSE | Free tier with BYOK and ACP; Pro about $8-10; Team about $15-20 per seat; no provider pool; no Enterprise tier until a cost model exists | section 8; `verify/terms.md`, `verify/pricing-landscape.md` |
| 0008 | Telemetry and privacy | KEEP, re-check | Privacy-first default stays; check against the cost ledger (opt-in medians) and BYOK paths; body not fully re-audited | `audit/design-genui-synthesis.md` |
| 0009 | Cost and performance optimisation | REVISE | Unknown price fails closed; cache hit telemetry; compaction threshold; pre-run envelope | `audit/business-cost.md` |
| 0010 | Design system, layout, stone mascot | REVERSE in parts | Semantic tokens (about 40 roles), 10 themes as JSON, contrast gate per theme; mascot is Berilo/Beryl; no permanent code panel | `audit/design-genui-synthesis.md` section 6 |
| 0011 | UI i18n | KEEP | Strongest delivered area (17 tests); add `es`, mascot and theme names, persisted language | `audit/design-genui-synthesis.md` |
| 0012 | KMP IDE scope, no embedded editor | KEEP, amended | Read-only viewer: tree-sitter-kotlin highlighting, KDoc hover from the grounding index; "Open in Android Studio" and "Open in Xcode" | `audit/ide-devices.md` |
| 0013 (new) | Agent hosting | NEW | Built-in BYOK harness plus ACP host; the app never stores or routes subscription credentials; written confirmation from Anthropic before advertising hosted Claude Code | section 7.1; `verify/terms.md` |
| 0014 (new) | Run plan | NEW | One observable build, install, launch, capture, report unit per platform; compact structured result to the agent; named failures | section 7.2 |
| 0015 (new) | Grounding index | NEW | Versions, library sources and KDoc for resolved versions, expect/actual map, Swift-visible API; exposed as agent tools | section 7.4 |
| 0016 (new) | Review by source set | NEW | ChangeSet grouped by source set, expect/actual adjacent, Swift API delta, per-file Keep/Revert, checkpoint per turn | section 7.5 |
| 0017 (new) | Approvals fail closed | NEW | No handler, crash or timeout means deny; scoped, listed, revocable allowlist; timeout tied to the host's hook timeout | section 7.6; section 13 E6 |

Product decisions B1-B9 from `synth/decisions.md` stand except B5 (event stream: add events for pinned context, rules,
run results and the read-only viewer; BYOK HTTP is the primary adapter) and B6 (approvals, replaced by ADR 0017).

## 11. Plan and effort

### 11.1 Order of work: prove the thesis before building the shell

1. **Spikes, 2 weeks (S0).** (a) iOS frames on Xcode 27: run `runtime/mac-validate.sh`, then try the three paths of
   section 7.3; exit criterion: live frames at 10 fps or more with working input, or an accepted degraded mode.
   (b) Grounding: build the version index for kotlinconf-app and run 10 KMP tasks with and without it; exit criterion:
   a clear rise in compile-pass rate on both targets. (c) ACP host: run two installed agents (Claude Agent adapter and
   Codex or Copilot CLI) through one host with approvals.
2. **Benchmark, 1 week.** 10 scripted KMP tasks on a real app (add a shared field shown on both platforms, migrate a
   deprecated Compose API, bump a library with API changes, fix an expect/actual mismatch, rename a Swift-visible API,
   and five more). Arms: a terminal agent alone, the Android Studio or JetBrains agent, the agent-studio loop with the
   same model, the loop without grounding. Metrics: build passes on both targets, device-verified correctness (rated
   from screenshots), time to a verified change, dollars, human interventions.
3. **Gate.** Continue only if the loop beats the best incumbent arm on device-verified correctness or time by a clear
   margin (proposal: +20% pass rate or -30% time). Otherwise narrow to the MCP server option (section 8.3) or stop.
4. **Build M0-M10**, then the 14-day pilot of section 8.4.

### 11.2 Effort, human-only (person-days)

v1 said 40-47 junior-days (`kmp-ai-studio/docs/milestones.md:18`): the cost of finishing specs on top of package stubs.

| Block | Scope | Person-days |
|---|---|---|
| S0 | iOS frames 3, grounding 3, ACP host 2 | 8 |
| M0 | repo, CI, signing, notarization | 3 |
| M1 | shell: chats, files panel, settings, persistence, streaming markdown, rules | 22-28 |
| M2 | built-in harness, tools, approvals, checkpoints | 10-14 |
| M2b | ACP host | 6-9 |
| M3 | grounding index | 10-14 |
| M4 | Android Run plan, live frames, input | 10-14 |
| M5 | iOS Run plan, frames, input | 15-22 |
| M6 | review by source set, read-only viewer | 8-12 |
| M7 | cost ledger, budgets, cards | 6-8 |
| M8 | themes and mascot | 8-12 |
| M9 | i18n pt-BR, en, es | 4-5 |
| M10 | auto-update, crash reports, accessibility, QA | 10-14 |
| M11 | benchmark and pilot operations | 5 |
| Total | | 125-168 |

Billing adds 15-25 if the pilot validates a paid tier. With two developers: about 3.5-4.5 months to a closed beta
[INFERENCE: includes coordination; the iOS spike can move M5 by weeks].

### 11.3 Effort, agent-built (four layers)

The project would likely be built with coding agents. Their work and the builder's time are different quantities, so they
are kept apart (computed in `estimate.json`; 32 modules of at most 10 base rounds; risk and familiarity
multipliers; 20% integration).

| Layer | Low | Expected (PERT) | Committed (P80) | High |
|---|---|---|---|---|
| L1 agent rounds | 230 | 296 | 317 | 375 |
| L2 unattended agent time (2.5 min/round) | 9.6 h | 12.3 h | 13.2 h | 15.6 h |
| L3 builder attention (steer, review, rework, gates, device checks, 10 pilot calls) | 41 h | 46 h | 47 h | 51 h |
| L4 calendar at 2 usable hours per weekday evening | 31 business days | 33 | 34 | 38 |

Largest areas by attention: devices (7.8-10.6 h), foundation (6.0-7.4 h), agent (5.2-6.6 h). Waits: Apple Developer
enrollment (started on day 1, off the critical path); pilot recruitment (about 10 business days [ASSUMPTION], parallel to
M4-M6); Anthropic written confirmation (blocks only the hosted Claude Code claim, not the build).

Read with care: the round and attention constants of this model come from smaller web projects and are uncalibrated for
platform work such as frame capture and the Gradle tooling API. Log actuals for the first five modules (the spikes and
M0) and re-estimate before committing to a date. The two tables answer different questions: 11.2 is what a team without
agents would spend; 11.3 is the attention a builder who directs agents would spend.

## 12. Risks

| Risk | Likelihood | Impact | Mitigation | Early signal |
|---|---|---|---|---|
| JetBrains closes the gap (agent-driven iOS verification in Air/Junie with the KMP plugin) | High | High | Speed to beta; agent neutrality; depth on KMP review and grounding; consider the MCP server route (8.3) | KMP plugin and Air release notes |
| iOS frame capture breaks on Xcode updates (Device Hub, idb compatibility) | High | High | Three paths with automatic fallback (7.3); degraded screenshot mode always works | Spike S0(a); each Xcode beta |
| Provider terms change (Anthropic changed twice in 2026; OpenAI client IDs gated) | Medium | High | BYOK default; never handle subscription credentials; written confirmations | Terms pages diff monthly (`verify/terms.md` URLs) |
| Market too small to fund development (KMP developer count unpublished) | Medium | High | Free tier and pilot before billing; Team tier; MCP distribution; stop rule (8.4) | Pilot activation and willingness to pay |
| Machine load: Gradle about 6 GB plus AVD 3-4 GB plus iOS simulator and Xcode build | Medium | Medium | Memory budget view; one platform at a time; named OOM failures | `mac-validate.sh` on a 16 GB Mac |
| Screenshot-verified is not correct (UI renders, logic wrong) | Medium | High | Tests in the Run plan; review by source set; human rating in the benchmark | Benchmark false positives |
| Agent runs shell commands; v1 approvals fail open | Medium | High | ADR 0017 fail closed, release-blocking test, scoped allowlists, cwd jail | Mutation test E6 |
| Scope creep into an IDE | Medium | Medium | ADR 0012: read-only viewer and Open in Android Studio/Xcode | Feature requests for editing |
| Name or mascot conflicts with a trademark | Low | Medium | Trademark search before launch (open validation) | Search result |
| Competitor screenshots in this report | Low | Low | Reduced size, attribution and source link per image, commentary use | Takedown request |

## 13. Errata: what v1 got wrong, thin or stale

Every row was found by the v2 audits (`audit/*.md` in the v2 workspace, 2026-12-02) and, where marked, re-checked live or
measured. Severity: H changes a decision, M changes a spec, L is wording. v1 text is not edited; v2 supersedes it.

| # | v1 claim or gap (location) | What is true (evidence) | Sev | v2 action |
|---|---|---|---|---|
| E1 | Revenue model: $19/$39/$79 per seat on top of BYOK, managed credit pool as margin source (`kmp-ai-studio/docs/business-plans.md`, ADR 0007) | Incumbents give a KMP developer agents for $0 to ~$10/month: Android Studio agent free with BYOK; JetBrains AI Pro ~$100/year with Claude Agent, Codex, Junie and ACP agents; Copilot Pro $10. Anthropic forbids paying for, reselling or intermediating Claude usage for end users in Claude Code/Agent SDK products (code.claude.com/docs/en/legal-and-compliance). | H | Reverse the revenue model (section 8). Keep BYOK and the engine. |
| E2 | Competitor set: Paperclip, OpenBot, Claude Desktop, Codex, Coucou + Continue/Open WebUI/LibreChat (`synth/sections/03-tools.md`, `03b`) | The tools a KMP developer actually uses were missing: Android Studio agent (Gemini), JetBrains AI/Junie/Air, Copilot, Xcode 27 agents, Cursor, Claude Code desktop, Codex app, Conductor. | H | Market map rebuilt (section 3) with screenshots (section 4). |
| E3 | Codex desktop app described in one line (`03-tools.md:233`) | Codex app shipped on macOS 2026-02-02; now inside ChatGPT desktop with worktree threads, inline diff comments, stage/revert, commit/PR, scheduled automations and a review queue (developers.openai.com/codex, learn.chatgpt.com/docs/app). It is the reference UX for "agent + review". | H | Teardown in section 4. |
| E4 | iOS live view captures the `Simulator.app` window and finds the device rect with Accessibility (`track-devices/REPORT.md:120,272`, ADR 0006, M5 step 9) | Xcode 27 replaced Simulator.app with Device Hub (secondary sources: bitrise.io 2026-06-18, mjtsai.com 2026-06-25; JetBrains KMP plugin ships "Spawn DeviceHub for Xcode 27", KMT-2719). | H | Re-spec iOS frame source: idb video-stream first, SCStream fallback, polled screenshot last (section 7.3). Spike before M5. |
| E5 | "Run on device" has no build step; controllers only install and launch (`DeviceController.swift`, M4/M5) | Owner requirement is build, install, launch. Android build measured on kotlinconf-app (section 9). | H | `RunPlan` API with visible phases (section 7.4). |
| E6 | Approval path: no handler means allow (`AgentLoop.swift`) | Mutation test: removing the deny default survives the suite (`audit/design-genui-synthesis.md` section 3). Fail-open is untested. | H | Add a test: no handler = deny. Release blocker. |
| E7 | Estimate 40-47 junior-days to MVP (`kmp-ai-studio/docs/milestones.md:18`) | Package-ready number, not a product estimate. Realistic: about 110-165 person-days to closed beta for one competent macOS developer. | H | Section 11. |
| E8 | Workload for unit economics: 2.0M input + 0.4M output tokens per seat-month (`04-business.md:66`) | Arithmetic correct (recomputed: $0.289 / $5.64 / $11.28 / $22.28), assumption small for agentic use; Fable exceeds the $12 credit. | H | Sensitivity table x1/x5/x10 (section 8.4). |
| E9 | Executive summary lists engineering decisions (`01-executive-summary.md`) | Never says who switches, from what, and why. | M | Rewritten (section 1). |
| E10 | Claude Desktop "ships iOS and Android drivers" (C4; `track-chat-b` 1.1) | Public docs cover the iOS Simulator pane only; Android is an open request (anthropics/claude-code#102400); third-party plugins give Android panels. Strings in a Linux repack are not a shipped feature. | M | Treated as iOS-only incumbent. |
| E11 | Coucou = macOS notch companion (`03-tools.md` 3.5) | 0.9.1 (2026-12-01): Windows/Linux/Android ports, iPhone Lock Screen approvals, Coucou Cloud $9/month on the user's Anthropic key, paid plans "coming". Closest analog to our business model. | M | Section 3, section 8. |
| E12 | Android week-1 preview = `adb screencap` polling; gRPC "later" (ADR 0005) | Measured: adb PNG 756 ms p50 (1.3 fps); emulator gRPC `streamScreenshot` ~45 fps, touch-to-frame 31 ms p50 (section 9). | M | gRPC from day one for AVDs. |
| E13 | Device latency table (35-70 ms, 1-3 fps, 2 GB floor) (`track-devices/REPORT.md:147,165,297`) | Advertised or guessed. Measured AVD RSS 3.1-3.8 GB. | M | Replaced by measurements. |
| E14 | `screenrecord` fallback (ADR 0005) | Default and maximum 180 s per run (`adb shell screenrecord --help` on the AVD). | M | Restart before 180 s or avoid. |
| E15 | `AndroidController.boot` flags; `boot(id)` takes an AVD name, `shutdown(id)` needs a serial (`AndroidController.swift:26-28,73-77`) | Flags the v1 report recommends are missing; no AVD-to-serial handle. Input uses one `adb shell input` process per event. | M | Fix in M4; input via gRPC `sendTouch`. |
| E16 | Design system: one stone + jewel palette in two modes (`09-design.md`, ADR 0010) | Owner requires 9+ themes (Dracula, Nord, One Dark, GitHub Dark/Light, Solarized Dark, Tokyo Night) re-skinning chat, code and device chrome. No semantic token layer, no per-theme contrast gate. | M | Semantic tokens + per-theme gate (section 7.7). |
| E17 | MCP Apps cited from `specification/draft/apps.mdx` (`07-genui.md:14,175`) | Dated spec `specification/2026-01-26/apps.mdx` exists; v1's WKWebView `genui` handler is not wire-compatible. A2UI and AG-UI never mentioned. | M | First-party cards from typed tool results; `ui://` off by default (section 7.6). |
| E18 | Agent bounds: 25 read / 80 write rounds as the primary guard (ADR 0003) | 25 is the VS Code Copilot default (`chat.agent.maxRequests`); Claude Code has `--max-budget-usd`. Money is the guard users understand. | M | Budget primary, rounds secondary (section 7.7). |
| E19 | Missing 2026 facts (track-ide) | KMP plugin discontinued Swift IDE support (AS Rabbit 2, 2026.2.2) and added "Open in Xcode"; Fleet became Air; Google ships an agent-facing `android` CLI (0.7.x); kotlin-lsp says KMP support "under development". | M | Section 3, 7.5. |
| E20 | `price_known = 0` yields cost 0 silently (M7) | Budget enforcement would pass unknown-priced models. | M | Fail closed. |
| E21 | GenUI `href` forbidden-key check | Mutation survives the suite. | M | Add test. |
| E22 | "Stop response in 16 languages" (Coucou evidence) | The file has 11 languages, 21 strings (`ClaudeDesktopChat.swift:7-20`). | L | Wording. |
| E23 | B6 approval timeout 115 s | Coucou uses 115 s for Claude and 110 s for Copilot/Muse, tied to a 120 s hook timeout. | L | Timeout = provider hook timeout minus margin; none for in-process BYOK. |
| E24 | Device fixtures (`packages/devices/Fixtures`) | Synthetic text; "9 tests pass" proves parsing of invented output. | L | Replace with captured output (Android done in v2 runtime; iOS via `mac-validate.sh`). |
| E25 | Track self-reports (chat-a "25 calls" vs "11 rounds"; business REPORT with 0 inline URLs) | Internal contradictions and untraceable claims. | L | v2 cites inline. |
| E26 | Haiku 5.5 priced flat at $0.10 in / $0.50 out per MTok (`kmp-ai-studio/packages/agent/Sources/AgentKit/Resources/price-table.json:12-14`) | That rate holds only for prompts up to 100K tokens; above that Haiku 5.5 costs $0.50 / $2.50 (`verify/claims.md:23`, `verify/pricing-landscape.md:16`). The table has no prompt-size tier. | M | Price each request by its prompt-size tier, so the run meter and `maxBudgetUsd` match the bill. |

## Appendix A. Open validation items

Every item below is unverified today and changes a decision or a number in this report. v1's own list (`synth/FINAL-REPORT.md`,
Appendix A) still applies; its iOS and macOS items (V1-V6, V8-V11) are folded into M1-M4 here.

| ID | Item | How to check | Blocks |
|---|---|---|---|
| M1 | iOS live frames on Xcode 27: frame rate and input latency of `idb video-stream`, ScreenCaptureKit on a Device Hub window, cost of `simctl io screenshot` | `runtime/mac-validate.sh --with-idb` on a Mac with Xcode 27 | ADR 0006, spike S0(a) |
| M2 | iOS Run plan timings on kotlinconf-app: shared framework build, app build, `simctl install`, launch | `runtime/mac-validate.sh --kotlinconf <clone>` | ADR 0014, section 9.3 |
| M3 | Android numbers with GPU rendering on Apple Silicon (gRPC stream fps, touch to frame, emulator RSS) | Re-run `runtime/measure_android.py` and `measure_android_2.py` on the Mac | Section 9.1 |
| M4 | Memory with both platforms running (Gradle, emulator, simulator, Xcode build) on a 16 GB Mac | Activity Monitor or `vm_stat` during one full Run on both platforms | Risk "machine load", memory budget view |
| L1 | Running the user's installed Claude Code from a third-party app | Written confirmation from Anthropic (`verify/terms.md` T3, T11) | Claim "hosts your Claude Code" |
| L2 | Sign in with ChatGPT for a local, then a paid app | Apply for the client ID; partner form for paid use (`verify/terms.md` T4-T6) | Codex sign-in path |
| L3 | GitHub Copilot CLI through an ACP host in a third-party app | Ask GitHub; read the Generative AI Services Terms (`verify/terms.md` T9) | Copilot in the agent picker |
| L4 | kotlin-lsp licence terms for redistribution or bundling | Read the licence and EULA of the release asset | Optional LSP hover mode (ADR 0012) |
| L5 | Product name and mascot (Berilo, Beryl) trademark conflicts | USPTO, EUIPO and INPI searches | Launch |
| K1 | Cursor prices (the pricing page served Grok Build content) | Open `cursor.com/pricing` in a real browser | Section 3 and 8 comparisons |
| K2 | Devin Desktop official prices (third-party summary used) | Official pricing page | Section 3 |
| K3 | Number of KMP developers (not published) | JetBrains Developer Ecosystem 2025 raw tables | Market size in section 8 |
| K4 | Gemini in Android Studio tiers and limits | `developer.android.com/studio/gemini` pricing and quota pages | Section 3 |
| K5 | Apple primary source for Simulator.app retirement in Xcode 27 | Xcode 27 release notes | ADR 0006 premise |
| P1 | The thesis: does the loop beat incumbents on device-verified correctness or time | Benchmark of 10 KMP tasks (section 11.1, steps 2 and 3) | Build gate |
| P2 | Grounding uplift on compile-pass rate | Spike S0(b) | ADR 0015 |
| P3 | Do developers want pinned context over whole-project reading | Ask the pilot users; compare task success | ADR 0002, pain 6 |
| P4 | Willingness to pay for Pro and Team | 14-day pilot with 5 to 10 KMP teams (section 8.4) | Billing, ADR 0007 |
| E1 | Approvals fail open when no handler is set (mutation survived) | Add a release-blocking test; re-run `runtime/mutate.sh` | ADR 0017 |
| E2 | GenUI href forbidden-key check removable without a failing test (mutation survived) | Add the missing test; re-run `runtime/mutate.sh` | ADR 0004 |
| E3 | Streaming markdown with code blocks at agent output rates in SwiftUI | One-day spike on a Mac | ADR 0001 |

## Appendix B. Screenshot register (51 images)

(c) respective owners; reproduced at reduced size for review and commentary, with source links.

The file column names the original download; the repo keeps only reduced copies, `shots/web/<basename>.jpg`.

| file | product | page_url | accessed | content |
|---|---|---|---|---|
| `shots/raw/gemini-android-studio-1.png` | Gemini in Android Studio | https://developer.android.com/studio/gemini/agent-mode | 2026-12-02 | Agent proposed KDoc change on MainActivityViewModel.kt with Accept/Reject/Auto-Approve and Stop. |
| `shots/raw/gemini-android-studio-2.png` | Gemini in Android Studio | https://developer.android.com/studio/gemini/agent-mode | 2026-12-02 | Agent Sessions panel with Recent Chats list and activity log. |
| `shots/raw/gemini-android-studio-3.png` | Gemini in Android Studio | https://developer.android.com/studio/gemini/agent-mode | 2026-12-02 | Agent fixing build errors; Gradle output log shows build finished. |
| `shots/raw/gemini-android-studio-5.png` | Gemini in Android Studio | https://developer.android.com/studio/gemini/use-a-local-model | 2026-12-02 | Model picker: Google AI Studio, Ollama, LM Studio models. |
| `shots/raw/gemini-android-studio-6.webp` | Gemini in Android Studio | https://developer.android.com/blog/posts/ai-agents-android-studio-integration | 2026-12-02 | IDE with Changes list (Keep All/Revert All), model selector and token counter. |
| `shots/raw/gemini-android-studio-7.png` | Gemini in Android Studio | https://developer.android.com/studio/preview/features | 2026-12-02 | Settings > Tools > AI > Model Providers, Model Assignment (Fast vs Thinking). |
| `shots/raw/jetbrains-ai-junie-1.png` | JetBrains AI Assistant / Junie | https://www.jetbrains.com/help/ai-assistant/junie-agent.html | 2026-12-02 | Chat with a refactoring plan beside a side-by-side diff of OwnerController.java (spring-petclinic, 12 differences). |
| `shots/raw/jetbrains-ai-junie-2.png` | JetBrains AI Assistant / Junie | https://www.jetbrains.com/help/ai-assistant/junie-agent.html | 2026-12-02 | Agent picker: Chat, Junie, Claude Agent, Codex, GitHub Copilot, 'Install From ACP Registry...'. |
| `shots/raw/jetbrains-ai-junie-3.png` | JetBrains AI Assistant / Junie | https://www.jetbrains.com/help/ai-assistant/junie-agent.html | 2026-12-02 | AI Assistant chat answering 'What is this project about?' for Spring PetClinic, the user attached 1 file; the assistant added 5 files as context (listed). |
| `shots/raw/jetbrains-ai-junie-4.png` | JetBrains AI Assistant / Junie | https://www.jetbrains.com/help/ai-assistant/junie-agent.html | 2026-12-02 | Junie input with Mode menu (Default/Plan/Goal), model Gemini 3.7 Flash, effort. |
| `shots/raw/jetbrains-ai-junie-6.png` | JetBrains AI Assistant / Junie | https://junie.jetbrains.com/docs/junie-cli.html | 2026-12-02 | Junie CLI terminal Code Review with Accept all/selected. |
| `shots/raw/jetbrains-ai-junie-7.png` | JetBrains AI Assistant / Junie (Air) | https://www.jetbrains.com/air/ides/ | 2026-12-02 | JetBrains Air-style Agent sessions list + agent chat with changed-files card (possibly staged data; not a KMP project). |
| `shots/raw/xcode-intelligence-2.jpg` | Apple Xcode intelligence | https://www.apple.com/newsroom/2026/02/xcode-26-point-3-unlocks-the-power-of-agentic-coding/ | 2026-12-02 | Xcode 26.3: Codex chat ('Message Codex') adding a weather feature to Landmarks, code editor, SwiftUI canvas on iPhone 17 Pro, Build Succeeded. |
| `shots/raw/xcode-intelligence-3.jpg` | Apple Xcode intelligence | https://www.apple.com/newsroom/2026/02/xcode-26-point-3-unlocks-the-power-of-agentic-coding/ | 2026-12-02 | Xcode Codex chat adding a feature, preview shown, Build Succeeded. |
| `shots/raw/xcode-intelligence-4.png` | Apple Xcode intelligence | https://developer.apple.com/documentation/xcode/writing-code-with-intelligence-in-xcode | 2026-12-02 | Xcode 27 conversation window: conversation sidebar, transcript, artifacts pane with diff, model picker. |
| `shots/raw/xcode-intelligence-5.png` | Apple Xcode intelligence | https://developer.apple.com/documentation/xcode/setting-up-coding-intelligence | 2026-12-02 | Settings > Intelligence: Claude Agent, Codex, Antigravity, MCP external-agent toggle, chat providers. |
| `shots/raw/xcode-intelligence-6.png` | Apple Xcode intelligence | https://developer.apple.com/documentation/xcode/setting-up-coding-intelligence | 2026-12-02 | Add an ACP Agent dialog (name, executable, interpreter). |
| `shots/raw/github-copilot-1.png` | GitHub Copilot for Xcode | https://github.com/github/CopilotForXcode | 2026-12-02 | Frame of Copilot Agent mode chat in Xcode. |
| `shots/raw/alex-sidebar-1.png` | Alex Sidebar | https://www.alexcodes.app/ | 2026-12-02 | Alex settings: OpenRouter key, custom OpenAI-compatible models (Ollama), base models. |
| `shots/raw/alex-sidebar-2.png` | Alex Sidebar | https://www.alexcodes.app/ | 2026-12-02 | Alex chat: web search + SPM package add tool calls, Restore Checkpoint. |
| `shots/raw/kmp-tooling-1.png` | JetBrains Kotlin Toolchain (Amper) in IDE | https://blog.jetbrains.com/kotlin/ | 2026-12-02 | JetBrains IDE editing Amper module.yaml with template error popup; New Session button visible. |
| `shots/raw/claude-desktop-1.webp` | Claude Code | https://claude.com/product/claude-code | 2026-12-02 | Claude Code session view with prompt, Read/Write tool timeline, green code diff preview, "Ask before editing" mode chip and stop button (marketing crop of the web/desktop client). |
| `shots/raw/claude-desktop-2.webp` | Claude Code | https://claude.com/product/claude-code | 2026-12-02 | Claude Code new-session screen: prompt box, GitHub repo selector and open branch-search dropdown over a sessions list (cropped marketing image). |
| `shots/raw/codex-1.webp` | Codex app | https://developers.openai.com/codex/changelog | 2026-12-02 | Codex desktop app start screen: left sidebar (pinned, projects, chats), Commit/diff-stats toolbar, composer with permissions, model, reasoning and branch selectors. |
| `shots/raw/codex-2.webp` | Codex app | https://developers.openai.com/codex/changelog | 2026-12-02 | Codex app with thread pane (diff summary, composer, model picker) beside an in-app browser previewing the built page. |
| `shots/raw/codex-3.webp` | Codex IDE extension | https://developers.openai.com/codex/ide | 2026-12-02 | Codex in a VS Code-like IDE: activity bar, Codex Diff editor, right chat/task panel with Edited-files summary, Undo/Review and follow-up box. |
| `shots/raw/cursor-1.png` | Cursor | https://cursor.com/changelog/3-1 | 2026-12-02 | Cursor editor with project search/replace panel on the left and Markdown editor on the right. |
| `shots/raw/cursor-2.png` | Cursor | https://cursor.com/docs/agent/agents-window | 2026-12-02 | Cursor on macOS: agent chat panel (Agent/Composer 2 input) left, editor right, ">agents" command palette overlay listing agent commands. |
| `shots/raw/cursor-3.png` | Cursor | https://cursor.com/docs/agent/agents-window | 2026-12-02 | Cursor Agents window: agent conversation/summary with follow-up input beside the source editor. |
| `shots/raw/cursor-4.png` | Cursor | https://cursor.com/docs/agent/agents-window | 2026-12-02 | Cursor Agents window with agent thread, PR/diff view and command palette offering Open Editor Window / New agent. |
| `shots/raw/conductor-1.webp` | Conductor | https://www.conductor.build/ | 2026-12-02 | Conductor Mac app: workspace sidebar, agent chat with tabs, PR panel with Changes list and Run/Terminal area. |
| `shots/raw/conductor-2.webp` | Conductor | https://www.conductor.build/ | 2026-12-02 | Conductor light theme: pinned and per-workspace list, chat thread with tool-call collapses and changed-file chips, right PR panel (Ready to merge, Merge button, Changes 74, Checks, Review) and Run pane. |
| `shots/raw/coucou-1.png` | Coucou | https://github.com/Louis-CFM/coucou/blob/main/docs/media/hub-dictation.png (local clone: docs/media/hub-dictation.png) | 2026-12-02 | Coucou macOS window: Flow/Notch sidebar, hero banner, dictation history, stats and Notetaker cards. |
| `shots/raw/coucou-2.png` | Coucou | local clone docs/media/chat.png | 2026-12-02 | Coucou notch overlay chat: Claude conversation card with mascot and Continue input. |
| `shots/raw/coucou-3.png` | Coucou | local clone docs/media/claude-code.png | 2026-12-02 | Coucou notch overlay tracking a Claude Code session: agent status checklist (Read/Edit/Bash/Done) beside live diff of src/invoice.ts. |
| `shots/raw/coucou-4.png` | Coucou | local clone design/captures/04_approval.png | 2026-12-02 | Coucou notch approval card: Claude Code wants to run a command, Refuser / Toujours autoriser / Autoriser with key hints and other session avatars. |
| `shots/raw/zed-1.webp` | Zed | https://zed.dev/blog/acp-registry | 2026-12-02 | Zed ACP Registry tab with agent cards and command palette query "acp". |
| `shots/raw/zed-2.webp` | Zed | https://zed.dev/agentic | 2026-12-02 | Zed AI settings: Ollama provider configuration with API URL field. |
| `shots/raw/zed-3.webp` | Zed | https://zed.dev/agentic | 2026-12-02 | Zed agent panel model-selector dropdown (search, Zed provider group, Configure) over blurred diff editor and recent threads. |
| `shots/raw/kiro-1.png` | Kiro | https://kiro.dev/autonomous-agent/ | 2026-12-02 | Kiro session UI: sessions sidebar, conversation with PR table and tool rows, credits/elapsed footer, prompt box with repo chips and Auto selector. |
| `shots/raw/windsurf-1.png` | Windsurf / Devin Desktop | https://windsurf.com (redirects to devin.ai) | 2026-12-02 | Devin Desktop (Cognition, successor branding of Windsurf) window: Agent/Editor toggle, Spaces and sessions sidebar, Sessions Board with Running column (promo banner crop). |
| `shots/raw/warp-1.png` | Warp | https://github.com/warpdotdev/warp | 2026-12-02 | Warp split panes: agent debugging output left, plan and green code diff with Cancel/Refine/Edit/Apply Changes right (README banner). |
| `shots/raw/continue-1.png` | Continue | https://github.com/continuedev/continue | 2026-12-02 | Continue panel in VS Code-style editor showing tool-permission prompt (Cancel / Continue). |
| `shots/raw/continue-2.png` | Continue | https://github.com/continuedev/continue | 2026-12-02 | Continue chat panel with agent response, mode/model dropdowns and @ context button. |
| `shots/raw/cline-1.png` | Cline | https://github.com/cline/cline | 2026-12-02 | Cline desktop app: sessions sidebar, chat with collapsed tool calls and command output, composer with billing/model/effort and branch indicator. |
| `shots/raw/cline-2.png` | Cline | https://github.com/cline/cline | 2026-12-02 | Cline desktop Marketplace: Skills/MCP/Plugins tabs, category chips and verified list. |
| `shots/raw/paperclip-1.png` | Paperclip | https://github.com/paperclipai/paperclip | 2026-12-02 | Paperclip issue detail with worktree banner, company rail, nav, planning-mode reply composer and Properties panel. |
| `shots/raw/paperclip-2.png` | Paperclip | https://github.com/paperclipai/paperclip | 2026-12-02 | Paperclip MCP gateway detail: summary cards for On/Apps/Tokens/Health and Who-can-use-it permissions card. |
| `shots/raw/openbot-1.webp` | OpenBot | https://openbot.run | 2026-12-02 | OpenBot multi-agent chat: workspace rail, conversation list (Launch room, Chief, Research, Builder) and delegated thread with file attachment. |
| `shots/raw/librechat-1.png` | LibreChat | https://www.librechat.ai/ | 2026-12-02 | LibreChat v0.8.8 dark: icon rail, Projects/Pinned/Chats sidebar, endpoint selector, composer. |
| `shots/raw/owui-1.png` | Open WebUI | https://docs.openwebui.com/ | 2026-12-02 | Open WebUI with sidebar (models, notes, channels, folders, chats) and a tabbed in-app web preview of a Revenue Dashboard. |

## Appendix C. Evidence files

All paths are relative to `v2/`. Nothing here was edited after the report was assembled.

| Folder | Files | What they hold |
|---|---|---|
| `audit/` | `chat.md`, `business-cost.md`, `ide-devices.md`, `design-genui-synthesis.md` | The four critical audits of v1, with ADR verdicts, recomputed arithmetic, test and mutation runs |
| `verify/` | `claims.md`, `pricing-landscape.md`, `terms.md` | Live re-checks of v1 claims, every price used in section 8, and the provider terms behind ADR 0013 |
| `market/` | one file per product, `kmp-market.md`, `pains.md`, `index-b1.md`, `index-b2.md` | Product profiles, KMP adoption figures, the developer pains sample with quotes |
| `teardown/` | `notes-b1.md`, `notes-b2.md` | Per-image vision notes: what is visible, what to copy, what to avoid |
| `shots/` | `web/` (51 reduced screenshots), `annotated/` (10 figures), `raw/index-b1.json`, `raw/index-b2.json` (page and image URLs), `runtime/` | Screenshots (c) their owners, reproduced at reduced size for commentary |
| `runtime/` | `measure_android.py`, `measure_android_2.py`, `run_loop.sh`, `mac-validate.sh`, `mutate.sh`, `android-measurements.md`, `*.json`, `run-loop.txt` | Scripts and raw results of section 9; the Mac script for Appendix A M1-M4 |
| `sections/` | `01-summary.md` to `13-errata.md`, appendices | The sources of this report; `assemble.py` joins them |
| `estimate.json` | | Inputs and outputs of the four-layer estimate in section 11.3 |
