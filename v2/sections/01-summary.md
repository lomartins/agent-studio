# agent-studio v2: final report

Date: 2026-12-02. Supersedes `synth/FINAL-REPORT.md` (v1) where they conflict; v1 stays in the repo as the record.
Workspace evidence lives under `v2/` (audits, live checks, 51 screenshots, runtime measurements). Paths below are
relative to `v2/` unless they start with a v1 folder name.

Reading guide: section 1 is the decision summary. Sections 3 to 5 are the market evidence (tables, screenshots, pains).
Section 6 is the product thesis, 7 the architecture changes, 8 the business model, 9 the measurements, 10 the ADR
verdicts, 11 the plan, 12 the risks, 13 the v1 errata.

## 1. Executive summary

**User and job.** A Kotlin Multiplatform developer, usually Android-first and on a Mac, changes shared Kotlin and has to
see the result on Android and on iOS. In December 2026 that takes Android Studio with its agent, Xcode 27 with its
agents, and often a terminal agent (Claude Code or Codex). Each verifies one platform or none.

**No longer a differentiator (table stakes, December 2026).** Agent chat with a tool timeline; inline change card with
+/- counts and Undo, Keep or Revert; approvals with auto-approve; plan mode; model picker with BYOK and local models;
parallel sessions with status; hosting third-party agents over ACP (JetBrains, Zed, Xcode 27); rules files; a
build-and-fix loop. Evidence: 51 official screenshots in section 4 (for example `jetbrains-ai-junie-2.png`,
`xcode-intelligence-5.png`, `zed-1.webp`, `gemini-android-studio-1.png`).

**Three evidenced weaknesses of the incumbents.**
1. *Verification is single-platform.* The Android Studio agent verifies on Android only; Xcode 27 agents and the
   Claude Code desktop simulator pane are iOS only (Android is an open request,
   https://github.com/anthropics/claude-code/issues/102400, accessed 2026-12-02); Junie CLI drives AVDs only; the Codex
   app previews a web page (`codex-2.webp`). None of the 51 screenshots shows Android and iOS together. Developer pain
   sample: "agent cannot run or verify on a device" 5 sources, "iOS side blind spot" 7 sources (`market/pains.md`).
2. *Agents write stale Kotlin, Compose and Gradle APIs.* The most frequent pain in the sample (9 sources, 5 of them
   KMP-specific; `market/pains.md` section 1). Incumbents rely on model memory; users patch it with skills and MCP servers.
3. *Money is invisible before the run.* 0 of 51 screenshots show currency per turn or per run. The closest is Kiro, "Est. Credits
   Used: 1.65" (`kiro-1.png`). Plans moved to credit pools: JetBrains credits at $1, Copilot "AI credits" with a
   "flex allotment" that "may change over time" (`verify/pricing-landscape.md`, `verify/claims.md` K02). BYOK tools show money only as it is spent: Cline's task header adds up a task's API cost (https://github.com/cline/cline/issues/8771, accessed 2026-12-02).

**What agent-studio is in v2.** A native macOS studio that turns a chat request into a KMP change that is:
- **Grounded**: the agent works from pinned files and project rules plus a version index of the project (version
  catalog, resolved library versions, their sources and KDoc, the expect/actual map, the Swift-visible API of the shared
  framework). It does not read the whole tree.
- **Verified on both platforms**: one Run plan builds, installs, launches and captures evidence on an Android emulator and
  an iOS simulator, returns a structured result to the agent, and shows it as a card. Measured on JetBrains/kotlinconf-app
  (Linux host, section 9): Android edit-to-running-app about 12 s incremental (10.7 s build, 0.5 s install, about 1 s
  start), 68 s from clean; live emulator frames at about 45 fps over gRPC versus 1.3 fps with the `adb screencap` path
  v1 planned for week 1. iOS numbers need a Mac (`runtime/mac-validate.sh`).
- **Reviewed by source set**: changes grouped as commonMain, androidMain, iosMain and tests, with expect/actual pairs
  side by side, a read-only viewer with Kotlin highlighting and KDoc quick-doc, and a checkpoint per user turn.
- **Costed**: a dollar range before the run, spend per turn after it, and a budget cap as the primary guard.
- **Agent-neutral**: a built-in BYOK and local-model harness, plus an ACP client for agents the developer already has
  (Claude Agent, Codex, Copilot CLI, Gemini CLI, OpenCode; `zed-1.webp`, `jetbrains-ai-junie-3.png`). The app never stores or routes subscription credentials.

**What it is not.** Not an IDE and not an editor ("Open in Android Studio" and "Open in Xcode" hand-offs). macOS only,
because the iOS toolchain is. No token resale. No GenUI or code-playground menus (owner decision, `PRODUCT.md`).

**Business model: reversed.** v1 priced $19/$39/$79 per seat on top of the user's own token bill, with a managed credit
pool as margin. In December 2026 JetBrains AI Pro is $10/month with credits and hosts Claude Agent, Codex and Junie; Copilot
Pro is $10 base; the Android Studio agent is free with BYOK; Coucou Cloud is $9/month on the user's own Anthropic key; and
Anthropic's terms bar paying for, reselling or intermediating Claude usage for end users (`verify/terms.md`). v2 ships a
free beta (BYOK + ACP), then tests an individual Pro at about $8-10/month and a Team tier at about $15-20 per seat for
shared rules, policies, audit and budgets. Those prices are hypotheses until 5 to 10 KMP teams confirm them (section 8).

**Effort.** v1's 40-47 junior-days was the cost of finishing specs on top of package stubs, not a product estimate.
v2: 125-168 person-days to a closed beta without billing for a team that does not use coding agents (billing +15-25 if
the pilot validates it). Built with coding agents, the four-layer model gives 230-375 agent rounds and about 41-51 hours
of the builder's attention, with constants not yet calibrated for this kind of work. Start with two weeks of spikes (iOS
frames, grounding, ACP hosting) and a benchmark of 10 KMP tasks against a terminal agent and the JetBrains or Android
Studio agent, before building the shell (section 11).

**Decisions that changed.** ADR 0007 business model reversed; ADR 0006 iOS frame source re-chosen after Xcode 27 replaced
Simulator.app with Device Hub; ADR 0005 Android uses gRPC from day one; ADR 0003 budget first, rounds second; ADR 0010
rebuilt on semantic tokens for 10 themes; ADR 0004 cards from typed tool results; ADR 0012 gains a read-only viewer.
New: ADR 0013 agent hosting over ACP, ADR 0014 Run plan, ADR 0015 grounding index, ADR 0016 review by source set,
ADR 0017 approvals fail closed (section 10). The 26 errors and gaps found in v1 are listed in section 13.
