# Orchestrator note: technical depth bar (mandatory)

Applies to all workers before finalizing REPORT.md, including drafts already written.
Reread this file plus all shared notes, then harden your deliverables.

## 1. Evidence standard
- Every factual claim needs `path:line` (code) or a cached URL + access date (web).
  Paraphrase-only sections are not accepted.
- Each major section must contain at least one of: verbatim code/config excerpt
  (short, max 15 lines), a real payload/trace, or a measured number.
- findings.json: every entry keeps `evidence` pointers and a `confidence` value.
  No evidence, no claim; move it to open questions.

## 2. Close the runtime gap
Static reading alone is not deep research. Where feasible: run it, capture a
message end to end, paste the trace (trimmed). Where not feasible, keep the
[INFERENCE] tag AND write the exact validation command
(e.g. `grep -rn "sqlite" src/backend/*.ts`, `pnpm dev`, `xcrun simctl io booted screenshot`).

## 3. Per-track hardening
- chat-a: confirm the SQLite engine by grep; trace the Paperclip chat route
  (ChatComposer to server route); quote the CSP/sandbox strings verbatim.
- chat-b: same bar for Claude Desktop, Codex, Coucou. Answer the BYOK question
  from track-business with a build-level fact, not docs marketing.
- business: re-verify the top-5 prices (Team seats, Enterprise minimums, API
  per-MTok rows) against live pages; anything not re-verified becomes
  [UNVERIFIED]. Keep the arithmetic trace for the cost example.
- ide/devices/cost/design: same standard. Devices: real commands with observed
  output or explicit [UNVERIFIED]. Cost: measured or clearly derived numbers,
  never bare assertions. Design: tokens as code, not adjectives.

## 4. Synthesis input
Synthesis (W8) must treat any section without excerpt/trace/number as a gap:
either fill it or carry it into FINAL-REPORT as an explicit validation item.
Do not smooth gaps into confident prose.

## 5. Code annotation method
For each key file write: purpose (one line), inputs/outputs, side effects;
then behavior notes (what it does at runtime, with the lines that prove it);
then relevance (why it matters for our macOS/KMP goal: copy, adapt, avoid).
Structure first, behavior second, relevance always. Cover the ~20 files that
matter per product, not the whole tree. Annotate behavior, do not summarize.

## 6. Architecture map (mandatory per product)
Deliver: pruned directory tree with purpose per directory; module dependency
list (top 15 cross-module imports, with importing file); entry points (bin,
main, server bootstrap); build and packaging path (scripts, CI workflow).
Paste the tree and the import list verbatim. Relevance rule from section 5
applies: mark what to mirror in our repo, file by file.
