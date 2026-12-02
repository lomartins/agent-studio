# track-cost — progress

Run: W6 cost. Model deepseek-v4-pro. Round budget from run.sh: MAX_TURNS_W=500.

## Recovered state (this is a resume)
- findings.json: DONE (18 findings C01–C18, all evidence-backed, confidence set).
- sources.md: DONE (S1–S9, primary clones at exact HEADs + provider docs).
- REPORT.md: DONE (491 lines, sections 1–15, all PART E + round-limit coverage).
- shared/from-track-cost.md: DONE.

## Done so far
1. Read all shared/from-*.md (orchestrator, business, chat-a, chat-b).
2. Verified the 3 local clones still exist at the HEADs recorded in sources.md.
3. Re-verified every verbatim quote: usage-collection.ts:82, compaction 0.8, Paperclip cost.ts + accounting.ts, CodexPlanGauge rateLimits/read, Coucou turnLimit 25/80 + usageOf.
4. Wrote shared/from-track-cost.md.

## Missing
- none — all deliverables written.

## Next steps
- DONE. Hand off to synthesis (W8).

## Decisions made
- Adopt micro-USD (int64) for money, keep Paperclip exactCents semantics.
- Cache-read 0.05x for 5.5 models; cache-write always charged.
- Routing: cheap default, escalate on confidence < 0.7 (design param, calibrate with eval).
- Round default 25 (read) / 80 (write), own counter in packages/agent.
- Log usageKind per classifier call.
