# OpenBot
Access date for all live sources: 2026-12-02.

- **Vendor:** nightly-labs (PolyForm Noncommercial 1.0.0)
- **Current version + date:** Daily releases; latest commit 2026-12-02 (https://github.com/nightly-labs/openbot, 2026-12-02)
- **Platforms:** Desktop (Electron), iPhone app
- **Pricing:** Free noncommercial license; BYO agents/subscriptions.
- **Protocols (MCP/ACP/AGENTS.md/skills/app-server):** Codex App Server, Claude Code, ACP for Grok, OpenCode, Gemini, Cursor, Cline, Kimi, Devin, Copilot, Mistral, Hermes (README).
- **Parallel agents / worktrees:** Persistent agents each with own workspace and conversation; agent-to-agent messaging.
- **Approval + diff-review UX:** README warns agents run danger-full-access with approvalPolicy never: no per-action approvals.
- **Cost/limit visibility:** Not documented.
- **Turn/round/budget limits:** Not documented.
- **Mobile/device feature:** Mobile app; prompt-driven agent creation on desktop and mobile.

## 3 strengths
1. Broadest agent adapter list
2. Persistent teammates model
3. Local queues and embedded browser

## 3 user complaints
1. Gemini provider stops after app update - https://github.com/nightly-labs/openbot/issues?q=is%3Aissue+sort%3Acomments-desc
2. Feature request: sort agents by activity, distinguish run types - https://github.com/nightly-labs/openbot/issues?q=is%3Aissue+is%3Aopen+sort%3Aupdated-desc
3. Unsafe default: no approvals (README warning) - https://github.com/nightly-labs/openbot

## Table stakes we must match
- Multi-agent adapters
- Local-first

## Weakness = our opening (KMP-focused macOS app)
Chat-room metaphor, no diff review, no approvals, noncommercial licence. Opening: safe approvals and diff review.

## Screenshots
- shots/raw/openbot-1.webp - OpenBot multi-agent chat: workspace rail, conversation list (Launch room, Chief, Research, Builder) and delegated thread with file attachment.
