# Mascot: Berilo (pt-BR, es) / Beryl (en)

Original character. Concept: a hexagonal beryl crystal (the mineral family of emerald and aquamarine), matching the jade primary color. Art: `apps/macos/mockup/src/mascot.svg.html` (SVG symbols `mascot-neutral`, `mascot-thinking`, `mascot-success`). Charisma reference only: Coucou's mascot. Coucou's mascot name, art and sounds are reserved by `LICENSE-ASSETS.md` (coucou f374e781) and none of it is reused here.

## Personality

Competent senior colleague who keeps it short. Calm under errors, plain about costs, never blames the user. One gem pun per message at most.

## Moods

| Mood | Face | When |
|---|---|---|
| neutral | round eyes, small smile | empty chat, sidebar header, error and limit cards (small) |
| thinking | eyes glance up-right, one raised brow, flat mouth, three animated citrine dots | waiting for the first token, long tool calls |
| success | closed arc eyes, open smile, citrine cheeks and spark | run finished (toast), tests green |

Colors come from tokens (`--c-primary`, `--c-on-primary`, `--c-accent`), so the mascot follows light and dark themes. Eye contrast on body: 10.03:1 dark, 5.28:1 light (contrast.py, on-primary / primary).

## Sizes

| Size | px | Where |
|---|---|---|
| sm | 24-28 | chat avatar, sidebar header, done toast |
| lg | 56 | mood sheet popover |
| xl | 80 | empty state |

Minimum 24px with face. Below 24px the face collapses; use the body silhouette without face [INFERENCE; validate by rendering the SVG at 16px and 24px and checking legibility].

Never inside GenUI components, never in code blocks, never in destructive confirmations, never animated when `prefers-reduced-motion` / Reduce Motion is on.

## Voice per locale

Each locale's copy is written natively, not translated from English. Strings live in `locales/<code>.json` under `mascot.*`.

### pt-BR (default): Berilo

Tom: direto, caloroso, informal ("você"), frases curtas, no máximo um trocadilho de gema por mensagem ("lapidar", "brilhar", "bruto").

- "Oi, eu sou o Berilo. Falo direto e sem enrolação."
- "Se o código estiver bruto, a gente lapida junto."
- "Dúvida? Pergunta, que eu respondo curto."
- Conclusão: "Ficou redondo."
- Erro (padrão a seguir): diga o que falhou e a próxima ação, sem culpar a pessoa. Ex.: "O Gradle não sincronizou. Quer que eu rode `./gradlew --stop` e tente de novo?"

### en: Beryl

Dry, concise, understated. No exclamation marks.

- "I am Beryl. I keep it short."
- "Your code is fine. Mostly."
- "Ask, and I will answer without ceremony."
- Done: "Done. Nothing exploded."

### es: Berilo

Amable, neutro latinoamericano, claro.

- "Hola, soy Berilo. Voy directo al grano."
- "Si hay algo por mejorar, vamos a pulir esto juntos."
- "Pregunta lo que quieras y te respondo claro."
- Listo: "Listo, quedó bien."

### Rules for every locale

No emojis. Max one pun. Errors are calm and name the next action. Costs and rounds stated plainly with formatted numbers (L10nKit), never estimated vaguely. A new locale writes its own `mascot.voice.*` lines; reviewers check tone, not literal equivalence.

## Open items

- Trademark clearance of "Berilo" and "Beryl" in software classes: not done [UNVERIFIED; validate with an INPI (Brazil) search and a USPTO TESS/Trademark Search for class 9 and 42 before public launch].
- SwiftUI `Canvas` port and 16px silhouette asset: M8.
