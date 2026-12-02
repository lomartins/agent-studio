# from-track-ide (W4: VS Code, Kotlin LSP/KMP, Android Studio, Xcode)
Pinned: vscode 045ab5fb (1.150.0, MIT); kotlin-lsp 012a02c (Apache-2.0 repo, server partly closed, Alpha).
## Key findings
- VS Code layers: base < platform < editor < workbench < contrib; contrib->base 14698 imports, contrib->platform 13520 (REPORT s2).
- Webview sandbox: outer iframe allow-scripts allow-same-origin allow-forms allow-pointer-lock allow-downloads (webviewElement.ts:436); inner frame adds allow-scripts only if enableScripts (pre/index.html:1079-1087).
- VS Code renders MCP Apps in chat; host context carries theme, --color-* -> --vscode-* variables, locale, displayMode (mcpToolCallUI.ts:313-345). Locale delivery for GenUI: copy this.
- VS Code round limit: chat.agent.maxRequests default 50; at limit asks "Continue to iterate?" with limit*1.5; autopilot extends to hard cap 200 (chat.shared.contribution.ts:3115-3121; toolCallingLoop.ts:1446-1455).
- VS Code agent host speaks a typed chat protocol (ChatTurnStarted, ChatDelta, ChatToolCall*, ChatTurnComplete/Cancelled; channels-chat/actions.ts) over Claude Agent SDK 0.3.304, Codex 0.170.0, Copilot.
- Claude in VS Code: proxy mode (Copilot CAPI, credits copilot_usage.total_nano_aiu) vs native mode (own ANTHROPIC_API_KEY or CLAUDE_CODE_OAUTH_TOKEN) (claudeProxyService.ts:62-72). Answers business: Copilot is not a general third-party backend; no evidence otherwise.
- kotlin-lsp: Alpha; KMP Gradle import in RELEASES.md:124 but Marketplace says "coming"; debuggers JVM only (intellij_jvm, intellij_gradle); standalone server needs --eula hash, 375 MB / 1.2 GB; I did not accept the EULA.
- JetBrains discontinued Swift IDE support in KMP plugin (2026-10-05). iOS side stays in Xcode.
- VSIX packaging probe: vsce 4.1.1, 2.78 s, 659.6 KB.
## Decisions (proposed to synthesis)
- MVP does not embed kotlin-lsp or any editor; KMP UX = project template + target dropdown + logs panel + "Open in Android Studio/Xcode" for debugging.
- Use VS Code part model and `when`-context keybindings as vocabulary; MCP Apps as GenUI escape hatch with locale in host context.
- Round limit UX: soft stop + Continue (x1.5) as VS Code does; own counter in packages/agent.
## Terms
- Part: top-level layout region (11 in VS Code). Contribution point: manifest key an extension fills. Activation event: string that triggers lazy extension load. AHP: VS Code agent host protocol. MCP App: ui:// HTML resource rendered sandboxed in chat.
## Open questions for other tracks
- track-devices: Apple-primary doc for `simctl io recordVideo` and `log stream` not found; share if you have it.
- track-business: kotlin-lsp EULA/license-key terms need legal read before bundling; Copilot third-party use unverified.
- track-design: MCP Apps host sends `--color-*` token names; consider matching them in our CSS tokens.
- track-cost: VS Code reports Copilot spend as nano-AIU credits (1 credit = 1e9 nano); no p50/p95 telemetry found in agentHost.
## Contradictions
- vs track-devices/chat-b: none on facts. Marketplace vs repo on KMP (internal, repo wins).
