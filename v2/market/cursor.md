# Cursor (Cursor 3 Agents window)
Access date for all live sources: 2026-12-02.

- **Vendor:** Anysphere; cursor.com blog now shows a "Cursor is now Grok Build" banner [UNVERIFIED what that means]
- **Current version + date:** Cursor 3.x; forum report cites 3.11.19 (https://forum.cursor.com/t/agents-window-launches-on-off/165744); Cursor 3 post https://cursor.com/blog/cursor-3
- **Platforms:** macOS, Windows, Linux (IDE); Agents window; cloud agents
- **Pricing:** cursor.com/pricing fetch returned a grok.com/pricing page (Free, Plus $8, Premium $30, Super $100, Ultra $200) on 2026-12-02; Cursor-specific prices not confirmed [UNVERIFIED]. Cursor acquired Continue (Jun 2026).
- **Protocols (MCP/ACP/AGENTS.md/skills/app-server):** MCP, rules, skills, subagents; Composer 2 model; AGENTS.md and ACP [UNVERIFIED].
- **Parallel agents / worktrees:** Agents window is multi-workspace/multi-repo, parallel local and cloud agents, local-to-cloud handoff (https://cursor.com/blog/cursor-3).
- **Approval + diff-review UX:** Agent thread with Review button, Review Next File, PR view with Squash & Merge, command palette agent actions (screenshots).
- **Cost/limit visibility:** Usage-based; forum users report stricter limits.
- **Turn/round/budget limits:** Not documented.
- **Mobile/device feature:** No phone feature confirmed [UNVERIFIED]; cloud agents.

## 3 strengths
1. Agents window with PR/diff beside thread
2. Local to cloud handoff
3. Composer 2 fast model

## 3 user complaints
1. Now we have much stricter usage limits - https://forum.cursor.com/t/now-we-have-much-stricter-usage-limits/152209
2. Agents Window feedback: pushes agent-only experience - https://forum.cursor.com/t/agents-window-feedback/160057
3. Trapped in Agents Window / forced on - https://forum.cursor.com/t/trapped-in-cursor-agents-window/157432

## Table stakes we must match
- Parallel agents with PR/merge in-window
- Command palette agent actions
- Rules/skills/MCP
- Local+cloud agents

## Weakness = our opening (KMP-focused macOS app)
VS Code fork with forced Agents Window complaints and limit anger; nothing KMP-specific (Gradle sync, iOS/Android targets). Opening: native macOS, calm UI, KMP project model.

## Screenshots
- shots/raw/cursor-1.png - Cursor editor with project search/replace panel on the left and Markdown editor on the right.
- shots/raw/cursor-2.png - Cursor on macOS: agent chat panel (Agent/Composer 2 input) left, editor right, ">agents" command palette overlay listing agent commands.
- shots/raw/cursor-3.png - Cursor Agents window: agent conversation/summary with follow-up input beside the source editor.
- shots/raw/cursor-4.png - Cursor Agents window with agent thread, PR/diff view and command palette offering Open Editor Window / New agent.
