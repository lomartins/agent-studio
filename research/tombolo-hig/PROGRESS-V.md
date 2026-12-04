# PROGRESS-V (stage V: redesign from FEEDBACK-2)

Runner: run-v.sh (V1, V2, ... continue here). Resume at the first open slice; do not redo ticked ones.
After each slice: build, interact.py on one theme, lint, contrast.py; commit "ui: ..."; tick here.

- [x] 0 Baseline: V/critique-before.md (slop 3/10, heuristics 24/40, F20 192 texts / 77 controls; tools/count-f20.py)
- [x] 1 DESIGN-V.md
- [x] S1 Foundation: F14 type, F15 radii, F16 no shadows, F17 darker dark, F18 padding, F36 cursor (interact en studio-dark 169/169; contrast 0 fails; lint clean)
- [x] S2 Window top and widths: F21, F22, F26 (budget out, cost in the statusline), F19 (interact en studio-dark 175/175; contrast 0 fails; lint clean)
- [x] S3 Transcript: F24, F23, F25, F20 (estimate box out; activity collapsed) (interact en studio-light 184/184; contrast 0 fails; lint clean; F20 count 172/76 before, 60/51 now)
  - Note from Hermes (04/12): F24 changed. The user bubble goes on the RIGHT (--bubble-align: end), as in claude-01. Luisa confirmed it; FEEDBACK-2 F24 and DESIGN-V line 53 are updated.
- [x] PREVIEW: shots/v-preview (en dark, en light, pt-BR dark at 1440), V/PREVIEW.md, logs/V-preview.ready
- [x] S4 Sidebar and modes: F32, F34, F33 (bot faces, own threads, soul.md view and edit, scheduled jobs) (interact en studio-dark 194/194; contrast 0 fails; lint clean; shots/v-s4). Preview notes done here: (a) no truncation after the mode row; (b) the transcript fades into the composer; (c) hover footers left the flow, so bubble to checkpoint is 8 px and turn to turn 24 px; (d) a chat opens with its last turn at the top (check V D7).
- [x] S5 Review of changes: F31 (84ebda2; interact en studio-dark 201/201 with 8 F31 checks, pt-BR studio-light run; contrast 0 fails; lint clean; shots shots/v-s5)
- [x] S6 Background build and tasks: F28, F27 (d22ee92; interact en studio-dark 206/206 and pt-BR studio-light 205/205 with 5 new F27/F28 checks; contrast 0 fails; lint clean; shots shots/v-s6)
- [x] S7 /btw: F29 (56fb42c; interact en studio-dark 209/209 and pt-BR studio-light 208/208 with 3 new F29 checks; contrast 0 fails; lint clean; shots shots/v-s7)
- [x] S8 Icons and mascot: F37, F38 (ab090dd; interact en studio-dark 211/211 and pt-BR studio-light 210/210 with 2 new F37/F38 checks; contrast 0 fails; lint clean; shots shots/v-s8 incl. icon sheet)
- [x] S9 Layouts: F35 (018e0bb; interact en studio-dark 217/217 with 6 new F35 checks in tools/interact_v.py s9; contrast 0 fails; lint clean; shots shots/v-s9). Also fixed: inactive-window chat selection and tab marks used system inks under a theme frame (dark-on-dark); .swin got the 1 px rim that menus and the palette have
- [x] S10 Motion pass: F30 (5eaba96; interact en studio-dark 220/220 with 3 new F30 checks in tools/interact_v.py s10, which lifts the harness #notrans style to see real transitions; contrast 0 fails; lint clean)
- [ ] S11 Feedback addendum (04/12): F41 tasks dock and F42 changed-files row above the composer (an edit is one quiet line; no Keep or Revert in the chat), F43 one conversation per bot with compaction, F44 inspector tab width and motion, F45 buttons answer at once, F46 sans-serif replies; from addendum 2, F47 one theme for the whole window, F48 live thinking, F49 session rows (meta line, active indicator, needs-action mark); from addendum 3, F50 Usage tab with spend and limit, F51 40 px between turns, F52 one-line hover row, F53 no "not metered here" notes. Do it before S12, which polishes the result.
- [ ] S12 Skills pass: F39, F40, REVIEW-1 defects that still matter
  - Note from Hermes (04/12 01:20), from checking the preview by vision. Fix these here if S4 has not already:
    - (a) pt-BR sidebar truncates the Chats tab ("Convers…") and the project picker ("kotl…").
    - (b) The last transcript line is cut hard by the composer's top edge; add a fade.
    - (c) The transcript has uneven vertical gaps, before the checkpoint row and after the instructions line.
    - (d) On load, the first visible block is a card clipped by the top edge (REVIEW-1 D7).
    - (e) Note from Hermes (04/12 03:35). In the review view (shots/v-s5/en-studio-dark-review.png), the composer cuts the phone thumbnails at the bottom of the chat, and the bottom edge clips the diff's row of buttons.
    - (f) From the S9 vision pass (shots/v-s9): the Default and IDE template thumbnails read alike at 76 px; with the sides swapped the sidebar's search field sits 8 px off the project picker's left edge; the Layouts window has no scrim on purpose (it is a window like Settings and shows the arrangement live behind it); Luisa confirmed it on 04/12, so it is settled and needs no question in HANDOFF-V.
    - (g) Unused CSS left from earlier rounds: .caret::after blink (no JS uses .caret); check and remove in the distill pass.
    - (h) Note from Hermes (04/12 04:10). Simple mode hides the status line (shots/v-s9/simple-light.png). Check that the cost (F26) and the context use can still be reached in Simple, for example from a toolbar item or the composer's model menu, and not only in Advanced.
- [ ] Verify: gates, shots/after-v, V/critique-after.md
- [ ] Hand off: VERIFY-V.md, HANDOFF-V.md

## Log
- V1 start: week 93% used (limit 97%).
- S4 done: week 95% used.
- S9 done (018e0bb): week 96% used.
- S10 done (5eaba96): week 97% used. STOPPED here by the quota rule (97% or more). Next: S11 Skills pass (F39, F40, REVIEW-1 defects and notes a to g above), then Verify and Hand off. HANDOFF-V.md is not written yet on purpose.
- Checks: S9 and S10 changed no existing check; they add s9 (6 F35 checks) and s10 (3 F30 checks) in tools/interact_v.py. s10 removes the harness #notrans style (interact.py HELPERS) for its own page load, because every other check runs with transitions stilled. Log in VERIFY-V.
