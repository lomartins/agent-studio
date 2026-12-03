## 4. Visual teardown (51 official screenshots)

### 4.1 Method and limits

- **Sources**: 51 images from vendor docs, product pages, newsroom posts and project READMEs, downloaded 2026-12-02. 21 in batch b1 (IDE-native tools), 30 in b2 (agent desktops, companions, chat apps). Per-image page URL and image URL: `shots/raw/index-b1.json`, `shots/raw/index-b2.json`; full table in Appendix B. Four Coucou images come from the project's own repo docs (`docs/media`, `design/captures`).
- **Vision pass**: one model pass per image on 2026-12-02, recorded in `teardown/notes-b1.md` and `teardown/notes-b2.md` (what is visible in the pixels, plus copy/avoid judgement). Contact sheets and full-size raw files stay out of the repo (size, copyright); reduced copies are in `shots/web/`. Annotated figures were drawn after a second, region-level check of each box.
- **Limits**: (1) marketing images, not runs: data is staged, states are curated, no latency or error paths are visible. (2) Crops and composites (`gemini-android-studio-6.webp`, `claude-desktop-1.webp`). (3) Counts of "0 of 51" mean absent from this sample, not absent from the product. (4) Internal inconsistencies seen in staged data, e.g. `jetbrains-ai-junie-7.png` card says "5 files changed" and lists 3, with totals that differ from the activity line. (5) The b1 index captions for `jetbrains-ai-junie-1/2/3.png` and `xcode-intelligence-2.jpg` did not match the pixels; they were corrected on 2026-12-02 after an OCR pass (tesseract 5.5.4) and a region-level vision check. This section follows the pixels. (6) Single-viewer judgement; no user test.

### 4.2 Eight cross-cutting findings

Figures are annotated copies (pink boxes, numbered); reduced originals in `shots/web/`.

1. **Review has converged.** "N files changed +A -D" card with Undo/Review in the thread, step-through or PR-style diff in a side pane. Evidence: `codex-2.webp`, `codex-3.webp`, `cursor-2.png`, `cursor-4.png`, `conductor-1.webp`, `claude-desktop-1.webp`, `xcode-intelligence-4.png`, `jetbrains-ai-junie-7.png`, `gemini-android-studio-1.png`. Table stakes, not a differentiator. Approval scope is the weak point: Auto-Approve has no visible scope.
   ![Proposed-change card with Accept, Reject, Auto-Approve](shots/annotated/fig-6-gemini-accept.jpg)
2. **Preview-next-to-thread is the new frontier, web only.** Codex in-app browser with comment-on-preview (`codex-2.webp`), Open WebUI artifact pane (`owui-1.png`), Cursor demo screenshot in the summary (`cursor-3.png`). Mobile exists per platform only: Xcode SwiftUI canvas (`xcode-intelligence-2.jpg`), Android Studio. No screenshot shows Android and iOS together.
   ![Codex preview pane and Commenting mode](shots/annotated/fig-2-codex-preview.jpg)
   ![Xcode chat beside SwiftUI canvas](shots/annotated/fig-8-xcode-canvas.jpg)
3. **Run surfaces are terminals.** Conductor "Run" pane is empty with "Start Dev" (`conductor-1.webp`, `conductor-2.webp`); Cline shows "Command Output" (`cline-1.png`). None shows an app running on a device as the run result.
   ![Conductor empty Run pane and Ready to merge header](shots/annotated/fig-3-conductor-run.jpg)
4. **Money is invisible before the run.** 0 of 51 screenshots show currency per turn or run; an OCR pass (tesseract 5.5.4) over all 51 agrees, and its only currency strings are app content (`codex-2.webp`, `owui-1.png`). Closest: Kiro "Est. Credits Used: 1.65" (`kiro-1.png`), JetBrains "AI Usage" ring (`jetbrains-ai-junie-7.png`), Android Studio context counter "72.3K / 1M" (`gemini-android-studio-6.webp`), Cline "Usage-Billing" label without amount (`cline-1.png`). Outside the sample, Cline's task header adds up a task's API cost as it runs (https://github.com/cline/cline/issues/8771, accessed 2026-12-02), so the open gap is an estimate before the run and a visible dollar budget for it.
   ![Kiro credits footer](shots/annotated/fig-1-kiro-credits.jpg)
   ![Android Studio context counter and Keep All / Revert All](shots/annotated/fig-7-gemini-context.jpg)
5. **Rules are mostly invisible.** Only Kiro shows "Applied steering files" (`kiro-1.png`); JetBrains shows attachment counts without saying read/edited/referenced (`jetbrains-ai-junie-3.png`). No product shows which rule changed the agent's behaviour.
6. **Approvals: best = exact command plus key hints; worst = unscoped.** Best: `coucou-4.png`, `warp-1.png`. Weakest: "always allow" with no scope next to a deploy command (`coucou-4.png`); "Continue wants to read the current file" without a path (`continue-1.png`). No product shows a scoped always-allow ("this command in this repo").
   ![Coucou approval card](shots/annotated/fig-4-coucou-approval.jpg)
7. **Session supervision is table stakes for parallel agents.** Status per session ("Input required", "Waiting for approval", "Running 2"): `jetbrains-ai-junie-7.png`, `windsurf-1.png`, `conductor-1.webp`, `codex-1.webp`, `gemini-android-studio-2.png` (only "Active").
   ![Air-style session list](shots/annotated/fig-5-air-sessions.jpg)
8. **Legibility is a common weakness.** Tiny low-contrast metadata in `codex-1.webp`, `cursor-4.png`, `conductor-1.webp`, `jetbrains-ai-junie-7.png`, `zed-3.webp`. High-contrast density is an achievable visual differentiator [INFERENCE: not tested with users].

b1 addendum (agent hosting): ACP/MCP hosting exists in all three IDE families: JetBrains (`jetbrains-ai-junie-2.png`), Xcode 27 (`xcode-intelligence-5.png`, `xcode-intelligence-6.png`), Android Studio BYOK providers (`gemini-android-studio-5.png`), plus Zed (`zed-1.webp`). "Bring your own agent" alone does not differentiate.
![Zed ACP registry](shots/annotated/fig-9-zed-acp.jpg)
![Cursor summary with demo screenshot and Testing checklist](shots/annotated/fig-10-cursor-summary.jpg)

### 4.3 Key screens

| product | file | what it shows | copy | avoid |
|---|---|---|---|---|
| Gemini in Android Studio | `gemini-android-studio-1.png` | Proposed-change card, -0/+19 diff, Accept/Reject/Auto-Approve, blocking banner with Stop | Blocking banner naming what it waits for | ~10-line diff viewport, no line numbers, Auto-Approve scope hidden |
| | `gemini-android-studio-6.webp` | Changes (2 files) Keep All/Revert All, "Gemini 3.7 Flash", "72.3K / 1M" | Per-file +N, counter near composer | All-or-nothing revert, unexplained counter |
| | `gemini-android-studio-7.png` | Settings: Agent Permissions, Shell Sandbox, Fast/Thinking model roles with "used for" captions | Role-based model assignment | n/a |
| JetBrains / Air | `jetbrains-ai-junie-7.png` | Sessions by project/branch, status glyph, "Input required", AI Usage ring, "5 files changed . Since last turn" | Best parallel-agent supervision | Tiny metadata; card count mismatch; cryptic "6.1 Sol Medium" |
| | `jetbrains-ai-junie-2.png` | Agent picker: Chat, Junie, Claude Agent, Codex, Copilot, "Install From ACP Registry..." | One picker for agents | Modes and providers mixed; no auth/cost per agent |
| | `jetbrains-ai-junie-6.png` | Junie CLI review: findings as risk + verification, "Accept all ctrl+a / Accept selected ctrl+s" | Findings with path:line and shortcuts | No explicit Reject, no severity |
| Xcode 27 | `xcode-intelligence-4.png` | Conversation window: sidebar, transcript ("18s . 1 file edited"), artifacts diff pane | Three togglable panes; per-turn footer | n/a |
| | `xcode-intelligence-2.jpg` | Chat left, editor, SwiftUI canvas right ("Message Codex") | Cause and effect visible together | Narrow chat; iOS only |
| | `xcode-intelligence-6.png` | "Add an ACP Agent" sheet: name, executable, interpreter | Plain 3-field setup | No browse, env/args or connection test |
| Copilot for Xcode | `github-copilot-1.png` | Agent chat with named tools, `get_errors` self-check, floating Diff View | Named tools build trust | Floating diff over the work; bare "Done" |
| Alex Sidebar | `alex-sidebar-2.png` | "Restore Checkpoint" per user turn, bordered tool cards, "Cmd-Backspace stop" | Checkpoint per turn | Faint restore control; no composer while running |
| | `alex-sidebar-1.png` | OpenRouter key, custom models, "Test Model", capability flags | Test Model button | Copy says no localhost, example is localhost |
| Amper | `kmp-tooling-1.png` | Hover diagnostic with template provenance and valid values | Error provenance + valid values | Not a KMP target demo |
| Claude Code | `claude-desktop-1.webp` | Tool log, "Queue another message...", "Ask before editing" chip | Queue while running | No visible approve on Write |
| | `claude-desktop-2.webp` | Repo + branch picked before the run | Repo/branch up front | Dropdown hides sessions |
| Codex | `codex-2.webp` | Thread + in-app browser, "Commenting", "2 files changed +32 -3" Undo | Comment on rendered preview | No cost |
| | `codex-1.webp` | Strip: permissions, model, effort, "Work locally", branch | All run settings in one strip | Tiny low-contrast text |
| | `codex-3.webp` | IDE "Codex Diff", "Edited 3 files" Undo/Review | Screenshots as artifacts | No cost/time |
| Cursor | `cursor-3.png` | Summary with demo screenshot, Testing checklist, "Create PR" | Result = evidence + one action | Web-only evidence |
| | `cursor-4.png` | PR bar, "21 Files Changed +6234 -1008", Squash & Merge | PR state above diff | No cost/time |
| Conductor | `conductor-1.webp` | "Ready to merge" + Merge, Checks tab, empty Run pane "Start Dev ⌘R" | Merge-readiness header; run pane per workspace | Run pane is a terminal |
| Coucou | `coucou-4.png` | Approval: command chip, Refuser [N] / Toujours autoriser / Autoriser [Y] | Exact command + key hints | Unscoped always-allow |
| | `coucou-3.png` | Notch checklist Read/Edit/Bash/Done + live diff | Progress + diff together | No stop/approve |
| Zed | `zed-1.webp` | ACP registry cards with version, ID, Install | Registry as list | No trust/permission info |
| | `zed-3.webp` | Searchable model picker, "Configure" | n/a | No price/context hints |
| Kiro | `kiro-1.png` | "Applied steering files", "Est. Credits Used: 1.65  Elapsed Time: 2m 4s" | Spend and rules per turn | Credits are not currency |
| Devin Desktop | `windsurf-1.png` | Sessions board: "Waiting for approval", "Working..." | Board grouped by status | Unexplained dot colours |
| Warp | `warp-1.png` | Diff card: Cancel ^C, Refine R, Edit E, Apply Changes ↵ | "Refine" as first-class action | n/a |
| Continue | `continue-1.png` | "Continue wants to read the current file" | n/a | No tool or path named |
| Cline | `cline-1.png` | "Worked for 6s and made 2 tool calls", billing/model/effort | Turn summary line | No amount shown |
| Paperclip | `paperclip-2.png` | MCP gateway "Who can use it" | Plain-language access rule | Tool counts inconsistent (15 vs 10) |

Remaining files (`cline-2`, `coucou-1/2`, `continue-2`, `cursor-1/2`, `librechat-1`, `openbot-1`, `owui-1`, `paperclip-1`, `conductor-2`, `zed-2`, `gemini-android-studio-2/3/5`, `jetbrains-ai-junie-1/3/4`, `xcode-intelligence-3/5`) are described in Appendix B and the notes files.

### 4.4 What agent-studio copies

- Changed-files card with +/- and Undo/Review per turn, scoped "since last turn" (`jetbrains-ai-junie-7.png`, `codex-2.webp`).
- Exact command plus key hints on approvals (`coucou-4.png`, `warp-1.png`); named tools in the transcript (`github-copilot-1.png`).
- Merge/ready header and per-workspace run pane (`conductor-1.webp`); status per session (`jetbrains-ai-junie-7.png`, `windsurf-1.png`).
- Preview beside the thread with tap-to-comment, mapped to Android and iOS device frames (`codex-2.webp`) [INFERENCE: feasibility measured in `runtime/`, not here].
- Result as evidence: device screenshot plus test list plus one action (`cursor-3.png`).
- Spend and applied-rules footer per turn, in currency (`kiro-1.png`).
- Checkpoint per user turn (`alex-sidebar-2.png`); role-based model assignment (`gemini-android-studio-7.png`); Test Model button (`alex-sidebar-1.png`).

### 4.5 What agent-studio avoids

- Unscoped "always allow" (`coucou-4.png`); permission text without the path (`continue-1.png`); invisible Auto-Approve scope (`gemini-android-studio-1.png`).
- Floating diff windows over the work (`github-copilot-1.png`); popovers that hide the transcript (`gemini-android-studio-2.png`).
- Credits or counters without currency (`kiro-1.png`, `gemini-android-studio-6.webp`).
- Terminal-only run panes (`conductor-1.webp`); all-or-nothing revert (`gemini-android-studio-6.webp`).
- Tiny low-contrast metadata (`codex-1.webp`, `jetbrains-ai-junie-7.png`); three overlapping selectors for mode, autonomy and agent (`jetbrains-ai-junie-1.png`).
- Staged-looking inconsistencies in our own mockups: counts must match lists (`jetbrains-ai-junie-7.png`).
