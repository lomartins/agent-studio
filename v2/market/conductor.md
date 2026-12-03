# Conductor
Access date for all live sources: 2026-12-02.

- **Vendor:** Conductor (Meta-affiliated per https://www.conductor.build/announcement)
- **Current version + date:** 0.102.0, 2026-12-01 (https://www.conductor.build/changelog, 2026-12-02)
- **Platforms:** macOS; cloud workspaces
- **Pricing:** App pricing not extracted [UNVERIFIED]; uses your Claude/Codex/Cursor/OpenCode subscriptions or keys; Muse Code with Meta subscription/API key.
- **Protocols (MCP/ACP/AGENTS.md/skills/app-server):** Runs Claude Code, Codex, Cursor, OpenCode, Muse Code; Graphite stacks; GitHub/Linear issues.
- **Parallel agents / worktrees:** Each task gets own workspace, branch, files, terminal, diff, review path (https://www.conductor.build/docs); batch archive/mark-read; cloud assign.
- **Approval + diff-review UX:** Changes tab with PR Ready-to-merge, Checks, Review tabs and Merge button (screenshot).
- **Cost/limit visibility:** Delegated to underlying agents.
- **Turn/round/budget limits:** Delegated.
- **Mobile/device feature:** Cloud workspaces; no phone feature seen.

## 3 strengths
1. Workspace-per-task with PR/merge panel in one window
2. Agent-agnostic (Claude, Codex, Cursor, OpenCode)
3. Fast release cadence

## 3 user complaints
1. git worktree add fails because directory already exists - https://www.reddit.com/r/ClaudeCode/comments/1rvcshm/cant_for_the_life_of_me_get_conductor_to_work_at/
2. Troubleshooting page lists auth/GitHub issues - https://www.conductor.build/docs/troubleshooting/issues
3. Frequent fix churn, e.g. 0.32.0 interactive question fix - https://www.conductor.build/changelog/0.32.0-github-issues-graphite-stacks-continue-chats-table-of-contents

## Table stakes we must match
- Worktree workspaces
- PR panel
- Multi-agent selection

## Weakness = our opening (KMP-focused macOS app)
Web-dev oriented, closed source; no Android emulator/Gradle awareness, no KMP target view. Closest direct competitor to our shape.

## Screenshots
- shots/raw/conductor-1.webp - Conductor Mac app: workspace sidebar, agent chat with tabs, PR panel with Changes list and Run/Terminal area.
- shots/raw/conductor-2.webp - Conductor light theme: pinned and per-workspace list, chat thread with tool-call collapses and changed-file chips, right PR panel (Ready to merge, Merge button, Changes 74, Checks, Review) and Run pane.
