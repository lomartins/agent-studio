## 11. Plan and effort

### 11.1 Order of work: prove the thesis before building the shell

1. **Spikes, 2 weeks (S0).** (a) iOS frames on Xcode 27: run `runtime/mac-validate.sh`, then try the three paths of
   section 7.3; exit criterion: live frames at 10 fps or more with working input, or an accepted degraded mode.
   (b) Grounding: build the version index for kotlinconf-app and run 10 KMP tasks with and without it; exit criterion:
   a clear rise in compile-pass rate on both targets. (c) ACP host: run two installed agents (Claude Agent adapter and
   Codex or Copilot CLI) through one host with approvals.
2. **Benchmark, 1 week.** 10 scripted KMP tasks on a real app (add a shared field shown on both platforms, migrate a
   deprecated Compose API, bump a library with API changes, fix an expect/actual mismatch, rename a Swift-visible API,
   and five more). Arms: a terminal agent alone, the Android Studio or JetBrains agent, the agent-studio loop with the
   same model, the loop without grounding. Metrics: build passes on both targets, device-verified correctness (rated
   from screenshots), time to a verified change, dollars, human interventions.
3. **Gate.** Continue only if the loop beats the best incumbent arm on device-verified correctness or time by a clear
   margin (proposal: +20% pass rate or -30% time). Otherwise narrow to the MCP server option (section 8.3) or stop.
4. **Build M0-M10**, then the 14-day pilot of section 8.4.

### 11.2 Effort, human-only (person-days)

v1 said 40-47 junior-days (`kmp-ai-studio/docs/milestones.md:18`): the cost of finishing specs on top of package stubs.

| Block | Scope | Person-days |
|---|---|---|
| S0 | iOS frames 3, grounding 3, ACP host 2 | 8 |
| M0 | repo, CI, signing, notarization | 3 |
| M1 | shell: chats, files panel, settings, persistence, streaming markdown, rules | 22-28 |
| M2 | built-in harness, tools, approvals, checkpoints | 10-14 |
| M2b | ACP host | 6-9 |
| M3 | grounding index | 10-14 |
| M4 | Android Run plan, live frames, input | 10-14 |
| M5 | iOS Run plan, frames, input | 15-22 |
| M6 | review by source set, read-only viewer | 8-12 |
| M7 | cost ledger, budgets, cards | 6-8 |
| M8 | themes and mascot | 8-12 |
| M9 | i18n pt-BR, en, es | 4-5 |
| M10 | auto-update, crash reports, accessibility, QA | 10-14 |
| M11 | benchmark and pilot operations | 5 |
| Total | | 125-168 |

Billing adds 15-25 if the pilot validates a paid tier. With two developers: about 3.5-4.5 months to a closed beta
[INFERENCE: includes coordination; the iOS spike can move M5 by weeks].

### 11.3 Effort, agent-built (four layers)

The project would likely be built with coding agents. Their work and the builder's time are different quantities, so they
are kept apart (computed in `estimate.json`; 32 modules of at most 10 base rounds; risk and familiarity
multipliers; 20% integration).

| Layer | Low | Expected (PERT) | Committed (P80) | High |
|---|---|---|---|---|
| L1 agent rounds | 230 | 296 | 317 | 375 |
| L2 unattended agent time (2.5 min/round) | 9.6 h | 12.3 h | 13.2 h | 15.6 h |
| L3 builder attention (steer, review, rework, gates, device checks, 10 pilot calls) | 41 h | 46 h | 47 h | 51 h |
| L4 calendar at 2 usable hours per weekday evening | 31 business days | 33 | 34 | 38 |

Largest areas by attention: devices (7.8-10.6 h), foundation (6.0-7.4 h), agent (5.2-6.6 h). Waits: Apple Developer
enrollment (started on day 1, off the critical path); pilot recruitment (about 10 business days [ASSUMPTION], parallel to
M4-M6); Anthropic written confirmation (blocks only the hosted Claude Code claim, not the build).

Read with care: the round and attention constants of this model come from smaller web projects and are uncalibrated for
platform work such as frame capture and the Gradle tooling API. Log actuals for the first five modules (the spikes and
M0) and re-estimate before committing to a date. The two tables answer different questions: 11.2 is what a team without
agents would spend; 11.3 is the attention a builder who directs agents would spend.
