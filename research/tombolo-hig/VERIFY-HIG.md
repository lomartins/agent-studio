# VERIFY-HIG (stage B)

Repo ~/research/agent-studio, branch hig-macos, 11 local commits only (nothing pushed, main untouched).
Mockup M = apps/macos/mockup. Stage dir T = ~/research/tombolo-hig. Design of record: T/DESIGN-HIG.md (change ids C01 to C42).

## Commits (git log main..hig-macos, oldest first)

| SHA | Slice |
|---|---|
| 7de8484 | System chrome tokens for light and dark appearance; contrast gate measures them (C18, C02) |
| 3b3f046 | macOS frame: menu bar, shortcuts, context menus, undo, Settings window, sidebar areas (C01 to C12, C14, C16, C32, C33) |
| 6121449 | Review-3 minors M1, M4, M5, M7 (plus M2 and M6 through the frame) |
| dc8d798 | Settings makes the main window inactive; Title Case in the English Demo menu; 37 new interact checks |
| 7968bbf | Vision pass 1: title aligns with the content column; Kotlin chip to the status bar; Settings window sizes to its pane |
| 033c958 | Docs rebuilt (mockup page with the macOS frame) |
| 7e55483 | Demo menu carries the quick language menu (F3); check added |
| eeea093 | Vision pass 2: phone Kotlin chip, Increase Contrast, forced colours, inactive window |
| 50f9a1a | Step 5: README prints retaken (Android live view card whole, M3); README caption |
| 63cefcd | P1 C13: Run is the only prominent toolbar item |
| 699a181 | Docs mockup page rebuilt after C13 |

## Gates (all green on the final tree, HEAD 699a181's sources; T/tools/gates-b.sh, log T/logs/gates-b.log)

| # | Gate | Result |
|---|---|---|
| 1 | build-mockup.py twice | zero diff on index.html |
| 2 | contrast.py | 10 themes, 1340 pairs; 2 system appearances, 324 pairs; 0 fails |
| 3 | lint-mockup.sh | no output |
| 4 | shots.py, 16 configs (the 8 baseline configs, 7 with dark or light system appearance, pt-BR 1180) | 0 audit failures, 0 console errors; T/shots/after/*.png, audit.json |
| 5 | interact.py en studio-light / pt-BR studio-dark | 162/162 and 161/161 (T/logs/gates-b.log; shots T/shots/after/interact, interact-ptbr) |
| 6 | Emulation shots, 9 configs: reduced transparency, increase contrast, forced colours, reduced motion, inactive, each light and dark where it matters | 0 failures, 0 console errors; T/shots/after/emu |
| 7 | build-docs.py twice | zero diff on docs/index.html and docs/mockup.html |
| P | Privacy grep (/home/, /tmp/x) tracked and untracked | 0 and 0 |

Baseline for comparison: shots/before (8 configs, 0 failures), interact 99/99 (T/logs/interact-before.log).

## Evidence per change (P0)

Each line names the interact check (prefix = change id) and the file that carries it.

- C01 frame in system material: `C01 C18 system dark`, `C01 the appearance follows a live system change`, `C01 Window frame 'Theme colours' keeps the v3.1 look`. themes.css (`--sys-*` blocks), core.js (appearance, frame), hig.js (live media listener). Shot interact/i-hig-system-dark.png.
- C02 contrast of glass and its fallbacks: contrast.py composites glass over black and white (324 pairs); checks `C02 Reduce Transparency`, `C02 Increase Contrast`, `C02 Settings > Material > Opaque`. Emulation shots emu/*-rt, *-hc, *-fc.
- C03 rail removed, sidebar areas: `C03 the rail is gone; the sidebar carries the area switcher`. shell.html, chat.js renderSide.
- C04 toolbar: `C04 C05 toolbar: area title, chat subtitle, no theme or language menu`, `C04 toolbar symbol buttons are borderless`, `C07 C04 Cmd+1/2/3 ... the title follows`. views.js renderTop.
- C05 theme and language leave the toolbar: View menu lists the editor themes, Demo menu lists the languages (`C05 C16 View has...`, `C05 F3 Demo has the quick language menu`).
- C06 menu bar: `C06 menu bar: Tombolo, File, ...` (9 titles), `C06 a click opens File; ArrowRight moves to Edit`, `C06 Esc closes the menu and focus returns to its title`. Shot interact/i-hig-menubar.png.
- C07 shortcuts: Cmd+, ; Ctrl+Cmd+S ; Opt+Cmd+I ; Cmd+1/2/3 ; Cmd+B freed ; Cmd+? ; each has a check.
- C08 Settings window: `C07 C08 Cmd+, opens Settings on Budget...`, `C08 arrow keys switch panes...`, `C08 Esc closes Settings and returns focus`. Shot interact/i-hig-settings.png.
- C09 context menus: right-click on a chat, a message and a changed file; Shift+F10; Esc. Shot interact/i-hig-ctx.png.
- C10 arrow pointer: `C10 controls use the arrow pointer` (0 controls with another cursor).
- C11 selection and inactive window: `C11 the selected chat is accent-filled while the list has focus, unemphasized otherwise`, `C11 blur makes the window inactive with opaque chrome`. Shots interact/i-hig-inactive.png, emu/*-inactive.png.
- C12 undo: `C12 Cmd+Z undoes Pin`, `C12 Revert shows an Undo toast and Cmd+Z restores the file`. hig.js undo manager. No alert for undoable actions; no action in the mockup loses work without undo, so no alert was added.
- C13 (P1) Run as the only prominent toolbar item: `C13 Run is the only accent-filled toolbar control`; toggles use the quiet selected fill.
- C14 toolbar search: `C14 the toolbar search button opens the palette` (Cmd/Ctrl+K kept, F10).
- C16 inspector: `C07 C16 Opt+Cmd+I hides and shows the inspector`; default on.
- C18 tokens: contrast gate above; selection fill and overlays measured in both appearances.
- C28 accessible labels: the file status dot has a visually hidden label and tooltip (M7); menu titles and items come from i18n in four languages (836 keys each, same set).
- C32 Help menu and Shortcuts window: `C32 Help menu has Tombolo Help and Keyboard Shortcuts`, `C32 Cmd+? opens the Keyboard Shortcuts window`.
- C33 Edit menu: `C33 Edit has Undo, Redo, Cut, Copy, Paste, Select All`.
- C41 Title Case: `C41 English menu items use Title Case` (every item of the 9 menus, en only).
- Minors: M1 tokyo-night `--ink-3` #9DA5CC and nord `--err-ink` #F1BDC2 both 5.07:1 (contrast gate); M2 and M6 through the frame (rail gone, labels from i18n); M4 `button.lnk:hover`; M5 traffic-light tokens, menu rim, no inline #101217 left (grep 0); M7 status dot label. M3: README prints retaken by T/tools/readme-shots.py: chat at the top, inspector on the device pane scrolled 95 px (en) and 111 px (pt-BR) so the Android live view card is whole; checked against the status bar box and by hit-testing three points of the card (exit 0), and by the vision model (T/shots/after/readme/compare-readme.png).

## Checks changed on purpose

- interact.py, two Settings clicks now call `openSettings('chat')` and `openSettings()`: the desktop toolbar no longer has a Settings button (C05, C08). Settings by keyboard is covered by the C07 C08 check.
- interact.py: 39 checks added (`hig_checks`), language-neutral (labels come from `t()`), so the same run passes in pt-BR.
- shots.py: optional fourth field for emulation (dark, light, rt, hc, fc, rm, inactive, joined by +). The 8 baseline configs run unchanged.

## Vision comparison (vision model on composites; findings and what was done)

Images: T/shots/after/compare-before-after.png (before left, after right), compare-390.png, emu/compare-emulation.png and compare-emulation-2.png.
- Judged more native after the change: menu bar, standard toolbar grouping, sidebar with area switcher, neutral system chrome.
- Fixed in pass 1 (7968bbf): Kotlin chip clipped against Run at 1180; title not aligned with the content column; inspector footnote let text bleed through; Settings window too tall; duplicated headings; composer hint "⌘/Ctrl+K".
- Fixed in pass 2 (eeea093): phone lost the Kotlin chip; phone subtitle duplicated the chat title; Increase Contrast had no visible effect; forced colours hid the selected row's second line and the status dots; inactive window kept teal toggles and tab underline.
- Accepted, with reason: theme, language and Settings buttons gone from the desktop toolbar (C05; now in View, Demo and the Tombolo menu, ⌘,); Demo badge moved to the status bar (WIN-03); unemphasized grey selection when the list is not focused (C11, native behaviour); the status bar context meter keeps its colour when inactive (content, not chrome).
- Open: in the default state the transcript is scrolled to the end, so the run card's phone starts under the conversation header (as in v3.1; 32 px more because of the menu bar). The README prints avoid it (chat at the top). In the README prints the inspector's phone loses its top 95 to 111 px so the live view card fits; the alternative (a taller print) does not help because the phone scales with the pane height. The traffic lights sit in the toolbar, not over a full-height sidebar (C37, native only).

## Not verified here

- SF Symbol names in DESIGN-HIG.md section 9 against a local SF Symbols app (no macOS host in this stage).
- Native-only items (C30, C31, C37, C39): plans only, see DESIGN-HIG.md section 12.
- contrast.py uses 1.3:1 for adjacent panels, stricter than F1's 1.2:1; left as is.
