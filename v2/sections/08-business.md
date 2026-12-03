## 8. Business model (reversed)

### 8.1 What v1 proposed and why it no longer holds

v1 (ADR 0007): Starter $19, Team $39, Enterprise from $79 per seat per month, BYOK on every plan, plus a managed credit
pool as a margin source. The arithmetic is correct (re-computed in `audit/business-cost.md`: $5.64 Sonnet, $0.289 Haiku,
$11.28 Opus, $22.28 Fable per seat-month on v1's workload; the Haiku figure holds only for prompts up to 100K tokens, above which Haiku 5.5 costs five times as much; see E26), but three facts break the model:

1. The workload behind those numbers (2.0M input and 0.4M output tokens per seat-month) is small for agentic use, and
   Fable already exceeds the $12 managed credit (`audit/business-cost.md`).
2. Reselling or intermediating model usage is barred or needs partner approval: Anthropic (no claude.ai login for third
   parties, no routing of Free/Pro/Max credentials, no paying for or intermediating usage; resale barred without express
   approval), OpenAI (app-server auth never permitted for commercial or hosted services; account resale barred). Gemini
   CLI OAuth tokens may not be reused by third-party tools (`verify/terms.md`, Answer first and T1-T10).
3. Incumbent prices, live on 2026-12-02 (`verify/pricing-landscape.md`):

| Offer | Entry price | What the developer gets | Limits and catches |
|---|---|---|---|
| Android Studio agent | Free (API key, Google One AI Pro or Ultra raise limits) | Agent Mode, MCP, Skills, Compose preview generation, Journeys | Android only; Free tier data used for training (developer.android.com/studio/gemini/feature-comparison, updated 2026-11-05) |
| JetBrains AI | Pro $10/mo = 10 credits at $1; Ultimate $30 = 35 credits | AI chat, Junie, ACP agents (Claude Agent, Codex) in the IDE | Credits run out; IDE-bound (jetbrains.com/help/ai-assistant/licensing-and-subscriptions.html) |
| GitHub Copilot | Pro $10 (1,000 base + 500 flex credits at $0.01) | Agent mode in VS Code, JetBrains, Xcode; CLI with ACP | "Flex allotment" can change; Pro+ $39 for third-party agents (docs.github.com, Copilot billing) |
| ChatGPT with Codex | Free (limited), Go $8, Plus $20 | Codex app, CLI, IDE extension | Per-5-hour message estimates "not fixed" (chatgpt.com/pricing) |
| Claude with Claude Code | Pro $20 monthly ($17 annual), Max $100 | Claude Code CLI and desktop, iOS simulator pane | Weekly and 5-hour limits (claude.com/pricing) |
| Coucou Cloud | $9/mo on the user's own Anthropic key | Companion app, phone approvals; Solo/Pro/Max "coming" | v0.9.1, 2026-12-01 (github.com/Louis-CFM/coucou) |
| Devin Desktop (Windsurf) | Free; Pro $20; Teams $80 flat up to 100 members | Agent IDE, parallel sessions | (windsurf.com/pricing) |

A KMP developer already pays $10-20 a month for an agent and its tokens. v1 asked $19-39 more for a shell around the
same tokens. That is about 2x JetBrains AI Pro and Copilot Pro, for less breadth.

### 8.2 v2 model

Principle: the developer keeps the agent and the plan they already pay for; agent-studio charges for the KMP
verification loop and for team control, never for tokens.

| Plan | Price (hypothesis) | Killer feature | Includes |
|---|---|---|---|
| Free | $0 | Verify a KMP change on Android and iOS in one run, with your own agent | BYOK and local models, ACP agents, one project open, one Android and one iOS target, review by source set, cost ledger, pt-BR/en/es |
| Pro | about $8-10 per month | Parallel agents in worktrees, each verified on devices, with evidence history | Unlimited projects and targets, physical devices (scrcpy), run history and evidence export, scheduled verification runs |
| Team | about $15-20 per seat per month | Shared rules and policies with per-person budgets and an audit trail | Shared rules and scoped allowlists, budget caps per member and per run, audit log export, central billing; SSO later |

No managed provider pool; the v1 `MANAGED_POOL` flag stays off unless a provider partnership allows it.

Unit economics. With BYOK our token cost is zero. Assumptions, to validate: payment processing plus merchant-of-record
tax handling 10% [ASSUMPTION], infrastructure (update feed, crash reports, license and policy sync) $0.50 per paying user
per month [ASSUMPTION].

| Plan | Price | Fees | Infra | Contribution | Margin | Paying users per $100k of annual cost |
|---|---|---|---|---|---|---|
| Pro | $9.00 | $0.90 | $0.50 | $7.60 | 84% | about 1,100 |
| Team | $18.00 | $1.80 | $0.50 | $15.70 | 87% | about 530 seats |

Arithmetic: 100,000 / (7.60 x 12) = 1,096; 100,000 / (15.70 x 12) = 531. The KMP developer population is not published
(`market/kmp-market.md`), so these counts cannot be checked against a market size yet. Read them as the bar the beta must
show a path to, not as a forecast.

### 8.3 Distribution option [INFERENCE]

Developers patch stale-API and device blind spots with skills and MCP servers today (`market/pains.md`). Publishing the
device and grounding tools as a free MCP server for Claude Code, Codex and Junie would put agent-studio's core capability
where developers already work and make the app the best interface to it. Trade-off: it gives away part of the free tier's
value. Decide after the benchmark in section 11: ship it if the app's review, live frames and cost ledger are what beta
users value most; keep the tools in the app if verification itself is the reason they come.

### 8.4 Pilot playbook

- Cohort: 10 KMP developers or 3-5 teams, macOS with Xcode 27, a real KMP app with Android and iOS targets.
- Pilot: 14 days, one project, free, with a 30-minute onboarding call and a feedback form at day 7 and day 14.
- Activation within 48 hours: app installed (notarized), project detected (targets, source sets), AVD and simulator found,
  BYOK key or ACP agent connected, first Run plan green on both platforms, first change reviewed and kept.
- Success: at least 3 device-verified changes per developer per week; at least half of runs use both platforms; at least
  6 of 10 say they would pay about $9 a month.
- Cut: if fewer than 3 of 10 developers run both platforms weekly after two cohorts, or the benchmark in section 11 shows
  no gain, stop or narrow to the MCP server.
