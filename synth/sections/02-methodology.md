## 2. Methodology and commits

### 2.1 Orchestration

One orchestrator, 7 parallel track workers, 1 synthesis (W8). Runner: `run.sh` (waves `--onda1/2/3`, `--sintese`; retryable with `MAX_ATTEMPTS`, `RETRY_BASE`; `FORCE=1` reruns a wave). Each worker wrote only in `track-<name>/` (`REPORT.md`, `sources.md`, `findings.json`, `progress.md`) and owned exactly one blackboard file `shared/from-track-<name>.md`. The orchestrator added `shared/from-orchestrator.md` (depth bar: `path:line` or URL + access date per claim, verbatim excerpt or measured number per major section, [INFERENCE] with a validation command, gap-carry rule for synthesis).

| Worker | Track | Model (provider) | Reasoning | Round limit | Wall-clock budget |
|---|---|---|---|---|---|
| W1 | chat-a (Paperclip, OpenBot) | claude-sonnet-5-5 | high | 500 turns | 14,400 s |
| W2 | chat-b (Claude Desktop, Codex, Coucou) | claude-sonnet-5-5 | high | 500 | 14,400 s |
| W3 | business | claude-haiku-5-5 | medium | 500 | 14,400 s |
| W4 | ide | claude-sonnet-5-5 | high | 500 | 14,400 s |
| W5 | devices | deepseek-v4-pro (opencode-go) | medium | 500 | 14,400 s |
| W6 | cost | deepseek-v4-pro (opencode-go) | medium | 500 | 14,400 s |
| W7 | design | claude-sonnet-5-5 | high | 500 | 14,400 s |
| W8 | synthesis | claude-opus-5-5 | xhigh | 500 | 21,600 s |

Source: `run.sh:20-23` (`MAX_TURNS_W="500"`, `BUDGET_W="14400"`, `MAX_TURNS_S="500"`, `BUDGET_S="21600"`) and `run.sh:75` (`--max-turns "$mt" --run-budget "$budget"`); models from `README.md`.

Cost and token logging. Measured from the Hermes session store (`~/.hermes/state.db`, tables `sessions` and `session_model_usage`), keyed by the `session_id` each worker printed at exit in `logs/.att-<track>.log`; child sessions (subagents, via `parent_session_id`) are summed into their track. Query run 2026-12-02 during the W8 resume.

| Track | Model(s) | Sessions | API calls | Tool calls | Uncached in | Cache read | Cache write | Output | Est. USD |
|---|---|---|---|---|---|---|---|---|---|
| track-business | claude-haiku-5-5 | 1 | 10 | 10 | 22 | 620,750 | 85,215 | 14,743 | 0.02 |
| track-chat-a | claude-sonnet-5-5 | 1 | 16 | 20 | 34 | 1,229,692 | 72,734 | 18,607 | 0.49 |
| track-chat-b | claude-sonnet-5-5 | 1 | 13 | 16 | 28 | 815,475 | 49,050 | 11,546 | 0.32 |
| track-cost | deepseek-v4-pro | 1 | 5 | 16 | 59,287 | 184,576 | 0 | 4,431 | 0.00 + n/a |
| track-design | claude-sonnet-5-5 | 2 | 91 | 94 | 356 | 9,997,849 | 382,536 | 180,789 | 3.76 |
| track-devices | deepseek-v4-pro | 1 | 28 | 42 | 132,108 | 2,113,024 | 0 | 31,110 | 0.00 + n/a |
| track-ide | claude-sonnet-5-5 | 3 | 109 | 105 | 1,562 | 11,150,608 | 468,123 | 80,375 | 3.09 |
| synthesis (W8) | claude-opus-5-5, claude-sonnet-5-5 | 3 | 187 | 108 | 663 | 22,870,369 | 1,410,288 | 385,491 | 14.79 |
| other: earlier attempts and setup | claude-haiku-5-5, claude-sonnet-5-5, deepseek-v4-pro | 16 | 206 | 290 | 295,045 | 17,314,459 | 1,026,920 | 186,992 | 4.24 + n/a |
| total | | | 665 | 701 | 489,105 | 66,296,802 | 3,494,866 | 914,084 | 26.72 + n/a |

Notes:
- Est. USD is the runtime's `estimated_cost_usd` (`cost_status=estimated`, list-price based). Anthropic usage on this machine is billed through a Max subscription, so this is an API-equivalent figure, not an invoice.
- deepseek-v4-pro runs through the opencode-go subscription (`cost_status=unknown`); tokens are exact, USD is n/a.
- "other" = sessions with `cwd` under `agent-studio` not tied to a final worker attempt: earlier attempts killed by quota, setup and orchestration sessions. Not attributable per track without transcripts. The W8 resume session itself is excluded.
- Per-track tool-call counts self-reported in each `track-*/progress.md` differ slightly from these counts; this table [SUPERSEDES] them.
- Reproduce: `sqlite3 ~/.hermes/state.db "select model,api_call_count,input_tokens,cache_read_tokens,cache_write_tokens,output_tokens,estimated_cost_usd from sessions where id='<session_id>' or parent_session_id='<session_id>'"`.

### 2.2 Synthesis method

1. Read every `shared/from-*.md`, `synth/progress.md` (resume state) and the 7 `REPORT.md` files (208,129 bytes total, `wc -c`).
2. Built the binding conflict register `synth/decisions.md` (C1-C9 and product decisions B1-B12). Rule: cited source code wins over docs, docs over secondary pages; the loser is quoted and marked [SUPERSEDED]; unresolvable items become validation items, never prose.
3. Delegated sections 03-08 plus packages AgentKit, GenUIKit, DeviceKit to two Sonnet sub-workers with the same evidence bar; wrote 01, 02, 09-13, L10nKit and the repo backbone directly.
4. Re-ran every executable artifact: `scripts/test-all.sh` (Docker `swift:latest`, Swift 6.4.3, image `sha256:10df901a...`), mockup build, i18n parity, contrast, and a headless Chrome check of the mockup (1440x900, 0 console errors, locale switching verified).

### 2.3 Pinned sources

| Product | Repo / artifact | Pin | Date | License | Main language | Maintenance |
|---|---|---|---|---|---|---|
| OpenBot | github.com/nightly-labs/openbot | `d423a107` (v0.81.3) chat-a; `0d2cf1e` (v0.81.1) cost, design tokens | 2026-12-02 / 2026-11-28 | PolyForm Noncommercial 1.0.0: ideas only | TypeScript (Electron, SolidJS, Bun, Effect) | releases almost daily |
| Paperclip | github.com/paperclipai/paperclip | `debfa75a` chat-a; `0abb7834` cost, design | 2026-12-02 / 2026-12-01 | MIT: reusable with attribution | TypeScript (pnpm, React, Drizzle, Postgres) | active |
| Codex | github.com/openai/codex `codex-rs/` | `76d282a`; local `codex-cli 0.128.0` | 2026-12-02 | Apache-2.0 | Rust | daily commits |
| Coucou | github.com/Louis-CFM/coucou | `f374e781` (fork = upstream 0.9.1 + patches) | 2026-12-02 | code MIT; name, mascot, sounds reserved (`LICENSE-ASSETS.md`) | Swift 6 + TypeScript | active |
| Claude Desktop | closed source; Linux repackage `claude-desktop-appimage 3.2.1+claude1.24012.9` | `@ant/desktop` 1.24012.9 (static read of `app.asar`) | 2026-12-02 | proprietary | Electron + Vite (JS) | n/a |
| Claude Code CLI | installed binary | 2.1.333 | 2026-12-02 | proprietary | n/a | n/a |
| VS Code | github.com/microsoft/vscode | `045ab5fb` | 2026-12-02 | MIT | TypeScript | very active |
| kotlin-lsp | github.com/Kotlin/kotlin-lsp | `012a02c9` | 2026-12-01 | repo Apache-2.0, server partly closed, EULA gate | Kotlin | Alpha |
| MCP Apps (ext-apps) | github.com/modelcontextprotocol/ext-apps (`specification/draft/apps.mdx`, SEP-1865) | `87bcdc8` | 2026-12-02 | not recorded [validate at pin] | TypeScript | active |
| scrcpy | github.com/Genymobile/scrcpy | `c939183a`; local `scrcpy 5.0.1` | 2026-12-02 | Apache-2.0 [not recorded by track-devices; validate: `head -3 scrcpy/LICENSE`] | C + Java | active |
| SimStream | track-devices source S-40 (ScreenCaptureKit reference) | `e42485c` | 2026-12-02 | not recorded [validate at pin] | Swift | see track-devices section 4.3 |
| Android tools (measured locally) | adb 1.0.41 (37.0.0-14910828), emulator 36.5.11.0, OpenJDK 17.0.21.1 | n/a | 2026-12-02 | n/a | n/a | n/a |
| iOS tools | `xcrun simctl`, idb | not run (no Mac on the research host) | n/a | Apple; idb license not recorded | n/a | carried as validation |

Version skew flagged by track-cost: OpenBot v0.81.1 vs v0.81.3. Cost-relevant files (`usage-collection.ts`) must be re-read at `d423a107` before copying any idea [validation: `git -C openbot diff 0d2cf1e d423a107 -- '*usage*'`].

### 2.4 Limits of this study

- No Mac: every iOS runtime claim (simctl, idb, ScreenCaptureKit, Xcode, SwiftUI app build) is from docs, static reads or other tracks and is tagged [UNVERIFIED] where it matters.
- Claude Desktop is closed source: claims come from a static read of the minified `app.asar` plus public docs; runtime not exercised.
- kotlin-lsp was not started (EULA acceptance is the user's decision); VSIX packaging was probed.
- Prices are list prices verified live on 2026-12-02 (track-business section 9a); provider pages change, the price table is versioned.

<!-- section complete -->
