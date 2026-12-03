# LibreChat
Access date for all live sources: 2026-12-02.

- **Vendor:** LibreChat (joining ClickHouse)
- **Current version + date:** v0.8.9 (https://www.librechat.ai/changelog/v0.8.9, 2026-12-02)
- **Platforms:** Self-hosted web
- **Pricing:** Open source; BYOK per endpoint [licence UNVERIFIED].
- **Protocols (MCP/ACP/AGENTS.md/skills/app-server):** MCP (MCP Apps), Agents, Responses API, Agent Channels (Slack), Tool Search.
- **Parallel agents / worktrees:** Background responses; experimental SDK-backed agents with remote runtimes.
- **Approval + diff-review UX:** Clearer tool approvals, inline Ask User, pause/resume/stop/steer/queue.
- **Cost/limit visibility:** Not documented.
- **Turn/round/budget limits:** None.
- **Mobile/device feature:** Experimental BYOM machine enrollment with per-chat workspaces and PR status.

## 3 strengths
1. Multi-provider chat with MCP Apps
2. Tool-approval UX improving
3. Active changelog

## 3 user complaints
1. Responses API rejects parallel client tool calls - https://github.com/LibreChat-AI/LibreChat/issues/17916
2. Agents API duplicates system instructions - https://github.com/LibreChat-AI/LibreChat/issues/17740
3. Empty-memory instructions injected into agents - https://github.com/LibreChat-AI/LibreChat/issues/17416

## Table stakes we must match
- Provider switching
- Tool approvals

## Weakness = our opening (KMP-focused macOS app)
Web chat product; no local repo editing. Out of segment.

## Screenshots
- shots/raw/librechat-1.png - LibreChat v0.8.8 dark: icon rail, Projects/Pinned/Chats sidebar, endpoint selector, composer.
