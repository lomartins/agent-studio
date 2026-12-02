# ADR 0004: GenUI protocol

## Status
Accepted (W8 synthesis, 2026-12-02).

## Context
The assistant must render confirmations, choices, forms, build results and device actions inside the chat. References: OpenBot typed blocks (`packages/contracts/src/ui-blocks.ts:153-158`) and sandboxed HTML visuals (`chat-visual.ts:40,577`, `ChatVisual.tsx:185-204`), Paperclip `HtmlArtifactPreview.tsx:5-12`, MCP Apps SEP-1865 (`ui://` resources), VS Code host context (`mcpToolCallUI.ts:313-345`). OpenBot is PolyForm Noncommercial: we reuse design facts and constants, not source.

## Decision
1. Default: a versioned JSON envelope `{version, id, threadId, turnId, component, props, state, a11yLabel}` naming one component of a closed 11-entry catalog, rendered by native SwiftUI views. No layout containers, no HTML, no Markdown links.
2. Validation before render, in Swift without a JSON Schema library: 64 KiB payload cap checked before parsing, depth <= 6, per-prop string/array caps, https-only links, deep-link scheme denylist (`javascript data file vbscript blob about`), forbidden keys (`on*`, href, src, style, html, srcdoc).
3. Escape hatch: MCP Apps `ui://` HTML in WKWebView: non-persistent data store, one script message handler `genui`, CSP meta `default-src 'none'` (+ OpenBot static policy), `allow-scripts` equivalent only, no navigation, HTML <= 512 000 chars, height 80..2000.
4. Event bridge: host checks source identity, message id, rate limit (20 per 10 s), size (16 KiB); `open-link` and `open-file` need a host-observed user gesture.
5. Events answer the pending tool call (tool result) or become a new user turn (`message`).
6. Host context `{theme, locale, displayMode, platform, styles.variables, tokens}`; `--color-*` names follow VS Code, values from our tokens.
7. Partial frames merge by id; complete frames are frozen.

## Considered alternatives
- HTML only (Claude/MCP Apps style): rejected for default; costs a WebView per message and widens attack surface.
- Server-driven layout tree with containers (mockup `CATALOG`): rejected; model-composed layouts are hard to validate and to make accessible.
- JSON Schema library at runtime: rejected to keep Foundation-only; schema files remain for docs and model tool definitions. Risk: drift between table and schema files.

## Consequences
- Adding a component = Catalog entry + schema file + view + fixture + test (M6).
- MCP Apps servers needing external domains do not work in MVP (no `ui.csp` domains).
- WKWebView isolation claims are [UNVERIFIED] until the macOS test in M6 step 9 runs.

## Links to code and sources
- `packages/genui/Sources/GenUIKit/*`, `packages/genui/schema/*`, spec `M6-genui.md`, FINAL-REPORT section 7
- track-chat-a section 4 and 7.3; track-chat-b section 5; track-ide section 5; track-design section 8
