# Visual teardown notes, batch b1 (IDE-native tools). Opus vision pass, 2026-12-02

Source images: shots/raw/<file> (index-b1.json has page_url + image_url). Notes are what is visible in the pixels.

## Gemini in Android Studio
- gas-1 (1392x1114) Proposed-change card inline in chat: "Proposed change to MainActivityViewModel.kt" (clickable), Diff header with -0/+19 counts, elided top (zigzag), green added lines (KDoc). Actions: Accept Change (primary blue), Reject Change, Auto-Approve (wand). Blocking banner with gradient border "Waiting for you to accept or reject a change..." + Stop (red square). Composer "Ask Gemini, use @filename to attach source files", "Context (1)". Footer disclaimer.
  Weak: diff viewport ~10 lines for +19 change, no line numbers; Auto-Approve scope invisible; unlabeled chevron/wand/clock icons; no cost/tokens.
- gas-2 (512x288) Agent Sessions header + Recent Chats popover: titles + relative times, "Active" with spinner. Transcript behind: verb-first one-line tool rows (Read, Thought, Searched for, Grepped for).
  Weak: duplicate "New Conversation" titles; only one status (Active), no waiting/failed/done; popover hides transcript.
- gas-3 (512x259) "Fix the build errors in my project" -> Build card: hammer, "Build finished successfully" green badge, collapsible Output Log (Gradle tasks, nowinandroid). 
  Weak: log is mostly UP-TO-DATE noise, no error/warning extraction, no "what was fixed" summary, no duration, nested scroll.
- gas-5 (560x464) Model picker grouped by provider: Google AI Studio (Gemini 2.5 Pro/Flash/Flash Lite), Ollama (gemma3 variants), LM Studio (gpt-oss-20b), Manage Models. Active model chip next to send.
  Weak: no cost/context/speed/tool-support hints; no local-vs-cloud privacy cue.
- gas-6 (2190x1450, marketing composite, KMPStarterKit project, Pixel 10 Pro selector) Callouts: (1) "Changes (2 files)" bar with Keep All / Revert All, per-file +N; composer "Ask AI, @ to mention, /plan and other / actions"; model chip "Gemini 3.7 Flash"; context counter "72.3K / 1M". (2) Commit window "Review Pending Changes with AI". (3) Git log "Review Commit with AI".
  Weak: all-or-nothing keep/revert; tiny ambiguous icons; counter unexplained.
- gas-7 (1999x1604) Settings > Tools > AI: Agent Permissions, Agent Shell Sandbox, Editor, MCP Servers, Model Providers, Prompt Library. Model Assignment by ROLE: Fast (Gemini 3.5 Flash Lite: AQI summaries, next edit, commit messages) / Thinking (Gemini Pro Latest: Journeys, New Project Agent).
  Copy: role-based model assignment with "used for" captions; permissions + sandbox as first-class settings.

## JetBrains AI / Junie / Air
- jb-1 (2236x1276, light, spring-petclinic) Diff opened in editor tab next to chat; chat chips "OwnerController.java +14 -21"; composer row: + / Default mode / Auto / Debug Mode; footer: agent "Junie", model "Gemini 3.7 Flash . Medium effort", Feedback.
  Weak: no approve/undo on chips (applied immediately?); 3 overlapping selectors (mode, autonomy, agent); no usage meter.
- jb-2 (908x600) Agent picker popup: Chat (checked) | JetBrains Pick: Recommended -> Junie | Agents: Claude Agent, Codex, GitHub Copilot, Junie | "+ Install From ACP Registry...".
  Fact: JetBrains IDEs host third-party agents via ACP (table stakes, Dec 2026). Weak: modes and providers mixed in one list; no auth/cost state per agent.
- jb-3 (950x630, light) Transcript: user prompt in grey card, "Attachments 1"; assistant "Added attachments 5" file chips with language icons. Weak: two different attachment counts unexplained; chips do not say read/edited/referenced.
- jb-4 (1088x400) Mode popup: Default mode / Plan / Goal (no descriptions). Toolbar + / Default mode / Auto / Debug Mode; footer Junie / Gemini 3.7 Flash . Medium effort (half-circle effort glyph) / Feedback.
- jb-6 (2518x1318) Junie CLI "Code Review": findings anchored to path:line written as risk + verification step; checkbox partial accept; "Accept all ctrl+a / Accept selected ctrl+s", key legend (enter details, space select, esc cancel). Weak: no explicit Reject; no severity.
- jb-7 (2800x1800, dark, Air-style workspace, webshop-api) Left "Agent sessions" grouped by project/branch with status glyph, +/- stats, relative time, blue "Input required" badge; footer "AI Usage" ring gauge. Session opens as a TAB next to file tabs. Transcript: collapsed activity lines "Read 6 files, used 3 tools", "Edited 5 file +241 -128", "Ran 1 command"; result "CartControllerTest passed". Changed-files card "5 files changed . Since last turn" + Review + undo. Composer chips "6.1 Sol Medium", "Auto review".
  BEST-IN-CLASS for supervising parallel agents. Weak: tiny low-contrast metadata; card says 5 files lists 3; no per-file accept; cryptic model label.

## Cross-cutting (b1)
Table stakes now: inline diff card with +/- counts; accept/reject (+ auto-approve); session list with live status; provider-grouped model picker incl. local (Ollama/LM Studio); context/token counter; agent picker with ACP registry (JetBrains) ; role-based model assignment; build card with pass/fail badge; permissions + shell sandbox settings.
Nobody shows: money cost per run, a pre-run estimate, which rules/context the agent used, device evidence (screenshot) attached to the result, Android+iOS together.

## Xcode 27 intelligence (Apple)
- xc-2 (980x568) Agent chat LEFT column, editor center, SwiftUI preview canvas RIGHT (Landmarks, iPhone 17 Pro). Toolbar "Build Succeeded | Today 9:41". Transcript: collapsible "Thinking" cards with one-line headline + file-change cards "LandmarkDetailView +3 -1" with M badge and code excerpt. Composer "Message Codex".
  Copy: cause and effect visible together (chat + preview). Weak: narrow chat, translucent low-contrast sidebar, no accept/revert visible.
- xc-3 (980x654, hero) Settings > Intelligence: Providers OpenAI (ChatGPT and Codex), Anthropic (Claude and Claude Agent), Add a Provider; MCP "Xcode Tools" toggle.
- xc-4 (1800x970, annotated) Dedicated conversation WINDOW, three panes: conversation sidebar (folders/groups, Archive, "New Conversation" split button to pick agent or model, New Group) | transcript ("18s . 1 file edited" turn footer; "Xcode reports no issues in the file") | artifacts pane (diff of the edited file, green additions). Composer "Follow up with Codex", model picker, revert icon. Menu: Show Transcript, Show Artifacts, Verbose, History, Rename, Workspace Theme.
  Copy: three togglable panes (history / transcript / artifacts); per-turn footer with time + files edited; agent chosen at conversation creation.
- xc-5 (1644x1862) Settings > Intelligence: Agents list (Claude Agent/Anthropic, Codex/OpenAI, Antigravity/Google, each "Get"), "Add an Agent..."; MCP "Allow External Agents to Use Xcode Tools: Always" (Xcode notifies when agents connect); Chat section ("In Xcode 27, agents are becoming the primary way..."), ChatGPT in Xcode, Claude Sonnet & Opus, Add a Chat Provider.
- xc-6 (1164x950) "Add an ACP Agent" sheet: Name / Executable (absolute path) / Interpreter (optional); copy "Agents have full use of Xcode, and can access your project context". Add disabled until valid.
  Fact: Xcode 27 is an ACP client and an MCP server for external agents. Weak: no Browse, no env/args, no test connection.

## GitHub Copilot in Xcode
- gh-1 (1920x1080) Chat panel RIGHT; floating "Diff View" window LandmarkList.swift +9 -0 overlapping editor and canvas; tool lines with green checks "Edited LandmarkList.swift with replace_string_in_file tool", "Ran get_errors tool"; "Completed" + thumbs; "1 file changed" bar + Done; composer Ask|Agent toggle + model "Claude Sonnet 4.5".
  Copy: named tools (trust), self-verification (get_errors) before done. Avoid: floating diff window over the work; ambiguous "Done".

## Alex Sidebar (Xcode companion; status per market/alex-sidebar.md)
- alex-1 (3232x2224) Settings: OpenRouter key, Custom Models (OpenAI-compatible; Model ID, Base URL 127.0.0.1:11434, API key, "Can send images", Test Model, Remove), Base Models visibility list with team admin override.
  Copy: Test Model button, capability flags per model, hide models from picker. Avoid: copy says "no localhost" while example is localhost.
- alex-2 (3232x2224) Narrow chat window "ChatApp": file chip in user turn, "Restore Checkpoint" per user turn, bordered monospace tool cards with check ("Web search results...", "Added SPM Package ... successfully"), "Waiting for model.", pill "Cmd-Backspace stop".
  Copy: checkpoint per user turn; stop with shortcut. Weak: no composer while running (cannot queue), faint restore affordance.

## Amper / KMP tooling (JetBrains)
- kmp-1 (2048x1126) Amper module.yaml (product: jvm/lib) + template file split; hover diagnostic "From template X: Unknown value junit-8. Expected one of [junit-4, junit-5, none]" + Read more + "Built-in Kotlin project schema"; "New Session" agent button in toolbar.
  Copy: error provenance + valid values in diagnostic. Not a KMP target demo.

## Cross-cutting update (b1 full)
- Agent hosting is table stakes in ALL three IDE families: JetBrains (ACP registry: Claude Agent, Codex, Copilot, Junie), Xcode 27 (ACP agents + MCP Xcode Tools; Claude Agent, Codex, Antigravity), Android Studio (BYOK providers incl. Ollama/LM Studio). "Bring your own agent" alone is not a differentiator.
- Preview-next-to-chat exists per platform: Xcode (SwiftUI canvas next to chat), Android Studio (Compose previews generation). Nobody shows both platforms.
- Review UX converges on: changed-files card (+/-), "since last turn" scope, Keep/Revert All, per-turn footer (time + files), checkpoint per user turn.
- Gaps across all screenshots: no money cost, no pre-run estimate, no "rules/context used" display, no device screenshot evidence attached to a result, no cross-platform run.
