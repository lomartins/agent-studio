# M6: GenUI catalog, validator, renderer and bridge

**Depends on:** ADR 0004; design tokens (ADR 0010) for colors

**Files touched:**
- `packages/genui/Sources/GenUIKit/*`
- `packages/genui/schema/**`
- `packages/genui/Tests/GenUIKitTests/**`
- `app: GenUI views`

**Estimated effort:** 5 days

## Goal
The assistant can render the 11 catalog components natively; events return to the model; MCP Apps HTML renders in a locked WKWebView.

## Prerequisites
macOS 14 with Xcode for steps 7-9; Docker for the rest.

## Steps
1. Run `docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp -v "$PWD":/w -w /w/packages/genui swift:latest swift test 2>&1 | tail -40`. Expect `Executed 22 tests, with 0 failures`.
2. Read `Catalog.swift`; each component is a table of props with limits. The validator uses only this table.
3. To add a component: add the entry in `Catalog.swift`, add `schema/components/<name>.schema.json`, add `Fixtures/valid-<name>.json`; run step 1 (`testValidFixturePerComponent` and `testSchemaFilesMatchCatalog` fail until all three exist).
4. Wire the model tool: define a tool `render_ui` whose input schema is `schema/genui-message.schema.json`; on tool call run `Validator.validate(data:)`; on failure return the `ValidationError` text as the tool result so the model can retry.
5. Streaming: feed partial frames to `StreamingAssembler.ingest`; render the merged message.
6. Event bridge: create one `EventBridge(expectedSource:knownMessageIds:)` per rendered turn; call `accept(_:source:hasUserGesture:)`; map `BridgeDisposition` per FINAL-REPORT 7.6.
7. Implement SwiftUI views in `Renderer.swift` (inside `#if canImport(SwiftUI)`): one view per component, text via `Text`, `.accessibilityLabel(message.a11yLabel)`, colors from tokens in `HostContext.tokens`.
8. Implement the WKWebView host with `WebViewFactory.makeConfiguration(handler:)`; load `SandboxPolicy.prepare(html:)` with `baseURL: nil`; in `decidePolicyFor navigationAction` cancel every navigation except the first load.
9. On macOS run the isolation test: load a page calling `fetch("https://example.com")`, `new WebSocket("wss://example.com")`, `location="https://example.com"`, reading `document.cookie`; assert fetch, WebSocket and navigation fail and `webkit.messageHandlers.genui.postMessage({})` is received. Record the result in the PR. [UNVERIFIED until run]
10. Re-run step 1; delete `packages/genui/.build`.

## Expected result
Valid messages render; invalid ones are returned to the model with an error; link opening requires a click.

## Troubleshooting
- Fixtures not found: `resources: [.copy("Fixtures")]` and subdirectory `Fixtures` in `Bundle.module.url`.
- `testSchemaFilesMatchCatalog` fails: a schema file name differs from the catalog name.
- WebKit symbols missing on Linux: they sit under `#if canImport(WebKit)`; do not remove the guard.

## Definition of Done
- 22+ tests pass
- 11 components render in a macOS build
- Isolation test result recorded
- VoiceOver reads a11yLabel for each component
