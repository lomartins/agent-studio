## 5. Developer pains (KMP and mobile, Dec 2026)

Source: `market/pains.md` (22 pages, all accessed 2026-12-02), `market/kmp-market.md`. Quotes are verbatim from fetched pages.

### 5.1 Method and limits

- 22 pages read: Reddit threads (r/androiddev, r/KotlinMultiplatform, r/Kotlin, r/iOSProgramming, r/Jetbrains, r/cursor, r/vibecoding, r/AI_Agents), one HN thread, dev.to, vendor/community GitHub repos, JetBrains and Google blogs.
- Not covered: X/Twitter, Google Issue Tracker, most YouTrack issues, r/ClaudeAI, Copilot/Codex issue trackers. Skewed to Reddit.
- "Sources" is the count of distinct pages read, not market frequency. Few threads are KMP-specific (5 flagged KMP); most complaints are Android-only or iOS-only, so KMP demand is an [INFERENCE] from the intersection. Dates marked "~" are derived from Reddit relative age or thread ID [UNVERIFIED].
- Demand signal: community tools that patch one pain (ksrc, kotlin-lib-mcp, Library-Insight, AndroJack MCP, compose-skill, kmp-skills, Spyglass, Specter MCP, XcodeBuildMCP/MobileBuildMCP).

### 5.2 Ranked table

| # | pain | sources | severity | incumbents failing | implication for agent-studio |
|---|---|---|---|---|---|
| 1 | Obsolete or wrong KMP/Compose/Gradle APIs | 9 (5 KMP) | High | Gemini in Android Studio, Junie (`build.gradle.kts`), Cursor/Claude Code without grounding | Ground the agent in the project's lockfile/catalog, library sources and `kdoc.jar`; pre-seed KMP rules. Measure compile-pass rate |
| 2 | Agent cannot run or verify on a device | 5 + 3 tools | High | Xcode agents (iOS only), Android CLI (Android only), Claude Code simulator pane (iOS only), Spyglass (JVM previews only) | One verify loop: build, install, launch, screenshot on iOS Simulator and Android emulator; make it agent-callable |
| 3 | iOS blind spot for KMP (Swift/Kotlin boundary, iOS build loop) | 7 | High | Xcode AI, Android Studio, Junie | Show the Swift-visible API of shared Kotlin; run iOS tests on simulator; diagnose link/heap failures |
| 4 | Gradle failures and slow loops | 6 (4 KMP) | High | Junie, Gemini, agents in Linux sandboxes | Drive Gradle safely (targeted tasks, `--continue`); diff approval on `build.gradle.kts`; cache dependency sources |
| 5 | Cost and rate-limit surprises | 6 | Medium-high | Junie credits, Gemini tiers, Claude weekly caps | Per-turn and per-run cost in currency, budget guard (0 of 51 screenshots show it, see section 4) |
| 6 | Context limits on large projects | 4 | Medium-high | Gemini (4 MB, one-file conventions), Xcode | Pinned files and rules by default (owner decision). [INFERENCE] No evidence yet that developers want pinning, only that whole-project reading fails; validate with a user test |
| 7 | IDE lock-in, Xcode/Studio switching | 5 | Medium | Xcode agents, Android Studio Gemini | App outside both IDEs, opens them only when needed. Weakens as Android Studio adds bring-your-own-agent |
| 8 | Privacy / company code policy | 3 | Medium (high if regulated) | Gemini free tier (training), cloud-only tools | Per-project egress controls, local model option, audit log. LGPD angle [UNVERIFIED] |
| 9 | Slowness / timeouts | 4 | Medium | Gemini agent, Xcode AI | Mostly table stakes; streaming, resumable runs |
| 10 | Destructive edits / trust | 3 | Medium | Gemini agent, Junie | Per-hunk review, checkpoints, protected-file list |
| 11 | UI/UX friction in IDE chats | 3 | Low | Android Studio tool window, Xcode | Low moat; keyboard-first, wide code view |

### 5.3 Representative evidence

- "Either this is almost no documentation or what is there is out of date and the sample code will not compile." u/MKevin3, r/KotlinMultiplatform, 2025-09-17. https://reddit.com/r/KotlinMultiplatform/comments/1njoeqr/i_get_ai_is_great_but_it_is_less_than_helpful
- "it writes a screen, says "done", and then I open Android Studio and the padding is off, text is clipped, or the dark theme is broken. It never saw the UI." Spyglass author, r/Kotlin (date not in extract). https://www.reddit.com/r/Kotlin/comments/1x7e998/i_got_tired_of_my_ai_agent_writing_compose_ui_it/
- "the agent writes Swift, can't run xcodebuild or the Simulator, and hands back code it never compiled." r/AI_Agents, ~Nov-Dec 2026 [UNVERIFIED date]. https://www.reddit.com/r/AI_Agents/comments/1y6omf0/coding_agents_fail_quietly_when_they_cant_run_the/
- "how are you going to tell me that all my credits are used up for this big project I was doing?" u/CamelSmall7104, r/Jetbrains, 2026-04-12. https://www.reddit.com/r/Jetbrains/comments/1sj4ldc/jetbrains_junie_need_to_fix_their_credit_system/
- "he tries to delete all my depedencies and configurations for build.gradle.kts files" (Junie, KMP/CMP project), r/Jetbrains, ~2026-02. https://reddit.com/r/Jetbrains/comments/1qv0mrf/why_junie_hates_my_buildgradlekts_files

Counterpoint: Anthropic ships an iOS Simulator pane in Claude Code Desktop (https://code.claude.com/docs/en/desktop-ios-simulator); docs describe only iOS [INFERENCE]. JetBrains answered pain 1 with `kdoc.jar` (KotlinConf'26); Google answered Android-only pain 2 with Android CLI preview rendering (I/O 2026).

### 5.4 Adoption numbers (`market/kmp-market.md` section 1)

| metric | value | source (accessed 2026-12-02) |
|---|---|---|
| Developers with Kotlin experience | 8.1M worldwide (2025) | https://kotlinlang.org/state-of-kotlin-2026/ |
| Older, narrower figure | 2.5M "regularly write Kotlin" (different measure; cite both, never mix) | https://kotlinlang.org/docs/kotlin-foundation.html |
| KMP share among cross-platform developers | 7% (2024) to 18% (2025) | https://kotlinlang.org/state-of-kotlin-2026/ |
| KMP apps in App Store top 10,000 | nearly tripled since early 2024 (JetBrains claim) | same page |
| Community libraries | 4,000+ | same page |
| Professional Android developers using Kotlin | 92% | https://blog.jetbrains.com/kotlin/2026/05/kotlinconf26-keynote-highlights/ |

**Caveat: the number of KMP developers is not published.** 18% is a share of cross-platform developers, not of Kotlin developers; never multiply it by 8.1M. [INFERENCE] The upper bound is far below 8.1M; validate against the JetBrains Developer Ecosystem 2025 raw tables. Size the beachhead as Android developers adding iOS plus teams already on KMP.
