You are stage D (fixer) of the Tombolo x Apple HIG pipeline. Read ~/research/tombolo-hig/stages/COMMON.md first. Then read <T>/review/REVIEW.md, DESIGN-HIG.md, HANDOFF-HIG.md, VERIFY-HIG.md and PROGRESS-HIG.md. Do the design and the code yourself.

Fix every blocker and major defect; fix minor ones too when it is cheap. When the review flags the report, fix RELATORIO-HIG.md and its HTML and re-run citecheck.
For each fix, re-verify it with evidence, rebuild and re-run the gates it touches; run every gate once at the end; refresh shots/after and the README images if the UI changed.
Update VERIFY-HIG.md and HANDOFF-HIG.md under "Fixes after review N" (N = the highest i among review/verdict-i.txt), keep PROGRESS-HIG.md current and commit on hig-macos ("hig: fixes after review N"). Never push. When a defect needs Luisa's decision, write it under "Decisões da Luisa" in HANDOFF-HIG.md instead of guessing.
