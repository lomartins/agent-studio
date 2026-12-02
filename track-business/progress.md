# progress (track-business, W3)

## Recovered state (session start, 2026-12-02)
- Prior run had REPORT.md, sources.md, findings.json, shared note. Not redone.
- Gap list from prior run: Copilot terms 404; 5.5 prices missing; OpenAI model mapping missing.

## Done this pass
- [x] Read shared/ and recovered state.
- [x] Live re-verification of Claude Team, Enterprise, API pricing (5.5 rows), ChatGPT Business, Copilot plans, Copilot customer terms (S17 to S22).
- [x] Corrected cost example to 5.5 prices (Sonnet 5.5 $5.34, Opus 5.5 $10.68, Haiku 5.5 $0.27, Fable 5.2 $21.08). Trace in REPORT section 5.
- [x] Resolved Team SSO contradiction (SSO listed on Team page).
- [x] Corrected cache-read multiplier to 0.05x for 5.5 models.
- [x] REPORT.md: validation log V1-V7 appended (section 9a).
- [x] sources.md, findings.json (B6, B9-B11 updated; B12-B17 added).
- [x] shared/from-track-business.md rewritten (own file only).

## Missing / open
- OpenAI API per-model name mapping (S22 extract has no model names) [UNVERIFIED].
- Copilot resale and BYOK terms [UNVERIFIED].
- Claude Team audit logs [UNVERIFIED].
- Consumer ToS for third-party app use of subscriptions [UNVERIFIED]; legal check needed.
- SOC 2 / attestations not verified.

## Cost and rounds (this pass)
- Rounds: 6 tool rounds (state read, 2 web extracts, 2 python edits, shared/progress writes). Limit 25.
- Tokens and USD: not reported by this runtime. Not measured; no figure quoted.

## Next steps
1. Confirm OpenAI model-to-price mapping on the OpenAI API pricing page.
2. Resolve Copilot resale clause via the Copilot terms full text.
3. Synthesis: reconcile 5.5 cache multiplier with track-cost.
