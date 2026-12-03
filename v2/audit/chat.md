# Audit: CHAT-PRODUCTS area of v1 (Paperclip, OpenBot, Claude Desktop, Codex, Coucou, Continue/Open WebUI/LibreChat)

Date: 2026-12-02. Auditor scope: `track-chat-a`, `track-chat-b`, `shared/from-track-chat-*.md`, `synth/sections/03-tools.md`, `03b-competitors.md`, `synth/decisions.md`. Repo paths are relative to the v1 repo. Coucou source checked at the local clone (HEAD `f374e781`, same pin as v1, commit date 2026-12-02).
Tags: `[VERIFIED-LIVE]` = I checked it in this audit. `[INFERENCE]` / `[UNVERIFIED]` carry a validation step. Limits: I did not re-read all of OpenBot/Paperclip code; v1 code citations for them are accepted unless noted. GitHub release pages for Paperclip were rate-limited (not checked).

Bottom line: v1 is strong on *protocol and limits* (file:line, round caps, approval timeouts) and weak on *what the user sees*. There are zero screenshots, no product was run (only a Codex handshake and one `claude -p` probe, `synth/sections/03-tools.md:3`), and "UX" is mostly paraphrased docs. For a v2 aimed at beating the market, the chat area gives a good engine-seam blueprint and almost no validated UX blueprint.

---

## 1. Scorecard vs brief

Depth: 0 none, 1 mentioned, 2 sourced description, 3 sourced + trace/measured. Brief dimensions from `research-brief.md` (UX, system design, agent architecture, one-message+one-tool-call flow, copy/avoid, architecture map).

| Product | UX | System design | Agent architecture | E2E flow (msg + 1 tool call) | Copy/avoid | Arch map (tree, imports, entry, build) | Evidence quality / note |
|---|---|---|---|---|---|---|---|
| OpenBot (pin `d423a107`) | 1: from README/docs, never launched (V13) | 3: lanes, persistence, compaction with line refs (`03-tools.md:112`) | 3: no own loop; turn/start/steer/interrupt `app-server-client.ts:98,898` | 2: provider-side loop, trace by grep not by run | 3: explicit copy list, license guard (PolyForm NC) | 2: large-file counts, no import graph | Code-read, high for code facts; UX unvalidated. |
| Paperclip (MIT) | 1: board UI described from `.tsx`, not seen | 3: budgets, heartbeat, ACP lifecycle | 3: `--max-turns` forward, board-chat spawn args (`board-chat.ts:255-280`) | 3: board-chat route traced `track-chat-a/REPORT.md` 7.2 | 3: copy table (`budgets.ts`, `HtmlArtifactPreview.tsx`) | 2 | Best-traced product in v1. Not launched. |
| Claude Desktop 1.24012.9 | 1: docs only; iOS pane from docs | 1-2: minified bundle, no sourcemaps (UNVERIFIED layout) | 2: SDK forwards `--max-turns` (`index.chunk-41sTXhtI.js`@880528) | 1: CLI `claude -p` probe only; token expired before streaming (`track-chat-b/REPORT.md` 8b) | 2 | 1: Linux AppImage repack, not the macOS app | Static strings from a third-party Linux repack; macOS binary never inspected. |
| Codex (`76d282a`, Apache-2.0) | 1: desktop app = docs text only | 3: JSON-RPC method table with line numbers | 3: `run_turn` `turn.rs:229`, loop L558, bounds in `config/mod.rs` | 2: handshake probe, no full turn captured | 3: "use protocol, not code" | 2: 131 top-level dirs, no import graph | Strongest engine evidence; desktop app UX shallow. |
| Coucou (`f374e781`, MIT) | 1: notch/companion UX not described visually | 3: socket, hook installer, queue caps | 2: Mochi agents turn/time caps `brain/src/agents.ts:238-240` | 2: hook -> approval -> answer path (`HookServer.swift:1152-1190,4215-4233`) | 3 | 2 | Code verified by me (section 2). Scope understated (see 2.5). |
| Continue / Open WebUI / LibreChat (`03b`) | 0-1 | 2 | 2: loop limits via regex | 0 | 1 | 1 | Single-pass, no runtime, confidence "medium" (`03b-competitors.md`). Continue 0 hits for loop cap is a negative grep, not proof. |
| VS Code as chat host (`03-tools.md` 3.6) | 1 | 2 | 2: `chat.agent.maxRequests` 50 (`chat.shared.contribution.ts:3115-3121`) | 0 | 1 | 1 | Covered by track-ide, outside chat tracks. |

Systemic scores: effort per track (v1 `CONTEXT.md`): chat-a 16 calls, chat-b 13 calls for 5+ products. Two tracks of ~15 API calls each is thin for product research; the code facts were mostly pulled via a few big reads. `track-chat-a/REPORT.md` section 0 says ~25 calls, section 7 says ~11 rounds: unreconcilable.

---

## 2. Errors and contradictions

| # | Location | Claim | Why wrong / weak (evidence) | Sev | Fix |
|---|---|---|---|---|---|
| 2.1 | `track-chat-b/REPORT.md` 1.x, `03-tools.md:20`, `shared/from-track-chat-b.md`: "Stop response localized in 16 languages" (`ClaudeDesktopChat.swift:7-20`) | "16 languages" | The set at lines 7-20 has 11 distinct languages (en, fr, es, pt, de, it, id, ja, ko, zh-CN, zh-TW) and ~21 strings; "16" is not countable from the file. [VERIFIED-LIVE: read the file in `~/labs/coucou-src`]. Also: the label is *Coucou matching the Desktop UI by accessibility label*, not evidence Claude Desktop ships 16 locales. The Claude docs list 11 languages (`https://code.claude.com/docs/en/desktop`, nav, accessed 2026-12-02). | L | Say "11 languages, 21 strings, best effort". Do not use as an i18n benchmark. |
| 2.2 | `track-chat-b` section 1.1 correction "full Android emulator path next to the iOS one" vs public docs | v1 resolved the contradiction by marking the earlier claim [SUPERSEDED] but left the product-level conclusion open | Live: the public iOS-only pane doc (`https://code.claude.com/docs/en/desktop-ios-simulator`, 2026-12-02) lists iOS Simulator only; Android is an open feature request (`https://github.com/anthropics/claude-code/issues/102400`, accessed 2026-12-02) and is served by third-party plugins (`github.com/tiwiz/android-emulator-plugin-claude`, `github.com/okumurarin96/device-pilot`). So "a bundle path exists" is true in a Linux repack string search but it is not a shipped feature. Treating it as a competitor Android pane would overstate the incumbent. | M | Record: "Android pane code strings exist in 1.24012.9 bundle; not documented, not announced; feature request open." Re-verify on the macOS build. |
| 2.3 | `03b-competitors.md` Continue "last commit 135 days before clone" | staleness inference | Self-tagged INFERENCE (shallow clone). Do not use for a "Continue is abandoned" claim. | L | `git log -1 --format=%cs` on a full clone. |
| 2.4 | `shared/from-track-chat-a.md`, `track-chat-a/REPORT.md` section 0 vs 7 | call count 25 vs 11 | Internal contradiction, unresolved. | L | Delete the count; use CONTEXT.md measured counts. |
| 2.5 | `03-tools.md` row Coucou: "macOS notch" only; "none for coding (observes via hooks)" | scope of Coucou | Live repo page (accessed 2026-12-02): Swift 42.4%, Rust 18.6%, TS 18.4%, Kotlin 14.1%; Windows/Linux/Android ports, an iPhone app with Lock Screen approvals, 0.9.1 released 2026-12-01 with Coucou Cloud ($9/month, user's own Anthropic key) and "Plans: Solo, Pro and Max ... coming" (`https://github.com/Louis-CFM/coucou`, `/releases`). v1 pins `f374e781` and describes the Mac notch; it does not mention the cloud or the paid-plans direction, which is the closest direct analog to our ADR 0007. | M | Add a "Coucou business model" paragraph (cloud $9, BYOK Anthropic, plans coming) to the business track input. |
| 2.6 | `synth/decisions.md:39` B6 "Coucou HookServer.swift pattern; we deny on timeout instead of falling through" | Coucou pattern timeout 115 s | Code: 115 s, but **110 s for Copilot/Muse requests** (`NotchBuddy/Sources/App/HookServer.swift:1190`), and the relay socket timeout is 115 (`:4134,4573`). On timeout Coucou drops the approval "without a decision" and the agent asks again (`:1185-1186`), i.e. the agent's own fallback, not "falls through". v1's phrasing is close but misses the dual timeout. Also the hook declares `PermissionRequest` 120 s (`:1852`), leaving a 5 s margin. | L | Spec: timeout < hook timeout by a fixed margin; make it provider-specific. |
| 2.7 | `HookServer.swift:33` comment "notch is notification-only, user answers in VS Code" (not cited by v1) | stale comment contradicts the approval flow v1 copies | The same file implements blocking approvals (`:1152-1190`). A reader skimming `HookServer.swift:30-40` gets the wrong model. [VERIFIED-LIVE] | L | None (note for anyone copying). |
| 2.8 | `03-tools.md` 3.4 "Codex ... desktop app (`codex app`; docs now fold it into the ChatGPT desktop app)" and V-items | Codex desktop app described in 1 line | Live: the Codex app for macOS launched 2026-02-02 (OpenAI post `https://openai.com/index/introducing-the-codex-app`; secondary dated 2026-04-08 `https://codex.danielvaughan.com/2026/04/08/codex-desktop-automations`, a blog, not primary). Primary docs now say Codex lives in the "ChatGPT desktop app" with a Chat/Work toggle and a Codex mode; features: worktree threads, inline diff comments, stage/revert chunks, commit/push/PR, scheduled tasks on background worktrees, review queue (`https://learn.chatgpt.com/docs/app`, `https://developers.openai.com/codex/automations`, `/codex/environments/git-worktrees`, `/codex/environments/local-environment`, all 2026-12-02). v1 has none of this feature set, and it is the exact UX a KMP code-review step competes with. | H | Add a dedicated Codex-app UX section; this is the primary benchmark for "agent + diff review". |
| 2.9 | `03-tools.md` Claude Desktop row: panes list | incomplete vs live docs | Live Code-tab doc lists: sessions sidebar, parallel sessions, diff review + PR/CI monitor, Browser pane with app preview, iOS Simulator pane, drag-drop pane layout, terminal + file editor, side chats, cross-session messaging, computer use, Dispatch from phone, cloud + SSH environments, skills/connectors/plugins (`https://code.claude.com/docs/en/desktop`, 2026-12-02). v1 lists most but misses side chat, Dispatch and PR/CI monitoring. | M | Extend the table. |
| 2.10 | `03b` / `03-tools` "Open WebUI License clause 4 applies" | legal | Not an error but an unresolved legal note ("counsel review"); keep out of code-reuse plans. | L | n/a |

---

## 3. Decision-driving claims that are stale/weak

| # | Claim | Location | How to verify | Risk if wrong | Status |
|---|---|---|---|---|---|
| 3.1 | "Codex desktop app = `codex app`, folded into ChatGPT desktop" is enough | `03-tools.md:233` | Read `https://learn.chatgpt.com/docs/app` and `/codex/environments/*` | v2 under-designs the review/worktree/automation UX that is table stakes | [VERIFIED-LIVE] partly: app exists since 2026-02-02 on macOS (OpenAI post), Windows 2026-03-04 (blog, secondary), now in ChatGPT desktop with Codex selector. Confirmed v1 is stale/thin. Also shows a known regression: new cron automations lost the Local/Worktree choice (`github.com/openai/codex/issues/35946`, accessed 2026-12-02) = incumbent weakness. |
| 3.2 | Claude Desktop has (or soon will have) Android pane | `track-chat-b` 1.1 | `https://code.claude.com/docs/en/desktop-ios-simulator`, issue #102400 | Overestimating incumbent -> wrong pitch; underestimating -> missed window | [VERIFIED-LIVE]: docs iOS only; Android open request (16 thumbs-up) and third-party plugins exist. Market gap for KMP is real *today*, but plugins (tiwiz, device-pilot) already deliver a live panel; "nobody has Android live view" is false. |
| 3.3 | Coucou is a notch companion; model reuse = hook/approval pattern | `03-tools.md` 3.5 | Repo page + `/releases` | Missing Coucou Cloud + plans = misjudging a cloned business model | [VERIFIED-LIVE]: 0.9.1 on 2026-12-01; Cloud $9/month; AI-included Solo/Pro/Max "coming". |
| 3.4 | Paperclip / OpenBot current state (pins from 2026-12-02) | `track-chat-a/sources.md` | Repo pages | Pin drift | [VERIFIED-LIVE]: both repos have commits dated 2026-12-02 (Paperclip `51cb918`, OpenBot `5e879c7`; OpenBot 6,328 commits, 48 contributors, TS 96.3%; Paperclip 8,803 commits, 276 contributors, 2,725 tags). Pins are current. Paperclip is far more active than v1's "adapter reference" framing suggests. Releases page not read. |
| 3.5 | Headless use of the user's Claude/Codex subscription is permitted (the Coucou "Mochi" pattern, our CLI adapters) | `03-tools.md` V11, ADR 0007 | Read Anthropic/OpenAI consumer + Agent SDK terms | The whole "subscription adapter" path of B5 can be illegal/ban-prone | [UNVERIFIED]: v1 itself carries it as open; no reading done by v1 or by me. Highest-risk claim in the area. |
| 3.6 | Codex `app-server` JSON-RPC is a stable external contract for third-party clients | `03-tools.md` 3.4 / V5 | `codex app-server generate-json-schema`; check `learn.chatgpt.com/docs/feature-maturity` | We build B5 on a protocol that may be marked experimental | [UNVERIFIED]: v1 generated 234 schema files, but never checked stability/feature maturity. Pin version `0.128.0` local vs `0.170.0` in VS Code agent host row (`03-tools.md:16`): 42 minor versions apart. |
| 3.7 | Round caps: LibreChat 50, Open WebUI 1024, VS Code 50, Continue none, our default 25 | `03b`, B4 | Each pin | B4 default may look low or high vs market | Code-cited; confidence OK for 3 of 4. Continue = negative grep. |
| 3.8 | "Claude Desktop 1.24012.9" is the current macOS version | `track-chat-b` section 0 | Claude release notes; docs say min >= 1.24012.0 for pane | Version-pinned strings stale | [UNVERIFIED]: the repack is Linux; docs show Linux beta apt/.deb now exists (`https://code.claude.com/docs/en/desktop-linux`), so the "repack" caveat may be obsolete. |

---

## 4. Gaps vs brief and vs a best-in-market bar

Vs brief:
- No screenshots/recordings of any product. v1 UX sections are reading-based; `research-brief.md` asks for UX per product.
- E2E "one message + one tool call" is a code trace for Paperclip and Codex only. OpenBot, Coucou BYOK chat, Claude Desktop, Continue/Open WebUI/LibreChat were never run. No measured latency, no token counts per turn, no first-token timing.
- Architecture map: no dependency graph (top imports) for any product; build paths exist for Coucou (`scripts/release.sh` L93-131) and partly Codex.
- Competitors in 3.7 are not the right set for a native macOS KMP tool: missing Cursor, Windsurf, Zed, JetBrains AI Assistant/Junie, Android Studio Gemini + agent mode, Copilot Agent, Kilo/Cline/Roo, Warp, Conductor-style parallel agent tools. These are the real incumbents in KMP developers' workflow. [INFERENCE: validate by listing top tools in the Kotlin Slack / JetBrains KMP survey; no source read in this audit.]
- Owner truth mismatch: v1 chat research studies *general* chat/agent hosts. The owner scope is CHAT + AGENT + RULES with pinned files, read-only code on demand, no editor. v1 never analyzes how incumbents handle **rules files** (AGENTS.md, CLAUDE.md, `.cursor/rules`, Junie guidelines) or **context pinning** as a UX; this is the owner's core value proposition. Codex mentions `AGENTS.md` once (`03-tools.md:235`).
- No analysis of *message-level* UX that matters for trust: diff cards, tool-call cards, plan mode, thinking display, cost meter, interrupt/steer, queued messages, attachments, @-mentions, slash commands, voice.

Vs best-in-market bar (Dec 2026, table stakes from live docs):
- Parallel sessions with worktree isolation (Claude Desktop: per-session worktree toggle default off; Codex app: Local/Worktree/Cloud thread modes).
- Inline diff comments + stage/revert chunk + commit/push/PR from the app (Codex app; Claude diff view + PR/CI monitor).
- Scheduled/automations with a triage inbox (Codex), Dispatch from phone (Claude).
- Built-in preview panes (Claude Browser + iOS Simulator pane).
- Permission modes and sandbox (Claude 5 modes; Codex Seatbelt).
- Mobile companion/notifications (Claude push, Coucou Lock Screen, Codex mobile in ChatGPT app).
v1's product decisions do not name which of these ship in v1.0 vs later; B1-B12 cover seam, approvals, round cap, GenUI, but not parallel sessions, worktrees, automations, diff comments.

---

## 5. Keep list (strongest findings to carry into v2)

1. Agent loop ownership table: who owns the loop in each product (`03-tools.md:16`). Key insight: nobody except Codex core owns a loop; hosts drive CLIs/SDKs. Directly supports B5.
2. Codex app-server contract with line numbers (`app-server-protocol/src/protocol/common.rs:583,589,595,785,1145,1158,1164`; approvals L1956-1987; notifications L2135-2183) and the generated schema (234 files). Best protocol to mimic for the event stream.
3. Codex bounds: no step counter; bounded by token/rollout budget (`config/mod.rs:1323,1432`), `agent_max_threads` 6, `agent_max_depth` 1, exec timeout 10 s (`exec.rs:67`).
4. Paperclip board-chat spawn: wall clock 120 s kill instead of `--max-turns`; `MAX_CONCURRENT_BOARD_CHATS = 3`; last 20 comments; `--dangerously-skip-permissions`, `cwd:"/tmp"` (`server/src/routes/board-chat.ts:65,255,273,280`). Good "avoid" example.
5. Paperclip budget model: scope company|agent|project, warn 80%, hard stop pauses and cancels work (`server/src/services/budgets.ts:99-103,407`). Fits the cost track.
6. Paperclip stop revokes write authority (`server/src/agent-run-cancellation.ts`) and iframe sandbox for HTML artifacts (`ui/src/components/HtmlArtifactPreview.tsx:5-12`).
7. OpenBot compaction: threshold 0.8, stop after 2 ineffective, pre-expiry 0.9 of cache TTL (`src/backend/agent/context-compaction.ts:39`, `cache-expiry-compaction.ts:1-4`). License PolyForm NC: pattern only.
8. OpenBot idempotent send key and lane FIFO (`agent-service.ts:7319-7321`, `agent/drain-scheduler.ts:140-172`).
9. OpenBot typed UI blocks (confirm/quick_replies/choice/form) + sandboxed HTML visual replies (`packages/contracts/src/ui-blocks.ts`, `chat-visual.ts`): fits GenUI ADR 0004.
10. Coucou approval queue: cap 5 (`ApprovalQueue.swift:37`), timeout 115/110 s (`HookServer.swift:1190`), socket security 0600 + same-UID (`getpeereid`) + 32 conn ceiling (`HookServer.swift:36`). Verified by me.
11. Coucou hook installer: preview merge, backup, refuse if file changed since preview (`ClaudeSettingsFile.swift:5-60`). Pattern for editing user `settings.json`.
12. Coucou Mochi limits: 25 read / 80 write turns, 20/60 min, final "ask for report" fallback (`brain/src/agents.ts:238-240,305,347,357`). Verified. The "asked for its report with what it has" fallback is a concrete UX answer to hitting the cap.
13. Competitor round caps (LibreChat 50 `packages/api/src/agents/config.ts:9`, Open WebUI 1024 `env.py:1086-1092`, VS Code 50).
14. Claude Desktop permission modes (Manual/Accept edits/Plan/Auto/Bypass) and requirement list for iOS pane (v1.24012.0, Xcode 26.x/27, local only, not third-party providers). Matches live doc [VERIFIED-LIVE].
15. Licensing map (Apache/MIT/PolyForm NC/Open WebUI license) in `03-tools.md:36-37`: what to copy vs what to read only.

---

## 6. Decision review

Owner product truth in CONTEXT.md: CHAT + AGENT + RULES; read-only on-demand code view; pinned files; embedded sim/emulator; no IDE.

**B5 Engine seam (`synth/decisions.md:38`): typed event stream modeled on Codex app-server/VS Code AHP; Codex and `claude -p stream-json` as provider adapters alongside BYOK HTTP.** Verdict: KEEP the seam, REVISE the scope.
- Keep: provider-neutral event stream is the right abstraction; Codex's methods/notifications are the best-documented model.
- Revise 1: make **BYOK HTTP the first-class adapter and the subscription CLI adapters optional**, because ToS for headless subscription use is unverified (3.5) and Claude Desktop's own iOS pane is unavailable on third-party providers (docs, 2026-12-02) which indicates providers gate features. A product whose core adapter may be banned is a launch risk.
- Revise 2: owner truth says the agent works from pinned files + rules without reading code by default. The seam needs first-class events for `context/pinned`, `rules/applied`, and `code/viewRequested` (read-only review). Codex/VS Code events assume the agent reads the repo freely. v1's seam is silent on this; it is the differentiator.
- Revise 3: pin a provider contract test per adapter (schema from `generate-json-schema`), since Codex version gap (0.128 local vs 0.170 in VS Code row) shows churn.

**B6 Approvals (`decisions.md:39`): blocking request, queue cap 5, 115 s timeout fails closed to "deny and tell the agent".** Verdict: KEEP, REVISE detail.
- Keep fail-closed; better than Paperclip's `--dangerously-skip-permissions` and OpenBot defaults. Cap 5 matches Coucou `ApprovalQueue.swift:37`.
- Revise: 115 s is Coucou's number tied to a 120 s hook timeout, not a UX number. For an in-app chat (our own process owns the loop), the timeout can be unbounded or user-set; keep a fixed margin only for hook-based providers. Define one rule: `approval_timeout = provider_hook_timeout - margin`, none for BYOK.
- Revise: add "Always allow this rule" persistence (Coucou passes `permission_suggestions` back, `HookServer.swift:4215-4233`) and a Plan/Accept-edits mode like Claude Desktop; 5 modes is the market bar.
- With "no code reading by default", most approvals will be write/run actions; make the approval card show a diff or the exact command (Claude Desktop shows a diff or command card, `03-tools.md:59`).

**ADR 0001 Shell: native SwiftUI macOS 14+, Swift 6, Developer ID notarized, no sandbox, Sparkle (`decisions.md:22`).** Verdict: KEEP, with one condition.
- Keep: product needs adb/emulator/xcrun/idb; embedded sim windows; Coucou proves the release path (xcodegen -> notarytool -> staple). Claude Desktop is Electron-class; Codex app is Electron-like [INFERENCE: validate by inspecting the app bundle], so native is a real differentiator (memory, startup).
- Condition: v1 evidence for "native wins" is not measured. Cost of SwiftUI: theming 8 themes + syntax highlight + KDoc hover + a chat list that handles streaming markdown is nontrivial; Coucou's own lesson `IslandViewContent.swift` 5444 LOC / `SettingsView.swift` 2779 (verified) shows native UIs bloat. Require a spike measuring streaming-markdown performance in SwiftUI/AppKit vs WKWebView before M1. [INFERENCE: validate with a 100k-token streamed message benchmark.]
- Condition 2: KMP developers on Linux/Windows exist, but iOS pane requires Mac anyway; macOS-only is fine for v1. State it.

---

## 7. UX patterns v1 described WITHOUT visual evidence: screens a visual teardown must capture

v1 has zero screenshots of any analyzed product. For each, capture at 1x and 2x, light and dark, with an agent mid-tool-call and a pending approval.

**Codex app (inside ChatGPT desktop, Codex mode)**
1. Thread list grouped by project, with Local / Worktree / Cloud badges. Docs: `https://learn.chatgpt.com/docs/app`, `https://developers.openai.com/codex/environments/git-worktrees`.
2. Diff pane with inline comments + stage/revert chunk + commit/push/PR. `https://developers.openai.com/codex/environments/local-environment`.
3. Triage/review queue from a scheduled task. `https://developers.openai.com/codex/automations`, intro post `https://openai.com/index/introducing-the-codex-app`.
4. Approval card (command/file change) under the "Ask for approval" permission mode. `https://learn.chatgpt.com/docs/permission-modes`.

**Claude Desktop (Code tab)**
1. Session sidebar with parallel sessions + environment/folder/permission/model row under the prompt box. `https://code.claude.com/docs/en/desktop` ("Start a session").
2. Diff view with comments + PR/CI status. Same page, "Review changes with diff view", "Monitor pull request status".
3. iOS Simulator pane next to chat (Attach simulator, device menu). `https://code.claude.com/docs/en/desktop-ios-simulator`. Capture also the permission prompt "allow Claude to use this device".
4. Permission mode selector and a permission card (diff/command). Same desktop page, "Choose a permission mode"; and a Browser pane preview ("Preview your app").
5. Android alternative: the plugin panel (`https://github.com/tiwiz/android-emulator-plugin-claude`, `https://github.com/okumurarin96/device-pilot`) for competitive device-preview comparison.

**Coucou**
1. Notch pill idle + expanded with an approval card, and the queue with >1 pending. README `https://github.com/Louis-CFM/coucou` (gif/screens), `/releases` 0.9.0 onboarding ("Mochi wakes up in the notch").
2. Mochi results page (Mochis -> Results) and Plans page (`Plans` button). Release notes 0.9.0/0.9.1.
3. iPhone Lock Screen approval. README.
4. Mascot moods/animation states (relevant to Berilo/Beryl). Local clone: `~/labs/coucou-src/docs/`, and App assets (mascot in `LICENSE-ASSETS.md`: do not reuse).

**Paperclip**
1. Board chat (Conference Room) stream view, experimental flag `enableConferenceRoomChat`. `ui/src/pages/BoardChat.tsx`; run locally with `pnpm dev` (V13).
2. Budget/cost dashboard with warn at 80% and hard stop state. `https://github.com/paperclipai/paperclip` README.
3. Agent/org chart and ticket (issue) detail with run transcript.

**OpenBot**
1. Chat with typed UI block (confirm/quick_replies/form) and HTML visual reply. `https://github.com/nightly-labs/openbot` README; `packages/contracts/src/ui-blocks.ts`.
2. Task queue / lanes and agent-to-agent view. README.
3. Browser control panel with approval. README.

**Open WebUI / LibreChat / Continue**: one screen each: artifact/MCP app frame rendering, since the sandbox decision (B14) compares them. Local runs per `03b-competitors.md` validation items.

---

## 8. Ideas from this area that would make KMP AI Studio beat the market

Each ties to an incumbent weakness seen above.

1. **Rules-first context UI ("what the agent knows")**: pinned files + active rules shown as chips above the composer, with a token meter and a diff of what changed vs last turn. Incumbents show attachments but not a persistent, inspectable "context contract". Owner truth: agent works without reading code by default; make that visible and auditable. Evidence of gap: no product in v1 tables exposes this; Codex only reads `AGENTS.md` silently (`03-tools.md:235`).
2. **KMP-aware rules pack**: ship defaults for `commonMain/androidMain/iosMain` expect/actual, Gradle version catalogs, Compose Multiplatform patterns, kotlinx-coroutines pitfalls, as rules. Generic hosts (Claude, Codex) have no KMP target model. Validate with the JetBrains kotlinconf-app project as the demo (owner truth).
3. **One device pane for both platforms**: iOS Simulator + Android emulator in one pane with a "Run on device" flow (build, install, launch) shown as a stepper. Claude Desktop ships iOS only; Android is an open request with 16 reactions (`issues/102400`) and plugins in a browser pane. A native pane with both is a real gap. Technical anchor from that issue: emulator gRPC `EmulatorController` `streamScreenshot`, discovery file under `~/Library/Caches/TemporaryItems/avd/running/` [UNVERIFIED path on current Android Studio; validate by listing it after starting an AVD].
4. **Agent runs verify on device by default for UI changes**: after a Compose edit, build, install, screenshot, compare, then show before/after in chat. Claude does this for iOS only (docs "verify its own changes").
5. **Read-only review step with KDoc quick-doc and Kotlin highlight** (owner truth) as the replacement for opening an editor: ADR 0012. Differentiator vs Codex/Claude which push users into diff/editor panes.
6. **Parallel sessions with worktrees as default-on for write tasks** (Claude default off; Codex user choice). Combine with a Gradle build cache/daemon strategy, since parallel KMP builds are heavy. [INFERENCE: validate by running two Gradle builds in worktrees and measuring time and RAM.]
7. **Approval cards that show a diff or command, with "always allow this rule" and a plan mode**; fail-closed timeout (B6). Better than Paperclip's skip-permissions and OpenBot's defaults.
8. **Cost guardrail UI**: per-conversation budget, warn 80%, hard stop that cancels work (Paperclip `budgets.ts` model) rendered as a meter. Claude/Codex hide cost behind plan limits; BYOK users want it.
9. **"Hit the cap" graceful finish**: Coucou asks the agent for its report with what it has when turns run out (`brain/src/agents.ts:305,357`) instead of aborting. Adopt for B4.
10. **Native performance claim you can prove**: publish cold start, idle RAM, streaming 50k tokens vs Electron-class Claude Desktop/Codex app measured on the same Mac. Requires the benchmark in section 6 first.
11. **Localization as a feature**: pt-BR/es default UI. Claude docs ship pt-BR docs; Open WebUI/LibreChat have pt-BR locales (`03b`); Codex/Claude desktop UI locale coverage [UNVERIFIED]. Berilo/Beryl mascot moods tied to agent states (idle/thinking/success), reflecting Coucou's notch character approach but with a distinct IP (Coucou assets are all-rights-reserved).
12. **Mobile companion later**: Coucou (Lock Screen approval), Claude (push), Codex (mobile). Cheap v2 slot: push approvals via APNs; not v1.

---

Files written: this file only (`audit/chat.md`). Repo untouched.
