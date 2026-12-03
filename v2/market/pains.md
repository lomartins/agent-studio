# Pains of mobile/KMP developers with AI coding tools (b), Dec 2026

Access date for every URL: 2026-12-02. Quotes are verbatim from fetched pages (typos kept). Dates are post/comment dates when the page showed them; "~" means derived from the Reddit relative age or thread ID and is [UNVERIFIED].

## Method and limits

- Sources actually read: 22 pages (Reddit threads in r/androiddev, r/KotlinMultiplatform, r/Kotlin, r/iOSProgramming, r/Jetbrains, r/cursor, r/vibecoding, r/AI_Agents; one HN thread; dev.to; vendor and community GitHub repos; JetBrains/Google blogs).
- **Not covered** (could not reach or search returned nothing usable): X/Twitter, Google Issue Tracker, most YouTrack issues, r/ClaudeAI, GitHub issue trackers of Copilot/Codex. Findings are skewed to Reddit. Small sample: "sources" counts below are counts of distinct pages I read, not market frequencies.
- Few threads are KMP-specific. Most complaints are Android-only or iOS-only. KMP-specific pains are an [INFERENCE] built from the intersection, plus the 5 KMP-specific threads flagged "KMP".
- "Evidence of demand" signal: community-built tools that exist only to patch a pain (ksrc, kotlin-lib-mcp, Library-Insight, AndroJack MCP, compose-skill, kmp-skills, Spyglass, Specter MCP, XcodeBuildMCP/MobileBuildMCP). Each is a pain a developer cared about enough to code a fix.

## 1. Obsolete or wrong Kotlin / KMP / Compose APIs (9 sources, 5 KMP-specific) 

- "Either this is almost no documentation or what is there is out of date and the sample code will not compile." u/MKevin3, r/KotlinMultiplatform, 2025-09-17. Gemini suggested `@PreviewLightDark` ("that is undefined") and `uiMode` which "is not a parameter for files in the commonMain area". https://reddit.com/r/KotlinMultiplatform/comments/1njoeqr/i_get_ai_is_great_but_it_is_less_than_helpful (KMP)
- "It hallucinates outdated version catalogs, iOS target setups". r/vibecoding, 2026-03-09. https://reddit.com/r/vibecoding/comments/1rp9kcm/vibe_coding_a_mobile_mvp_react_native_vs_kmp_the (KMP). Same author: feeding docs via MCP/NotebookLM "doesn't make it a native speaker."
- "Agents previously couldn't view source code at all, they just hallucinated code." Author of ksrc, r/Kotlin, ~2026-01. https://reddit.com/r/Kotlin/comments/1q5semq/agents_and_gradle_dont_get_along_i_fixed_it_in (KMP). Also: finding one dependency "can take up to 10-15k context tokens".
- "gives flat out wrong and outdated answers" (Gemini agent in Android Studio). u/ohlaph, r/androiddev, 2025-11-13. https://www.reddit.com/r/androiddev/comments/1owcw6k/does_anyone_else_struggle_to_actually_use_the/
- Navigation 2 patterns in a Navigation 3 project and "hallucinated Gradle coordinates that didn't exist on Maven" (AndroJack author quoted in dev.to, 2026-10-03). https://dev.to/artemgarazha/vibe-coding-on-android-a-chronicle-of-problems-nobody-asked-for-1bba
- Demand signal: kotlin-lib-mcp (r/Kotlin, https://reddit.com/r/Kotlin/comments/1uvit81/kotlinlibmcp_an_mcp_server_that_lets_ai), Library-Insight (https://github.com/Coding-Meet/Library-Insight), compose-skill (https://github.com/aldefy/compose-skill: "compiles but gets the details wrong"), kmp-skills (https://github.com/iammohdzaki/kmp-skills, https://github.com/filippkowalski/kmp-skills-by-filip). JetBrains answered with `kdoc.jar` (KotlinConf'26).

## 2. Agent cannot run or verify on a device (5 sources + 3 demand signals)

- "it writes a screen, says "done", and then I open Android Studio and the padding is off, text is clipped, or the dark theme is broken. It never saw the UI." Spyglass author, r/Kotlin, undated in extract. Limit he admits: previews "need a JVM (desktop) target, so Android-only previews ... don't render yet." https://www.reddit.com/r/Kotlin/comments/1x7e998/i_got_tired_of_my_ai_agent_writing_compose_ui_it/ (KMP)
- "the agent writes Swift, can't run xcodebuild or the Simulator, and hands back code it never compiled." r/AI_Agents, ~Nov-Dec 2026 [UNVERIFIED date]. Also: "Environment state is the real hard part. Keychains locked over SSH, modal license dialogs the agent can't see". https://www.reddit.com/r/AI_Agents/comments/1y6omf0/coding_agents_fail_quietly_when_they_cant_run_the/
- Gemini loop: "Got stuck in loop trying to solve some build issues from code that it created, creating more build issues, then more, then reverting". u/justinonymus, r/androiddev, 2025-12-19. https://www.reddit.com/r/androiddev/comments/1r4wdl4/gemini_agent_on_android_studio
- Demand signals: Specter MCP "hands and eyes for AI agents working with Kotlin Multiplatform Mobile projects" (https://github.com/abd3lraouf/specter-mcp), XcodeBuildMCP, now MobileBuildMCP under Sentry (https://github.com/getsentry/MobileBuildMCP), mobile-agent (https://github.com/gesposito/mobile-agent). Google answered Android-only with Android CLI render-compose-preview (I/O 2026).
- Counterpoint: Anthropic ships an iOS Simulator pane in Claude Code Desktop (https://code.claude.com/docs/en/desktop-ios-simulator). It covers iOS, not an Android+iOS pair [INFERENCE: pane docs describe only iOS Simulator].

## 3. iOS side blind spot (7 sources)

- "Apple AI in Xcode absolutely sucks. It simply connects to the LLM and does not add any more context, UX is absolutely horrible." r/iOSProgramming, 2026-03-29. https://www.reddit.com/r/iOSProgramming/comments/1s6maf8/ai_in_xcode_sucks_alex_sidebar_is_gone_what_do/
- "it frequently claims it cannot see the code for `ScannerView` even though it is part of the project." r/iOSProgramming, 2026-02-25. Also: response "around half a minute". https://www.reddit.com/r/iOSProgramming/comments/1re92ra/is_xcode_intelligence_ready_for_production_my/
- "Claude agents in Xcode are slower, stupider, and miss all the cool CC features". r/iOSProgramming, 2026-04-25 (31 pts, 51 comments). Top comment, 26 pts: "They just need to open up Xcode ... they need to permit 3rd party IDEs." https://www.reddit.com/r/iOSProgramming/comments/1svekml/why_are_claude_agents_in_xcode_so_much_worse_than/
- KMP: "Swift export is not going to produce a nice api by default" and "unit tests on iOS run only on simulator, also all of your tests will compiled into one binary". r/Kotlin, ~2025-12. https://reddit.com/r/Kotlin/comments/1pfxp8z/kmp_ios_devx (KMP)
- KMP: iOS team as the bottleneck, vendor blog 2026-05-18. https://aetherius-solutions.com/blog-posts/ios-developers-kotlin-multiplatform (KMP)
- KMP: iOS edit-build loop 3.19s (Swift) vs 10.36s (KMP) in the benchmark reproduced 2026-10-03. https://johnoreilly.dev/posts/kmp-ios-build-times/ (KMP)
- No tool I found reads Kotlin and Swift as one KMP project with an iOS-side verify loop [INFERENCE; validate by searching Marketplace/GitHub for "KMP" agent integrations].

## 4. Gradle / build failures and slow loops (6 sources, 4 KMP)

- "he tries to delete all my depedencies and configurations for build.gradle.kts files" (Junie, Gemini 3 Flash; KMP/CMP project and a Ktor project). r/Jetbrains, ~2026-02. A Junie dev replied pointing to a known diff-display bug JUNIE-1519. https://reddit.com/r/Jetbrains/comments/1qv0mrf/why_junie_hates_my_buildgradlekts_files (KMP)
- "gets absolutely trapped in Gradle Dependency Hell with KMP" and asks whether anyone built KMP with AI "without spending 80% of your time fixing the agent's Gradle/build errors". r/vibecoding, 2026-03-09. (KMP)
- ksrc title "Agents and Gradle Dont Get Along", r/Kotlin, ~2026-01 (KMP). Agent searches `~/.gradle/caches` blindly, many shell calls.
- Gemini stuck in a self-made build-error loop (2025-12-19, section 2).
- JetBrains itself plans a "compatibility matrix" of IDE/Gradle plugin/library versions (roadmap, Aug 2025), i.e. the version-mismatch pain is vendor-acknowledged.
- Community skills encode the traps: `kmp-ios-build` (test binary link failure `framework not found`, CI heap exhaustion) https://github.com/filippkowalski/kmp-skills-by-filip

## 5. Context / large-project limits (4 sources)

- "It was not able to keep conventions beyond one file. On a larger code base it basically made things only worse." r/androiddev (Gemini in Android Studio, ~2026-05 thread, comment about team experience ~half a year earlier). https://www.reddit.com/r/androiddev/comments/1t9j7dx/gemini_agent_in_android_studio_destroyed_some_of
- "Gemini is saying that I exceed a 4 MB limit so he's rejecting any new request". Same thread, ~2026-05.
- "Try to clear the Agent chat. Probably input become lengthy and Gemini can't process it well." r/androiddev, 2025-12-31 (r/androiddev 1r4wdl4).
- Xcode: AI "cannot see" files in the project (section 3, 2026-02-25).
- Antigravity praised because "it can read your entire project folder and have context of your entire project" (r/androiddev, 2026-01-21), implying Android Studio's agent does not. https://www.reddit.com/r/androiddev/comments/1qiy066/which_ai_agent_do_you_use_in_android_studio
- [INFERENCE] The product thesis "agent works from pinned files + rules without reading code by default" targets this directly; no evidence yet that developers want that, only that whole-project reading fails.

## 6. Cost and rate-limit surprises (6 sources)

- "how are you going to tell me that all my credits are used up for this big project I was doing?" u/CamelSmall7104, r/Jetbrains, 2026-04-12 (Junie). Reply: "The JetBrains credit system is literally API pricing." https://www.reddit.com/r/Jetbrains/comments/1sj4ldc/jetbrains_junie_need_to_fix_their_credit_system/
- "Time to protest JetBrains' AI quota changes" (82 pts, 115 comments), 2025-09-14; commenter: "Jetbrains bait-and-switched the product and nerfed it." https://www.reddit.com/r/Jetbrains/comments/1ngk817/time_to_protest_jetbrains_ai_quota_changes/ . Also "Junie consumes massively more quota since September 1st?" (65 pts), 2025-09-02: https://www.reddit.com/r/Jetbrains/comments/1n6oon0/junie_consumes_massively_more_quota_since/
- "Gemini usage tiers in Android Studio are a mess", r/androiddev, ~2026-04: docs "do not state anything about Google One AI subscriptions, only business subscriptions". https://www.reddit.com/r/androiddev/comments/1sia1bg/gemini_usage_tiers_in_android_studio_are_a_mess/ ; related: "Gemini now shows as the Free tier" https://www.reddit.com/r/androiddev/comments/1sh6sum/gemini_pro_on_android_studio/
- "I regularly encounter 'model is overloaded' error even when I haven't hit my rate limit." u/Mayonnaisune, r/androiddev, 2025-11-14.
- Claude Code: two meters, a 5-hour session and a weekly cap, plus a separate cap for one model family (blogs, Nov 2026): https://opencomputer.dev/blog/claude-code-usage-limits ; https://christopheralarcon.com/blog/claude-code-usage-limits . Secondary blogs, not user complaints [UNVERIFIED on exact limits].
- Counter-evidence for pricing design: Kotlin Benchmark shows cost per task from $0.35 (Junie) to $3.13 (Codex) at similar resolution rates (State of Kotlin 2026). Developers compare cost per task, and some defend usage-based pricing as honest.

## 7. IDE lock-in / switching Android Studio, Xcode, other (5 sources)

- "Switching back and forth between Xcode and VS/Claude is horrible". r/iOSProgramming, 2026-03-29 (section 3 link).
- "if you install Intellij and download the gemini plugin, it is much better than in Android Studio". u/MindCrusader, r/androiddev, 2025-11-13.
- "I prefer copilot or cursor, gemini in Android Studio is trash." same comment.
- Android dev "tired of the two-window setup" Android Studio + Cursor, evaluates Firebender; RecoChoku Engineering, 2026-02-05, in Japanese. https://techblog.recochoku.jp/13226
- "The worst thing about kotlin is the intellij lock in." HN, comment on a Detekt thread, 2025 (exact date not shown). https://news.ycombinator.com/item?id=44670119
- Counter-signal: JetBrains and Google both now host any agent (ACP; Android Studio BYOA, 2026-09-24), reducing the lock-in complaint for the Android half. Xcode half still locked.

## 8. Privacy / compliance (3 sources)

- "Gemini trains on your input/output by default, and if you enable full context it can train on all of your code". r/androiddev PSA, ~2025-09. A Google employee replied it applies "in the **free** tier" and that an opt-out was planned "by end of year". https://www.reddit.com/r/androiddev/comments/1ncxjk7/psa_gemini_in_android_studio_trains_on_your_code/
- "we are not allowed to share out code to any of the public models". u/MKevin3, KMP developer at a company, 2025-09-17 (section 1 link). Result: he uses only Chrome-based search, no code context.
- No evidence yet on Brazil-specific LGPD complaints [UNVERIFIED].
- [INFERENCE] Companies that ban public models are a paid segment for a local-first or bring-your-own-endpoint agent (Google itself documents local-LLM support in Narwhal 4 Feature Drop, per the same thread).

## 9. Slowness (4 sources)

- "Every time I try to use it, I get timeout messages and errors. I am using the "Agent"." r/androiddev, ~2026-02 (1r4wdl4). Replies: "Rarely it works, mostly it times out." (2025-12-02).
- "I have been using Junie instead and it works much faster and has zero timeout issues." r/androiddev, 2025-11-13.
- Xcode AI "slower, stupider" (2026-04-25) and "around half a minute" (2026-02-25).

## 10. UI/UX friction (3 sources)

- "The keyboard navigation integration is not there. The tool window has a max text width." u/Driftex5729, r/androiddev, 2025-11-17.
- "UX is absolutely horrible" (Xcode, 2026-03-29).
- Xcode 26.2 "crashes every time I click the conversations tab" (title, r/iOSProgramming, 2026-02-13, https://www.reddit.com/r/iOSProgramming/comments/1r3u2y3/xcode_262_crashes_every_time_i_click_the/); Xcode 26.3 MCP "repeatedly requesting access" (Apple forum, https://origin-devforums.apple.com/forums/thread/814699).

## 11. Other: destructive edits, trust (3 sources)

- "it fixed it but it also removed a feature for no reason at all." r/androiddev, ~2026-05 (Gemini agent). Android Studio team member replied "you should always try to double check what the agent did ... This goes for any agent or model out there".
- Junie deleting Gradle dependencies (section 4).
- [INFERENCE] Review and revert UX (checkpoints, per-hunk accept) is table stakes; the KMP AI Studio "explicit, on-demand read-only code view" fits a review-first posture.

## Ranked opportunity table

Frequency = distinct pages in this sample (low sample, directional only). Severity = my judgement from quotes: does it block shipping (H), waste time (M), annoy (L).

| # | Pain | Frequency | Severity | Incumbents that fail | Product opportunity for a macOS KMP agent app |
|---|---|---|---|---|---|
| 1 | Obsolete/wrong KMP, Compose, Gradle APIs | 9 | H | Gemini in AS, Junie (build.gradle.kts), Cursor/Claude Code without grounding (users add skills/MCP) | Ship version-aware grounding: read the project's actual lockfile/catalog + library sources + `kdoc.jar` (JetBrains format) so the agent writes against installed versions; project rules pre-seeded for KMP. Measurable: compile-pass rate on KMP tasks. |
| 2 | Agent cannot run/verify on both devices | 5 (+3 tool repos) | H | Xcode agents (iOS only), Android CLI (Android only), Claude Code simulator pane (iOS only), Spyglass (JVM preview only) | One verify loop: build, install, launch, screenshot on iOS Simulator + Android emulator, feed results back. This is already in the product's device preview; make it agent-callable. |
| 3 | iOS side blind spot for KMP (Swift/Kotlin boundary, iOS build loop, Swift export API quality) | 7 | H | Xcode AI (no context), Android Studio, Junie | Understand the Swift consumer of shared Kotlin: surface the framework API Swift sees, run iOS tests on simulator, diagnose link/heap failures from the `kmp-ios-build` class of errors. |
| 4 | Gradle failures and slow loops | 6 | H | Junie, Gemini, any agent in a Linux sandbox | Teach the agent to drive Gradle safely (build scans, `--continue`, targeted tasks), protect `build.gradle.kts` with diff approval, cache dependency sources like ksrc does. |
| 5 | Cost / rate-limit surprises | 6 | M-H | Junie (credits), Gemini tiers, Claude weekly caps | Visible per-task cost and budget guard; model routing by task (Kotlin Benchmark shows cheap setups reach 69.7%). BYO key. Pricing in USD with a pt-BR plan [UNVERIFIED demand]. |
| 6 | Context limits on large projects | 4 | M-H | Gemini (4 MB, one-file conventions), Xcode | Pinned files + rules default (owner decision). Measure vs whole-repo reading; keep the code view read-only on demand. |
| 7 | IDE lock-in and Android Studio/Xcode switching | 5 | M | Xcode agents, Android Studio Gemini | Agent app outside both IDEs, which opens Xcode or Android Studio only when needed. Weakening for Android as Studio adds BYOA. |
| 8 | Privacy / company code policy | 3 | M (H for regulated companies) | Gemini free tier (training), any cloud-only tool | Explicit local-first posture: per-project egress controls, no-training endpoints, local models option, audit log. LGPD angle [UNVERIFIED]. |
| 9 | Slowness / timeouts | 4 | M | Gemini agent, Xcode AI | Streaming UI, resumable runs, model fallback. Mostly table stakes, hard to differentiate. |
| 10 | Destructive edits / trust | 3 | M | Gemini agent, Junie | Per-hunk review, checkpoints, auto-snapshot before any agent run, protected-file list. |
| 11 | UI/UX friction in IDE-embedded chats | 3 | L | Android Studio tool window, Xcode | Native macOS UI with keyboard-first navigation and wide code view; low moat. |

## What would make it credibly better (from the evidence) [INFERENCE]

1. Win on 1 + 2 + 3 together: grounded KMP code, verified on both simulators, with iOS-side awareness. No incumbent covers all three; community patches exist for each separately, which suggests demand and also that incumbents will absorb single pieces (Android CLI previews, Xcode MCP, kdoc.jar).
2. Treat model choice as a commodity: Kotlin Benchmark top-5 spans $0.35 to $3.13 per task at 69.7-75.3%. Differentiation must be harness and tooling, not the model.
3. Validate before building more UI: run a 10-developer test on one KMP task set (add a feature touching shared code + both UIs) with Claude Code, Junie and the prototype; measure compile pass, device-verified pass and cost.
