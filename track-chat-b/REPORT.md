# track-chat-b REPORT: Claude Desktop, Codex, Coucou

Date of analysis: 2026-12-02. Author: W2 (chat-b). Language: English. Marker [INFERENCE] = not proven by cited code or doc; validation step follows it.

## 0. Pinned sources

| Tool | Source | Pin | License | Language | Maintenance |
|---|---|---|---|---|---|
| Codex | github.com/openai/codex, `codex-rs/` (shallow clone, depth 1) | `76d282a`, 2026-12-02 12:22 UTC; local CLI `codex-cli 0.128.0` | Apache-2.0 | Rust (core), TS/Python SDKs in `sdk/` | very active (daily commits) |
| Coucou | github.com/Louis-CFM/coucou (local clone `~/labs/coucou-src`, 1458 commits) | `f374e781`, 2026-12-02 (fork lomartins/coucou = upstream 0.9.1 + patches) | code MIT; name, Mochi, sounds (c) Louis Raille (`LICENSE`, `LICENSE-ASSETS.md`) | Swift 6 (~93k LOC in `NotchBuddy/Sources`), Tauri 2 for Win/Linux, TypeScript for `brain/`, `cloud/`, `relay/` | very active |
| Claude Desktop | closed source (Electron, [INFERENCE] see 1.2). Docs: code.claude.com/docs/en/desktop, `.../desktop-ios-simulator`, `.../hooks`, `.../cli-reference`, `.../agent-sdk/agent-loop`. Open parts: github.com/modelcontextprotocol/mcpb, github.com/modelcontextprotocol/ext-apps | local `claude` CLI 2.1.333; mcpb main (2026-12-02 fetch); ext-apps `87bcdc8`, 2026-11-25 | mcpb Apache-2.0 for new contributions, MIT for older code; ext-apps not verified | n/a | active |

Claude Desktop has no public repo. Evidence is: (0) static read of the installed Linux repackage `claude-desktop-appimage 3.2.1+claude1.24012.9` (`/opt/claude-desktop`, app `@ant/desktop` 1.24012.9, Electron, minified bundles in `resources/app.asar`; extracted to scratch, not redistributed; read-only grep, no execution of the app); official docs, the MCPB repo (the code Claude Desktop uses to load bundles, `src/index.ts` per its README), the local Claude Code CLI (`claude --help`), and how Coucou detects Claude Desktop (bundle id `com.anthropic.claudefordesktop`, `NotchBuddy/Sources/App/ClaudeDesktopChatWatcher.swift:12`). Decompiling the app was not attempted.

---

## 1. Claude Desktop (Anthropic)

### 1.1 UX
- One app, three modes: Chat, Cowork (Dispatch and longer agentic work), Code tab. The Code tab is Claude Code with a GUI. (docs/desktop, first paragraph.)
- Code tab: sessions listed in a sidebar, run in parallel, each with own history and project folder. Environment selector (local, cloud, SSH), project folder, permission mode, model picker in one row under the prompt box. Optional per-session Git worktree toggle (default off).
- Panes arranged side by side: chat, diff, Browser (app preview and auto-verify after each edit), terminal, file editor, and an iOS Simulator pane.
- Permission modes: Manual (`default`), Accept edits (`acceptEdits`), Plan (`plan`), Auto (`auto`, classifier gated), Bypass (`bypassPermissions`; on Pro/Max/Ultra a Settings toggle enables it, on Team/Enterprise org policy controls it). `dontAsk` is CLI-only.
- Stop button interrupts a reply; Coucou matches its accessibility label "Stop response" in 16 languages (`ClaudeDesktopChat.swift:7-20`), so the label is localized per UI language.
- KMP-relevant: the iOS Simulator pane (public beta, macOS, Desktop >= 1.24012.0, Xcode 26.x or 27, local sessions only, not on third-party providers) streams the simulator and is interactive: tap and swipe by mouse, Cmd+Shift+H home, Cmd+L lock, Cmd+Up/Down volume, Cmd+Right rotate, Cmd+S screenshot, Cmd+R recording, Display menu for frame rate and resolution, Attach/Detach simulator. Doc states "The simulator pane drives the simulator directly, so it doesn't need computer use" and that from the CLI Claude reaches the Simulator through computer use (docs/desktop-ios-simulator). [SUPERSEDED earlier draft claim "no Android pane"] The 1.24012.9 bundle contains a full Android emulator path next to the iOS one (section 1.6); the public docs read simply do not cover it. The Windows/Linux builds use the same module.

### 1.2 System design
- Process model (VERIFIED): Electron app. `resources/app.asar` holds `.vite/build/index.pre.js` (main, `package.json` `main`), chunks (`index.chunk-BOXWZA6T.js` 5.2 MB main process, `index.chunk-41sTXhtI.js` embeds the Claude Agent SDK, `index.chunk-BxTLqf6I.js` simulator/emulator module), a `heavy-work-worker`, `@ant/claude-native` native binding, `office365-mcp` bundle. Also Coucou sets `AXManualAccessibility` because "Electron builds its accessibility tree only when asked" (`ClaudeDesktopChatWatcher.swift:~58`). Validate: `codesign -dvv /Applications/Claude.app` and check for `Electron Framework.framework`.
- Code tab hosts the same Claude Code engine as the CLI: docs state hooks "fire wherever it runs: terminal, IDE extensions, the Desktop app, and cloud sessions" (docs/hooks, intro). Code-tab sessions export `CLAUDE_CODE_ENTRYPOINT=claude-desktop` (docs/AGENTS.md in Coucou, "Claude Desktop" paragraph).
- Extension format: MCPB (`.mcpb`, zip with `manifest.json` plus a local MCP server over stdio; Node, Python or binary). Claude Desktop shows an install dialog, auto-updates, prompts for user config. Spec in `MANIFEST.md`; CLI `@anthropic-ai/mcpb` (`mcpb init`, `mcpb pack`). Renamed from DXT.
- MCP config: Settings > Developer > Edit Config (modelcontextprotocol.io connect-local-servers). Exact config file path not verified in this run.
- Persistence: Claude Code transcripts are `.jsonl` files resumable by session id or path (docs/headless, "Continue conversations"). Chat-tab storage not documented; unknown.
- Admin: managed settings (`allowManagedPermissionRulesOnly`, `disableRemotePreviewScripts`, `strictPluginOnlyCustomization`) referenced in docs/desktop and docs/hooks.

### 1.3 Agent architecture
- Loop (Agent SDK doc, agent-loop): a turn is one model call; tool-call turns repeat until a text-only final response. Result message carries cost and usage. Limits: `max_turns`/`maxTurns` and `max_budget_usd`/`maxBudgetUsd`, both default "No limit"; hitting them returns `ResultMessage` subtype `error_max_turns` or an error budget subtype; "Count each turn with tool calls, plus one for the final text-only response".
- CLI flags (verified on local 2.1.333 `claude --help` and docs/cli-reference): `--max-budget-usd <amount>` (print only; client-side estimate, v2.1.217+ cap enforcement stops background subagents), `--max-turns` (print only, no limit by default), `--permission-mode acceptEdits|auto|bypassPermissions|manual|dontAsk|plan`, `--permission-prompts host|none`, `--output-format text|json|stream-json`, `--include-partial-messages`, `--input-format stream-json`, `--json-schema`, `--fallback-model`, `--bare`, `--no-session-persistence`, `--strict-mcp-config`, `--setting-sources`. `--bare` skips hooks, MCP, CLAUDE.md, plugins and "will become the default for -p"; it reads no OAuth or keychain, only `ANTHROPIC_API_KEY` or `apiKeyHelper`.
- Hook events (docs/hooks): SessionStart, UserPromptSubmit, PreToolUse, PermissionRequest, PermissionDenied, PostToolUse, PostToolUseFailure, PostToolBatch, Notification, MessageDisplay, SubagentStart/Stop, TaskCreated/Completed, Stop, StopFailure, PreCompact/PostCompact, PreModelSwitch/PostModelSwitch, WorktreeCreate/Remove, SessionEnd and more. Handler types: shell command, HTTP endpoint, MCP tool, LLM prompt, subagent.
- Desktop has no documented turn limit setting (no match for `max-turns` or `max_budget` in docs/desktop). Code check: the embedded Agent SDK passes `--max-turns`/`--max-budget-usd` only when options `maxTurns`/`maxBudgetUsd` are set (`index.chunk-41sTXhtI.js`@880528); whether any UI or setting feeds them was not traced. [INFERENCE] unset in normal use; validate by searching the main-process bundle for callers that set `maxTurns` (not done).

### 1.4 One message and one tool call (documented lifecycle)
1. User submits prompt in Code tab. `UserPromptSubmit` hook fires (can block).
2. Model call streams. `MessageDisplay` fires while text streams.
3. Model emits `tool_use` (e.g. Bash). `PreToolUse` fires (can block or rewrite).
4. If the permission mode does not auto-allow: `PermissionRequest` fires; Desktop shows a diff or command card; hook may answer. A hook answers with `hookSpecificOutput.decision.behavior` allow or deny (used verbatim by Coucou's relay, `HookServer.swift:4215-4233`).
5. Tool runs; `PostToolUse` or `PostToolUseFailure`; parallel batches end with `PostToolBatch`.
6. Loop back to step 2 until a text-only response; `Stop` fires (or `StopFailure` on API error).
Source: docs/hooks lifecycle diagram and table. Timing and wire format between Desktop UI and engine are not public.

### 1.6 Simulator and emulator module (static read of Claude Desktop 1.24012.9)
All from `.vite/build/index.chunk-BxTLqf6I.js` (100 kB, offsets are byte positions in the minified file) unless noted. Minified, so identifiers are not stable; strings and argv are.
- Two device kinds, `ios` and `android`, behind one driver interface with: `listDevices`, `boot`, `describe`, `supportsTouchStreaming`, `openFrameStream`, `dispatchGesture`, `screenshot`, `installAndLaunch`, `detach`, `validateId`, `unavailableMessage` (@46234-46689 for the Android driver).
- Android video: `adb -s <serial> exec-out screenrecord --output-format=h264 --time-limit=86400 --bit-rate=4M --size=<WxH> -` piped as an H.264 stream; size capped by a scale function (`Do`, @39068); respawns `screenrecord` when it exits 0 after >= 2 s (limit 86400 s per process), refuses to respawn if it exits in < 2 s (@39266-40240). No scrcpy anywhere in the bundle (grep: 0 matches).
- Android screenshots: `adb -s <serial> exec-out screencap -p` (@46689). Wake: `input keyevent 224`.
- Android input: `adb shell input tap x y`, `input swipe` for long press and drag, and `input motionevent DOWN|MOVE|UP x y` for streaming touch (feature-gated by `supportsTouchStreaming`, which checks an API-level threshold `>= fo`; value not extracted), plus `touchPath` (>= 2 points, capped by `MAX_TOUCH_PATH_POINTS` and `MAX_GESTURE_DURATION_SEC`) (@40764-41100).
- Android boot: spawns `emulator -avd <name>` detached with stdout/stderr to a log fd; AVD name validated by regex before spawn (`invalid AVD name`); also locates `cmdline-tools/latest/bin/avdmanager` under the SDK root and honours `JAVA_HOME` (`index.chunk-_MlH9MzZ.js`@3147). Emulator-only: `isEmulatorSerial` check; physical devices are rejected with "Only Android emulators are supported" (@28624).
- iOS: `xcrun simctl boot <udid>` (120 s timeout, polls state until `Booted`, @18000), recording via `xcrun simctl io <udid> recordVideo --codec h264 --force <file>` (@20606). Live frames for iOS are a separate feature flag `iosSimulatorH264` plus `framebufferPreview`; the iOS frame source was not found in the JS (likely in the native binding `@ant/claude-native`, 1.7 MB `.node`). [INFERENCE] frames come from a CoreSimulator/IOSurface path in native code; validate with `strings` on `claude-native-binding.node` (Linux build lacks the macOS half, so check the macOS app).
- Tool surface to the model: built-in MCP servers named `Claude Code iOS Simulator` (tools `control`, `build`) and `Claude Code Android Emulator` (tool `control`), exposed as `mcp__Claude_Code_iOS_Simulator__control` etc. (@4643571-4644000 in `index.chunk-BOXWZA6T.js`). Key list for `control`: `HOME BACK RECENTS LOCK VOLUME_UP VOLUME_DOWN`.
- Activation heuristics: when the agent runs `Bash` with `simctl launch|boot|install` the UI opens the iOS pane; `adb ... install|shell am start` or `gradlew installDebug` opens the Android pane; per-device consent stored in settings (`simulatorDeviceConsent`), global toggles `claudeIosSimulatorAccessEnabled` and `claudeAndroidEmulatorAccessEnabled` default `true`; feature flags `iosSimulator`, `androidEmulator`, `iosSimulatorH264`.
- Engine: the bundle embeds the Claude Agent SDK, which builds the `claude` argv: `--max-turns`, `--max-budget-usd`, `--task-budget`, `--permission-mode`, `--permission-prompt-tool stdio`, `--include-partial-messages`, `--include-hook-events`, `--fallback-model`, `--setting-sources=`, `--strict-mcp-config`, `--resume=<id>`, `--continue`, `--add-dir` (`index.chunk-41sTXhtI.js`@879545-882074). So the Desktop passes `maxTurns`/`maxBudgetUsd` through when set, and approvals reach the UI as a stdio permission-prompt tool, not as hooks.
- Config: `claude_desktop_config.json` is read by `Wk()` from the Electron userData dir (override `CLAUDE_USER_DATA_DIR`; `-3p` suffix `Claude-3p` for third-party mode) and invalid MCP entries are reported in a dialog (`index.chunk-BOXWZA6T.js`@1652445-1747363). Exact per-OS path not extracted.
- Implication for our design: the proven pragmatic stack for a KMP studio is `adb exec-out screenrecord` H.264 and `adb input` for Android, `simctl` for iOS, with no scrcpy server. Weak points visible in the code: 3-minute `screenrecord` limit on older Android images is worked around by respawn; `input motionevent` needs a recent API level; emulators only.
Validation: unpack the AppImage (`--appimage-extract`), extract `resources/app.asar` (header is Pickle: 4-byte size, 4-byte header size, 4-byte pickle size, 4-byte JSON length, then JSON; file offsets are relative to the end of the header), grep the strings above.

### 1.5 Copy / avoid
Copy: the permission-mode ladder (5 modes, per-folder memory), per-session worktree toggle, side-by-side panes with an iOS Simulator pane, hooks as the extension seam, MCPB-style single-file extension install, `error_max_turns`/budget stop subtypes, `--permission-prompts none` for headless runs.
Avoid: closed engine coupling (cannot embed Desktop); simulator panes only on local sessions, Android emulators only (no USB devices); Bypass mode semantics (equal to `--dangerously-skip-permissions`); depending on undocumented labels (Coucou's AX watcher is "best effort: the app may rename it").

---

## 2. Codex (OpenAI): CLI, IDE extension, desktop app

### 2.1 UX
- Three surfaces share one engine: CLI (`codex`, TUI in `codex-rs/tui`), IDE extension (VS Code, Cursor, Windsurf as `openai.chatgpt`; Xcode and JetBrains have own integrations; learn.chatgpt.com/docs/codex/ide), desktop app (`codex app`; docs now fold Codex into the "ChatGPT desktop app" with a Chat/Work toggle; learn.chatgpt.com/docs/app). Codex web at chatgpt.com/codex.
- IDE: open files and selections go into the prompt; focused diff review beside code; handoff to Codex web for long tasks.
- Approval UX: `approval_policy` values include `untrusted` (now retired for config), `on-request` (default per `AskForApproval` default, `protocol/src/protocol.rs:~1180`), granular object; sandbox modes read-only, workspace-write, danger-full-access; network off by default (learn.chatgpt.com/docs/agent-approvals-security).
- Managed "human command checkpoints": `requirements.toml` prefix rules `decision = "prompt-user"` force a human even with auto-review (`codex-rs/app-server/README.md`, top).

### 2.2 System design
- Cargo workspace `codex-rs/` with 131 top-level directories (crates and support folders); relevant: `core` (agent loop), `app-server` and `app-server-protocol` (JSON-RPC for clients), `exec` (headless), `tui`, `mcp`, `hooks`, `execpolicy`, `linux-sandbox`, `apply-patch`, `rollout`, `sdk/typescript`, `sdk/python`.
- Client contract: `codex app-server` speaks JSON-RPC to IDE extension and apps. Methods in `app-server-protocol/src/protocol/common.rs`: `thread/start` L583, `thread/resume` L589, `thread/fork` L595, `thread/compact/start` L785, `thread/list` L823, `turn/start` L1145, `turn/steer` L1158, `turn/interrupt` L1164. Server requests to the client: `item/commandExecution/requestApproval` L1956, `item/fileChange/requestApproval` L1963, `item/tool/requestUserInput` L1969, `item/permissions/requestApproval` L1981, `item/tool/call` L1987 (client-implemented dynamic tools). Notifications: `turn/started` L2135, `turn/completed` L2137, `turn/diff/updated` L2139, `turn/plan/updated` L2140, `item/started` L2141, `item/completed` L2146, `item/agentMessage/delta` L2151, `item/commandExecution/outputDelta` L2164, `item/fileChange/patchUpdated` L2168, `item/mcpToolCall/progress` L2170, `item/reasoning/summaryTextDelta` L2183.
- Protocol types are generated to TS and JSON schema (`export.rs`, `schema_fixtures.rs`), so a Swift or Kotlin client can codegen from schema. [INFERENCE] a Swift codegen from the JSON schema is feasible; validate by running `codex app-server generate-json-schema` or `generate-ts` (both listed, marked experimental, in `codex app-server --help` on local 0.128.0).
- Headless: `codex exec --json` emits events `thread.started`, `turn.completed`, `item.completed`, `turn.failed`, `error` (`codex-rs/exec/src/exec_events.rs:13-32`; parsed by Coucou at `CLIRelay.swift:255-275`).
- Sandbox: OS-enforced (Seatbelt on macOS, bwrap/landlock on Linux; crates `linux-sandbox`, `bwrap`). Exec default timeout 10 s (`core/src/exec.rs:67`, `DEFAULT_EXEC_COMMAND_TIMEOUT_MS`).
- Config: `~/.codex/config.toml`, project `[projects."<path>"] trust_level`, `AGENTS.md` instructions, profiles; config schema crate `config-schema`.
- Extension seams: MCP (`codex-rs/mcp`, `core/src/tools/handlers/mcp.rs`), plugins, hooks (`hooks` crate; Coucou installs them, `HookServer.swift:2481-2486`), skills.

### 2.3 Agent architecture
- Loop: `core/src/session/turn.rs` `run_turn` L229; `loop {` L558; each iteration drains pending steered input, builds a step context, samples the model (`run_sampling_request` L2132), handles output items (`stream_events_utils.rs` `handle_output_item_done` L352), runs tools via `core/src/tools/router.rs`, `parallel.rs`, `orchestrator.rs`; ends when no follow-up tool output is pending. Auto-compaction runs inside the loop (`guardian_budget_compacted` flag, L553).
- Built-in tool handlers (`core/src/tools/handlers/`): `apply_patch`, shell/unified exec, `plan` (update plan), `request_user_input`, `request_permissions`, `mcp`, `mcp_resource`, multi-agent (`multi_agents*.rs`), `get_context_remaining`, `new_context_window`, dynamic client tools.
- Limits (verified by grep: no `max_turns`/`max_steps` key in core):
  - token budget: `TokenBudgetConfig` `core/src/config/mod.rs:1323`; rollout budget: `RolloutBudgetConfig` L1432; `sess.work_budget()` gates turn input (`turn.rs:564`); `rollout_budget.rs` records reminders to the model.
  - sub-agents: `agent_max_threads` (field L1027, default 6 at L285), `agent_max_depth` (field L1039, default 1 at L295).
  - network: stream retries 5, request retries 4 (`model-provider-info` L75-76); stream idle timeout 300 s.
  - tool: exec timeout 10 s default.
  - so "rounds" are bounded by context and token budgets plus user interrupt, not by a step counter.
- Steering: user messages during a run go to `turn/steer` and are drained at the top of the loop (comment at `turn.rs:~551`: "pending_input would be something like a message the user submitted through the UI while the model was running").

### 2.4 One message and one tool call
1. Client calls `thread/start` (once), then `turn/start {threadId, input[]}`.
2. Server emits `turn/started`, then `item/started` (userMessage), `item/completed`.
3. `run_turn` samples; stream parsed; `item/agentMessage/delta` and `item/reasoning/*` deltas flow to client.
4. Model emits shell call. Server emits `item/started` (commandExecution). If policy requires it: server-to-client request `item/commandExecution/requestApproval`; client answers accept, decline or cancel (`accept`, `decline`, `cancel` are the only valid answers for `kind: "humanCommand"`; README top).
5. Sandboxed exec streams `item/commandExecution/outputDelta`; `item/completed` with exit code and output; output goes back into history.
6. Loop repeats; edits arrive as `item/fileChange/*` and `turn/diff/updated`; finally `turn/completed`.
7. Client may call `turn/interrupt` at any time.

### 2.5 Copy / avoid
Copy: app-server JSON-RPC as the seam between UI and agent (our macOS app can be a client; OpenBot already does turn/start/steer/interrupt, per shared/from-track-chat-a.md); the thread/turn/item model with started/delta/completed notifications; approvals as server requests with enumerated answers; steering queue; schema-generated types; exec timeout default.
Avoid: no step counter (we need one); config surface is very large (hundreds of keys), hard for juniors; policy retirements (`untrusted`) can stop the client from starting (docs/agent-approvals-security); docs moved from developers.openai.com to learn.chatgpt.com, so pin doc URLs by date.

---

## 3. Coucou (Louis Raillé)

### 3.1 UX
- Not a chat client first: a notch companion (Mochi) that watches AI agent sessions (Claude Code, Codex, Gemini CLI, Antigravity, Cursor, Copilot CLI, OpenCode, Amp, Hermes, Muse) and surfaces approvals, questions, and a small chat in the notch. Since 0.4 also a Mac window (dictation, notes, Memory, Mochis agents), iPhone and Android apps, Win/Linux Tauri app (`README.md`, `CLAUDE.md`).
- Approval card: one card at a time, queued (max 5), sound cue, answers allow or deny; allow can carry `updatedPermissions` suggestions (persistent rules) per relay code `HookServer.swift:4215`. Questions (AskUserQuestion) shown with answer buttons.
- Plan gauge: Claude plan usage five-hour and seven-day windows as percentages (`ClaudePlanGauge.swift`).
- Character: drawn in code (`Canvas` + `TimelineView`), no Rive/Lottie (`CLAUDE.md`, Rules). 0% CPU rule when hidden.
- Rules worth copying: never block the agent (hook exits at once if app is silent); never overwrite `~/.claude/settings.json` without dated backup, merge, diff, confirmation; no telemetry; secrets in Keychain; never approve without an explicit click (`CLAUDE.md`, Rules).

### 3.2 System design
- Native Swift 6 SwiftUI + AppKit; XcodeGen (`NotchBuddy/project.yml`); shared module `CoucouKit`; Tauri 2 for Win/Linux (`windows/`). Large files: `IslandViewContent.swift` 5444 LOC, `HookServer.swift` 4747 LOC, `SettingsView.swift` 2779 LOC: a lesson in module size, not to copy.
- IPC: Unix domain socket `nb.sock` (`HookServer.swift:22-25`, path limit check, `chmod 0600`, same-UID check via `getpeereid`, 32 connection ceiling at L36 and L530). A shell wrapper plus embedded Python relay (`nb-hook`) forwards hook JSON from each agent; remote agents via `COUCOU_SOCKET` and SSH tunnel (`docs/REMOTE.md`).
- Third-party protocol (`docs/AGENTS.md`): add `coucou_agent` matching `^[a-z0-9-]{1,24}$` to any hook payload and get a pill. Lifecycle table: SessionStart, UserPromptSubmit, PreToolUse, PostToolUse, Notification, Stop, StopFailure, SessionEnd, SubagentStart/Stop. Approvals for non-Claude agents were added later for Codex, Copilot, Muse (`HookServer.swift:~1075`).
- Hook installer: preview the merged JSON, backup, refuse if the file changed since preview, never replace an unknown `hooks` shape (`ClaudeSettingsFile.swift:5-60`, `HookServer.swift:1817-1870`). Registered events and timeouts: 10 s each, `PermissionRequest` 120 s (L1852).
- Subscription relay: `CLIRelay.swift` runs the user's installed CLIs headless (claude, gemini, codex, cursor-agent, copilot, agy), found by `CLILocator` (scans npm, nvm, fnm, Volta, Bun, Homebrew, then the login shell; `CLIRelayRun.swift:1-80`).
- BYOK direct chat: `ClaudeService.swift` (Keychain L6; `chat` L325; `chatOpenAICompatible` L399) supports Anthropic, Google, OpenAI, OpenAI-compatible, Ollama, LM Studio, DeepSeek, Qwen, Moonshot; model lists via `fetchModels` L130-215.
- Memory: `brain/` TypeScript CLI (`brain index`), FTS5 search (`src/fts.ts`), MCP server (`src/mcp/server.ts`), Mochi agents (`src/agents.ts`, `src/mochis.ts`, `src/presets.ts`), cloud runner (`cloud/`, Cloudflare Worker, $9/month per README), iPhone relay (`relay/`, APNs key never ships in app).
- Updates and What's new: per release `whats-new.json` in 16 languages, checked by `scripts/test-whats-new.py` (`CLAUDE.md`). This is the closest existing example of an i18n gate in CI.

### 3.3 Agent architecture
- Coucou does not run its own agent loop for coding: it observes and gates other agents through hooks. Exceptions: (a) one-shot chat via API or CLI relay, (b) Mochi agents via `claude --print` in `brain/src/agents.ts`, (c) iPhone-initiated tasks (`PhoneLink/InstructionRunner.swift:380-420`).
- Chat context: history kept in `ClaudeService` (`conversationMessages`) and `relayHistory` for CLI mode; first message can carry window or file context (24,000 char cap for local models, `ClaudeService.swift:~470`); `max_tokens` 4096 (L~485).
- CLI relay hardening (`CLIRelay.swift:130-178`): Claude: `-p --output-format json --tools <WebSearch,WebFetch|Read|empty> --setting-sources "" --strict-mcp-config --no-session-persistence --disable-slash-commands`, env `MAX_THINKING_TOKENS=0` unless thinking requested (L180-182). Codex: `exec --json --skip-git-repo-check --ephemeral --ignore-user-config --ignore-rules --sandbox read-only` with `shell_tool unified_exec apps plugins hooks` disabled. A dropped file is read with web off, to avoid exfiltration.
- Mochi repo agents (`brain/src/agents.ts`): `turnLimit` write 80, read 25 (L239); `timeLimitMs` write 60 min, read 20 min (L240); `toolFlags` (L243-255): `--permission-mode acceptEdits|default`, `--allowedTools Read,Edit,Write,Glob,Grep,Bash`, `--disallowedTools` list denying WebFetch, WebSearch, `git push`, `gh`, `curl`, `wget`, `ssh`, `scp`, `npm publish`, `git remote`, `--strict-mcp-config` with empty server list. Each run in a fresh `git worktree` on branch `mochi/<id>/<stamp>`; worktree removed in `finally`. Out of turns is not failure: `subtype === "error_max_turns"` keeps the session and asks once more for the report with `REPORT_AGAIN` limited to 3 turns (L336-350, L370). Usage summed per run: `RunUsage {costUsd, input, cacheWrite, cacheRead, output, turns}` (`addUsage` L225-233), failed runs still count (`UsageError`).
- Timeouts: CLI relay 180 s (`ClaudeService.swift:282`); iPhone task 30 min (`InstructionRunner.swift:206`); working session silent 30 min is dropped (`PillSessionRegistry.swift:27`); approval wait 115 s, 110 s for Copilot/Muse (`HookServer.swift:1190`); hook server client receive timeout 5 s (L35).

### 3.4 One message and one tool call
Case A, observed agent (Claude Code in a terminal):
1. User prompt in terminal; Claude Code runs hook `UserPromptSubmit`; `nb-hook` relays JSON over `nb.sock`; pill goes to thinking.
2. Model requests Bash; `PreToolUse` hook; pill ticker shows the step (`localizedStep` `HookServer.swift:1579`).
3. If permission needed, `PermissionRequest` hook blocks. `processPermissionRequest` L1053 builds `QueuedApproval`, keeps the socket fd open, plays the sound, shows the card (L1100-1200). User click calls `sendApprovalDecision` L1311, relay prints `{hookSpecificOutput:{hookEventName:"PermissionRequest",decision:{behavior:"allow"}}}` (L4218) and Claude Code continues. If the agent answers first, the fd closes and the card is dropped (read-source monitor, L1170-1180). After 115 s the card drops and the agent re-asks in its terminal.
4. `PostToolUse` removes any matching entry by `inputKey` (`ApprovalQueue.resolved`), `Stop` sets the pill to finished for 5 s.
Case B, Coucou chat: query -> `ClaudeService.chat` -> API (BYOK key from Keychain) or `CLIRelay.ask` subprocess -> response appended to `state.chatHistory`; streaming only for local/OpenAI-compatible (`LocalChat.streamChat`).

### 3.5 Copy / avoid
Copy: hook-to-socket relay with fd-held approvals and fail-open timeouts; per-request queue entries keyed by session+tool+input; settings merge with preview, backup, changed-since-preview refusal; read-only, no-MCP, no-session flag set for headless runs; worktree-per-run for autonomous agents; `error_max_turns` then "ask for report" recovery; usage accounting that includes failed runs; plan gauge from `rate_limits` in statusline JSON (`ClaudePlanGauge.parse`); `whats-new` locale CI gate; character drawn in code.
Avoid: 4-5k LOC single files; Google and OpenAI chat without streaming (`ClaudeService.swift` L558 "Non-streaming (Google, OpenAI)"; streaming only for local, DeepSeek, Qwen, Moonshot, `useStream` L~486; Anthropic direct path not checked); hardcoded English error strings inside services (`ClaudeService.swift` `showError("Ollama isn't running...")` at L~517); `max_tokens` fixed at 4096; reuse of name, Mochi and sounds (not licensed, `LICENSE-ASSETS.md`). Our mascot must be original (Part F).

---

## 4. Configurable round limit: comparison and design input

| Tool | Round control | Where | Default | On limit |
|---|---|---|---|---|
| Claude Code (CLI, Desktop engine) | `--max-turns` (print only), SDK `max_turns` | docs/cli-reference, agent-loop | none | `ResultMessage` `error_max_turns`, no final text |
| Claude Code | `--max-budget-usd`, SDK `max_budget_usd` | same | none | budget error subtype; v2.1.217+ stops background subagents |
| Claude Desktop | none documented; embedded SDK forwards `maxTurns`/`maxBudgetUsd` if set | docs/desktop; `index.chunk-41sTXhtI.js`@880528 | unset | user Stop button |
| Codex | none; token budget, rollout budget, sub-agent caps | `core/src/config/mod.rs:1323,1432,1027,1039` | model/context bound | auto-compact, then budget stop |
| Coucou Mochi | 25 read / 80 write turns and 20/60 min | `brain/src/agents.ts:239-240` | as stated | ask for report again (3 turns) |
| Coucou relay | 180 s wall clock, no turn control | `ClaudeService.swift:282` | 180 s | "took too long to answer" (`CLIFailure.timedOut`) |

Input to ADR 0003 (answers chat-a's question): neither Codex nor Claude Desktop exposes a user-facing round flag except Claude Code's `--max-turns`; our own counter in `packages/agent` is mandatory, with provider flags as second guard. Proposed stop reasons mirrored from the evidence: `max_rounds`, `max_budget`, `timeout`, `user_cancel`, `error`. On `max_rounds`, copy Coucou: keep the session and request one summary with a small extra allowance (3), and count failed runs in usage.

## 5. GenUI inputs from this track
- MCP Apps (modelcontextprotocol/ext-apps `87bcdc8`, `specification/draft/apps.mdx`, SEP-1865): tools declare a `ui://` HTML resource; host renders it in a sandboxed iframe via a sandbox proxy (L489); default restrictive CSP when `ui.csp` omitted (L284), declared domains only (L243-310); JSON-RPC over postMessage with `ui/initialize` and host context including `theme`, `styles.variables` (CSS custom properties), `locale` (L618-700, L911-1075); app-provided tools (L1782); security section L2546. This matches our needs for theme, dark mode and locale passing (Part G) and is the standard Claude and others converge on.
- Codex gives the other half: `item/tool/call` lets a client implement dynamic tools, so our host can expose `render_ui` as a client tool and answer with a validated component tree.
- Coucou shows `quick replies` style approval cards as native views, not HTML (`ApprovalQueue`, `AskQuestion.swift`): native catalog for common cases, sandboxed HTML as escape hatch. Same conclusion as chat-a.
- Recommended minimum: native typed catalog first; MCP Apps iframe path for third-party tools; locale and theme in host context.

## 6. KMP blueprint inputs
- Claude Desktop 1.24012.9 ships BOTH an iOS Simulator and an Android Emulator driver (section 1.6), though public docs only cover iOS. The differentiator is therefore not "Android too"; it is KMP-aware flow (one Gradle run target for both, shared preview, Logcat plus os_log side by side) and physical device support (Desktop rejects non-emulator Android serials).
- Codex IDE integration covers VS Code, Xcode and JetBrains, but no KMP-specific flow was found in the pages read.
- Coucou recognizes VS Code, Cursor, Zed, Warp, iTerm, Ghostty, Conductor hosts (`ClaudeHost.swift`) but not Android Studio or Xcode as hosts. [INFERENCE] a KMP user in Android Studio or Xcode terminals appears as a generic terminal pill; validate by checking `TERM_PROGRAM` values for those IDEs (not verified).

## 7. Answers to open questions from other tracks
- chat-a: Codex has no turns limit flag; Claude Code has `--max-turns` and `--max-budget-usd` (above).
- business, BYOK question answered from build facts (not marketing):
  - Claude Desktop 1.24012.9 has an "Inference provider" setting scoped to third-party (`3p`) mode, available from config version 1.2581.0 (`index.chunk-BOXWZA6T.js`, flatKey `inferenceProvider`). Allowed provider values: `anthropic, gateway, vertex, bedrock, mantle, foundry` (same file, set `vWt`). For each Code session it injects credentials into the spawned engine as env vars: `ANTHROPIC_API_KEY` (x-api-key scheme) or `ANTHROPIC_AUTH_TOKEN` (bearer scheme), `ANTHROPIC_CUSTOM_HEADERS`, blanks `CLAUDE_CODE_OAUTH_TOKEN`, and sets `ANTHROPIC_BASE_URL` from the provider host override; Bedrock/Mantle/Vertex are switched with `CLAUDE_CODE_USE_BEDROCK`, `CLAUDE_CODE_USE_MANTLE`, `CLAUDE_CODE_USE_VERTEX`. So BYOK and gateway (managed key or LiteLLM-style proxy) are first-class in the Desktop build; an own-subscription login is the other path (`CLAUDE_CODE_OAUTH_TOKEN`). The iOS simulator pane is documented as unavailable in 3p mode.
  - Codex: `AuthMode` enum has `ApiKey` (key stored by Codex), `Chatgpt` (OAuth tokens persisted and refreshed by Codex), `ChatgptAuthTokens` (tokens supplied by an external host app) and `Headers` (backend auth as request headers) (`codex-rs/protocol/src/auth.rs:9-21`). `ChatgptAuthTokens` is the host-app path: a third-party UI may feed ChatGPT tokens to Codex and answer `ChatgptAuthTokensRefresh` server requests. Custom providers set `env_key` per provider (`model-provider-info/src/lib.rs:176`); `requires_openai_auth` flag at L232. Live: my local token had expired and `turn/start` failed `unauthorized` (probe 8b), which shows refresh is on Codex's side in `Chatgpt` mode.
  - Coucou: both. Keys in Keychain through `SecItemAdd/Delete` with `kSecAttrService` (`ClaudeService.swift:6-25`) for 9 providers, and subscription CLIs driven headless (`CLIRelay.swift:130-178`). ToS of headless subscription use is not assessed here (flag for business).
- cost: Coucou measures per-run cost from Claude's JSON result (`usageOf`, `addUsage`); the plan gauge reads `rate_limits.five_hour/seven_day.used_percentage` and `resets_at` from the statusline payload, clamps 0-200 to 100 and rejects `resets_at` more than 400 days ahead (`ClaudePlanGauge.swift:20-50`). Anthropic and OpenAI price tables are track-business territory and were not checked here.

## 8. Conflicts and confidence
- No conflict with chat-a or business at read time (re-read 2026-12-02 after drafting; `shared/from-track-chat-a.md`, `shared/from-track-business.md`).
- Confidence: Codex and Coucou high (read code). Claude Desktop: docs (high) plus static read of the minified 1.24012.9 bundle (high for argv and strings, low for internal architecture). Not executed.
- Not done: running Claude Desktop; macOS build of Desktop (only the Linux repackage was read, so the iOS frame source in the native binding was not inspected); reading IDE extension source (not in the repo); verifying `codex app-server` schema generation command; verifying `agent_max_depth` default.

## 8a. Verbatim excerpts (short)
Claude Desktop Android video stream, `index.chunk-BxTLqf6I.js`@39266 (minified, reformatted):
```
const h=["-s",t,"exec-out","screenrecord","--output-format=h264",
  "--time-limit=86400","--bit-rate=4M",`--size=${u}`,"-"];
```
Claude Desktop Android touch, @40764:
```
case "touch": { const r = e.phase==="down"?"DOWN":e.phase==="up"?"UP":"MOVE";
  await n(["input","motionevent",r,k(e.x,"x"),k(e.y,"y")]); return }
```
Claude Desktop SDK argv, `index.chunk-41sTXhtI.js`@880528:
```
d&&Y.push("--max-turns",d.toString()), f!==void 0&&Y.push("--max-budget-usd",f.toString())
```
Coucou Mochi turn limits, `brain/src/agents.ts` (read at L239-240 in this session):
```
turnLimit write 80 / read 25 ; timeLimitMs write 60 min / read 20 min
```
Codex handshake, observed on the wire (stdout of `codex app-server`, trimmed):
```
{"id":1,"result":{"userAgent":"w2-probe/0.128.0 (Arch Linux Rolling Release; x86_64) ...","codexHome":"/home/lomartins/.codex","platformFamily":"unix","platformOs":"linux"}}
{"method":"remoteControl/status/changed","params":{"status":"disabled","environmentId":null}}
```
Claude headless trace, `claude -p ... --max-turns 1` (events in order): `system/init -> assistant(tool_use Bash) -> rate_limit_event -> user(tool_result) -> result{subtype:error_max_turns, num_turns:2, terminal_reason:max_turns, total_cost_usd:0.00076}`.

## 8b. Live probes run in this session
- `codex app-server` over stdio: `initialize` returned `{userAgent, codexHome, platformFamily, platformOs}` and a `remoteControl/status/changed` notification; `thread/start` (params `cwd, approvalPolicy, sandbox`) returned `thread, model, modelProvider, serviceTier, cwd, instructionSources, approvalPolicy, approvalsReviewer, sandbox, permissionProfile, activePermissionProfile, reasoningEffort`; `turn/start` emitted `thread/status/changed, turn/started, hook/started, hook/completed, item/started, item/completed(userMessage), error, turn/completed`. The turn failed with `unauthorized` (local ChatGPT token expired), so model streaming and approvals were not exercised live. `codex app-server generate-json-schema` produced 234 JSON files.
- `claude -p ... --max-turns 1 --max-budget-usd 0.10 --output-format json` (haiku, one Bash tool): output is a JSON array of events (`system/init, assistant, rate_limit_event, user, result`); final event `subtype: error_max_turns, is_error: true, num_turns: 2, terminal_reason: max_turns, stop_reason: tool_use, total_cost_usd: 0.00076`, process exit code 1. `usage` carries `cache_creation_input_tokens`, `cache_read_input_tokens`, `iterations[]`; `modelUsage` is per model. Note: `max-turns 1` stopped after one tool turn with `num_turns` 2 (counts the pending tool-result turn); do not assume N means N model calls.

## 9. Run log
Rounds (tool-call turns, whole worker): about 55 through revision 3, plus 9 in revision 4. Tokens and USD cost: not measurable from inside the session (no counter exposed); orchestrator should read them from run logs in `logs/`. Resume state: `track-chat-b/progress.md`.

## 10. Architecture maps (added in revision 4 per orchestrator note section 6)

Evidence: shell output captured 2026-12-02 in this session (`ls`, `grep -rhoE`, `wc -l`, `find`). Pins as in section 0.

### 10.1 Codex (`openai/codex @76d282a`, Rust workspace)

Pruned tree (`codex-rs/` has 131 top-level dirs; only the ones that matter, one line each):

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
```

Module dependency (verbatim, top 15 `use codex_*` targets counted across `codex-rs/core/src`; command: `grep -rhoE '^use codex_[a-z_]+' core/src | sort | uniq -c | sort -rn | head -15`):

```
2882 use codex_protocol      423 use codex_config        305 use codex_tools
 166 use codex_features      159 use codex_history       149 use codex_extension_api
 141 use codex_exec_server   132 use codex_mcp           124 use codex_otel
 124 use codex_network_proxy 113 use codex_analytics     112 use codex_sandboxing
 105 use codex_login          95 use codex_utils_path_uri 84 use codex_thread_store
```

Reverse direction: 17 crates declare `codex-core` as a dependency, including `cli`, `exec`, `app-server`, `app-server-client`, `app-server-transport`, `chatgpt`, `core-api` (`grep -lE '^codex-core = ' */Cargo.toml`). Top importing line of `codex-rs/cli/src/main.rs:6-25`: `codex_app_server_daemon`, `codex_arg0`, `codex_cli`, `codex_exec`, `codex_execpolicy`, `codex_responses_api_proxy`, `codex_rollout_trace`. Reading: `protocol` is the leaf everyone depends on; `core` fans out to ~40 crates; clients never import `core` directly when they talk to `app-server` (JSON-RPC only).

Entry points (`[[bin]]` entries verified): `codex` (`cli/src/main.rs`), `codex-exec` (`exec/src/main.rs`), `codex-tui` (`tui/src/main.rs`), `codex-app-server` (`app-server/src/main.rs`, 178 L). npm shim `codex-cli/package.json` bin `codex -> bin/codex.js`.

Build and packaging: `cargo` workspace `codex-rs/Cargo.toml` plus Bazel (`MODULE.bazel`, `.github/workflows/bazel.yml`); `justfile` recipes (`fmt`, `install`, `bazel-test`, `bazel-clippy`); release via `.github/workflows/rust-release.yml`, `rust-release-provisioned-macos.yml`, `rust-release-windows.yml`; SDK via `sdk.yml`, `python-sdk-release.yml`. [INFERENCE] macOS artifact signing details live in `rust-release-provisioned-macos.yml`; validate: `grep -n 'codesign\|notar' .github/workflows/rust-release-provisioned-macos.yml`.

Mirror in `kmp-ai-studio` (file by file):
- `core/src/session/turn.rs` loop shape (sampling request, tool dispatch, compaction, budget check) -> `packages/agent/src/loop.ts` (adapt; our loop counts rounds, theirs counts token budget).
- `app-server-protocol/src/protocol/common.rs` method catalog (`thread/start`, `turn/start`, `turn/interrupt`, `item/*/requestApproval`) -> `packages/agent/src/protocol.ts` (copy the naming; JSON-RPC over stdio keeps the SwiftUI shell decoupled).
- `protocol/src/protocol.rs` `AskForApproval` + `SandboxPolicy` -> approval/sandbox enums in our config schema (copy).
- `sdk/typescript/src/{exec,thread,events}.ts` -> reference for a thin client over a child process (adapt).
- `execpolicy/` rules -> avoid for MVP (large); keep a 3-value prefix-rule list.

### 10.2 Coucou (`Louis-CFM/coucou @f374e781`, local `~/labs/coucou-src`)

Pruned tree:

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
```

Imports. Swift is a single app target, so "cross-module" means frameworks plus the TS side processes. Verbatim framework counts (`grep -rhE '^import ' NotchBuddy/Sources --include=*.swift | sort | uniq -c | sort -rn | head -15`):

```
128 Foundation  100 SwiftUI  73 AppKit  21 Combine  14 UIKit  14 CloudKit  14 AVFoundation
  9 CryptoKit    6 UserNotifications  6 Speech  6 CoreGraphics  5 WidgetKit  5 AppIntents  4 Security  4 QuartzCore
```

`brain/src` internal imports (`grep -hE "^import .* from '\./"`): `./utils.js` 23, `./config.js` 21, `./elements.js` 10, `./mask.js` 9, `./rawindex.js` 6, `./fts.js` 4, `./digest.js` 4. Runtime cross-process edges (each verified in section 3): Claude Code hooks -> `nb-hook` relay -> unix socket `nb.sock` -> `HookServer.swift`; app -> `claude`/`codex` child processes (`CLIRelay.swift`); app -> `brain` CLI; app <-> `cloud`/`relay` Workers (phone link). Largest files (LOC): `IslandViewContent.swift` 5444, `HookServer.swift` 4747, `SettingsView.swift` 2779, `IslandWindowController.swift` 2268, `MochiOutfitDrawing.swift` 1987, `BotEngine.swift` 1945.

Entry points: macOS app target `NotchBuddy` (SwiftUI app in `Sources/App`); `brain/src/cli.ts` (`npm run dev` = `tsx src/cli.ts`); `cloud/` and `relay/` via `wrangler`. Hook relay is a Python script embedded in `HookServer.swift` (~L4149-4248).

Build and packaging: `NotchBuddy/project.yml` -> `xcodegen generate` -> Release build with `ENABLE_HARDENED_RUNTIME: YES`, `CODE_SIGN_STYLE: Manual`, `-strict-concurrency=complete`; `scripts/release.sh` finds the "Developer ID Application" identity (L66), runs xcodegen (L93), submits with `xcrun notarytool submit "$ZIP" --keychain-profile coucou-notary --wait` (L121), staples (L131). CI `build.yml` runs on `macos-latest`.

Mirror in `kmp-ai-studio`:
- `project.yml` + xcodegen (copy: keeps the `.xcodeproj` out of git and diff-clean).
- `scripts/release.sh` sign/notarize/staple sequence (copy, replace identity and profile names).
- `HookServer.swift` socket + pending-approval queue pattern (adapt, split into files under 500 L; avoid the 4747 L monolith).
- `CLIRelay.swift` argument builder for subscription CLIs (adapt for BYOK-by-CLI, see ToS flag in business track).
- `ClaudeDesktopChatWatcher.swift` AX polling (avoid: fragile, needs Accessibility permission).
- `scripts/test-*.sh` shell tests with fake sockets (copy the idea for `packages/agent` integration tests).

### 10.3 Claude Desktop 1.24012.9 (closed source; static read of installed asar)

Pruned tree reconstructed from `app.asar` (148 JS files; byte totals from `js.pkl` extraction, per-directory):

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

Dependency graph: 82 of 87 `index.chunk-*.js` files `require("./index.chunk-BOXWZA6T.js")` (computed by byte search over the extracted bundle), i.e. BOXWZA6T is the shared kernel; `index.chunk-41sTXhtI.js` embeds the Claude Agent SDK (section 1.2). Entry: `index.pre.js` requires `./index.js` once. Because the code is minified, file-level import lists with real source names are not recoverable; function names are mangled. [INFERENCE] source layout is TypeScript with Vite code-splitting; validate by checking for sourcemaps (`find <extract> -name '*.map'`; none were found in the extraction).

Build and packaging: Anthropic CI is not public. Evidence of shape only: Electron + Vite (`.vite/build`, `.vite/renderer`), packaged AppImage in this Linux repackage (`/opt/claude-desktop/claude-desktop.AppImage`, squashfs). macOS signing path unknown [UNVERIFIED].

Mirror in `kmp-ai-studio`:
- Separate processes per concern: pty-host, mcp-runtime, file-index, transcript-search as workers (copy the isolation idea; in SwiftUI use XPC services or child processes).
- One renderer bundle per window (main, quick, find-in-page): adapt as separate SwiftUI scenes plus one `WKWebView` for GenUI.
- Embedding the Agent SDK instead of writing a loop: adapt (we run the SDK or `codex app-server` as sidecar, section 4).
- Avoid: 5 MB single shared chunk; no seam for third-party review.
