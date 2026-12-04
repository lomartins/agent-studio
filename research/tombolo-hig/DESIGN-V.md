# DESIGN-V: Tombolo redesign from FEEDBACK-2

Decisions, not essays. FEEDBACK-2 (F14 to F40) wins over DESIGN-HIG.md, COMMON decisions and FEEDBACK-1 F5. Baseline: V/critique-before.md.

## 1. Surface
Operate, with a Read core: the user drives an agent and reads its replies. One centered reading column; chrome recedes; actions live next to what they act on. Secondary surface: Inspect (review of changes, files, device), which opens on demand at the right. Not a Monitor: no metric boxes in the transcript.

Principles: the transcript is the product; one accent; tone and hairlines instead of boxes; a container must earn its place (a file the user can open, a running build, a decision the agent waits for).

## 2. Type (F14)
- UI: Instrument Sans (OFL 1.1, variable 400 to 700). A precise grotesque with squared terminals, drawn like a drafting tool, which fits a mascot that is a set square; not Inter, not system-ui.
- Prose: the UI sans (F46; Luisa chose it on 04/12). Literata, its font files and the Reply text setting go.
- Mono: JetBrains Mono (OFL 1.1, variable), from the makers of Kotlin. Code, paths, diffs, key badges.
- Delivery: Fontsource latin subsets (U+0000-00FF and common punctuation, so pt-BR and es accents are in) as woff2, base64 inside index.html via build-mockup.py; font-display: swap; fallbacks keep the system stack. zh-CN falls back to the system CJK faces.
- Scale (px, COMMON F2): 12 meta and status; 13 UI, rows, activity; 14 user bubble, inspector body; 16 assistant prose (the UI sans since F46; retune size and line height; measure 72ch max); 18 dialog titles; 20 empty-state heading. Weights 400, 500, 600. Tabular numbers in data.
- Native mapping: SF Pro Text and Display for UI, New York for reply prose, SF Mono for code.

## 3. Shape and depth (F15, F16)
- Radii: 4 (key badges, small chips, diff line marks), 6 (controls, rows, inputs, menu items), 8 (cards, composer, menus, popovers, dialogs), 10 (the user bubble only). Pills only for switches, status dots and avatars. Nothing above 10.
- Elevation: no box-shadow and no backdrop-filter on containers. Surfaces separate by tone steps and 1 px hairlines. Floating layers (menus, popovers, palette, dialogs, tooltips, toasts) keep one shadow, --float, plus a 1 px rim.
- Material: the glass leaves the default. Settings > Appearance > Material keeps Translucent as an option.

## 4. Colour (F17, F1)
Window frame default = theme colours: one tonal family per theme, so the toolbar, sidebar, transcript and status line read as one window (hermes-01, claude-01). The theme "auto" still follows the macOS appearance. The HIG system-material frame stays in Settings > Appearance > Window frame. Conflict with COMMON decision 2, listed for Luisa.

Roles: side (sidebar, darkest in dark themes), bg (canvas), surface (bubble, cards, composer), surface-2 (hover inside a surface), sunken (code), line (hairline, 1.2:1), line-2 (control border), ink, ink-2, ink-3, accent (one; primary action and selection).

Dark bases (side / bg / surface):
- studio-dark: #0A0C0D / #1B1E20 / #24282A (cool neutral, a trace of the teal hue)
- github-dark: #010409 / #0D1117 / #161B22
- dracula: #191A21 / #21222C / #282A36
- nord: #20242C / #2B303B / #343A46 (Nord stays the lightest dark theme; its own polar night)
- one-dark: #181A1F / #21252B / #282C34
- solarized-dark: #00171E / #002B36 / #073642
- tokyo-night: #101016 / #1A1B26 / #222436
- catppuccin-mocha: #0E0E16 / #181825 / #1E1E2E
Light bases (side / bg / surface):
- studio-light: #E7EBEB / #FFFFFF / #F1F4F4
- github-light: #E6EAEF / #FFFFFF / #F3F5F7
Floors (contrast.py): text 7 / 5 / 4.5 on every surface it sits on; icons, control borders, focus 3:1; side against bg 1.2:1 (COMMON's number; the old script used 1.3 for a separate chrome band that no longer exists).

## 5. Spacing (F2, F18)
4 px grid: 4, 8, 12, 16, 24, 32, 48. Every container with text has at least 8 px vertical and 12 px horizontal padding; the search field 8 / 12 with the key badge inset 4 px and 4 px of room inside the badge. Rows 32 px on desktop.

## 6. Window top and widths (F21, F22)
- The emulated macOS menu bar stays (24 px, the real height) because the system menu bar is not app chrome.
- One window top row, 40 px: traffic lights and the sidebar toggle over the sidebar; then the chat title (13/600) with its menu chevron; at the right Run (the only accent-filled control, split with the target), search (⌘K) and the inspector toggle. No area title, no project or branch pickers, no conversation header below it.
- Project moves to the sidebar head (workspace switcher); branch lives in the composer row and the status line.
- Widths at 1440: sidebar 248 (min 200, max 360); inspector collapsed to a 32 px rail with vertical labels (Changes, Files, Tasks, Device, Browser) like hermes-01; opened it is 400 (min 320, max 560). The chat gets the rest.
- The transcript column is centered, max 680 px (--col; about 75 characters of prose); the composer shares its edges.

## 6b. Modes and sidebar (F32 to F34)
- Mode row at the sidebar head: Chats, Agent, Bots as text tabs with an underline, ⌘1 to ⌘3. A switch changes the sidebar and the center together; the project inspector (rail) exists only in Chats.
- Agent: the sidebar lists its sections (Instructions, Skills, Plugins, MCP); the center shows the chosen one.
- Bots: the sidebar lists each bot with its face (the brand mark, white on the bot's own colour, 32 px, radius 8), name and a state line; only blocked and waiting tint their icon. "New bot" closes the list. The center: face, name, role and state; Run now and Pause as small buttons; tabs Chats, soul.md, Jobs as underlined text.
- A bot owns its chats: they stay out of the Chats list and open in the center with the bots sidebar kept. Rows: title, time, one muted preview line, hairline separators, no boxes.
- soul.md reads in the prose style without a box (17/600 section heads, 24 to 32 px between sections); Edit swaps in a plain mono text area with Save and Cancel.
- Jobs: frequency and next run per row; New job checks that the task is filled before it adds a row.
- File tree (F34): closed and open folder icons replace chevrons; 28 px rows; 12 px per level; the Files tab opens the inspector at 320 px (others at 400); long names truncate with a tooltip.

## 7. Transcript (F23 to F26)
- User turn (F24): a bubble, fill surface, radius 10, padding 12 16, max 85% of the column, sized to its text, no avatar, no prompt marker. Alignment is one token, --bubble-align: end (right, as in claude-01). Luisa confirmed the right side on 2026-12-04; her first message said left by mistake.
- Assistant turn: plain prose on the canvas (the UI sans, F46), no container. Model, time, duration and cost show on hover, with copy, retry and more.
- Activity (F23): one muted 13 px line per group, collapsed: "Edited 3 files", "Ran 4 commands", "Thought for 12 s", "Read 2 files". A click expands the rows (verb, target, duration). No border, no fill. While the model thinks, the thinking line is live (F48).
- Containers that earn a place (F25): file cards (an opened screenshot, the change set "9 files changed +52" that opens the review), the running build card (F28), approvals and failures (the agent waits or stopped). Everything else is text.
- Cost (F26): no Budget chip and no estimate box. The status line carries it; since F50 a click opens the Usage tab on the right, with total spend and the limit.

## 8. Status line (F26, F19)
24 px, bottom, the sidebar tone, a top hairline, 12 px. Left: model, branch, context "14k / 1M". Right: "This chat $0.31", "Today $2.53 of $20" with a quiet warning icon and text at 80 percent; a click opens a popover with the per-model split, rounds, the limit and the per-chat stop. A live build shows its step and percentage here (F28).
Plausible numbers (F19): context windows 1M for Opus 5.5 and Sonnet 5.5, 500k for Haiku 5.5; spend, rounds and durations checked in data.js.

## 9. Icons (F37)
One set drawn for Tombolo on a 16 px grid at 1.5 px stroke, round caps and joins, 2 px corner radius on rectangles, 45 degree cuts taken from the set square. Metaphors per action (run = play inside the square's right angle, review = two pages with a line mark, bots = the square's face). SF Symbols mapping in a table in the icon file. Slice S8.

## 10. Mascot (F38)
"i Esquadro" from brand/. Small and only where it earns it: empty states (48 px), the working indicator beside the activity line while the agent runs (16 px, a slow 2-frame blink, off with reduced motion), bot faces (one hue per bot), onboarding. Slice S8.

## 11. Motion (F30)
Tokens: --dur-1 120 ms (hover, press), --dur-2 180 ms (disclosure, popover, message in), --dur-3 240 ms (panel open and close); --ease-out cubic-bezier(.2,.8,.2,1); --ease-io cubic-bezier(.4,0,.2,1). Messages enter with opacity and 4 px rise (only turns new to the open chat; switching chats does not animate); disclosures open their height (::details-content with interpolate-size, which does the job grid-template-rows was meant for); panels slide their width (the grid tracks; side swaps snap, splitter drags stay live); windows, menus, the palette and toasts fade in with @starting-style. Nothing loops while idle; the only loops are live work (the working mascot, a running spinner, a live progress bar). prefers-reduced-motion: every duration 0.01 ms.

## 12. Cursor (F36)
Pointer on everything clickable (buttons, rows, tabs, summaries, menu items, links), text in inputs, default elsewhere, col-resize on splitters. Reverses HIG R10, listed for Luisa.

## 13. What leaves the default view (F20)
Conversation header; project, branch and Kotlin chips in the toolbar; the estimate box; Budget, permission labels and the key hint row in the composer; turn footers (hover only); cost in sidebar rows (tooltip; since F49 the model, the counts and the last-message time are back in the row); the open inspector (rail); rounds, agent state, bots, Demo pill, Kotlin version and sha in the status bar (popover, Help menu). Target: under half of the 192 text elements and 77 controls.

## 14. Open for Luisa
1. Resolved 04/12: the bubble sits at the right (--bubble-align: end); Luisa confirmed.
2. Window frame default switched to theme colours; the system material is a setting.
3. Pointer cursor on controls (Apple uses the arrow).
4. Resolved 04/12: replies in the UI sans (F46). Also resolved: the Layouts window keeps no scrim (FEEDBACK-2 addendum).

## Addendum 2 (04/12 08:47)

- F47: one theme for the whole window; the chrome no longer follows the system appearance when a theme is chosen (reverses the HIG choice; settled by Luisa).
- F48: live thinking by default, folding into the F23 line when the answer starts.
- F49: session rows with a meta line (model, counts, last-message time), an active indicator and a needs-action mark without text.

## Addendum 3 (04/12 08:57)

- F50: Usage tab in the right rail in every mode (period total against the limit, sample Claude Business US$ 300; today, this conversation, a five-row breakdown); the status line opens it.
- F51: 40 px between turns (from 24), all equal.
- F52: the hover row is one line inside the turn gap and never covers a message.
- F53: no "not metered here" notes (estSub, srcAcp) in any locale.
