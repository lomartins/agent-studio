# track-business: Claude, OpenAI and GitHub Copilot plans, and a 3-tier Business model

Track: W3 business. Author: track-business worker. Language: English. Date of data: 2026-12-02. All prices are USD list, excluding tax, as published on that date. Sources are in sources.md (S1 to S16). Status markers: [INFERENCE] means derived; [UNVERIFIED] means not confirmed from a primary source.

## 1. Executive summary
- The three vendors sell per seat for the chat product and per token for the API. Seat plans bundle a usage allowance; API billing is pure metered.
- Standard business seat price is the same across Claude Team ($20 annual / $25 monthly, S2), ChatGPT Business ($20 / $25, S9), and Copilot Business ($19 per granted seat, S13). Premium seats are $100 to $125 for Claude and ChatGPT. Re-verified live on 2026-12-02 (section 9a, V1 to V7).
- Enterprise: Claude Enterprise is $20/seat plus usage at API rates, 20-seat minimum (S3). ChatGPT Enterprise is quote-only (S9). Copilot Enterprise is $39/seat (S13).
- Resale of managed provider capacity is restricted. Anthropic commercial terms D.4 bar reselling except as approved (S6). OpenAI business terms 3.1 bar reselling account access (S11). Recommendation: BYOK by default; managed pool only after a written partner agreement.
- Proposed plans for the platform: Starter $19/seat, Team $39/seat, Enterprise from $79/seat. Each uses a visible per-workspace meter. Only Team and Enterprise may offer a managed credit pool, and only after the partner gate.
- Cost sample (re-priced 2026-12-02 on Claude 5.5 list prices): a Sonnet 5.5 workload of 2M input tokens (70% cache read), 0.4M output costs about $5.34 in provider tokens; the same load on Opus 5.5 about $10.68; Haiku 5.5 about $0.27; Fable 5.2 about $21.08 [INFERENCE from S4 arithmetic, trace in section 5].

## 2. Current plan map (list prices, 2026-12-02)

| Vendor | Plan | Price | Seat model | Key limits and features | Source |
|---|---|---|---|---|---|
| Anthropic | Free | $0 | individual | limited usage per 5h and weekly | S1 |
| Anthropic | Pro | $17 annual / $20 monthly | individual | more usage than Free, Claude Code, Projects | S1 |
| Anthropic | Max | $100 | individual | 5x Pro usage, $100/mo API credits | S1 |
| Anthropic | Ultra | $200 | individual | no 5h limit (verified), 10x Pro weekly, $200/mo API credits | S1 |
| Anthropic | Team standard | $20 annual / $25 monthly | per seat, 2 to 150 seats | more usage than Pro, Claude Code, central billing, SSO (listed on Team page, 2026-12-02), no training by default, up to $500/mo pooled API credits | S2 |
| Anthropic | Team premium | $100 annual / $125 monthly | per seat | 5x standard usage, mix seats | S2 |
| Anthropic | Enterprise | $20/seat/mo + usage at API rates | per seat, 20-seat minimum, annual | SSO/SCIM, audit logs, Compliance API, spend limits per user and org, retention controls | S3 |
| Anthropic | API | per MTok | metered | Sonnet 5.5 $2 in / $10 out (cache read $0.10); Opus 5.5 $4 / $20 (cache read $0.20); Haiku 5.5 $0.10 / $0.50 (cache read $0.01); Fable 5.2 $8 / $40 (cache read $0.20). Prior 5 generation still listed. | S4 |
| OpenAI | Free | $0 | individual | limited uploads, deep research and Codex | S8 |
| OpenAI | Go | $8/mo | individual | more messages and uploads, may include ads | S8 |
| OpenAI | Plus | $20/mo | individual | expanded messages, projects, Codex | S8 |
| OpenAI | Pro | from $100/mo | individual, 3 usage tiers | up to $500/mo API credits, maximum deep research | S8 |
| OpenAI | Business standard | $20 annual / $25 monthly | per seat, 2 to 200 | SAML SSO, MFA, no training by default, up to $500/mo API credits per workspace, mix seat types | S9 |
| OpenAI | Business premium | $100 annual / $125 monthly | per seat | higher usage | S9 |
| OpenAI | Enterprise | quote | per seat | SCIM, EKM, user analytics, domain verification, RBAC, custom retention | S9 |
| OpenAI | API | per token | metered | pricing page lists many models; not mapped here | S10 |
| GitHub | Copilot Free | $0 | individual | 2,000 completions/mo, limited agent mode | S13 |
| GitHub | Copilot Pro | $10/mo | individual | 1,000 base AI credits, 3rd-party agents (Claude Code, Codex) | S13 |
| GitHub | Copilot Pro+ | $39/mo | individual | 3,900 credits, premium models | S13 |
| GitHub | Copilot Max | $100/mo | individual | 10,000 credits | S13 |
| GitHub | Copilot Business | $19 per granted seat/mo | per seat | 1,900 AI credits per user/mo, policy controls | S13 |
| GitHub | Copilot Enterprise | $39 per granted seat/mo | per seat | 3,900 credits per user/mo, priority models, enterprise features | S13 |
| GitHub | Copilot add-on | $0.04 per premium request | metered | legacy premium-request model (Pro 300, Pro+ 1,500) | S15 |

Limits note: Anthropic and OpenAI describe "unlimited" or usage-based limits with abuse guardrails. The exact caps are dynamic and depend on model and chat length (S1, S5, S8). Do not design quotas on those headline numbers.

## 3. Pricing models compared

- Per seat: predictable, but a light user subsidises a heavy one. Claude and ChatGPT seats bundle usage; GitHub Copilot now meters "AI credits" per seat (S13).
- Per token (API): exact, no subsidy, but the user sees variance. Our own meter must mirror it.
- Credits: pooled allowance, often expiring each cycle (OpenAI API credits expire at cycle end, S9 footnote). Pools make overage easy to explain.
- Resale margin: reselling tokens requires provider approval (S6, S11). A typical margin model is provider list price plus fee; this is [INFERENCE] until a partner contract states it.
- BYOK: user supplies keys; provider bills the user; we charge only a platform fee. Lowest legal risk. Admin visibility is still required (we read usage from our own meter).
- Managed key: we hold the key; we bill tokens. Highest legal exposure (S6, S11).

## 4. Proposed Business plans for the platform

Seat definition for all plans: one named human with login. Service accounts are not seats. Viewers without model calls are free [INFERENCE].

### Starter (1 to 5 seats)
- Price: $19 per seat per month.
- Keys: BYOK only (Anthropic, OpenAI, or GitHub Copilot where permitted; see section 7).
- Credit pool: none. Provider bills the user's own key.
- Routing: default cheap model; escalation rules in section 5 are on by default.
- Overage: not applicable; provider bills directly. Platform shows an estimate only.
- Audit: 30 days of usage events; no SSO.
- Support: community and email.

### Team (2 to 50 seats)
- Price: $39 per seat per month, annual billing; $45 monthly.
- Keys: BYOK at launch. Managed pool gated on a signed provider partner agreement. When the gate opens: $12 per seat per month of pooled credit, valued at provider list price.
- Credit pool: pooled per workspace; unused credit does not roll over (matches S9 policy style).
- Overage: pay-as-you-go at list price plus 15% (managed only); alerts at 75%, 90%, 100% of the pool; hard stop at a workspace spend cap set by admin.
- Admin: per-user spend limit, model allowlist, economy mode toggle.
- Audit: 90 days; CSV export.
- SSO: Google or Microsoft OIDC; SAML not included.

### Enterprise (20+ seats, annual contract)
- Price: from $79 per seat per month, with a 20-seat minimum (aligns with S3).
- Keys: BYOK mandatory for model providers. Data stays under the customer's provider contract.
- Credit pool: negotiated; not offered before the partner gate.
- Overage: contractual; spend limits per user, workspace and org.
- Admin: SAML SSO, SCIM provisioning, RBAC, custom retention (0 to 365 days), audit logs 365 days, export to the customer's SIEM.
- Data residency: via the customer's chosen provider region keys. [UNVERIFIED] for each provider's regional endpoints; check S10 contact-sales note.
- Compliance package: DPA, sub-processor list, security questionnaire. SOC 2 status [UNVERIFIED]; do not claim it until audited.

## 5. Cost-based routing and fallback

Routing (default config, editable per workspace):
1. Classify the task (type and complexity) with a cheap model. Fall back to a rule set if the classifier fails.
2. Default tier: Haiku 5.5 for short edits and lookup; Sonnet 5.5 for most coding.
3. Escalate to Opus 5.5 when the classifier's confidence is below 0.7 or the task touches more than 3 files [INFERENCE: tune with benchmarks in track-cost].
4. Fable 5 only on explicit user request. This mirrors the user's own rule in memory and avoids silent premium spend.

Fallback: on 429 or 5xx, retry the same model once with backoff, then the next provider in the workspace order. Log both attempts as one usage record with a fallback flag.

Overage: at 90% of the pool, switch the workspace to economy mode (cheapest tier) and show a banner. At 100%, pause premium tiers and ask the admin to raise the cap.

Worked example (list prices from S4; 2.0M input tokens per seat per month, 70% cache hit, 0.4M output; [INFERENCE] arithmetic):
- Haiku 5.5 ($0.10 in / $0.50 out, cache read $0.01): $0.27
- Sonnet 5.5 ($2 in / $10 out, cache read $0.10): 0.6M x $2 = $1.20; 1.4M x $0.10 = $0.14; 0.4M x $10 = $4.00; total $5.34
- Opus 5.5 ($4 in / $20 out, cache read $0.20): $2.40 + $0.28 + $8.00 = $10.68
- Fable 5.2 ($8 in / $40 out, cache read $0.20): $4.80 + $0.28 + $16.00 = $21.08 (use only on explicit request)
Cache read multiplier is 0.05x for 5.5 models (Sonnet 5.5 $2 to $0.10; Opus 5.5 $4 to $0.20; verified live). The earlier 0.1x ratio applied to Sonnet 5 only. Earlier cost example (Sonnet 5, $5.48) is superseded [SUPERSEDED] by the 5.5 figures above.

## 6. Billing, metering, reports and audit

Usage event (one per model call; append-only):
- event_id, ts_utc, org_id, workspace_id, user_id, session_id, tool_call_id (nullable), provider, model, price_version, input_tokens, cached_input_tokens, output_tokens, cost_micro_usd (integer), fallback_of (nullable).
- Store cost as integer micro-USD. Do not use floats for money.
- price_version points to a versioned price table, so reports stay reproducible when vendors change prices.

Billing: monthly. Invoice = seats x price + pool overage + managed usage at list plus margin (if the gate is open). Show a running estimate in the UI before each run (see the round-limit and cost ADR in the synthesis).

Reports: per workspace per day, per model, per user; cost per message, per session and per tool call (metrics owned by track-cost).

Audit trail: admin actions (role change, key add or rotate, cap change, model allowlist change, export) written to an append-only log. Include actor, before and after values, IP and timestamp. Chained hashes per workspace make tampering visible [INFERENCE: design choice, not a vendor feature].

Admin controls: spend caps (org, workspace, user), model allowlist, economy mode default, key rotation reminder at 90 days.

## 7. Risks and terms

- Anthropic: commercial terms D.4 bar using the Services to build a competing product, training competing models, or reselling except as Anthropic approves (S6). Our product is a client over the API, not a model; risk is the managed-pool model. Action: no managed Claude pool before written approval.
- OpenAI: business terms 3.1 forbid sharing or reselling account access (S11). Same action: BYOK until a written agreement exists.
- GitHub Copilot: product-specific terms were not retrieved (404, S16). Copilot seats are per GitHub user for GitHub surfaces. Using Copilot as a backend in our app is [UNVERIFIED]. The live product terms (github.com/customer-terms/github-copilot-product-specific-terms, fetched 2026-12-02) contain no resale or BYOK clause in the extract; the docs.github.com URL returns 404. Retention: for Claude Fable 5/5.1/5.2 used via Copilot, Anthropic retains prompts and outputs by default for safety classifiers unless the customer opts out (same terms page). Action: exclude Copilot from BYOK at launch until S16 is read and approved.
- Consumer subscriptions (Claude Pro/Max, ChatGPT Plus/Pro) through third-party apps: [UNVERIFIED]. Do not design around them. The ai-subscription-backends skill in this machine covers the topic; verify before use.
- Privacy and residency: Claude Team and ChatGPT Business say no training on business data by default (S2, S9). Data residency and retention beyond these statements need the DPA [UNVERIFIED]. Enterprise gets custom retention (S3, S9).
- Price changes: vendors say plans and prices are subject to change (S1). Keep the price table versioned and re-check monthly.

## 8. Open questions and contradictions

- Resolved 2026-12-02: Claude Team page lists Single sign-on (SSO) among Team features (S2 live). The S1 matrix SSO "No" applies to Individual columns. Audit logs on Team remain [UNVERIFIED].
- Contradiction: S14 lists audit logs under Copilot Pro+ (individual). S13 shows audit logs as part of Business and Enterprise. Treat Pro+ audit logs as [UNVERIFIED].
- Contradiction: Copilot "premium requests" (S15) vs "AI credits" (S13). Both appear on current docs. Use AI credits for planning, with premium requests as legacy.
- Open for track-cost: confirm cache-hit multipliers and the classifier threshold in section 5.
- Open for track-chat-b: whether Claude Desktop and Codex accept BYOK keys in their current builds. This affects the BYOK story.
- Open for track-ide: which surfaces Copilot can serve (IDE only versus any client).

## 9. Validation checklist
1. Read S16 and resolve the Copilot question (section 7).
2. Re-extract the Anthropic pricing table to capture 5.5 rows (S4).
3. Pull the Claude Team signup page with SSO and audit rows (section 8, first item).
4. Get a written answer from Anthropic and OpenAI partner teams on managed resale before enabling any managed pool.
5. Recompute the section 5 example with live prices before publishing.

Cost and rounds for this worker: about 9 tool rounds, token and USD cost not measured by this runtime.


## 9a. Live re-verification log (2026-12-02, orchestrator standard)
- V1 claude.com/pricing/team: Standard $20 annual / $25 monthly; Premium $100 / $125; "For teams of 2 to 150"; up to $500/mo pooled API credits. CONFIRMED.
- V2 claude.com/pricing/enterprise: US$20/seat/mo + usage at API rates, billed annually, minimum 20 seats. CONFIRMED.
- V3 platform.claude.com/docs/en/about-claude/pricing: 5.5 rows captured (Fable 5.2, Opus 5.5, Sonnet 5.5, Haiku 5.5). Previous file had only 5-generation rows. Mythos 5.2 is listed but not used in this report. CONFIRMED.
- V4 chatgpt.com/business/pricing: Standard $20 annual / $25 monthly; Premium $100 / $125; up to $500/mo API credits per workspace. Promo: sign up by Dec 7 for 2x included usage through Dec 31 [time-limited, not used in pricing]. CONFIRMED.
- V5 docs.github.com/en/copilot/get-started/plans: Pro $10, Pro+ $39, Max $100 (base credits 1,000 / 3,900 / 10,000); Business $19 and 1,900 credits per user; Enterprise $39 and 3,900 credits; extra credits $0.01 each. CONFIRMED.
- V6 OpenAI API pricing (openai.com/business/pricing/#api): per-1M rows captured but model names not mapped in the extract. [UNVERIFIED] mapping of row to model name.
- V7 Copilot product terms: docs.github.com URL returns 404; github.com/customer-terms/github-copilot-product-specific-terms returns content. No resale or BYOK clause found in extract. [UNVERIFIED] for resale.
- Corrections to earlier draft: (a) 5.5 cache read is 0.05x base, not 0.1x; (b) cost example re-priced on 5.5; (c) Team SSO now listed on Team page; (d) Opus default price is $4/$20 for 5.5, not $5/$25.
