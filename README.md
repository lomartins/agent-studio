<p align="center"><b>English</b> | <a href="README.pt-BR.md">Português (Brasil)</a></p>

<p align="center">
  <a href="https://lomartins.github.io/agent-studio/mockup.html"><img src="apps/macos/mockup/src/brand/logo.svg" alt="Tombolo logo: a white robot with black eyes on a dark tile" width="128"></a>
</p>

<h1 align="center">agent-studio</h1>

<p align="center">
  <b>Seven AI researchers. One blackboard. One verdict.</b><br>
  The open study behind <b>Tombolo</b>, a native macOS AI coding studio for Kotlin Multiplatform,<br>
  and the multi-agent harness that wrote it.
</p>

<p align="center">
  <a href="https://lomartins.github.io/agent-studio/mockup.html"><img src="https://img.shields.io/badge/prototype-live-C6F135?labelColor=101217" alt="Live prototype"></a>
  <a href="https://lomartins.github.io/agent-studio/report-v2.html"><img src="https://img.shields.io/badge/report-v2%2C%20audited-F5F4EE?labelColor=101217" alt="Report v2, audited"></a>
  <a href="https://lomartins.github.io/agent-studio/"><img src="https://img.shields.io/github/actions/workflow/status/lomartins/agent-studio/pages.yml?branch=main&label=site&labelColor=101217" alt="Site deploy status"></a>
  <img src="https://img.shields.io/github/last-commit/lomartins/agent-studio?label=updated&labelColor=101217&color=F5F4EE" alt="Last commit">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-F5F4EE?labelColor=101217" alt="License: MIT"></a>
  <a href="https://github.com/lomartins/thought42"><img src="https://img.shields.io/badge/deep%20research-thought42-E3AE3F?labelColor=101217" alt="Deep research skill: thought42"></a>
  <a href="https://github.com/lomartins/agent-studio/stargazers"><img src="https://img.shields.io/github/stars/lomartins/agent-studio?style=flat&logo=github&label=stars&labelColor=101217&color=C6F135" alt="GitHub stars"></a>
</p>

<p align="center">
  <a href="https://lomartins.github.io/agent-studio/mockup.html"><b>Try the prototype</b></a> ·
  <a href="https://lomartins.github.io/agent-studio/report-v2.html"><b>Read the report</b></a> ·
  <a href="#method"><b>How it works</b></a> ·
  <a href="#sister-project-thought42"><b>thought42</b></a>
</p>

![Mockup, dark theme, pt-BR](docs/assets/mockup-dark-pt.png)

<p align="center"><i>Tombolo, the app the study describes (mascot: i Esquadro). One self-contained HTML file: <a href="https://lomartins.github.io/agent-studio/mockup.html">try it online</a> or open <code>apps/macos/mockup/index.html</code>.</i></p>

<p align="center">
  <b>7</b> AI researchers &nbsp;·&nbsp; <b>234 KB</b> report &nbsp;·&nbsp; <b>12</b> ADRs &nbsp;·&nbsp; <b>4</b> audits &nbsp;·&nbsp; <b>27</b> products read live
</p>

<p align="center"><b>The Tombolo promise:</b> one KMP change, grounded in your project's versions, run on Android and iOS, reviewed by source set and priced before it runs.</p>

[Estudo em português: agendamento de bots e diagnóstico de falhas no Tombolo](docs/research/tombolo/README.md)

## What's new: v2, audited

**v2, 2026-12-02: audited and revised.** [`v2/FINAL-REPORT.md`](v2/FINAL-REPORT.md) ([on the site](https://lomartins.github.io/agent-studio/report-v2.html)) supersedes the synthesis where they conflict. Four audits, 27 products read live, 51 official screenshots read (10 annotated as figures), and kotlinconf-app built and run on an emulator led to a new thesis (one KMP change, grounded in the project's versions, run on Android and iOS, reviewed by source set, priced before it runs), a reversed business model, 17 ADR verdicts and 26 errata. Summary in Portuguese: [`v2/RESUMO.md`](v2/RESUMO.md) ([on the site](https://lomartins.github.io/agent-studio/resumo.html)).

<details><summary>What the prototype shows</summary>

*The prototype of Tombolo, the app the study describes (mascot: i Esquadro): one self-contained HTML file, shown here in pt-BR with the dark system appearance and the Studio Dark editor theme. Open [`apps/macos/mockup/index.html`](apps/macos/mockup/index.html) in any browser, or [try it online](https://lomartins.github.io/agent-studio/mockup.html). The window follows Apple's HIG for macOS: an emulated menu bar with the standard shortcuts, a toolbar titled by area, one sidebar for chats, agent and bots, an inspector whose device panel previews the app on iPhone and Android frames with a build, install and launch flow, and Settings in its own window (⌘,). The window chrome uses the system material in light or dark; ten editor themes (Dracula, Nord, One Dark, GitHub, Solarized, Tokyo Night and more) paint the content; four languages (pt-BR, en, es, zh-CN).*

</details>

## What this is

Two things in one repo:

1. **A harness** (`run.sh`) that splits one research brief across 7 parallel agent workers, then runs a synthesis worker over their output. Everything lives on disk, so a crash, a rate limit or a reboot costs minutes, not the run.
2. **The first study it ran**: an AI platform for KMP developers on macOS. Chat with agents that have a configurable round limit and a visible cost meter, run Android and iOS devices in the same window, render agent-generated UI, ship in pt-BR, en and es.

Swap `research-brief.md` and the same harness serves any other topic. Briefs and reports are in English; the product UI it designs ships pt-BR (default), en and es.

## What was researched

The brief asked seven questions. Each got its own worker and its own folder.

| Track | Worker | Question | Main outcome |
|---|---|---|---|
| [`track-chat-a`](track-chat-a/REPORT.md) | W1 | How do Paperclip and OpenBot build agent chat? | OpenBot is PolyForm-Noncommercial, so ideas only, no code. Paperclip is MIT and reusable with attribution. Neither bounds rounds by default. |
| [`track-chat-b`](track-chat-b/REPORT.md) | W2 | How do Claude Desktop, Codex and Coucou do it? | Claude Desktop is Electron and already ships iOS and Android drivers. Codex has no max-turns flag. Coucou proves SwiftUI covers this class of app. |
| [`track-business`](track-business/REPORT.md) | W3 | What plans can we sell on top of Claude, OpenAI and Copilot? | BYOK on every plan. Starter $19, Team $39, Enterprise from $79 per seat. Reselling provider capacity needs a written agreement (OpenAI terms 3.1, Anthropic terms D.4). |
| [`track-ide`](track-ide/REPORT.md) | W4 | VS Code, Kotlin LSP, Android Studio, Xcode: what to copy? | kotlin-lsp is alpha and gated by an EULA. The MVP ships no embedded editor and uses "Open in Android Studio / Xcode" for debugging. |
| [`track-devices`](track-devices/REPORT.md) | W5 | How do we embed Android and iOS devices in a native Mac app? | Android: headless AVD plus adb polling first. iOS: `simctl` polling plus idb for input. No public Apple API embeds the Simulator view. |
| [`track-cost`](track-cost/REPORT.md) | W6 | How do we keep cost and latency under control? | Cache writes are billed (1.25x and 2x), cache reads are 0.05x to 0.1x. Money is int64 micro-USD. Haiku 5.5 is the default, escalation is rule-based. |
| [`track-design`](track-design/REPORT.md) | W7 | Design system, layout, mockup, mascot, UI i18n | "Stone + jewel" tokens with 58 measured contrast pairs and 0 WCAG AA failures. Original mascot Berilo / Beryl (retired; the app is now Tombolo, with the mascot i Esquadro). 226 i18n keys in each of 3 locales. |
| [`synth/FINAL-REPORT.md`](synth/FINAL-REPORT.md) | W8 | Reconcile everything | 234 KB report, a conflict register, 12 ADRs, 10 milestone specs and a generated repo skeleton. |
| [`v2/FINAL-REPORT.md`](v2/FINAL-REPORT.md) | v2 | Would a KMP developer switch, and from what? | Thesis: grounded, verified on Android and iOS, reviewed by source set, costed. Business model reversed; 17 ADR verdicts, 26 errata. |

The synthesis recommends a native SwiftUI app (macOS 14+), its own agent loop that counts rounds (25 for read and chat, 80 for write, overridable per session with `/rounds N`), a closed catalog of 11 native GenUI components, and about 40 to 47 junior-days for milestones M0 to M9. v2 revises the business model, the round-budget guard and both device paths; see section 10 of [`v2/FINAL-REPORT.md`](v2/FINAL-REPORT.md).

![Architecture overview](docs/assets/architecture-overview.svg)

## Method

![Method pipeline](docs/assets/method-pipeline.svg)

- **7 parallel workers plus 1 synthesis.** Workers run in waves of three (`--onda1`, `--onda2`, `--onda3`). Synthesis (`--sintese`) starts only when all 7 tracks are ready.
- **A budget per worker.** `--max-turns 500` and a 4-hour wall-clock budget for each worker; 500 turns and 6 hours for synthesis. These are ceilings, not targets (see the stats below).
- **Isolation.** A worker writes only inside its own `track-*/` folder: `REPORT.md`, `sources.md`, `findings.json`, `progress.md`.
- **Shared blackboard.** `shared/from-track-*.md`, one owner per file. Workers read each other's notes and post requests and answers (for example, design asked cost for the meter contract, and cost answered in its own file).
- **Evidence rules.** Every claim carries `path:line` at a pinned commit, or a source id. Inference is tagged `[INFERENCE]` with a validation command. Unchecked items are `[UNVERIFIED]` and collected in Appendix A of the report.
- **Conflict register.** [`synth/decisions.md`](synth/decisions.md) lists 9 factual conflicts between tracks. Rule: cited source code wins, the loser is marked `[SUPERSEDED]`.
- **Resume from disk.** Rerun `./run.sh`: finished tracks are skipped, unfinished ones restart with the full brief and continue from their own `progress.md`, `REPORT.md`, `findings.json` and `shared/`. Quota and network errors enter backoff and retry by themselves. Hermes rejects model overrides on `--continue`, so session resume is not used; the disk is the memory.

### Models (per-run flags, global config untouched)

| Worker | Provider | Model | Reasoning |
|---|---|---|---|
| W1 chat-a, W2 chat-b, W4 ide, W7 design | Anthropic | claude-sonnet-5-5 | high |
| W3 business | Anthropic | claude-haiku-5-5 | medium |
| W5 devices, W6 cost | opencode-go | deepseek-v4-pro | medium |
| W8 synthesis | Anthropic | claude-opus-5-5 | xhigh |

## Cost and rounds

Measured from the Hermes session store and reported in section 2.1 of the final report. The Anthropic figure is an API-equivalent estimate (usage ran on a Max subscription, so it is not an invoice).

| Track | Model | API calls | Tool calls | Output tokens | Est. USD |
|---|---|---:|---:|---:|---:|
| business | haiku-5-5 | 10 | 10 | 14.7k | 0.02 |
| chat-a | sonnet-5-5 | 16 | 20 | 18.6k | 0.49 |
| chat-b | sonnet-5-5 | 13 | 16 | 11.5k | 0.32 |
| ide | sonnet-5-5 | 109 | 105 | 80.4k | 3.09 |
| devices | deepseek-v4-pro | 28 | 42 | 31.1k | n/a |
| cost | deepseek-v4-pro | 5 | 16 | 4.4k | n/a |
| design | sonnet-5-5 | 91 | 94 | 180.8k | 3.76 |
| synthesis | opus-5-5 + sonnet-5-5 | 187 | 108 | 385.5k | 14.79 |
| earlier attempts and setup | mixed | 206 | 290 | 187.0k | 4.24 |
| **Total** | | **665** | **701** | **914k** | **26.72 + n/a** |

- About 70.3M input tokens, 94% of them cache reads.
- The 500-round cap never came close to binding. The busiest worker (synthesis) made 187 API calls.
- DeepSeek usage is token-exact but has no USD figure (flat subscription).
- Counts a worker reported about itself differ slightly; the table above is the measured one.

## Look around

| | |
|---|---|
| ![Mockup, light theme, English](docs/assets/mockup-light-en.png) | ![Rendered final report](docs/assets/report.png) |
| Mockup in English: a device run installing on the Pixel 8 frame | The rendered final report |

## Repo map

```
research-brief.md        master brief of the current study
run.sh                   runs everything: waves of 3, retry, resume
status.sh                progress of all tracks
serve.sh                 local preview of report + mockup (port 8771)
track-*/                 one worker per folder (REPORT, sources, findings, progress)
shared/                  blackboard: from-track-*.md, from-orchestrator.md, from-synth.md
synth/                   FINAL-REPORT.md, decisions.md (conflict register), sections/
v2/                      audit of the study: FINAL-REPORT.md, RESUMO.md, audits, market, screenshots, runtime
kmp-ai-studio/           generated product skeleton: 12 ADRs, 10 specs, 4 Swift packages (78 tests)
apps/macos/mockup/       self-contained HTML prototype (W7)
logs/                    raw worker logs
docs/                    GitHub Pages site (built by scripts/build-docs.py)
```

## Usage

```bash
./run.sh                      # everything, in waves
./run.sh --onda1              # one wave (also --onda2, --onda3, --sintese)
FORCE=1 ./run.sh --onda1      # rerun a finished wave
MAX_ATTEMPTS=100 RETRY_BASE=300 ./run.sh   # tune backoff
./status.sh                   # where are we
tail -f logs/*.log
./serve.sh                    # report + mockup on http://localhost:8771
```

To research another topic, replace `research-brief.md` and the track definitions in `run.sh`. Deep runs consume many tokens: watch `status.sh` and the per-track cost logs.

## Publish the site (GitHub Pages)

The `docs/` folder is the site: home, final report, mockup and the 7 track reports. The workflow [`.github/workflows/pages.yml`](.github/workflows/pages.yml) deploys it.

1. Create the GitHub repo and push `main`.
2. In the repo, open Settings, then Pages, and set Source to **GitHub Actions**.
3. The next push to `main` that touches `docs/` deploys. You can also run the workflow by hand from the Actions tab.
4. The site appears at `https://<user>.github.io/<repo>/`.

Rebuild the pages after changing a report: `pip install markdown && python3 scripts/build-docs.py`.

## Sister project: thought42

<a href="https://github.com/lomartins/thought42"><img src="https://raw.githubusercontent.com/lomartins/thought42/main/assets/mark.svg" alt="thought42 mark: Deep Thought, a golden computer showing 42" width="112" align="left"></a>

**Your agent answers too fast. [thought42](https://github.com/lomartins/thought42) makes it research first.** It is named after Deep Thought, whose answer "42" was useless because nobody knew the question. One Agent Skill for Claude Code, Codex, Cursor, OpenCode, Gemini CLI and Hermes: it finds the real question, reads primary sources, argues against itself, and answers with confidence levels and checked citations. The same rule as this study: evidence first, then the verdict.

<br clear="left">

## Limits of the study

- No Mac was available: `simctl`, idb, ScreenCaptureKit and the SwiftUI app build are untested. Every iOS runtime claim is tagged `[INFERENCE]`.
- kotlin-lsp needs EULA acceptance; Copilot third-party terms and Claude Team audit logs are unverified.
- Prices and plan terms are as of 2026-12-02. Re-check before relying on them.
- v2 measured Android on a Linux host with a software-rendered emulator. iOS runtime numbers still need a Mac: `zsh v2/runtime/mac-validate.sh --with-idb`.

Full list: Appendix A of [`v2/FINAL-REPORT.md`](v2/FINAL-REPORT.md); the v1 list is Appendix A of [`synth/FINAL-REPORT.md`](synth/FINAL-REPORT.md).

## License

Code, reports and diagrams: [MIT](LICENSE). The exceptions are listed in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md):

- **Tombolo brand.** The Tombolo name, the logo and the mascots (i Esquadro and the earlier drafts) are original work and stay reserved; MIT does not cover them.
- **KotlinConf app.** The prototype's demo project embeds files from [JetBrains/kotlinconf-app](https://github.com/JetBrains/kotlinconf-app) at commit `146e891`, under Apache-2.0.
- **Screenshots.** The screenshots and figures of third-party products in `v2/` illustrate the research; the products belong to their owners.

Other projects are cited only as references (OpenBot is PolyForm-Noncommercial; Coucou's art is not licensed for reuse). The prototype reuses no code or art from them.

---

<p align="center">
  <b>If this study saved you a week of research, give it a ⭐.</b><br>
  Stars help other Kotlin Multiplatform developers find it.<br><br>
  <a href="https://github.com/lomartins/agent-studio/stargazers"><img src="https://img.shields.io/github/stars/lomartins/agent-studio?style=social" alt="Star agent-studio on GitHub"></a>
</p>
