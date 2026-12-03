# OpenAI Codex (macOS/Windows app, CLI, IDE extension, cloud)
Access date for all live sources: 2026-12-02.

- **Vendor:** OpenAI
- **Current version + date:** CLI 0.173.0 (https://developers.openai.com/codex/changelog, 2026-12-02); app launched macOS 2026-02-02, Windows 2026-03-04 (https://openai.com/index/introducing-the-codex-app/)
- **Platforms:** macOS + Windows desktop app, CLI, IDE extension, web/cloud
- **Pricing:** Included in ChatGPT Free/Go/Plus ($20)/Pro/Business/Edu/Enterprise; usage-based API billing also listed (https://developers.openai.com/codex/pricing, 2026-12-02). Plus limits are local messages per 5 h window.
- **Protocols (MCP/ACP/AGENTS.md/skills/app-server):** MCP yes; skills shared across app/CLI/IDE; AGENTS.md; open-source CLI; Codex App Server protocol (used by OpenBot).
- **Parallel agents / worktrees:** Built-in worktrees so multiple agents work the same repo; threads organised by project; Automations on schedule.
- **Approval + diff-review UX:** Review changes in thread, comment on diffs, open in editor; native OS sandbox; permissions selector in composer; in-app browser pane.
- **Cost/limit visibility:** Allowance shown in app; GitHub issue reports desync between web analytics and app (openai/codex#23192).
- **Turn/round/budget limits:** 5-hour local windows (Plus), Pro has no 5-hour limit; cloud tasks cost more.
- **Mobile/device feature:** Chat Bar (Option+Space) quick entry; phone control not documented in extracts [UNVERIFIED].

## 3 strengths
1. Worktrees + parallel threads first-class
2. Shared config/skills across CLI, IDE, app
3. Automations with review queue

## 3 user complaints
1. Usage limits desync between web analytics and macOS app - https://github.com/openai/codex/issues/23192
2. Chat Bar blocked by usage-limit banner while allowance remains - https://github.com/openai/codex/issues/47503
3. Quota consumption since Nov 26: analysis of 761 calls on Plus - https://community.openai.com/t/codex-quota-consumption-since-nov-26-a-documented-analysis-of-761-model-calls-on-plus/1422616

## Table stakes we must match
- Parallel threads in worktrees
- Inline diff review + comments
- Skills/MCP/AGENTS.md
- Sandbox + approval selector
- Automations

## Weakness = our opening (KMP-focused macOS app)
Web/JS-oriented demos; no Android/KMP toolchain integration, no emulator/Compose preview; usage meter unreliable. Opening: KMP-aware run targets and cost/limit transparency.

## Screenshots
- shots/raw/codex-1.webp - Codex desktop app start screen: left sidebar (pinned, projects, chats), Commit/diff-stats toolbar, composer with permissions, model, reasoning and branch selectors.
- shots/raw/codex-2.webp - Codex app with thread pane (diff summary, composer, model picker) beside an in-app browser previewing the built page.
- shots/raw/codex-3.webp - Codex in a VS Code-like IDE: activity bar, Codex Diff editor, right chat/task panel with Edited-files summary, Undo/Review and follow-up box.
