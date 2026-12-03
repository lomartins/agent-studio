# Warp (Agentic Development Environment)
Access date for all live sources: 2026-12-02.

- **Vendor:** Warp
- **Current version + date:** Version not extracted [UNVERIFIED]; weekly releases (https://docs.warp.dev/changelog/, 2026-12-02)
- **Platforms:** macOS, Linux, Windows
- **Pricing:** Start $0 + usage (inference at API rates, $3.50/agent hour); Scale $250/mo per team + usage (https://warp.dev/pricing, 2026-12-02). Individual credit plans changed; GitHub issue cites 1500 fixed credits (warpdotdev/warp#7961).
- **Protocols (MCP/ACP/AGENTS.md/skills/app-server):** MCP; rules/AGENTS.md [UNVERIFIED]; cloud factory workflows; third-party CLI agents in terminal.
- **Parallel agents / worktrees:** Multiple agent panes/tabs; Warp-hosted cloud sandboxes.
- **Approval + diff-review UX:** Agent plan then diff card with Cancel/Refine/Edit/Apply Changes (screenshot).
- **Cost/limit visibility:** Credit / per-agent-hour metering; users report surprises.
- **Turn/round/budget limits:** Credit-based.
- **Mobile/device feature:** None.

## 3 strengths
1. Terminal-native agent loop with plan+diff card
2. Cloud sandboxes for agents
3. Block-based command UX

## 3 user complaints
1. After exhausting credits will not use own API-key models - https://github.com/warpdotdev/warp/issues/7961
2. Credit usage bug: simple prompts consume many credits - https://github.com/warpdotdev/Warp/issues/9210
3. Why keep trying? (disillusioned user) - https://www.reddit.com/r/warpdotdev/comments/1uzbn4g/why_keep_trying/

## Table stakes we must match
- Plan then diff apply
- Credit/limit meter
- MCP

## Weakness = our opening (KMP-focused macOS app)
Terminal-first; weak project-level diff review and Android/KMP tasks. Opening: IDE-grade review with terminal as a pane.

## Screenshots
- shots/raw/warp-1.png - Warp split panes: agent debugging output left, plan and green code diff with Cancel/Refine/Edit/Apply Changes right (README banner).
