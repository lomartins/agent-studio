# Sources (track-business, W3)

Retrieved 2026-12-02 (container clock, -03). Prices are list prices as published on that date, USD, excluding tax. Cache copies are under ~/.hermes/cache/web/ (not part of the repo).

## Anthropic / Claude
- S1 https://claude.com/pricing (Individual, Team & Enterprise, API tabs). Plan prices, usage tiers, Fable usage credits, monthly API credits per plan, feature matrix (SSO, audit logs, data retention, usage analytics, model training opt-out).
- S2 https://claude.com/pricing/team. Team: standard seat $20/seat/mo annual ($25 monthly); premium seat $100 annual ($125 monthly); "for teams of 2 to 150"; up to $500/mo pooled API credits; SSO, audit logs, usage analytics, and custom retention listed as not included on Team in the matrix. Cached: ~/.hermes/cache/web/claude.com-91938da1376b2fe8.cache.md (lines 190-240).
- S3 https://claude.com/pricing/enterprise. Enterprise: $20/seat/mo + usage at API rates, 20-seat minimum, billed annually; SSO/SCIM, audit logs, Compliance API, spend limits per user/org; data retention controls and OTEL monitoring Enterprise-only. Cached: ~/.hermes/cache/web/claude.com-*.cache.md (lines 1-60 region).
- S4 https://platform.claude.com/docs/en/about-claude/pricing. Per-MTok API prices. Used: Sonnet 5 $2 in / $10 out; Opus 5 $5 / $25; Fable 5 $10 / $50; Haiku 4.5 $1 / $5. Cache-hit price shown as $0.20 for Sonnet 5 (0.1x base, see [INFERENCE] in REPORT). Sonnet 5.5, Opus 5.5, Haiku 5.5 rows were not captured in the extract; re-check before use.
- S5 https://support.claude.com/en/articles/11647753-how-do-usage-and-length-limits-work. Usage limits (5h and weekly windows) vs length limits. Page is short; the detailed limits table was not retrieved.
- S6 https://www.anthropic.com/legal/commercial-terms, section D.4 Use Restrictions: no access to build a competing product, no training competing models, no reselling the Services "except as expressly approved by Anthropic"; no reverse engineering.
- S7 Pro/Max/Ultra plans from S1 (Pro $17 annual / $20 monthly; Max $100; Ultra $200). Ultra was listed on the pricing page with "10x Pro usage every week".

## OpenAI / ChatGPT
- S8 https://openai.com/chatgpt/pricing/. Individual: Free $0, Go $8, Plus $20, Pro from $100 (three usage tiers). Business and Enterprise tabs. Pro includes up to $500 monthly API credits (conditions apply).
- S9 https://chatgpt.com/business/pricing. Business: Standard seat $20/mo annual ($25 monthly); Premium seat $100/mo annual ($125 monthly); SAML SSO, MFA; no training on business data by default; up to $500/mo API credits per workspace. Enterprise: contact sales; SCIM, EKM, user analytics, domain verification, RBAC, custom retention.
- S10 https://openai.com/api/pricing/. Per-MTok API pricing (tiers not mapped to model names in this extract). Enterprise: data residency and Scale Tier via sales.
- S11 https://openai.com/policies/business-terms/. Section 3.1: no sharing or reselling access to the Account. Section 5.2: third-party audit reports on request. Definition of Usage Limits.
- S12 Help-center reference cited on S9: ChatGPT Team/Business is for "teams of 2 to 200 employees" (help.openai.com article 8792828, not fetched directly; quoted from S9 page footnote).

## GitHub Copilot
- S13 https://docs.github.com/en/copilot/get-started/plans. Free, Pro $10, Pro+ $39, Max $100 (individual); Business $19 per granted seat per month (1,900 AI credits per user per month); Enterprise $39 per granted seat per month (3,900 credits). Copilot access for Enterprise Cloud: $0 for licensed users, $10/user/mo standalone.
- S14 https://github.com/features/copilot/plans. Pro/Pro+/Max feature list; Pro+ lists audit logs in the individual column (see Contradictions in REPORT). Footnote: SAML SSO for organizations on GitHub Enterprise Cloud.
- S15 https://docs.github.com/en/copilot/concepts/billing/copilot-requests. Legacy premium-request model: Pro 300 requests/mo, Pro+ 1,500/mo, additional requests $0.04 each. Coexists with "GitHub AI Credits" in S13. Treat as in transition.
- S16 https://docs.github.com/en/site-policy/github-terms/github-copilot-product-specific-terms. HTTP 404 at retrieval time. GitHub Copilot product terms NOT verified.

## Not retrieved (gaps)
- Claude Team/Enterprise DPA and data-retention defaults beyond the pricing matrix.
- OpenAI Business data-residency and retention specifics (only S9 summary).
- GitHub Copilot resale, third-party client, and BYOK terms (S16 was 404).
- Consumer Terms (Claude Pro/Max, ChatGPT Plus/Pro) on using subscriptions through third-party apps. Must be checked before any design relies on it.


## Re-verification (2026-12-02, second pass)
- S17 https://claude.com/pricing/team (re-fetched 2026-12-02): Standard $20/$25; Premium $100/$125; 2 to 150 teams; SSO listed; $500/mo pooled API credits. Supersedes S2 wording on SSO.
- S18 https://platform.claude.com/docs/en/about-claude/pricing (re-fetched 2026-12-02): 5.5 rows: Sonnet 5.5 $2/$10, cache read $0.10; Opus 5.5 $4/$20, cache read $0.20; Haiku 5.5 $0.10/$0.50, cache read $0.01; Fable 5.2 $8/$40, cache read $0.20. Batch rows at roughly half (Sonnet 5.5 $1/$5). Supersedes S4 for current models.
- S19 https://chatgpt.com/business/pricing (re-fetched 2026-12-02): as S9; promo banner dated Dec 7 / Dec 31.
- S20 https://docs.github.com/en/copilot/get-started/plans (re-fetched 2026-12-02): Pro/Pro+/Max/Business/Enterprise as in S13, plus Copilot access $10 standalone.
- S21 https://github.com/customer-terms/github-copilot-product-specific-terms (fetched 2026-12-02). Replaces S16 (404 on docs URL). Retention footnote for Claude Fable 5 family.
- S22 https://openai.com/business/pricing/#api (fetched 2026-12-02): per-1M rows; model names not mapped in extract [UNVERIFIED].
- Cached copy of re-verification extracts: ~/.hermes/cache/scratch/business-reverify.json (not part of repo).
