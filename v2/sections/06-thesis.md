## 6. Product thesis

**One line.** The KMP change you can trust: grounded in your versions, verified on Android and iOS, reviewed by source
set, with the cost shown before you run it.

### 6.1 Who switches, from what, and why

| Today (Dec 2026) | What breaks for a KMP developer | What agent-studio offers instead |
|---|---|---|
| Android Studio + its agent (Gemini or BYOK, `gemini-android-studio-*`) | Verifies Android only; iOS is out of scope; agent proposes stale Compose and Gradle APIs (pains 1, 2) | Same agents via ACP or BYOK, plus iOS in the same run and a version index |
| Xcode 27 + Claude Agent or Codex (`xcode-intelligence-2/4/5`) | Swift-first; the shared Kotlin module is a binary framework to it; no Android | Kotlin-side change and the Swift-visible API delta in one review |
| Claude Code or Codex desktop (`claude-desktop-1`, `codex-2`) | General-purpose; preview is a browser or the iOS simulator; no KMP structure in review | Device evidence on both platforms; review grouped by source set |
| JetBrains IDE + Junie/Air (`jetbrains-ai-junie-7`) | Strongest overall; KMP plugin runs iOS targets, but agent-driven iOS verification is not documented (`market/index-b1.md`) | Narrower but complete loop outside the IDE, any agent |

The beachhead is Android developers who already ship or are adding an iOS target with KMP, on macOS. Their number is not
published; KMP is 18% of cross-platform developers in JetBrains' 2025 data and 8.1M developers have Kotlin experience,
but multiplying the two is wrong (`market/kmp-market.md` section 1).

### 6.2 Five pillars and how defensible each is

| Pillar | Evidence it matters | Who could copy it, and how fast [INFERENCE] |
|---|---|---|
| Verify on both platforms (Run plan, device frames, evidence cards) | Pains 2 and 3 (12 sources); no screenshot shows both platforms | JetBrains is closest (KMP plugin + ACP agents). Google and Apple have no reason to cover the other platform. Window: months, not years |
| Grounding in the project's versions | Pain 1 (9 sources); JetBrains ships kdoc.jar and kotlin-lsp, Google ships the Android CLI (`market/kmp-market.md`) | Anyone can consume the same plumbing; value is in packaging it per project, for any agent |
| Review by source set (expect/actual pairs, Swift-visible API delta) | Review UX is table stakes but file-based everywhere (section 4) | Cheap to copy; nobody has a reason to unless KMP is their focus |
| Cost before and after the run | 0 of 51 screenshots show money; credit pools confuse (pain 5, 6 sources) | Easy to copy; a trust signal more than a moat |
| Agent neutrality (BYOK harness + ACP host) | JetBrains, Zed and Xcode 27 already host ACP agents | Not unique; required so the developer keeps the agent and plan they pay for |

None of the five is a moat alone. The bet is focus: the only tool whose whole surface is the KMP change loop. If the
benchmark in section 11 does not show a clear gain in device-verified pass rate or time to a verified
change, the thesis fails and the project should stop or narrow to a plugin.

### 6.3 What we copy (table stakes) and what we avoid

Copy, with the source that does it best:
- Change card in the thread with "N files changed +A -D", Undo and Review (`codex-2.webp`, `codex-3.webp`,
  `jetbrains-ai-junie-7.png`); step-through review (`cursor-2.png` "Review Next File").
- Per-turn footer with duration and files edited (`xcode-intelligence-4.png` "18s . 1 file edited"; `cline-1.png`
  "Worked for 6s and made 2 tool calls"); add dollars, which none of them show.
- Session list with live status, including "Input required" (`jetbrains-ai-junie-7.png`), "Waiting for approval"
  (`windsurf-1.png`).
- Composer strip with permission mode, model, effort and branch in one row (`codex-1.webp`); "Queue another message"
  while running (`claude-desktop-1.webp`).
- Approval card with the exact command and keyboard hints (`coucou-4.png`, `warp-1.png`).
- Result summary that carries evidence and one action (`cursor-3.png`: screenshot, test checklist, Create PR).
- Model assignment by role with "used for" captions (`gemini-android-studio-7.png`); "Test Model" for custom
  endpoints (`alex-sidebar-1.png`); checkpoint per user turn (`alex-sidebar-2.png`).

Avoid:
- Tiny, low-contrast metadata (Codex, Cursor, Conductor, Air, Zed). Legible density is an achievable visual difference.
- Unscoped "always allow" next to a risky command (`coucou-4.png`); permission prompts that do not name the path
  (`continue-1.png`).
- Floating diff windows over the work (`github-copilot-1.png`); all-or-nothing Keep All/Revert All only
  (`gemini-android-studio-6.webp`).
- Run panes that are empty terminals (`conductor-1.webp`): the run result should be the app on the device.
- Usage shown as tokens or credits without currency (`gemini-android-studio-6.webp` "72.3K / 1M", `kiro-1.png`).

### 6.4 Owner requirements that stay fixed

From `PRODUCT.md` and the owner's mockup feedback: chat + agent + rules; no GenUI or code-playground menus; read-only
code view with Kotlin highlighting and KDoc quick-doc, no editor; files panel separate from the chat list; several
chats; settings for model, theme, language and mascot, persisted; device preview for iOS and Android; themes including
Dracula, Nord, One Dark, GitHub Dark and Light, Solarized Dark and Tokyo Night; an install flow; pt-BR by default with en
and es; the mascot Berilo (Beryl in English).
