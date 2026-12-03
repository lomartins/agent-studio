# Paperclip
Access date for all live sources: 2026-12-02.

- **Vendor:** paperclipai (paperclip.ing), MIT
- **Current version + date:** Version not extracted; latest commit 2026-12-02 (https://github.com/paperclipai/paperclip, 2026-12-02); ~118.9k stars
- **Platforms:** Self-hosted web/desktop (Node)
- **Pricing:** Open source MIT; BYO agents/keys.
- **Protocols (MCP/ACP/AGENTS.md/skills/app-server):** MCP gateways (screenshot); adapters incl. OpenCode [UNVERIFIED rest]; skills in .agents/skills.
- **Parallel agents / worktrees:** Company/org-chart of agents with issues (PAP-xxxx), worktree banner on issues.
- **Approval + diff-review UX:** Issue-based review, planning mode, properties panel.
- **Cost/limit visibility:** Tokens/health per MCP gateway; budgets [UNVERIFIED].
- **Turn/round/budget limits:** Budget caps [UNVERIFIED].
- **Mobile/device feature:** None.

## 3 strengths
1. Org/issue model for many agents
2. MCP gateway management UI
3. Fast open-source cadence

## 3 user complaints
1. create_issue returns HTTP 500 even when created - https://github.com/paperclipai/paperclip/issues/14969
2. Model-profile stamps bypass enabled:false - https://github.com/paperclipai/paperclip/issues/9430
3. Orphaned repair action on cancel - https://github.com/paperclipai/paperclip/labels/bug

## Table stakes we must match
- Issue tracking for agents
- MCP management

## Weakness = our opening (KMP-focused macOS app)
Management metaphor (company), not hands-on coding review; no KMP.

## Screenshots
- shots/raw/paperclip-1.png - Paperclip issue detail with worktree banner, company rail, nav, planning-mode reply composer and Properties panel.
- shots/raw/paperclip-2.png - Paperclip MCP gateway detail: summary cards for On/Apps/Tokens/Health and Who-can-use-it permissions card.
