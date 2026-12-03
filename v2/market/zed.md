# Zed
Access date for all live sources: 2026-12-02.

- **Vendor:** Zed Industries
- **Current version + date:** Stable 1.31.0, December 2026 (https://zed.dev/releases/stable, 2026-12-02)
- **Platforms:** macOS, Windows, Linux
- **Pricing:** Free $0; Pro $10/mo incl. $5 tokens, then API list price +10 percent; Business $30/seat (https://zed.dev/pricing, 2026-12-02). BYOK and ChatGPT-subscription models supported.
- **Protocols (MCP/ACP/AGENTS.md/skills/app-server):** ACP external agents via ACP Registry (https://zed.dev/docs/ai/external-agents); MCP; global skills from ~/.agents/skills incl. remote; Markdown plans and subagent display for ACP agents (1.31.0).
- **Parallel agents / worktrees:** Parallel threads in Agent Panel; worktree handling not confirmed [UNVERIFIED].
- **Approval + diff-review UX:** Multibuffer review of agent edits; per-thread model/profile pickers; tool permission profiles.
- **Cost/limit visibility:** Token usage billed on account.
- **Turn/round/budget limits:** Not documented.
- **Mobile/device feature:** None.

## 3 strengths
1. ACP registry makes Zed neutral host for third-party agents
2. Native Rust speed
3. Multibuffer diff review

## 3 user complaints
1. Claude Code agent panel errors; ignores default model/mode - https://github.com/zed-industries/zed/issues/50304
2. New agent panel a downgrade in many ways - https://github.com/zed-industries/zed/discussions/30596
3. Switching LLM provider clears pending agent edits/review - https://github.com/zed-industries/zed/issues/44060

## Table stakes we must match
- ACP client support
- Per-thread model/profile choice
- Multibuffer review
- BYOK

## Weakness = our opening (KMP-focused macOS app)
Editor-first; no multi-agent orchestration board or per-task worktree dashboard; no KMP workflow. Opening: ACP host + Gradle-aware task runner.

## Screenshots
- shots/raw/zed-1.webp - Zed ACP Registry tab with agent cards and command palette query "acp".
- shots/raw/zed-2.webp - Zed AI settings: Ollama provider configuration with API URL field.
- shots/raw/zed-3.webp - Zed agent panel model-selector dropdown (search, Zed provider group, Configure) over blurred diff editor and recent threads.
