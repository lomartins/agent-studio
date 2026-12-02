## 7. GenUI spec

Scope: how the assistant renders interactive UI inside a chat turn, and how user actions flow back. Decision: a typed catalog rendered natively is the default; MCP Apps `ui://` HTML in a locked-down WKWebView is the escape hatch (ADR 0004). Implementation: `kmp-ai-studio/packages/genui` (GenUIKit, 22 tests pass in Docker `swift:latest`, see final report). Schemas: `packages/genui/schema/`. Tags: [INFERENCE] reasoning without measurement; [UNVERIFIED] needs the stated command.

### 7.1 What the reference products do

| Product | Mechanism | Evidence |
|---|---|---|
| OpenBot (v0.81.1) | Typed UI blocks `confirm | quick_replies | choice | form` with validators; ids match a pattern and may not start with `_`; limits in `UI_BLOCK_LIMITS`; secret fields flagged; lifecycle `pending|answered|expired|closed`; answered blocks resume the turn | `packages/contracts/src/ui-blocks.ts:153-158`; track-chat-a section 4 |
| OpenBot visual replies | Sandboxed HTML. `CHAT_VISUAL_FRAME_SANDBOX = "allow-scripts allow-forms"` (chat-visual.ts:40), static `CHAT_VISUAL_STATIC_SANDBOX = ""` (:577), `CHAT_VISUAL_HTML_LIMIT = 512000`, height clamp 80..2000. Interactive documents inject **no CSP** (`preamble()` chat-visual.ts:551-559 emits charset, viewport, style, bootstrap); only the static path prepends the policy (:598). Static policy: `default-src 'none'; style-src 'unsafe-inline'; img-src data:; font-src data:; media-src data:; form-action 'none'; base-uri 'none'` (`packages/contracts/src/chat-preview.ts:16`) | track-chat-a section 7.3 (verbatim) |
| OpenBot host bridge | `ChatVisual.tsx:185-186` `if (!page || event.source !== page) return;`, then message parsing; open-link/open-file gated on a user gesture (:185-204). Method names `ui/message`, `ui/update-model-context`, `ui/open-link`, `ui/notifications/size-changed` | track-chat-a section 4 |
| Paperclip | `HtmlArtifactPreview.tsx:5-12`: `srcDoc`, `sandbox="allow-scripts"`, comment: never add `allow-same-origin` because the opaque origin is the cookie/storage boundary | track-chat-a section 7.3 |
| VS Code MCP Apps | host renders `ui://` resources via `chatMcpAppModel.ts`; host context variables `--color-background-primary: var(--vscode-editor-background)` etc. (`mcpToolCallUI.ts:313-345`) | track-ide section 5 |
| MCP Apps spec (SEP-1865, ext-apps `87bcdc8`, `specification/draft/apps.mdx`) | tools declare a `ui://` HTML resource; sandbox proxy (L489); restrictive default CSP when `ui.csp` omitted (L284); declared domains only (L243-310); JSON-RPC over postMessage | track-chat-b section 5 |
| Coucou | `quick replies` style approvals as native views (`ApprovalQueue`, `AskQuestion.swift`), not HTML | track-chat-b section 5 |
| Claude Desktop, Codex | No GenUI mechanism found in the tracks. Codex has approval requests only (`approval_policy`, `on-request` default); Claude Desktop renders MCP content; internals not public (track-chat-b) | [UNVERIFIED] beyond track notes |

License: OpenBot is PolyForm Noncommercial 1.0.0 (track-chat-a, LICENSE); we copy ideas and constants as facts, not source. Paperclip and Coucou are MIT per the tracks [UNVERIFIED by track-business].

### 7.2 Message envelope (v1)

Schema: `schema/genui-message.schema.json` (2020-12). Swift: `GenUIMessage`.

| Field | Type | Rule |
|---|---|---|
| `version` | const 1 | other values rejected |
| `id` | string | `^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$`; must not start with `_` (OpenBot rule) |
| `threadId`, `turnId` | string, optional | correlate with ADR 0002 rows |
| `component` | enum | name from the catalog (7.3); unknown names rejected |
| `props` | object | validated by the component schema; unknown props rejected |
| `state` | `partial` or `complete` | partial frames merge by `id`; complete is frozen |
| `a11yLabel` | string 1..200 | required; becomes the VoiceOver label |

```json
{
  "version": 1,
  "id": "msg-build-result",
  "threadId": "thr-1",
  "turnId": "turn-1",
  "component": "build_result",
  "props": {
    "target": ":composeApp",
    "variant": "debug",
    "status": "failed",
    "durationMs": 18400,
    "errors": [{"file": "shared/src/commonMain/kotlin/App.kt", "line": 12, "message": "Unresolved reference: foo"}]
  },
  "state": "complete",
  "a11yLabel": "GenUI build result"
}
```

### 7.3 MVP catalog (11 components)

Every string is plain text rendered through SwiftUI `Text`; there is no HTML or Markdown-link path. Caps are enforced by `Validator` from the table in `Catalog.swift`, which is the runtime source; `schema/components/*.schema.json` mirror it (`testSchemaFilesMatchCatalog` checks the name set only, so keep values in sync by hand until M6 step 10 generates one from the other).

| Component | Props (required in bold) | Limits | Origin |
|---|---|---|---|
| `confirm` | **title**, body, confirmLabel, cancelLabel, destructive | title 120, body 1000 chars | OpenBot ui-blocks; mockup sample |
| `quick_replies` | **options[{id,label}]** | 6 options, id 40, label 60 | OpenBot |
| `choice` | **label**, **options[{value,label}]**, selected | 12 options | OpenBot; mockup sample |
| `form` | title, submitLabel, **fields[]**: name, label, kind text/textarea/select/segmented/date/number/switch, options, value, min, max, secret, required | 12 fields, 12 options per select | OpenBot + mockup `estimate` preset |
| `metric_row` | **metrics[{label,value,delta,tone}]** | 6 metrics | mockup `metric` |
| `table` | **columns**, **rows** | 12 columns, 200 rows, cell 200 chars | mockup `table` |
| `progress` | label, **value** 0..100 | | mockup `progress` |
| `build_result` | **target**, variant debug/release, **status** running/success/failed, durationMs, warningCount, errors[{file,line,message}], reportUrl | 20 errors; reportUrl https only | KMP |
| `device_action` | **platform** android/ios, **deviceId**, **action** boot/shutdown/install/launch/open_url/screenshot, **label**, url, bundleOrPackage | url: deep-link policy | KMP |
| `logs_excerpt` | **source** logcat/simctl-log/gradle/app, **lines[{level,text,ts}]**, truncated | 200 lines, 2000 chars per line | KMP |
| `diff_summary` | **files[{path,status,added,deleted}]**, totalAdded, totalDeleted | 100 files; no hunks | KMP |

The mockup's three sample components (`target`, `estimate`, `results`, `invalid` presets, `track-design/mockup-src/app.js` `presetSpec` line 731) use a different, mockup-local component vocabulary (stack, text, button, choice, confirm, form, metric, table, progress). The catalog above replaces that vocabulary: layout containers (`stack`) are deliberately excluded because the model must not compose arbitrary layouts; each component is one fixed card. [SUPERSEDED] mockup `CATALOG` allow-list of nine primitives.

### 7.4 Validator

`Validator.validate(data:)` runs in this order and returns the first failure:

1. Payload size <= 64 KiB, checked before parsing (`payloadTooLarge`).
2. JSON decode into the envelope (`notJSON`).
3. `version == 1`, `id` pattern, non-empty `a11yLabel` <= 200.
4. `component` in catalog (`unknownComponent`).
5. Nesting depth <= 6 (`tooDeep`).
6. Per-prop: key not forbidden (`on*`, `href`, `src`, `style`, `html`, `srcdoc`; mirrors mockup `GU_FORBIDDEN = /^(on.*|href|src|style|html)$/i`), key known, type, enum, integer/number range, string and array caps, required props when `state == complete`.
7. URL policy: `httpsLink` allows `https` only; `deepLink` allows any syntactically valid scheme except `javascript`, `data`, `file`, `vbscript`, `blob`, `about`; control characters rejected; scheme compared case-insensitively.
8. Strings containing `<script`, `<iframe`, `<img`, `<svg`, `<a `, or `javascript:` are rejected (`rawHTML`) as an early signal; rendering is plain text regardless.

Partial frames skip only the required-prop check; every present prop is still type- and cap-checked (`testPartialStillTypeChecked`).

The validator does not use a JSON Schema library. Consequence: the `.schema.json` files document and constrain the model-side tool definition, but the app trusts the Swift table. Risk: drift between the two; mitigated only partially by the name-set test.

### 7.5 Renderer

Native path (default): `GenUIView` (SwiftUI, behind `#if canImport(SwiftUI)`) switches on `component` to one view per catalog entry. Today it is a stub; filling it is M6 step 7. Theme: `HostContext` supplies theme and tokens; colors come from the `--c-*` token set (ADR 0010).

Escape hatch (MCP Apps `ui://` HTML), WKWebView, behind `#if canImport(WebKit)` (`WebViewFactory.makeConfiguration`):

| Control | Setting | Basis |
|---|---|---|
| Data store | `WKWebsiteDataStore.nonPersistent()` | no cookies/storage survive; matches Paperclip's rule that no origin may reach cookie/storage |
| Script | JS on, one `WKScriptMessageHandler` named `genui` | |
| CSP | `<meta http-equiv="Content-Security-Policy">` first in `<head>`: `default-src 'none'; style-src 'unsafe-inline'; img-src data:; font-src data:; media-src data:; form-action 'none'; base-uri 'none'` (the OpenBot static policy). `SandboxPolicy.prepare(html:)` prepends it | `chat-preview.ts:16`. Divergence: OpenBot's interactive visuals have no CSP (chat-visual.ts:561); ours always has one |
| Sandbox attribute equivalent | `allow-scripts` only. No forms (`form-action 'none'`), no same-origin, no popups | Paperclip `HtmlArtifactPreview.tsx:5-12`; OpenBot adds `allow-forms`, we do not |
| Navigation | `WKNavigationDelegate` cancels everything except the initial load; links go through the bridge `open-link` | design |
| Network | none: CSP `default-src 'none'` covers `connect-src`; no `ui.csp` domain declarations in MVP, so MCP Apps servers that need external domains do not work | MCP Apps default CSP (apps.mdx L284) |
| Size | HTML <= 512 000 chars (`SandboxPolicy.htmlCharLimit`); height clamp 80..2000 | OpenBot constants |

Not verified: WKWebView on macOS has no iframe-style opaque origin when loading with `loadHTMLString(_, baseURL: nil)`; whether the `about:blank` origin is acceptable and whether the meta CSP is honored identically to a header CSP must be tested on macOS [UNVERIFIED]. Validation: load a fixture page that calls `fetch("https://example.com")`, `new WebSocket(...)`, `location = ...`, and `document.cookie`, and assert all four fail and the message handler still receives `postMessage`. The Linux Docker environment cannot run WebKit; only constants and CSP string handling are tested.

### 7.6 Event bridge

Types (`BridgeEventType`): `action`, `form_submit`, `choice`, `open-link`, `open-file`, `size-changed`, `message`. Event = `{type, messageId, payload}`.

`EventBridge.accept(event, source:, hasUserGesture:)` checks, in order:
1. `source == expectedSource`: the identity of the frame/component handed out at render time (OpenBot `ChatVisual.tsx:185-186` `event.source !== page`). The WKScriptMessage's `frameInfo`/webView identity feeds this.
2. `messageId` in the set of message ids rendered in this turn.
3. Rate limit: 20 events per 10 s window (our numbers [INFERENCE]).
4. Encoded event <= 16 KiB.
5. Per type: `open-link` needs `hasUserGesture` (supplied by the host UI layer, never by the payload) and an `https` URL; `open-file` needs the gesture and a relative path without `..` or NUL; `size-changed` clamps 80..2000; `message` text 1..4000 chars.

Result (`BridgeDisposition`):
- `action`, `choice`, `form_submit`: `toolResult(messageId, json)` is returned to the model as the result of the call that rendered the component (OpenBot semantics: a pending block is answered and the turn resumes). If the component was not produced by a pending tool call, the host converts it to a new user turn with the payload as text.
- `message`: `newUserTurn(text)`.
- `open-link` / `open-file`: executed by the host after the gate; the model never sees them.

Tested: wrong source rejected, open-link without gesture rejected, `javascript:` URL rejected, path traversal rejected, rate limit, unknown message id.

### 7.7 Theme, locale, host context

`HostContext = {theme, locale, displayMode, platform, styles.variables, tokens}`. `styles.variables` carries the MCP Apps `--color-*` names (mapping from our `--c-*` tokens, e.g. `--color-background-primary` = surface); names follow VS Code `mcpToolCallUI.ts:313-330`, values are ours [INFERENCE: mapping choice]. Native components read tokens directly; iframes receive the context in the initialize response and on every theme change. Locale is the resolved app locale (ADR 0011: workspace > user > system > pt-BR); the model is told the locale in the system prompt and component labels are model-generated text, while built-in button defaults (e.g. `confirm` default labels) come from the locale JSON files. Dark mode is the default theme.

### 7.8 Partial streaming

`StreamingAssembler` merges frames with the same `id`: partial frames shallow-merge props (later keys win); the final `complete` frame is validated against the merged props; after `complete` the surface is frozen (`alreadyComplete`); the component name cannot change (`componentChanged`). The UI shows the surface as soon as the first valid partial arrives and sets VoiceOver `accessibilityValue` to "loading" until complete [INFERENCE]. Tested: partial, partial, complete keeps the earlier `target` prop; incomplete complete frame fails with `missingRequired`.

### 7.9 Threat table

| Threat | Control | Test / status |
|---|---|---|
| Model emits script or markup in text | plain `Text`, forbidden keys, raw-HTML detector | `testRawHTMLRejected`, `testForbiddenKeyAndMissingRequired` |
| `javascript:`/`data:` URL in a link prop | URL policy | `testJavascriptURLRejected` |
| Oversized payload (memory/DoS) | 64 KiB cap before parse; 512 000 char HTML cap | `testOversizeRejectedBeforeParsing`, `testSandboxPolicy` |
| Deep nesting | depth <= 6 | `testDepthCap` |
| Spoofed event from another frame | source identity check | `testWrongSourceRejected` |
| Click-jacking link/file open | user-gesture gating | `testOpenLinkWithoutGestureRejected`, `testOpenFileGestureAndTraversal` |
| Event flood | rate limit | `testRateLimitAndUnknownMessageAndResize` |
| Network exfiltration from `ui://` HTML | CSP `default-src 'none'`, no navigation | [UNVERIFIED] needs macOS test in 7.5 |
| Cookie/storage theft | nonPersistent data store, no same-origin | [UNVERIFIED] macOS test |
| Prompt injection through component text ("approve this") | `confirm` for destructive actions shows the host-built action summary, not model text alone; approvals come from `approval/requested`, not GenUI | design [INFERENCE] |
| Secret fields | `form.fields[].secret` renders a secure field; value never echoed into model context unless the schema marks it | design [INFERENCE] |

### 7.10 Comparison

| | OpenBot | Paperclip | VS Code MCP Apps | Claude Desktop | Codex | Ours |
|---|---|---|---|---|---|---|
| Typed native components | yes (4) | no | no | no evidence | approvals only | yes (11) |
| HTML escape hatch | yes, `allow-scripts allow-forms`, no CSP interactive | yes, `allow-scripts` | yes (`ui://`) | MCP content, internals not public | none found | yes, CSP always, scripts only |
| Source check on bridge | yes | n/a | host-managed | unknown | n/a | yes |
| Gesture gate for links | yes | n/a | unknown | unknown | n/a | yes |
| Streaming partial UI | n/a | n/a | n/a | n/a | item deltas | yes |
| Theme variables to iframe | URL fragment `openbot-theme=` | n/a | `--color-*` | unknown | n/a | `--color-*` + tokens |

### Conflicts resolved in this section
- [SUPERSEDED] mockup `CATALOG` of nine layout primitives (`stack`, `text`, `button`, ...) -> the 11-component fixed-card catalog in 7.3.
- [SUPERSEDED] OpenBot interactive visual without CSP as a pattern to copy -> CSP always injected; `allow-forms` dropped.
- Chat-a pin v0.81.3 vs product pin v0.81.1 (`0d2cf1e`): constants quoted from track-chat-a; not diffed [UNVERIFIED] (`git diff v0.81.1 v0.81.3 -- packages/contracts/src/chat-visual.ts packages/contracts/src/ui-blocks.ts`).

### Open validation items
- WKWebView sandbox behavior (7.5): macOS test required.
- MCP Apps method names are taken from OpenBot's bridge and the spec text in track-chat-b; not validated against `apps.mdx` by this section [UNVERIFIED].
- Rate-limit and size caps are our numbers, not sourced.
- SwiftUI renderer is a stub; no UI test exists.

### Sources used in this section
- track-chat-a REPORT sections 4, 7.3; track-chat-b REPORT section 5; track-ide REPORT section 5; track-design REPORT section 8 and `mockup-src/app.js` (`presetSpec` 731, `GU_FORBIDDEN`, `buildHost` 721)
- Repo: `packages/genui/**` (Docker `swift:latest` 6.4.3)
- https://github.com/modelcontextprotocol/ext-apps (`87bcdc8`, `specification/draft/apps.mdx`) via track-chat-b, accessed 2026-12-02

<!-- section complete -->
