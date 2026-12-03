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
