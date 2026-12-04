# Stage V: redesign of the Tombolo mockup from Luisa's FEEDBACK-2 (build)

Paths: <T> = ~/research/tombolo-hig, <U> = ~/research/agent-studio-v2/ui-v3, the repo is ~/research/agent-studio (you start in it, branch hig-macos), <M> = apps/macos/mockup.

Luisa finds the current UI ugly, lifeless and generic ("slop"). This stage has to deliver a UI she finds pleasant. That is the bar, not a checklist.

## Read first
1. <U>/FEEDBACK-2.md: F14 to F53 (F41 to F53 and two settled decisions are the three 04/12 addenda at its end), her verbatim words and her reference images. It wins over everything older.
2. The 13 images in <U>/ref/feedback-2/. Look at each one with vision.
3. <T>/stages/COMMON.md for rules and gates; its decisions yield to FEEDBACK-2.
4. <T>/HANDOFF-HIG.md for the current state.
5. <T>/review/REVIEW-1.md for the defects of the HIG round; fix the ones that still matter after the redesign.
6. <U>/FEEDBACK-1.md: F1 to F13 still hold, except F5.

If <T>/PROGRESS-V.md exists, you are continuing. Read it and `git log --oneline -15`, then resume at the first open slice and do not redo finished ones.

## Skills (load before designing)
- Anthropic frontend-design: ~/.claude/plugins/marketplaces/claude-plugins-official/plugins/frontend-design/skills/frontend-design/SKILL.md
- claude-design: ~/.hermes/skills/creative/claude-design/SKILL.md (surface first, slop diagnostic)
- impeccable: <U>/ref/impeccable/ (critique-rubric.md, craft-floor.md, typeset.md, layout.md, quieter.md, distill.md, colorize.md, animate.md, polish.md, audit.md)

## Privacy
The reference images show private chats and client work. Never copy names, titles or text from them into any file; describe layout and style only. Do not copy the images into <T> or the repo.

## Steps
0. Baseline.
   - Score the current UI (shots in <T>/shots/after) with the claude-design slop diagnostic and the impeccable critique rubric.
   - Count the visible text elements and interactive elements in the default view (1440x900, en, studio-dark) with a small script, for F20.
   - Write <T>/V/critique-before.md: the score, the count and the top 10 problems.
1. Write <T>/DESIGN-V.md: decisions, not essays. It covers:
   - the surface archetype;
   - the typeface (name, license, weights, size scale; a reading face for assistant prose if you choose one);
   - the radius scale and the elevation policy;
   - the palettes: the dark and light neutrals and the base of each of the 10 themes, within the F1 floors;
   - spacing;
   - the window top (F21) and the layout widths (F22);
   - the transcript (F23 to F26) and the statusline (F26);
   - the icon plan (F37), the mascot placement (F38) and the motion tokens (F30);
   - what leaves the default view (F20).

   Then write <T>/PROGRESS-V.md with the slices below.
2. Build in slices. After each slice:
   - rebuild with `python3 <M>/tools/build-mockup.py`;
   - run interact.py on one theme, the lint and contrast.py;
   - commit as "ui: ..." and tick PROGRESS-V.md.

   The slices, in order:
   - S1 Foundation: F14, F15, F16, F17, F18, F36.
   - S2 Window top and widths: F21, F22, F26 (budget out, cost in the statusline), F19.
   - S3 Transcript: F24, F23, F25, F20 (the estimate box leaves; activity is collapsed).
   - PREVIEW, right after S3:
     - shots of en studio-dark 1440, en studio-light 1440 and pt-BR studio-dark 1440 into <T>/shots/v-preview/ (with <T>/tools/shots.py);
     - <T>/V/PREVIEW.md, five lines on what changed;
     - `touch <T>/logs/V-preview.ready`.

     Then go on without waiting.
   - S4 Sidebar and modes: F32, F34, F33 (bot faces, own threads, soul.md view and edit, scheduled jobs).
   - S5 Review of changes: F31 (pull request style diff; line or range comments go into the composer).
   - S6 Background build and tasks: F28, F27.
   - S7 /btw: F29.
   - S8 Icons and mascot: F37, F38 (the mascot is "i Esquadro"; its source is in <U>/brand/).
   - S9 Layouts: F35.
   - S10 Motion pass: F30.
   - S11 Feedback addenda: F41 to F53.
   - S12 Skills pass: F39, F40, plus the REVIEW-1 defects that still matter.
3. Verify.
   - Run every gate in COMMON.
   - Take shots into <T>/shots/after-v: the COMMON configs plus the Bots mode and the review view.
   - Compare the shots with the references by vision.
   - Write <T>/V/critique-after.md with the new score and the F20 count.
4. Hand off.
   - <T>/VERIFY-V.md: F14 to F53, each with evidence (commit, selector, screenshot path or check name).
   - <T>/HANDOFF-V.md: what changed, how to run it, open items and decisions for Luisa, including the F24 alignment.

## Rules
- interact.py:
  - update any check the redesign legitimately changes, and say in VERIFY-V which ones and why;
  - every F that involves an interaction gets a check of its own.
- Write new strings in en and pt-BR, with real accents. Never use the long dash in copy or docs.
- Keep all 10 themes; contrast.py must report 0 fails.
- Never push. Commit only on hig-macos.
- Quota: run `hermes usage --provider anthropic` before each slice.
  - If the week shows 97% used or more, stop building and commit what is green.
  - Write in PROGRESS-V.md which slice is next and why you stopped, then end without writing HANDOFF-V.md; the runner resumes after the weekly reset.
- Efficiency: read only the lines you will change. Use grep with line numbers and no exploratory reads of whole files. The last round lost hours reading.
- Never stop at a plan.
