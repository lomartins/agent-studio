# Stage VC: review of the redesign against FEEDBACK-2

Paths: <T> = ~/research/tombolo-hig, <U> = ~/research/agent-studio-v2/ui-v3, the repo is ~/research/agent-studio (branch hig-macos), <M> = apps/macos/mockup.

Your round number is 1 plus the number of files <T>/review/REVIEW-V-*.md.

## Read
- <U>/FEEDBACK-2.md, plus the images in <U>/ref/feedback-2/ (look at them with vision)
- <T>/DESIGN-V.md, <T>/PROGRESS-V.md, <T>/VERIFY-V.md and <T>/HANDOFF-V.md
- the gates in <T>/stages/COMMON.md
- <U>/FEEDBACK-1.md (F1 to F13, without F5)

## Do
1. Run every gate yourself and put the logs in <T>/review/v-run-<round>/.
2. Check each item from F14 to F53 with real input over CDP (interact.py or your own script), screenshots and vision. Check it in the default view and in Bots mode, in en and pt-BR, and in studio-dark, studio-light and two other themes.
3. Score the UI with the impeccable critique rubric (<U>/ref/impeccable/critique-rubric.md) and with the claude-design slop diagnostic (~/.hermes/skills/creative/claude-design/SKILL.md). Compare with <T>/V/critique-before.md.
4. Judge it as Luisa would. Is it pleasant, calm, minimal and alive? Is the chat the center? Is anything still generic?

## Write
- <T>/review/REVIEW-V.md:
  - the verdict;
  - the defects, numbered, each with a severity (blocker, major or minor), its evidence (screenshot path, selector or log line) and a fix hint;
  - a table of F14 to F53 with pass or fail and the evidence;
  - the scores.
- <T>/review/V-verdict.txt: one word, PASS or CHANGES. Give PASS only with zero blockers and zero majors.

## Rules
- Do not edit the mockup or the repo.
- The reference images are private. Describe their layout and style only, never their names or text.
- Never use the long dash.
