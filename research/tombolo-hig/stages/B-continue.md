You are resuming stage B (spec and build) of the Tombolo x Apple HIG pipeline, in the same session. Your previous turn was cut off at 20:16 by a power outage; the machine rebooted and nothing of yours is running. COMMON.md and B-apply.md still apply.

Check the real state first: `git -C ~/research/agent-studio status --short`, `git -C ~/research/agent-studio log --oneline main..hig-macos` and <T>/PROGRESS-HIG.md. At 22:40, step 1 was done and nothing was committed. Uncommitted and intact after the outage (git fsck clean, every i18n JSON parses): menu strings in 4 locales, src/js/core.js, src/js/ui.js, src/themes.css, a new src/js/hig.js, tools/build-mockup.py and tools/contrast.py (+523/-24 in tracked files). index.html is not rebuilt. Your last edit may have stopped halfway: read the diff of the file you were changing before you build on it.

You spent most of the last turn reading. You have read enough; build now, in this order. The weekly quota is at 90% and Luisa's other agents share it, so skip exploratory reads and read line ranges only.
1. Make the current changes build and pass interact.py on one theme, then commit them in one or two coherent slices ("hig: ...").
2. Step 2a (P0) in small slices: edit, rebuild index.html, run interact.py on one theme, commit, tick PROGRESS-HIG.md. Before an edit, read only the lines you will change.
3. Steps 3 and 4 for P0: the new interact and shots checks, every gate in COMMON, shots/after, the vision comparison.
4. Step 6: VERIFY-HIG.md, HANDOFF-HIG.md and section 9 of the report. List P1, P2 and step 5 under open items if they are not done yet. The pipeline stops if HANDOFF-HIG.md is missing when you finish.
5. Then, while iterations remain and `hermes usage --provider anthropic` shows the week under 94% used (check before each slice; review stages C and D need the rest): P1, P2 and step 5, each with gates green and a commit; update VERIFY-HIG.md, HANDOFF-HIG.md and section 9 at the end.

Never push. Never stop at a plan.
