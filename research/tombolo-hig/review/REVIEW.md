# REVIEW (stage C, run 1)

Reviewer: independent; VERIFY-HIG.md was not used as evidence. My outputs: review/run-1/ (gates-c.log, citecheck.txt, shots/, shots-x/, interact/, interact-ptbr/, probe1.py, labels.json, narrow-*.png).

## Verdict: CHANGES

0 blockers, 4 majors, 8 minors. The P0 work is solid and every gate is green on my re-run. The majors are: P1 items that were not built (stopped for weekly quota, against Luisa's "esqueça o limite do claude"), Run is not prominent although C13 says so, citecheck fails, and section 9 does not account for each recommendation.

## Gates (my own run, review/run-1/gates-c.log, RESULT GREEN)

- 1 build twice: zero diff. 2 contrast: 10 themes 1,340 pairs, 2 system appearances 324 pairs, 0 fails (contrast.py thresholds unchanged versus main; only additions). 3 lint: no output.
- 4 shots: 16 configs, 0 failures, 0 console errors. My extra 6 configs (pt-BR dark 1440, pt-BR tokyo-night dark, pt-BR light 390, en dark 390, en nord 390, pt-BR github-light 1440): 0 failures, 0 console errors (review/run-1/shots-x.txt).
- 5 interact en studio-light 162/162, pt-BR studio-dark 161/161. The 91 check names from the baseline log that differ now are the F3 menu triggers renamed after theme, language and demo left the toolbar; the new run covers all 9 menu-bar titles and the remaining triggers with mouse, Enter, Space and ArrowDown. No check weakened except C13 (D2).
- 6 emulation shots 9 configs: 0 failures. Measured myself (computed styles): reduced transparency and increase contrast make toolbar and sidebar opaque (backdrop-filter none; increase contrast also darkens the separator 189 to 102); forced colours gives white/black with a visible selection.
- 7 docs: zero diff twice. git status clean after my run.
- Privacy greps tracked and untracked: 0 and 0.
- Scope: branch hig-macos, 11 commits above main; main = 07148f0; changed paths all inside apps/macos/mockup/**, docs/**, README.md; nothing outside scope. `ls-remote` is not empty, see D9.

## Defects

### D1 (major) C13: Run is not prominent; the check passes vacuously
Evidence: computed style of #runBtn in en studio-light 1440 is background rgb(240,240,242) on a toolbar of rgb(232,232,234), border grey, text ink; the caret half is the same. Nothing in #top is accent-filled (probe in this review; shot review/run-1/shots/en-studio-light-1440.png, and the dark one). Commit 63cefcd only quieted the sidebar and inspector toggles; .runb CSS is identical to main. The check "C13 Run is the only accent-filled toolbar control" (tools/interact.py:410) only tests that Run's background is not transparent and that no other toolbar button shares it, so it passes with a grey button. HIG toolbars:91 says one `.prominent` tinted primary action on the trailing side. HANDOFF and report section 9 claim "Rodar é o único botão em destaque", which is false. Vision on the dark and light shots also reads Run as secondary.
Fix: give `#top .runb` (system frame) the accent fill with `--sys-on-accent` text (contrast-gated) and keep the caret part consistent; change the check to assert the computed fill equals --sys-accent and that no other toolbar control has it; keep the Theme colours frame as is. Add Send to the same rule (accent only with text) so two accents are not shown at once, or record the choice.

### D2 (major) P1 items of DESIGN-HIG.md not built
HANDOFF-HIG "Open items" and PROGRESS step 2b say C14 to C34 are open apart from C13; the stop reason was weekly quota at 92 percent, which contradicts COMMON ("esqueça o limite do claude", do not cut work short to save usage). My probes confirm:
- C15 hard scroll edge: no scroll-edge rule in styles.css; first view still shows the run card cut under the conversation header (shot en-studio-light-1440.png, vision lists it as the first clipped element).
- C17 narrow window: at 960 and 800 px the inspector just disappears (`display:none`), no minimum window note, no sidebar collapse until 600 (review/run-1/narrow-*.png).
- C19 SF Symbol map in code and labels, C20 system focus halo and arrow keys inside groups, C21 presentation roles (sheet, popover, alert, panel), C24 critical state in the toolbar subtitle, C27 errors that stay: no evidence of any of them in src (grep for sheet, alertdialog, subtitle error states finds nothing); none has an interact check.
- C22 Open Project and Open Recent: menu item exists but is inert (hig.js:84, no run handler), no folder drop.
- C23 Open in New Window: no menu item, no `#t=` handling in src.
- C26 context meter as capacity: status bar still shows "14k" (shot), not "14k of 200k".
- C29 touch: at 390 px the search button #cmdk is 32x32 (probe), under the 44 px rule; there is no `pointer: coarse` rule in src.
- C34 pop-up buttons and budget stepper: only "already menus; check", no check.
Severity: P1 missing is major by the stage rule.
Expected fix: build C15, C17, C19 to C24, C26, C27, C29 and the C22/C23 parts the mockup can do, each with an interact check; the remaining P2 (C35 to C42, except native-only C37, C39) follows.

### D3 (major) citecheck fails the Standard floor
`python3 ~/.hermes/skills/research/thought42/scripts/citecheck.py report/RELATORIO-HIG.md --min-sources 20 --min-domains 10` prints `FAIL claims=264 cited=242 uncited=22 sources_cited=132/132 domains=12` (review/run-1/citecheck.txt). All 22 uncited claims are in section 9 (lines 354 to 375), which stage B wrote without citations. Source floor itself is met (132 sources, 12 domains).
Fix: cite the HIG rule next to each applied item (the same ids used in section 4), or mark the pure project-status lines with the nocite marker like the table captions; re-run until `PASS`.

### D4 (major) Section 9 does not close each recommendation
Section 9 lists P0 as applied and R13, then says "Em aberto" for R14 to R34 and R35 to R42 with the reason "cota semanal". The required states are applied, native only, or out of scope with a reason; "quota" is none of them. Also R35, R36, R40, R41-for-buttons, R42 and R38 (DESIGN-HIG C38 builds Full Screen in the mockup, report section 4 says native only) disagree between the three documents. 
Fix: after D2, replace section 9 with a table R01 to R42: status (applied with commit and check name, native only, out of scope) and reason; align R38 and R37 labels between DESIGN-HIG and section 4; fix the sentence "32 dos 34 itens P0 e P1 cabem no mockup, e só R30 e R31 dependem do nativo" if the table changes.

### D5 (minor) M2 of review 3 is only half fixed
The rail label is gone, but the star icon in js/cards.js:134 still has aria-label "favorite" / "not favorite" hard-coded; they stay English in pt-BR, es and zh-CN (review/run-1/labels.json). Fix: two i18n keys in the four languages.

### D6 (minor) F3 quick theme and language menus are gone at 390 px
At 390 px there is no menu bar and no theme or language trigger (probe: menus = target, chat, msg, model, perm, branch); they are reachable only through Settings. On desktop they live in View and Demo, which counts as a real menu. F3 asks for quick menus; at 390 the F-item is only met through Settings.
Fix: a Language and a Theme entry in the 390 overflow menu, or note the decision to Luisa.

### D7 (minor) First view is still a cut transcript
In the default state the transcript is scrolled to the end, so the phone card and the timing labels start under the header (all four 1440 shots). Known and listed as open by B, but the README prints avoid it by scrolling; the live default does not. Same as v3.1 plus 32 px. Fix with D2 (C15) or start the demo scrolled to the top of the last turn.

### D8 (minor) Report dates and counts
Section 9 says "Etapa B, em 4 de dezembro de 2026"; the commits are 2026-12-03. Section 1 list of menus omits Demo while section 9 includes it.

### D9 (minor) "Nada foi publicado" is not exact
`git ls-remote --heads origin` lists refs/heads/hig-macos (= 07148f0, same as main, no hig: commit), refs/heads/backup/hig-macos-wip (c1fd910, WIP snapshot) and refs/heads/backup/tombolo-hig (research folder). STATUS.md lines 28 to 30 record that Luisa asked for these backup pushes, so this is authorized and I do not count it as a scope breach; main is untouched and no hig: commit was published. But the report section 9 and HANDOFF-HIG say "nada foi publicado". Fix: say "nenhum commit hig: na main; backups no GitHub a pedido (branches backup/...)".

### D10 (minor) C13 evidence and Send
By default Send (composer) looks disabled (dim text and border, vision on dark and pt-BR shots) while the empty composer is the normal state; fine as native behaviour, but with D1 the window has no accent action at all in the first view. Resolve together with D1.

### D11 (minor) Long dash in a published page
docs/report.html has 13 U+2014 characters. They come from main (same count there), not from this branch, and are not in mockup UI copy, i18n, report or DESIGN-HIG (0). Noted only because the rule says no long dash in the docs; fix in the next docs pass.

### D12 (minor) Look notes (vision, not blocking)
- Toolbar subtitle repeats the chat title shown again in the conversation header (en and pt-BR 1440).
- The selected chat row is an unemphasized grey in the default state (list not focused, C11). Correct per the HIG, but the first screenshot has no accent anywhere except small icons; the only strong signal is the "Waiting for approval" orange.
- Untranslated "skills run-both" label in pt-BR is a skill name (acceptable as a code name).

## F1 to F10 (checked as <U>/C-review.md describes, with real input over CDP)

No regression. F1 contrast: contrast.py 0 fails plus audit 0 miss in all shots. F2 spacing: offScale 0, rows<32 0, pad<16 0, sec<24 0 in all 22 configs. F3 menus: 160 checks by mouse, Enter, Space, ArrowDown, Esc returns focus. F4 reasoning hidden and persisted: 8 checks. F5 no avatars: 4. F6 column drag with real mouse events, reload, double-click reset, keys: 12. F7 inspector tabs: 22. F8 Agent: 10. F9 Bots: 14. F10 search and Cmd/Ctrl+K: 14. All pass in en and pt-BR.

## P0 (C01 to C12, C14 toolbar, C16, C18, C28, C32, C33, C41): present and working

Evidence: interact checks C01 to C12, C14, C16 to C18 (menu bar by mouse and ArrowRight, Esc returns focus; Cmd+, opens the Settings window; Ctrl+Cmd+S, Opt+Cmd+I, Cmd+1/2/3 by real key events; right-click and Shift+F10 context menus; Cmd+Z undo with toast; arrow pointer on every control: 0 exceptions). My probes: #top and #side have `backdrop-filter: blur(24px) saturate(1.8)` and rgba 0.92 tint; no #rail; sidebar 280 px; Run split and search button in the toolbar. No P0 defect found.

## The 7 minors of REVIEW-3

M1 fixed (contrast gate, 5:1 in tokyo-night and nord). M2 half fixed (D5). M3 fixed: docs/assets/mockup-light-en.png shows the chat from its start and the Android live view card whole (vision). M4 fixed (.lnk:hover tint). M5 fixed: no #101217 in index.html outside the brand SVG; traffic lights tokenised. M6 explained: the rail is gone; panels separate by the material and the separator. M7 fixed: status dot has a label and tooltip (interact).

## Report

Spot check of 10 citations against corpus/md or the live page, all support the claim: [22] keyboards:69 (Command-Comma opens settings); [7] toolbars:51 (title under 15 characters) and :91 (one prominent primary, trailing); [16] sidebars:31 (two levels); [45] settings:47 (no settings button in the toolbar); [20] menus:21 (title-style capitalization); [8] materials:15 and 17 (Liquid Glass not in the content layer); [21] context-menus:25 (one submenu level); [6] dock-menus:5; [126] MacRumors (opacity change, edge-to-edge sidebars, transparency slider); [128] The Crit (contrast as low as 1.5:1, wallpaper-dependent). No long dash in the report (0). pt-BR accents: no unaccented words found in the report or pt-BR.json; the four UI languages have the same 836 keys. citecheck and section 9 fail, see D3 and D4.

## Look (vision, 1440 and 390, pt-BR and en, light and dark system, themes studio, tokyo-night, nord, github-light)

Against shots/before: the menu bar, one sidebar with area switcher, title and subtitle, borderless symbol buttons, neutral system chrome with themed content, and the dark system appearance are real improvements and read as a Mac window. Against the critique rubric: hierarchy in the toolbar is weak because nothing is the primary action (D1); contrast and spacing pass the gates; the right inspector still has nine identical orange dots; the 390 layout keeps small icon-only controls (C29). Chrome stays system-neutral in tokyo-night dark (menu bar and toolbar neutral; the content takes the theme).

## Expected before the next review

D1 and D2 (build, with checks), then D3 and D4 (report), then the minors.
