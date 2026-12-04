# Critique before stage V (baseline)

Build: repo HEAD 699a181 (branch hig-macos). Shots: shots/after/en-studio-dark-1440-dark.png and the other 1440 configs. Default view = 1440x900, en, studio-dark, dark system appearance.

## F20 count (tools/count-f20.py, raw list in V/count-before.json)

- Visible text elements: 192
- Interactive elements: 77

## claude-design slop diagnostic: 3 of 10 (lower is better)

Fired:
- 5 Unearned blur: toolbar and sidebar use backdrop-filter glass (8 rules) over a fake wallpaper; nothing real sits behind it.
- 9 Default type: the system stack (-apple-system, Segoe UI, Roboto) at 13 px for everything; no face was chosen.
- 10 Wrong surface: the surface is Command and Operate (drive an agent, review its work), but the transcript reads like a Monitor dashboard: estimate box with min, likely and max, rounds 14 of 80, spend in six places.

Not fired: tech gradient, indigo hue (the accent is a chosen teal), feature tiles, accent rail, monument stat, icon topper, center stack.
Close to firing (frontend-design "template chrome"): meta strings joined with middle dots in every footer, mono for small data labels (sha, versions), 38 box-shadows and 17 distinct radii (2 to 20 px and pills).

## impeccable critique rubric

Nielsen heuristics (0 to 4): status 3, real world 2, control 3, consistency 2, error prevention 3, recognition 2, flexibility 3, aesthetic and minimalist 1, error recovery 3, help 2. Total 24 of 40: Acceptable band ("significant improvements needed before users are happy").

Cognitive load checklist: 5 of 8 fail (single focus, chunking, visual hierarchy, minimal choices, progressive disclosure). High load.

## Top 10 problems

1. Window top costs 136 px before the first message: a 32 px menu strip, a 52 px toolbar, then a 52 px conversation header. The chat title appears four times (toolbar subtitle, header, sidebar row, inspector card). F21.
2. Too much on screen: 192 text elements and 77 controls. Cost appears six times (row, turn footer, estimate box, composer Budget chip, status bar spend, rounds). The estimate box prints its basis paragraph on every view. F20, F26.
3. Type is the default system stack with six sizes from 11 to 17 px and weak role contrast; assistant prose, metadata and labels look alike. F14.
4. Dark mode is mid grey, not dark: canvas #23292B, cards #272F32, chrome #2A2A2D; the tonal range from sidebar to card is about 6 L*, so the window looks murky and flat. F17.
5. Boxes everywhere: run card, estimate card, composer with four bordered chips plus a keycap hint row, outlined pills, outlined change cards with nine identical amber dots. Nothing earns its container. F25.
6. Shape and depth are arbitrary: radii 2, 3, 4, 5, 6, 8, 9, 10, 12, 16, 20 and pills; 38 box-shadows including soft shadows under cards. F15, F16.
7. The transcript does not separate speakers: the user turn is a block with a "›" prompt marker; assistant text, checklists, a lone "skills run-both" tool row and the footer meta all share one weight and tone. Activity is not grouped ("Ran 4 commands"). F23, F24.
8. Icons are a generic outline set (gear for model, shield, coin, eye); the inspector tabs are unlabeled icons (folder, list, globe, phone). F37.
9. Changes is a verbose two-line file list with status dots; there is no diff, no per-file viewed state and no way to comment on a line. F31.
10. Numbers that do not hold up: "Context 14k" with no window, "Rounds 14 of 80", a $2.00 budget per chat beside $2.53 spent today. Also: the ⌘K field and key badges are cramped (F18) and controls show the arrow cursor (F36). F19.
