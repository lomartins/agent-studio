# Visual teardown notes, batch b2 (agent desktops and chat apps). Vision pass, 2026-12-02

Source images: shots/raw/<file>; page_url and image_url in shots/raw/index-b2.json. Notes = what is visible in the pixels.

## Claude Code (desktop / web product page)
- claude-desktop-1.webp (920x920) Single chat column. Tool log lines with green dots: "Read 256 lines", "Read localizationUtils.ts", "Write (src/test/localization.ts)"; status "Pondering..."; composer "Queue another message..." (queueing while running), mode chip "Ask before editing" next to file chip, "/" button, stop square. No cost/usage/time. Weak: no visible approve/reject on Write; code cut off.
- claude-desktop-2.webp (920x920) New session: "Ready to code..." prompt, repo row "acme/production/apps" + searchable branch dropdown over a truncated sessions list. Copy: repo+branch chosen before the run. Weak: dropdown hides sessions.

## Codex app (OpenAI)
- codex-1.webp (3600x2026) Left sidebar: New chat, Search, Plugins, Automations, Pinned threads with ages, Projects, Chats, Settings. Composer strip: "Default permissions", model "GPT-5.4", effort "Extra High", "Work locally", branch "main"; top-right "Commit" dropdown, "+1,368 -13". Copy: permission+model+effort+location+branch in one strip. Weak: tiny low-contrast text.
- codex-2.webp (3984x2696) Thread left; right pane = in-app BROWSER preview (tabs Summary | Browser, 127.0.0.1:4173). Thread: "Worked for 27s", "2 files changed +32 -3" + Undo, file rows "demo/app.js +27 -1", "demo/styles.css +5 -2", "1 comment", "1 finding", mode "Commenting" (user comments on the rendered preview). Composer "Ask for follow-up changes". No cost.
  KEY ANALOG for us: preview-next-to-thread with comment-on-preview. Our equivalent = device frames (Android+iOS) with tap-to-comment.
- codex-3.webp (1600x900) Codex in IDE: "Codex Diff" tab with stacked per-file hunks, "441 unmodified lines" collapsed; chat card "Edited 3 files" + Undo + Review; "4 files changed +87 -3"; "Open in" for desktop.png / mobile.png (screenshots as artifacts). No cost/time.

## Cursor
- cursor-1.png search/replace + SKILL.md editor; no agent content (weak evidence).
- cursor-2.png Agent chat with "Fixes implemented" Area/Change table + "Verification" section; "Review" next to "4 Files"; editor "Review Next File" (step-through review); palette "View: New Agents Window", "View: All Agents"; composer "Plan, Build, / for commands, @ for context", model "Composer 2 . Fast".
- cursor-3.png Agent summary with demo SCREENSHOT, "Testing" checklist (green checks + one warning), "Create PR" split button, Draft PR link, "Send follow-up". Copy: result = evidence (screenshot + tests) + one action.
- cursor-4.png Agents window: PR bar "PR #5466", "Open", "21 Files Changed +6234 -1008", "Review +42", "Checkout ...", "Squash & Merge" (dimmed) above the diff. No cost/time.

## Conductor (Mac app, parallel agents in worktrees)
- conductor-1.webp / conductor-2.webp (3022x1954, dark + light) Sidebar Home/Create/Search/Pinned/"My workspaces"/Team with age stamps; center chat with workspace tabs; right review panel tabs "All files | Changes 74 | Checks | Review", header "Ready to merge" + green "Merge" + "#8376"; chat summary lists commit, PR and Vercel build status, "Commit and push all changes"; turn stats "2m, 4s", "17 tool calls, 3 messages"; bottom-right Run/Terminal pane "Start Dev ⌘R", "Test your changes here." (empty). Model "GPT-5.6 Sol High". No cost.
  Copy: merge-readiness header + Checks tab + per-workspace run pane. Weak: run pane is a terminal, no device/app view.

## Coucou (Louis-CFM/coucou)
- coucou-1.png Hub: FLOW (Dictation, Notetaker, Statistics...) and NOTCH (General, Active pills, Agents, Chat, Integrations, Voice, Shortcuts) nav; "Ready . hold fn"; usage stats; "Unlimited and free".
- coucou-2.png Notch chat: "Claude" chip with green dot, typing dots, mascot with badge, "Continue..." input. Weak: unlabeled icons.
- coucou-3.png Notch tracking a Claude Code session: mascot + "Claude Code", step checklist Read (check) / Edit (spinner) / Bash / Done, live diff panel of src/invoice.ts. Copy: progress checklist + live diff together. Weak: no stop/approve here.
- coucou-4.png Approval card: "Claude Code veut lancer une commande", command chip `npx prisma migrate deploy`, buttons "Refuser [N]" / "Toujours autoriser" / "Autoriser [Y]" (primary), "4 en cours". Copy: exact command + keyboard hints. Weak: "always allow" with no scope next to a deploy command.

## Zed
- zed-1.webp ACP Registry page from palette ("zed: acp registry"): agents with version, description, ID (Auggie CLI, Factory Droid, GitHub Copilot v1.417.0, Mistral Vibe, OpenCode, Qwen Code), filters All/Installed/Not Installed, Install buttons. Weak: no trust/permission info per agent.
- zed-2.webp Ollama provider card: setup steps, `ollama run gpt-oss:20b`, API URL default http://localhost:11434 (no connection state visible).
- zed-3.webp Model picker: searchable list, check on "Claude Opus 4.6", "Configure ⌥⌘C"; thread list "Recent"; agent panel next to code with diff gutter. Weak: no price/context/capability hints.

## Kiro (AWS)
- kiro-1.png (2880x1654) Sessions sidebar (New session, Sessions, Recent); thread "SECURITY.md across repos" with Repo/PR table; tool log "Cloned repo 5", "Applied steering files", "Applied learnings"; composer repo chips, "7 tools", "Auto". Turn footer: "Est. Credits Used: 1.65  Elapsed Time: 2m 4s".
  ONLY product in the 51 screenshots that shows spend per turn (credits, not money). Also shows which rules ("steering files") were applied. Weak: credits are not currency; no inline diff.

## Devin Desktop (Windsurf successor branding)
- windsurf-1.png (1200x630, marketing) Agent | Editor toggle; Spaces + grouped sessions; Board/List toggle; "Running 2"; session status "Waiting for approval", "Working..."; ages. Copy: board of sessions by status. Weak: unexplained dot colours.

## Warp
- warp-1.png (1448x828, promo) Agent transcript with tool rows; plan text; diff card with "Cancel ^C", "Refine R", "Edit E", "Apply Changes ↵". Copy: review actions with printed shortcuts; "Refine" as a first-class action.

## Continue
- continue-1.png Permission prompt "Continue wants to read the current file" with "Cancel" / "Continue". Weak: does not name the tool or path; product name = button label.
- continue-2.png Resolved approval collapses to a green-check line; "1 context item" expandable; composer "Agent" mode + model chip.

## Cline (desktop app)
- cline-1.png (2560x1600) Sidebar "+ Session", "Schedule", "Customize", sessions with ages; turn summary "Worked for 6s and made 2 tool calls"; "Command Output" block; composer "Cline Usage-Billing", "Claude Sonnet 5", effort "Low". No dollar amount visible even with usage billing.
- cline-2.png Marketplace: tabs All/Skills/MCP/Plugins with counts (Skills 38, MCP 149, Plugins 15), category chips. Weak: no install state or permission info per row.

## Paperclip
- paperclip-1.png Worktree banner; issue detail with Chat/Activity/Related work; Properties: Reviewers, Approvers (first-class fields), Monitor "Not scheduled"; "Planning" mode chip.
- paperclip-2.png MCP gateway: On toggle, cards "1 app . 15 tools", "Tokens 0 active", "Health All green"; "Who can use it" with scope/profile chips. Copy: plain-language access rule. Weak: tool counts inconsistent (15 vs 10).

## OpenBot
- openbot-1.webp Rooms with role-tagged agents (Chief of staff, Research, Product engineer, Go-to-market), artifact chip "release-note-draft.md", unread badges. No approvals, cost or health.

## LibreChat / Open WebUI
- librechat-1.png v0.8.8: Projects, Pinned, month-grouped chats; endpoint pill shows only "LibreChat" (model unclear).
- owui-1.png Sidebar Models/Notes/Channels/Folders/Chats; tabbed artifact pane with URL bar rendering a dashboard next to chat.

## Cross-cutting (b2) and combined verdict (b1+b2, 51 images)
1. Review pattern has converged: "N files changed +A -D" card with Undo/Review in the thread, step-through or PR-style diff in a side pane (Codex, Cursor, Conductor, Claude Code, Xcode, JetBrains Air, Android Studio). Table stakes, not a differentiator.
2. Preview-next-to-thread is the new frontier, but only for the web: Codex in-app browser with comment-on-preview (codex-2), Open WebUI artifact pane, Cursor demo screenshot in the summary (cursor-3). For mobile it exists only per platform (Xcode SwiftUI canvas, Android Studio). No screenshot shows Android and iOS together.
3. Run surfaces are terminals: Conductor "Run" pane (empty terminal, "Start Dev ⌘R"), Cline "Command Output". None shows an app running on a device as the run result.
4. Money is invisible: 0 of 51 screenshots show currency per turn or per run. Closest: Kiro "Est. Credits Used: 1.65", JetBrains "AI Usage" ring, Android Studio "72.3K / 1M" context, Cline "Usage-Billing" label without amount.
5. Rules are mostly invisible: only Kiro shows "Applied steering files"; JetBrains shows attachments counts. No product shows which rule changed the agent's behaviour.
6. Approvals: best = exact command + keyboard hints (coucou-4, warp-1); weakest = "always allow" without scope (coucou-4), "Continue wants to read the current file" without path (continue-1). Nobody shows a scoped always-allow ("this command in this repo").
7. Session supervision: status per session ("Input required", "Waiting for approval", "Running 2") is table stakes for parallel agents (Air jetbrains-ai-junie-7, Devin windsurf-1, Conductor, Codex).
8. Legibility is a common weakness: tiny low-contrast metadata in Codex, Cursor, Conductor, Air, Zed. A legible, high-contrast density is an achievable visual differentiator.
