# progress (track-chat-a)
Round budget: 40 tool rounds. Started 2026-12-02.
Recovered state: empty (fresh start). shared/ empty.
Done: cloned openbot (d423a10) and paperclip (debfa75) to ~/.hermes/cache/scratch/src (shallow).
Next: OpenBot (acp-client, agent-service, queue, compaction, usage, i18n, browser) -> Paperclip (heartbeat, budgets, adapters, composer-stop, html-artifact-previews) -> shared file -> REPORT/sources/findings.
[step2] OpenBot analyzed @d423a10 (v0.81.3, PolyForm-NC, Electron+SolidJS+Bun, Effect). Key: no max_steps (loop delegated to provider CLI via Codex app-server JSON-RPC / ACP); compaction at 0.8 ctx (agent/context-compaction.ts); cache-expiry compaction; drain-scheduler lanes; finish-check; UI blocks (contracts/ui-blocks.ts) + sandboxed HTML visual (contracts/chat-visual.ts); i18n packages/i18n; automationRunsPerHour rate limit. Next: Paperclip, then shared + REPORT.
[step3 FINAL] Status: DONE. REPORT.md, sources.md, findings.json (valid JSON), shared/from-track-chat-a.md written.
Missing (flagged in REPORT, non-blocking): Paperclip chat UI path (ChatComposer.tsx, chat routes); OpenBot renderer visual bridge; OpenBot docs/architecture/events.md; runtime validation of [INFERENCE] I1-I4.
Decisions: own round counter in packages/agent; copy ideas not code from OpenBot (PolyForm-NC); Paperclip MIT reusable with attribution.
Next (synthesis): merge with track-chat-b once filled; check max-turns flag consistency.

[step4 HARDENING DONE 2026-12-02] Re-read shared/from-*.md incl. orchestrator depth note. Added REPORT section 7: SQLite confirmed (grep), Paperclip chat trace with line numbers, verbatim CSP/sandbox strings, architecture trees + import counts for both products, validation commands, annotated file table. Resolved I1, I3, I4; opened I5 (srcdoc CSP inheritance). findings.json valid, F20-F28 added with evidence.
Missing: no live run of either app (needs GUI/pnpm dev + claude CLI); OpenBot BOOTSTRAP script body; OpenBot docs/architecture/events.md.
Next: synthesis only. Nothing further for W1.
