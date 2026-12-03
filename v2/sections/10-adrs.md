## 10. Decision register (ADR verdicts)

v1 ADRs live in `kmp-ai-studio/docs/adr/`. Verdicts come from the four audits (`audit/*.md`), the live checks (`verify/`)
and the measurements (section 9). KEEP = stands; REVISE = direction stands, details change; REVERSE = replaced.

| ADR | v1 decision | v2 verdict | What changes | Evidence |
|---|---|---|---|---|
| 0001 | Native SwiftUI app (not Tauri, not Electron) | KEEP, conditional | Spike: streaming markdown with code blocks at agent output rates before M1 | `audit/chat.md`, `audit/design-genui-synthesis.md` |
| 0002 | Chat store and persistence | REVISE | Store per-conversation state (run results, review state, checkpoints), several chats, files panel separate from chat list | `audit/design-genui-synthesis.md` |
| 0003 | Agent loop, 25 read / 80 write rounds | REVISE | Dollar budget per run on by default is the primary guard; rounds secondary; hosted agents use their own flags (`--max-turns`, `--max-budget-usd`) | `audit/business-cost.md`; VS Code `chat.agent.maxRequests` default 25 |
| 0004 | GenUI protocol, closed catalog + HTML escape hatch | REVISE | First-party cards from typed tool results (RunResult, TestResult, ChangeSet, CostEnvelope, ApprovalRequest); MCP Apps pinned to spec 2026-01-26, `ui://` off by default; no GenUI menu | `audit/design-genui-synthesis.md` section 5 |
| 0005 | Android: `adb screencap` first, gRPC later | REVISE | gRPC stream and input from day one (45 fps measured); scrcpy for physical devices; `screencap` for evidence; `screenrecord` last (180 s cap); fix boot flags and AVD-name vs serial | section 9; `audit/ide-devices.md` |
| 0006 | iOS: capture the Simulator.app window, find the device by Accessibility | REVISE, re-choose after spike | Xcode 27 replaced Simulator.app with Device Hub; spike order idb `video-stream`, ScreenCaptureKit on Device Hub, polled `simctl io screenshot` | `audit/ide-devices.md`; KMT-2719 |
| 0007 | $19/$39/$79 per seat over BYOK, managed credit pool | REVERSE | Free tier with BYOK and ACP; Pro about $8-10; Team about $15-20 per seat; no provider pool; no Enterprise tier until a cost model exists | section 8; `verify/terms.md`, `verify/pricing-landscape.md` |
| 0008 | Telemetry and privacy | KEEP, re-check | Privacy-first default stays; check against the cost ledger (opt-in medians) and BYOK paths; body not fully re-audited | `audit/design-genui-synthesis.md` |
| 0009 | Cost and performance optimisation | REVISE | Unknown price fails closed; cache hit telemetry; compaction threshold; pre-run envelope | `audit/business-cost.md` |
| 0010 | Design system, layout, stone mascot | REVERSE in parts | Semantic tokens (about 40 roles), 10 themes as JSON, contrast gate per theme; mascot is Berilo/Beryl; no permanent code panel | `audit/design-genui-synthesis.md` section 6 |
| 0011 | UI i18n | KEEP | Strongest delivered area (17 tests); add `es`, mascot and theme names, persisted language | `audit/design-genui-synthesis.md` |
| 0012 | KMP IDE scope, no embedded editor | KEEP, amended | Read-only viewer: tree-sitter-kotlin highlighting, KDoc hover from the grounding index; "Open in Android Studio" and "Open in Xcode" | `audit/ide-devices.md` |
| 0013 (new) | Agent hosting | NEW | Built-in BYOK harness plus ACP host; the app never stores or routes subscription credentials; written confirmation from Anthropic before advertising hosted Claude Code | section 7.1; `verify/terms.md` |
| 0014 (new) | Run plan | NEW | One observable build, install, launch, capture, report unit per platform; compact structured result to the agent; named failures | section 7.2 |
| 0015 (new) | Grounding index | NEW | Versions, library sources and KDoc for resolved versions, expect/actual map, Swift-visible API; exposed as agent tools | section 7.4 |
| 0016 (new) | Review by source set | NEW | ChangeSet grouped by source set, expect/actual adjacent, Swift API delta, per-file Keep/Revert, checkpoint per turn | section 7.5 |
| 0017 (new) | Approvals fail closed | NEW | No handler, crash or timeout means deny; scoped, listed, revocable allowlist; timeout tied to the host's hook timeout | section 7.6; section 13 E6 |

Product decisions B1-B9 from `synth/decisions.md` stand except B5 (event stream: add events for pinned context, rules,
run results and the read-only viewer; BYOK HTTP is the primary adapter) and B6 (approvals, replaced by ADR 0017).
