# Claude desktop app (Code tab) + Claude Code CLI
Access date for all live sources: 2026-12-02.

- **Vendor:** Anthropic
- **Current version + date:** Claude Code 2.1.334 (changelog RSS, 2026-12-01: https://code.claude.com/docs/en/changelog/rss.xml); desktop app has no separate version string in the docs [UNVERIFIED]
- **Platforms:** Desktop: macOS, Windows (+ARM64), Linux beta; CLI; web/cloud sessions; SSH sessions (https://code.claude.com/docs/en/desktop, 2026-12-02)
- **Pricing:** Subscription: Free $0, Pro $17/mo annual ($20 monthly), Max from $100/mo (https://claude.com/pricing, 2026-12-02); also API/Console billing and extra-usage credits. Usage limits every 5 h and weekly.
- **Protocols (MCP/ACP/AGENTS.md/skills/app-server):** MCP yes; skills yes; CLAUDE.md memory (AGENTS.md support not confirmed in extracts [UNVERIFIED]); no ACP in desktop docs [UNVERIFIED]; desktop exposes local, cloud and SSH environments.
- **Parallel agents / worktrees:** Desktop docs describe multiple sessions, cloud sessions and SSH; per-session worktree isolation [UNVERIFIED]. Cowork/Dispatch handle longer agentic work.
- **Approval + diff-review UX:** Permission modes: Manual (asks before edits/commands, shows diff to accept/reject), Accept edits, Plan, Auto, Bypass. Diff view with inline comments, PR/CI monitoring, Browser pane preview, iOS Simulator pane, panes for chat/diff/browser/terminal/editor (desktop docs).
- **Cost/limit visibility:** Plan-level usage limits; in-app per-task cost meter not confirmed [UNVERIFIED].
- **Turn/round/budget limits:** Auto mode requires Opus/Sonnet 4.6+ or Haiku 5.5; no fixed turn cap documented in extract; limits are 5-hour + weekly windows.
- **Mobile/device feature:** Dispatch (send tasks from phone) and iOS Simulator pane for app testing; Claude mobile app exists.

## 3 strengths
1. Permission-mode ladder with diff accept/reject
2. Multi-pane workspace (chat/diff/browser/terminal/editor) plus cloud and SSH
3. iOS Simulator pane lets agent run and test an iOS app (rare)

## 3 user complaints
1. Weekly limit exhausted in 1-2 days, extra charges - https://github.com/anthropics/claude-code/issues/106598
2. Usage drains faster since mid-Oct 2026 with unchanged workflow (Windows desktop app) - https://github.com/anthropics/claude-code/issues/105621
3. Weekly usage ~100% 24 h after reset on Ultra plan - https://github.com/anthropics/claude-code/issues/107883

## Table stakes we must match
- Permission modes + per-change diff review
- Plan mode before execution
- Browser/terminal/diff panes
- Cloud/SSH/local environment picker
- MCP + skills + scheduled tasks

## Weakness = our opening (KMP-focused macOS app)
Android/KMP untouched: only an iOS Simulator pane exists; no Gradle/Kotlin-aware tooling, no Android emulator or Compose preview pane, no KMP target matrix. Opaque usage is the loudest complaint.

## Screenshots
- shots/raw/claude-desktop-1.webp - Claude Code session view with prompt, Read/Write tool timeline, green code diff preview, "Ask before editing" mode chip and stop button (marketing crop of the web/desktop client).
- shots/raw/claude-desktop-2.webp - Claude Code new-session screen: prompt box, GitHub repo selector and open branch-search dropdown over a sessions list (cropped marketing image).
