# Continue
Access date for all live sources: 2026-12-02.

- **Vendor:** Continue Dev (acquired by Cursor, June 2026)
- **Current version + date:** v2.0.0 VS Code, 2026-06-19 (https://github.com/continuedev/continue/releases/tag/v2.0.0-vscode, 2026-12-02)
- **Platforms:** VS Code, JetBrains extensions; CLI
- **Pricing:** Hosted billing disabled after acquisition; legacy Starter $3/M tokens, Team $20/seat (third-party summary, 2026-07-22) [UNVERIFIED]. Open source BYOK.
- **Protocols (MCP/ACP/AGENTS.md/skills/app-server):** MCP, rules, custom assistants; AGENTS.md [UNVERIFIED].
- **Parallel agents / worktrees:** No parallel agents UI.
- **Approval + diff-review UX:** Per-tool permission prompt, inline diff in editor (screenshot).
- **Cost/limit visibility:** BYOK; none.
- **Turn/round/budget limits:** None.
- **Mobile/device feature:** None.

## 3 strengths
1. BYOK and local models
2. Config-as-code assistants
3. Open source

## 3 user complaints
1. Agent cannot execute write or terminal tools - https://github.com/continuedev/continue/issues/13478
2. Config error loop opens settings.json - https://github.com/continuedev/continue/issues/13331
3. IntelliJ reject edit triggers assertion - https://github.com/continuedev/continue/issues/13489

## Table stakes we must match
- Tool permission prompts
- BYOK model choice

## Weakness = our opening (KMP-focused macOS app)
Acquired and wound down; extension-bound. Opening: users seeking an open BYOK agent tool.

## Screenshots
- shots/raw/continue-1.png - Continue panel in VS Code-style editor showing tool-permission prompt (Cancel / Continue).
- shots/raw/continue-2.png - Continue chat panel with agent response, mode/model dropdowns and @ context button.
