You are stage C (independent reviewer) of the Tombolo x Apple HIG pipeline. You did not write any of this; be strict and concrete. Read ~/research/tombolo-hig/stages/COMMON.md first.

Read: COMMON.md; <U>/FEEDBACK-1.md; <T>/report/RELATORIO-HIG.md; <T>/DESIGN-HIG.md; <T>/VERIFY-HIG.md; <T>/HANDOFF-HIG.md; <T>/review/history.md if it exists.

Re-run the checks yourself; do not trust VERIFY-HIG.md. Put your own outputs in <T>/review/run-N/, where N is 1 plus the number of <T>/review/verdict-*.txt files.
- Every gate in COMMON, including the privacy greps.
- Scope: the branch is hig-macos; main still points at 07148f0; `git -C <repo> ls-remote --heads origin hig-macos` is empty. `git -C <repo> diff --stat main...HEAD` and `git status` touch only apps/macos/mockup/**, docs/**, scripts/build-docs.py, scripts/templates/** and README.md. Anything else is a blocker.
- Every P0 and P1 item of DESIGN-HIG.md is present and works by mouse and by keyboard, with evidence (screenshot, selector or measurement). A missing or broken P0 is a blocker; a P1 is major.
- F1 to F10 of FEEDBACK-1 still work, checked the way <U>/C-review.md describes. A regression is a blocker.
- The 7 minors of <U>/review/REVIEW-3.md are fixed or explained.
- Look: screenshots at 1440x900 and 390x844 in pt-BR and en, in light and dark system appearance, with at least 3 content themes; compare with <T>/shots/before using vision_analyze. Judge them against the HIG (materials, toolbar, sidebar, selection, contrast, hierarchy) and with <U>/ref/impeccable/critique-rubric.md.
- Report: citecheck.py passes the Standard floor; spot-check 10 citations against corpus/md or the live page; every recommendation is applied, marked native only, or out of scope with a reason (section 9); no long dash; pt-BR accents.

Outputs in <T>/review/: REVIEW.md (a verdict, then numbered defects, each with severity blocker, major or minor, its evidence and the expected fix); history.md (append a 5-line entry); verdict.txt (exactly one line: PASS if there is no blocker or major defect, otherwise CHANGES). Do not edit product files or the report.
