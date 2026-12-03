# Pricing landscape, 2026-12-02

All values read live on 2026-12-02 from the vendor URLs shown. USD, excl. tax. "[UNVERIFIED]" = not captured.

## 1. Anthropic API (https://platform.claude.com/docs/en/about-claude/pricing)

Per MTok. Cache write 5m / 1h; cache hit.

| Model | Input | Output | 5m write | 1h write | Hit | Batch (50%) in/out |
|---|---|---|---|---|---|---|
| Fable 5.2 | 8 | 40 | 10 | 16 | 0.20 | 4 / 20 |
| Mythos 5.2 | 8 | 40 | 10 | 16 | 0.20 | [UNVERIFIED] |
| Opus 5.5 | 4 | 20 | 5 | 8 | 0.20 | 2 / 10 |
| Sonnet 5.5 | 2 | 10 | 2.50 | 4 | 0.10 | 1 / 5 |
| Haiku 5.5, prompt <=100K | 0.10 | 0.50 | 0.125 | 0.20 | 0.01 | 0.05 / 0.25 [INFERENCE: 50%] |
| Haiku 5.5, prompt >100K | 0.50 | 2.50 | 0.625 | 1 | 0.05 | [INFERENCE: 50%] |
| Fable 5.1 / Mythos 5.1 | 10 | 50 | 12.50 | 20 | 0.25 | |
| Fable 5 / Mythos 5 | 10 | 50 | 12.50 | 20 | 1 | |
| Opus 5, 4.8, 4.7, 4.6, 4.5 | 5 | 25 | 6.25 | 10 | 0.50 | |
| Opus 4.1 | 15 | 75 | | | | |

- Multipliers: write 1.25x (5m) / 2x (1h); hit 0.05x on Sonnet/Opus 5.5, 0.025x Fable/Mythos 5.2, 0.1x Haiku 5.5 and older.
- Batch: "50 percent discount on both input and output tokens"; stacks with caching and data residency. Fast mode not available with Batch.
- Managed Agents sessions: the Batch discount does not apply.

## 2. Claude plans (https://claude.com/pricing, Team & Enterprise tab)

| Plan | Price | Usage | Claude Code | Notes |
|---|---|---|---|---|
| Free | $0 | limited per 5 h and week | No | |
| Pro | $17/mo annual ($200 up front), $20 monthly | "More usage than Free" (1x) | Yes | Fable "paid with usage credits" |
| Max | $100/mo | 5x Pro per 5 h and week | Yes | Fable up to 50% of weekly limit; $100/mo API credits |
| Ultra | $200/mo | no 5-hour limit (verified accounts), 10x Pro weekly | Yes | $200/mo API credits |
| Team standard | $20/seat annual, $25 monthly; 2 to 150 seats | more than Pro | Yes | SSO, central billing, up to $500/mo pooled API credits |
| Team premium | $100 annual / $125 monthly | 5x standard | Yes | Fable 50% of weekly limit on premium seats |
| Enterprise | US$20/seat/mo, annual, 20-seat min, plus usage at API rates | spend limits | Yes | SCIM, RBAC, audit logs, Compliance API, retention controls, IP allowlist, HIPAA-ready |

Footnote on page: "Price and plans are subject to change at Anthropic's discretion." Numeric weekly/5-hour token limits are not published: [UNVERIFIED]. There is no Max 20x tier any more.

## 3. OpenAI

API (https://developers.openai.com/api/docs/pricing.md; input / output / cached input per 1M):

| Model | In | Out | Cached |
|---|---|---|---|
| gpt-5.6-terra | 1.00 | 6.00 | 0.10 |
| gpt-5.6-luna | 0.10 | 0.60 | 0.01 |
| gpt-5.5 (<272K) | 2.50 | 15.00 | 0.25 |
| gpt-5.5-pro (<272K) | 15.00 | 90.00 | - |
| gpt-5.4 (<272K) | 1.25 | 7.50 | 0.13 |
| gpt-5.4-mini | 0.375 | 2.25 | 0.0375 |
| gpt-5.4-nano | 0.10 | 0.625 | 0.01 |
| gpt-5.2 / 5.1 / 5 | 0.875 / 0.625 / 0.625 | 7.00 / 5.00 / 5.00 | |
| gpt-4.1 | 1.00 | 4.00 | |

Columns of the first table (batch/priority) were not recoverable: [UNVERIFIED]. The 5.6-sol, 6.x Astra/Sol/Terra/Luna model names appear in ChatGPT/Codex plan pages (e.g. GPT-6.2 Astra, GPT-6.1 Sol, GPT-6 Luna) but their API prices were not captured: [UNVERIFIED].

ChatGPT plans (https://chatgpt.com/pricing, https://developers.openai.com/codex/pricing.md, https://chatgpt.com/business/pricing):

| Plan | Price | Codex |
|---|---|---|
| Free | $0 | GPT-6 Luna, desktop app, "subject to rollout" |
| Go | $8 | included |
| Plus | $20 | web, CLI, IDE extension, iOS; extend with credits |
| Pro | from $100 ($100, $200, $500 tiers); "no 5-hour limit" | included; Ultrafast mode on $500 tier |
| Business | Standard $20 annual / $25 monthly; Premium $100 / $125 | All Codex features; up to $500/mo API credits per workspace; promo 2x usage through Dec 31, 2026 |
| Enterprise | custom | SCIM, EKM, RBAC, Compliance API, data residency in ten regions |

Codex included usage per 5-hour window (Plus and Standard Business, local messages): GPT-6.2 Astra 6-50; GPT-6.2 Sol 17-180; GPT-6 Astra 5-45; GPT-6.1 Sol 15-160; GPT-6.1 Terra 35-285; GPT-6 Sol 15-150; GPT-6 Luna 350-3,000. Page: "These estimates are not fixed message limits." ChatGPT-sign-in and Codex share limits; API-key sessions "use separate API pricing, not your ChatGPT allowance".

## 4. GitHub Copilot

Individuals (https://docs.github.com/en/copilot/concepts/billing-and-usage/individuals/billing; https://github.com/features/copilot/plans):

| Plan | Price | Base credits | Flex allotment | Total credits | Total value |
|---|---|---|---|---|---|
| Free | $0 | limited | none | allowance via auto model selection; 2,000 completions | |
| Pro | $10 | 1,000 | 500 | 1,500 | $15 |
| Pro+ | $39 | 3,900 | 3,100 | 7,000 | $70 |
| Max | $100 | 10,000 | 10,000 | 20,000 | $200 |
| Student | | allowance; auto model only; unlimited completions | | | |

- 1 AI credit = $0.01. Code completions and next-edit suggestions do not consume credits.
- Business: 1,900 credits per user per month; Enterprise: 3,900; pooled at the billing entity; admins decide whether extra paid usage is allowed (alerts at 75/90/100%). Seat prices ($19 / $39) are v1 figures not re-verified (see claims U02).
- Overage: purchase more credits at $0.01 each. A legacy doc fragment still shows "Purchase additional premium requests at $0.04/request" (300 / 1,500 premium requests per month), i.e. the old premium-request model: treat as superseded.
- Pro+ and Max include delegation to third-party coding agents (Claude, Codex; preview). CLI and agent mode in VS Code, Visual Studio, JetBrains, Eclipse, Xcode.

## 5. Google

Gemini API (https://ai.google.dev/gemini-api/docs/pricing; per 1M, Standard tier): Gemini 4 Carbon $4.00 in / $20.00 out (cache $0.20); Gemini 4 Argon $4 / $20; Gemini 4 Neon $3 / $15 (cache $0.15); Gemini 4 Hydrogen $1.50 / $7.50 (cache $0.075; free tier available); Gemini 3.8 Flash and 3.6 Flash $0.75 / $3.75 through 2026-12-31, then $1.50 / $7.50 from 2027-01-01. Batch and Flex: half of Standard for the model shown; Priority about 3.6x ($7.20 / $36 on the model captured). Search grounding: 5,000 free queries/month then $14 per 1,000.

Gemini CLI limits (https://geminicli.com/docs/resources/quota-and-pricing/): requests per user per day: Code Assist Individual (free) 1,000; Google AI Pro 1,500; Google AI Ultra 2,000; Gemini API key free 250; Workspace Code Assist Standard 1,500; Enterprise 2,000.

Gemini Code Assist: no new Standard/Enterprise purchases after 2026-10-09 (https://docs.cloud.google.com/gemini/docs/codeassist/sunset); per-user quotas page: 6,000 code requests per day, 2 requests per second (https://developers.google.com/gemini-code-assist/resources/quotas). Per-user monthly price for Standard/Enterprise: [UNVERIFIED].

Gemini in Android Studio (https://developer.android.com/studio/gemini/feature-comparison, last updated 2026-11-05):
- Individual: Free, API key, Google One AI Pro, AI Ultra. Same core features (Agent Mode, Next Edit Prediction, MCP servers, Skills, Compose preview generation, Journeys). Differences: rate limits (Limited / Higher / Highest) and context window. Free tier: data used for AI training = Yes; API key, AI Pro, AI Ultra: No.
- Business: via Gemini Enterprise or Google Developer Program; adds Google Cloud terms, VPC Service Controls, private UI access, consolidated billing.
- Page recommends Google Antigravity as the Gemini coding agent "because it provides you with more quota".

## 6. Cursor (https://cursor.com/pricing, https://cursor.com/docs/models-and-pricing)

Pages now render as Grok Build / "The X Subscription" content. Plans: Free (limited), Plus (shown $8/mo, Grok models only), Premium $30/mo (4x Plus; cloud agents, third-party models at API list price from prepaid credit), Super $100/mo (15x Plus), Ultra (50x Plus; price [UNVERIFIED]), Teams, Enterprise. Legacy Cursor plans (Pro, Pro+, Ultra, Start, Teams Standard/Premium) "keep working". Verify in a real browser before quoting: the redirect looks unusual.

## 7. JetBrains AI (https://www.jetbrains.com/help/ai-assistant/licensing-and-subscriptions.html, last modified 2026-10-14)

1 AI credit = $1 USD. Individual: AI Free 3 credits / 30 days; AI Pro $10 = 10 credits; AI Ultimate $30 = 35 credits; Trial 10. Organizations per-user: AI Pro $20 = 20 credits; AI Ultimate $60 = 70; AI Enterprise $60 (quota "on par with AI Ultimate or higher"; undisclosed). Top-up credits valid 12 months. JetBrains Central orgs: shared pool. ACP agents installable from the ACP registry in IDEs 2025.3.2+; JetBrains AI unavailable in China since 2026-07-13.

## 8. Windsurf (https://windsurf.com/pricing)

Free $0 (light quota, unlimited Tab); Pro $20/mo; Max $200/mo; Teams $80/mo flat for up to 100 members (SAML/OIDC SSO; "Use your ChatGPT plan"); Enterprise custom. Checkout links go to app.devin.ai.

## 9. Firebender (https://firebender.com/pricing)

Product ended 2026-10-31. Annual subscribers get automatic prorated refunds. Suggests Codex, Claude Code, OpenCode.

## 10. Observations for v2 (inference)

- [INFERENCE] The market has moved from request counts to credit/dollar pools (Copilot AI credits at $0.01, JetBrains credits at $1, ChatGPT/Codex credits). Per-token cost transparency is table stakes: the product should show dollars per run, not "requests".
- [INFERENCE] Two IDE competitors named in the brief are gone or moved: Firebender ended, Code Assist Standard/Enterprise closed to new buyers. Antigravity is the Google replacement.
