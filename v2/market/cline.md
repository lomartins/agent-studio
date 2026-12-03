# Cline (extension + Desktop app)
Access date for all live sources: 2026-12-02.

- **Vendor:** Cline Bot Inc., Apache-2.0
- **Current version + date:** v4.1.28, 2026-11-26 (https://github.com/cline/cline/releases/tag/v4.1.28, 2026-12-02)
- **Platforms:** VS Code, JetBrains, CLI, Desktop app
- **Pricing:** Open source BYOK plus Cline provider usage billing (label "Usage-Billing" in screenshot) [UNVERIFIED pricing page].
- **Protocols (MCP/ACP/AGENTS.md/skills/app-server):** MCP + marketplace, skills (.cline/skills, .agents/skills), .clinerules, hooks.
- **Parallel agents / worktrees:** Desktop session list; multiple sessions; remote SSH tasks (screenshot).
- **Approval + diff-review UX:** Per-step approval, diff view, checkpoints [UNVERIFIED].
- **Cost/limit visibility:** Model/billing shown in composer.
- **Turn/round/budget limits:** Auto-approve limits [UNVERIFIED].
- **Mobile/device feature:** None.

## 3 strengths
1. BYOK plus any provider
2. MCP/skills marketplace
3. Open source

## 3 user complaints
1. Desktop: ~150 past sessions marked failed after update - https://github.com/cline/cline/issues/
2. Desktop 0.0.48: sessions over ~8 MiB cannot resume - https://github.com/cline/cline/issues/15203
3. Second Windows account cannot start Hub (shared port) - https://github.com/cline/cline/issues/15725

## Table stakes we must match
- Per-step approval
- MCP marketplace
- BYOK

## Weakness = our opening (KMP-focused macOS app)
Desktop app young and buggy; no worktree-per-task, no KMP awareness.

## Screenshots
- shots/raw/cline-1.png - Cline desktop app: sessions sidebar, chat with collapsed tool calls and command output, composer with billing/model/effort and branch indicator.
- shots/raw/cline-2.png - Cline desktop Marketplace: Skills/MCP/Plugins tabs, category chips and verified list.
