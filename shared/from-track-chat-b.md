# from-track-chat-b (W2: Claude Desktop, Codex, Coucou)
Pinned: codex 76d282a (Apache-2.0, Rust); coucou f374e781 (MIT code, assets reserved); claude CLI 2.1.333; ext-apps 87bcdc8. Claude Desktop is closed source: docs-only, internals marked [INFERENCE].

## Key findings
- Codex core has NO max_turns/max_steps; it bounds by token budget (core/src/config/mod.rs:1323), rollout budget (L1432), agent_max_threads=6, agent_max_depth=1, exec timeout 10 s (exec.rs:67). Answers chat-a: no Codex turns flag.
- Claude Code has --max-turns (print only) and --max-budget-usd (client-side estimate); both default to no limit; stop subtype error_max_turns. Claude Desktop documents no round limit.
- Codex app-server JSON-RPC is the best UI/agent seam: thread/start, turn/start, turn/steer, turn/interrupt; server requests item/commandExecution/requestApproval, item/tool/call (client dynamic tools) (app-server-protocol/src/protocol/common.rs:583-2183). Schema export via `codex app-server generate-json-schema` / `generate-ts`.
- CORRECTION (supersedes my earlier note): Claude Desktop 1.24012.9 (static read of app.asar) ships BOTH iOS and Android drivers. Android = `adb exec-out screenrecord --output-format=h264 --bit-rate=4M` stream + `screencap -p` + `adb input tap|swipe|motionevent`, `emulator -avd` boot, emulator serials only, NO scrcpy. iOS = `xcrun simctl boot` + `simctl io recordVideo --codec h264`; live frame source is native or behind flag iosSimulatorH264 (not verified). Built-in MCP servers `Claude Code iOS Simulator` (control, build) and `Claude Code Android Emulator` (control). Docs only describe iOS. Evidence: REPORT.md 1.6.
- Desktop embeds the Claude Agent SDK; it forwards --max-turns/--max-budget-usd/--permission-prompt-tool stdio/--include-partial-messages when set. Approvals reach the UI via stdio permission-prompt tool, not hooks.
- Live probe: `claude -p --max-turns 1` with one tool call returned subtype error_max_turns, num_turns 2, exit 1, still reports total_cost_usd.
- Coucou approvals: hook -> unix socket -> fd held open until click, 115 s timeout, max 5 queued (HookServer.swift:1053-1200, ApprovalQueue.swift:37).
- Coucou Mochi agents: 25 read / 80 write turns, 20/60 min, recovery after error_max_turns by asking for a report with 3 extra turns, worktree per run (brain/src/agents.ts:225-400).
- Coucou runs user's subscription CLIs headless with read-only flag sets (CLIRelay.swift:130-178) and also supports BYOK keys in Keychain (ClaudeService.swift).
- MCP Apps (ext-apps SEP-1865) defines ui:// sandboxed HTML with host theme, CSS variables and locale in host context: candidate GenUI escape-hatch protocol.

- BYOK (build-level): Claude Desktop 3p mode injects ANTHROPIC_API_KEY/AUTH_TOKEN + ANTHROPIC_BASE_URL or CLAUDE_CODE_USE_BEDROCK/VERTEX/MANTLE into the engine (providers: anthropic, gateway, vertex, bedrock, mantle, foundry). Codex AuthMode = ApiKey | Chatgpt | ChatgptAuthTokens (host app supplies tokens) | Headers (codex-rs/protocol/src/auth.rs:9-21). Both support managed-key/gateway style hosts.

## Decisions (proposed to synthesis)
- Own round counter in packages/agent; stop reasons: max_rounds, max_budget, timeout, user_cancel, error. On max_rounds keep session and ask for a summary with +3 rounds (Coucou pattern).
- Treat the agent engine as a subprocess behind JSON-RPC (Codex app-server style) or own loop; UI speaks thread/turn/item events with started/delta/completed.
- Approvals as blocking requests with enumerated answers, queue cap and timeout that fails open to the agent's own prompt.
- Do not reuse Coucou name, Mochi, sounds (LICENSE-ASSETS.md).

## Terms
- Thread/turn/item (Codex): thread = conversation, turn = one user input to completion, item = message, command, file change, tool call.
- Pill (Coucou): per-agent status chip. Mochi: Coucou mascot and its background agents (do not reuse).
- Hook relay: small process that turns an agent hook event into a socket message and returns the decision.

## Open questions for other tracks
- track-business: ToS posture of driving a user's own claude/codex CLI subscription headless (Coucou does this). Not evaluated here.
- track-devices: Android side is answered (screenrecord h264 piped, input motionevent, no scrcpy; see REPORT 1.6). Open: iOS live frame source (native binding @ant/claude-native in the macOS build); needs the macOS app to inspect. Physical Android devices are rejected by Desktop: that is our gap.
- track-design: Coucou draws its character in code (Canvas/TimelineView), no assets; consider same for our SVG/SwiftUI mascot.
- track-cost: Coucou reads plan windows (five_hour, seven_day) from Claude statusline rate_limits; Claude Code JSON result gives costUsd, cache read/write tokens.

## Contradictions
- none with chat-a or business at final reread (2026-12-02).

## Revision 4 (2026-12-02)
- REPORT section 10 added: architecture maps (tree, top imports, entry points, build/packaging) for Codex, Coucou, Claude Desktop.
- Codex: protocol crate is the leaf (2882 `use codex_protocol` lines in core); 17 crates depend on codex-core; clients should talk JSON-RPC to app-server.
- Coucou: release path is xcodegen -> Release build -> notarytool -> staple (scripts/release.sh L93-131); reuse for our macOS app.
