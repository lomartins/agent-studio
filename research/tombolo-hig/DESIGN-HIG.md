# Tombolo x Apple HIG: design spec for the mockup (stage B)

Inputs: `report/RELATORIO-HIG.md` (R01 to R42, 14 conflicts), `findings/*.md`, `ui-v3/FEEDBACK-1.md` (F1 to F13), `ui-v3/DESIGN.md`, `ui-v3/HANDOFF.md`, `ui-v3/review/REVIEW-3.md` (M1 to M7), `stages/COMMON.md` (decisions 1 to 5).
Precedence (decision 1): Luisa's F-items, then the HIG, then builder choices. Where the HIG loses to an F-item the Apple variant is added as a reversible setting and listed under "Open decisions".
Frame (decision 2, default adopted): the window chrome (menu bar strip, toolbar, sidebar, inspector, status bar, menus, tooltips, palette, Settings window) uses a system material in the system appearance; the ten themes paint only content. The v3.1 look stays as Settings > Appearance > Window frame > "Theme colours".

## 1. Change list

| Id | Report | Findings | Change in the mockup | Phase |
|---|---|---|---|---|
| C01 | R01 | VIS-01 VIS-02 VIS-03 WIN-06 WIN-10 | Material on chrome only (section 4); content opaque; wallpaper behind the window shows through, blurred | P0 |
| C02 | R02 | VIS-13 INT-39 | F1 measured on composited colours over black and white wallpapers, with hover and selection overlays; four fallbacks; manual "Opaque" switch | P0 |
| C03 | R03 | WIN-09 WIN-02 | 52 px rail removed; one edge-to-edge sidebar: area switcher, search, New Chat, Pinned, Recent, Archived | P0 |
| C04 | R04 | WIN-01 WIN-03 WIN-04 VIS-21 | Toolbar title = area, subtitle = chat; three groups; borderless 32 px symbol buttons; brand leaves the toolbar (About window, Dock, icon) | P0 |
| C05 | R05 | CMD-13 VIS-11 | Moon and globe leave the toolbar; appearance, editor theme and language live in Settings; quick menus (F3) move to View > Editor Theme and Demo > Language | P0 |
| C06 | R06 | CMD-01 to CMD-08 | Emulated menu bar: Tombolo, File, Edit, View, Chat, Run, Window, Help, plus a mockup-only Demo menu; every item runs | P0 |
| C07 | R07 | CMD-09 | Shortcut table (section 5); Cmd+B freed; Cmd/Ctrl+K kept (F10) | P0 |
| C08 | R08 | CMD-12 | Settings in its own floating window (Cmd+,), panes in its toolbar, title = pane; main window turns inactive while it is key | P0 |
| C09 | R09 | CMD-18 CMD-19 CMD-20 INT-06 | Right-click (and Shift+F10, Menu key) context menus on chats, messages, files, change and approval cards | P0 |
| C10 | R10 | INT-01 | Arrow pointer on every control; pointing hand only on links | P0 |
| C11 | R11 | INT-12 INT-13 WIN-18 | Focused, unfocused and inactive-window selection; inactive window emulated (blur, Settings, Demo menu) | P0 |
| C12 | R12 | CMD-25 CMD-28 | Undo stack (Edit > Undo "Undo Revert All"); no alert for undoable actions; alert only for loss without undo | P0 |
| C13 | R13 | WIN-05 INT-16 VIS-08 CMD-17 | Run is the only prominent toolbar item; Send is the composer default button, accent only with text; with a pending approval "Allow Once" is the default | P1 |
| C14 | R14 | WIN-23 WIN-24 WIN-25 | Trailing toolbar search button opens the palette; sidebar search stays (Option-Cmd-F) | P0 (toolbar) |
| C15 | R15 | VIS-05 | Hard scroll edge under the toolbar instead of a line | P1 |
| C16 | R16 | WIN-14 WIN-28 | Inspector default on, View > Show/Hide Inspector | P0 (menu) |
| C17 | R17 | WIN-12 WIN-15 WIN-16 | Narrow window: panels collapse instead of a drawer; minimum window note | P1 |
| C18 | R18 | VIS-09 VIS-10 VIS-14 | Semantic chrome tokens (section 3); app teal as the accent ("Multicolor" emulated) | P0 (tokens) |
| C19 | R19 | VIS-19 VIS-20 VIS-22 | SF Symbol map (section 9); labels in four languages | P1 |
| C20 | R20 | INT-10 INT-11 INT-14 | System-like focus ring on chrome, row highlight, arrow keys inside groups | P1 |
| C21 | R21 | CMD-24 INT-17 | Presentation roles: sheet, popover, alert, panel (section 7) | P1 |
| C22 | R22 | CMD-26 CMD-27 CMD-30 | File > Open Project, Open Recent; drop a folder on the window | P1 (partial) |
| C23 | R23 | WIN-19 WIN-20 CMD-31 | "Open in New Window" on chats (real browser window, `#t=` hash); restore chat, scroll and panels | P1 (partial) |
| C24 | R24 | WIN-30 | Status bar kept; pending approval and errors also shown in the toolbar subtitle | P1 |
| C25 | R25 | INT-43 INT-46 INT-49 INT-50 | AI limits, refusals, feedback | P1 or out of scope (section 12) |
| C26 | R26 | INT-28 | Context meter as capacity ("14k of 200k") with band icon and text | P1 |
| C27 | R27 | INT-32 INT-30 | Errors stay until acted on; amber has one meaning | P1 |
| C28 | R28 | INT-35 INT-36 | Translated accessibility labels; inspector status with text (M2, M7) | P0 (with minors) |
| C29 | R29 | INT-07 | Touch: 44 px hit area, same visual control (pointer: coarse) | P1 |
| C30 | R30 | CMD-23 INT-34 | Notifications | native only |
| C31 | R31 | VIS-25 | Layered app icon (section 10) | native only (plan) |
| C32 | R32 | CMD-32 INT-05 | Help menu; help tags | P0 (menu) |
| C33 | R33 | CMD-04 CMD-11 INT-24 | Composer as a standard text field; Edit menu works on it; Return sends | P0 (menu) |
| C34 | R34 | CMD-15 CMD-16 INT-23 INT-27 | Pop-up buttons for model, permission, project, branch; budget stepper | P1 (already menus; check) |
| C35 | R35 | VIS-15 VIS-16 VIS-17 | system-ui stack first, weights 400/500/600, 13 px chrome body | P2 |
| C36 | R36 | VIS-07 | Concentric radii with the window | P2 |
| C37 | R37 | VIS-06 | Background extension under sidebar and inspector | native only |
| C38 | R38 | WIN-21 WIN-22 | View > Enter Full Screen (Ctrl-Cmd-F) through the Fullscreen API | P2 |
| C39 | R39 | CMD-22 CMD-29 | Dock menu, Quick Look | native only |
| C40 | R40 | VIS-27 | Reduced motion swaps movement for a fade | P2 |
| C41 | R41 | CMD-21 VIS-31 | Title Case in English menus and buttons; Apple pt-BR menu capitalisation | P0 (menus) |
| C42 | R42 | WIN-17 | 390 px: labelled tab bar, 44 px targets for the overflow, chevron and Done | P2 |

## 2. Layout

1440 x 900 (desktop window, menu bar strip on top):
```
+----------------------------------------------------------------------------------------------+
|  Tombolo  File  Edit  View  Chat  Run  Demo  Window  Help                    (menu bar, 32)  |
+--------------------------+-------------------------------------------+-----------------------+
| o o o  [sidebar]         | Chats                 [folder proj v][branch v]  [> Run|Android v] [search] [inspector] |  toolbar 52
|                          | chat title (subtitle)                     |                       |
+--------------------------+-------------------------------------------+-----------------------+
| [Chats|Agent|Bots]       |  content (theme)                          | inspector (material)  |
| [search          ]  [+]  |  transcript, composer                     | tabs: Changes Files   |
| Pinned                   |                                           | Tasks Browser Device  |
| Recent                   |                                           |                       |
| Archived                 |                                           |                       |
+--------------------------+-------------------------------------------+-----------------------+
| context 14k of 200k | rounds | spend | Kotlin 2.x | agent state | bots | Demo data | sha       |  status 28
+----------------------------------------------------------------------------------------------+
```
Sidebar 280 px (220 to 440, F6 drag, double-click reset), inspector 360 px (300 to 640), content minimum 480 px. The toolbar's leading region has the sidebar width and the sidebar material, so the sidebar reads as one column from the window top to the status bar; when the sidebar hides, the lights and the sidebar button stay at the leading edge.

1180 x 800: same columns; content 540 px; `gchip` details shorten as today.

Below 1000 px (sidebar min + content min + inspector min): the inspector no longer opens as an overlay drawer; showing it hides the sidebar and the reverse (R17, P1). Native minimum window 760 x 520.

390 x 844 (compact, the iPhone-width demo): no menu bar strip, no traffic lights; top bar with area title and a Settings button; one pane at a time with the labelled bottom tab bar (List, Chat, Inspector, Agent, Bots); every tap target 44 px.

## 3. Tokens: chrome versus content

Content tokens: the ten theme blocks in `themes.css`, unchanged in meaning (bg, surface, ink, accent, code, diff and status colours), measured by `contrast.py` (1,340 pairs).

Chrome tokens: two new blocks, `[data-appearance=light]` and `[data-appearance=dark]`, named `--sys-*` (label, secondary label, tertiary label, control, separator, accent, on-accent, accent text, focus, hover, unemphasized selection, fields, ok, warn, err, material tint and alpha). `P.appearance` is System, Light or Dark; System follows `prefers-color-scheme` live. Inside chrome containers the UI tokens are re-pointed at the system palette (`--ink: var(--sys-ink)` and so on), so the existing component CSS needs no fork; code and syntax tokens are not re-pointed, so logs and diffs in the inspector keep the editor theme.

Old look (`data-frame=theme`): no re-pointing and no material; the theme paints the chrome as in v3.1.

Editor theme "Automatic" (new default): Studio Light in the light appearance, Studio Dark in the dark one. An explicit theme stays as chosen.

Accent: the app teal acts as the system accent in its "Multicolor" setting (light `#0A5F58` with white text, dark `#5FD4C8` with near-black text, both 7:1). With third-party editor themes, content controls keep the theme accent; chrome keeps the app accent, as an editor theme in Xcode does not recolour system controls (open decision 4).

F1 on the material: every text, icon and control colour on chrome is measured against the material composited over pure black and pure white wallpapers, plain, with the hover overlay and with the unemphasized selection overlay. Thresholds are F1's: 7:1, 5:1, 4.5:1, 3:1. Panel step: the material cannot keep 1.2:1 against ten content backgrounds for every wallpaper, so the chrome to content boundary also carries a separator line; fill steps are reported, not gated (open decision 5).

## 4. Material

Regular material, web emulation:
```
background: rgb(var(--sys-mat) / var(--sys-mat-a));
backdrop-filter: blur(24px) saturate(1.8);
box-shadow: inset 0 0 0 .5px var(--sys-rim);   /* rim, no 1 px border */
light: tint #E8E8EA, alpha .92    dark: tint #2A2A2D, alpha .94
```
The report's web values (.78 and .82) failed F1 over a black or white wallpaper; macOS 27 itself moved to a more opaque glass, so the alpha went up and the tint carries the panel tone. Behind the window sits a soft wallpaper (body background), so the blur has something to show. Used on: menu bar strip, toolbar, sidebar, inspector, status bar, menus, tooltips, palette, Settings window. Never on transcript, cards, code, diffs or composer.

Fallbacks:
1. Reduce transparency: `@media (prefers-reduced-transparency: reduce)` and Settings > Appearance > Material > Opaque: alpha 1, no backdrop filter.
2. Increase contrast: `@media (prefers-contrast: more)`: opaque, 1 px `--sys-sep-hi` borders on chrome panels and menus, focus ring 3 px.
3. No backdrop-filter support: `@supports not ((backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px)))`: opaque.
4. Forced colours: `@media (forced-colors: active)`: Canvas and CanvasText surfaces, ButtonText borders, Highlight and HighlightText for selection, no shadows or filters.
Inactive window: opaque tint, no blur (WIN-18).

## 5. Menu bar and shortcuts

Menus (English Title Case; pt-BR follows Apple's pt-BR menus, for example "Mostrar Barra Lateral"; es sentence case; zh-CN as Apple):
- Tombolo: About Tombolo; Settings... (Cmd+,); Hide Tombolo (Cmd+H); Hide Others (Opt-Cmd-H); Show All; Quit Tombolo (Cmd+Q).
- File: New Chat (Cmd+N); Open Project... (Cmd+O); Open Recent (section); Open Chat in New Window; Close Window (Cmd+W); Export Chat...
- Edit: Undo / Redo with the action name (Cmd+Z, Shift-Cmd-Z); Cut, Copy, Paste, Select All (Cmd+X, C, V, A); Find in Chat (Cmd+F); Search Chats (Opt-Cmd-F); Rename Chat (F2).
- View: Show/Hide Sidebar (Ctrl-Cmd-S); Show/Hide Inspector (Opt-Cmd-I); Chats, Agent, Bots (Cmd+1, 2, 3); Editor Theme (Automatic and ten themes, radio items); Enter Full Screen (Ctrl-Cmd-F).
- Chat: Send (Return); Stop (Cmd+.); Allow Once (Y) and Deny (N) when an approval waits; Pin, Archive, Delete Chat; Command Palette (Cmd+K).
- Run: Run (Cmd+R); Stop (Cmd+.); Run Target radio items.
- Demo (mockup only, like Safari's Develop menu): Language (four radio items); demo states; Simulate Inactive Window; Reset Demo.
- Window: Minimize (Cmd+M); Zoom; Bring All to Front; open windows list.
- Help: Tombolo Help (Cmd+?); Keyboard Shortcuts; Release Notes.

Shortcut table (HIG = `corpus/md/keyboards.md` line):

| Shortcut | Action | HIG check |
|---|---|---|
| Cmd+, | Settings | keyboards:69 "Open the app's settings window" |
| Cmd+N | New Chat | keyboards:106 new document |
| Cmd+O | Open Project | keyboards:107 |
| Cmd+W | Close window (Settings window, else none in the single-window mockup) | keyboards:123 |
| Cmd+M, Cmd+H, Opt-Cmd-H, Cmd+Q | Minimize, Hide, Hide Others, Quit (shown, inert in a browser) | keyboards:104, 98, 99, 110 |
| Cmd+Z, Shift-Cmd-Z | Undo, Redo | keyboards:127, 128 |
| Cmd+X C V A | Edit | keyboards:126, 86, 118, 83 |
| Cmd+F | Find in chat | keyboards:93 |
| Opt-Cmd-F | Focus the sidebar search field | keyboards:94 "Jump to the search field control" |
| Ctrl-Cmd-F | Enter Full Screen | keyboards:95 |
| Opt-Cmd-I | Show/Hide Inspector | keyboards:102 "Display an inspector window" |
| Ctrl-Cmd-S | Show/Hide Sidebar | not in the table; AppKit `toggleSidebar:` default (to verify on a Mac) |
| Cmd+. | Stop the run or the agent | keyboards:71 "Cancel an operation" |
| Cmd+? | Help | keyboards:73 |
| Cmd+K | Command palette (F10, kept) | no entry; no conflict |
| Cmd+R | Run | no entry; Xcode convention |
| Cmd+1, 2, 3 | Chats, Agent, Bots | no entry (Shift-Cmd-3 is a screen capture, unaffected) |
| Return, Shift+Return | Send, new line (composer) | standard text field behaviour |
| Y, N | Allow Once, Deny (no modifier, outside text fields; v3 behaviour) | single keys only while an approval waits |
| F2 | Rename the focused chat | kept from v3 |
| "/" | Focus search (kept from v3) | |
| Cmd+B | freed (Boldface, keyboards:85) | was sidebar toggle |
On Windows and Linux browsers Ctrl stands in for Cmd where the combination has no Ctrl already; Ctrl-Cmd shortcuts are menu-only there.

## 6. Context menus

Right-click, Shift+F10 or the Menu key; Esc closes and returns focus to the element.
- Chat row: Open in New Window; Rename (F2); Pin or Unpin; Duplicate; Archive or Unarchive; Delete (undoable, no alert).
- Message: Copy; Retry (assistant) or Edit and Resend (user); Fork from Here.
- File (Changes and Files tabs, change cards): Open; Open Diff; Copy Path; Keep; Revert (undoable).
- Approval card: Allow Once (Y); Deny (N).
- Empty sidebar: New Chat.

## 7. Selection states and presentation roles

| State | Fill | Text |
|---|---|---|
| Focused list (focus inside the list) | `--sys-accent` | `--sys-on-accent` (7:1) |
| Unfocused list | unemphasized overlay (light 8 % black, dark 10 % white) | label colours (gated over the overlay) |
| Inactive window | unemphasized everywhere; grey traffic lights; opaque material | label colours, no dimming below F1 |
| Hover | hover overlay (5 % black, 6 % white) | unchanged |
| Keyboard focus | 2 px `--sys-focus` ring (3:1), 3 px with increased contrast | |

Roles: sheet for Open Project and Export (attached to the window); popover for the Kotlin details, the context meter and help; alert only for loss without undo; panel for the palette (the only modal, F10); Settings is a window.

## 8. Toolbar, sidebar, inspector, Settings

Toolbar groups: leading (lights, sidebar button `sidebar.leading`), title block (area, chat subtitle), then project and branch pop-up buttons; trailing: Run split button (only prominent item), search (opens the palette, Cmd+K), inspector button (`sidebar.trailing`). Out of the toolbar: brand (About), moon and globe (Settings, View, Demo), Kotlin chip and Demo badge (status bar), Settings gear (app menu; kept only at 390 px).

Sidebar: area switcher (segmented: Chats, Agent, Bots with symbols), search field, New Chat, list sections; the list always shows chats (Agent and Bots keep their tabs in content, F8 and F9). Toggle: toolbar button, View menu, Ctrl-Cmd-S, drag past the minimum (F6).
Inspector: default shown, tabs unchanged (F7), toggle from toolbar, View menu, Opt-Cmd-I.

Settings window: 720 x 560, centred, own traffic lights (close works), toolbar of panes with symbol and label: General (gearshape), Appearance (paintpalette), Chat (bubble.left.and.text.bubble.right), Agent (book), Budget (dollarsign.circle). Title = pane. Appearance pane: Appearance (System, Light, Dark), Window frame (System material, Theme colours), Material (Translucent, Opaque), Editor theme (Automatic and ten), Mascot slot. General: Language (mockup demo; native follows the per-app system language), platform defaults. Chat: reasoning hidden, collapsed, expanded (F4). Cmd+W, the close button or Esc closes it; focus returns to the main window.

## 9. Icons (SF Symbols for the native app)

| Mockup icon | SF Symbol |
|---|---|
| chat | bubble.left.and.bubble.right |
| book (Agent) | book |
| bot (Bots) | cpu (custom symbol for the mascot slot, with alt text) |
| search | magnifyingglass |
| insp | sidebar.trailing |
| sidebar toggle | sidebar.leading |
| play | play.fill |
| stop | stop.fill |
| folder | folder |
| branch | arrow.triangle.branch |
| layers (Kotlin) | square.stack.3d.up |
| gear | gearshape |
| edit | square.and.pencil |
| pin | pin |
| archive | archivebox |
| trash | trash |
| copy | document.on.document |
| refresh | arrow.clockwise |
| check | checkmark |
| close | xmark |
| coin | dollarsign.circle |
| device | iphone |
| terminal | terminal |
| plug | powerplug |
| server | server.rack |
| warn | exclamationmark.triangle |
| ok | checkmark.circle |
| wand (demo) | wand.and.stars |
Names to confirm in the SF Symbols app on a Mac (VIS-19). The mockup keeps its own stroked SVGs drawn at the symbol's weight; labels come from i18n in four languages.

## 10. App icon plan

Icon Composer, 1024 px canvas, 2 to 4 vector layers with no baked mask or shadow: background (teal field), mark (the single brand logo source, F11), optional highlight layer. Variants: default, dark, tinted and clear, same silhouette. The mark does not repeat inside the window (branding:7); it appears in the About window and the Dock.

## 11. The 7 minors of review 3

- M1: lift tokyo-night `--ink-3` and nord's minus colour one step so both reach 5:1.
- M2: the rail's "Sections" label goes with the rail; the new navigator, menu bar and star labels come from i18n.
- M3: README light print retaken at a clean default state with the Android live view card whole.
- M4: `button.lnk` in Bots and Settings gets the shared hover tint.
- M5: traffic-light colours and the inline `#101217` move into tokens; pill radius only on controls; `.menu` drops the hairline plus soft shadow pair for the material rim.
- M6: the rail is gone; panel separation on chrome comes from the material and the separator.
- M7: status dots in the inspector get a visually hidden label and a tooltip.

## 12. Native notes (SwiftUI, AppKit)

- Material: `NavigationSplitView` sidebars get the sidebar material; `glassEffect(_:in:)`, `GlassEffectContainer`, `NSGlassEffectView` (macOS 26+); `NSVisualEffectView` (`.sidebar`, `.titlebar`, `.headerView`) before that.
- Fallbacks: `@Environment(\.accessibilityReduceTransparency)`, `\.colorSchemeContrast`, `NSWorkspace.shared.accessibilityDisplayShouldReduceTransparency`, `accessibilityDisplayShouldIncreaseContrast`.
- Sidebar: `List(selection:)` with `.listStyle(.sidebar)` and `Section`; `.searchable(text:placement: .sidebar)`; area switcher `Picker(...).pickerStyle(.segmented)` in `.safeAreaInset(edge: .top)`; `.navigationSplitViewColumnWidth(min:ideal:max:)`.
- Toolbar: `.navigationTitle`, `.navigationSubtitle`, `ToolbarItemGroup(placement: .navigation / .primaryAction)`, `.buttonStyle(.borderedProminent)` on Run, `ToolbarSpacer` (macOS 26).
- Menu bar: `.commands { CommandGroup(replacing: .newItem) ...; CommandMenu("Chat"); CommandMenu("Run"); SidebarCommands(); InspectorCommands(); TextEditingCommands() }`; key equivalents with `.keyboardShortcut`.
- Inspector: `.inspector(isPresented:)` with `.inspectorColumnWidth(min:ideal:max:)`; confirm on a Mac whether `InspectorCommands` uses Opt-Cmd-I or needs a custom command.
- Settings: `Settings { TabView { ... .tabItem { Label(..., systemImage:) } } }`, `SettingsLink`; AppKit toolbar style `.preference`.
- Context menus: `.contextMenu(forSelectionType:menu:primaryAction:)` on lists, `.contextMenu` elsewhere; `NSView.menu(for:)`.
- Pointer: system controls keep the arrow; `.pointerStyle(.link)` only on links.
- Selection and inactive window: automatic in sidebar lists; `@Environment(\.controlActiveState)`; `NSTableView.style = .sourceList`.
- Undo: `@Environment(\.undoManager)`, `registerUndo(withTarget:handler:)`, `setActionName`; `.alert` with `Button(role: .destructive)` only for loss without undo.
- Send and Run: `.keyboardShortcut(.defaultAction)`; disabled when the field is empty.
- Scroll edge: `.scrollEdgeEffectStyle(.hard, for: .top)`.
- Open Project and Recent: `.fileImporter` or `NSOpenPanel` (directories), `NSDocumentController.noteNewRecentDocumentURL`, `.dropDestination(for: URL.self)`.
- New window and restoration: `WindowGroup(for: Chat.ID.self)`, `openWindow(value:)`, `@SceneStorage`.
- Notifications and Dock: `UNUserNotificationCenter` with Allow and Deny actions, `NSApp.dockTile.badgeLabel`, `applicationDockMenu(_:)`, `.quickLookPreview`.
- Full screen: `toggleFullScreen(_:)`, `.windowToolbarFullScreenVisibility`.
- Icons: `Image(systemName:)`, `Label(_:systemImage:)`, `.symbolRenderingMode(.hierarchical)`, `NSImage(systemSymbolName:accessibilityDescription:)`.
- Text and type: `TextEditor` or `NSTextView` (undo, spelling); `.font(.body)`; concentric shapes with `ConcentricRectangle` and `.containerShape`; `.backgroundExtensionEffect()`.
- Motion: `@Environment(\.accessibilityReduceMotion)` swaps movement for opacity.
- Accessibility: `.accessibilityLabel`, `.accessibilityValue`, String Catalogs; `.help(...)` for help tags.

## 13. Out of scope (with reasons)

- A real system menu bar, real windows, Dock, notifications, Quick Look, Icon Composer files, Help Book: system services a web page cannot reach (decision 5); specified in section 12.
- Hide, Minimize, Quit, Zoom: shown for fidelity, inert in a browser (a toast says so).
- R25 refusal and feedback flows beyond a "What will be sent" note: need product decisions on data handling (INT-50).
- Changing F-items: kept (decision 1); see open decisions.

## 14. Open decisions for Luisa

1. Frame default (system material) versus the v3.1 theme-painted frame (setting kept).
2. Send and Run share the accent: two accent buttons on screen at once (F1 "one accent").
3. Appearance override (System, Light, Dark) next to ten editor themes: keep or drop the override.
4. Third-party editor themes: chrome keeps the app teal; alternative is tinting the chrome with the theme accent.
5. F1 panel step on the material: carried by a separator, not by fill, for some theme and wallpaper pairs.
6. Type scale: add 15 and 22 px or keep 12 to 20.
7. Teal as accent only under "Multicolor" (native) versus always.
