# Coucou
Access date for all live sources: 2026-12-02.

- **Vendor:** Louis Raille (Louis-CFM/coucou), MIT code
- **Current version + date:** 0.9.1, 2026-12-01 (CHANGELOG.md in local clone, HEAD f374e781 2026-12-02)
- **Platforms:** macOS notch overlay (Mochi), iPhone app (becoming Botan); linux/windows folders in repo
- **Pricing:** Open source; Plans page (Solo/Pro/Max) for hosted features (CHANGELOG 0.9.0); Cloud needs own Anthropic key. Exact prices not read [UNVERIFIED].
- **Protocols (MCP/ACP/AGENTS.md/skills/app-server):** Observes Claude Code, Codex, Cursor Agent, Antigravity; cloud Mochis with GitHub app.
- **Parallel agents / worktrees:** Session avatars in notch; Cloud Mochis run PR Reviewer, Issue Triage, Night Shift.
- **Approval + diff-review UX:** Notch approval card: refuse / always allow / allow with key hints; iPhone approval (CHANGELOG).
- **Cost/limit visibility:** Each Mochi run keeps its cost (brain mochi usage).
- **Turn/round/budget limits:** Reviews stop after 25 turns or 20 minutes (CHANGELOG 0.9.0).
- **Mobile/device feature:** iPhone Live Activity/Dynamic Island, start task from iPhone, Botan hardware device.

## 3 strengths
1. Notch approval UX across several agents
2. iPhone approval and Live Activity
3. Cloud Mochis keep working while Mac sleeps

## 3 user complaints
1. No independent complaint threads found [UNVERIFIED]; issues tracker - https://github.com/Louis-CFM/coucou/issues
2. Single-maintainer risk [INFERENCE] - https://github.com/Louis-CFM/coucou
3. Full experience depends on Botan hardware [INFERENCE] - https://github.com/Louis-CFM/coucou

## Table stakes we must match
- Cross-agent approvals
- Notch/menu-bar presence
- Phone approval

## Weakness = our opening (KMP-focused macOS app)
Companion/monitor, not a workspace with diff review or KMP tooling. Opening: full studio with the same approval ergonomics.

## Screenshots
- shots/raw/coucou-1.png - Coucou macOS window: Flow/Notch sidebar, hero banner, dictation history, stats and Notetaker cards.
- shots/raw/coucou-2.png - Coucou notch overlay chat: Claude conversation card with mascot and Continue input.
- shots/raw/coucou-3.png - Coucou notch overlay tracking a Claude Code session: agent status checklist (Read/Edit/Bash/Done) beside live diff of src/invoice.ts.
- shots/raw/coucou-4.png - Coucou notch approval card: Claude Code wants to run a command, Refuser / Toujours autoriser / Autoriser with key hints and other session avatars.
