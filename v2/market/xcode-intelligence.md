# Apple Xcode intelligence (26.x / 27.x)
Accessed 2026-12-02. Tags: [INFERENCE] = reasoned, not sourced; [UNVERIFIED] = not confirmed on a live primary page.

- **Vendor:** Apple.
- **Version:** Xcode 26.3 added agentic coding (Claude Agent, Codex), 2026-02-03 (https://www.apple.com/newsroom/2026/02/xcode-26-point-3-unlocks-the-power-of-agentic-coding). Xcode 27.3 Beta 2 release notes: Swift 6.4, SDK 27.3, macOS Tahoe 26.6+ (https://developer.apple.com/documentation/xcode-release-notes/xcode-27_3-release-notes). Xcode 27 stable release date and current stable: [UNVERIFIED] (Apple newsroom page was rate limited).
- **Platforms:** macOS only; iOS/iPadOS/tvOS/watchOS/visionOS/macOS SDKs.
- **Pricing:** Xcode free; model access via provider account (OpenAI, Anthropic, Google Antigravity listed in Settings > Intelligence, GitHub Copilot from 27.3 beta). Provider prices: see each.
- **KMP-relevant:** conversation sidebar with groups/archive, transcript + artifacts pane with diff, previews, build/run, Device Hub; "Allow External Agents to Use Xcode Tools" MCP toggle (https://developer.apple.com/documentation/xcode/giving-external-agents-access-to-xcode); "Add an ACP Agent" dialog (shots xcode-intelligence-4/5/6). Kotlin/KMP: none; Xcode edits Swift/ObjC; shared Kotlin module is invisible to it [INFERENCE].
- **Agent model:** native agents with Xcode tools; chat deprecated in favor of agents ("In Xcode 27, agents are becoming the primary way", settings screenshot).
- **Privacy/BYOK/local:** settings warn third-party models see project files; "Add a Provider/Agent" (ACP) supports custom.
- **Strengths:** (1) native iOS build/preview/run tools exposed to agents; (2) MCP/ACP openness; (3) conversation organization (groups, archive, history, theme).
- **Complaints:** only findable item: Device Hub limits in release notes (CarPlay needs USB; Sidecar two touches). Reddit/HN/X complaint searches returned nothing usable: [UNVERIFIED].
- **TABLE STAKES:** grouped/archived conversations, transcript + artifacts split, ACP/MCP, preview in loop, rename/history.
- **WEAKNESS = OPENING:** Swift-only world, no Android emulator, no Kotlin/KMP, macOS-only IDE; an external KMP agent can use Xcode tools via MCP, which means our agent should call them rather than compete.
