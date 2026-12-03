# KMP market scan (a), Dec 2026

Access date for every URL: 2026-12-02. Tags: [INFERENCE], [UNVERIFIED]. No private paths.

## 1. Adoption numbers

| Metric | Value | Source |
|---|---|---|
| Developers with Kotlin experience | 8.1M worldwide (2025) | https://kotlinlang.org/state-of-kotlin-2026/ (FAQ: "8.1 million developers worldwide have Kotlin experience (2025)", from JetBrains State of Developer Ecosystem 2025) |
| Older, narrower figure | 2.5M "regularly write Kotlin" (older Foundation page) | https://kotlinlang.org/docs/kotlin-foundation.html ; JetBrains blog Nov 2025 https://blog.jetbrains.com/kotlin/2025/11/helping-decision-makers-say-yes-to-kotlin. The two numbers measure different things; cite both, never mix. |
| KMP share among cross-platform devs | 7% (2024) to 18% (2025) | https://kotlinlang.org/state-of-kotlin-2026/ |
| KMP in App Store top 10,000 | nearly tripled since early 2024; "added more top-10,000 apps than Flutter" in the past year | same page (JetBrains data, vendor claim) |
| KMP apps in stores | "twice as many ... as a year ago" (May 2026) | Márton Braun (JetBrains), 2026-05-26, https://deer.social/profile/did:plc:yvveaeqituzvtrq56jwbnes4/post/3mmr7gtri572i |
| Community libraries | 4,000+ | state-of-kotlin-2026 |
| Professional Android devs using Kotlin | 92% | KotlinConf'26 keynote recap, https://blog.jetbrains.com/kotlin/2026/05/kotlinconf26-keynote-highlights/ |
| Kotlin devs, org size | 26% solo, 24% small, 21% medium, 25% large (500+) | state-of-kotlin-2026 |
| Number of KMP developers | **Not published.** No source found. [INFERENCE] upper bound is far below 8.1M; do not multiply 18% by 8.1M (18% is a share of cross-platform devs, not of Kotlin devs). Validate: JetBrains DevEco 2025 raw tables. | n/a |

Other 18%-figure copies (LinkedIn, kotlinlang "ten reasons") repeat the same JetBrains number, so they are one source.

## 2. Announcements 2025-2026

- KotlinConf 2025 (May 2025): Compose Multiplatform for iOS reaches Stable; first experimental Swift export in Kotlin 2.2.20; new KMP IDE plugin. https://blog.jetbrains.com/kotlin/2025/05/kotlinconf-2025-language-features-ai-powered-development-and-kotlin-multiplatform/
- Google I/O 2025: "focus for Jetpack libraries and KMP is on sharing business logic across Android and iOS"; Android Studio KMP Shared Module template. https://android-developers.googleblog.com/2025/05/android-kotlin-multiplatform-google-io-kotlinconf-2025.html
- Google doc status line (live): "officially supported by Google for sharing business logic between Android and iOS". https://developer.android.com/kotlin/multiplatform
- KotlinConf 2026 (May 21-22, 2026, Munich), keynote recap https://blog.jetbrains.com/kotlin/2026/05/kotlinconf26-keynote-highlights/ :
  - Kotlin Toolchain: single entry point; Amper "now serving as the core part"; future: LSP integrations, AI skills, native dependency provisioning.
  - `kdoc.jar` Kotlin Documentation Model, "consumed by IDEs ... and AI agents".
  - Kotlin Language Server promoted to Alpha; official Kotlin VS Code extension on the Visual Studio Marketplace.
  - Agent Client Protocol (ACP) co-led by JetBrains; Junie "now also includes dedicated Android support"; JetBrains Air multi-agent environment; "Claude is now native in IntelliJ IDEA and Android Studio"; Claude Code plugin that uses the official Kotlin LSP.
  - Google Workspace adopting KMP (keynote video description, https://www.youtube.com/watch?v=MmwBJbzWbV0).
- KMP top-10 list by Márton Braun, 2026-05-26 (same Bluesky thread): KMP IDE plugin on every OS (IntelliJ and Android Studio, AGP 9 support in IntelliJ 2026.1.2); new default project structure (kmp.new); Swift export Alpha in Kotlin 2.4 with suspend and Flow; Navigation 3 stable; real Liquid Glass components combinable with Compose; Compose Hot Reload stable (desktop only); Compose for Web Beta.
- Compose Multiplatform 1.13.0 released 2026-12-01. https://github.com/JetBrains/compose-multiplatform/releases/tag/v1.13.0
- Google I/O 2026 (May 19, 2026) Android recap lists Android CLI stable ("any AI agent, including Claude Code, Codex, or Antigravity"), Android Bench LLM leaderboard, AI Studio native Android apps with embedded emulator. The fetched text had **no KMP mention** [UNVERIFIED that the full blog is silent; text was fetched truncated]. https://android-developers.googleblog.com/2026/05/17-things-android-developers-google-io.html
- Android Studio BYOA: "Build your way: Use any AI agent of your choice in Android Studio", 2026-09-24. https://android-developers.googleblog.com/2026/09/build-your-way-use-any-ai-agent-in-android-studio.html
- Third-party status tables (secondary): Swift export Alpha, Kotlin 2.4.0 on 2026-06-03, 2.4.20 on 2026-09-07 adds sealed classes. https://pegotec.net/kotlin-multiplatform-2027-outlook

## 3. Status of the pieces a KMP agent depends on

| Piece | Status (Dec 2026) | Evidence |
|---|---|---|
| Kotlin Multiplatform | Stable since Nov 2023 | state-of-kotlin-2026 |
| Compose Multiplatform iOS | Stable since May 2025 | state-of-kotlin-2026; KotlinConf 2025 blog |
| Compose Multiplatform Web | Beta | Braun thread |
| Swift export | Alpha (Kotlin 2.4); default ObjC framework still the norm | Braun thread; r/Kotlin thread below |
| KMP IDE plugin | IntelliJ + Android Studio, all OSes | Braun thread; https://plugins.jetbrains.com/plugin/14936-kotlin-multiplatform |
| Amper / Kotlin Toolchain | Usable now for JVM + multiplatform builds | KotlinConf'26 recap |
| kotlin-lsp | Alpha; releases on GitHub | https://github.com/Kotlin/kotlin-lsp/releases |
| Android CLI | Stable; lets any agent do Android tasks, render Compose previews | Google I/O 2026 recap |
| Xcode agents | Xcode 26.3 integrates Claude Agent and Codex via MCP (Feb 2026) | https://infoq.com/news/2026/02/xcode-26-3-agentic-coding |
| Claude Code iOS Simulator pane | exists in Claude Code Desktop | https://code.claude.com/docs/en/desktop-ios-simulator |

[INFERENCE] The incumbents are converging on "bring your own agent" (ACP, Android Studio BYOA, Xcode MCP). A new agent app cannot win on "supports Claude/Codex". It has to win on KMP-specific grounding and cross-platform run/verify.

## 4. Named production users

From the official overview https://kotlinlang.org/docs/multiplatform/kmp-overview.html: Google, Duolingo, Forbes, Philips, McDonald's, Bolt, H&M, Baidu, Kuaishou, Bilibili. From state-of-kotlin-2026: Booking.com, Duolingo ("the more that we use Kotlin Multiplatform internally, the more we find ourselves speeding up in terms of shipping"), Sony (KMP + CMP companion app for headphones). Netflix is claimed on third-party pages only [UNVERIFIED primary].

## 5. AI-for-Kotlin data (JetBrains State of Kotlin and AI Survey 2026, via state-of-kotlin-2026)

- Validation of AI-generated Kotlin: 88% review manually, 75% run the code, 66% run or write tests, 21% check docs, 0.3% no validation. Meaning: running and verifying is already the dominant workflow; an agent that cannot run is half a tool.
- Kotlin Benchmark (public, real OSS issues): Claude Code + Opus 5.5 high 75.3% at $0.84/task; Claude Code + Fable 5.1 73.7% at $2.64; Codex + GPT 6 Astra 70.7% at $3.13; Codex + GPT 6.1 Sol 70% at $0.55; Junie (Opus 5.5 + GPT 6 Luna, eco) 69.7% at $0.35. Vendor-run benchmark (JetBrains owns Junie), JVM-style tasks; not KMP/iOS-specific [INFERENCE].

## 6. Brazil / LatAm [thin evidence]

- Brazil has about 530K software developers (an X post quoting a country ranking; low quality, https://x.com/TheDataHubX/status/2062819979129692346). Global base: 47M+ (SlashData, May 2025, https://www.slashdata.co/post/global-developer-population-trends-2025-how-many-developers-are-there).
- 6,085 Brazilian app developers active on Google Play (42matters, https://42matters.com/brazil-app-market-statistics).
- Pay: senior mobile devs in Brazil working for US firms: median $63,000/year, range $53-74K (Revelo placements, https://revelo.com/salaries/mobile-developer-salary-brazil). Local senior: BRL 9,450-15,000/month (https://entrevia.app/en/salaries/mobile-developer-salary-brazil, aggregator).
- Willingness to pay USD vs BRL: **no direct data found.** [INFERENCE] USD card billing is normal for dev tools in Brazil (all incumbents bill in USD), but price sensitivity is higher than in the US: Junie and Claude plan complaints (pains.md) come from global users, none Brazilian. Validate with a pricing survey in pt-BR dev communities. No KMP-specific Brazilian population figure found [UNVERIFIED].

## 7. Jobs-to-be-done of a KMP developer: where time goes

No survey I found gives a time-share breakdown [UNVERIFIED]. Evidence of friction by job:

| Job | Evidence |
|---|---|
| Gradle sync/build, dependency setup | JetBrains roadmap Aug 2025: "Build speed remains a common Kotlin/Native concern"; plan for a "compatibility matrix to clarify which IDE, Gradle plugin, and library versions work well together" and "Making Gradle build configurations more beginner friendly" (https://blog.jetbrains.com/kotlin/2025/08/kmp-roadmap-aug-2025/). Slack thread, 2025-07-03: team with ~270 shared modules asking about release build times (https://slack-chats.kotlinlang.org/t/29214820/hi-all-i-was-wondering-what-are-your-usual-build-times-for-k). |
| iOS build via Xcode, edit-run loop | Kaan Biryol benchmark reproduced by John O'Reilly, 2026-10-03: 3.19s Swift vs 10.36s KMP in the reported case, gap grows with module size (https://johnoreilly.dev/posts/kmp-ios-build-times/). Roadmap 2025: the "joy of coding on iOS" priority (secondary summary https://besthub.dev/articles/how-we-turned-kotlin-native-on-ios-into-a-first-class-development-experience-ffbbba171961). |
| Swift interop | r/Kotlin "KMP iOS DevX" (about Dec 2025): "Swift export is not going to produce a nice api by default ... use something like SKIE". https://reddit.com/r/Kotlin/comments/1pfxp8z/kmp_ios_devx |
| expect/actual, platform classes | same thread: wrapping an iOS mDNS object needed a platform-specific wrapper around `Any`; "took me a while to wrap my head around". |
| Debugging iOS side | Secondary: Kotlin debugging in Xcode needs Touchlab's plugin or the KMP IDE plugin (https://besthub.dev/articles/kotlin-multiplatform-on-ios-real-world-practices-and-key-challenges-4c0bb4d19a7c). Same thread: iOS unit tests run only on simulator, all tests in one binary. |
| iOS team friction | Aetherius, 2026-05-18, "KMP Promised Faster Delivery. So Why Is Your iOS Team the Bottleneck?" https://aetherius-solutions.com/blog-posts/ios-developers-kotlin-multiplatform (vendor blog) |
| UI parity Android vs iOS | JetBrains pitches Liquid Glass interop and CMP iOS rendering (Braun thread). Parity checks need both simulators; Spyglass-style tools render only the JVM target (r/Kotlin, see pains.md). |
| CI/release | kmp-skills-by-filip `kmp-ios-build` skill lists "a CI archive runs out of heap in the Kotlin framework" and test-binary link failures as recurring traps (https://github.com/filippkowalski/kmp-skills-by-filip/blob/main/skills/kmp-ios-build/SKILL.md). Community-written skill repos exist because incumbents lack this knowledge (see pains.md). |

## 8. Implications [INFERENCE]

1. Market is growing and mainstream (18% share, big-name adopters), but the absolute KMP population is small and unmeasured. Size the beachhead as Android devs adding iOS, plus teams already on KMP; do not size it as 8.1M.
2. JetBrains is shipping AI-for-Kotlin plumbing (kdoc.jar, LSP, Toolchain AI skills, ACP). Google ships Android CLI. Both are agent-agnostic infrastructure. A third-party agent app can consume these instead of competing with them.
3. Nobody covers the iOS half for KMP: Android CLI is Android-only, Xcode MCP is Swift-first, Junie/Gemini live in JetBrains/Android Studio.
