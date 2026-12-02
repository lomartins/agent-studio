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

## 2. Methodology and commits

### 2.1 Orchestration

One orchestrator, 7 parallel track workers, 1 synthesis (W8). Runner: `run.sh` (waves `--onda1/2/3`, `--sintese`; retryable with `MAX_ATTEMPTS`, `RETRY_BASE`; `FORCE=1` reruns a wave). Each worker wrote only in `track-<name>/` (`REPORT.md`, `sources.md`, `findings.json`, `progress.md`) and owned exactly one blackboard file `shared/from-track-<name>.md`. The orchestrator added `shared/from-orchestrator.md` (depth bar: `path:line` or URL + access date per claim, verbatim excerpt or measured number per major section, [INFERENCE] with a validation command, gap-carry rule for synthesis).

| Worker | Track | Model (provider) | Reasoning | Round limit | Wall-clock budget |
|---|---|---|---|---|---|
| W1 | chat-a (Paperclip, OpenBot) | claude-sonnet-5-5 | high | 500 turns | 14,400 s |
| W2 | chat-b (Claude Desktop, Codex, Coucou) | claude-sonnet-5-5 | high | 500 | 14,400 s |
| W3 | business | claude-haiku-5-5 | medium | 500 | 14,400 s |
| W4 | ide | claude-sonnet-5-5 | high | 500 | 14,400 s |
| W5 | devices | deepseek-v4-pro (opencode-go) | medium | 500 | 14,400 s |
| W6 | cost | deepseek-v4-pro (opencode-go) | medium | 500 | 14,400 s |
| W7 | design | claude-sonnet-5-5 | high | 500 | 14,400 s |
| W8 | synthesis | claude-opus-5-5 | xhigh | 500 | 21,600 s |

Source: `run.sh:20-23` (`MAX_TURNS_W="500"`, `BUDGET_W="14400"`, `MAX_TURNS_S="500"`, `BUDGET_S="21600"`) and `run.sh:75` (`--max-turns "$mt" --run-budget "$budget"`); models from `README.md`.

Cost and token logging. Measured from the Hermes session store (`~/.hermes/state.db`, tables `sessions` and `session_model_usage`), keyed by the `session_id` each worker printed at exit in `logs/.att-<track>.log`; child sessions (subagents, via `parent_session_id`) are summed into their track. Query run 2026-12-02 during the W8 resume.

| Track | Model(s) | Sessions | API calls | Tool calls | Uncached in | Cache read | Cache write | Output | Est. USD |
|---|---|---|---|---|---|---|---|---|---|
| track-business | claude-haiku-5-5 | 1 | 10 | 10 | 22 | 620,750 | 85,215 | 14,743 | 0.02 |
| track-chat-a | claude-sonnet-5-5 | 1 | 16 | 20 | 34 | 1,229,692 | 72,734 | 18,607 | 0.49 |
| track-chat-b | claude-sonnet-5-5 | 1 | 13 | 16 | 28 | 815,475 | 49,050 | 11,546 | 0.32 |
| track-cost | deepseek-v4-pro | 1 | 5 | 16 | 59,287 | 184,576 | 0 | 4,431 | 0.00 + n/a |
| track-design | claude-sonnet-5-5 | 2 | 91 | 94 | 356 | 9,997,849 | 382,536 | 180,789 | 3.76 |
| track-devices | deepseek-v4-pro | 1 | 28 | 42 | 132,108 | 2,113,024 | 0 | 31,110 | 0.00 + n/a |
| track-ide | claude-sonnet-5-5 | 3 | 109 | 105 | 1,562 | 11,150,608 | 468,123 | 80,375 | 3.09 |
| synthesis (W8) | claude-opus-5-5, claude-sonnet-5-5 | 3 | 187 | 108 | 663 | 22,870,369 | 1,410,288 | 385,491 | 14.79 |
| other: earlier attempts and setup | claude-haiku-5-5, claude-sonnet-5-5, deepseek-v4-pro | 16 | 206 | 290 | 295,045 | 17,314,459 | 1,026,920 | 186,992 | 4.24 + n/a |
| total | | | 665 | 701 | 489,105 | 66,296,802 | 3,494,866 | 914,084 | 26.72 + n/a |

Notes:
- Est. USD is the runtime's `estimated_cost_usd` (`cost_status=estimated`, list-price based). Anthropic usage on this machine is billed through a Max subscription, so this is an API-equivalent figure, not an invoice.
- deepseek-v4-pro runs through the opencode-go subscription (`cost_status=unknown`); tokens are exact, USD is n/a.
- "other" = sessions with `cwd` under `agent-studio` not tied to a final worker attempt: earlier attempts killed by quota, setup and orchestration sessions. Not attributable per track without transcripts. The W8 resume session itself is excluded.
- Per-track tool-call counts self-reported in each `track-*/progress.md` differ slightly from these counts; this table [SUPERSEDES] them.
- Reproduce: `sqlite3 ~/.hermes/state.db "select model,api_call_count,input_tokens,cache_read_tokens,cache_write_tokens,output_tokens,estimated_cost_usd from sessions where id='<session_id>' or parent_session_id='<session_id>'"`.

### 2.2 Synthesis method

1. Read every `shared/from-*.md`, `synth/progress.md` (resume state) and the 7 `REPORT.md` files (208,129 bytes total, `wc -c`).
2. Built the binding conflict register `synth/decisions.md` (C1-C9 and product decisions B1-B12). Rule: cited source code wins over docs, docs over secondary pages; the loser is quoted and marked [SUPERSEDED]; unresolvable items become validation items, never prose.
3. Delegated sections 03-08 plus packages AgentKit, GenUIKit, DeviceKit to two Sonnet sub-workers with the same evidence bar; wrote 01, 02, 09-13, L10nKit and the repo backbone directly.
4. Re-ran every executable artifact: `scripts/test-all.sh` (Docker `swift:latest`, Swift 6.4.3, image `sha256:10df901a...`), mockup build, i18n parity, contrast, and a headless Chrome check of the mockup (1440x900, 0 console errors, locale switching verified).

### 2.3 Pinned sources

| Product | Repo / artifact | Pin | Date | License | Main language | Maintenance |
|---|---|---|---|---|---|---|
| OpenBot | github.com/nightly-labs/openbot | `d423a107` (v0.81.3) chat-a; `0d2cf1e` (v0.81.1) cost, design tokens | 2026-12-02 / 2026-11-28 | PolyForm Noncommercial 1.0.0: ideas only | TypeScript (Electron, SolidJS, Bun, Effect) | releases almost daily |
| Paperclip | github.com/paperclipai/paperclip | `debfa75a` chat-a; `0abb7834` cost, design | 2026-12-02 / 2026-12-01 | MIT: reusable with attribution | TypeScript (pnpm, React, Drizzle, Postgres) | active |
| Codex | github.com/openai/codex `codex-rs/` | `76d282a`; local `codex-cli 0.128.0` | 2026-12-02 | Apache-2.0 | Rust | daily commits |
| Coucou | github.com/Louis-CFM/coucou | `f374e781` (fork = upstream 0.9.1 + patches) | 2026-12-02 | code MIT; name, mascot, sounds reserved (`LICENSE-ASSETS.md`) | Swift 6 + TypeScript | active |
| Claude Desktop | closed source; Linux repackage `claude-desktop-appimage 3.2.1+claude1.24012.9` | `@ant/desktop` 1.24012.9 (static read of `app.asar`) | 2026-12-02 | proprietary | Electron + Vite (JS) | n/a |
| Claude Code CLI | installed binary | 2.1.333 | 2026-12-02 | proprietary | n/a | n/a |
| VS Code | github.com/microsoft/vscode | `045ab5fb` | 2026-12-02 | MIT | TypeScript | very active |
| kotlin-lsp | github.com/Kotlin/kotlin-lsp | `012a02c9` | 2026-12-01 | repo Apache-2.0, server partly closed, EULA gate | Kotlin | Alpha |
| MCP Apps (ext-apps) | github.com/modelcontextprotocol/ext-apps (`specification/draft/apps.mdx`, SEP-1865) | `87bcdc8` | 2026-12-02 | not recorded [validate at pin] | TypeScript | active |
| scrcpy | github.com/Genymobile/scrcpy | `c939183a`; local `scrcpy 5.0.1` | 2026-12-02 | Apache-2.0 [not recorded by track-devices; validate: `head -3 scrcpy/LICENSE`] | C + Java | active |
| SimStream | track-devices source S-40 (ScreenCaptureKit reference) | `e42485c` | 2026-12-02 | not recorded [validate at pin] | Swift | see track-devices section 4.3 |
| Android tools (measured locally) | adb 1.0.41 (37.0.0-14910828), emulator 36.5.11.0, OpenJDK 17.0.21.1 | n/a | 2026-12-02 | n/a | n/a | n/a |
| iOS tools | `xcrun simctl`, idb | not run (no Mac on the research host) | n/a | Apple; idb license not recorded | n/a | carried as validation |

Version skew flagged by track-cost: OpenBot v0.81.1 vs v0.81.3. Cost-relevant files (`usage-collection.ts`) must be re-read at `d423a107` before copying any idea [validation: `git -C openbot diff 0d2cf1e d423a107 -- '*usage*'`].

### 2.4 Limits of this study

- No Mac: every iOS runtime claim (simctl, idb, ScreenCaptureKit, Xcode, SwiftUI app build) is from docs, static reads or other tracks and is tagged [UNVERIFIED] where it matters.
- Claude Desktop is closed source: claims come from a static read of the minified `app.asar` plus public docs; runtime not exercised.
- kotlin-lsp was not started (EULA acceptance is the user's decision); VSIX packaging was probed.
- Prices are list prices verified live on 2026-12-02 (track-business section 9a); provider pages change, the price table is versioned.

## 3. Deep dive per tool

Scope: Claude Desktop, OpenBot, Paperclip, Codex (CLI, IDE extension, app), Coucou, and VS Code as an AI-chat host. Competitors Continue, Open WebUI and LibreChat are in 3.7. All pins and dates are 2026-12-02. Confidence: Codex, Coucou, OpenBot, Paperclip = high (code read, grep-verified); Claude Desktop = high for argv/strings (static read of the minified 1.24012.9 bundle), low for internal architecture; nothing was run except the Codex `app-server` handshake and one `claude -p` probe (track-chat-b 8b). "Our product" below means the macOS-native SwiftUI + KMP-packages app of decisions.md.

### 3.0 Comparison table

| Dimension | Claude Desktop | OpenBot | Paperclip | Codex | Coucou | VS Code agent host |
|---|---|---|---|---|---|---|
| Repo @ commit | closed; app 1.24012.9 (Linux repackage `claude-desktop-appimage 3.2.1+claude1.24012.9`) | nightly-labs/openbot @ `d423a107` (v0.81.3) | paperclipai/paperclip @ `debfa75a` | openai/codex @ `76d282a` (`codex-rs/`) | Louis-CFM/coucou @ `f374e781` | microsoft/vscode @ `045ab5fb` (1.150.0) |
| Date | 2026-12-02 | 2026-12-02 | 2026-12-02 | 2026-12-02 | 2026-12-02 | 2026-12-02 |
| Main language | TypeScript/JS (minified, Electron) [INFERENCE] | TypeScript (Electron, SolidJS, Bun, Effect) | TypeScript (pnpm monorepo, React UI, Express server) | Rust core; TS/Python SDKs | Swift 6 (~93k LOC) + TS `brain/` | TypeScript |
| License | proprietary; MCPB Apache-2.0/MIT | PolyForm Noncommercial 1.0.0 (`LICENSE:1`) | MIT (`LICENSE:1-3`) | Apache-2.0 | code MIT; name, Mochi, sounds reserved (`LICENSE-ASSETS.md`) | MIT |
| Maintenance | active (vendor) | releases "almost every day" (README) | last commit on analysis day | daily commits | very active | very active |
| Stack | Electron + Vite, node-pty, MCP runtime, Agent SDK embedded | Electron main/preload/renderer, SolidJS, Bun | Express + Postgres (drizzle) + React + i18next | cargo workspace (131 top-level dirs) + Bazel | SwiftUI + AppKit, XcodeGen, Tauri 2 for Win/Linux | Electron, layered TS, extension host process |
| Persistence | Claude Code `.jsonl` transcripts (docs); Chat tab storage undocumented | SQLite via `node:sqlite` `DatabaseSync` (`src/backend/agent-data/agent-database-host.ts:4,113`) | Postgres via drizzle (`packages/db/src/schema/*`) | `rollout`, `thread-store`, `history` crates; engine [UNVERIFIED] (`grep -n rusqlite codex-rs/thread-store/Cargo.toml`) | Keychain for keys; `brain/` SQLite FTS5 (`brain/src/fts.ts`) | workbench storage + extension state |
| Who owns the agent loop | embedded Claude Agent SDK spawning `claude` (`index.chunk-41sTXhtI.js`@879545-882074) | provider runtimes (Codex app-server, ACP, Claude CLI); OpenBot only turn/start, steer, interrupt (`app-server-client.ts:98,898`) | provider CLI per heartbeat run (`claude-local/src/server/execute.ts:448,897`) | Codex core `run_turn` (`core/src/session/turn.rs:229`, `loop {` L558) | none for coding (observes via hooks); Mochi agents spawn `claude --print` (`brain/src/agents.ts`) | agent host harnesses over Claude Agent SDK 0.3.304, Codex 0.170.0, Copilot (`platform/agentHost`) |
| Round/iteration/cost limit | none documented in UI; SDK forwards `--max-turns`/`--max-budget-usd` when set (`index.chunk-41sTXhtI.js`@880528) | none in agent loop; only `BROWSER_SCRIPT_MAX_STEPS = 200` (`src/backend/browser-tools.ts:179`, enforced `browser-script.ts:508-509`) | `--max-turns` forwarded (`execute.ts:448,897`, UI default 1000, 0 = unset); money: `budget_policies` warn 80 %, hard stop (`server/src/services/budgets.ts:99-103,407,805`) | none by design: token budget `core/src/config/mod.rs:1323`, rollout budget `:1432`, `agent_max_threads` 6 `:285`, `agent_max_depth` 1 `:295` | Mochi: 25 read / 80 write turns, 20/60 min (`brain/src/agents.ts:238-240`); relay 180 s (`ClaudeService.swift:282`) | `chat.agent.maxRequests` default 50 (`chat.shared.contribution.ts:3115-3121`); Continue prompt at x1.5; autopilot cap 200 (`toolCallingLoop.ts:1446-1455`) |
| GenUI approach | built-in panes (chat, diff, browser, terminal, editor, iOS Simulator); MCP Apps rendering in Desktop [UNVERIFIED] | typed blocks `confirm/quick_replies/choice/form` (`packages/contracts/src/ui-blocks.ts`) + sandboxed HTML visual (`chat-visual.ts:40`) | not GenUI; HTML artifact iframe `sandbox="allow-scripts"` (`ui/src/components/HtmlArtifactPreview.tsx:12`) | none; client dynamic tools via `item/tool/call` (`common.rs:1987`) | native approval/question cards (`ApprovalQueue`, `AskQuestion.swift`) | MCP Apps `ui://` in chat (`mcpToolCallUI.ts:313-345`) + webview double iframe |
| Approval mechanism | 5 permission modes; stdio permission-prompt tool to UI (`--permission-prompt-tool stdio`) | none by default: `danger-full-access` + `approvalPolicy: never` after consent (README) | board chat `--dangerously-skip-permissions` (`board-chat.ts:228-245`); issue runs via approvals routes (`server/src/routes/approvals.ts`) | server requests `item/commandExecution/requestApproval` L1956 etc.; answers accept/decline/cancel | hook -> unix socket, fd held until click, 115 s, queue 5 (`HookServer.swift:1053-1200`, `ApprovalQueue.swift:37`) | AHP `ChatToolCallReady/Approved/Denied` (`channels-chat/actions.ts:51-470`) |
| i18n | UI localized (Coucou matches "Stop response" in 16 languages, `ClaudeDesktopChat.swift:7-20`) | typed catalogs per locale/area, English source, pt-BR stored as `pt` (`docs/i18n.md`) | i18next, 40 locale JSON incl. `pt-BR.json`, `fallbackLng` en (`ui/src/i18n/index.ts:9`) | not covered [UNVERIFIED] | `whats-new.json` in 16 languages + CI test; English error strings hardcoded in services | `vs/nls` (2675 imports, track-ide section 2) |

### Conflicts resolved in this section

- **C4 (Claude Desktop device support).** Winner: static read of `app.asar` 1.24012.9, which ships an iOS AND an Android driver (`index.chunk-BxTLqf6I.js`@46234-46689; track-chat-b REPORT 1.6). Loser quoted: "no Android pane" (track-chat-b first note, and the public iOS-only docs) [SUPERSEDED].
- **C5 (Codex turn flag).** Winner: Codex core has no `max_turns`/`max_steps`; it bounds by token budget `codex-rs/core/src/config/mod.rs:1323`, rollout budget `:1432`, `agent_max_threads=6`, `agent_max_depth=1`. Loser: "any assumption that Codex has max_turns" [SUPERSEDED]. Our counter is therefore our own (ADR 0003).
- **License claim "OpenBot / Paperclip licenses not verified by track-business".** Resolved by fetching the files (below), not by a track assertion.

### License reuse rules (evidence)

Command run 2026-12-02: `curl -sL https://raw.githubusercontent.com/<owner>/<repo>/<commit>/LICENSE | head -5`.

| Repo | First lines (verbatim) | Rule for us |
|---|---|---|
| nightly-labs/openbot @ `d423a107` | `# PolyForm Noncommercial License 1.0.0` / `<https://polyformproject.org/licenses/noncommercial/1.0.0>` / `## Acceptance` | Ideas only. No source copy, no translated port of files. A paid product is not "noncommercial". |
| paperclipai/paperclip @ `debfa75a` | `MIT License` / `Copyright (c) 2025 Paperclip AI` / `Permission is hereby granted, free of charge...` | Code reuse allowed with the copyright notice kept. TypeScript, so reuse = port the schemas/semantics to Swift with attribution in `THIRD_PARTY_NOTICES.md`. |
| openai/codex @ `76d282a` | `Apache License` / `Version 2.0, January 2004` | Reuse allowed with notice; we use the protocol, not the code. Schema export via `codex app-server generate-json-schema` (234 JSON files, track-chat-b 8b). |
| Louis-CFM/coucou @ `f374e781` | `MIT License` / `Copyright (c) 2026 Louis Raillé`; `LICENSE-ASSETS.md`: "Coucou — name, character and artwork ... All rights reserved" | Swift code copy allowed with notice. Never reuse the name, Mochi or sounds. |
| microsoft/vscode @ `045ab5fb` | MIT (track-ide section 0) | Reuse allowed; we copy vocabulary only. Marketplace terms are separate (3.6). |
| Claude Desktop | proprietary | No reuse. Only documented interfaces (CLI flags, hooks, MCPB, MCP Apps). |

---

### 3.1 Claude Desktop (Anthropic, closed source)

**UX.** One app with Chat, Cowork and Code modes; the Code tab is Claude Code with a GUI. Sessions listed in a sidebar run in parallel, each with its own folder and optional git worktree (default off). A row under the prompt box holds environment (local/cloud/SSH), folder, permission mode, model. Panes sit side by side: chat, diff, Browser, terminal, file editor, iOS Simulator (public beta, macOS, local sessions only, not on third-party providers). Permission modes: Manual, Accept edits, Plan, Auto, Bypass. Stop interrupts a reply (track-chat-b 1.1; docs code.claude.com/docs/en/desktop, 2026-12-02).

**System design.** Electron app (`app.asar`: `.vite/build/index.pre.js` main, `index.chunk-BOXWZA6T.js` 5.2 MB shared kernel, `index.chunk-41sTXhtI.js` embeds the Claude Agent SDK, `index.chunk-BxTLqf6I.js` simulator/emulator module, `heavy-work-worker`, `pty-host`, `file-index-worker`, `transcript-search-worker`, `mcp-runtime/directMcpHost.js`). Extensions are MCPB (`.mcpb` zip with `manifest.json` + local MCP server). Config is `claude_desktop_config.json` in the Electron userData dir (override `CLAUDE_USER_DATA_DIR`; third-party mode uses `Claude-3p`) (track-chat-b 1.6).

**Agent architecture.** The embedded SDK builds the `claude` argv: `--max-turns`, `--max-budget-usd`, `--task-budget`, `--permission-mode`, `--permission-prompt-tool stdio`, `--include-partial-messages`, `--include-hook-events`, `--fallback-model`, `--resume=<id>` (`index.chunk-41sTXhtI.js`@879545-882074). Verbatim: `d&&Y.push("--max-turns",d.toString()), f!==void 0&&Y.push("--max-budget-usd",f.toString())` (@880528). Limits are unset in normal use [INFERENCE; validate: search the main bundle for callers that set `maxTurns`]. Probe: `claude -p ... --max-turns 1` ended `error_max_turns`, `num_turns 2`, exit 1, `total_cost_usd 0.00076` (track-chat-b 8b); N does not mean N model calls.

**Device module (C4).** One driver interface for `ios` and `android`: `listDevices, boot, describe, supportsTouchStreaming, openFrameStream, dispatchGesture, screenshot, installAndLaunch, detach, validateId, unavailableMessage`. Android: `adb -s <serial> exec-out screenrecord --output-format=h264 --time-limit=86400 --bit-rate=4M --size=<WxH> -` (@39266), `screencap -p` (@46689), `input tap|swipe|motionevent` (@40764), `emulator -avd <name>` detached; physical devices rejected ("Only Android emulators are supported", @28624); no scrcpy (0 matches). iOS: `xcrun simctl boot` (120 s, @18000) and `simctl io <udid> recordVideo --codec h264 --force <file>` (@20606); live frame source is native (`@ant/claude-native`) [INFERENCE, validate with `strings` on the macOS binding].

**BYOK build-level facts.** 3p mode `inferenceProvider` in {anthropic, gateway, vertex, bedrock, mantle, foundry}; Desktop injects `ANTHROPIC_API_KEY` or `ANTHROPIC_AUTH_TOKEN`, `ANTHROPIC_BASE_URL`, `CLAUDE_CODE_USE_BEDROCK|VERTEX|MANTLE` into the engine (`index.chunk-BOXWZA6T.js`, flatKey `inferenceProvider`). Feeds ADR 0007.

**One message and one tool call** (documented lifecycle, wire format not public; docs.hooks):
1. User submits in Code tab; `UserPromptSubmit` hook fires (can block).
2. Engine streams the model call; `MessageDisplay` fires with text.
3. Model emits `tool_use` (for example Bash); `PreToolUse` fires (can block or rewrite).
4. If the mode does not auto-allow, `PermissionRequest`; Desktop shows a diff or command card (stdio permission prompt). A hook answer is `hookSpecificOutput.decision.behavior` allow|deny (used by Coucou, `HookServer.swift:4215-4233`).
5. Tool runs; `PostToolUse` or `PostToolUseFailure`; `PostToolBatch` for parallel batches.
6. Loop to step 2 until a text-only answer; `Stop` fires (`StopFailure` on API error).

**Architecture map** (verbatim from track-chat-b 10.3, 10 lines; minified, no source names recoverable):
```
app.asar
  .vite/build/                      98 files, 16.6 MB   Electron main process (Vite output); index.pre.js 4.68 MB = entry, index.chunk-BOXWZA6T.js 5.2 MB = shared core
  .vite/build/mcp-runtime/          2 files, 695 KB     directMcpHost.js (690 KB): hosts MCP servers/MCPB extensions
  .vite/build/heavy-work-worker/    3 files, 1.1 MB     CPU-heavy tasks off main thread
  .vite/build/pty-host/             ptyHostWorker.js 3.9 KB   node-pty terminal host
  .vite/build/file-index-worker/    59 KB               file indexer
  .vite/build/transcript-search-worker/  16 KB          transcript search
  .vite/build/shell-path-worker/    13 KB               resolves login-shell PATH
  .vite/renderer/{main_window,quick_window,about_window,buddy_window,find_in_page}/assets/main-*.js   ~300 KB each: one renderer bundle per window
  node_modules/{node-pty,ws,agent-base,@ant/claude-native,@ant/claude-swift}   native/runtime deps (macOS uses @ant/claude-swift)
```
Import list: not recoverable (minified). Substitute measure: 82 of 87 `index.chunk-*.js` files `require("./index.chunk-BOXWZA6T.js")` (track-chat-b 10.3). Entry: `index.pre.js` requires `./index.js`. Build/packaging: Electron + Vite; macOS signing path [UNVERIFIED]; validate with `codesign -dvv /Applications/Claude.app`.

**Key files** (all inside `app.asar`, byte offsets in minified files):

| Path:offset | Purpose | Verdict |
|---|---|---|
| `.vite/build/index.chunk-BxTLqf6I.js`@39266 | Android `screenrecord` H.264 stream + respawn rule | adapt (our fallback path for emulator when gRPC is off) |
| same @40764 | Android `input motionevent` touch | adapt (prefer gRPC `sendTouch`, track-devices) |
| same @46234-46689 | driver interface + Android `screencap` | copy the interface shape into `DeviceController` |
| same @18000, @20606 | iOS `simctl boot` / `recordVideo` | adapt |
| `index.chunk-41sTXhtI.js`@879545-882074 | SDK argv builder | copy flag set for the `claude -p` adapter |
| `index.chunk-BOXWZA6T.js`@4643571 | built-in MCP servers "Claude Code iOS Simulator", "Claude Code Android Emulator" | adapt: expose our devices as MCP tools |
| `index.chunk-BOXWZA6T.js`@1652445-1747363 | `claude_desktop_config.json` loader, invalid-entry dialog | adapt |
| `.vite/build/pty-host/ptyHostWorker.js` | terminal in its own process | adapt (SwiftTerm + forkpty child) |
| `.vite/build/mcp-runtime/directMcpHost.js` | MCP host isolation | copy idea |

**Copy / adapt / avoid for our product.** Copy: the 5-mode permission ladder with per-folder memory (decisions B6), per-session worktree toggle, `error_max_turns`/budget stop subtypes as our `StopReason` enum (B4), `--permission-prompts none` for headless adapters. Adapt: iOS/Android panes as one `DeviceController` (B13) and the agent-callable `control` tool; process isolation (pty, file-index) as child processes/XPC. Avoid: closed-engine coupling, 5 MB shared chunk, emulator-only Android (our gap to close, M4), undocumented labels. Differentiator (track-chat-b section 6): not "Android too", but KMP-aware flow plus physical devices.

---

### 3.2 OpenBot (nightly-labs/openbot @ `d423a107`, PolyForm-NC)

**UX.** Desktop workspace of persistent agents, each with workspace, conversation and queue; shared channel chats with one task owner and Stop/Resume/Reassign/Archive. Context meter with automatic compaction. Rich replies: typed UI blocks and sandboxed HTML "visual replies"; mermaid/HTML fences get previews (`packages/contracts/src/chat-preview.ts`). Quiet runs end silently via `routine_no_update` (`docs/architecture/agents.md`). Warning: after first-launch consent agents run `danger-full-access` + `approvalPolicy: never` (README). Do not copy that default.

**System design.** Electron main/preload/renderer split; non-negotiables in `AGENTS.md`: sandbox, context isolation, IPC sender validation. Backend `src/backend` (`agent-service.ts` 8240 lines, `acp-client.ts` 5719, `app-server-client.ts` 1211). Persistence: SQLite via Node built-in `node:sqlite`; verbatim:
```
src/backend/agent-data/agent-database-host.ts:4   import { constants, DatabaseSync, type StatementSync } from "node:sqlite";
src/backend/agent-data/agent-database-host.ts:113 const database = new DatabaseSync(request.databasePath, {
  readOnly: request.mode === "read", allowExtension: false,
  enableForeignKeyConstraints: true, enableDoubleQuotedStringLiterals: false,
  timeout: request.limits.busyTimeoutMs });
:122  database.exec("PRAGMA trusted_schema = OFF");
:123  database.exec(`PRAGMA max_page_count = ${request.limits.maxPageCount}`);
```
Event-sourced tables `orchestration_events`, `projection_threads`, `projection_turns`, `projection_deliveries`, `projection_queue_state` (`src/backend/migrations/0008-baseline.ts`); migrations irreversible, no pre-upgrade backup (policy). Local automation: loopback HTTP + bearer token, rate limit 30 runs/hour (`docs/architecture/agents.md`).

**Agent architecture.** No model loop of its own. Drives Codex App Server over JSON-RPC (`turn/start` `app-server-client.ts:98`, steer `:432`, interrupt `:898,965`), ACP agents (`acp-client.ts`), Claude CLI (`claude-client.ts`), Pi/custom endpoints. Lanes (main/task/messaging) in `agent/drain-scheduler.ts:140-172`, busy retry 15 s up to 2 min (`:98-99`). Idempotent sends: `userSendKey` + `mailbox.receiptForKey` (`agent-service.ts:7319-7321`). Tool surface: 11 direct + 3 discovery tools (`tool_search`, `tool_describe`, `tool_call`; `agent/tool-catalog.ts`). Compaction: `CONTEXT_COMPACTION_THRESHOLD = 0.8` (`agent/context-compaction.ts:39`), 120 s timeout, stop after 2 failed/ineffective; pre-expiry compaction at 0.9 of cache TTL if >= 200k tokens and TTL >= 1 h (`agent/cache-expiry-compaction.ts:1-4`). Finish review deadline 30 s (`agent/finish-check.ts:4`). Round limit: none; grep `max.?(turns|steps|iterations)` in non-test `src/backend` returns only `BROWSER_SCRIPT_MAX_STEPS = 200` (`browser-tools.ts:179`, result `step_limit` at `browser-script.ts:508-509`).

**One message and one tool call.**
1. UI sends with `clientMessageId`; `AgentService.sendMessage` derives `userSendKey`, returns stored receipt if seen (`agent-service.ts:7319`).
2. Message persisted and enqueued as a delivery (`projection_deliveries`, `projection_queue_state`).
3. `DrainScheduler` picks the lane; busy provider session retries with backoff (`drain-scheduler.ts:98-99`).
4. Provider client resumes session and sends `turn/start` (`app-server-client.ts:432,590`) or ACP prompt.
5. Deltas buffered (`agent/delta-buffer.ts`) and projected to messages/activities.
6. Tool call: `agent/openbot-tool-router.ts` resolves `tool_call{name,arguments}` keeping request/thread/turn/call ids and the abort signal, then dispatches as a direct call.
7. Interactive tool (`ask_user`, UI block): stored `pending`; answer resumes the turn; status `answered|expired|closed` (`ui-blocks.ts:153-158`).
8. Turn completes; finish-check may run; compaction checked against 0.8; `turn-completed` emitted.
9. Stop = `turn/interrupt` with threadId + turnId (`app-server-client.ts:898,965`). Event names between steps 5 and 8 not traced [INFERENCE; read `docs/architecture/events.md`].

**GenUI strings (verbatim).**
```
chat-visual.ts:38  export const CHAT_VISUAL_HTML_LIMIT = 512_000;
chat-visual.ts:40  export const CHAT_VISUAL_FRAME_SANDBOX = "allow-scripts allow-forms";
chat-visual.ts:577 export const CHAT_VISUAL_STATIC_SANDBOX = "";
chat-preview.ts:16 export const CHAT_HTML_PREVIEW_POLICY = ["default-src 'none'", "style-src 'unsafe-inline'", "img-src data:", "font-src data:", "media-src data:", "form-action 'none'", "base-uri 'none'"].join("; ");
```
Interactive visuals carry no CSP of their own (`preamble()` `chat-visual.ts:551-559`); only the static path prepends the policy (`chat-visual.ts:598`). Host bridge drops messages with `event.source !== page` and gates `open-link` on `userActed()` (`packages/ui/src/features/conversation/ChatVisual.tsx:185-204`).

**Architecture map** (verbatim, track-chat-a 7.4):
```
openbot/ (Electron + SolidJS + Bun; package.json main = ./out/main/start.js)
  src/main/       Electron main process: windows, IPC handlers, CSP, local servers, remote gateway
  src/preload/    contextBridge surface (88 imports from @openbot/contracts)
  src/renderer/   SolidJS app shell
  src/backend/    agent services: acp-*, app-server-client.ts, agent-service.ts, agent/ (compaction, drain-scheduler), browser-* tools, channel-*, SQLite stores, migrations
  packages/contracts/  Effect schemas, IPC types, ui-blocks.ts, chat-visual.ts, chat-preview.ts
  packages/ui/    shared SolidJS components (features/conversation/ChatVisual.tsx)
  packages/i18n/  per-locale typed message catalogs
  packages/{brand,logging,telemetry,team-client,user-errors,whatsapp}/
  apps/ remote/api/ docker/ marketplace/ plans/ docs/ scripts/ build/ native-runtime.lock.json
  .github/workflows/ ci.yml changelog.yml cla.yml cloudflare-preview.yml mobile-ota.yml ...
[backend]  684 @openbot/contracts | 159 @openbot/i18n | 102 @openbot/logging | 13 telemetry | 12 whatsapp | 12 team-client | 5 user-errors
[main]    1888 @openbot/contracts | 419 ../backend | 368 @openbot/i18n | 145 logging | 57 team-client | 5 telemetry | 3 brand
[renderer]1604 @openbot/ui | 1287 @openbot/contracts | 160 team-client | 107 i18n | 36 telemetry | 21 user-errors | 16 brand
[preload]   88 @openbot/contracts
```
Entry: `src/main/start.ts` (-> `out/main/start.js`), bootstrapped in `src/main/application-services.ts`. Build: electron-vite (`electron.vite.config.ts`), electron-builder (`electron-builder.yml`), CI `.github/workflows/ci.yml`. Hub = `packages/contracts`; renderer never imports backend (IPC only).

**Key files.**

| Path:line | Purpose | Verdict |
|---|---|---|
| `src/backend/app-server-client.ts:98,432,898` | JSON-RPC client turn/start, steer, interrupt | copy the seam (protocol, not code) |
| `src/backend/agent/context-compaction.ts:39` | threshold 0.8, stop after 2 ineffective | copy numbers |
| `src/backend/agent/drain-scheduler.ts:140-172` | lane FIFO queues | adapt: one serial queue per session |
| `packages/contracts/src/ui-blocks.ts:153-158` | typed GenUI blocks + status | copy idea (own schema, `packages/genui/schema/`) |
| `packages/contracts/src/chat-visual.ts:38-40,577,598` | HTML visual limits + sandbox | adapt stricter |
| `packages/ui/.../ChatVisual.tsx:185-204` | source check + userActed gate | copy rule |
| `src/backend/agent-data/agent-database-host.ts:4,113-124` | hardened SQLite | adapt (GRDB, same PRAGMAs: foreign keys on, trusted_schema off) |
| `src/backend/agent-service.ts:7319-7321` | idempotent send key | copy |
| `src/backend/browser-tools.ts:179` | per-tool step cap 200 | copy as tool-level caps beside the round limit |
| `src/main/content-security-policy.ts:15-27` | host CSP | avoid for iframes (frame-src allows localhost) |

**Copy / adapt / avoid.** Copy: idempotent send keys, compaction numbers, small tool catalog + discovery, typed blocks with status lifecycle, per-tool caps, quiet-run marker, per-locale catalogs checked in CI (B9, B12, B14). Avoid: `danger-full-access` + no approvals default (B6), 8k-line service classes, irreversible migrations without backup, any PolyForm-NC source (ADR 0004 and 0002 cite OpenBot as idea source only).

---

### 3.3 Paperclip (paperclipai/paperclip @ `debfa75a`, MIT)

**UX.** Company-style control plane: agents with roles (`packages/shared/src/constants.ts:55`), issues, projects, budgets, approvals, artifacts panel (`ui/src/components/ArtifactsPanel.tsx`), chat channels (`ChatComposer.tsx`, `AgentChatSidebar.tsx`). An orchestration dashboard, not a coding chat [INFERENCE from file names; validate with `pnpm dev`].

**System design.** pnpm + turbo monorepo; Express `server/`, React `ui/`, `packages/{db,shared,adapter-utils,adapters/*,mcp-server,paperclip-runner,plugins}`. Postgres via drizzle (`budget_policies`, `heartbeat_runs`, `agent_wakeup_requests`, `automatic_run_brakes`); embedded Postgres supervisor (`server/src/embedded-postgres-supervisor.ts`). Large legacy files: `heartbeat.ts` 4914 lines, `budgets.ts` 1405, `costs.ts` 689.

**Agent architecture.** Runs are finite: "Paperclip does not keep an agent process alive between turns. A heartbeat run is finite" (`doc/architecture/durable-continuation-scheduler.md`); scheduler 30 s default, min 10 s. Adapter contract `ServerAdapterModule { execute(ctx); testEnvironment() }` (`packages/adapter-utils/src/types.ts:508-511`); result carries `usage`, `usageByModel`, `usageBasis: per_run|session_cumulative`, `costUsd` (`types.ts:102-149`). Round limit: `if (maxTurns > 0) args.push("--max-turns", String(maxTurns))` (`claude-local/src/server/execute.ts:448,897`); UI default 1000 (`build-config.test.ts:32`); `timeoutSec` 0 = none, `graceSec` 15 (`index.ts:94-95`). Cost limit: `budget_policies` scope company|agent|project, window `calendar_month_utc|lifetime`, `amount` cents, `warnPercent` 80, `hardStopEnabled` true (`packages/shared/src/constants.ts:1056-1066`, `budget_policies.ts:10-17`); `budgets.ts:99-103` warning/hard_stop; `pauseAndCancelScopeForBudget` `:407`; admission check `evaluateAdmissionInTransaction` `:805`. Circuit breaker `automatic_run_brakes` closed|open|half_open. Stop revokes write authority first: `agentRunWritesRevoked` (`server/src/agent-run-cancellation.ts:6-47`).

**One message (board chat) and one tool call** (traced, track-chat-a 7.2, 2.4):
1. `ui/src/components/ChatComposer.tsx:119,146,174`: submit key `mod-enter`, `canSend` rule; no stop prop.
2. `ui/src/pages/BoardChat.tsx:548-560`: `AbortController`, 130 s timeout, `fetch("/api/board/chat/stream", {method:"POST", body:{companyId, message, taskId}})`.
3. `server/src/routes/board-chat.ts:99` route; guards: flag `enableConferenceRoomChat`, `deploymentMode == local_trusted`, `assertCompanyAccess`, `MAX_CONCURRENT_BOARD_CHATS = 3` (`:65`) -> 429.
4. Persist human message as comment on issue "Board Operations"; history = last 20 comments.
5. `spawn("claude", args, {cwd:"/tmp"})` (`:255`), args `-p - --output-format stream-json --include-partial-messages --verbose --append-system-prompt <...> --model sonnet --dangerously-skip-permissions` (`:228-245`). No `--max-turns`.
6. 120 s `SIGTERM` timer (`:273`); child killed on client disconnect (`:280`).
7. SSE `start{issueId}`, `chunk{text}`, `status{text}`, `error{message}`, `done{issueId}` (`:215`), parsed line by line at `BoardChat.tsx:577-600`.
Tool call in an issue run: wakeup row (coalesce duplicates) -> budget admission (`budgets.ts:805`) -> `heartbeat_runs` queued->running -> adapter `execute(ctx)` spawns CLI in workspace -> CLI calls tools; Paperclip-side writes pass `assertAgentRunWriteAllowed` in the write transaction -> result recorded in `costs.ts`, `budgets.evaluateAffectedScopes` may open an incident -> run `succeeded|failed|interrupted`.

**GenUI (verbatim).** `ui/src/components/HtmlArtifactPreview.tsx:5-12`: `srcDoc = htmlPreviewDocument(html)`, `sandbox="allow-scripts"`, comment "Never add allow-same-origin: the opaque origin is the cookie/storage" boundary.

**Architecture map** (verbatim, track-chat-a 7.5):
```
paperclip/ (pnpm workspace + turbo; MIT)
  server/src/         Express app: routes/ (board-chat.ts, agent-chat-messages.ts, agents.ts, approvals.ts ...), services/ (heartbeat.ts, budgets.ts, costs.ts ...), realtime/, secrets/, storage/
  ui/src/             React app: pages/ (BoardChat.tsx, IssueDetail.tsx), components/ (ChatComposer.tsx, HtmlArtifactPreview.tsx, IssueChatThread.tsx), i18n/
  cli/                paperclip CLI
  packages/db/        drizzle schema (Postgres) incl. budget_policies
  packages/shared/    constants, types, validators shared by server+ui
  packages/adapter-utils/  ServerAdapterModule, AdapterExecutionResult
  packages/adapters/  claude-local codex-local cursor-local gemini-local grok-local hermes kimi-local opencode-local openclaw-gateway pi-local ...
  packages/paperclip-runner/  isolated run executor
  packages/plugins/ mcp-server/ skills-catalog/ ...
  doc/ docs/ evals/ tests/ docker/ Dockerfile
  .github/workflows/ pr.yml e2e.yml release.yml docker.yml runner-*.yml storybook-*.yml ...
[server/src] 2935 @paperclipai/db | 1550 shared | 381 adapter-utils | 96 plugin-sdk | 55 adapter-codex-local | 39 paperclip-runner | 25 adapter-claude-local | 18 adapter-opencode-local
[ui/src]     1303 @paperclipai/shared | 28 adapter-utils | 15 adapter-codex-local | 6 adapter-claude-local | 5 adapter-kimi-local | 5 adapter-cursor-local
```
Entry: `pnpm dev` -> `server exec tsx ../scripts/dev-runner.ts watch`; bootstrap `server/src/index.ts`, wiring `server/src/app.ts`. Build: `pnpm run build` = `preflight:workspace-links && pnpm -r build`; CI `pr.yml`, `release.yml`.

**Key files.**

| Path:line | Purpose | Verdict |
|---|---|---|
| `server/src/services/budgets.ts:99-103,407,805` | thresholds, hard stop, admission | adapt to Swift `BudgetPolicy` in AgentKit (MIT: port with notice) |
| `packages/db/src/schema/budget_policies.ts:10-17` | policy table shape | adapt (amount in micro-USD, C8) |
| `packages/shared/src/validators/cost.ts`, `accounting.ts` | cost event + `exactCents` + pricing provenance | adapt: `usage_events` (ADR 0007) |
| `packages/adapter-utils/src/types.ts:102-149,508-511` | adapter contract, `usageBasis` | copy as `ProviderAdapter` protocol |
| `packages/adapters/claude-local/src/server/execute.ts:448,897` | `--max-turns` second guard | adapt |
| `server/src/agent-run-cancellation.ts:6-47` | revoke writes before process dies | copy semantics |
| `server/src/routes/board-chat.ts:65,215,228-280` | SSE relay, cap, kill-on-disconnect | copy vocabulary; avoid skip-permissions |
| `ui/src/pages/BoardChat.tsx:548-600` | SSE client | copy parser; add Stop button |
| `ui/src/components/HtmlArtifactPreview.tsx:5-12` | sandbox rule | copy |
| `ui/src/i18n/locales.ts` | glob-discovered locales, `assertValidLocaleMessages` | copy idea (B12: one file + parity test) |

**Copy / adapt / avoid.** Copy: budget policy shape, admission-before-run, `usageBasis`, revoke-then-kill stop, resource ledger for cleanup, per-workspace circuit breaker, `testEnvironment()` preflight (B6, B9, ADR 0007). Avoid: round default 1000, 4.9k-line `heartbeat.ts`, Postgres for a desktop app, company/CEO metaphor, `--dangerously-skip-permissions`, a chat with no Stop button.

---

### 3.4 Codex (openai/codex @ `76d282a`, Apache-2.0): CLI, IDE extension, app

**UX.** Three surfaces on one engine: CLI/TUI (`codex-rs/tui`), IDE extension (`openai.chatgpt` for VS Code/Cursor/Windsurf; Xcode and JetBrains integrations separate), desktop app (`codex app`; docs now fold it into the ChatGPT desktop app; learn.chatgpt.com/docs/app, 2026-12-02). IDE passes open files/selection into the prompt and shows a focused diff review. Approval policy `on-request` default (`protocol/src/protocol.rs:~1180`), sandbox modes read-only, workspace-write, danger-full-access, network off by default. Managed "human command checkpoints" via `requirements.toml` (`codex-rs/app-server/README.md`).

**System design.** Cargo workspace; client contract is `codex app-server` JSON-RPC: `thread/start` L583, `thread/resume` L589, `thread/fork` L595, `thread/compact/start` L785, `turn/start` L1145, `turn/steer` L1158, `turn/interrupt` L1164 (`app-server-protocol/src/protocol/common.rs`). Server->client requests: `item/commandExecution/requestApproval` L1956, `item/fileChange/requestApproval` L1963, `item/tool/requestUserInput` L1969, `item/permissions/requestApproval` L1981, `item/tool/call` L1987. Notifications: `turn/started` L2135, `turn/completed` L2137, `item/started` L2141, `item/completed` L2146, `item/agentMessage/delta` L2151, `item/commandExecution/outputDelta` L2164. Types export to TS and JSON schema; probe: `codex app-server generate-json-schema` produced 234 files (track-chat-b 8b). Sandbox is OS-enforced (Seatbelt on macOS; bwrap/landlock on Linux). Config `~/.codex/config.toml`, `AGENTS.md`.

**Agent architecture (C5).** `run_turn` `core/src/session/turn.rs:229`, `loop {` L558: drain steered input, build step context, `run_sampling_request` L2132, handle output items (`stream_events_utils.rs` L352), route tools (`core/src/tools/router.rs`, `parallel.rs`, `orchestrator.rs`), auto-compaction inside the loop. No step counter; bounds: `TokenBudgetConfig` `core/src/config/mod.rs:1323`, `RolloutBudgetConfig` `:1432`, `sess.work_budget()` `turn.rs:564`, `agent_max_threads` default 6 (`:285`), `agent_max_depth` 1 (`:295`), exec timeout 10 s (`core/src/exec.rs:67`). Auth modes `ApiKey | Chatgpt | ChatgptAuthTokens | Headers` (`codex-rs/protocol/src/auth.rs:9-21`): a host app can feed ChatGPT tokens, relevant to the ToS item in ADR 0007.

**One message and one tool call** (track-chat-b 2.4, handshake probed live; model streaming not, token expired):
1. Client `thread/start` once, then `turn/start {threadId, input[]}`.
2. Server `turn/started`, `item/started` + `item/completed` (userMessage).
3. `run_turn` samples; `item/agentMessage/delta` and `item/reasoning/*` stream.
4. Model emits a shell call: `item/started` (commandExecution). If policy requires: server request `item/commandExecution/requestApproval`; client answers accept, decline or cancel.
5. Sandboxed exec streams `item/commandExecution/outputDelta`; `item/completed` with exit code; output returns to history.
6. Loop repeats; edits arrive as `item/fileChange/*` and `turn/diff/updated`; `turn/completed`.
7. `turn/interrupt` at any time; mid-run user input goes to `turn/steer`.
Headless variant: `codex exec --json` emits `thread.started`, `turn.completed`, `item.completed`, `turn.failed`, `error` (`exec/src/exec_events.rs:13-32`).

**Architecture map** (verbatim, track-chat-b 10.1, 24 lines):
```
codex-rs/
  cli/                 bin `codex` (src/main.rs): clap multiplexer, login flows, dispatches to exec/tui/app-server/mcp
  core/                agent loop: src/session/turn.rs (4097 L), stream_events_utils.rs, exec.rs, compact*.rs, agents_md.rs, context_manager/
  protocol/            shared types; src/protocol.rs (7010 L): Op, EventMsg, AskForApproval, SandboxPolicy
  app-server/          bin `codex-app-server`: JSON-RPC server used by IDE extension and desktop app
  app-server-protocol/ JSON-RPC method/notification catalog: src/protocol/common.rs (4776 L); schema export
  exec/                bin `codex-exec`: headless `codex exec --json` (src/lib.rs, 2776 L)
  tui/                 bin `codex-tui`: ratatui terminal UI
  config/ + config-schema/   config.toml loading and JSON schema
  tools/ mcp/ rmcp-client/ codex-mcp/   built-in tools and MCP client
  sandboxing/ linux-sandbox/ bwrap/ windows-sandbox-rs/ execpolicy/   OS sandboxes and command rules
  hooks/ skills/ plugin/ memories/ rollout/ thread-store/ history/   extension points and persistence
  otel/ analytics/ feedback/   telemetry
sdk/typescript/        @openai/codex-sdk: spawns `codex exec --json`; src/{codex,thread,exec,events,items}.ts
sdk/python/            Python SDK
codex-cli/             npm wrapper (`bin/codex.js`, package @openai/codex) that launches the Rust binary
.github/workflows/     rust-ci.yml, rust-release.yml (+ macOS provisioned, windows), bazel.yml, sdk.yml, cargo-deny.yml
2882 use codex_protocol      423 use codex_config        305 use codex_tools
 166 use codex_features      159 use codex_history       149 use codex_extension_api
 141 use codex_exec_server   132 use codex_mcp           124 use codex_otel
 124 use codex_network_proxy 113 use codex_analytics     112 use codex_sandboxing
 105 use codex_login          95 use codex_utils_path_uri 84 use codex_thread_store
```
(Counts: `grep -rhoE '^use codex_[a-z_]+' core/src | sort | uniq -c | sort -rn | head -15`.) 17 crates depend on `codex-core`; `protocol` is the leaf. Entry points: `codex` (`cli/src/main.rs`), `codex-exec`, `codex-tui`, `codex-app-server` (`app-server/src/main.rs`, 178 L). Build: cargo + Bazel (`MODULE.bazel`), `justfile`; release `rust-release.yml`, `rust-release-provisioned-macos.yml`; signing details [INFERENCE; `grep -n 'codesign\|notar' .github/workflows/rust-release-provisioned-macos.yml`].

**Key files.**

| Path:line | Purpose | Verdict |
|---|---|---|
| `app-server-protocol/src/protocol/common.rs:583-2183` | method + notification catalog | copy naming for our typed event stream (B5) |
| `core/src/session/turn.rs:229,558,564` | loop, budget gate | adapt loop shape; count rounds, not tokens |
| `core/src/config/mod.rs:1323,1432,285,295` | budgets and sub-agent caps | adapt idea of ceilings |
| `protocol/src/protocol.rs` (`AskForApproval`, `SandboxPolicy`) | approval/sandbox enums | copy as config enums |
| `protocol/src/auth.rs:9-21` | `AuthMode` | adapt (host-supplied tokens; legal gate) |
| `exec/src/exec_events.rs:13-32` | headless JSON events | copy for the `codex exec` adapter |
| `core/src/exec.rs:67` | default exec timeout 10 s | copy as a tool-level default |
| `app-server/README.md` (top) | approval answers, human checkpoints | copy enumerated answers |
| `sdk/typescript/src/{exec,thread,events}.ts` | thin child-process client | adapt to Swift `Process` |
| `execpolicy/` | rule engine | avoid for MVP; 3-value prefix list |

**Copy / adapt / avoid.** Copy: app-server JSON-RPC as the UI/agent seam, thread/turn/item with started/delta/completed, approvals as server requests with enumerated answers, steering queue, schema-generated types (Swift Codable from `generate-json-schema`, [INFERENCE; validate by running it). Avoid: no step counter (we need one), a config surface of hundreds of keys, policy retirements that break clients, doc URLs that moved (pin by date). KMP lens: no KMP-specific flow found in the pages read (track-chat-b section 6).

---

### 3.5 Coucou (Louis-CFM/coucou @ `f374e781`, MIT code)

**UX.** A notch companion that watches agent sessions (Claude Code, Codex, Gemini CLI, Cursor, Copilot CLI, OpenCode, Amp, Hermes and others) and surfaces approvals, questions and a small chat; also Mac window, iOS/Android apps, Tauri for Win/Linux (`README.md`, `CLAUDE.md`). Approval card: one at a time, queue max 5, allow/deny, allow may carry `updatedPermissions` (`HookServer.swift:4215`). Plan gauge: five-hour and seven-day windows (`ClaudePlanGauge.swift`). Character drawn in code (`Canvas` + `TimelineView`), no Rive/Lottie. Rules (`CLAUDE.md`): never block the agent; never overwrite `~/.claude/settings.json` without dated backup, merge, diff and confirmation; no telemetry; keys in Keychain; never approve without an explicit click.

**System design.** SwiftUI + AppKit, Swift 6, XcodeGen (`NotchBuddy/project.yml`), shared `CoucouKit`. IPC: unix socket `nb.sock` (`HookServer.swift:22-25`; `chmod 0600`, same-UID `getpeereid`, 32 connection ceiling L36, L530); shell wrapper + embedded Python relay `nb-hook`. Third-party agents join by adding `coucou_agent` matching `^[a-z0-9-]{1,24}$` (`docs/AGENTS.md`). Hook installer previews the merge, backs up, refuses if the file changed since preview (`ClaudeSettingsFile.swift:5-60`, `HookServer.swift:1817-1870`); hook timeouts 10 s, `PermissionRequest` 120 s (L1852). Subscription relay runs the user's installed CLIs headless (`CLIRelay.swift:130-178`) found by `CLILocator`; BYOK direct chat in `ClaudeService.swift` (Keychain L6, `chat` L325, `chatOpenAICompatible` L399, nine providers). Large files (lesson, not to copy): `IslandViewContent.swift` 5444 LOC, `HookServer.swift` 4747, `SettingsView.swift` 2779.

**Agent architecture.** No own coding loop. Mochi repo agents call `claude --print` with limits `turnLimit` write 80 / read 25 (`brain/src/agents.ts:239`), `timeLimitMs` write 60 min / read 20 min (`:240`), tool flags (`:243-255`: `--permission-mode acceptEdits|default`, `--allowedTools Read,Edit,Write,Glob,Grep,Bash`, `--disallowedTools` denying WebFetch, WebSearch, `git push`, `gh`, `curl`, `wget`, `ssh`, `scp`, `npm publish`, `git remote`, `--strict-mcp-config`), one `git worktree` per run on `mochi/<id>/<stamp>`, removed in `finally`. On `error_max_turns` it keeps the session and asks once more for a report limited to 3 turns (`REPORT_AGAIN`, `:336-350,370`). Usage per run `{costUsd, input, cacheWrite, cacheRead, output, turns}`, failed runs counted (`addUsage` `:225-233`). Relay hardening (`CLIRelay.swift:130-178`): Claude `-p --output-format json --tools <...> --setting-sources "" --strict-mcp-config --no-session-persistence --disable-slash-commands`; Codex `exec --json --skip-git-repo-check --ephemeral --ignore-user-config --ignore-rules --sandbox read-only`.

**One message and one tool call (observed Claude Code agent).**
1. Prompt in terminal; `UserPromptSubmit` hook; `nb-hook` relays JSON over `nb.sock`; pill goes to thinking.
2. Model requests Bash; `PreToolUse`; ticker shows the step (`localizedStep`, `HookServer.swift:1579`).
3. `PermissionRequest` blocks; `processPermissionRequest` L1053 builds `QueuedApproval`, keeps the socket fd open, plays sound, shows the card (L1100-1200).
4. Click -> `sendApprovalDecision` L1311 -> relay prints `{hookSpecificOutput:{hookEventName:"PermissionRequest",decision:{behavior:"allow"}}}` (L4218) and Claude Code continues. If the agent answers first, the fd closes and the card drops (L1170-1180). After 115 s the card drops and the agent re-asks in its terminal (L1190).
5. `PostToolUse` removes the matching entry by `inputKey` (`ApprovalQueue.resolved`); `Stop` sets the pill to finished for 5 s.
Chat case: query -> `ClaudeService.chat` -> API (Keychain key) or `CLIRelay.ask` subprocess -> `state.chatHistory`.

**Architecture map** (verbatim, track-chat-b 10.2):
```
NotchBuddy/                    macOS app (Swift 6, SwiftUI+AppKit); project.yml -> xcodegen -> NotchBuddy.xcodeproj; deployment target macOS 15, xcodeVersion 27.0
  Sources/App/        77586 L  155 entries: HookServer.swift, ClaudeService.swift, CLIRelay.swift, IslandViewContent.swift, SettingsView.swift, FlowHub*.swift, Voice/, PhoneLink/
  Sources/CoucouKit/   6177 L  shared UI + engine: BotEngine.swift (1945 L), MochiOutfitDrawing.swift (1987 L)
  Sources/Phone/       8315 L  iOS companion (HomeView.swift ...)
  Sources/Widgets/      835 L  WidgetKit
  Sources/NotificationContent|NotificationService/   iOS notification extensions (95 and 38 L)
brain/      TypeScript CLI (tsx src/cli.ts): agents.ts, config.ts, fts.ts, mask.ts, records.ts, mcp/ ; vitest
cloud/      Cloudflare Worker + schema.sql (wrangler.toml)
relay/      Cloudflare Worker relay (wrangler.toml)
windows/ linux/ android/   Tauri 2 / native ports
scripts/    70 entries: release.sh (sign, notarize, staple), test-*.sh (hook, approval, cli-relay), cloud-test-build.sh
.github/workflows/  build.yml (macos-latest: brew install xcodegen; xcodegen; shell tests), release.yml, android*.yml, linux.yml, windows*.yml, phone-link.yml
128 Foundation  100 SwiftUI  73 AppKit  21 Combine  14 UIKit  14 CloudKit  14 AVFoundation
  9 CryptoKit    6 UserNotifications  6 Speech  6 CoreGraphics  5 WidgetKit  5 AppIntents  4 Security  4 QuartzCore
```
(Single Swift target, so the import list is framework counts: `grep -rhE '^import ' NotchBuddy/Sources --include=*.swift | sort | uniq -c | sort -rn | head -15`.) Entry: SwiftUI app target `NotchBuddy` in `Sources/App`; `brain/src/cli.ts`. Build/packaging: `project.yml` -> `xcodegen generate` -> Release build with `ENABLE_HARDENED_RUNTIME: YES`, `CODE_SIGN_STYLE: Manual`, `-strict-concurrency=complete`; `scripts/release.sh` finds the "Developer ID Application" identity (L66), xcodegen (L93), `xcrun notarytool submit "$ZIP" --keychain-profile coucou-notary --wait` (L121), staple (L131). This is the release path of ADR 0001.

**Key files.**

| Path:line | Purpose | Verdict |
|---|---|---|
| `scripts/release.sh:66,93,121,131` | sign, xcodegen, notarize, staple | copy (rename identity/profile) |
| `NotchBuddy/project.yml` | xcodegen spec, hardened runtime | copy |
| `Sources/App/HookServer.swift:1053-1200,1311,4215-4233` | fd-held approvals, decision JSON | adapt, split into files < 500 LOC; deny on timeout (B6) |
| `Sources/App/ApprovalQueue.swift:37` | queue cap 5, `inputKey` | copy |
| `Sources/App/CLIRelay.swift:130-178` | headless read-only flag sets | adapt for the CLI adapters; ToS open item |
| `Sources/App/ClaudeService.swift:6-25,130-215,325` | Keychain BYOK, model lists | adapt (add streaming for all providers) |
| `Sources/App/ClaudePlanGauge.swift:20-50` | `rate_limits` parsing, clamps | copy |
| `Sources/App/ClaudeSettingsFile.swift:5-60` | safe settings merge | copy pattern |
| `brain/src/agents.ts:225-400` | limits, worktree, recovery, usage | copy numbers (B4) |
| `scripts/test-*.sh` | shell tests with fake sockets | copy idea for AgentKit integration tests |

**Copy / adapt / avoid.** Copy: fd-held approvals with queue cap and timeout (we deny on timeout), settings-merge discipline, read-only headless flag sets, worktree per autonomous run, `error_max_turns` then report recovery (+3 rounds), usage accounting including failed runs, plan gauge from `rate_limits`, whats-new locale gate, drawn-in-code mascot. Avoid: 4-5k LOC files, non-streaming Google/OpenAI chat (`ClaudeService.swift` L558), hardcoded English errors in services, AX polling of Claude Desktop (`ClaudeDesktopChatWatcher.swift`, fragile, needs Accessibility permission), fixed `max_tokens` 4096, any reuse of name/Mochi/sounds.

---

### 3.6 VS Code as an AI-chat host (microsoft/vscode @ `045ab5fb`, MIT)

Short form; the IDE subsystems are in section 5.

- **UX/system.** Chat is a workbench part (`workbench.parts.chat`, `layoutService.ts:21-32`). Agent host `src/vs/platform/agentHost` (AGENTS.md 1203 lines) runs harnesses for Claude Agent SDK 0.3.304 (`package.json:184`), Codex 0.170.0 (`:187`) and Copilot over the "AHP" state protocol: `ChatTurnStarted`, `ChatDelta`, `ChatToolCallStart/Delta/Ready/Approved/Denied/Complete`, `ChatTurnComplete/Cancelled`, `ChatError` (`common/state/protocol/channels-chat/actions.ts:51-470`).
- **Transport (BYOK vs managed).** `claudeProxyService.ts:62-72`: `proxy` = Copilot-routed Claude via Copilot CAPI (default); `native` = BYO Anthropic with `ANTHROPIC_API_KEY` or `CLAUDE_CODE_OAUTH_TOKEN`. Proxy mode strips the user's `ANTHROPIC_API_KEY` (`claudeSdkOptions.ts:387-395`); spend is `copilot_usage.total_nano_aiu` (`claudeProxyService.ts:74-76`). Third-party use of CAPI: [UNVERIFIED], no public API evidence; decision B7 keeps Copilot out of our backend.
- **Round limit.** `chat.agent.maxRequests` default 50 (`chat.shared.contribution.ts:3115-3121`; agents window default 1000). In `toolCallingLoop.ts:1446-1455`, at the limit autopilot extends by `round(limit*3/2)` up to 200 silently; otherwise `hitToolCallLimit` asks "Continue to iterate?" with `round(limit*1.5)` (`:1702-1705`). Adopted in B4.
- **GenUI.** MCP Apps host context `theme`, `styles.variables` (`--color-*` mapped to `--vscode-*`), `displayMode`, `locale`, `platform` (`mcpToolCallUI.ts:313-345`); per-resource CSP `default-src 'none'; script-src 'self' 'unsafe-inline' 'unsafe-eval' ...; connect-src 'self' ...; object-src 'none'` (`chatMcpAppModel.ts:545-556`).
- **Key files.** `agentHost/node/claude/claudeProxyService.ts:62-76` (transport, copy the two-transport idea), `contrib/chat/browser/chat.shared.contribution.ts:3115-3121` (limit setting, copy), `extensions/copilot/.../toolCallingLoop.ts:1446-1455,1693-1706` (soft stop, copy), `contrib/mcp/browser/mcpToolCallUI.ts:313-345` (host context, copy), `channels-chat/actions.ts:51-470` (event vocabulary, copy), `contrib/webview/browser/webviewElement.ts:436` (sandbox, avoid: it includes `allow-same-origin`), `chatMcpAppModel.ts:545-556` (CSP, adapt stricter).
- **Architecture map.** See section 5.2 (excerpt verbatim, shared with the IDE blueprint); not duplicated here.
- **Copy/adapt/avoid.** Copy the event vocabulary, Continue-at-limit UX and the host-context contract (theme variables + locale) (B4, B5, B14). Adapt the webview sandbox to `allow-scripts` only. Avoid the Marketplace (terms) and the Copilot proxy path.

### 3.x Validation items carried from tracks

| # | Item | Command / action | Source |
|---|---|---|---|
| V1 | Claude Desktop sets `maxTurns` anywhere? | search main bundle for `maxTurns:` callers | track-chat-b 1.3 |
| V2 | Desktop iOS live frame source | `strings` on the macOS `@ant/claude-native` binding | track-chat-b 1.6 |
| V3 | Desktop macOS signing path | `codesign -dvv /Applications/Claude.app` | track-chat-b 10.3 |
| V4 | Codex persistence engine | `grep -n rusqlite codex-rs/thread-store/Cargo.toml` | this section |
| V5 | Codex schema -> Swift codegen | `codex app-server generate-json-schema` then a Swift generator | track-chat-b 2.2 |
| V6 | Codex macOS signing | `grep -n 'codesign\|notar' .github/workflows/rust-release-provisioned-macos.yml` | track-chat-b 10.1 |
| V7 | OpenBot event names between turn/start and turn-completed | read `docs/architecture/events.md`, run with logging | track-chat-a 1.4 |
| V8 | OpenBot visual network egress | visual with `fetch("https://example.com")`, read console | track-chat-a 7.3 |
| V9 | Paperclip board chat live | `pnpm install && pnpm dev`, `curl -N -X POST localhost:3100/api/board/chat/stream ...` | track-chat-a 7.6 |
| V10 | Coucou host detection of Android Studio/Xcode | check `TERM_PROGRAM` values | track-chat-b 6 |
| V11 | Headless subscription CLI use (Coucou pattern) vs provider ToS | legal read, ADR 0007 open item | track-chat-b 7 |
| V12 | Copilot CAPI third-party use | read Copilot product terms | track-ide 5.2 |
| V13 | Neither OpenBot nor Paperclip was launched; UX claims from file names are [INFERENCE] | `pnpm dev` / OpenBot dev build | track-chat-a 0 |

### Sources used in this section

- `/home/lomartins/research/agent-studio/track-chat-a/REPORT.md` (sections 0-7), `shared/from-track-chat-a.md`
- `/home/lomartins/research/agent-studio/track-chat-b/REPORT.md` (sections 0-10, probes 8a/8b), `shared/from-track-chat-b.md`
- `/home/lomartins/research/agent-studio/track-ide/REPORT.md` sections 2, 3, 4.6, 5
- `/home/lomartins/research/agent-studio/synth/decisions.md` (B4-B7, B9, B12-B14, C4, C5, C8)
- License files fetched 2026-12-02 with `curl -sL https://raw.githubusercontent.com/<owner>/<repo>/<commit>/LICENSE | head -5` for nightly-labs/openbot, paperclipai/paperclip, openai/codex, Louis-CFM/coucou (+ `LICENSE-ASSETS.md`)
- https://code.claude.com/docs/en/desktop and `.../hooks` (as cited by track-chat-b, accessed 2026-12-02); https://learn.chatgpt.com/docs/app (accessed 2026-12-02 via track-chat-b)

### 3.7 Competitors: Continue, Open WebUI, LibreChat

Method: `git clone --depth 1` of each repo into `/home/lomartins/.hermes/cache/scratch/competitors/` on 2026-12-02, then `rg`/`grep` with the file:line citations below. Paths are relative to each clone root at the pinned SHA. No app was run; flows are static reads. No earlier track covered these three, so everything here is first-hand and carries confidence "medium" (single pass, no runtime). Note: the brief's `rg -niE` fails because `-E` is the encoding flag in ripgrep; the regex was run as `rg -ni '<regex>'` instead (`max_?(turns|iterations|steps|tool_?calls)|maxIterations|recursion_?limit`).

#### 3.7.0 Comparison table

| Dimension | Continue | Open WebUI | LibreChat |
|---|---|---|---|
| Repo @ SHA, date | continuedev/continue @ `5522c6f44ca0`, 2026-07-20 | open-webui/open-webui @ `926f826eaef6`, 2026-11-25 | danny-avila/LibreChat @ `bb99552a2527`, 2026-12-01 |
| Version | VS Code ext `1.3.40` (`extensions/vscode/package.json:5`) | `0.13.5` (`package.json:3`) | `v0.8.9` (`package.json:3`) |
| Main language | TypeScript (core, gui React, VS Code + IntelliJ + CLI) | Python (FastAPI, `backend/open_webui`) + Svelte (`src/lib`) | JavaScript/TypeScript (Node API, React client, `packages/*`) |
| License (first lines, verbatim) | `Apache License / Version 2.0, January 2004` (`LICENSE:1-2`) | `Open WebUI License` + BSD-3 text + clause 4 (below) | `MIT License / Copyright (c) 2026 LibreChat` (`LICENSE:1-3`) |
| Maintenance | last commit 2026-07-20 = 135 days before the clone; slowest of the three [INFERENCE: shallow clone, default branch only; validate `git log -1 --format=%cs` on a full clone] | commit 7 days old | commit 1 day old |
| Form factor | IDE extension + CLI (`extensions/{vscode,intellij,cli}`) | self-hosted web app (Docker) | self-hosted web app (Docker, Helm) |
| Persistence | JSON session files under `~/.continue/sessions` (`core/util/paths.ts:79-83`, `core/util/history.ts:32`) + SQLite for indexing/dev data (`core/indexing/refreshIndex.ts:5-6`, `core/data/devdataSqlite.ts:3-4`) | SQLAlchemy; default `sqlite:///{DATA_DIR}/webui.db` (`backend/open_webui/env.py:261`) | MongoDB via mongoose 8 (`packages/data-schemas/package.json:93`, `api/package.json:103`) |
| Agent-loop limit | none found: 0 regex hits in `core`, `gui/src`, `extensions/cli/src`, `packages` | `CHAT_RESPONSE_MAX_TOOL_CALL_ITERATIONS` default `1024` (`env.py:1086-1092`); check `middleware.py:5915` | `recursionLimit` default `50` in code (`packages/api/src/agents/config.ts:9`); admin cap `maxRecursionLimit`; per-agent override |
| Generated-UI sandbox | MCP Apps iframe `sandbox="allow-scripts allow-forms"` + CSP meta (`gui/src/pages/gui/ToolCallDiv/MCPAppRenderer.tsx:128-137,344`) | HTML artifacts iframe, sandbox built from user settings, default `allow-scripts allow-downloads ...` (`src/lib/components/chat/Artifacts.svelte:182-186`) | MCP app frames: `allow-scripts allow-forms` (`client/src/hooks/MCP/useAppBridge.ts:557`) and `allow-scripts allow-same-origin allow-forms` (`client/src/components/MCPUIResource/MCPAppFrame.tsx:85`) |
| Usage/cost tracking | telemetry service in CLI (`extensions/cli/src/telemetry/telemetryService.ts`); no billing ledger found | `models/analytics_sessions.py`, per-message usage in `models/chat_messages.py` [INFERENCE from file names; validate with `rg -n usage open-webui/backend/open_webui/models/chat_messages.py`] | token ledger `packages/data-schemas/src/methods/spendTokens.ts:47` (`spendTokens`, `tokenUsage{promptTokens,completionTokens}`) |
| MCP | yes, `core/context/mcp/MCPConnection.ts`; MCP Apps renderer | yes, `backend/open_webui/utils/mcp/client.py` | yes, `packages/api/src/mcp/` |
| i18n | no `i18next` in `gui/package.json` or `extensions/vscode/package.json` (grep count 0); no locale files found [INFERENCE] | `i18next-parser` (`package.json:24`), 65 locale dirs incl. `pt-BR` and `pt-PT` (`src/lib/i18n/locales/`) | `i18next ^26.3.4` (`client/package.json:85`), 48 locale dirs incl. `pt-BR` |
| Approval | per-tool policy `allowedWithoutPermission` / `allowedWithPermission` (`core/tools/definitions/ls.ts:36`, `codebaseTool.ts:29`, `policies/fileAccess.ts:19-25`) | none for tools in chat (server-side tools run as the user) [UNVERIFIED] | per-agent tool selection; no per-call approval found [UNVERIFIED] |

#### License: Open WebUI (verbatim, 2026-12-02)

`LICENSE:1-3`: `Open WebUI License` / `Copyright (c) 2023- Open WebUI Inc. [Created by Timothy Jaeryang Baek]` / `All rights reserved.` The body is BSD-3-Clause plus a fourth clause (`LICENSE:21-34`): licensees are "strictly prohibited from altering, removing, obscuring, or replacing any 'Open WebUI' branding" unless (i) at most 50 end users in a rolling 30-day period, (ii) prior written permission, or (iii) an enterprise license. `LICENSE_NOTICE:3-7` splits history: MIT before commit `a76068d6`, BSD-3 up to `60d84a3a`, Open WebUI License after. Consequence for us: do not copy code from Open WebUI after `60d84a3a`; ideas only. The license is no longer OSI open source (it adds a branding restriction) [INFERENCE: legal characterization; counsel to confirm].

#### 3.7.1 Continue

- UX: IDE-first assistant (chat, edit, autocomplete, agent mode) inside VS Code/IntelliJ, with a React GUI (`gui/src`) and a headless CLI (`extensions/cli`).
- System design: monorepo `core` (shared engine), `gui`, `extensions/{vscode,intellij,cli}`, `packages/{config-yaml,llm-info,openai-adapters,fetch,terminal-security,continue-sdk}`. Sessions are JSON files plus a `sessions.json` index (`core/util/history.ts:32-37`).
- Agent architecture: tools carry `defaultToolPolicy` (`core/tools/definitions/*.ts`); file access outside the workspace upgrades to `allowedWithPermission` (`core/tools/policies/fileAccess.ts:19-25`). The loop is driven through `streamChat` (`core/llm/streamChat.ts:96-122`) and the GUI thunks; no round counter exists (regex 0 hits) [INFERENCE: a cap may live in a server/hub path not cloned; validate: `rg -n 'toolCalls.length|maxTool' continue/gui/src/redux`].
- GenUI: renders MCP Apps (`ui://`) in an iframe with `allow-scripts allow-forms` only; code comment at `MCPAppRenderer.tsx:129-132`: "Do NOT add 'allow-same-origin' together with 'allow-scripts'". CSP meta is generated from server-declared domains; the default source list includes `'unsafe-inline' 'unsafe-eval' blob: data:` (`MCPAppRenderer.tsx:38-45`), so isolation rests on the sandbox, same as VS Code (track-ide 5.4, `chatMcpAppModel.ts:545-556`).
- Copy/adapt/avoid: copy the tool-policy enum and the "outside workspace = ask" rule (decisions B6); copy the sandbox comment as a test name; avoid relying on it for round limits (none).

#### 3.7.2 Open WebUI

- UX: ChatGPT-style web app with model selector, artifacts panel, admin console, workspace skills/functions.
- System design: FastAPI backend (`backend/open_webui`), Svelte frontend (`src/lib`), SQLAlchemy with SQLite default (`env.py:261`), i18next with 65 locales (`package.json:24`).
- Agent architecture: native tool calling loop in `utils/middleware.py`; the iteration guard at `middleware.py:5862-5863` reads `request.state.max_tool_call_iterations` else `CHAT_RESPONSE_MAX_TOOL_CALL_ITERATIONS`; at `middleware.py:5915` it sets `round_error = 'Tool-call iteration limit reached.'`. Default 1024 (`env.py:1092`), so effectively unlimited. Sub-agents get their own admin knob `SUBAGENTS_MAX_ITERATIONS` (`config.py:2111`, `utils/subagents.py:589-598,788`, `routers/configs.py:76`). A filter example caps conversation turns with `max_turns` valves (`src/lib/components/admin/Functions/FunctionEditor.svelte:140-176`; template code, not core).
- GenUI: HTML artifacts and code previews in iframes whose sandbox string is assembled from user settings (`Artifacts.svelte:182-186`: `allow-scripts` and `allow-downloads` default true via `?? true`; further flags follow the same pattern). `SkillFiles.svelte:696` uses `sandbox=""`. Backend CSP header is configurable (`utils/security_headers.py:131-138`).
- Copy/adapt/avoid: copy the two-level limit (global default + sub-agent override) as our admin ceiling; avoid a 1024 default and user-toggleable sandbox flags; avoid the license.

#### 3.7.3 LibreChat

- UX: multi-provider chat web app with agents, artifacts, MCP, memory, shared links, scheduled runs.
- System design: Node API (`api/`), React client (`client/`), shared packages (`packages/{api,data-schemas,client}`), MongoDB (mongoose), optional Redis, Helm chart `helm/`.
- Agent architecture: graph runtime with a step budget. `resolveRecursionLimit` (`packages/api/src/agents/config.ts:75-91`) resolves, lowest to highest: YAML `recursionLimit` or built-in `DEFAULT_RECURSION_LIMIT = 50` (`config.ts:9`), per-agent `recursion_limit` (`client/src/common/agents-types.ts:73`, schema `packages/data-schemas/src/schema/agent.ts:51`), then capped by YAML `maxRecursionLimit`. [Conflict resolved: the YAML example comment says "defaults to 25" (`librechat.example.yaml:915,919`); the code constant is 50, code wins; the comment is [SUPERSEDED].] The graph reports exhaustion (`api/server/controllers/agents/client.js:697`, "graph exhausted its per-turn step budget"). Also: abort a run when one streamed tool call's arguments exceed 64 KiB (comment text in `librechat.example.yaml` after line 920: "Defaults to 65536 (64 KiB); 0 disables"; the YAML key name was not read, [UNVERIFIED]).
- GenUI: MCP app frames; two sandbox strings exist: `allow-scripts allow-forms` (`useAppBridge.ts:557`) and `allow-scripts allow-same-origin allow-forms` (`MCPAppFrame.tsx:85`). The second combination is the unsafe pair Continue's comment warns about [INFERENCE: depends on whether the frame is cross-origin; validate by loading a frame and reading `window.parent.document` from it].
- Usage: `spendTokens` records prompt/completion tokens per message (`packages/data-schemas/src/methods/spendTokens.ts:25-47`): a per-message token ledger with balance, closest to our `usage_events`.
- Copy/adapt/avoid: copy the three-level limit resolution (default < per-agent < admin ceiling), matching decisions B4 override precedence; copy `spendTokens` shape idea; avoid same-origin frames; avoid a doc default that disagrees with code (add a test that reads the documented default).

#### 3.7.4 What this changes in our decisions

- B4 stays: a counter default 25 is stricter than LibreChat (50) and Open WebUI (1024); Continue has none.
- B14 stays: three of three products render MCP Apps or HTML in `allow-scripts` iframes; only LibreChat has a same-origin variant. Our WKWebView rule (no same-origin, CSP `default-src 'none'`) is stricter than all three.
- B12: pt-BR exists in Open WebUI and LibreChat locale lists; Continue has no i18n library found.
- Not adopted: any code (Open WebUI license; Continue/LibreChat are permissive but are TS/Python, not Swift).

#### Validation items

1. Continue round cap: `rg -n 'toolCalls|maxTool' continue/gui/src/redux continue/extensions/cli/src` on a full clone.
2. Open WebUI usage ledger: `rg -n 'usage' open-webui/backend/open_webui/models/chat_messages.py`.
3. LibreChat tool-arg byte cap key name: `sed -n 920,926p LibreChat/librechat.example.yaml`.
4. Frame origin of LibreChat `MCPAppFrame`: load a frame and run `window.parent.document` from it.
5. Open WebUI license counsel review before any reuse of post-`60d84a3a` code.

### Sources used in this section

- `/home/lomartins/.hermes/cache/scratch/competitors/{continue,open-webui,LibreChat}` shallow clones, HEAD SHAs and dates above, command log in this section (accessed 2026-12-02).
- Local files cited inline by `path:line` relative to each clone root.

## 4. Unified business model plus plan table

Data date: 2026-12-02 (all vendor pages accessed that day, per track-business section 9a). Confidence: Anthropic and GitHub price rows = high (live-verified); OpenAI API rows = low (not mapped); legal readings = medium (quoted clauses, no counsel review). Decision source: `synth/decisions.md` B7, B10, B11, C1-C3, C7, C8.

### 4.1 Provider plan map

| Vendor | Plan | Price (list, USD) | Seats / minimum | Usage limits | SSO | Audit | Retention / training | Compliance | Source (accessed 2026-12-02) |
|---|---|---|---|---|---|---|---|---|---|
| Anthropic | Pro | $17 annual / $20 monthly | individual | dynamic 5-hour and weekly caps | no | no | consumer terms [UNVERIFIED] | none stated | claude.com/pricing (S1) |
| Anthropic | Max | $100 | individual | 5x Pro; $100/mo API credits | no | no | [UNVERIFIED] | none | S1 |
| Anthropic | Ultra | $200 | individual | no 5-hour limit, 10x Pro weekly | no | no | [UNVERIFIED] | none | S1 |
| Anthropic | Team standard | $20 annual / $25 monthly | 2 to 150 | more than Pro; up to $500/mo pooled API credits | listed on plan page [C7; SUPERSEDED: "no SSO on Team" from the S1 matrix, which describes Individual columns] | [UNVERIFIED] | no training by default | none stated | claude.com/pricing/team (V1) |
| Anthropic | Team premium | $100 annual / $125 monthly | per seat, mixable | 5x standard | as Team | [UNVERIFIED] | as Team | none | V1 |
| Anthropic | Enterprise | $20/seat/mo + usage at API rates, billed annually | 20-seat minimum | spend limits per user and org | SSO + SCIM | audit logs + Compliance API | retention controls | Compliance API | claude.com/pricing/enterprise (V2) |
| Anthropic | API | Sonnet 5.5 $2 in / $10 out; Opus 5.5 $4 / $20; Haiku 5.5 $0.10 / $0.50; Fable 5.2 $8 / $40 per MTok | metered | rate limits per tier | n/a | n/a | zero-retention by contract [UNVERIFIED] | n/a | platform.claude.com/docs/en/about-claude/pricing (S4/V3) |
| OpenAI | Plus | $20/mo | individual | expanded messages, Codex | no | no | consumer terms | none | S8 |
| OpenAI | Pro | from $100/mo | individual, 3 tiers | up to $500/mo API credits | no | no | [UNVERIFIED] | none | S8 |
| OpenAI | Business standard | $20 annual / $25 monthly | 2 to 200 | up to $500/mo API credits per workspace | SAML SSO, MFA | [UNVERIFIED] | no training by default | none stated | chatgpt.com/business/pricing (V4) |
| OpenAI | Business premium | $100 annual / $125 monthly | per seat | higher usage | as Business | [UNVERIFIED] | as Business | none | V4 |
| OpenAI | Enterprise | quote | per seat | custom | SCIM, EKM, RBAC | user analytics | custom retention | domain verification | S9 |
| OpenAI | API | per token; row-to-model mapping [UNVERIFIED] | metered | tiered | n/a | n/a | [UNVERIFIED] | n/a | openai.com/business/pricing/#api (V6) |
| GitHub | Copilot Pro | $10/mo | individual | 1,000 credits | no | no | per GitHub terms | none | docs.github.com/en/copilot/get-started/plans (V5) |
| GitHub | Copilot Pro+ | $39/mo | individual | 3,900 credits | no | audit logs [UNVERIFIED: S14 lists, S13 does not] | as above | none | V5 |
| GitHub | Copilot Max | $100/mo | individual | 10,000 credits | no | no | as above | none | V5 |
| GitHub | Copilot Business | $19 per granted seat/mo | per seat | 1,900 credits/user/mo | via GitHub org | yes (S13) | policy controls | none stated | V5 |
| GitHub | Copilot Enterprise | $39 per granted seat/mo | per seat | 3,900 credits/user/mo | via GitHub enterprise | yes | enterprise controls | none stated | V5 |

Notes: headline "unlimited" or usage-based allowances are dynamic; no quota design uses them (track-business section 2 note). Extra Copilot credits cost $0.01 each (V5). Anthropic prior-generation rows (Sonnet 5, Opus 5 at $5/$25) are [SUPERSEDED] for new work (C3).

### 4.2 Per seat vs per token vs credits; resale; BYOK vs managed

- Per seat: predictable, cross-subsidises heavy users. Claude Team, ChatGPT Business and Copilot Business sit at $19-$25 for a standard seat; premium seats $100-$125 (track-business section 1).
- Per token: exact; our meter must mirror it. Credits: pooled and expiring each cycle (OpenAI API credits, S9 footnote) which makes overage explainable.
- Resale margin: provider list price plus a fee is the usual shape; any figure is [INFERENCE] until a partner contract states it.
- BYOK: the provider bills the user; we bill a platform fee; lowest legal exposure; we still need admin-visible usage, so a shadow meter reads usage from our own ledger (track-cost 11).
- Managed key: we hold the key and bill tokens; highest exposure (Anthropic commercial terms D.4, OpenAI business terms 3.1, section 4.7). Gate: written partner agreement.
- Build order (B11): shadow meter first; it is a strict subset of a billing meter.

### 4.3 Our plans (decisions B7, exact)

| | Starter | Team | Enterprise |
|---|---|---|---|
| Price | $19/seat/month | $39/seat/month annual; $45 monthly | from $79/seat/month, annual |
| Seats | 1 to 5 | 2 to 50 | 20-seat minimum |
| Keys | BYOK only | BYOK at launch; managed pool only after the partner gate ($12/seat/month pooled credit at provider list price when open) | BYOK mandatory; negotiated pool not offered before the gate |
| Overage | none; provider bills the user; platform shows estimates | managed only: list + 15 %; alerts at 75/90/100 % of pool; hard stop at admin cap | contractual; limits per user, workspace, org |
| Admin | none | per-user limit, model allowlist, economy-mode toggle | SAML SSO, SCIM, RBAC, retention 0-365 days, SIEM export |
| Audit | 30 days usage events | 90 days, CSV export | 365 days audit |
| SSO | no | Google or Microsoft OIDC | SAML |
| Support | community, email | email | contract |

Seat = one named human with login; service accounts are not seats; viewers without model calls are free [INFERENCE]. SOC 2 is not claimed [UNVERIFIED]. Data residency follows the customer's provider region keys [UNVERIFIED per provider].

### 4.4 Routing, fallback, overage

1. Classify with a cheap model; rule-set fallback if the classifier fails.
2. Default tier: Haiku 5.5 for short edits and lookup, Sonnet 5.5 for most coding.
3. Escalate to Opus 5.5 when classifier confidence < 0.7 or the task touches more than 3 files [INFERENCE; tune with track-cost benchmarks].
4. Fable runs only on explicit user request (B9).
5. Fallback: on 429 or 5xx retry the same model once with backoff, then the next provider in workspace order. Both attempts are logged; the second row has `fallback = 1`.
6. Overage: at 90 % of the pool switch the workspace to economy mode and show a banner; at 100 % pause premium tiers and ask the admin to raise the cap.
7. Economy mode (B10): pins the router to the cheap tier, shows `usedPercent`, `resetsAt` and live cost per message, disables Opus-class unless overridden.

### 4.5 Corrected worked example

Workload per seat per month: 2.0M input tokens, 70 % cache hit, 0.4M output. Split: 1.4M cache read, 0.6M uncached input. Assumption [INFERENCE]: the 0.6M uncached input is written to cache once at the 5-minute tier (1.25x input price, C2). Multipliers: cache read 0.05x for Sonnet 5.5 and Opus 5.5 (C1); Haiku 5.5 read $0.01 on $0.10 = 0.1x per the price table; Fable 5.2 read 0.025x = $0.20 on $8 (C1). Prices from `packages/agent/Sources/AgentKit/Resources/price-table.json` version `2026-12-02` (reference only).

| Model | Uncached + write (0.6M x in x 1.25) | Cache read (1.4M) | Output (0.4M) | Total |
|---|---|---|---|---|
| Haiku 5.5 | 0.6 x $0.10 x 1.25 = $0.075 | 1.4 x $0.01 = $0.014 | 0.4 x $0.50 = $0.20 | **$0.289** |
| Sonnet 5.5 | 0.6 x $2 x 1.25 = $1.50 | 1.4 x $0.10 = $0.14 | 0.4 x $10 = $4.00 | **$5.64** |
| Opus 5.5 | 0.6 x $4 x 1.25 = $3.00 | 1.4 x $0.20 = $0.28 | 0.4 x $20 = $8.00 | **$11.28** |
| Fable 5.2 | 0.6 x $8 x 1.25 = $6.00 | 1.4 x $0.20 = $0.28 | 0.4 x $40 = $16.00 | **$22.28** |

Superseded figures (quoted): "Sonnet 5.5 ... total $5.34", "Opus 5.5 ... $10.68", "Haiku 5.5: $0.27", "Fable 5.2 ... $21.08" (track-business section 5) [SUPERSEDED: they omit the cache-write premium, C2]. "Earlier cost example (Sonnet 5, $5.48)" is [SUPERSEDED] by 5.5 prices. The first 5.5 table used 0.1x for cache read [SUPERSEDED] by 0.05x (C1).

Margin check: at Team $39/seat, Sonnet 5.5 provider cost $5.64 is 14 % of seat price; Opus 5.5 $11.28 is 29 %; Fable $22.28 is 57 % [INFERENCE: arithmetic on the list prices above]. These are BYOK costs the customer pays the provider, not our cost; they matter once a managed pool exists ($12/seat pooled credit covers ~2.1 Sonnet-equivalent workloads, 1.06 Opus).

### 4.6 Billing, per-workspace metering, reports, audit

Money is int64 micro-USD with a versioned price table (C8; `MicroUSD` in `packages/agent/Sources/AgentKit/Money.swift`). `usage_events` (ADR 0002, 0007; Swift type `UsageEvent` in `UsageEvent.swift`):

```
usage_events(id TEXT PK, thread_id, turn_id, workspace_id, user_id, provider, model,
  input_uncached INTEGER, input_cached_read INTEGER, input_cache_write INTEGER, output INTEGER,
  cost_micro INTEGER NOT NULL, price_table_version TEXT NOT NULL,
  usage_kind TEXT NOT NULL,         -- main | classifier | compaction | ...
  fallback INTEGER NOT NULL DEFAULT 0, price_known INTEGER NOT NULL DEFAULT 1,
  occurred_at_ms INTEGER NOT NULL)
audit_events(id TEXT PK, workspace_id, actor, action, before_json, after_json, ip, occurred_at_ms,
  prev_hash TEXT, hash TEXT)       -- hash chain per workspace [INFERENCE: design choice]
```
`workspace_id`, `user_id`, `provider` and the three input buckets are added to the SQLite table; `UsageEvent` today carries `thread_id`, `turn_id`, `usage` and `usage_kind`, and workspace/user are resolved by joining `threads` [INFERENCE; validate by reading `Usage.swift` and ADR 0002 schema]. Cached and uncached input are stored separately and never collapsed (B11). Provider-reported `costUsd` is trusted only when `costBasis` is known and not "managed" (`UsageEvent.resolveCost`; OpenBot `usage-collection.ts:82`). Device streaming never writes a usage event (B5).

- Billing cycle: monthly. Invoice = seats x price + pool overage + managed usage at list + margin (only when the gate is open). The UI shows a running estimate before each run (`CostEstimator`).
- Reconcile against provider totals at month end (B11); a delta above 2 % opens an incident [INFERENCE: threshold to tune].
- Reports: per workspace per day, per model, per user; cost per message, session and tool call.
- Admin controls: caps for org/workspace/user, model allowlist, economy default, key-rotation reminder at 90 days, audit trail of role, key, cap, allowlist and export changes.
- Quotas (B12): per-user daily tokens with hard stop; per-workspace pool warn 80 %, hard stop 100 % (Paperclip `budgets.ts:99-103`); plan alerts at 75/90/100 % for the managed pool.
- Billing provider (invoices, seats, taxes): [INFERENCE] a hosted subscription-billing service is required; none selected. Validation: compare Stripe Billing's metered-usage docs (https://docs.stripe.com/billing/subscriptions/usage-based) against seat + pool lines before M3 step 9.

### 4.7 Risks

- Anthropic commercial terms D.4: "no reselling the Services 'except as expressly approved by Anthropic'" (S6, https://www.anthropic.com/legal/commercial-terms). Action: no managed Claude pool before written approval.
- OpenAI business terms 3.1: no sharing or reselling access to the Account (S11, https://openai.com/policies/business-terms/). Same action.
- Copilot is not a backend: product terms page has no resale/BYOK clause in the extract, the docs.github.com terms URL returned 404 (V7); VS Code's own Copilot-routed Claude transport is Copilot-internal (`claudeProxyService.ts:62-72`, track-ide). Excluded from BYOK at launch (B7).
- Headless use of a user's own `claude`/`codex` CLI subscription (Coucou `CLIRelay.swift:130-178`) is an open legal item; consumer-plan use through third-party apps is [UNVERIFIED]; do not design around it. Validation: read current Anthropic consumer terms and OpenAI terms for "automated" access, counsel sign-off.
- Privacy: Claude Fable 5/5.1/5.2 via Copilot has default Anthropic retention for safety classifiers unless opted out (Copilot terms page, V7). Fable stays explicit-request only (B9).
- Data residency and SOC 2: [UNVERIFIED]; not claimed in sales material.
- Price drift: price table is versioned; re-check monthly (`curl -s https://platform.claude.com/docs/en/about-claude/pricing`).

### Conflicts resolved in this section

- C1: cache read 0.05x on 5.5 Sonnet/Opus. Loser quoted: "0.1x for 5.5 rows" [SUPERSEDED].
- C2: cache write 1.25x / 2x. Loser: worked example that ignored cache write [SUPERSEDED] (figures quoted in 4.5).
- C3: Opus 5.5 $4/$20. Loser: "Gen-5 Opus $5 / $25" [SUPERSEDED].
- C7: Team SSO listed. Loser: "no SSO on Team" [SUPERSEDED].
- C8: micro-USD storage. Loser: "integer cents as storage unit" (Paperclip) [SUPERSEDED].

### Sources used in this section

- `/home/lomartins/research/agent-studio/track-business/REPORT.md` sections 1-9a, `sources.md` S1-S18
- `/home/lomartins/research/agent-studio/track-cost/REPORT.md` sections 5.1, 5.2, 11
- `/home/lomartins/research/agent-studio/track-chat-b/REPORT.md` (Coucou `CLIRelay.swift:130-178`, BYOK facts)
- `/home/lomartins/research/agent-studio/track-ide/REPORT.md` (`claudeProxyService.ts:62-72`)
- `kmp-ai-studio/packages/agent/Sources/AgentKit/{Money,UsageEvent,PriceTable,CostEstimator}.swift`, `Resources/price-table.json`
- URLs accessed 2026-12-02: claude.com/pricing, claude.com/pricing/team, claude.com/pricing/enterprise, platform.claude.com/docs/en/about-claude/pricing, chatgpt.com/business/pricing, docs.github.com/en/copilot/get-started/plans, anthropic.com/legal/commercial-terms, openai.com/policies/business-terms

## 5. KMP IDE blueprint

Scope: what VS Code, Android Studio and Xcode do for a Kotlin Multiplatform (KMP) developer, and the smallest UX our macOS-native product needs. Pins: microsoft/vscode `045ab5fb232207890aef9104ebbb8a0efd271da1` (1.150.0, MIT), Kotlin/kotlin-lsp `012a02c980e041122f422a1cbb54b7b828fc89c9` (Alpha, repo Apache-2.0, server partly closed), 2026-12-02. Confidence: VS Code = high (code read, one `vsce` probe); kotlin-lsp = medium (probe stopped at EULA); Android Studio and Xcode = medium (helper-sourced fact sheets, `track-ide/notes/*.md`); no macOS or Xcode on the research host, so every Xcode/iOS runtime claim is [INFERENCE]. Decision: ADR 0012, no embedded editor.

### 5.1 VS Code in depth (one row per subsystem)

All paths in microsoft/vscode @ `045ab5fb`.

| Subsystem | Evidence (file:line) | What it does | Verdict for us |
|---|---|---|---|
| Layout parts | `src/vs/workbench/services/layout/browser/layoutService.ts:21-32` (11 `Parts`), `browser/layout.ts:188,104`, `browser/workbench.ts:66,172,300,352`, toggles `workbench.contribution.ts:610,622,668` | 11 named parts (titlebar, banner, activitybar, sidebar, panel, auxiliarybar, sessions, customViewGrid, chat, editor, statusbar); startup = services, then parts, then restore | Copy vocabulary; our shell needs 5 regions (sidebar, chat/editor, panel, device pane, status bar). Persist sizes per workspace |
| Command palette | `contrib/quickaccess/browser/commandsQuickAccess.ts:45` | `>` prefixed quick access listing registered commands | Copy: Cmd+Shift+P with fuzzy filter over registered `Command` values |
| Settings and keybindings | `platform/keybinding/common/keybindingResolver.ts:43`; `platform/configuration/common/configurationRegistry.ts:24,193` | chords resolved against context keys (`when` clauses); settings schema registry with scopes | Copy `when`-context idea; map scopes to user/workspace/session for round limit (ADR 0003) |
| Extensions API: activation | `workbench/api/common/extHostExtensionActivator.ts:166,217` (`activateByEvent`); kotlin-vscode `activationEvents`: `onCommand:jetbrains.activateLsp`, `onLanguage:kotlin`, `workspaceContains:{,*/}{build,settings}.gradle{,.kts}`, `workspaceContains:{,*/}pom.xml` | lazy activation by event string | Copy lazy activation for tools/adapters; no plugin API in MVP |
| Contribution points | `workbench/services/extensions/common/extensionsRegistry.ts`; 58 `registerExtensionPoint` sites (`rg -c`); `debugSchemas.ts:19`, `languageModelToolsContribution.ts:42` | manifests declare commands, debuggers, taskDefinitions | Avoid in MVP; static Swift registries |
| Extension host process | `services/extensions/common/extensionHostKind.ts:10-11` (LocalProcess=1, LocalWebWorker=2, Remote) | extension code outside UI process | Adapt: agent tools and device adapters run as child processes |
| Public API | `src/vscode-dts/vscode.d.ts` (21,518 lines): `createWebviewPanel:11547`, `registerWebviewViewProvider:11752`, `createTerminal:11665`, `registerTaskProvider:9359`, `createSourceControl:16954`, `registerDebugAdapterDescriptorFactory:17652` | public surface | Reference only |
| LSP | none embedded; extensions use npm `vscode-languageclient` 12.0.0 (`npm view`, 2026-12-02); kotlin-lsp exposes `--stdio`, `--socket=127.0.0.1:9999`, `--unix-socket` (probe F15) | out-of-process JSON-RPC | Adapt later (post-MVP optional, user-installed) |
| DAP | `contrib/debug/node/debugAdapter.ts:113-119` (Content-Length framing), `:286-290` (`cp.fork`); `contrib/debug/common/debugProtocol.d.ts` (2492 lines); `@vscode/debugadapter` 1.68.0 | adapters are child processes speaking framed JSON | Adapt: own DAP client in Swift, JVM only, later milestone |
| Terminal | `platform/terminal/node/terminalProcess.ts:23` (node-pty), `ptyHostService.ts:34`; `package.json:153-155,168` (xterm 6.1.0-beta, node-pty 1.2.0-beta) | pty in separate host process, xterm in renderer | Adapt: `forkpty` + SwiftTerm [INFERENCE; validate by building the SwiftTerm sample] |
| Tasks | `contrib/tasks/common/taskDefinitionRegistry.ts:110`; kotlin-vscode task type `intellij_build` | extension-contributed task types with problem matchers | Adapt: Run Android / Run iOS = tasks with output parsing |
| SCM API | `vscode.d.ts:16954`; built-in `extensions/git` | source-control providers | Avoid; shell out to `git status --porcelain=v2` |
| Webviews | `contrib/webview/browser/webviewElement.ts:436`; `pre/index.html:7-8,1079-1087`; product.json:39 `https://{{uuid}}.vscode-cdn.net/...` | double iframe, CSP `default-src 'none'` | Adapt stricter (below) |
| Settings sync | `platform/userDataSync/common/userDataSync.ts:181` (`ALL_SYNC_RESOURCES`), `userDataSyncService.ts:64` | typed resources with merge logic | Avoid in MVP |
| Remote | `services/extensions/...` host kinds; `src/vs/server` (33 files); `cli/src/commands/args.rs:167-168` `code tunnel` | remote host, SSH, tunnels | Avoid; local macOS only. Builders over SSH are post-MVP |
| Marketplace / VSIX | Code-OSS `product.json` has no `extensionsGallery` (F06); Marketplace terms limit use to Visual Studio family (F23); install-from-VSIX documented at https://code.visualstudio.com/docs/editor/extension-marketplace (2026-12-02) | gallery and sideload | Avoid the Marketplace (ADR 0012). Open VSX terms [UNVERIFIED] |

Webview sandbox strings, verbatim:
```
webviewElement.ts:436   element.sandbox.add('allow-scripts', 'allow-same-origin', 'allow-forms', 'allow-pointer-lock', 'allow-downloads');
pre/index.html:1079     const sandboxRules = new Set(['allow-same-origin', 'allow-pointer-lock']);
pre/index.html:1080-1087 if (options.allowScripts) { sandboxRules.add('allow-scripts'); sandboxRules.add('allow-downloads'); }
                         if (options.allowForms) { sandboxRules.add('allow-forms'); }
pre/index.html:7-8      Content-Security-Policy: default-src 'none'; script-src 'sha256-97WX...' 'self'; frame-src 'self'; style-src 'unsafe-inline';
```
Reading: the outer frame has `allow-same-origin` to host an inner frame on a unique CDN origin; the content frame gets scripts only when `enableScripts`. For us: `allow-scripts` only, no same-origin (ADR 0004).

Measured packaging probe (real run, track-ide 4.12): `npx -y @vscode/vsce package --allow-missing-repository --skip-license` on helloworld-sample, `@vscode/vsce 4.1.1`: first run `ERROR  It's not allowed to use the 'vscode-samples' publisher.`; after `publisher=kmpstudio-probe`: `DONE  Packaged: helloworld-sample-0.0.1.vsix (13 files, 659.6 KB)`, 2.78 s real.

### 5.2 VS Code architecture map (verbatim excerpt, 31 lines)

```
src/vs/
  base/ (513 ts)   code/ (22 ts)   editor/ (918 ts)   platform/ (3879 ts)   server/ (33 ts)
  sessions/ (800 ts)   workbench/ (6077 ts)
src/vs/workbench/
  api/ (386 ts)  browser/ (169 ts)  common/ (42 ts)  contrib/ (4499 ts)  electron-browser/ (10 ts)  services/ (742 ts)
src/vs/workbench/browser/parts/
  activitybar/ (2)  auxiliarybar/ (2)  banner/ (1)  chat/ (1)  dialogs/ (3)  editor/ (56)  notifications/ (10)
  panel/ (2)  partGrid/ (7)  sessions/ (13)  sidebar/ (2)  statusbar/ (4)  titlebar/ (7)  views/ (9)
Top cross-layer imports (8369 non-test .ts files):
14698 workbench/contrib -> base         13520 workbench/contrib -> platform
 4978 platform -> base                   2935 workbench/contrib -> workbench/services
 2498 workbench/contrib -> editor        2266 workbench/services -> platform
 2012 editor -> base                     1952 workbench/services -> base
 1879 sessions -> platform               1657 workbench/contrib -> nls
 1657 sessions -> workbench/contrib      1597 sessions -> base
 1253 workbench/contrib -> workbench/common   1125 workbench/browser -> base
Most imported modules: 3648 vs/base/common/lifecycle | 2675 vs/nls | 2441 vs/base/common/uri
 2216 vs/platform/instantiation/common/instantiation | 1977 vs/base/common/event | 1323 vs/platform/log/common/log
```
(Condensed to fit; full lists in `track-ide/REPORT.md` section 2.) Entries: `src/main.ts`, `src/cli.ts`, `src/bootstrap-fork.ts`, `src/bootstrap-server.ts`, Rust `cli/`. Build/packaging: `package.json:7` runtime electron; CI `.github/workflows/pr-darwin-test.yml`, `build/azure-pipelines/darwin/product-build-darwin-cli.yml:161` (ESRP signing). Layering rule to mirror: platform services have no UI imports; contrib depends on services, never on each other. Mapping: `packages/agent`, `packages/devices` = platform; `packages/genui` = contrib-like; `apps/macos` = workbench.

### 5.3 Android Studio with a KMP lens (helper sheet, medium confidence)

Stable "Rabbit 2 | 2026.2.2", AGP 9.5.3; KMP plugin build `262.10968.206-AS` (2026-11-30) (`notes/android-studio-factsheet.md`).
- New project: KMP option from the JetBrains plugin (modules `androidApp`, `desktopApp`, `iosApp`, `shared`, `webApp`); Google's "Kotlin Multiplatform Shared Module" template adds KMP to an existing project (AGP 8.8.0+).
- Run/Debug: plugin generates per-target run configurations that "only trigger builds for the corresponding targets"; iOS simulator through Device Hub; physical iOS needs a Team ID.
- Device Manager: AVD create/launch, Wi-Fi pairing (Android 11+), Running Devices mirroring.
- Logcat query keys: `tag`, `package`, `process`, `message`, `level`, `age`, `line`, `name`, `is:crash`, `is:stacktrace`; `package:mine`; regex `tag~:` (https://developer.android.com/studio/debug/logcat, 2026-12-02). Buffer size and default filter: no numeric limit documented [UNVERIFIED]. Logcat is Android-only; no iOS log equivalent verified [UNVERIFIED].
- Debugger: line/method/field/exception/conditional/logging breakpoints; Attach to process (Java, Native LLDB, Dual).
- Gradle sync: JDK from `gradleJvm` in `.idea/gradle.xml`; sync-time numbers not documented [UNVERIFIED].
- Compose Preview: `@Preview` in `commonMain` from CMP 1.10.0; Hot Reload desktop JVM only.
- Verdict: Android Studio is the reference for KMP and stays the "Open in" target for debugging.

### 5.4 Xcode with a KMP lens (helper sheet, medium confidence, all runtime claims [INFERENCE])

- Xcode 27.2 is the latest non-beta by inference; requires macOS Tahoe 26.6. Simulators managed in Device Hub; CLI is `xcrun simctl`, physical devices `devicectl`.
- KMP integration: Run Script phase `./gradlew :<module>:embedAndSignAppleFrameworkForXcode`; "Based on dependency analysis" off; phase before Compile Sources; User Script Sandboxing off; IDE sets `OVERRIDE_KOTLIN_BUILD_IDE_SUPPORTED=YES`. Swift Export Beta (Kotlin 2.5.0+), SPM import Alpha.
- Signing: automatic with a team; paid program $99/yr (https://developer.apple.com/programs); simulator signing [UNVERIFIED].
- Legal: Xcode SLA (EA2002) "AUTHORIZED ONLY FOR EXECUTION ON AN APPLE-BRANDED PRODUCT RUNNING MACOS"; section 2.7 forbids non-Apple hardware. iOS build/run needs a real Mac; macOS-in-VM [UNVERIFIED].
- Validate on a Mac: `xcrun simctl help io`; `xcrun simctl list devices available -j`.
- JetBrains discontinued Swift IDE support in the KMP plugin (blog 2026-10-05, F18): iOS side stays in Xcode.

### 5.5 KMP 90 % workflow, VS Code flow, gaps

[INFERENCE] (no telemetry source; validate by interviewing 5 KMP developers or reading the JetBrains Developer Ecosystem survey): edit `commonMain`; run Android; run iOS; read logs; set a JVM/Android breakpoint; look at a Compose UI; fix Gradle/Xcode build errors. Everything else is rare.

VS Code KMP flow today: install `jetbrains.kotlin-server` (kotlin-lsp, Alpha). Debuggers `intellij_jvm`, `intellij_debugger` (deprecated), `intellij_gradle`; JVM only, no Kotlin/Native or iOS debug type (F08). Standalone server: 375,052,873 bytes packed, 1.2 GB unpacked; `./bin/intellij-server --version` returned `271.3588.0-EAP`; `--show-eula` returned `Bundle is malformed: EULA.txt is missing.`; `--eula=<hash>` required (probe, 2026-12-02). We did not accept the EULA, so the LSP trace stops there.

Conflict F09 (KMP support): README/RELEASES at the pinned commit list KMP Gradle import (`RELEASES.md:124`, LSP-1904, LSP-2237; `:351` AGP ClassCastException fix; `:550` Android import LSP-842). Marketplace page (2026-12-02) says "Support for Kotlin Multiplatform (KMP) projects is coming in the future releases." Repo wins (C6); the Marketplace sentence is [SUPERSEDED]. Practical KMP quality [UNVERIFIED]; validate: `./bin/intellij-server --stdio --eula=<hash>` on a project from https://kmp.jetbrains.com, send `initialize`, then `textDocument/hover` in `iosMain`.

Does VS Code KMP tooling shell out to gradle/emulator/simctl? (question from track-devices) Answer: no evidence it does. `rg -c -i "simctl|\badb\b|xcodebuild|gradlew|xcrun"` over the kotlin-lsp clone returned no matches; `rg -l simctl src extensions` over the vscode clone returned none. The only task type is `intellij_build` (via the LSP's own Gradle import). Gradle is driven inside the closed server [INFERENCE]. Run-on-device is therefore manual in VS Code. Validation: run the server with `--stdio` and trace spawned processes with `dtruss`/`strace -f`.

Gap table (VS Code + kotlin-lsp vs Android Studio + KMP plugin):

| Capability | VS Code + kotlin-lsp | Android Studio + KMP plugin |
|---|---|---|
| Kotlin completion/diagnostics in `commonMain` | yes | yes |
| JVM/Android debugging | `intellij_jvm` | native |
| Kotlin/Native iOS debugging | none (F08) | via plugin |
| Run configs per target | none (manual tasks) | auto-generated, simulator list |
| Logcat, Device Manager, Layout Inspector | absent | present |
| Compose Preview | absent [UNVERIFIED] | `@Preview` in `commonMain` (CMP 1.10.0) |
| Swift editing | absent | discontinued (F18) |
| Maturity | Alpha, partly closed, "read-only mirror" | stable |

### 5.6 Minimal KMP UX and milestone map

1. Create project (M1/M4 prerequisite): wizard downloads a template from https://kmp.jetbrains.com into a chosen folder. Preflight checks `java -version`, `adb version`, `xcodebuild -version`, `./gradlew --version` (the four checks of the KMP plugin 0.9 preflight, helper sheet). Template download endpoint not documented as a stable API [UNVERIFIED]; validate in a browser network trace.
2. Run Android and iOS (M4, M5): target dropdown from `adb devices -l` and `xcrun simctl list devices available -j`. Android: `./gradlew :composeApp:installDebug` then `adb shell am start -n <pkg>/.MainActivity`. iOS: build with `xcodebuild` or Gradle `embedAndSignAppleFrameworkForXcode`, then `xcrun simctl install booted <app>` and `xcrun simctl launch booted <bundleId>`. Exact flags [UNVERIFIED]; validate on a Mac with `xcrun simctl help`. Gradle task names depend on the template (`composeApp`).
3. Unified logs (M4/M5): one panel. Android `adb logcat -v threadtime` with the filter subset `tag:`, `level:`, `package:`, `age:`, `message:`, `is:crash`. iOS `xcrun simctl spawn booted log stream --predicate 'process == "iosApp"'` [UNVERIFIED flags]. Query syntax copied from Logcat (5.3).
4. Breakpoints: MVP = "Open in Android Studio" and "Open in Xcode" buttons. DAP client for JVM later; Kotlin/Native iOS debugging not attempted.
5. Shared preview: Compose Hot Reload desktop window (JVM, Kotlin 2.1.20+) or a screenshot from the device pipeline; Hot Reload from VS Code [UNVERIFIED]; validate `./gradlew hotRunJvm`.
6. Chat-first: the agent edits code, calls Gradle as a tool, GenUI card shows build result with Run/Stop buttons whose events return to the agent (M2, M6).
Not built: editor, Swift support, Instruments, Layout Inspector, remote dev, settings sync, marketplace.

| Piece | Milestone |
|---|---|
| Preflight, create project | M1 |
| Run, logs on Android | M4 |
| Run, logs on iOS | M5 |
| Build-result card, Run/Stop | M6 |
| JVM DAP, Hot Reload | post-MVP |

### Validation items

1. Accept the kotlin-lsp EULA yourself, run the `initialize`/`hover` trace in `iosMain` (5.5).
2. `./gradlew :composeApp:assembleDebug --console=plain` on a generated KMP project (Gradle missing on the research host).
3. Mac: `xcrun simctl help io`, `list devices available -j`, `boot`, `io booted screenshot /tmp/a.png`.
4. Trace child processes of `intellij-server --stdio` to settle the shell-out question.
5. Interview 5 KMP developers to validate the 90 % workflow.
6. Copilot third-party backend use: read GitHub Copilot product terms (not done).
7. Track-devices vs track-ide disagreement about Claude Desktop's `simctl io recordVideo`: no Apple-primary doc found; `xcrun simctl help io` on a Mac.

### Conflicts resolved in this section

- F09/C6: KMP in kotlin-lsp; repo (`RELEASES.md:124`) wins; Marketplace "coming" text [SUPERSEDED].
- Webview sandbox: VS Code includes `allow-same-origin`; we adopt `allow-scripts` only. Not a conflict of facts, a divergence by design (ADR 0004).

### Sources used in this section

- `/home/lomartins/research/agent-studio/track-ide/REPORT.md` (sections 0-11), `findings.json`, `notes/android-studio-factsheet.md`, `notes/xcode-factsheet.md`
- `/home/lomartins/research/agent-studio/track-devices/REPORT.md` section 8
- Local clones `~/.hermes/cache/scratch/ide-src/{vscode,kotlin-lsp}` (searches 2026-12-02)
- URLs accessed 2026-12-02: https://developer.android.com/studio/debug/logcat, https://code.visualstudio.com/docs/editor/extension-marketplace, https://kmp.jetbrains.com, https://developer.apple.com/programs

## 6. Android and iOS emulator specs plus difficulty matrix

Scope: how the app lists, boots, views and controls Android and iOS devices. Decisions: ADR 0005 (Android), ADR 0006 (iOS); specs M4, M5. Implementation: `kmp-ai-studio/packages/devices` (DeviceKit, 9 tests pass in Docker `swift:latest`, see final report). Pins: scrcpy `c939183a` (v5.0.1), emulator 36.5.11.0, `emulator_controller.proto` `2d138df`, idb `50f9342`, SimStream `e42485c`. Evidence tags: [MEASURED] observed on the research host (Linux); [INFERENCE] reasoning; [UNVERIFIED] needs the command shown. **No iOS command was run by any track: `simctl` is macOS only and the research host is Linux** (track-devices section 1). Every iOS row is therefore [UNVERIFIED] until M5 step 8.

### 6.1 Toolchain facts

[MEASURED] on the research host, 2026-12-02: adb 1.0.41 (37.0.0-14910828), scrcpy 5.0.1, emulator 36.5.11.0 (build 15261927), OpenJDK 17.0.21.1; AVD `owo_dev` present; `adb devices -l` showed `emulator-5554` as `offline` (track-devices S-L6). Hard fact for iOS: no public Apple API hosts the Simulator view in a third-party window (track-devices section 1); every path is file capture via simctl, ScreenCaptureKit window capture, or an idb stream.

### 6.2 Android approaches

| Approach | Prerequisites | Exact commands | Latency | CPU / RAM | Input | Audio | Deep link |
|---|---|---|---|---|---|---|---|
| A1 Headless AVD + adb | Android SDK (`emulator`, `platform-tools`, system image), AVD, acceleration (KVM on Linux, Hypervisor.framework on macOS; arm64 images on Apple Silicon) | `sdkmanager "system-images;android-34;google_apis;arm64-v8a"`; `avdmanager create avd -n dev -k "system-images;android-34;google_apis;arm64-v8a"`; `emulator -avd dev -no-window -no-audio -no-boot-anim -gpu swiftshader_indirect -memory 2048 -cores 2 -grpc 8554`; `adb wait-for-device`; `adb shell getprop sys.boot_completed` until `1`; `adb -s <serial> exec-out screencap -p` | poll: seconds-class per frame is not measured [UNVERIFIED: time `adb exec-out screencap -p > s.png` 20 times] | 2 vCPU + 2 GB floor, 4 GB comfortable (track-devices 3.1); snapshot boot ~5-10 s vs 30-60 s cold (track claim, not measured by us) | `adb -s <serial> shell input tap x y`, `input swipe x1 y1 x2 y2 [ms]`, `input text`, `input keyevent` | none in poll mode | `adb -s <serial> shell am start -a android.intent.action.VIEW -d <url>` |
| A2 Emulator gRPC (and WebRTC) | A1 plus `-grpc <port>`; JWT default (`-grpc-use-jwt`), `-grpc-use-token`, TLS flags (`-help`, S-L4) | `EmulatorController`: `streamScreenshot`, `streamAudio`, `streamLogcat`, `streamNotification`, `sendTouch`, `sendKey` (`emulator_controller.proto` `2d138df`). WebRTC: `-turncfg`, `-dump-audio` | low, streamed; number not measured | same VM cost | `sendTouch`, `sendKey`, no per-event process spawn | `streamAudio` | via adb |
| A3 scrcpy | `scrcpy` binary; device USB debugging | `scrcpy --serial <serial>`; wireless `scrcpy --tcpip` (`doc/connection.md:56-119`); internally `adb push server.jar /data/local/tmp/scrcpy-server.jar`, `CLASSPATH=... app_process / com.genymobile.scrcpy.Server` (`app/src/server.c:21,57,67,209-300`), tunnel `adb reverse` then `adb forward`, port 27183 (`adb_tunnel.c:88-104`, `doc/tunnels.md:44`) | 35-70 ms advertised (`README.md:28`), not measured by us | device encodes with MediaCodec surface input (`SurfaceEncoder.java:316,128`), default H.264 8 Mbps (`doc/video.md:47,81`); client decodes, macOS `--hwdec=videotoolbox` (`doc/video.md:129`) | server-side InputManager injection (`Controller.java:443,470,512`) | Opus optional | via adb |
| A4 `adb exec-out screenrecord` (Claude Desktop approach) | adb | `adb -s <serial> exec-out screenrecord --output-format=h264 --time-limit=86400 --bit-rate=4M --size=<WxH> -`; respawn when it exits 0 after >= 2 s (Claude Desktop `index.chunk-BxTLqf6I.js`@39266, static read of 1.24012.9, conflict C4) | not measured | low on host, device encodes | `adb shell input tap|swipe`, `input motionevent DOWN|UP|MOVE x y` | none | via adb |
| A5 Physical USB/WiFi | USB debugging on; WiFi: `adb tcpip 5555` then `adb connect <ip>:5555`, or Android 11+ wireless debugging (`doc/connection.md:100-119`) | `adb devices -l` | as A3/A4 | on-device | as A3/A4 | as A3 | via adb |

Notes: [SUPERSEDED] track-chat-b first note "Claude Desktop has no Android pane" is replaced by the code evidence of an Android driver (C4); Claude Desktop does not use scrcpy. TCC permissions, notarization and sandbox: none of A1-A5 needs a TCC permission; all need the app to spawn `adb`/`emulator`, which rules out the Mac App Store sandbox (ADR 0001, Developer ID + notarization). scrcpy is Apache-2.0 (track-devices 2.1); copy the architecture (injected server + single adb tunnel), not the SDL window.

### 6.3 iOS approaches (all [UNVERIFIED] on macOS)

| Approach | Prerequisites | Exact commands | Latency | CPU / RAM | TCC | Input | Audio | Deep link |
|---|---|---|---|---|---|---|---|---|
| I1 simctl screenshot poll | Xcode + runtime | `xcrun simctl list devices available -j`; `xcrun simctl boot <UDID>`; `xcrun simctl bootstatus <UDID> -b`; `xcrun simctl io <UDID> screenshot <path>` | ~1-3 fps (track claim) | Simulator.app ~1-2 GB | none | simctl has no touch; use idb | none | `xcrun simctl openurl <UDID> <url>` |
| I2 simctl recordVideo | same | `xcrun simctl io <UDID> recordVideo --codec h264 <file>` | file, not live | as I1 | none | via idb | recorded | same |
| I3 idb | I1 + `brew tap facebook/fb && brew install idb-companion && pip3 install fb-idb` (idb `50f9342`) | `idb screenshot -`; `idb video-stream`; `idb ui tap|swipe|text|button --udid <UDID> ...` | low (H.264 stream) | + companion ~50-150 MB (track estimate) | none (CLI) | `idb ui *` | via recordVideo | same |
| I4 ScreenCaptureKit window capture | macOS 12.3+, Xcode | `SCStream` of the Simulator window to `VTCompressionSession` (H.264 baseline, low-latency) to `AVSampleBufferDisplayLayer`; SimStream `e42485c` (WebSocket hop not needed natively) | low (hardware H.264) | + VT encode; VMs may need software encode (`SIMULATOR_STREAM_PREFER_SOFTWARE_ENCODER=1`) | **Screen Recording + Accessibility**, user-granted, no silent grant | capture only; forward touch to idb companion | window audio not required | same |
| I5 Mirrored window (zero code) | none | user drags Simulator beside the app | native | as I1 | none | native | native | native |
| I6 Physical iPhone | n/a | no sanctioned third-party live mirror; idb covers install/launch/logs only | n/a | n/a | n/a | n/a | n/a | n/a |

Logs: `xcrun simctl spawn <UDID> log stream` (DeviceKit builds it without a predicate; track-devices suggests `--predicate 'processImagePath CONTAINS "myapp"'`; track-ide gives `--predicate 'process == "iosApp"'`, UNVERIFIED on macOS). Notarization: the app is Developer ID signed and notarized (`notarytool submit`, S-41); I4 adds the Screen Recording usage description and cannot be sandboxed with simctl/idb spawning (ADR 0001).

### 6.4 Difficulty matrix

| Task | Difficulty | Basis |
|---|---|---|
| Android boot + logcat + install + `am start` | Easy | subprocess only |
| Android gRPC screenshot/logcat/input | Easy-Medium | one gRPC client, JWT/token |
| Android live H.264 into a native view | Medium | gRPC stream or screenrecord decode + render |
| Android physical via scrcpy window | Easy (window) / Medium (embedded stream) | scrcpy owns an SDL window |
| iOS boot/install/launch/openurl via simctl | Easy | subprocess only |
| iOS polled screenshots | Easy | timer + `simctl io screenshot` |
| iOS UI automation via idb | Medium | companion install |
| iOS live H.264 | Medium | idb video-stream or ScreenCaptureKit |
| iOS smooth preview with touch mapping | Medium-Hard | two TCC grants + coordinate mapping |
| iOS physical live mirror | Near impossible | no public API |
| Ship simulator runtimes / run without Xcode | Impossible | license |

### 6.5 Apple legal and platform blockers

| Blocker | Workaround |
|---|---|
| Simulator needs Xcode; runtimes are not redistributable | require Xcode, document `xcodebuild -downloadPlatform iOS` [INFERENCE: check the current Xcode license text] |
| Runtime architecture must match host on Apple Silicon | [INFERENCE] validate on an Apple Silicon Mac: `xcrun simctl list runtimes` |
| Screen Recording and Accessibility are user-granted | first-run onboarding; poll mode works without them |
| Developer ID distribution needs notarization | CI: `xcrun notarytool submit`, then staple (Coucou `scripts/release.sh` L93-131 as the reference flow, ADR 0001) |
| No public API to embed the Simulator view | ScreenCaptureKit capture or poll; mirrored window as escape hatch |

### 6.6 Final recommendation

Ship control, logs and polled screenshots on both platforms first, behind one `DeviceController` (DeviceKit implements it; UI never branches on platform). Then: Android live view through emulator gRPC for AVDs and `screenrecord` H.264 for physical devices; iOS live view through ScreenCaptureKit with idb input. Skip scrcpy's window. Mark iOS commands verified only after the manual run in M5 step 8.

State contract the UI consumes (track-design section 9, `DeviceState.swift`): `state` idle|booting|streaming|error; `frame.source` grpc|scrcpy|simctl-poll|screencapturekit. Gap: no value for Android adb polling (ADR 0005).

### 6.7 One-week junior MVP

Android (days 1-2): steps in spec M4 (create AVD, boot headless, wait for `sys.boot_completed`, screenshot via `exec-out screencap -p`, logcat, install, `am start`, `input tap`). DoD: boot, screenshot, install, launch, openUrl, startLogStream pass on one AVD.

iOS (days 3-5): steps in spec M5 (install Xcode runtime and idb, `simctl list/boot/bootstatus`, polled screenshot, `idb ui tap`, `simctl openurl`, `simctl spawn ... log stream`). DoD: boot, screenshot, inject, openUrl, startLogStream pass on one simulator. Days 6-7: unified panel, error states, replace synthetic fixtures with captured output.

Code delivered and tested here: `AndroidCommands` and `IOSCommands` argv builders, `AndroidParsing.parseDevices`, `IOSParsing.parseDevices`, `SystemProcessRunner`, state types. Fixtures `adb-devices-l.txt` and `simctl-list-devices.json` are synthetic (only the `emulator-5554 offline` line was observed, S-L6); the Android `exec-out screencap -p`, `input tap`, `am start`, `logcat -v threadtime` commands are cited from the track, not executed by DeviceKit tests (the fake runner asserts argv only).

### 6.8 Integration details a junior needs

**Process execution.** All commands go through `ProcessRunner`; `SystemProcessRunner` runs `argv[0]` through `toolPaths` (absolute path) or `/usr/bin/env`. A GUI app on macOS does not inherit the shell PATH, so pass absolute paths for `adb`, `emulator`, `xcrun` (`/usr/bin/xcrun`), and `idb`. `run` reads stdout before `waitUntilExit` to avoid a pipe-buffer deadlock on PNG output (a full-resolution screenshot exceeds the 64 KiB pipe buffer) [INFERENCE: standard pipe behavior; no test exercises a large payload]. `stream` returns a handle whose `cancel()` terminates the process; `LogStreamHandle.cancel()` wraps it.

**Error model.** Non-zero exit becomes `DeviceError.commandFailed(argv:exitCode:stderr:)`, tested with a fake runner. The UI shows the argv and stderr, because the most common failures (adb offline, idb missing, no runtime) are only diagnosable from them.

**Coordinates.** `adb shell input tap` takes device pixels; the preview image is scaled. Convert with the ratio `deviceWidth / imageViewWidth` using `adb shell wm size`. iOS `idb ui tap` takes points, not pixels [UNVERIFIED: confirm with `idb describe` on a booted simulator and compare against a 2x or 3x device].

**Boot sequencing.** Android: `boot(avdName)` only spawns the emulator; the caller polls `list()` until the serial reaches `device`, then polls `adb shell getprop sys.boot_completed` for `1`. iOS: `boot` returns after `simctl boot`; call `simctl bootstatus <UDID> -b` to block. DeviceKit does not hide this wait; M4/M5 put it in the view model.

**State machine.** `idle` -> `booting` (after `boot`) -> `streaming` (first frame or first successful poll) -> `error` (any `DeviceError`, with message) -> `idle` (after `shutdown`). `frame.source` is `simctl-poll` for I1, `screencapturekit` for I4, `grpc` for A2, `scrcpy` for A3.

**Resource budget.** One headless AVD (2 vCPU, 2 GB) plus one Simulator (1-2 GB) plus the app is a 6-8 GB working set before Gradle and Xcode builds [INFERENCE: sum of track estimates; measure with Activity Monitor]. Default policy: boot at most one device per platform; ask before booting a second.

**Security.** Strings reach adb as argv elements, never through a local shell. `adb shell` re-parses its command on the device, so `AndroidCommands.escapeInputText` escapes shell metacharacters and maps spaces to `%s` (tested). Deep-link URLs passed to `am start -d` come from the model: validate them with the GenUI URL policy (section 7.4) before calling `openUrl`, because a `device_action` component can carry one.

**Risks.** (1) Xcode releases can change simctl/idb behavior; pin tested Xcode versions in CI [INFERENCE]. (2) The emulator gRPC schema changes between SDK versions; pin `emulator_controller.proto` at `2d138df` and check emulator 36.5.11.0 compatibility with `emulator -version`. (3) idb is a Meta project installed through Homebrew and pip; its maintenance status was not assessed by the track [UNVERIFIED: check the repository's last commit date].

### Conflicts resolved in this section
- C4: [SUPERSEDED] "Claude Desktop has no Android pane" -> Android driver via `adb exec-out screenrecord` + `adb input`, no scrcpy (static read 1.24012.9).
- [SUPERSEDED] track-devices interface sketch that returned `isBooted(id)`: DeviceKit exposes `Device.isBooted` from `list()`.
- track-devices uses `idb ui tap X Y` without `--udid`; DeviceKit passes `--udid <UDID>` explicitly [UNVERIFIED: confirm with `idb ui tap --help`].

### Open validation items
- Every iOS command (macOS run required).
- Latency and CPU numbers: only scrcpy's 35-70 ms (advertised) exist; measure with M4/M5 step on real devices.
- gRPC client in Swift not implemented.
- Android polling frame source missing in the contract.

### Sources used in this section
- track-devices REPORT sections 1-9, sources S-L1..S-L6, S-4, S-5, S-23, S-40, S-41, S-50
- track-chat-b REPORT section 1.6; track-design REPORT section 9; track-ide REPORT section 8
- Repo: `packages/devices/**` (Docker `swift:latest` 6.4.3)

## 7. GenUI spec

Scope: how the assistant renders interactive UI inside a chat turn, and how user actions flow back. Decision: a typed catalog rendered natively is the default; MCP Apps `ui://` HTML in a locked-down WKWebView is the escape hatch (ADR 0004). Implementation: `kmp-ai-studio/packages/genui` (GenUIKit, 22 tests pass in Docker `swift:latest`, see final report). Schemas: `packages/genui/schema/`. Tags: [INFERENCE] reasoning without measurement; [UNVERIFIED] needs the stated command.

### 7.1 What the reference products do

| Product | Mechanism | Evidence |
|---|---|---|
| OpenBot (v0.81.1) | Typed UI blocks `confirm | quick_replies | choice | form` with validators; ids match a pattern and may not start with `_`; limits in `UI_BLOCK_LIMITS`; secret fields flagged; lifecycle `pending|answered|expired|closed`; answered blocks resume the turn | `packages/contracts/src/ui-blocks.ts:153-158`; track-chat-a section 4 |
| OpenBot visual replies | Sandboxed HTML. `CHAT_VISUAL_FRAME_SANDBOX = "allow-scripts allow-forms"` (chat-visual.ts:40), static `CHAT_VISUAL_STATIC_SANDBOX = ""` (:577), `CHAT_VISUAL_HTML_LIMIT = 512000`, height clamp 80..2000. Interactive documents inject **no CSP** (`preamble()` chat-visual.ts:551-559 emits charset, viewport, style, bootstrap); only the static path prepends the policy (:598). Static policy: `default-src 'none'; style-src 'unsafe-inline'; img-src data:; font-src data:; media-src data:; form-action 'none'; base-uri 'none'` (`packages/contracts/src/chat-preview.ts:16`) | track-chat-a section 7.3 (verbatim) |
| OpenBot host bridge | `ChatVisual.tsx:185-186` `if (!page || event.source !== page) return;`, then message parsing; open-link/open-file gated on a user gesture (:185-204). Method names `ui/message`, `ui/update-model-context`, `ui/open-link`, `ui/notifications/size-changed` | track-chat-a section 4 |
| Paperclip | `HtmlArtifactPreview.tsx:5-12`: `srcDoc`, `sandbox="allow-scripts"`, comment: never add `allow-same-origin` because the opaque origin is the cookie/storage boundary | track-chat-a section 7.3 |
| VS Code MCP Apps | host renders `ui://` resources via `chatMcpAppModel.ts`; host context variables `--color-background-primary: var(--vscode-editor-background)` etc. (`mcpToolCallUI.ts:313-345`) | track-ide section 5 |
| MCP Apps spec (SEP-1865, ext-apps `87bcdc8`, `specification/draft/apps.mdx`) | tools declare a `ui://` HTML resource; sandbox proxy (L489); restrictive default CSP when `ui.csp` omitted (L284); declared domains only (L243-310); JSON-RPC over postMessage | track-chat-b section 5 |
| Coucou | `quick replies` style approvals as native views (`ApprovalQueue`, `AskQuestion.swift`), not HTML | track-chat-b section 5 |
| Claude Desktop, Codex | No GenUI mechanism found in the tracks. Codex has approval requests only (`approval_policy`, `on-request` default); Claude Desktop renders MCP content; internals not public (track-chat-b) | [UNVERIFIED] beyond track notes |

License: OpenBot is PolyForm Noncommercial 1.0.0 (track-chat-a, LICENSE); we copy ideas and constants as facts, not source. Paperclip and Coucou are MIT per the tracks [UNVERIFIED by track-business].

### 7.2 Message envelope (v1)

Schema: `schema/genui-message.schema.json` (2020-12). Swift: `GenUIMessage`.

| Field | Type | Rule |
|---|---|---|
| `version` | const 1 | other values rejected |
| `id` | string | `^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$`; must not start with `_` (OpenBot rule) |
| `threadId`, `turnId` | string, optional | correlate with ADR 0002 rows |
| `component` | enum | name from the catalog (7.3); unknown names rejected |
| `props` | object | validated by the component schema; unknown props rejected |
| `state` | `partial` or `complete` | partial frames merge by `id`; complete is frozen |
| `a11yLabel` | string 1..200 | required; becomes the VoiceOver label |

```json
{
  "version": 1,
  "id": "msg-build-result",
  "threadId": "thr-1",
  "turnId": "turn-1",
  "component": "build_result",
  "props": {
    "target": ":composeApp",
    "variant": "debug",
    "status": "failed",
    "durationMs": 18400,
    "errors": [{"file": "shared/src/commonMain/kotlin/App.kt", "line": 12, "message": "Unresolved reference: foo"}]
  },
  "state": "complete",
  "a11yLabel": "GenUI build result"
}
```

### 7.3 MVP catalog (11 components)

Every string is plain text rendered through SwiftUI `Text`; there is no HTML or Markdown-link path. Caps are enforced by `Validator` from the table in `Catalog.swift`, which is the runtime source; `schema/components/*.schema.json` mirror it (`testSchemaFilesMatchCatalog` checks the name set only, so keep values in sync by hand until M6 step 10 generates one from the other).

| Component | Props (required in bold) | Limits | Origin |
|---|---|---|---|
| `confirm` | **title**, body, confirmLabel, cancelLabel, destructive | title 120, body 1000 chars | OpenBot ui-blocks; mockup sample |
| `quick_replies` | **options[{id,label}]** | 6 options, id 40, label 60 | OpenBot |
| `choice` | **label**, **options[{value,label}]**, selected | 12 options | OpenBot; mockup sample |
| `form` | title, submitLabel, **fields[]**: name, label, kind text/textarea/select/segmented/date/number/switch, options, value, min, max, secret, required | 12 fields, 12 options per select | OpenBot + mockup `estimate` preset |
| `metric_row` | **metrics[{label,value,delta,tone}]** | 6 metrics | mockup `metric` |
| `table` | **columns**, **rows** | 12 columns, 200 rows, cell 200 chars | mockup `table` |
| `progress` | label, **value** 0..100 | | mockup `progress` |
| `build_result` | **target**, variant debug/release, **status** running/success/failed, durationMs, warningCount, errors[{file,line,message}], reportUrl | 20 errors; reportUrl https only | KMP |
| `device_action` | **platform** android/ios, **deviceId**, **action** boot/shutdown/install/launch/open_url/screenshot, **label**, url, bundleOrPackage | url: deep-link policy | KMP |
| `logs_excerpt` | **source** logcat/simctl-log/gradle/app, **lines[{level,text,ts}]**, truncated | 200 lines, 2000 chars per line | KMP |
| `diff_summary` | **files[{path,status,added,deleted}]**, totalAdded, totalDeleted | 100 files; no hunks | KMP |

The mockup's three sample components (`target`, `estimate`, `results`, `invalid` presets, `track-design/mockup-src/app.js` `presetSpec` line 731) use a different, mockup-local component vocabulary (stack, text, button, choice, confirm, form, metric, table, progress). The catalog above replaces that vocabulary: layout containers (`stack`) are deliberately excluded because the model must not compose arbitrary layouts; each component is one fixed card. [SUPERSEDED] mockup `CATALOG` allow-list of nine primitives.

### 7.4 Validator

`Validator.validate(data:)` runs in this order and returns the first failure:

1. Payload size <= 64 KiB, checked before parsing (`payloadTooLarge`).
2. JSON decode into the envelope (`notJSON`).
3. `version == 1`, `id` pattern, non-empty `a11yLabel` <= 200.
4. `component` in catalog (`unknownComponent`).
5. Nesting depth <= 6 (`tooDeep`).
6. Per-prop: key not forbidden (`on*`, `href`, `src`, `style`, `html`, `srcdoc`; mirrors mockup `GU_FORBIDDEN = /^(on.*|href|src|style|html)$/i`), key known, type, enum, integer/number range, string and array caps, required props when `state == complete`.
7. URL policy: `httpsLink` allows `https` only; `deepLink` allows any syntactically valid scheme except `javascript`, `data`, `file`, `vbscript`, `blob`, `about`; control characters rejected; scheme compared case-insensitively.
8. Strings containing `<script`, `<iframe`, `<img`, `<svg`, `<a `, or `javascript:` are rejected (`rawHTML`) as an early signal; rendering is plain text regardless.

Partial frames skip only the required-prop check; every present prop is still type- and cap-checked (`testPartialStillTypeChecked`).

The validator does not use a JSON Schema library. Consequence: the `.schema.json` files document and constrain the model-side tool definition, but the app trusts the Swift table. Risk: drift between the two; mitigated only partially by the name-set test.

### 7.5 Renderer

Native path (default): `GenUIView` (SwiftUI, behind `#if canImport(SwiftUI)`) switches on `component` to one view per catalog entry. Today it is a stub; filling it is M6 step 7. Theme: `HostContext` supplies theme and tokens; colors come from the `--c-*` token set (ADR 0010).

Escape hatch (MCP Apps `ui://` HTML), WKWebView, behind `#if canImport(WebKit)` (`WebViewFactory.makeConfiguration`):

| Control | Setting | Basis |
|---|---|---|
| Data store | `WKWebsiteDataStore.nonPersistent()` | no cookies/storage survive; matches Paperclip's rule that no origin may reach cookie/storage |
| Script | JS on, one `WKScriptMessageHandler` named `genui` | |
| CSP | `<meta http-equiv="Content-Security-Policy">` first in `<head>`: `default-src 'none'; style-src 'unsafe-inline'; img-src data:; font-src data:; media-src data:; form-action 'none'; base-uri 'none'` (the OpenBot static policy). `SandboxPolicy.prepare(html:)` prepends it | `chat-preview.ts:16`. Divergence: OpenBot's interactive visuals have no CSP (chat-visual.ts:561); ours always has one |
| Sandbox attribute equivalent | `allow-scripts` only. No forms (`form-action 'none'`), no same-origin, no popups | Paperclip `HtmlArtifactPreview.tsx:5-12`; OpenBot adds `allow-forms`, we do not |
| Navigation | `WKNavigationDelegate` cancels everything except the initial load; links go through the bridge `open-link` | design |
| Network | none: CSP `default-src 'none'` covers `connect-src`; no `ui.csp` domain declarations in MVP, so MCP Apps servers that need external domains do not work | MCP Apps default CSP (apps.mdx L284) |
| Size | HTML <= 512 000 chars (`SandboxPolicy.htmlCharLimit`); height clamp 80..2000 | OpenBot constants |

Not verified: WKWebView on macOS has no iframe-style opaque origin when loading with `loadHTMLString(_, baseURL: nil)`; whether the `about:blank` origin is acceptable and whether the meta CSP is honored identically to a header CSP must be tested on macOS [UNVERIFIED]. Validation: load a fixture page that calls `fetch("https://example.com")`, `new WebSocket(...)`, `location = ...`, and `document.cookie`, and assert all four fail and the message handler still receives `postMessage`. The Linux Docker environment cannot run WebKit; only constants and CSP string handling are tested.

### 7.6 Event bridge

Types (`BridgeEventType`): `action`, `form_submit`, `choice`, `open-link`, `open-file`, `size-changed`, `message`. Event = `{type, messageId, payload}`.

`EventBridge.accept(event, source:, hasUserGesture:)` checks, in order:
1. `source == expectedSource`: the identity of the frame/component handed out at render time (OpenBot `ChatVisual.tsx:185-186` `event.source !== page`). The WKScriptMessage's `frameInfo`/webView identity feeds this.
2. `messageId` in the set of message ids rendered in this turn.
3. Rate limit: 20 events per 10 s window (our numbers [INFERENCE]).
4. Encoded event <= 16 KiB.
5. Per type: `open-link` needs `hasUserGesture` (supplied by the host UI layer, never by the payload) and an `https` URL; `open-file` needs the gesture and a relative path without `..` or NUL; `size-changed` clamps 80..2000; `message` text 1..4000 chars.

Result (`BridgeDisposition`):
- `action`, `choice`, `form_submit`: `toolResult(messageId, json)` is returned to the model as the result of the call that rendered the component (OpenBot semantics: a pending block is answered and the turn resumes). If the component was not produced by a pending tool call, the host converts it to a new user turn with the payload as text.
- `message`: `newUserTurn(text)`.
- `open-link` / `open-file`: executed by the host after the gate; the model never sees them.

Tested: wrong source rejected, open-link without gesture rejected, `javascript:` URL rejected, path traversal rejected, rate limit, unknown message id.

### 7.7 Theme, locale, host context

`HostContext = {theme, locale, displayMode, platform, styles.variables, tokens}`. `styles.variables` carries the MCP Apps `--color-*` names (mapping from our `--c-*` tokens, e.g. `--color-background-primary` = surface); names follow VS Code `mcpToolCallUI.ts:313-330`, values are ours [INFERENCE: mapping choice]. Native components read tokens directly; iframes receive the context in the initialize response and on every theme change. Locale is the resolved app locale (ADR 0011: workspace > user > system > pt-BR); the model is told the locale in the system prompt and component labels are model-generated text, while built-in button defaults (e.g. `confirm` default labels) come from the locale JSON files. Dark mode is the default theme.

### 7.8 Partial streaming

`StreamingAssembler` merges frames with the same `id`: partial frames shallow-merge props (later keys win); the final `complete` frame is validated against the merged props; after `complete` the surface is frozen (`alreadyComplete`); the component name cannot change (`componentChanged`). The UI shows the surface as soon as the first valid partial arrives and sets VoiceOver `accessibilityValue` to "loading" until complete [INFERENCE]. Tested: partial, partial, complete keeps the earlier `target` prop; incomplete complete frame fails with `missingRequired`.

### 7.9 Threat table

| Threat | Control | Test / status |
|---|---|---|
| Model emits script or markup in text | plain `Text`, forbidden keys, raw-HTML detector | `testRawHTMLRejected`, `testForbiddenKeyAndMissingRequired` |
| `javascript:`/`data:` URL in a link prop | URL policy | `testJavascriptURLRejected` |
| Oversized payload (memory/DoS) | 64 KiB cap before parse; 512 000 char HTML cap | `testOversizeRejectedBeforeParsing`, `testSandboxPolicy` |
| Deep nesting | depth <= 6 | `testDepthCap` |
| Spoofed event from another frame | source identity check | `testWrongSourceRejected` |
| Click-jacking link/file open | user-gesture gating | `testOpenLinkWithoutGestureRejected`, `testOpenFileGestureAndTraversal` |
| Event flood | rate limit | `testRateLimitAndUnknownMessageAndResize` |
| Network exfiltration from `ui://` HTML | CSP `default-src 'none'`, no navigation | [UNVERIFIED] needs macOS test in 7.5 |
| Cookie/storage theft | nonPersistent data store, no same-origin | [UNVERIFIED] macOS test |
| Prompt injection through component text ("approve this") | `confirm` for destructive actions shows the host-built action summary, not model text alone; approvals come from `approval/requested`, not GenUI | design [INFERENCE] |
| Secret fields | `form.fields[].secret` renders a secure field; value never echoed into model context unless the schema marks it | design [INFERENCE] |

### 7.10 Comparison

| | OpenBot | Paperclip | VS Code MCP Apps | Claude Desktop | Codex | Ours |
|---|---|---|---|---|---|---|
| Typed native components | yes (4) | no | no | no evidence | approvals only | yes (11) |
| HTML escape hatch | yes, `allow-scripts allow-forms`, no CSP interactive | yes, `allow-scripts` | yes (`ui://`) | MCP content, internals not public | none found | yes, CSP always, scripts only |
| Source check on bridge | yes | n/a | host-managed | unknown | n/a | yes |
| Gesture gate for links | yes | n/a | unknown | unknown | n/a | yes |
| Streaming partial UI | n/a | n/a | n/a | n/a | item deltas | yes |
| Theme variables to iframe | URL fragment `openbot-theme=` | n/a | `--color-*` | unknown | n/a | `--color-*` + tokens |

### Conflicts resolved in this section
- [SUPERSEDED] mockup `CATALOG` of nine layout primitives (`stack`, `text`, `button`, ...) -> the 11-component fixed-card catalog in 7.3.
- [SUPERSEDED] OpenBot interactive visual without CSP as a pattern to copy -> CSP always injected; `allow-forms` dropped.
- Chat-a pin v0.81.3 vs product pin v0.81.1 (`0d2cf1e`): constants quoted from track-chat-a; not diffed [UNVERIFIED] (`git diff v0.81.1 v0.81.3 -- packages/contracts/src/chat-visual.ts packages/contracts/src/ui-blocks.ts`).

### Open validation items
- WKWebView sandbox behavior (7.5): macOS test required.
- MCP Apps method names are taken from OpenBot's bridge and the spec text in track-chat-b; not validated against `apps.mdx` by this section [UNVERIFIED].
- Rate-limit and size caps are our numbers, not sourced.
- SwiftUI renderer is a stub; no UI test exists.

### Sources used in this section
- track-chat-a REPORT sections 4, 7.3; track-chat-b REPORT section 5; track-ide REPORT section 5; track-design REPORT section 8 and `mockup-src/app.js` (`presetSpec` 731, `GU_FORBIDDEN`, `buildHost` 721)
- Repo: `packages/genui/**` (Docker `swift:latest` 6.4.3)
- https://github.com/modelcontextprotocol/ext-apps (`87bcdc8`, `specification/draft/apps.mdx`) via track-chat-b, accessed 2026-12-02

## 8. Cost and performance strategy with economical defaults

Scope: how the app limits agent work (rounds, tokens, dollars, time), routes models, caches, measures cost, and which defaults a KMP developer gets. Implementation: `kmp-ai-studio/packages/agent` (AgentKit). Binding decisions: ADR 0003 (loop and round limit), ADR 0009 (cost). Evidence tags: `path:line` = code read at the pinned commit; [INFERENCE] = reasoning without a measurement; [UNVERIFIED] = needs the stated command; [MEASURED] = observed output.

### 8.1 Configurable round limit

#### 8.1.1 How each product limits work

| Product (pin) | Rounds / iterations | Cost | Time | Evidence |
|---|---|---|---|---|
| OpenBot (v0.81.1 `0d2cf1e`; chat-a pin v0.81.3 `d423a107`, not diffed) | None in the loop; the provider owns it | usage normalized to 5 buckets; provider cost trusted only if basis known and not managed | finish-check deadline 30 s; compaction timeout 120 s | `agent/finish-check.ts:4`, `agent/context-compaction.ts:39-43,72`, `agent/usage-collection.ts:82`; track-chat-a section 1.3 |
| Paperclip (`0abb783`) | Claude adapter passes `--max-turns`, UI build-config default **1000** | budget policy: warn 80 percent, hard stop 100 percent | `timeoutSec` 0 = none; `graceSec` 15 before SIGKILL after SIGTERM | `packages/adapters/claude-local/src/ui/build-config.test.ts:32`, `src/server/execute.ts:448,897`, `build-config.ts:42`, `index.ts:94-95`, `server/src/services/budgets.ts` |
| Codex (`76d282a`) | **No turn limit** (conflict C5). Bounded by token budget, rollout budget, `agent_max_threads = 6`, `agent_max_depth = 1` | token budget | exec 10 s per command (track-cost section 7) | `codex-rs/core/src/config/mod.rs:1323,1432` |
| Claude Code / Claude Desktop (1.24012.9) | `--max-turns` (print mode); stop subtype `error_max_turns` | `--max-budget-usd`; result carries `total_cost_usd` | none observed | Desktop `index.chunk-41sTXhtI.js`@880528; headless trace below |
| Coucou (`f374e781`) | `turnLimit`: write **80**, read **25**; on `error_max_turns` one more call with `--max-turns 3` to get a report | none | `timeLimitMs`: write 60 min, read 20 min | `brain/src/agents.ts:238-240,357` |
| VS Code Copilot (`045ab5fb`) | `chat.agent.maxRequests` default 50 (`agentsWindow` default 1000); "Continue" raises limit x 3/2, capped at 200 in autopilot | none | none | `chat.shared.contribution.ts:3115-3121`; `extensions/copilot/src/extension/intents/node/toolCallingLoop.ts:1446-1455,1702-1705` |

[MEASURED] Claude headless probe (track-chat-b section 8a): `result{subtype:"error_max_turns", num_turns:2, terminal_reason:"max_turns", total_cost_usd:0.00076}`. The probe reports `num_turns: 2` for a limit of 1, so the CLI counter is not our round counter. We keep our own counter and treat `--max-turns` only as a second guard [INFERENCE, validate in M2 step 8].

Conflict resolved: [SUPERSEDED] "track-cost proposes `packages/agent/src/rounds.ts` and a pnpm test" is replaced by the Swift path below (C9, ADR 0001: no Node runtime in the shipped app).

#### 8.1.2 Our design

Definitions: a **turn** is one user prompt up to the final answer; a **round** is one model call plus the tool calls it requested.

| Item | Value | Where |
|---|---|---|
| Counter location | `AgentLoop.run` loop; `rounds += 1` after the model call and its tools finish | `packages/agent/Sources/AgentKit/AgentLoop.swift` |
| Default | `RoundPolicy.defaultMaxRounds = 25` (chat/read) ; `defaultMaxRoundsWrite = 80` | `RoundPolicy.swift` |
| Hard cap | `hardCap = 200`; admin ceiling lowers it: `[1, min(200, adminCeiling)]` | `RoundPolicy.clamp` |
| Wrap-up | at the limit, up to `wrapUpRounds = 3` model calls with `toolsEnabled = false`; tool calls returned there are never executed; usage logged with `usage_kind = wrap_up` | `AgentLoop.run` |
| Continue | `max = min(ceil(max x 1.5), cap)`; at least +1 | `RoundPolicy.continued()` |
| Cancel | Swift `Task` cancellation; checked before each round, before each tool, and inside provider/tool awaits; stop reason `user_cancel` | `AgentLoop.hardStop` |
| Stop reasons | `completed`, `max_rounds`, `max_budget`, `timeout`, `user_cancel`, `error` | `StopReason.swift` |
| Budget stop | cost >= `maxBudget` checked after each model call; reason `max_budget` | `AgentLoop` |
| Timeout | read 20 min, write 60 min, checked between rounds | `RoundPolicy.defaultTimeoutSeconds*` |
| Approvals | fail closed: no handler or 115 s timeout = deny | `AgentLoop.decide` |
| Usage logging | one `UsageEvent` per model call (tokens in 4 buckets, `cost_micro`, `price_table_version`, `usage_kind`, `fallback`, `price_known`) | `UsageEvent.swift` |

Precedence (high to low): session `/rounds N` and `/budget X` > project `.kmp-ai-studio/config.json` > user `config.json` > default. `/rounds` applies to both read and write mode. The result is clamped, so `/rounds 0` becomes 1 and `/rounds 999` becomes 200 (mockup uses the same 1..200 clamp, `track-design/mockup-src/app.js`, `set-rounds`).

Pre-run cost estimate (UI shows it next to the rounds field): `CostEstimator.estimateRun = rounds x (avgInput x inRate + avgOutput x outRate)`, no cache discount, i.e. an upper bound. Example from the tests: Sonnet 5.5, 25 rounds, 10 000 input and 1 000 output tokens per round = 25 x $0.03 = $0.75. The averages are inputs the user or the history provides; the formula is unvalidated against real runs [INFERENCE]. Log estimate and realized cost on every turn so the bias is measurable.

UI contract: a progress bar `used / max` (`RoundCounter.fraction`), a **Cancel** button bound to Task cancellation, and on `max_rounds` a card with the wrap-up summary plus **Continue**. Provider-delegated runs (e.g. `claude -p`) pass `--max-turns` as an outer guard and count rounds from stream events.

#### 8.1.3 Five-minute guide for a junior

1. Open `packages/agent/Sources/AgentKit/RoundPolicy.swift`, change `defaultMaxRounds` (variable name is exact).
2. Update `testDefaultMaxRoundsIs25` in `packages/agent/Tests/AgentKitTests/RoundPolicyTests.swift`.
3. Update `agent.maxRounds.default` in `config/config.schema.json` and the value in `config/config.example.json`.
4. Run: `docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp -v "$PWD":/w -w /w/packages/agent swift:latest swift test 2>&1 | tail -40` from `kmp-ai-studio/`. Expect `Executed N tests, with 0 failures`.
5. Delete `packages/agent/.build`.

#### 8.1.4 Requirement-to-test map and failure modes

| Requirement | Test (packages/agent/Tests/AgentKitTests) | Observed |
|---|---|---|
| Default is 25 | `RoundPolicyTests.testDefaultMaxRoundsIs25` | pass |
| Clamp to [1, min(200, ceiling)] | `RoundPolicyTests.testClamp`, `ConfigTests.testClampLowHighAndAdminCeiling` | pass |
| Continue x1.5 (3 -> 5, 25 -> 38, 150 -> 200) | `RoundPolicyTests.testContinuedMultipliesBy1_5AndCaps` | pass |
| Precedence session > project > user > default | `ConfigTests.testPrecedenceSessionProjectUser` | pass |
| `/rounds 50`, `/budget $0.25` parsing | `ConfigTests.testParseRoundsCommand`, `testParseBudgetCommand` | pass |
| Stops at max, one wrap-up round without tools | `AgentLoopTests.testStopsAtMaxRoundsThenWrapsUp` | pass |
| Wrap-up capped at 3 and ignores tool calls | `AgentLoopTests.testWrapUpIsCappedAtThreeRoundsAndIgnoresTools` | pass |
| User cancel | `AgentLoopTests.testUserCancel` | pass |
| Budget stop ($0.50 budget, $0.20 per call -> stop after 3) | `AgentLoopTests.testBudgetStop` | pass |
| Timeout | `AgentLoopTests.testTimeoutStop` (injected clock) | pass |
| Approval fails closed | `AgentLoopTests.testApprovalDeniedOnTimeoutFailsClosed` | pass |
| Cost $5.64 example, 1 h write = 2x | `CostTests.testSonnet55Example`, `testOneHourWriteIsDouble` | pass |

Known limits of this implementation (carry as validation items): (1) the timeout is not enforced inside a single hung provider call; the provider adapter must set a request timeout. (2) A budget stop happens after the call that crossed the budget, so the overshoot is at most one model call. (3) Rounds in provider-delegated mode are counted from stream events that no adapter emits yet. (4) The wrap-up prompt text is English only; localize it via L10nKit when the i18n package is wired in (ADR 0011).

#### 8.1.5 Example layered config

```json
{ "schemaVersion": 1,
  "agent": { "maxRounds": 25, "maxRoundsWrite": 80, "adminCeiling": 200, "maxBudgetUsd": 2.5 },
  "routing": { "default": "haiku-5.5", "code": "sonnet-5.5" } }
```
Project file `.kmp-ai-studio/config.json` with `{"agent":{"maxRounds":40}}` raises the read limit to 40 for that repo; typing `/rounds 10` in the composer lowers it to 10 for the session and both modes. The Team admin ceiling (`agent.adminCeiling`) always wins over every layer. Full schema: `config/config.schema.json` (JSON Schema 2020-12; validated against `config/config.example.json` with Python `jsonschema` Draft202012Validator, no errors).

### 8.2 Smart routing

No reversed product decides a model per task. OpenBot has the transport (`model/rerouted` event, `usage-collection.ts:29-33`); Paperclip has the audit tag (`usageKind` decision / fast_response / prompt_injection / responsibility_summary); Coucou runs one model per run (track-cost section 8). The router is therefore our design, not a copied behavior.

| Task | Default | Per MTok in/out | Why |
|---|---|---|---|
| chat, explain code, log triage, commit message | Haiku 5.5 | $0.10 / $0.50 | low stakes |
| code generation, refactor, debug, test fix | Sonnet 5.5 | $2 / $10 | KMP workhorse |
| architecture, hard bug, multi-file plan | Opus 5.5 | $4 / $20 | on request or escalation |
| injection / responsibility classifier | Haiku 5.5 tagged `usageKind` | $0.10 / $0.50 | must be auditable |
| explicit only | Fable 5.2 | $8 / $40 | never automatic |

Prices: Opus 5.5 $4/$20 wins over the Gen-5 $5/$25 value (C3, track-business S18, re-verified 2026-12-02); Haiku row from track-cost section 8 table. Escalation: if a verifier signal (did it compile, did tests pass) says confidence < 0.7, re-issue once on Sonnet class; log the retry with `fallback = true`. The 0.7 threshold is [INFERENCE]; calibrate with the harness in 8.7. Config keys: `routing.default`, `routing.code`, `routing.escalation`, `routing.explicitOnly` (`config/config.schema.json`). API model id strings are [UNVERIFIED] (no track lists them); `routing.apiModelIds` maps display keys to ids and ships empty. Validation: list models with the provider's models endpoint using the user's key and fill the map.

### 8.3 Caching, dedup, compaction, windows

Cache economics (C1, C2): read 0.05x input price for Sonnet/Opus 5.5, 0.025x for Fable/Mythos 5.2/5.1, 0.1x default for other models; write 1.25x for the 5-minute TTL and 2x for the 1-hour TTL. The [SUPERSEDED] claim "0.1x for 5.5 rows" (first track-business table) and the track-business worked example that ignored cache write are replaced by these values.

[MEASURED by unit test] Worked example, Sonnet 5.5: 0.6M tokens written at 1.25x ($2 x 1.25 = $2.50/MTok) = $1.50; 1.4M read at 0.05x ($0.10/MTok) = $0.14; 0.4M output at $10 = $4.00; total **$5.64**. `CostTests.testSonnet55Example` asserts 5 640 000 micro-USD. Without cache the same 2.0M input tokens would cost $4.00 plus output $4.00 = $8.00; the cache saving here is $2.36, but only because 1.4M of 2.0M tokens were reads. A prefix used once pays 1.25x and loses; the break-even is one read per write: 1.25 + 0.05 = 1.30 < 2.00 for two uses [derived, arithmetic only].

Rules:
- Dedup is the provider cache: keep a stable prefix (system prompt, tool definitions, project summary) first and append volatile content last (track-cost section 4.2: neither OpenBot nor Paperclip dedups beyond the provider cache).
- Compaction: threshold 0.8 of context window; give up after 2 ineffective compactions; 120 s timeout (OpenBot `context-compaction.ts:39-43,72`). Pre-expiry compaction at 0.9 of TTL only if TTL >= 1 h and >= 200 000 tokens (`cache-expiry-compaction.ts:1-4`). Config: `compaction.*`.
- Sliding window: not a fixed last-N cut; summarize the head and keep the tail (OpenBot approach, track-cost section 4.1).
- Per-session limits: diff context = stat line + 60k-char diff cap (~15k tokens) with generated files excluded (Coucou, track-cost section 4.3). Tool output stored in the UI in full, sent to the model truncated with a marker [INFERENCE].
- Cache TTL default 5 m; 1 h is opt-in per session because the write costs 2x.

### 8.4 Batching, streaming, early cancel, debounce

- Batch independent tool calls of one round and run them concurrently; never batch across users (BYOK: each user has own key and rate limit; track-cost section 9).
- Stream partial output: `item/delta` events for text; GenUI partial frames (section 7). Persist only on `item/completed` (ADR 0002).
- Early cancel: Task cancellation stops the next round immediately; an in-flight provider request is cancelled through `URLSession` task cancellation, so tokens already generated are billed but no new round starts [INFERENCE: provider billing on aborted streams is not verified; validate by aborting a streamed call and comparing the usage record].
- Debounce the composer 300 ms to prevent double submit; it saves no tokens (track-cost section 9).
- Immediate stop: Cancel button and `Esc`; stop reason `user_cancel` always lands in the ledger.

### 8.5 BYOK vs managed pool, quotas, overage, economy mode

- BYOK is the default for all plans; the provider bills the user, our meter is a shadow meter (track-cost section 11). Managed pool is gated on a provider partner agreement because Anthropic commercial terms D.4 bar resale (track-business S6) and OpenAI business terms 3.1 bar reselling account access (S11).
- Plans (track-business section 5): Starter $19, Team $39, Enterprise from $79 per seat. Team managed pool, when the gate opens: $12 per seat per month of pooled credit, no rollover; overage at list price plus 15 percent; alerts at 75, 90, 100 percent; admin hard cap. These prices are track-business proposals, not provider facts, and are not hardcoded in locale files.
- Quotas: per-user daily token hard stop and per-workspace pool; warn 80 percent, hard stop 100 percent (Paperclip `budgets.ts`). `economy.warnPercent = 80`, `hardStopPercent = 100`.
- Economy mode (`economy.mode`: auto | on | off): when on, routing drops one tier (Sonnet to Haiku), rounds default to 10 [INFERENCE: value not sourced], cache TTL stays 5 m, escalation disabled. Auto turns it on at 90 percent of pool or plan window. Per-model remaining quota is not exposed by any reversed tool (track-cost section 6, section 14); Codex exposes `usedPercent` / `resetsAt` only for its own account.

### 8.6 Measurement

- Per model call: `usage_events` row with four token buckets, `cost_micro`, `price_table_version`, `usage_kind`, `fallback`, `price_known`. Per turn: sum, plus rounds and stop reason. Per session: sum over turns. Per tool call: attribute the following model call's input growth is **not** measured; only tool duration and output size are recorded [INFERENCE].
- Dashboard (M7): cost by day, by model, by usage kind, cache hit ratio = cacheRead / (cacheRead + uncached + cacheWrite), p50/p95 rounds per turn, stop-reason histogram, estimate-vs-actual error.
- Audit: `audit_events` for approvals, limit changes (`/rounds`, `/budget`), key use, with workspace id and actor.
- Trust rule: provider-reported dollars only when basis is `known` (`UsageEvent.resolveCost`, tested); managed or unknown basis uses the derived value.
- Money: int64 micro-USD, negative rejected (`Money.swift`, C8). [SUPERSEDED] Paperclip integer cents as the storage unit.

### 8.7 Benchmarks

| Quantity | Status | Evidence |
|---|---|---|
| Claude `--max-turns 1` stop behavior and cost of a trivial run | [MEASURED] `error_max_turns`, 2 turns reported, $0.00076 | track-chat-b section 8a |
| Cost of the $5.64 example | [MEASURED by unit test], arithmetic on list prices | `CostTests` |
| AgentKit unit tests | [MEASURED] 30 tests, 0 failures, Docker `swift:latest` | see test log in final report |
| Latency p50/p95 per model | **not measured**; no reversed product has it (track-cost section 10) | |
| Tokens per KMP build-fix turn | [INFERENCE] tens of thousands in, thousands out; no per-task distribution exists | track-cost section 10 |
| Success rate per tier, value of Opus | **not measured** | |

Eval harness plan (M7 step 7, launch blocker for the router): N = 50 per tier over four KMP tasks (fix a failing unit test; add a shared expect/actual function; triage a Logcat or Simulator crash; explain a composable). Record wall-clock, input/cached/output tokens, pass@1 and cost. Output p50/p95 and pass@1 per tier. Command shape: `swift run agent-eval --tier haiku-5.5 --n 50 --suite kmp-4` [UNVERIFIED: the executable is not built yet].

### 8.8 Economical defaults for KMP developers

| Parameter | Default | Source |
|---|---|---|
| Rounds read / write | 25 / 80, hard cap 200 | Coucou `agents.ts:238-239`; ADR 0003 |
| Wrap-up | 3 tool-less rounds | Coucou `agents.ts:357` |
| Continue | x1.5 | VS Code `toolCallingLoop.ts:1451` |
| Time limit read / write | 20 / 60 min | Coucou `agents.ts:239-240` |
| Router | Haiku chat; Sonnet code; Opus on ask or confidence < 0.7; Fable explicit | 8.2 |
| Cache | on, 5 m TTL; read 0.05x (5.5) | C1, C2 |
| Compaction | 0.8 window; stop after 2 ineffective | OpenBot |
| Diff context | stat + 60k-char cap | Coucou |
| Budget per turn | none by default; `/budget X` sets it | design |
| Quota | warn 80 percent, stop 100 percent | Paperclip |
| Economy mode | auto at 90 percent | design [INFERENCE] |
| Telemetry | off | ADR 0009 |
| Money | int64 micro-USD, versioned table | C8 |

### Conflicts resolved in this section
- C1 [SUPERSEDED] "cache read 0.1x for 5.5 rows" -> 0.05x Sonnet/Opus 5.5, 0.025x Fable/Mythos, 0.1x default.
- C2 [SUPERSEDED] "worked example without cache write" -> write charged 1.25x (5 m) / 2x (1 h).
- C3 [SUPERSEDED] "Opus $5 / $25" -> Opus 5.5 $4 / $20.
- C5 [SUPERSEDED] "Codex has max_turns" -> none; token and thread bounds.
- C8 [SUPERSEDED] "integer cents as storage" -> int64 micro-USD.
- C9 [SUPERSEDED] "`packages/agent/src/rounds.ts` + pnpm test" -> Swift `RoundPolicy.swift` + `swift test`.

### Open validation items
- Provider API model id strings: UNVERIFIED.
- Escalation threshold 0.7, economy-mode round value 10, estimate formula bias: need the M7 eval harness.
- OpenBot v0.81.1 vs v0.81.3 cost files not diffed: `git diff v0.81.1 v0.81.3 -- <cost files>`.
- Billing of aborted streams: UNVERIFIED.
- OpenAI cache multipliers and price rows: not copied (not verified by track-business).

### Sources used in this section
- track-cost REPORT sections 3-14, sources S1-S9; track-business REPORT section 5, S6, S11, S17, S18
- track-chat-a REPORT section 3, 1.3; track-chat-b REPORT sections 4, 8a; track-ide REPORT section 5
- track-design `mockup-src/app.js` (`/rounds` clamp)
- Code: `packages/agent/**` in this repo (tests run in Docker, `swift:latest` 6.4.3)
- Provider docs: https://platform.claude.com/docs/en/build-with-claude/prompt-caching ; https://developers.openai.com/api/docs/guides/prompt-caching (accessed 2026-12-02 by track-cost)

## 9. Design system, layout, HTML mockup and stone mascot

Source track: `track-design/` (W7, DONE 2026-12-02). Synthesis re-ran every check on the copy in `kmp-ai-studio/apps/macos/mockup/` and fixed three defects (9.6). Full token and layout detail: `kmp-ai-studio/docs/design-system.md`; decision: ADR 0010.

### 9.1 What makes the chat feel modern (evidence-backed rules)

Each rule is tied to measured reference code or a measured value (track-design REPORT section 3):

1. One accent hue over neutral surfaces. OpenBot: `--openbot-bg-native-canvas: #141414; --openbot-accent: #007cf7` (`packages/brand/src/tokens.css:4-10,132` @ openbot d423a107). Paperclip: chroma-0 neutrals plus one primary (`ui/src/index.css:227-251` @ paperclip 0abb7834). Ours: jade-tinted neutrals plus jade primary; primary on surface 9.07:1 dark, 5.28:1 light.
2. Elevation by surface steps in dark mode (`--c-surface`, `-2`, `-3`), shadows only in light mode.
3. Radius scale 6 / 10 / 16. Composer and bubbles 16, matching Paperclip `--radius-task-composer: 16px` (`index.css:513`) and OpenBot `--openbot-radius-grouped: 16px`.
4. System font first (`-apple-system, 'SF Pro Text', system-ui`), UI 13px, chat 14.5px, line-height 1.55 (`styles.css:5-7`). No web font: Paperclip ships Inter (`index.css:157`); a macOS app does not need it.
5. Streaming is the primary micro-interaction: thinking mascot until the first token, token append at ~30 ms, Send becomes Stop, `Esc` stops, `aria-live="polite"`, reduced motion honored (`styles.css:243`).
6. Designed states: empty (mascot + 3 suggestions), loading (device skeleton 1.2 s), error (inline card, Retry), limit reached (Continue +50% / Stop), empty logs, empty event log.
7. Cost and rounds visible without a menu: strip above the composer (`Rodadas 3/25` + bar + Cancel), cost line under the composer, status bar repeats both.
8. Shortcuts shown as glyphs; handlers accept Cmd or Ctrl (`app.js:934` `e.metaKey || e.ctrlKey` in the track copy).
9. Color is never the only cue (V/D/I/W/E letters on log levels, text on errors).

Motion tokens copied as numbers, not code: Paperclip `--motion-ease-out-expo: cubic-bezier(0.16, 1, 0.3, 1); --motion-duration-instant: 80ms; --motion-duration-fast: 160ms` (`ui/src/motion-tokens.css:4-8`). Ours: `--ease-out cubic-bezier(.16,1,.3,1)`, 80 / 160 / 240 ms.

### 9.2 Palette (stone + jewel) and measured contrast

Neutrals basalt (dark) and marble (light); primary jade; secondary amethyst; accent citrine; states emerald, citrine, ruby, sapphire. Verbatim excerpt of the generated tokens (`apps/macos/mockup/src/tokens.palette.css`, 21 `--c-*` tokens):

```css
:root[data-theme="dark"] { --c-bg:#0E1312; --c-surface:#151C1A; --c-surface-2:#1D2724; --c-surface-3:#26322F;
  --c-border:#6B7F79; --c-border-subtle:#2A3733; --c-text:#E8EFED; --c-text-muted:#A3B3AE; --c-text-faint:#7F918B;
  --c-primary:#34D3A5; --c-on-primary:#04120D; --c-secondary:#B49CFF; --c-accent:#F3BE55;
  --c-success:#6FD87A; --c-warning:#F3BE55; --c-error:#FF7A88; --c-info:#79B2FF; --c-focus:#7FE8C8; }
```

Measured, synthesis re-run 2026-12-02: `python3 kmp-ai-studio/apps/macos/mockup/tools/contrast.py` -> last line `FAILS: 0` (closest pass: `primary #0B7A63 on surface-2 #E9EFED` = 4.53 against a 3.0 UI minimum).

| Pair | Dark | Light | Min |
|---|---|---|---|
| text / surface | 14.84 | 17.76 | 4.5 |
| text-faint / surface | 5.22 | 5.40 | 4.5 |
| on-primary / primary | 10.03 | 5.28 | 4.5 |
| error / surface | 6.92 | 6.45 | 4.5 |
| border / surface (control) | 4.07 | 3.45 | 3.0 |

Thresholds: WCAG 2.2 SC 1.4.3 (4.5:1 text) and SC 1.4.11 (3:1 UI components), w3.org Understanding pages, accessed 2026-12-02 by track-design.

Border decision: the first track draft used a dark border `#3B4B47` at 1.88:1 (FAIL); the token was split into `--c-border` (>= 3:1, controls) and `--c-border-subtle` (decorative). Paperclip's dark `--border: oklch(1 0 0 / 10%)` (`index.css:681-724`) is below 3:1 after alpha flattening [INFERENCE; validate: flatten 10% white over oklch(0.205 0 0) and run the pair through `contrast.py`].

### 9.3 Layout

Verbatim grid (`apps/macos/mockup/src/styles.css:57-58`):

```css
.app { display:grid; height:100vh; grid-template-columns:56px 264px minmax(520px,1fr) var(--dock-w); grid-template-rows:40px minmax(0,1fr) 24px;
  grid-template-areas:"title title title title" "rail side chat dock" "status status status status"; }
```

| Region | Size | Content | VS Code part (`layoutService.ts:22-32` @ vscode 045ab5fb) |
|---|---|---|---|
| Titlebar | 40 | workspace, palette `⌘⇧P`, theme, language | titlebar |
| Activity rail | 56 | chat, files, devices, GenUI, settings | activitybar |
| Sidebar | 264 | workspace switcher, New chat `⌘N`, sessions by day | sidebar |
| Chat | flex, min 520 | transcript, round strip, composer, model switcher, economy toggle, cost | editor |
| Right dock | 440, resizable | Devices (Android/iOS), Code, GenUI | auxiliarybar |
| Status bar | 24 | branch, target, rounds, session cost, locale, economy | statusbar |

Breakpoints `styles.css:248,256,265`: <=1199 dock overlay; <=899 sidebar to rail, dock bottom sheet; <=599 single column. Measured in synthesis with headless Chrome 1440x900: `scrollWidth > innerWidth` = false.

SwiftUI mapping: `NavigationSplitView` + `.inspector` (macOS 14) + 24pt status `HStack`. Tokens become a generated `Theme.swift` (M8 step 2), never hand-copied.

### 9.4 HTML mockup: required features and where they live

File: `kmp-ai-studio/apps/macos/mockup/index.html`, 143,110 bytes, built by `src/build.py` (inline CSS/JS/SVG + all locale JSON). Build output (measured): `OK: wrote .../index.html (143110 bytes); no external URLs`.

| Required feature | Code (in `apps/macos/mockup/src/`) | Runtime check (headless Chrome 1440x900, 2026-12-02) |
|---|---|---|
| Chat with fake streaming | `app.js:293` `streamInto()` | prompt "Rodar no Android" streamed a plan, a `gradle :composeApp:assembleDebug` tool row and a code block |
| Model switcher | `app.js:147-152` `MODELS`, `app.js:166` | Haiku 5.5 default with prices shown |
| Round control | `app.js:16` `DEFAULT_MAX_ROUNDS = 25`; `/rounds` parser `app.js:411` | strip read "Rondas 3/25" (es) after the run |
| Cost meter | `app.js:158` `costMicro()`, `app.js:184` `updateCost()` | "Mensaje 0,0011 US$ / Sesión 0,0011 US$", estimate for remaining rounds |
| Android + iOS tabs, mirroring placeholder | `app.js:485-550` | Android tab, "Pixel 8 API 35", placeholder "not running", Logcat chips V/D/I/W/E |
| GenUI panel, 3 sample components | `app.js:716` `renderGenUIInto()`, presets `app.js:734-741` (choice; form + metric + progress; table + metrics) | rendered in the GenUI tab |
| Theme toggle | `app.js:140` `data-theme` | dark/light/auto |
| pt-BR/en/es toggle | `template.html:49` `#sel-lang`; `app.js:812, 892` | 49 `data-i18n` nodes; 43 differ en vs pt-BR, 44 en vs es (rest are shared terms such as "GenUI", "Logcat") |
| Mascot, 3 moods, inline SVG | `mascot.svg.html` symbols `mascot-neutral`, `mascot-thinking` (line 27), `mascot-success` | 3 symbols present in DOM |

Console errors after the synthesis fix: 0 (before: 6, see 9.6).

### 9.5 Mascot: Berilo (pt-BR, es) / Beryl (en)

Original hexagonal beryl crystal: 6 facets with white/black overlays over `--c-primary`, face plate at 12% white (`mascot.svg.html`). Moods: neutral (round eyes, small smile), thinking (eyes up-right, raised brow, three animated citrine dots), success (arc eyes, open smile, citrine cheeks and spark). Colors are tokens, so the mascot follows the theme. Eye contrast 10.03:1 dark, 5.28:1 light.

Coucou is the charisma reference only. Coucou draws its mascot in code (`NotchBuddy/Sources/App/BotCanvasView.swift:4,24,29` @ coucou f374e781: `TimelineView(.animation(minimumInterval:...))` driving a `Canvas`); we copy the technique for the SwiftUI port, not the art; Coucou's `LICENSE-ASSETS.md` reserves name, art and sounds.

Usage guide (full: `kmp-ai-studio/docs/mascot.md`):

| Where | Mood | Size |
|---|---|---|
| Empty chat | neutral | 80 |
| Waiting for first token | thinking | 28 |
| Run finished toast | success | 28 |
| Error / limit card | neutral | 24-28 |
| Sidebar header | neutral | 24-28 |
| Popover (voice sheet) | all 3 | 56 |

Never in GenUI components, code blocks or destructive confirmations. Minimum 24px with face [INFERENCE: below 24 the face collapses; validate by rendering at 16 and 24px].

Voice per locale (native copy from `locales/*.json`, verbatim):

| Locale | Name | Voice | Line | Done |
|---|---|---|---|---|
| pt-BR | Berilo | direto, caloroso, um trocadilho de gema no máximo | "Se o código estiver bruto, a gente lapida junto." | "Ficou redondo." |
| en | Beryl | dry, concise, no exclamation marks | "Your code is fine. Mostly." | "Done. Nothing exploded." |
| es | Berilo | amable, neutro latinoamericano | "Si hay algo por mejorar, vamos a pulir esto juntos." | "Listo, quedó bien." |

### 9.6 Changes made during synthesis

1. SVG defect: `mascot.svg.html:14` used `<polyline points="48,10 48,49 81.9,29.5 M48,49 ...">`. `M` is not valid in `points`; Chrome logged 6 errors (`<polyline> attribute points: Expected number`). Replaced with `<path d="M48,10 L48,49 L81.9,29.5 M48,49 L48,88 M48,49 L14.1,29.5">`. After rebuild: 0 console errors.
2. Cost meter: `costMicro()` applied cache read 0.05x to every model. Price table (`packages/agent/Sources/AgentKit/Resources/price-table.json`, version 2026-12-02) sets Haiku 5.5 `cacheReadPermille: 100` (0.1x) and Sonnet/Opus 5.5 `50`. Now each model carries `crPermille` (`app.js:147-158`).
3. Single source of truth for strings: dictionaries moved from `mockup-src/locales/` to repo-root `kmp-ai-studio/locales/`; `build.py` and `test_i18n.py` read them there, the same files the Swift L10nKit tests read.

### Conflicts resolved in this section

- Cache read multiplier in the mockup cost meter: track-design `app.js` "cache read = 0.05x input price" for all models [SUPERSEDED] by the per-model price table (decisions.md C1/B10; Haiku 5.5 0.1x per track-cost section 3.1).
- Token count: an early synthesis draft of the M8 DoD said 18 tokens [SUPERSEDED]; measured 21 `--c-*` tokens in `tokens.palette.css`.

### Validation items

- Paperclip dark alpha border contrast after flattening (command in 9.2).
- Mascot legibility at 16px vs 24px (render test).
- Trademark search "Berilo"/"Beryl" (INPI, USPTO; classes 9 and 42).
- SwiftUI parity with the mockup: screenshots at 1440x900, dark and light (M8 step 8). Needs a Mac.

### Sources used in this section

- agent-studio `track-design/REPORT.md` sections 2-5, 10; `track-design/contrast-report.json`; `track-design/mockup-src/*` (2026-12-02)
- paperclipai/paperclip @ 0abb7834: `ui/src/index.css`, `ui/src/motion-tokens.css`, https://github.com/paperclipai/paperclip
- nightly-labs/openbot @ d423a107: `packages/brand/src/tokens.css`, https://github.com/nightly-labs/openbot
- coucou @ f374e781: `NotchBuddy/Sources/App/BotCanvasView.swift`, `LICENSE-ASSETS.md`
- microsoft/vscode @ 045ab5fb: `layoutService.ts` (via track-ide REPORT section 2)
- WCAG 2.2 Understanding 1.4.3 and 1.4.11: https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html, https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html (accessed 2026-12-02)
- Synthesis measurements: `contrast.py`, `build.py`, `test_i18n.py`, headless Chrome (playwright-core + google-chrome-stable), 2026-12-02

## 10. UI i18n spec with locale dictionaries

Decision: ADR 0011. Implementation: `kmp-ai-studio/locales/*.json` (shared by the app and the mockup), `kmp-ai-studio/packages/i18n` (L10nKit, Swift), `apps/macos/mockup/src/app.js:37-70` (JS runtime of the same subset). Milestone: `specs/M9-ui-i18n.md`.

### 10.1 Evidence from the surveyed tools

| Tool | i18n approach | Evidence | Verdict |
|---|---|---|---|
| OpenBot | documented i18n layer (`docs/i18n.md`) | track-chat-a REPORT section 5 @ openbot d423a107 | ideas only (PolyForm Noncommercial) |
| VS Code | NLS message bundles per extension, `vscode.l10n` API | track-ide REPORT section 5 @ vscode 045ab5fb | pattern: keys + bundles; we do not need its build tooling |
| Coucou | English UI strings in SwiftUI views | track-chat-b REPORT section 3 @ coucou f374e781 | avoid: no locale layer |
| Track-design mockup | flat-key JSON per locale, ICU subset, `Intl` formatting | `track-design/REPORT.md` section 11 | adopted, moved to repo root |

### 10.2 Dictionary schema

One file per locale: `locales/<bcp47>.json`, flat dot-separated keys, string values only, `meta.name` names the locale in its own language. Measured 2026-12-02: 3 files, 226 keys each, 6 plural keys.

```json
{ "meta.name": "Português (Brasil)",
  "chat.empty.title": "O que vamos construir hoje?",
  "sb.sessions": "{count, plural, =0 {Nenhuma sessão} one {# sessão} other {# sessões}}",
  "chat.done": "Terminou em {rounds, plural, one {# rodada} other {# rodadas}}. Custo da mensagem: {cost}." }
```

Key naming: `<area>.<element>[.<variant>]`, areas match UI regions (`tb` titlebar, `rail`, `sb` sidebar, `chat`, `rounds`, `cost`, `dev`, `gu` GenUI, `set` settings, `pal` palette, `mascot`). No sentence fragments: whole sentences with placeholders, so translators can reorder.

### 10.3 Message syntax (ICU subset)

| Form | Example | Notes |
|---|---|---|
| `{name}` | `Custo da mensagem: {cost}` | numbers in args are locale-formatted |
| `{n, plural, =N {..} one {# ..} other {..}}` | see above | exact `=N` first, then CLDR category, then `other`; `#` = formatted number |
| `{x, select, a {..} other {..}}` | `{platform, select, android {..} ios {..} other {..}}` | string selection |

CLDR cardinal rules used (unicode-org/cldr `common/supplemental/plurals.xml`, fetched 2026-12-02, verbatim conditions):

| Locale | one | many | Note |
|---|---|---|---|
| pt (pt-BR) | `i = 0..1` | `e = 0 and i != 0 and i % 1000000 = 0 and v = 0 or e != 0..5` | 0 is `one` in pt-BR: "0 rodada" |
| pt_PT | `i = 1 and v = 0` | same | differs from pt-BR |
| es | `n = 1` | same | `many` for exact millions |
| en | `i = 1 and v = 0` | none | |

Consequence: pt-BR strings that must read naturally at zero use `=0 {...}` (as `sb.sessions` does). Implemented in `packages/i18n/Sources/L10nKit/PluralRules.swift`, tested in `PluralRulesTests` (pt-BR 0/1/1.5/2/1,000,000; pt-PT; en; es).

### 10.4 Numbers, currency, dates

- Runtime formats; dictionaries never hold formatted numbers. JS: `Intl.NumberFormat`, `DateTimeFormat`, `RelativeTimeFormat` (track mockup `app.js:74`, `maximumFractionDigits: 4`). Swift: `L10nFormatters` (`Formatters.swift`).
- Money is int64 micro-USD everywhere (ADR 0009), shown with 2 to 4 fraction digits so sub-cent per-message cost is visible.
- Measured platform difference: on Linux swift-corelibs-foundation (Swift 6.4.3), `NumberFormatter` `.currency` ignored `maximumFractionDigits=4` and printed `$0.00` for 0.0011. `Decimal.FormatStyle.Currency(...).precision(.fractionLength(2...4))` printed `en -> $5.64 | $0.0011`, `pt-BR -> US$ 5,64 | US$ 0,0011`, `es -> 5,64 US$ | 0,0011 US$`. L10nKit uses the latter; `testCurrencyFromMicroUSD` asserts exact strings.

### 10.5 Fallback and resolution rules

Missing key: active -> base language (es-MX -> es) -> en -> key literal, one warning per key (`LocaleCatalog.chain(for:)`, `Localizer.lookup`). Measured in the mockup by track-design: deleting `chat.empty.title` from pt-BR rendered the English text; `nope.key` rendered `nope.key`.

Active locale (`LocaleResolver.resolve`):
1. Workspace override (`.kmp-ai-studio/config.json` `locale`, value `inherit` = skip).
2. User setting (Settings > Language; `auto`/`system` = skip).
3. System preferred languages (`Locale.preferredLanguages`): exact tag, then language prefix; pt-BR wins a Portuguese tie (pt-PT system -> pt-BR).
4. pt-BR.

Tests: `FallbackAndResolverTests` (6 resolver cases including workspace > user, `inherit`, `es-AR` -> es, `pt_PT` -> pt-BR, unsupported `de-DE` -> pt-BR, unshipped override `fr` -> pt-BR).

### 10.6 Language switcher, auto-detect, per-workspace override

- Mockup: titlebar `#sel-lang` (`template.html:49`), Settings `#set-lang` + workspace `#set-wslang` (`template.html:151-152`, `app.js:874`), effective locale computed at `app.js:892`, persisted in `localStorage` (`app.js:118-124`), default `pt-BR` on first run.
- App (M9): `Picker` in Settings (System + `catalog.codes` with `meta.name`), workspace `Picker` (Inherit + codes), active `Localizer` in an `@Observable` so all views re-render without restart.
- `config.json`: `locale` is `"auto"` or a BCP-47 tag (`kmp-ai-studio/config/config.schema.json`, property `locale`).

### 10.7 How GenUI components receive the locale

Host context carries `locale` with theme and tokens (`packages/genui/Sources/GenUIKit/HostContext.swift:11,17`: `init(theme:locale:displayMode:platform:tokens:)`), the same shape as MCP Apps host context in VS Code (`mcpToolCallUI.ts:313-345` @ vscode 045ab5fb, track-ide section 5) and OpenBot's `ui/notifications/host-context-changed` (`packages/contracts/src/chat-visual.ts:14-16`). Native catalog components take built-in labels (Cancel, Submit, Copy) from L10nKit; agent-authored text is rendered as authored; on locale change the host re-renders and, for the WKWebView escape hatch, posts a host-context-changed message. The mockup does the same: `buildHost()` returns `{ theme, locale, ... }` (`app.js:729`) and `renderGenUIInto` sets `container.dataset.locale` (`app.js:717`).

### 10.8 Mascot voice per locale

Native copy per locale, not translation (`locales/*.json` keys `mascot.*`; guide `docs/mascot.md`):
- pt-BR "Berilo": direto, caloroso, informal, no máximo um trocadilho de gema. "Oi, eu sou o Berilo. Falo direto e sem enrolação." / "Ficou redondo."
- en "Beryl": dry, concise, no exclamation marks. "I am Beryl. I keep it short." / "Done. Nothing exploded."
- es "Berilo": amable, neutro latinoamericano. "Hola, soy Berilo. Voy directo al grano." / "Listo, quedó bien."
A new locale writes its own `mascot.voice.*` lines; review checks tone, not literal equivalence.

### 10.9 Add a language in under 30 minutes (one file plus one test)

1. `cp locales/en.json locales/fr.json`
2. Translate values; set `"meta.name": "Français"`; keep `{placeholders}` and every plural `other {..}` branch; write native `mascot.*` lines.
3. Plural rule: French is already in `PluralRules.swift` (same CLDR rule as pt). A language not listed needs one `case` from `plurals.xml` plus one test.
4. Run the one test: `cd packages/i18n && swift test` (or the Docker command in `packages/i18n/README.md`). `LocaleParityTests` discovers `fr.json` by glob and fails on missing/extra keys, placeholder mismatch or a plural without `other`. Mockup equivalent: `python3 apps/macos/mockup/src/test_i18n.py`.
5. `python3 apps/macos/mockup/src/build.py`; the switcher lists `Français`. No code change.
Proof: track-design ran this with a throwaway `fr.json` (build 151,178 bytes, test OK, option present, file removed). Synthesis measured the current state: `Executed 17 tests, with 0 failures` (L10nKit, Docker swift:latest 6.4.3) and `keys per locale: [226, 226, 226]; plural keys: 6; OK`.

### 10.10 No hardcoded strings

Mockup: template uses `data-i18n` / `data-i18n-attr` only; track-design audit grep of literal `textContent`, `innerHTML`, `placeholder`, `aria-label` in `app.js` returned 0 user-facing hits. App: CI grep gate `rg -n 'Text\("[A-Za-z]' apps/macos/KMPAIStudio` must return 0 (M9 step 8); `Text(verbatim:)` only for code, paths and model output.

### Conflicts resolved in this section

- Fallback chain: brief says "pt-BR -> en"; track-design implemented "active -> en -> key". Both kept and generalized: active -> base language -> en -> key literal (decisions.md B12). Not a contradiction, no loser.
- Dictionary location: `track-design/mockup-src/locales/` [SUPERSEDED] by repo-root `kmp-ai-studio/locales/` as the single source of truth for app and mockup.

### Validation items

- macOS run of L10nKit tests (Foundation on macOS may format NBSP/currency differently from Linux; `testCurrencyFromMicroUSD` asserts exact strings): `cd kmp-ai-studio/packages/i18n && swift test` on a Mac.
- System auto-detect in the real app: `defaults write -g AppleLanguages '("es-AR")'`, relaunch, expect es; restore with `defaults delete -g AppleLanguages`.
- Native-speaker review of es copy and of pt-BR mascot voice before beta.

### Sources used in this section

- agent-studio `track-design/REPORT.md` section 11; `track-chat-a/REPORT.md` section 5; `track-ide/REPORT.md` section 5 (2026-12-02)
- Unicode CLDR plural rules: https://github.com/unicode-org/cldr/blob/main/common/supplemental/plurals.xml (fetched 2026-12-02)
- microsoft/vscode @ 045ab5fb `mcpToolCallUI.ts`; nightly-labs/openbot @ d423a107 `packages/contracts/src/chat-visual.ts`, `docs/i18n.md`
- Synthesis measurements: L10nKit `swift test` (17 tests, 0 failures), Foundation currency probe, `test_i18n.py`, headless Chrome toggle check (2026-12-02)

## 11. macOS blueprint plus phased MVP

Repo docs: `kmp-ai-studio/docs/architecture.md`, `docs/milestones.md`, `docs/mvp-1000-devs.md`. Decisions: ADR 0001 (native SwiftUI), 0002 (store), 0008 (telemetry and privacy). Specs: `specs/M0-repo-and-adrs.md`, `specs/M1-chat.md`.

### 11.1 Why native SwiftUI (ADR 0001)

| Evidence | Source |
|---|---|
| Claude Desktop is Electron + Vite: `resources/app.asar` with `.vite/build/index.pre.js` main and a 5.2 MB shared chunk | track-chat-b section 1.2, static read of 1.24012.9 |
| Linux repackage of Claude Desktop on this host: 214 MB on disk | `du -sh /opt/claude-desktop`, synthesis, 2026-12-02 (macOS bundle [UNVERIFIED]: `du -sh /Applications/Claude.app`) |
| Coucou: Swift 6 SwiftUI + AppKit, XcodeGen `NotchBuddy/project.yml`; Tauri 2 only for Windows/Linux | track-chat-b section 3, coucou f374e781 |
| Coucou release: XcodeGen -> Release build -> `notarytool` -> staple | `scripts/release.sh` L93-131 (track-chat-b section 10.3) |
| Paperclip and OpenBot are web stacks; Paperclip needs Postgres (embedded supervisor), listed by track-chat-a as "avoid for a desktop app" | track-chat-a sections 2.2, 2.5 |

Decision: one SwiftUI process, macOS 14+, Foundation-only Swift packages for all logic. Alternatives rejected: Electron (footprint, native modules needed anyway for ScreenCaptureKit, Keychain, TCC), Tauri 2 (still a web UI plus a Rust side for macOS-only features; kept as the Windows/Linux path), Compose Multiplatform desktop (JVM startup and memory [INFERENCE; validate with a packaged hello-world]), Coucou-style TypeScript sidecar (second runtime to sign and update).

### 11.2 Process model and modules

```
+---------------------------------------- KMPAIStudio.app (SwiftUI, macOS 14+) ----------------------------------------+
|  Views (Chat, Sidebar, Dock: Devices/Code/GenUI, Settings)  <- L10nKit (locales/*.json)  <- Theme.swift (tokens)       |
|        |  @Observable view models (MainActor)                                                                         |
|        v                                                                                                              |
|  AgentKit (actor AgentLoop) ---- events ----> Store (GRDB SQLite WAL)    GenUIKit (validate -> native view | WKWebView)|
|   | ModelProvider               ToolExecutor                                    DeviceKit (DeviceController)          |
+---|-----------------------------|-------------------------------------------------------|------------------------------+
    | HTTPS (BYOK, Keychain)      | Process (Foundation)                                  | Process / ScreenCaptureKit
    v                             v                                                       v
 api.anthropic.com           claude -p --output-format stream-json                    adb, emulator -no-window -grpc
 api.openai.com              codex app-server (JSON-RPC over stdio)                   xcrun simctl, idb / idb_companion
                             ./gradlew, xcodebuild                                    Simulator.app window (capture)
```

| Module | Path | Tests (Docker swift:latest 6.4.3, 2026-12-02) |
|---|---|---|
| AgentKit | `packages/agent` | `Executed 30 tests, with 0 failures` |
| GenUIKit | `packages/genui` | `Executed 22 tests, with 0 failures` |
| DeviceKit | `packages/devices` | `Executed 9 tests, with 0 failures` |
| L10nKit | `packages/i18n` | `Executed 17 tests, with 0 failures` |
| App | `apps/macos` (`project.yml`, XcodeGen) | not built yet; needs a Mac [UNVERIFIED] |

Provider adapters behind `ModelProvider` (`packages/agent/Sources/AgentKit/AgentLoop.swift:34`, `func complete(_ request: ModelRequest) async throws -> ModelResponse`):
1. Direct BYOK HTTPS (default). We own the loop, so the round counter and stop reasons are ours (ADR 0003).
2. `claude -p --output-format stream-json` subprocess for users on a Claude plan; `--max-turns` is a second guard (track-chat-a: Paperclip spawns `claude -p ... --dangerously-skip-permissions` without `--max-turns`, `board-chat.ts:255`; we pass it).
3. `codex app-server` JSON-RPC; Codex has no turns flag, bounded by token budget (`core/src/config/mod.rs:1323` @ codex 76d282a) and exec timeout; our round counter wraps it.

### 11.3 One message and one tool call through our stack

Event names are the real cases of `packages/agent/Sources/AgentKit/AgentEvent.swift` (wire methods in parentheses).

1. User presses Enter. `ChatViewModel` resolves limits (`Config.swift`: command > session > project > user > default 25), estimates cost with `CostEstimator` and the active `PriceTable` row, shows the estimate under the composer.
2. `AgentLoop.run` emits `turnStarted` (`turn/started`) -> store inserts a `turns` row; mascot switches to thinking.
3. Round 1: provider streams text. `itemStarted` (`item/started`) then `itemDelta` (`item/delta`) events; the view model batches deltas every 30-50 ms on the main actor; nothing is written yet.
4. Model requests `run_gradle(:composeApp:assembleDebug)`. If the tool needs approval, `approvalRequested` (`approval/requested`) shows a card; the decision is written to `audit_events`.
5. `ToolExecutor.execute` runs `./gradlew` through `Process`; output streams into a tool item. `itemCompleted` (`item/completed`) -> store inserts the `items` row (FTS updated by trigger).
6. Round counter increments after the model call and its tool calls finish (ADR 0003). If `rounds == maxRounds`, the loop stops with `round_limit` and the UI offers Continue (+50%, max 200) or Stop.
7. Round 2: model answers with a GenUI `build_result` envelope. GenUIKit validates (64 KiB cap, depth <= 6, closed catalog, ADR 0004) and the native view renders with the host context (theme, locale).
8. `turnCompleted(turnId, stopReason, usage, rounds)` (`turn/completed`) -> store updates `turns`, inserts one `usage_events` row (int64 micro-USD, `price_table_version`, `usage_kind`, `fallback`); cost meter and status bar update; mascot success toast.
9. Stop/Esc at any point cancels the Swift `Task`; `AgentLoop` maps cancellation to `user_cancel` (`StopReason.swift:9`, `AgentLoop.swift:84,110`); the partial item is saved as interrupted.

### 11.4 Persistence (ADR 0002)

GRDB.swift (MIT, "Copyright (C) 2015-2025 Gwendal Roué", https://github.com/groue/GRDB.swift LICENSE, accessed 2026-12-02), SQLite WAL at `~/Library/Application Support/KMPAIStudio/store.sqlite`. Tables `threads`, `turns`, `items`, `items_fts` (FTS5), `usage_events`, `audit_events`, `settings`. Items are written on `item/completed`; deltas stay in memory. Migrations via `DatabaseMigrator`, never edited after release. Raw provider transcripts are not stored by default (optional per-workspace debug JSONL).

Compared: Codex thread/turn/item over app-server with persisted rollouts (`RolloutBudgetConfig` L1432; on-disk format [UNVERIFIED]); Claude Code `.jsonl` transcripts resumable by session id (track-chat-b 1.2); OpenBot `node:sqlite` `DatabaseSync` (`agent-database-host.ts:4,113`); Paperclip Postgres. SwiftData/Core Data rejected: not testable from Foundation-only packages on Linux, no FTS5.

### 11.5 Security, permissions, privacy (ADR 0008)

- Keys in Keychain only (`kSecClassGenericPassword`, service `KMPAIStudio`), never in config, logs or the store. Coucou does the same for BYOK (track-chat-b section 3).
- Telemetry opt-in, off by default, counters only; no prompt, output, code, path, screenshot or key leaves the Mac except to the user's chosen model provider. Team/Enterprise sync metadata-only usage events.
- Hardened runtime, Developer ID, notarized (`xcrun notarytool submit --wait`, `xcrun stapler staple`).
- No App Sandbox: the app spawns `adb`, `emulator`, `xcrun`, `idb_companion`, `./gradlew` and user CLIs [INFERENCE; validate by enabling `com.apple.security.app-sandbox` in a test build and running `Process` on `/usr/bin/xcrun simctl list`].
- TCC: Screen Recording for ScreenCaptureKit Simulator capture (M5 live view; `NSScreenCaptureUsageDescription` in `apps/macos/project.yml`). Accessibility not needed when input goes through idb. Apple Events optional (raise the Simulator window).
- GenUI HTML escape hatch: WKWebView, no network, CSP `default-src 'none'` (ADR 0004).

### 11.6 Packaging and updates

XcodeGen spec `apps/macos/project.yml` (XcodeGen license MIT per GitHub license API, accessed 2026-12-02) -> `xcodebuild archive` -> Developer ID export -> notarize -> staple -> DMG -> Sparkle 2 appcast. Sparkle README: "Updates are verified using EdDSA signatures and Apple Code Signing" (https://github.com/sparkle-project/Sparkle, accessed 2026-12-02). `locales/` is bundled as a folder resource so adding a locale needs no code change (ADR 0011).

### 11.7 Performance targets (targets, not measurements)

| Metric | Target | Measure in M7 with |
|---|---|---|
| Cold start to interactive | < 1.0 s, Apple silicon | `os_signpost` main -> first chat frame; Instruments App Launch |
| Idle RSS, one empty thread | < 150 MB | `footprint KMPAIStudio` |
| App overhead on first token | < 50 ms over provider TTFT | signpost send -> first `itemDelta` rendered |
| Transcript scroll | 60 fps at 2,000 items | Instruments Animation Hitches |
| Device frames (poll MVP) | Android ~5 fps, iOS ~2-4 fps | DeviceKit frame counter; track-devices section 8 estimates [INFERENCE] |

### 11.8 Milestones M0-M9

| # | Milestone | Spec | Depends on | Effort (junior-days) | State at generation |
|---|---|---|---|---|---|
| M0 | Repo and ADRs | `specs/M0-repo-and-adrs.md` | none | 1 | ADRs 0001-0012 written; `scripts/test-all.sh` all PASS |
| M1 | Chat | `specs/M1-chat.md` | M0 | 6 | app shell not started |
| M2 | Agents with configurable rounds | `specs/M2-agents-configurable-rounds.md` | M1 | 2 | AgentKit ready |
| M3 | Unified billing | `specs/M3-unified-billing.md` | M1, M2, M7 estimator | 5-7 (+3-5 provider billing) | price table + usage events ready |
| M4 | Android devices | `specs/M4-android-devices.md` | M1 | 5 (week-1 MVP 2) | DeviceKit Android adapter ready |
| M5 | iOS devices | `specs/M5-ios-devices.md` | M1, M4 protocol | 5 (week-1 MVP 3) | DeviceKit iOS adapter ready |
| M6 | GenUI | `specs/M6-genui.md` | M1, M2 | 5 | GenUIKit ready |
| M7 | Cost and performance | `specs/M7-cost-and-performance.md` | M2, M3 | 4 | estimator ready |
| M8 | Design, mockup, mascot | `specs/M8-design-mockup-mascot.md` | M1 | 4 | mockup done; SwiftUI port pending |
| M9 | UI i18n | `specs/M9-ui-i18n.md` | M1, M8 | 3 | L10nKit + 3 dictionaries ready |

Total about 40-47 junior-days. Critical path to closed beta: M0 -> M1 -> M2 -> M4 -> M5 -> M8 -> M9; M3 and M6 in parallel by a second developer.

### 11.9 MVP plan for 1000 developers

Full plan: `kmp-ai-studio/docs/mvp-1000-devs.md`.

| Phase | Users | Length | Exit gate |
|---|---|---|---|
| Internal alpha | ~20 | 2 weeks | crash-free sessions >= 98%; no data-loss bug open; Stop within 1 s |
| Closed beta | ~200 | 4 weeks | crash-free >= 99%; p95 app overhead on first token < 50 ms; ledger cost visible; top 10 issues fixed |
| GA | 1000 | ongoing | weekly active >= 60% of seats; crash-free >= 99.5%; refund rate < 3% |

All gates are targets. Crash-free comes from opt-in data; report the opt-in rate with it.

Server side stays small: website + checkout, license/seat service (offline grace 14 days), Sparkle feed on static hosting, opt-in telemetry and crash endpoints, Team workspace service after GA. Under BYOK, model traffic never passes through our servers.

Cost at 1000 developers [INFERENCE, arithmetic shown]:
- BYOK infra: update egress = 40 MB DMG target x 1000 users x 2 releases/month = 80 GB/month, priced at the CDN's per-GB rate (quote needed); license checks about 30,000 small requests/month; Apple Developer Program fee (https://developer.apple.com/programs/, re-check before budgeting).
- Revenue at 1000 Starter seats: 1000 x $19 = $19,000/month list.
- Token spend per seat-month (the user's bill under BYOK). Worked example from section 4.5: 2.0M input at 70% cache hit plus 0.4M output, with the 0.6M uncached input written once at the 5-minute tier (1.25x). Prices from `price-table.json` 2026-12-02. Results: Haiku 5.5 $0.289; Sonnet 5.5 0.6M x $2 x 1.25 + 1.4M x $0.10 + 0.4M x $10 = $5.64; Opus 5.5 $11.28.
- Managed pool (Team, only after partner agreements): $12/seat/month pooled credit. At the Sonnet example, 1000 seats consume $5,640 of the $12,000 pool. A user at 10x volume costs $56.40: $12 comes from the pool and the remaining $44.40 is overage, billed at list + 15% = $51.06. The admin hard cap bounds our exposure.

Support: assume 5% of active users open a ticket per month = 50/month [INFERENCE]; expected top causes are emulator/Simulator setup, TCC Screen Recording, API 401/429 and Gradle sync. Mitigation: preflight checks (ADR 0012) and error cards with copyable fix commands, docs in pt-BR/en/es.

Success metrics: weekly active / seats; turns per active dev; stop-reason mix (`completed`, `round_limit`, `user_cancel`); median and p90 cost per active dev; time from new KMP project to running on Android and iOS (target < 10 minutes on a prepared Mac); crash-free sessions.

### Conflicts resolved in this section

- An early synthesis draft of 11.9 and of `docs/mvp-1000-devs.md` used the track-business figures "Sonnet 5.5 $5.34, Haiku 5.5 $0.27, Opus 5.5 $10.68". These are [SUPERSEDED] by section 4.5 (C2): they leave out the 1.25x cache-write premium on the 0.6M uncached input. The current figures are $5.64, $0.289 and $11.28, and `CostTests.testSonnet55Example` asserts $5.64.
- Coucou persistence: an early ADR 0002 draft said "no chat database; state in memory and settings files" [SUPERSEDED]. Track-chat-b does not document it; now marked [UNVERIFIED] with the validation grep.
- Codex persistence: an early ADR 0002 draft stated "JSONL rollout files" as fact [SUPERSEDED]; track-chat-b cites only `RolloutBudgetConfig`; format marked [UNVERIFIED] with `ls -R ~/.codex/sessions`.

### Validation items

- Build the app shell on a Mac: `cd kmp-ai-studio/apps/macos && xcodegen generate && xcodebuild -scheme KMPAIStudio -destination 'platform=macOS' build`.
- CI runner label and Swift version on GitHub Actions `macos-14` (first CI run of `scripts/test-all.sh`).
- App Sandbox inference (11.5) and every performance target (11.7) need measurement in M7.
- Claude Desktop macOS bundle size.

### Sources used in this section

- agent-studio `track-chat-b/REPORT.md` sections 1.2, 2, 3, 10.3; `track-chat-a/REPORT.md` sections 2.2, 2.5, 7.1-7.2; `track-devices/REPORT.md` sections 6, 8; `track-business/REPORT.md` sections 4-6 (2026-12-02)
- GRDB.swift: https://github.com/groue/GRDB.swift (LICENSE, README; accessed 2026-12-02)
- Sparkle: https://github.com/sparkle-project/Sparkle (README; accessed 2026-12-02)
- XcodeGen: https://github.com/yonaskolb/XcodeGen (license via GitHub API; accessed 2026-12-02)
- Apple notarization: https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution ; Keychain Services: https://developer.apple.com/documentation/security/keychain_services
- Synthesis measurements: `scripts/test-all.sh` summary, `du -sh /opt/claude-desktop` (2026-12-02)

## 12. List of generated ADRs and new repo files

Repo root: `/home/lomartins/research/agent-studio/kmp-ai-studio/` (generated, not committed; `git init` is M0 step 1). File list produced by `find . -type f` on 2026-12-02 (GenUI test fixtures under `packages/genui/Tests/GenUIKitTests/Fixtures/` omitted: 19 files).

### 12.1 ADRs

The brief mandates 11 ADRs (0001-0011). ADR 0012 was added because the KMP IDE scope decision constrains M1-M5. Every ADR has the sections Status, Context, Decision, Considered alternatives, Consequences, and Links to code and sources.

| ADR | File | Decision (one line) |
|---|---|---|
| 0001 | `0001-native-swiftui-vs-tauri-vs-electron.md` | Native SwiftUI, macOS 14+, Foundation-only Swift packages; no Electron/Node; Developer ID + notarization, no App Sandbox, Sparkle updates. |
| 0002 | `0002-chat-store-and-persistence.md` | GRDB SQLite (WAL) with Codex-style thread/turn/item tables, FTS5 search, int64 micro-USD money columns, numbered migrations. |
| 0003 | `0003-agent-loop-and-round-limit.md` | Own agent loop in AgentKit; counts rounds (model call + its tools), default 25, precedence command > session > project > user > default; stop reasons are a closed enum. |
| 0004 | `0004-genui-protocol.md` | Versioned JSON envelope over a closed 11-component native catalog, validated before render; MCP Apps `ui://` HTML only in a sandboxed WKWebView escape hatch. |
| 0005 | `0005-android-device-strategy.md` | Headless AVD + adb (screencap polling, input, logcat) in week 1; scrcpy/gRPC live stream later; one `DeviceController` protocol. |
| 0006 | `0006-ios-device-strategy.md` | `xcrun simctl` (screenshot polling, openurl, log stream) + idb for input in week 1; ScreenCaptureKit live view as stretch. |
| 0007 | `0007-business-plans-and-byok.md` | BYOK default on all plans; Starter $19, Team $39, Enterprise from $79 per seat; managed pool only under a partner agreement. |
| 0008 | `0008-telemetry-and-privacy.md` | Local-first ledger; telemetry opt-in and counters only; no content leaves the Mac except to the chosen model provider; keys in Keychain. |
| 0009 | `0009-cost-and-performance-optimization.md` | int64 micro-USD, versioned price table, economy defaults (Haiku 5.5 first, escalate by rule), cache-aware estimates, measured p50/p95 per model. |
| 0010 | `0010-design-system-layout-and-mascot.md` | Stone + jewel tokens with measured AA contrast, 5-region layout, original mascot Berilo/Beryl with 3 moods. |
| 0011 | `0011-ui-i18n-strategy.md` | Flat-key JSON per locale at `locales/`, ICU subset, CLDR plurals, fallback active -> base -> en -> key, pt-BR default; add a locale with one file and one test. |
| 0012 | `0012-kmp-ide-scope-no-embedded-editor.md` | No embedded editor or kotlin-lsp in MVP; wizard, preflight, run on Android/iOS, unified logs, "Open in Android Studio/Xcode" for debugging. |

### 12.2 Specs (one per milestone)

Every spec has these sections: Goal, Prerequisites, numbered Steps with commands, Expected result, Troubleshooting, and Definition of Done. Order, dependencies and effort are in section 11.8 and `docs/milestones.md`.

### 12.3 All files (109)

| File | Purpose |
|---|---|
| `.github/workflows/ci.yml` | CI: test-all.sh on ubuntu-latest and macos-14 [UNVERIFIED until first push] |
| `.gitignore` | build outputs and Xcode artifacts |
| `README.md` | KMP AI Studio |
| `apps/macos/README.md` | apps/macos |
| `apps/macos/mockup/README.md` | HTML mockup (apps/macos/mockup) |
| `apps/macos/mockup/index.html` | built self-contained mockup (143,110 bytes) |
| `apps/macos/mockup/src/app.js` | mockup runtime: streaming, rounds, cost, devices, GenUI, i18n |
| `apps/macos/mockup/src/build.py` | inlines CSS/JS/SVG/locales into index.html; rejects external URLs |
| `apps/macos/mockup/src/mascot.svg.html` | mascot SVG symbols: neutral, thinking, success |
| `apps/macos/mockup/src/styles.css` | mockup layout and non-color tokens |
| `apps/macos/mockup/src/template.html` | mockup markup with data-i18n keys |
| `apps/macos/mockup/src/test_i18n.py` | locale parity, placeholder and plural test |
| `apps/macos/mockup/src/tokens.palette.css` | generated color tokens (light, dark) |
| `apps/macos/mockup/tools/contrast.py` | palette source of truth + WCAG contrast check (--emit-css) |
| `apps/macos/project.yml` | XcodeGen spec for app + tests [UNVERIFIED build] |
| `config/config.example.json` | example config |
| `config/config.schema.json` | config.json JSON Schema (rounds, budget, locale, telemetry, ...) |
| `docs/adr/0001-native-swiftui-vs-tauri-vs-electron.md` | ADR 0001: Native SwiftUI vs Tauri vs Electron |
| `docs/adr/0002-chat-store-and-persistence.md` | ADR 0002: Chat store and persistence |
| `docs/adr/0003-agent-loop-and-round-limit.md` | ADR 0003: Agent loop and configurable round limit |
| `docs/adr/0004-genui-protocol.md` | ADR 0004: GenUI protocol |
| `docs/adr/0005-android-device-strategy.md` | ADR 0005: Android device strategy |
| `docs/adr/0006-ios-device-strategy.md` | ADR 0006: iOS Simulator strategy |
| `docs/adr/0007-business-plans-and-byok.md` | ADR 0007: Business plans and BYOK |
| `docs/adr/0008-telemetry-and-privacy.md` | ADR 0008: Telemetry and privacy |
| `docs/adr/0009-cost-and-performance-optimization.md` | ADR 0009: Cost and performance optimization |
| `docs/adr/0010-design-system-layout-and-mascot.md` | ADR 0010: Design system, layout and mascot |
| `docs/adr/0011-ui-i18n-strategy.md` | ADR 0011: UI i18n strategy |
| `docs/adr/0012-kmp-ide-scope-no-embedded-editor.md` | ADR 0012: KMP IDE scope, no embedded editor |
| `docs/adr/README.md` | Architecture Decision Records |
| `docs/architecture.md` | Architecture |
| `docs/business-plans.md` | Business plans |
| `docs/design-system.md` | Design system |
| `docs/kmp-ide-blueprint.md` | KMP IDE blueprint |
| `docs/mascot.md` | Mascot: Berilo (pt-BR, es) / Beryl (en) |
| `docs/milestones.md` | Milestones M0-M9 |
| `docs/mvp-1000-devs.md` | MVP plan for 1000 developers |
| `locales/en.json` | UI dictionary, fallback locale (226 keys) |
| `locales/es.json` | UI dictionary (226 keys) |
| `locales/pt-BR.json` | UI dictionary, default locale (226 keys) |
| `packages/agent/Package.swift` | SwiftPM manifest (Foundation only) |
| `packages/agent/README.md` | AgentKit |
| `packages/agent/Sources/AgentKit/AgentEvent.swift` | "agent_message" / "tool_call" / "tool_result" |
| `packages/agent/Sources/AgentKit/AgentLoop.swift` | false during wrap-up: the provider must not offer tools. |
| `packages/agent/Sources/AgentKit/Config.swift` | Slash commands typed in the composer: `/rounds N`, `/budget X` (X in USD). |
| `packages/agent/Sources/AgentKit/CostEstimator.swift` | Prefix not cached: input is written to the cache once (5-minute or 1-hour tier). |
| `packages/agent/Sources/AgentKit/Money.swift` | Non-negative integer money, 1 USD = 1_000_000 micro-USD (decision C8; Paperclip exactCents semantics: no negat |
| `packages/agent/Sources/AgentKit/PriceTable.swift` | [UNVERIFIED] no track source lists API model id strings. Validate against the provider models endpoint. |
| `packages/agent/Sources/AgentKit/Resources/price-table.json` | versioned price table, micro-USD per MTok (2026-12-02) |
| `packages/agent/Sources/AgentKit/RoundPolicy.swift` | Single source of truth for the agent round limit (ADR 0003). |
| `packages/agent/Sources/AgentKit/StopReason.swift` | Why a turn ended. Raw values are the wire/UI strings (ADR 0003). |
| `packages/agent/Sources/AgentKit/Usage.swift` | Five-bucket token record (OpenBot usage-collection.ts normalized shape; track-cost REPORT section 5.1). |
| `packages/agent/Sources/AgentKit/UsageEvent.swift` | One ledger row per model call (table `usage_events`, ADR 0002/0009). |
| `packages/agent/Tests/AgentKitTests/AgentLoopTests.swift` | Scripted provider: `script(callIndex, request)` decides the response. |
| `packages/agent/Tests/AgentKitTests/ConfigTests.swift` | config precedence and `/rounds` override tests |
| `packages/agent/Tests/AgentKitTests/CostTests.swift` | 0.6M cache-write at 1.25x + 1.4M cache read at 0.05x + 0.4M output on Sonnet 5.5 = $5.64. |
| `packages/agent/Tests/AgentKitTests/RoundPolicyTests.swift` | round limit defaults and clamping tests |
| `packages/devices/Package.swift` | SwiftPM manifest (Foundation only) |
| `packages/devices/README.md` | DeviceKit |
| `packages/devices/Sources/DeviceKit/AndroidController.swift` | adb / emulator argv builders. Every string is a pure function so tests assert exact argv. |
| `packages/devices/Sources/DeviceKit/Device.swift` | Raw platform state: adb "device" / "offline" / "unauthorized"; simctl "Booted" / "Shutdown". |
| `packages/devices/Sources/DeviceKit/DeviceController.swift` | Android keycode name or number ("KEYCODE_BACK", "4"); iOS: idb button name ("HOME") or keycode. |
| `packages/devices/Sources/DeviceKit/DeviceState.swift` | Placeholder contract from track-design REPORT section 9: state idle/booting/streaming/error, |
| `packages/devices/Sources/DeviceKit/IOSSimulatorController.swift` | idb (track-devices REPORT section 5, fbidb.io/idb/commands). `--udid` selects the target. |
| `packages/devices/Sources/DeviceKit/ProcessRunner.swift` | Handle for a long-running process (log stream). `cancel()` terminates it. |
| `packages/devices/Tests/DeviceKitTests/DeviceKitTests.swift` | Records argv and returns scripted results. Fixtures under Fixtures/ are SYNTHETIC (modeled on the documented o |
| `packages/genui/Package.swift` | SwiftPM manifest (Foundation only) |
| `packages/genui/README.md` | GenUIKit |
| `packages/genui/Sources/GenUIKit/Catalog.swift` | closed 11-component catalog and per-prop rules (links https only) |
| `packages/genui/Sources/GenUIKit/EventBridge.swift` | What the webview or native component posts to the host. |
| `packages/genui/Sources/GenUIKit/GenUIMessage.swift` | v1 envelope types and a minimal JSON tree (no NSNumber ambiguity) |
| `packages/genui/Sources/GenUIKit/HostContext.swift` | Context delivered to every GenUI surface (native or MCP Apps iframe). Shape follows track-design REPORT sectio |
| `packages/genui/Sources/GenUIKit/Renderer.swift` | Native catalog renderer (stub). One SwiftUI view per catalog component; all text goes through `Text` |
| `packages/genui/Sources/GenUIKit/StreamingAssembler.swift` | Merges partial messages (same id) into one surface. Partial = shallow prop merge, later keys win. |
| `packages/genui/Sources/GenUIKit/Validator.swift` | Structural + semantic validator. No JSON Schema library: the catalog table is the schema. |
| `packages/genui/Sources/GenUIKit/WebViewConfig.swift` | Constants for the MCP Apps `ui://` escape hatch (ADR 0004). Values copied from OpenBot |
| `packages/genui/Tests/GenUIKitTests/GenUIKitTests.swift` | MARK: bridge |
| `packages/genui/schema/components/build_result.schema.json` | build_result |
| `packages/genui/schema/components/choice.schema.json` | choice |
| `packages/genui/schema/components/confirm.schema.json` | confirm |
| `packages/genui/schema/components/device_action.schema.json` | device_action |
| `packages/genui/schema/components/diff_summary.schema.json` | diff_summary |
| `packages/genui/schema/components/form.schema.json` | form |
| `packages/genui/schema/components/logs_excerpt.schema.json` | logs_excerpt |
| `packages/genui/schema/components/metric_row.schema.json` | metric_row |
| `packages/genui/schema/components/progress.schema.json` | progress |
| `packages/genui/schema/components/quick_replies.schema.json` | quick_replies |
| `packages/genui/schema/components/table.schema.json` | table |
| `packages/genui/schema/genui-message.schema.json` | GenUI message envelope v1 |
| `packages/i18n/Package.swift` | SwiftPM manifest (Foundation only) |
| `packages/i18n/README.md` | L10nKit (packages/i18n) |
| `packages/i18n/Sources/L10nKit/Formatters.swift` | Numbers, currency and dates always go through Foundation formatters with the active locale. |
| `packages/i18n/Sources/L10nKit/LocaleCatalog.swift` | One locale file: `locales/<bcp47>.json`, flat dot-keys, string values only. |
| `packages/i18n/Sources/L10nKit/Localizer.swift` | Resolves which locale is active. Precedence (ADR 0011): |
| `packages/i18n/Sources/L10nKit/MessageFormat.swift` | Argument value for a message. Literals work directly: `["count": 3, "name": "Ana"]`. |
| `packages/i18n/Sources/L10nKit/PluralRules.swift` | CLDR cardinal plural rules for the shipped languages. |
| `packages/i18n/Tests/L10nKitTests/L10nKitTests.swift` | CLDR plurals.xml (unicode-org/cldr main, fetched 2026-12-02): pt one = i = 0..1 |
| `packages/i18n/Tests/L10nKitTests/LocaleParityTests.swift` | Repo-root `locales/` (single source of truth for the app and the mockup). |
| `scripts/test-all.sh` | runs all package tests, i18n parity and contrast |
| `specs/M0-repo-and-adrs.md` | M0: Repo and ADRs |
| `specs/M1-chat.md` | M1: Chat |
| `specs/M2-agents-configurable-rounds.md` | M2: Agents with a configurable round limit |
| `specs/M3-unified-billing.md` | M3: Unified billing and metering |
| `specs/M4-android-devices.md` | M4: Android devices |
| `specs/M5-ios-devices.md` | M5: iOS Simulator devices |
| `specs/M6-genui.md` | M6: GenUI catalog, validator, renderer and bridge |
| `specs/M7-cost-and-performance.md` | M7: Cost metering, routing and performance |
| `specs/M8-design-mockup-mascot.md` | M8: Design system, HTML mockup and mascot |
| `specs/M9-ui-i18n.md` | M9: UI i18n (pt-BR default, plus en and es) |

### 12.4 Verification of the generated repo

`./scripts/test-all.sh` output on 2026-12-02 (Linux, Docker `swift:latest`, Swift 6.4.3):

```
agent        PASS  Executed 30 tests, with 0 failures
genui        PASS  Executed 22 tests, with 0 failures
devices      PASS  Executed 9 tests, with 0 failures
i18n         PASS  Executed 17 tests, with 0 failures
mockup-i18n  PASS  OK: i18n files consistent
contrast     PASS  FAILS: 0
```

Not verified on this host: `xcodegen generate` and `xcodebuild` for `apps/macos` (needs macOS), and GitHub Actions CI `.github/workflows/ci.yml` (needs the repo pushed).

## 13. Sources with links

Primary sources first: repositories at the pins in section 2.3, then official docs and pricing pages. The access date is 2026-12-02 unless an entry says otherwise. Each track's source list is reproduced verbatim below; only the headings were demoted. Source IDs (S1, S-L1, ...) are the IDs used inside each track report.

### 13.1 Chat A: OpenBot, Paperclip (`track-chat-a/sources.md`)

#### sources (track-chat-a)
All paths are relative to the cloned trees (shallow clones, 2026-12-02) at ~/.hermes/cache/scratch/src/.

##### OpenBot @ d423a107d95c1c067b6501ab90f0e2b9d18bb513 (https://github.com/nightly-labs/openbot)
- README.md, LICENSE (PolyForm Noncommercial 1.0.0), package.json (v0.81.3), AGENTS.md
- docs/architecture/agents.md, providers.md, session-truth.md; docs/i18n.md
- src/backend/app-server-client.ts (turn/start, turn/steer, turn/interrupt)
- src/backend/acp-client.ts, acp-connection.ts, acp-session-steering.ts
- src/backend/agent-service.ts (userSendKey, receiptForKey)
- src/backend/agent/drain-scheduler.ts, context-compaction.ts, cache-expiry-compaction.ts, finish-check.ts, openbot-tool-router.ts, chat-visual-preview.ts
- src/backend/migrations/0008-baseline.ts
- packages/contracts/src/ui-blocks.ts, chat-visual.ts, chat-preview.ts
- packages/i18n/src/*, packages/i18n/untranslated.json

##### Paperclip @ debfa75a7a851efa92a3757572c1669008e73776 (https://github.com/paperclipai/paperclip)
- README.md, LICENSE (MIT)
- doc/acp-run-lifecycle.md, doc/architecture/durable-continuation-scheduler.md
- server/src/services/budgets.ts, heartbeat.ts, costs.ts, budget-reservations.ts
- server/src/agent-run-cancellation.ts
- packages/shared/src/constants.ts (budget scopes, run and wakeup statuses, adapter types)
- packages/db/src/schema/budget_policies.ts, automatic_run_brakes.ts
- packages/adapter-utils/src/types.ts (ServerAdapterModule, AdapterExecutionResult)
- packages/adapters/claude-local/src/server/execute.ts (lines 448, 897), src/index.ts, src/ui/build-config.ts
- ui/src/components/HtmlArtifactPreview.tsx
- ui/src/i18n/{index.ts,locales.ts,locales/*.json}

##### Added in hardening pass (2026-12-02)
- OpenBot: src/backend/agent-data/agent-database-host.ts, openbot-database.ts, src/main/content-security-policy.ts, src/main/start.ts, packages/ui/src/features/conversation/ChatVisual.tsx, CodePreview.tsx, src/backend/browser-tools.ts, browser-script.ts, package.json, .github/workflows/
- Paperclip: server/src/routes/board-chat.ts, ui/src/pages/BoardChat.tsx, ui/src/components/ChatComposer.tsx, pnpm-workspace.yaml, package.json scripts, .github/workflows/

##### Not read (flagged)
- OpenBot docs/architecture/events.md; Paperclip agent-chat-messages.ts beyond route signature; OpenBot visual bootstrap script body (BOOTSTRAP constant). No app was launched.

### 13.2 Chat B: Claude Desktop, Codex, Coucou (`track-chat-b/sources.md`)

#### sources (track-chat-b), accessed 2026-12-02

##### Code read locally
- S1 openai/codex @76d282a (shallow clone, ~/.hermes/cache/scratch/codex): codex-rs/core/src/session/turn.rs, core/src/config/mod.rs, core/src/exec.rs, core/src/tools/handlers/, app-server-protocol/src/protocol/common.rs, app-server-protocol/src/protocol/v2/turn.rs, app-server/README.md, exec/src/exec_events.rs, protocol/src/protocol.rs (AskForApproval), README.md. License Apache-2.0.
- S2 Louis-CFM/coucou @f374e781 (~/labs/coucou-src): CLAUDE.md, README.md, docs/AGENTS.md, docs/SPEC.md, NotchBuddy/Sources/App/{HookServer,ApprovalQueue,CLIRelay,CLIRelayRun,ClaudeService,ClaudePlanGauge,ClaudeDesktopChat,ClaudeDesktopChatWatcher,ClaudeHost,ClaudeSettingsFile,PillSessionRegistry}.swift, NotchBuddy/Sources/App/PhoneLink/InstructionRunner.swift, brain/src/agents.ts, brain/src/digest.ts. MIT code; LICENSE-ASSETS.md for assets.
- S3 modelcontextprotocol/ext-apps @87bcdc8 (2026-11-25), specification/draft/apps.mdx (SEP-1865).
- S4 local binaries: `claude --help` (2.1.333), `codex --version` (0.128.0), `codex app-server --help`.

##### Documentation (Claude)
- https://code.claude.com/docs/en/desktop
- https://code.claude.com/docs/en/desktop-ios-simulator
- https://code.claude.com/docs/en/hooks
- https://code.claude.com/docs/en/cli-reference
- https://code.claude.com/docs/en/headless
- https://code.claude.com/docs/en/agent-sdk/agent-loop
- https://github.com/modelcontextprotocol/mcpb (README, MANIFEST.md, src/index.ts)
- https://modelcontextprotocol.io/docs/develop/connect-local-servers
- https://github.com/modelcontextprotocol/ext-apps

##### Documentation (OpenAI)
- https://learn.chatgpt.com/docs/codex/ide.md
- https://learn.chatgpt.com/docs/app.md
- https://learn.chatgpt.com/docs/agent-approvals-security.md
- https://github.com/openai/codex

##### Not verified / not fetched
- Claude Desktop binary internals; Claude chat-tab storage; exact claude_desktop_config.json path; Claude/OpenAI pricing (track-business).

### 13.3 Business plans and terms (`track-business/sources.md`)

#### Sources (track-business, W3)

Retrieved 2026-12-02 (container clock, -03). Prices are list prices as published on that date, USD, excluding tax. Cache copies are under ~/.hermes/cache/web/ (not part of the repo).

##### Anthropic / Claude
- S1 https://claude.com/pricing (Individual, Team & Enterprise, API tabs). Plan prices, usage tiers, Fable usage credits, monthly API credits per plan, feature matrix (SSO, audit logs, data retention, usage analytics, model training opt-out).
- S2 https://claude.com/pricing/team. Team: standard seat $20/seat/mo annual ($25 monthly); premium seat $100 annual ($125 monthly); "for teams of 2 to 150"; up to $500/mo pooled API credits; SSO, audit logs, usage analytics, and custom retention listed as not included on Team in the matrix. Cached: ~/.hermes/cache/web/claude.com-91938da1376b2fe8.cache.md (lines 190-240).
- S3 https://claude.com/pricing/enterprise. Enterprise: $20/seat/mo + usage at API rates, 20-seat minimum, billed annually; SSO/SCIM, audit logs, Compliance API, spend limits per user/org; data retention controls and OTEL monitoring Enterprise-only. Cached: ~/.hermes/cache/web/claude.com-*.cache.md (lines 1-60 region).
- S4 https://platform.claude.com/docs/en/about-claude/pricing. Per-MTok API prices. Used: Sonnet 5 $2 in / $10 out; Opus 5 $5 / $25; Fable 5 $10 / $50; Haiku 4.5 $1 / $5. Cache-hit price shown as $0.20 for Sonnet 5 (0.1x base, see [INFERENCE] in REPORT). Sonnet 5.5, Opus 5.5, Haiku 5.5 rows were not captured in the extract; re-check before use.
- S5 https://support.claude.com/en/articles/11647753-how-do-usage-and-length-limits-work. Usage limits (5h and weekly windows) vs length limits. Page is short; the detailed limits table was not retrieved.
- S6 https://www.anthropic.com/legal/commercial-terms, section D.4 Use Restrictions: no access to build a competing product, no training competing models, no reselling the Services "except as expressly approved by Anthropic"; no reverse engineering.
- S7 Pro/Max/Ultra plans from S1 (Pro $17 annual / $20 monthly; Max $100; Ultra $200). Ultra was listed on the pricing page with "10x Pro usage every week".

##### OpenAI / ChatGPT
- S8 https://openai.com/chatgpt/pricing/. Individual: Free $0, Go $8, Plus $20, Pro from $100 (three usage tiers). Business and Enterprise tabs. Pro includes up to $500 monthly API credits (conditions apply).
- S9 https://chatgpt.com/business/pricing. Business: Standard seat $20/mo annual ($25 monthly); Premium seat $100/mo annual ($125 monthly); SAML SSO, MFA; no training on business data by default; up to $500/mo API credits per workspace. Enterprise: contact sales; SCIM, EKM, user analytics, domain verification, RBAC, custom retention.
- S10 https://openai.com/api/pricing/. Per-MTok API pricing (tiers not mapped to model names in this extract). Enterprise: data residency and Scale Tier via sales.
- S11 https://openai.com/policies/business-terms/. Section 3.1: no sharing or reselling access to the Account. Section 5.2: third-party audit reports on request. Definition of Usage Limits.
- S12 Help-center reference cited on S9: ChatGPT Team/Business is for "teams of 2 to 200 employees" (help.openai.com article 8792828, not fetched directly; quoted from S9 page footnote).

##### GitHub Copilot
- S13 https://docs.github.com/en/copilot/get-started/plans. Free, Pro $10, Pro+ $39, Max $100 (individual); Business $19 per granted seat per month (1,900 AI credits per user per month); Enterprise $39 per granted seat per month (3,900 credits). Copilot access for Enterprise Cloud: $0 for licensed users, $10/user/mo standalone.
- S14 https://github.com/features/copilot/plans. Pro/Pro+/Max feature list; Pro+ lists audit logs in the individual column (see Contradictions in REPORT). Footnote: SAML SSO for organizations on GitHub Enterprise Cloud.
- S15 https://docs.github.com/en/copilot/concepts/billing/copilot-requests. Legacy premium-request model: Pro 300 requests/mo, Pro+ 1,500/mo, additional requests $0.04 each. Coexists with "GitHub AI Credits" in S13. Treat as in transition.
- S16 https://docs.github.com/en/site-policy/github-terms/github-copilot-product-specific-terms. HTTP 404 at retrieval time. GitHub Copilot product terms NOT verified.

##### Not retrieved (gaps)
- Claude Team/Enterprise DPA and data-retention defaults beyond the pricing matrix.
- OpenAI Business data-residency and retention specifics (only S9 summary).
- GitHub Copilot resale, third-party client, and BYOK terms (S16 was 404).
- Consumer Terms (Claude Pro/Max, ChatGPT Plus/Pro) on using subscriptions through third-party apps. Must be checked before any design relies on it.


##### Re-verification (2026-12-02, second pass)
- S17 https://claude.com/pricing/team (re-fetched 2026-12-02): Standard $20/$25; Premium $100/$125; 2 to 150 teams; SSO listed; $500/mo pooled API credits. Supersedes S2 wording on SSO.
- S18 https://platform.claude.com/docs/en/about-claude/pricing (re-fetched 2026-12-02): 5.5 rows: Sonnet 5.5 $2/$10, cache read $0.10; Opus 5.5 $4/$20, cache read $0.20; Haiku 5.5 $0.10/$0.50, cache read $0.01; Fable 5.2 $8/$40, cache read $0.20. Batch rows at roughly half (Sonnet 5.5 $1/$5). Supersedes S4 for current models.
- S19 https://chatgpt.com/business/pricing (re-fetched 2026-12-02): as S9; promo banner dated Dec 7 / Dec 31.
- S20 https://docs.github.com/en/copilot/get-started/plans (re-fetched 2026-12-02): Pro/Pro+/Max/Business/Enterprise as in S13, plus Copilot access $10 standalone.
- S21 https://github.com/customer-terms/github-copilot-product-specific-terms (fetched 2026-12-02). Replaces S16 (404 on docs URL). Retention footnote for Claude Fable 5 family.
- S22 https://openai.com/business/pricing/#api (fetched 2026-12-02): per-1M rows; model names not mapped in extract [UNVERIFIED].
- Cached copy of re-verification extracts: ~/.hermes/cache/scratch/business-reverify.json (not part of repo).

### 13.4 IDEs: VS Code, Android Studio, Xcode, kotlin-lsp (`track-ide/sources.md`)

#### track-ide sources (access date 2026-12-02 unless noted)
##### Code (pinned)
S1 microsoft/vscode 045ab5fb232207890aef9104ebbb8a0efd271da1 (MIT) https://github.com/microsoft/vscode
S2 Kotlin/kotlin-lsp 012a02c980e041122f422a1cbb54b7b828fc89c9 (Apache-2.0 repo, partly closed server) https://github.com/Kotlin/kotlin-lsp
S3 microsoft/vscode-extension-samples ea85cf9 https://github.com/microsoft/vscode-extension-samples
S4 microsoft/vscode-js-debug d7d12d3 https://github.com/microsoft/vscode-js-debug
##### Runtime
S5 kotlin-lsp standalone https://download.jetbrains.com/language-server/kotlin-server/271.3588.0/kotlin-server-271.3588.0.tar.gz (375,052,873 bytes)
S6 npm view @vscode/vsce 4.1.1 MIT; vscode-languageclient 12.0.0; @vscode/debugadapter 1.68.0 (npm registry)
S7 host probes (code --version 1.147.0, adb version 37.0.0, java 17.0.21.1)
##### Web
S8 https://marketplace.visualstudio.com/items?itemName=JetBrains.kotlin-server (opened; says KMP "coming")
S9 https://blog.jetbrains.com/kotlin/2026/10/discontinuing-swift-language-ide-support-in-the-kotlin-multiplatform-plugin/ (opened; post 2026-10-05)
S10 https://code.visualstudio.com/docs/editor/extension-marketplace (opened; VSIX install)
S11 https://cdn.vsassets.io/v/M146_20190123.39/_content/Microsoft-Visual-Studio-Marketplace-Terms-of-Use.pdf (search snippet only)
S12 https://kotlinlang.org/docs/multiplatform/quickstart.html ; build-and-run-kmp.html ; multiplatform-plugin-releases.html ; compose-previews.html ; compose-hot-reload.html ; multiplatform-direct-integration.html ; multiplatform-spm-import.html ; native-swift-export.html (helper subagent opened)
S13 https://plugins.jetbrains.com/plugin/14936-kotlin-multiplatform (helper)
S14 https://developer.android.com/studio/releases ; /studio/run/managing-avds ; /studio/run/device ; /studio/debug/logcat ; /studio/debug ; /build/jdks ; /kotlin/multiplatform/migrate (helper)
S15 https://developer.apple.com/documentation/xcode/running-your-app-on-simulated-or-physical-devices ; /managing-your-simulated-and-physical-devices-in-device-hub ; /interacting-with-devices-using-the-command-line ; /xcode-command-line-tool-reference ; https://developer.apple.com/support/xcode/ ; https://developer.apple.com/programs/ (helper)
S16 https://www.apple.com/legal/sla/docs/xcode.pdf (helper, EA2002 dated 06/08/2026)
S17 notes/android-studio-factsheet.md, notes/xcode-factsheet.md (full helper output with per-fact URLs)
S18 shared/from-track-*.md (business, chat-a, chat-b, cost, devices) read before finalizing

### 13.5 Devices: Android, iOS (`track-devices/sources.md`)

#### track-devices — Sources

All sources verified 2026-12-02 unless noted. Primary sources (code/CLI output) first, web second.

##### Local tool output (executed on the Linux research host)
- S-L1  `adb version`  -> Android Debug Bridge 1.0.41, Version 37.0.0-14910828 (path /home/lomartins/Android/Sdk/platform-tools/adb)
- S-L2  `scrcpy --version` -> 5.0.1 <https://github.com/Genymobile/scrcpy>
- S-L3  `emulator -version` -> Android emulator version 36.5.11.0 (build_id 15261927)
- S-L4  `emulator -help` / `-help-all` -> gRPC/WebRTC/headless flag reference (captured; see findings A7-A10)
- S-L5  `scrcpy --help` -> codec/audio/tunnel flag reference (captured; see findings A5-A6)
- S-L6  `ls ~/.android/avd` -> one AVD present (`owo_dev`); `adb devices -l` -> emulator-5554 offline

##### scrcpy (reverse-engineered, cloned 2026-12-02)
- S-1  Repo: https://github.com/Genymobile/scrcpy  Commit c939183a7cdca4599cee337e60bc0e147b6c9828 (2026-11-19), tag v5.0.1, language C (app) + Java (server), license Apache-2.0. Active.
- S-2  `README.md:28` low latency 35~70ms (PR #646)
- S-3  `app/src/server.c:21` SC_DEVICE_SERVER_PATH = "/data/local/tmp/scrcpy-server.jar"
- S-4  `app/src/server.c:209-300` execute_server (CLASSPATH + app_process command build)
- S-5  `app/src/adb/adb.c:249-297` sc_adb_forward (localabstract socket)
- S-6  `app/src/adb/adb_tunnel.c:88-104` reverse-first / forward-fallback
- S-7  `server/src/main/java/com/genymobile/scrcpy/video/SurfaceEncoder.java:312,316,128` MediaCodec + COLOR_FormatSurface
- S-8  `server/src/main/java/com/genymobile/scrcpy/video/ScreenCapture.java:133-134` createVirtualDisplay
- S-9  `server/src/main/java/com/genymobile/scrcpy/control/Controller.java:443,470,512` injectKeycode/injectText/injectTouch
- S-10 `doc/video.md:47,81,272` bitrate 8 Mbps, h264 default, no buffering
- S-11 `doc/connection.md:56-119` TCP/IP wireless, adb tcpip
- S-12 `doc/tunnels.md:44` default tunnel port 27183

##### Android emulator
- S-20 Repo: https://android.googlesource.com/platform/external/qemu (AOSP), gRPC module android/android-grpc/android/emulation/control
- S-21 `emulator_controller.proto` https://github.com/google/android-emulator-webrtc/blob/master/proto/emulator_controller.proto (commit 2d138df, 2026-06-28). RPCs: getScreenshot:300, streamScreenshot:323, streamAudio:332, streamLogcat:374, streamNotification:479, sendKey:172, sendTouch:180, sendMouse:188, sendFingerprint:159, setBattery:118, setGps:136, streamClipboard:111, getDisplayMode:548.
- S-22 Emulator release notes (gRPC streaming `-grpc <port>`): https://developer.android.com/studio/releases/emulator
- S-23 WebRTC sample repo: https://github.com/google/android-emulator-webrtc

##### iOS Simulator (simctl) and IDB
- S-30 Apple archive: "Interacting with Simulator" https://developer.apple.com/library/archive/documentation/IDEs/Conceptual/iOS_Simulator_Guide/InteractingwiththeiOSSimulator/InteractingwiththeiOSSimulator.html  (screenshot, recordVideo, `simctl io help`)
- S-31 Andy Ibanez, "Getting to know the Simulator better" (2020) https://www.andyibanez.com/posts/getting-to-know-the-simulator-better/  (boot/shutdown/erase/list --json, openurl, privacy grant/revoke/reset, push, status_bar override, keychain add-root-cert, addmedia, recordVideo --codec h264 --mask ignored --display external)
- S-32 dasdom.dev: `simctl io booted recordVideo --codec="h264"` https://dasdom.dev/record_video_of_simulator/
- S-33 IDB repo: https://github.com/meta/idb (FBControlCore, MIT; commit 50f93425ca152b32b9ad18b181d758d697c34f4b, 2026-11-10)
- S-34 IDB command reference: https://fbidb.io/idb/commands/  (screenshot, video, video-stream H264/mjpeg, ui describe-all/tap/swipe/scroll/button/text/key/set-value/quiet, debugserver start, dap, boot/create/clone/erase/delete, companion gRPC + notifier)

##### macOS streaming / Apple limits (third-party reference implementation)
- S-40 SimStream repo: https://github.com/EliotAndres/SimStream  commit e42485cf8f277761a4c047be836894b363bf51a1 (2026-05-23), Swift. Pipeline SCStream -> VTCompressionSession H.264 -> WebSocket -> VideoDecoder; permissions Screen Recording + Accessibility; VideoToolbox VM failure + software fallback.
- S-41 Apple: Notarizing macOS software https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution

##### Cross-track
- S-50 track-chat-b/REPORT.md section 1.6: Claude Desktop 1.24012.9 app.asar static read -> Android `adb exec-out screenrecord --output-format=h264 --bit-rate=4M`, `screencap -p`, `adb input tap|swipe|motionevent`, `emulator -avd`, no scrcpy; iOS `xcrun simctl boot` + `simctl io recordVideo --codec h264`.

### 13.6 Cost, caching, routing (`track-cost/sources.md`)

#### track-cost — sources.md

All sources accessed 2026-12-02 unless noted. Commits are the exact HEAD read during this run.

##### Primary code (local clones, read directly)

- S1 — OpenBot. `~/labs/openbot`, HEAD `0d2cf1e6657d77f4abcae20c70c7602d7310b66c`
  (`0d2cf1e` "release: prepare v0.81.1 (#18562)", 2026-11-28). License: PolyForm
  Noncommercial 1.0.0. Language: TypeScript (Node, Effect). Relevant files read:
  `src/backend/agent/context-compaction.ts`,
  `src/backend/agent/cache-expiry-compaction.ts`,
  `src/backend/agent/usage-collection.ts`,
  `src/backend/agent/account-usage.ts`,
  `src/backend/agent/turn-lifecycle.ts` (region 1300–1390).
- S2 — Paperclip. `~/research/chat-tools-ux-agents/paperclip`, HEAD
  `0abb7834f71ca09fbb6c3f5214c66315eea18310` (`0abb783` "fix(opencode): attribute
  the memory that fills the sandbox before an OOM kill (#23391)", 2026-12-01).
  License: MIT. Language: TypeScript (Zod + Drizzle/Postgres). Files read:
  `packages/shared/src/validators/cost.ts`,
  `packages/shared/src/accounting.ts`,
  `server/src/services/costs.ts` (regions 1–145). Budget policy facts re-used from
  track-chat-a (see S9).
- S3 — Coucou. `~/labs/coucou-src`, HEAD `f374e781e21d2d5f06b79df843288be54ceddb22`
  (`f374e781` "Pill opens on hover on Hyprland…", 2026-12-02). License: MIT for code,
  assets reserved (`LICENSE-ASSETS.md`). Language: Swift (app) + TypeScript (brain).
  Files read: `brain/src/agents.ts` (regions 200–379),
  `brain/src/cloud-core.ts` (region 130–185),
  `NotchBuddy/Sources/App/CodexPlanGauge.swift`,
  `NotchBuddy/Sources/App/ClaudePlanCardView.swift`.

##### Provider docs (live web, accessed 2026-12-02)

- S4 — Anthropic prompt caching (pricing, TTL, multipliers):
  https://platform.claude.com/docs/en/build-with-claude/prompt-caching
- S5 — OpenAI prompt caching (multipliers, minimum length, retention):
  https://developers.openai.com/api/docs/guides/prompt-caching
- S6 — OpenAI API pricing (flagship model cache rows):
  https://developers.openai.com/api/docs/pricing (via search snippet only; full page not extracted)

##### Cross-track references (not re-verified here, cited as such)

- S7 — Claude Code JSON usage fields (live probe): track-chat-b/REPORT.md — `claude -p
  --max-turns 1 --max-budget-usd 0.10 --output-format json` returned `total_cost_usd`,
  `usage.cache_creation_input_tokens`, `usage.cache_read_input_tokens`, `num_turns`,
  `subtype: error_max_turns`. Cross-checked against S3 `usageOf()` which parses the same keys.
- S8 — Model price list, plan seats, BYOK decision: track-business/REPORT.md (its S4 list
  prices; superseded in part by S4 cache columns — see REPORT §2).
- S9 — OpenBot compaction + Paperclip budget policies (warn 80 %, hard stop, scopes):
  track-chat-a/REPORT.md. Verified against S1 and S2 files here where cited.

##### Notes

- Local OpenBot HEAD is `v0.81.1` (0d2cf1e). track-chat-a pinned `v0.81.3` (d423a107).
  The compaction/usage files read here are from 0.81.1; synthesis should diff the two
  tags for the cost-relevant files before treating them as identical.

### 13.7 Design and accessibility (`track-design/sources.md`)

#### track-design sources (access date 2026-12-02)

##### Code (local clones, read-only)
- S1 Paperclip 0abb7834f71ca09fbb6c3f5214c66315eea18310 (2026-12-01, MIT), ~/research/chat-tools-ux-agents/paperclip: ui/src/index.css:157,227-251,513,681-724; ui/src/motion-tokens.css:4-8; ui/src/main.tsx:41; ui/src/components/HtmlArtifactPreview.tsx:12 (via track-chat-a)
- S2 OpenBot 0d2cf1e6657d77f4abcae20c70c7602d7310b66c (2026-11-28, PolyForm-NC 1.0.0), ~/labs/openbot: packages/brand/src/tokens.css:4-10,132; packages/brand/src/tokens-native.css; packages/contracts/src/chat-visual.ts:9-16; docs/i18n.md. Note: track-chat-a pinned d423a107; tokens read here only.
- S3 Coucou f374e781e21d2d5f06b79df843288be54ceddb22 (2026-12-02, MIT code; art reserved), ~/labs/coucou-src: NotchBuddy/Sources/App/BotCanvasView.swift:4,24,29; LICENSE-ASSETS.md
- S4 VS Code 045ab5fb (1.150.0, MIT), via track-ide REPORT.md: layoutService.ts:22-32; mcpToolCallUI.ts:313-345; chat.agent.maxRequests (chat.shared.contribution.ts:3115-3121)

##### Web
- S5 W3C WCAG 2.2 Understanding SC 1.4.3 Contrast (Minimum): https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html (text 4.5:1, large text 3:1)
- S6 W3C WCAG 2.2 Understanding SC 1.4.11 Non-text Contrast: https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html (UI components and graphics 3:1)

##### Own tooling and measurements
- S7 track-design/tools/contrast.py (WCAG relative-luminance formula), output track-design/contrast-report.json (58 checks, 0 FAIL)
- S8 track-design/mockup-src/build.py + test_i18n.py outputs: "OK: wrote .../index.html (142917 bytes); no external URLs"; "keys per locale: [226, 226, 226]; plural keys: 6"; "OK: i18n files consistent"
- S9 Browser verification (Chrome via CDP, 1440x900, file://): layout no overflow; /rounds 3 limit card; locale switch en/es/pt-BR; fallback and plural probe; validator probe; zero-code-change locale (fr) probe
- S10 Mockup subagent run: 23 API calls, 882 s, 2,417,673 in / 117,023 out tokens, est. $1.97

##### Cross-track inputs (shared/)
- S11 shared/from-track-business.md (prices: Sonnet 5.5 $2/$10, Haiku 5.5 $0.10/$0.50, Opus 5.5 $4/$20), from-track-cost.md (cache read 0.05x, usedPercent + resetsAt), from-track-devices.md (Android/iOS tabs), from-track-ide.md (--color-* host variables), from-track-chat-a.md (openbot-theme fragment), from-track-chat-b.md (Coucou draws in code)
- S12 shared/from-orchestrator.md (evidence standard)

### 13.8 Added during synthesis

- https://polyformproject.org/licenses/noncommercial/1.0.0 (cited in `synth/sections/03-tools.md`)
- https://learn.chatgpt.com/docs/app (cited in `synth/sections/03-tools.md`)
- https://docs.stripe.com/billing/subscriptions/usage-based (cited in `synth/sections/04-business.md`)
- https://developer.android.com/studio/debug/logcat (cited in `synth/sections/05-kmp-ide.md`)
- https://developer.apple.com/programs (cited in `synth/sections/05-kmp-ide.md`)
- https://kmp.jetbrains.com (cited in `synth/sections/05-kmp-ide.md`)
- https://github.com/unicode-org/cldr/blob/main/common/supplemental/plurals.xml (cited in `synth/sections/10-i18n.md`)
- https://github.com/groue/GRDB.swift (cited in `synth/sections/11-macos-blueprint.md`)
- https://github.com/sparkle-project/Sparkle (cited in `synth/sections/11-macos-blueprint.md`)
- https://github.com/yonaskolb/XcodeGen (cited in `synth/sections/11-macos-blueprint.md`)
- https://developer.apple.com/documentation/security/keychain_services (cited in `synth/sections/11-macos-blueprint.md`)

### 13.9 Local measurements (reproducible)

- `kmp-ai-studio/scripts/test-all.sh`: package tests, i18n parity and contrast (section 12.4).
- `python3 kmp-ai-studio/apps/macos/mockup/src/build.py`: mockup build, 143,110 bytes, no external URLs.
- Headless Chrome check of `apps/macos/mockup/index.html` at 1440x900: 0 console errors, 49 `data-i18n` nodes, locale switching works. Scripts are in `~/.hermes/cache/scratch/mockcheck/`.
- Foundation currency probe in Docker `swift:latest`: `NumberFormatter` vs `Decimal.FormatStyle.Currency` on Linux (section 10.4).
- `du -sh /opt/claude-desktop` = 214M (section 11.1).

## Appendix A. Consolidated validation items

Rule (from `shared/from-orchestrator.md`): when a track could not close a gap, the gap becomes a validation item with a command. It is never written as a fact. Each section keeps its own detailed list, as indexed below.

| Section | List | Items |
|---|---|---|
| 03 | 3.x Validation items carried from tracks | 15 |
| 03b | Validation items | 5 |
| 05 | Validation items | 7 |
| 06 | Open validation items | 4 |
| 07 | Open validation items | 4 |
| 08 | Open validation items | 5 |
| 09 | Validation items | 4 |
| 10 | Validation items | 3 |
| 11 | Validation items | 4 |

Cross-cutting items that block or change decisions:

| # | Item | Blocks | How to validate |
|---|---|---|---|
| V1 | iOS runtime: `xcrun simctl io booted screenshot`, `simctl openurl`, `log stream`, idb input latency, ScreenCaptureKit capture of the Simulator window | M5, ADR 0006 | on a Mac with Xcode: `xcrun simctl boot "iPhone 16" && time xcrun simctl io booted screenshot /tmp/s.png`; `idb ui tap 100 200`; DeviceKit iOS adapter integration test |
| V2 | App shell builds and is notarizable | M1, ADR 0001 | `cd kmp-ai-studio/apps/macos && xcodegen generate && xcodebuild -scheme KMPAIStudio -destination 'platform=macOS' build`; then `xcrun notarytool submit --wait` on an archive |
| V3 | KMP import through kotlin-lsp | ADR 0012 (scope stays "no embedded LSP" until it passes) | accept the EULA, open a KMP sample in VS Code with the kotlin-lsp VSIX, check go-to-definition across `commonMain`/`iosMain` |
| V4 | Copilot terms for third-party use and seat prices (docs URL returned 404) | ADR 0007 Copilot integration | re-fetch the GitHub Copilot product-specific terms and plan pages; record the URL and access date in `docs/business-plans.md` |
| V5 | Claude Team audit logs | ADR 0007 Team plan admin features | claude.com/pricing/team feature matrix plus the Team admin console |
| V6 | Zero-retention and data residency terms per provider | ADR 0008 enterprise claims | provider contract or DPA pages; never claim ZDR in the UI until confirmed |
| V7 | Per-track token and USD totals for this research run | RESOLVED 2026-12-02 | measured from `~/.hermes/state.db` via the session ids in `logs/.att-*.log`; table in section 2.1 |
| V8 | Routing thresholds (escalate when confidence < 0.7 or > 3 files touched) | ADR 0009 defaults | M7 benchmark: success rate, p50 and p95 latency, and cost per task on a fixed KMP task set, run on Haiku 5.5, Sonnet 5.5 and Opus 5.5 |
| V9 | Performance targets (cold start, RSS, first-token overhead, scroll) | section 11.7 | M7 Instruments and `os_signpost` measurements |
| V10 | App Sandbox incompatibility | ADR 0001, section 11.5 | test build with `com.apple.security.app-sandbox` that runs `Process` on `/usr/bin/xcrun simctl list` |
| V11 | Mascot name trademark search | GA | INPI and USPTO search for "Berilo" and "Beryl" in classes 9 and 42 |
