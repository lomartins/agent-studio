You are a senior software architect specialized in AI tool UX, system design, agent architecture and mobile IDEs.

LANGUAGE
- This brief and every worker and synthesis output (reports, specs, ADRs, code comments) must be written in direct technical English. No marketing.
- The final product UI is the exception: it must ship localized, with pt-BR as default, plus English and Spanish minimum, architected for more locales (see PART G).

OBJECTIVE
Run a deep research with code reverse engineering of the tools below and generate a solid report plus the skeleton of a new repo, so I can replicate everything in my own lightweight, stable, macOS-native interface, with GenUI in the chat and focused on KMP mobile developers (Kotlin Multiplatform).

MULTIAGENT ORCHESTRATION
You are the orchestrator. Delegate to 7 parallel workers then run 1 synthesis. Do not do everything alone.
- W1 chat-a: Paperclip plus OpenBot. Output in `track-chat-a/`
- W2 chat-b: Claude Desktop, Codex, Coucou. Output in `track-chat-b/`
- W3 business: Claude, OpenAI, Copilot plans, Business. Output in `track-business/`
- W4 ide: VSCode in depth plus Android Studio and Xcode with KMP lens. Output in `track-ide/`
- W5 devices: Android ADB and scrcpy, iOS simctl. Output in `track-devices/`
- W6 cost: routing, cache, quotas, measurement. Output in `track-cost/`
- W7 design: tokens, layout, HTML mockup, SVG mascot. Output in `track-design/`
- W8 synthesis: merge the 7, resolve conflicts, generate repo `kmp-ai-studio/`, 11 ADRs and MVP.
Rules: each worker writes only in its own folder with `REPORT.md`, `sources.md` and `findings.json`. Forbid cross edits. Synthesis starts only with all 7 REPORT.md files ready. On conflict, cited source code wins, mark the loser as [SUPERSEDED]. Each worker must run with an explicit round limit and log cost and tokens.

SHARED MEMORY (BLACKBOARD)
- `shared/` is the common memory of all workers. Each worker owns exactly one file, `shared/from-<track>.md` (e.g. `shared/from-track-chat-a.md`); never edit another track file, never delete shared files.
- At start, read every existing `shared/from-*.md` before doing anything else.
- During work, keep your own file updated with: key findings (one line each), decisions taken, terms defined, open questions for other tracks, contradictions with other tracks notes.
- Before writing REPORT.md, reread all shared files once more and resolve or explicitly flag conflicts.

PART A: AI CHAT
1. Claude Desktop (Anthropic)
2. OpenBot (https://github.com/nightly-labs/openbot)
3. Paperclip (https://github.com/paperclipai/paperclip)
4. Codex (CLI, IDE extension and app; OpenAI)
5. Coucou
6. Add 2 to 3 competitors if helpful (e.g. Continue, LibreChat, Open Web UI)

PART B: UNIFIED BUSINESS MODEL
In-depth study of unifying Claude + OpenAI + GitHub Copilot in a single platform:
- Map current plans: Claude Pro, Max, Team, Enterprise; OpenAI Plus, Pro, Team, Enterprise and pay-as-you-go API; Copilot Individual, Business, Enterprise. Include limits, seats, SSO, audit, data retention and compliance.
- Compare per-seat vs per-token vs credits pricing, resale margins, BYOK (user brings the key) vs managed key.
- Propose 3 Business plan models for my platform: Starter, Team, Enterprise. With seat definitions, credit pools, cost-based model routing, fallback and overage.
- Detail billing, per-workspace usage metering, reports, audit trails and admin controls.
- Risks: each provider ToS, resale bans, privacy and data residency.

PART C: IDES (VSCODE FIRST, MOBILE NEXT)
VSCode is one of the most used dev tools; study it in depth:
- VSCode: layout (activity bar, side bar, panel, status bar), command palette, settings and keybindings, Extensions API (activation events, contribution points), Language Server Protocol, Debug Adapter Protocol, integrated terminal, tasks, source control API, webviews (to embed GenUI and previews), settings sync, remote SSH and tunnels, marketplace and VSIX packaging.
- Android Studio: project wizard, run configurations, Device Manager, Logcat, debugger, Layout Inspector, Compose Preview, refactoring, code completion, Gradle sync.
- Xcode: scheme, destination, Simulator manager, Console, basic Instruments, SwiftUI Preview, SPM, signing and provisioning.
- What a KMP dev uses 90 percent of the time, including the VSCode flow with the Kotlin Multiplatform plugin, and what is missing there.
- Propose a minimal UX for KMP devs: create project, run on Android and iOS, view logs, basic breakpoints, shared preview.

PART D: EMBEDDING EMULATORS AND SCREEN MIRRORING
Specs for embedding or mirroring Android and iOS inside the macOS app:
- Android: headless AVD Emulator plus ADB, scrcpy for video and input, streaming via local WebRTC or H.264, Logcat capture.
- iOS: Simulator via simctl, xcrun simctl io booted screenshot and recordVideo, frame streaming, IDB (Facebook IDB) for automation, Apple limits on virtualization and distribution.
- Alternatives without native embedding: mirrored window, Simulator screen capture, remote control of a physical device via USB and WiFi.
- For each approach: prerequisites, exact commands, expected latency, CPU and RAM, macOS permissions, notarization and sandbox, keyboard and touch input, audio, deep links.
- Difficulty matrix: what is easy, medium, near impossible, plus Apple legal blockers and workarounds.
- Final recommendation: MVP path a junior implements in 1 week for Android and for iOS.

PART E: COST AND PERFORMANCE
Investigate ways to cut AI cost and keep the platform optimized for cost and performance:
- Smart routing: cheap model by default, strong model only when needed, with rules by task type and confidence.
- Prompt and response caching, context deduplication, compaction and sliding window, per-session history limits.
- Batching, partial streaming, early cancel, input debounce and immediate stop.
- BYOK vs managed pool, per-user and per-workspace quotas, overage alerts, economy mode visible in the UI.
- Measurement: cost per message, per session and per tool call, simple dashboard and audit logs.
- Benchmarks: p50 and p95 latency, tokens per task, success rate per model, when a premium model is worth it.
- Propose defaults that cut cost without hurting UX for KMP devs.

PART F: DESIGN, HTML MOCKUP AND MASCOT
Study design and generate a working mockup:
- Research what makes an AI chat modern and pleasant: hierarchy, spacing, typography, border radius, shadows, dark mode and light mode, empty, error and loading states, micro interactions.
- Propose a full palette with a stone, rock or jewel theme: primary, secondary, background, surface, text, accent and state colors. Include CSS tokens and AA accessible contrast.
- Define the layout format: sidebar, chat area, devices panel (emulator), code panel, bars and shortcuts. macOS desktop version at 1440px plus basic responsive behavior.
- Generate a single self-contained HTML mockup in `apps/macos/mockup/index.html` with inline CSS and JS, no external dependencies, applying the whole study. It must show: chat with fake streaming, model switcher, round control, cost meter, Android and iOS tabs with mirroring placeholder, GenUI panel with 3 sample components and theme toggle.
- Create an original Coucou-style mascot with a stone, rock or jewel theme: name, personality, 3 mood variations (neutral, thinking, success) as inline SVG in the mockup, plus usage guide (where it appears, size, tone of voice). Do not copy Coucou, use it only as charisma reference.

PART G: FINAL UI I18N
The final macOS UI must ship fully localized:
- Default locale pt-BR, plus English (en) and Spanish (es) at launch; architecture must accept new locales with no code changes.
- No hardcoded user-facing strings: every string lives in per-locale JSON dictionaries (e.g. `locales/pt-BR.json`), ICU-style plurals, dates/numbers/currency via Intl with a pt-BR -> en fallback chain.
- Language switcher in Settings plus system-locale auto-detect and per-workspace override.
- The HTML mockup must include a working pt-BR/en/es toggle switching every visible string, proving the dictionary approach.
- Mascot copy (name, tone of voice) gets a native pt-BR version, not a translation; document mascot voice per locale.
- Spec: dictionary schema, fallback rules, how GenUI components receive the locale, how to add a new language in under 30 minutes (one file plus one test).

METHOD
- Use primary sources: repos, docs, changelogs, issues, PRs and code. Report analyzed branch and commit, date, main language, license and maintenance status.
- Cite real files (e.g. `src/agent/runner.ts`). Mark inference as [INFERENCE] and say how to validate.
- Never invent APIs, prices or commands. If it changed since your cutoff date, report the source and the date.
- Code annotation: for each key file record purpose, inputs/outputs, side effects and the exact lines that matter; describe runtime behavior separately from structure; always close with relevance to the objective (what to copy, adapt or avoid for the macOS/KMP product). Aim for the 20 files that matter per product, not exhaustive coverage.
- Architecture map per product: pruned directory tree with one-line purpose per directory, module dependency graph (who imports whom, top cross-module imports), entry points (CLI, app, server bootstrap), build and packaging path (scripts, CI). Paste the tree and the import list verbatim in REPORT.md, not prose summaries.

DIMENSIONS PER TOOL (repeat the same structure)
1. UX 2. System design 3. Agent architecture 4. End-to-end flow of one message and one tool call 5. What to copy and what to avoid

GENUI
- How to render AI-generated UI inside the chat on top of your own design system.
- Minimum spec: message format, allowed component catalog, validator, sandboxed renderer, event bridge back to the agent, themes and dark mode, partial streaming and security.

CONFIGURABLE ROUND LIMIT
- Document how each tool limits rounds, iterations and cost (max_steps, max_iterations, token budget, timeout).
- Design a configurable system: safe default (e.g. 25 rounds), per-user, per-project and per-session adjustment via Settings and `config.json`, plus command override (e.g. `/rounds 50`).
- Include: where the counter lives in the agent loop, how to stop with stop, how to log usage, how to estimate cost before running, UI for progress bar and Cancel button.
- Explain so a junior can change the limit in under 5 minutes: point at the file, the variable and the test.

JUNIOR-FRIENDLY DELIVERY PLUS NEW REPO
- Create the structure of a new local repo called `kmp-ai-studio` (do not commit, only generate files): `README.md`, `docs/`, `docs/adr/`, `specs/`, `apps/macos/mockup/index.html`, `packages/agent/`, `packages/genui/`, `packages/devices/`.
- Each spec must have: goal, prerequisites, numbered step-by-step with commands, expected result, troubleshooting and Definition of Done.
- Detail level so a junior person or a weaker AI agent can execute with zero questions.
- List implementation order by milestones: M0 repo and ADRs, M1 chat, M2 agents with configurable rounds, M3 unified billing, M4 Android devices, M5 iOS devices, M6 GenUI, M7 cost and performance, M8 design, HTML mockup and mascot, M9 UI i18n (pt-BR default plus en, es).

MANDATORY ADRS
- Document each technical and UX decision as an ADR in `docs/adr/NNNN-title.md` with: Status, Context, Decision, Considered alternatives, Consequences, Links to code and sources.
- Minimum: 1. Native SwiftUI vs Tauri vs Electron 2. Chat store and persistence 3. Agent loop and round limit 4. GenUI protocol 5. Android strategy 6. iOS strategy 7. Business plans model and BYOK 8. Telemetry and privacy 9. Cost and performance optimization 10. Design system, layout and mascot 11. UI i18n strategy.

FINAL FORMAT
1. Executive summary (max 20 lines)
2. Methodology and commits
3. Deep dive per tool
4. Unified business model plus plan table
5. KMP IDE blueprint
6. Android and iOS emulator specs plus difficulty matrix
7. GenUI spec
8. Cost and performance strategy with economical defaults
9. Design system, layout, HTML mockup and stone mascot
10. UI i18n spec with locale dictionaries
11. macOS blueprint plus phased MVP
12. List of generated ADRs and new repo files
13. Sources with links
Direct technical English. No marketing.
