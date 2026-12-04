# Stage VD: fix the findings of the redesign review

Paths: <T> = ~/research/tombolo-hig, <U> = ~/research/agent-studio-v2/ui-v3, the repo is ~/research/agent-studio (you start in it, branch hig-macos), <M> = apps/macos/mockup.

## Read
- <T>/review/REVIEW-V.md (the latest review)
- <U>/FEEDBACK-2.md
- <T>/DESIGN-V.md, <T>/PROGRESS-V.md and <T>/VERIFY-V.md
- the gates in <T>/stages/COMMON.md

## Do
1. Fix every blocker and every major. Then fix minors while the quota allows: run `hermes usage --provider anthropic` before each fix and stop at 97% of the week used.
2. After each fix, run the build, interact.py on one theme, the lint and contrast.py, then commit as "ui: fix ...".
3. At the end:
   - run all the gates again;
   - retake the shots in <T>/shots/after-v;
   - update VERIFY-V.md and HANDOFF-V.md;
   - add a "Fix round" section to PROGRESS-V.md that lists each defect with its commit, or the reason it is still open.

## Rules
- Read only the lines you change.
- The reference images are private, so never copy their names or text.
- New strings go in en and pt-BR. Never use the long dash.
- Never push.
