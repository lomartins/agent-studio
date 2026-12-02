### 3.7 Competitors: Continue, Open WebUI, LibreChat

Method: `git clone --depth 1` of each repo into `/home/lomartins/.hermes/cache/scratch/competitors/` on 2026-12-02, then `rg`/`grep` with the file:line citations below. Paths are relative to each clone root at the pinned SHA. No app was run; flows are static reads. No earlier track covered these three, so everything here is first-hand and carries confidence "medium" (single pass, no runtime). Note: the brief's `rg -niE` fails because `-E` is the encoding flag in ripgrep; the regex was run as `rg -ni '<regex>'` instead (`max_?(turns|iterations|steps|tool_?calls)|maxIterations|recursion_?limit`).

#### 3.7.0 Comparison table

| Dimension | Continue | Open WebUI | LibreChat |
|---|---|---|---|
| Repo @ SHA, date | continuedev/continue @ `5522c6f44ca0`, 2026-07-20 | open-webui/open-webui @ `926f826eaef6`, 2026-11-25 | danny-avila/LibreChat @ `bb99552a2527`, 2026-12-01 |
| Version | VS Code ext `1.3.40` (`extensions/vscode/package.json:5`) | `0.13.5` (`package.json:3`) | `v0.8.9` (`package.json:3`) |
| Main language | TypeScript (core, gui React, VS Code + IntelliJ + CLI) | Python (FastAPI, `backend/open_webui`) + Svelte (`src/lib`) | JavaScript/TypeScript (Node API, React client, `packages/*`) |
| License (first lines, verbatim) | `Apache License / Version 2.0, January 2004` (`LICENSE:1-2`) | `Open WebUI License` + BSD-3 text + clause 4 (below) | `MIT License / Copyright (c) 2026 LibreChat` (`LICENSE:1-3`) |
| Maintenance | last commit 2026-07-20 = 135 days before the clone; slowest of the three [INFERENCE: shallow clone, default branch only; validate `git log -1 --format=%cs` on a full clone] | commit 7 days old | commit 1 day old |
| Form factor | IDE extension + CLI (`extensions/{vscode,intellij,cli}`) | self-hosted web app (Docker) | self-hosted web app (Docker, Helm) |
| Persistence | JSON session files under `~/.continue/sessions` (`core/util/paths.ts:79-83`, `core/util/history.ts:32`) + SQLite for indexing/dev data (`core/indexing/refreshIndex.ts:5-6`, `core/data/devdataSqlite.ts:3-4`) | SQLAlchemy; default `sqlite:///{DATA_DIR}/webui.db` (`backend/open_webui/env.py:261`) | MongoDB via mongoose 8 (`packages/data-schemas/package.json:93`, `api/package.json:103`) |
| Agent-loop limit | none found: 0 regex hits in `core`, `gui/src`, `extensions/cli/src`, `packages` | `CHAT_RESPONSE_MAX_TOOL_CALL_ITERATIONS` default `1024` (`env.py:1086-1092`); check `middleware.py:5915` | `recursionLimit` default `50` in code (`packages/api/src/agents/config.ts:9`); admin cap `maxRecursionLimit`; per-agent override |
| Generated-UI sandbox | MCP Apps iframe `sandbox="allow-scripts allow-forms"` + CSP meta (`gui/src/pages/gui/ToolCallDiv/MCPAppRenderer.tsx:128-137,344`) | HTML artifacts iframe, sandbox built from user settings, default `allow-scripts allow-downloads ...` (`src/lib/components/chat/Artifacts.svelte:182-186`) | MCP app frames: `allow-scripts allow-forms` (`client/src/hooks/MCP/useAppBridge.ts:557`) and `allow-scripts allow-same-origin allow-forms` (`client/src/components/MCPUIResource/MCPAppFrame.tsx:85`) |
| Usage/cost tracking | telemetry service in CLI (`extensions/cli/src/telemetry/telemetryService.ts`); no billing ledger found | `models/analytics_sessions.py`, per-message usage in `models/chat_messages.py` [INFERENCE from file names; validate with `rg -n usage open-webui/backend/open_webui/models/chat_messages.py`] | token ledger `packages/data-schemas/src/methods/spendTokens.ts:47` (`spendTokens`, `tokenUsage{promptTokens,completionTokens}`) |
| MCP | yes, `core/context/mcp/MCPConnection.ts`; MCP Apps renderer | yes, `backend/open_webui/utils/mcp/client.py` | yes, `packages/api/src/mcp/` |
| i18n | no `i18next` in `gui/package.json` or `extensions/vscode/package.json` (grep count 0); no locale files found [INFERENCE] | `i18next-parser` (`package.json:24`), 65 locale dirs incl. `pt-BR` and `pt-PT` (`src/lib/i18n/locales/`) | `i18next ^26.3.4` (`client/package.json:85`), 48 locale dirs incl. `pt-BR` |
| Approval | per-tool policy `allowedWithoutPermission` / `allowedWithPermission` (`core/tools/definitions/ls.ts:36`, `codebaseTool.ts:29`, `policies/fileAccess.ts:19-25`) | none for tools in chat (server-side tools run as the user) [UNVERIFIED] | per-agent tool selection; no per-call approval found [UNVERIFIED] |

#### License: Open WebUI (verbatim, 2026-12-02)

`LICENSE:1-3`: `Open WebUI License` / `Copyright (c) 2023- Open WebUI Inc. [Created by Timothy Jaeryang Baek]` / `All rights reserved.` The body is BSD-3-Clause plus a fourth clause (`LICENSE:21-34`): licensees are "strictly prohibited from altering, removing, obscuring, or replacing any 'Open WebUI' branding" unless (i) at most 50 end users in a rolling 30-day period, (ii) prior written permission, or (iii) an enterprise license. `LICENSE_NOTICE:3-7` splits history: MIT before commit `a76068d6`, BSD-3 up to `60d84a3a`, Open WebUI License after. Consequence for us: do not copy code from Open WebUI after `60d84a3a`; ideas only. The license is no longer OSI open source (it adds a branding restriction) [INFERENCE: legal characterization; counsel to confirm].

#### 3.7.1 Continue

- UX: IDE-first assistant (chat, edit, autocomplete, agent mode) inside VS Code/IntelliJ, with a React GUI (`gui/src`) and a headless CLI (`extensions/cli`).
- System design: monorepo `core` (shared engine), `gui`, `extensions/{vscode,intellij,cli}`, `packages/{config-yaml,llm-info,openai-adapters,fetch,terminal-security,continue-sdk}`. Sessions are JSON files plus a `sessions.json` index (`core/util/history.ts:32-37`).
- Agent architecture: tools carry `defaultToolPolicy` (`core/tools/definitions/*.ts`); file access outside the workspace upgrades to `allowedWithPermission` (`core/tools/policies/fileAccess.ts:19-25`). The loop is driven through `streamChat` (`core/llm/streamChat.ts:96-122`) and the GUI thunks; no round counter exists (regex 0 hits) [INFERENCE: a cap may live in a server/hub path not cloned; validate: `rg -n 'toolCalls.length|maxTool' continue/gui/src/redux`].
- GenUI: renders MCP Apps (`ui://`) in an iframe with `allow-scripts allow-forms` only; code comment at `MCPAppRenderer.tsx:129-132`: "Do NOT add 'allow-same-origin' together with 'allow-scripts'". CSP meta is generated from server-declared domains; the default source list includes `'unsafe-inline' 'unsafe-eval' blob: data:` (`MCPAppRenderer.tsx:38-45`), so isolation rests on the sandbox, same as VS Code (track-ide 5.4, `chatMcpAppModel.ts:545-556`).
- Copy/adapt/avoid: copy the tool-policy enum and the "outside workspace = ask" rule (decisions B6); copy the sandbox comment as a test name; avoid relying on it for round limits (none).

#### 3.7.2 Open WebUI

- UX: ChatGPT-style web app with model selector, artifacts panel, admin console, workspace skills/functions.
- System design: FastAPI backend (`backend/open_webui`), Svelte frontend (`src/lib`), SQLAlchemy with SQLite default (`env.py:261`), i18next with 65 locales (`package.json:24`).
- Agent architecture: native tool calling loop in `utils/middleware.py`; the iteration guard at `middleware.py:5862-5863` reads `request.state.max_tool_call_iterations` else `CHAT_RESPONSE_MAX_TOOL_CALL_ITERATIONS`; at `middleware.py:5915` it sets `round_error = 'Tool-call iteration limit reached.'`. Default 1024 (`env.py:1092`), so effectively unlimited. Sub-agents get their own admin knob `SUBAGENTS_MAX_ITERATIONS` (`config.py:2111`, `utils/subagents.py:589-598,788`, `routers/configs.py:76`). A filter example caps conversation turns with `max_turns` valves (`src/lib/components/admin/Functions/FunctionEditor.svelte:140-176`; template code, not core).
- GenUI: HTML artifacts and code previews in iframes whose sandbox string is assembled from user settings (`Artifacts.svelte:182-186`: `allow-scripts` and `allow-downloads` default true via `?? true`; further flags follow the same pattern). `SkillFiles.svelte:696` uses `sandbox=""`. Backend CSP header is configurable (`utils/security_headers.py:131-138`).
- Copy/adapt/avoid: copy the two-level limit (global default + sub-agent override) as our admin ceiling; avoid a 1024 default and user-toggleable sandbox flags; avoid the license.

#### 3.7.3 LibreChat

- UX: multi-provider chat web app with agents, artifacts, MCP, memory, shared links, scheduled runs.
- System design: Node API (`api/`), React client (`client/`), shared packages (`packages/{api,data-schemas,client}`), MongoDB (mongoose), optional Redis, Helm chart `helm/`.
- Agent architecture: graph runtime with a step budget. `resolveRecursionLimit` (`packages/api/src/agents/config.ts:75-91`) resolves, lowest to highest: YAML `recursionLimit` or built-in `DEFAULT_RECURSION_LIMIT = 50` (`config.ts:9`), per-agent `recursion_limit` (`client/src/common/agents-types.ts:73`, schema `packages/data-schemas/src/schema/agent.ts:51`), then capped by YAML `maxRecursionLimit`. [Conflict resolved: the YAML example comment says "defaults to 25" (`librechat.example.yaml:915,919`); the code constant is 50, code wins; the comment is [SUPERSEDED].] The graph reports exhaustion (`api/server/controllers/agents/client.js:697`, "graph exhausted its per-turn step budget"). Also: abort a run when one streamed tool call's arguments exceed 64 KiB (comment text in `librechat.example.yaml` after line 920: "Defaults to 65536 (64 KiB); 0 disables"; the YAML key name was not read, [UNVERIFIED]).
- GenUI: MCP app frames; two sandbox strings exist: `allow-scripts allow-forms` (`useAppBridge.ts:557`) and `allow-scripts allow-same-origin allow-forms` (`MCPAppFrame.tsx:85`). The second combination is the unsafe pair Continue's comment warns about [INFERENCE: depends on whether the frame is cross-origin; validate by loading a frame and reading `window.parent.document` from it].
- Usage: `spendTokens` records prompt/completion tokens per message (`packages/data-schemas/src/methods/spendTokens.ts:25-47`): a per-message token ledger with balance, closest to our `usage_events`.
- Copy/adapt/avoid: copy the three-level limit resolution (default < per-agent < admin ceiling), matching decisions B4 override precedence; copy `spendTokens` shape idea; avoid same-origin frames; avoid a doc default that disagrees with code (add a test that reads the documented default).

#### 3.7.4 What this changes in our decisions

- B4 stays: a counter default 25 is stricter than LibreChat (50) and Open WebUI (1024); Continue has none.
- B14 stays: three of three products render MCP Apps or HTML in `allow-scripts` iframes; only LibreChat has a same-origin variant. Our WKWebView rule (no same-origin, CSP `default-src 'none'`) is stricter than all three.
- B12: pt-BR exists in Open WebUI and LibreChat locale lists; Continue has no i18n library found.
- Not adopted: any code (Open WebUI license; Continue/LibreChat are permissive but are TS/Python, not Swift).

#### Validation items

1. Continue round cap: `rg -n 'toolCalls|maxTool' continue/gui/src/redux continue/extensions/cli/src` on a full clone.
2. Open WebUI usage ledger: `rg -n 'usage' open-webui/backend/open_webui/models/chat_messages.py`.
3. LibreChat tool-arg byte cap key name: `sed -n 920,926p LibreChat/librechat.example.yaml`.
4. Frame origin of LibreChat `MCPAppFrame`: load a frame and run `window.parent.document` from it.
5. Open WebUI license counsel review before any reuse of post-`60d84a3a` code.

### Sources used in this section

- `/home/lomartins/.hermes/cache/scratch/competitors/{continue,open-webui,LibreChat}` shallow clones, HEAD SHAs and dates above, command log in this section (accessed 2026-12-02).
- Local files cited inline by `path:line` relative to each clone root.

<!-- section complete -->
