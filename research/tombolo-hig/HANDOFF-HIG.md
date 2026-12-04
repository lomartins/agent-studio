# HANDOFF-HIG (stage B)

Repo ~/research/agent-studio, branch hig-macos, 11 local commits on top of 07148f0 (list and evidence: VERIFY-HIG.md). Nothing pushed, nothing published, main untouched.

## What changed

The Tombolo mockup (apps/macos/mockup) now reads as a macOS window:
- Window chrome (menu bar, toolbar, sidebar, inspector, status bar) uses system material in the system appearance (light or dark, live); the 10 editor themes paint only the content. Settings > Appearance > Window frame > "Theme colours" restores the v3.1 look; Material > Opaque removes the blur; Reduce Transparency and Increase Contrast make it opaque.
- Emulated menu bar (Tombolo, File, Edit, View, Chat, Run, Demo, Window, Help) with keyboard navigation; every item runs or says why it is native only.
- Shortcuts: ⌘, Settings; ⌃⌘S sidebar; ⌥⌘I inspector; ⌘1/2/3 areas; ⌘Z/⇧⌘Z undo; ⌘? Keyboard Shortcuts window; ⌘K palette kept (F10); ⌘B freed (Boldface in the HIG).
- The 52 px rail is gone; the sidebar carries the area switcher (Chats, Agent, Bots), search, New Chat and the list.
- Toolbar: area title with the chat as subtitle; centre group project and branch; trailing Run, search, inspector; borderless symbol buttons. Theme and language moved to the View and Demo menus and Settings; Kotlin versions and Demo badge to the status bar (the phone keeps its chip).
- Settings is its own window (panes in its toolbar, title = pane); the main window turns inactive while it is open and when the page loses focus.
- Right-click (and Shift+F10) context menus on chats, messages and files; Pin, Archive, Rename and Revert are undoable with ⌘Z and an Undo toast.
- Accessibility: forced colours, Increase Contrast, Reduce Transparency and the inactive window were checked with emulation shots; review-3 minors M1, M2, M4 to M7 done.

## How to run it

- Open apps/macos/mockup/index.html in a browser (single file, no server). Rebuild: `python3 apps/macos/mockup/tools/build-mockup.py`.
- All gates in one go: `bash ~/research/tombolo-hig/tools/gates-b.sh` (about 8 minutes; log in logs/gates-b.log; exit 0 means green).
- Single checks: `python3 ~/research/tombolo-hig/tools/interact.py <out> --lang en --theme studio-light`; `python3 ~/research/tombolo-hig/tools/shots.py <out> en:auto:1440x900:dark+hc`.
- Rollback: `git -C ~/research/agent-studio switch main` (the branch stays for later).

## Open items

- P1: R13 done (Run is the only prominent toolbar item). Open: hard scroll edge, narrow-window collapse, SF Symbols map in code, focus halo, presentation roles, Open Project panel, chat in a new window, context meter as capacity, errors that stay, touch targets, pop-up buttons and budget stepper.
- P2 (R35 to R42) not started: system font stack and weights, concentric radii, full screen, reduced-motion fade, Title Case in English buttons, 390 px labelled tab bar.
- Step 5 done: docs rebuilt; README prints retaken with the Android live view card whole (M3); README caption updated.
- In the default 1440x900 state the transcript is scrolled to the end, so the live view card starts under the conversation header (as in v3.1; 32 px more now).
- Native-only items stay as plans in DESIGN-HIG.md section 12 (notifications, app icon, background extension, Dock menu, Quick Look).
- Weekly quota was at 92% when stage B stopped (limit for this stage: 94%), so the rest of P1 and P2 wait for the reset (2026-12-06) or for Luisa.

## Decisões da Luisa

Nada foi publicado. Para publicar (push, GitHub Pages) preciso do seu ok explícito.

1. Moldura da janela: adotei o material do sistema (claro ou escuro, segue o macOS). O visual da v3.1 continua em Ajustes > Aparência > Moldura da janela > "Cores do tema". Fica assim como padrão?
2. Na barra de ferramentas, Rodar agora é o único botão em destaque. Enviar (no compositor) continua com a cor de destaque, então às vezes aparecem dois botões em destaque ao mesmo tempo (F1 pede um destaque só). Deixo o Enviar em destaque só quando há texto?
3. Aparência (Sistema, Claro, Escuro) ao lado dos 10 temas do editor: manter as duas escolhas ou tirar a de aparência?
4. Temas de terceiros: a moldura mantém o teal do app ou pega a cor de destaque do tema?
5. Em alguns pares de tema e papel de parede, a diferença entre painéis vem do separador, não do preenchimento (F1 pede 1,2:1 entre painéis). Aceita?
6. Escala de tipo: acrescentar 15 e 22 px (padrão da Apple) ou manter 12 a 20?
7. Teal como destaque só quando o macOS está em "Multicolor" (nativo) ou sempre?
8. Os 14 conflitos entre a HIG e o DESIGN.md/FEEDBACK-1 estão na seção 5 do relatório (coluna "Decisão da Luisa" em aberto). Onde a HIG conflita com itens seus (contraste 7:1, barra de status, busca na barra lateral, paleta ⌘K), mantive o seu item.
