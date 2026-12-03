# Terms that decide the business model

Accessed 2026-12-02. Quotes are verbatim from the live page. Clause IDs T1..T12.

## Answer first

| Question | Answer | Evidence |
|---|---|---|
| Can our macOS app offer "Sign in with Claude.ai" or route requests through the user's Pro/Max/Ultra credentials? | **No.** Explicitly prohibited for third-party developers | T1, T2 |
| Can it drive the user's own installed, unmodified Claude Code CLI that the user signed in themselves? | **Probably allowed, not explicitly covered.** The only explicit carve-out is for platforms that host the unmodified binary with commercial terms; local launch of the user's own binary is not addressed. Needs written confirmation from Anthropic [UNVERIFIED] | T3, T11 |
| Can it use API keys the user brings (BYOK)? | **Yes**, billed to the key owner | T3 |
| Can it use Codex with Sign in with ChatGPT? | **Yes for open-source / locally hosted apps** after obtaining a client ID; paid or remotely hosted apps must apply via an interest form. Old app-server auth was never permitted for commercial or hosted services | T4-T6 |
| Resale of provider capacity? | Anthropic: barred without express approval (D.4). OpenAI: account resale/lease barred (3.1) | T7, T8 |
| Copilot via third-party clients? | No clause found that permits it; no resale/BYOK clause either. Copilot Business/Enterprise via GitHub Generative AI Services Terms | T9 |
| Gemini via third-party clients? | Prohibited when going through Gemini CLI OAuth with third-party tools | T10 |

## Anthropic

**T1. Claude Code legal page, "Authentication and credential use"** (https://code.claude.com/docs/en/legal-and-compliance)
> "OAuth authentication is intended exclusively for purchasers of Claude Free, Pro, Max, Ultra, Team, and Enterprise subscription plans and is designed to support ordinary use of Claude Code and other native Anthropic applications."

**T2. Same section**
> "Developers building products or services that interact with Claude's capabilities, including those using the Agent SDK, should use API key authentication through Claude Console or a supported cloud provider. Anthropic does not permit third-party developers to offer Claude.ai login into their own applications, or to route requests through Free, Pro, Max, or Ultra plan credentials on behalf of their users. Moreover, developers may not collect, store, or intermediate Claude.ai credentials or session tokens — sign-in to a Claude account must complete through Anthropic's own flow."

**T3. Same section (carve-outs)**
> "This does not restrict how customers provision and manage their own API keys or third-party inference provider credentials ... provided the resulting usage is billed to the key owner under their agreement with Anthropic (or the applicable provider) and is not resold or intermediated as described above. Nor does it prevent an end user from signing in to the unmodified Claude Code binary with their own Claude subscription, including where a platform hosts Claude Code as described under Can customers offer Claude Code in their products? above. Anthropic reserves the right to take measures to enforce these restrictions and may do so without prior notice."

**T3b. Same page, "Can customers offer Claude Code in their products?"**
> "preinstalling or running Claude Code in your products or services (e.g. in hosted sandboxes or other agent infrastructure) requires agreeing to our Commercial Terms of Service and complying with the conditions below: The Claude Code binary must not be modified ... Customers may not pay for, resell, or intermediate Claude usage on their end users' behalf. Each end user must authenticate with their own Anthropic API key, Claude subscription plan credentials, or 3P inference provider credential (Amazon Bedrock, Google Cloud's Agent Platform, Microsoft Foundry)."

**T4a. Agent SDK overview** (https://platform.claude.com/docs/en/agent-sdk/overview)
> "Unless previously approved, Anthropic does not allow third party developers to offer claude.ai login or rate limits for their products, including agents built on the Claude Agent SDK. Use the API key authentication methods described in the Quickstart instead."

**T11. Reading for our case [INFERENCE]**
Spawning the user's own `claude` binary, unmodified, already logged in by the user through Anthropic's flow, without our app reading or storing the OAuth token, is not literally named in T2 and fits the T3 sentence about end users signing in to the unmodified binary. Risks: the app is a "native" experience wrapper; T3b requires Commercial Terms for products that preinstall or run Claude Code in the product; the "ordinary, individual usage" limit assumption on the same page ("Advertised usage limits for Pro, Max, and Ultra plans assume ordinary, individual usage of Claude Code and the Agent SDK"). Validation: ask Anthropic via https://www.anthropic.com/contact-sales (the page itself says "For questions about permitted authentication methods for your use case, please contact sales").

**Consumer Terms** (https://www.anthropic.com/legal/consumer-terms), prohibited conduct:
> "Except when you are accessing our Services via an Anthropic API Key or where we otherwise explicitly permit it, to access the Services through automated or non-human means, whether through a bot, script, or otherwise."
> "You may not share your Account login information, Anthropic API key, or Account credentials with anyone else. You also may not make your Account available to anyone else."

Which terms apply: "Commercial Terms of Service ... for Team, Enterprise, and Claude API users; Consumer Terms of Service ... for Free, Pro, Max, and Ultra users" (code.claude.com legal page).

**T7. Commercial Terms D.4** (https://www.anthropic.com/legal/commercial-terms, "Effective Jun 17, 2025")
> "Customer may not and must not attempt to (a) access the Services to build a competing product or service, including to train competing AI models or resell the Services except as expressly approved by Anthropic; (b) reverse engineer or duplicate the Services; or (c) support any third party's attempt at any of the conduct restricted in this sentence."

Implication: BYOK API keys billed to the user are fine (T3). A managed pool that pays Anthropic and re-bills seats needs written approval.

## OpenAI

**T8. Business Terms 3.1** (https://openai.com/policies/business-terms/)
> "Customer will not share Account access credentials or individual login credentials between multiple users. Customer may not resell or lease access to its Account or any End User Account."
and 3.2: "End User Accounts may only be provisioned to, registered for, and used by, a single End User."
[INFERENCE] These govern ChatGPT Business accounts. Whether API-key resale is covered is not stated in the extract; confirm with counsel.

**OpenAI Terms of Use** (https://openai.com/policies/terms-of-use/) prohibits: "Automatically or programmatically extract data or Output" and "Interfere with or disrupt our Services, including circumvent any rate limits or restrictions or bypass any protective measures."

**T4. Codex app-server** (https://developers.openai.com/codex/app-server, "Auth endpoints")
> "If you've built a local or open-source application using Codex app-server authentication, you can continue using it, though we recommend migrating to Sign in with ChatGPT so users have greater control over and visibility into their usage. ... App-server authentication has never been permitted for commercial or hosted services. We launched Sign in with ChatGPT to support these use cases, and we're excited to see what you build. Join our partner waitlist here."
> "ChatGPT external tokens (chatgptAuthTokens) - experimental and intended for host apps that already own the user's ChatGPT auth lifecycle."

**T5. Sign in with ChatGPT, ChatGPT plan usage** (https://developers.openai.com/siwc/token-sharing-open-source)
> "ChatGPT plan usage is an optional capability within Sign in with ChatGPT. In addition to identity scopes, your open-source app can request permission to use the user's ChatGPT plan for eligible Responses API requests. This does not grant access to their ChatGPT conversations or other account context."
> "These docs explain ChatGPT plan usage for open-source and locally hosted apps. If you're interested in offering it in a paid or remotely hosted app, complete the interest form."
Client IDs: https://developers.openai.com/siwc/request-client-id.

**T6. Codex app-server integration and preview limits** (https://developers.openai.com/siwc/token-sharing-open-source/codex-app-server and /preview-limitations)
> "If your app uses Codex app-server, configure it to send inference requests to the Responses API using an OAuth access token authorized for the user's ChatGPT plan."
Preview limits: "Set store: false and stream: true"; unsupported tools include "Image generation, file search, Code Interpreter, native computer use, hosted MCP/connectors"; "Your app must refresh the OAuth token."

Implication [INFERENCE]: a free or open-source local build of the app can offer ChatGPT sign-in today; a paid closed-source app needs OpenAI's partner approval. Check licence of our app before choosing the path.

**Codex auth** (https://developers.openai.com/codex/auth.md): "ChatGPT desktop app, Codex CLI, and IDE extension support both sign-in methods for local work. Codex cloud requires signing in with ChatGPT." API-key use: "Use API key authentication for programmatic Codex CLI workflows, such as CI/CD jobs." and "API keys are still the recommended default for automation." Enterprise: access tokens "are intended for trusted scripts, schedulers, and private CI runners."

## GitHub

**T9. Copilot terms** (https://docs.github.com/en/site-policy/github-terms/github-terms-for-additional-products-and-features, https://github.com/customer-terms/github-generative-ai-services-terms)
> "For GitHub Copilot Business and Copilot Enterprise license holders who purchase directly from GitHub, your use of GitHub Copilot is governed by the GitHub Generative AI Services Terms. ... For all other GitHub Copilot users, your use of GitHub Copilot is governed by Section J (AI Features) of the GitHub Terms of Service."
Old product-specific terms: "These terms have been deprecated effective 5 March 2026."
No resale, third-party-client or BYOK clause was found in the Generative AI Services Terms extract; Section J of the GitHub Terms of Service was not read: [UNVERIFIED].
Copilot SDK (https://github.com/microsoft/copilot-sdk): "SDK is based on the same model as the Copilot CLI, with each prompt being counted towards your usage allowance." It supports BYOK: "You can configure the SDK to use your own API keys from supported LLM providers (e.g. OpenAI, Microsoft Foundry, Anthropic)". The SDK's licensing terms for redistribution inside a commercial app were not read: [UNVERIFIED].
Copilot CLI over ACP: listed on the ACP agents page as "GitHub Copilot ... (in public preview)" (https://agentclientprotocol.com/overview/agents).

## Google

**T10. Gemini CLI terms** (https://geminicli.com/docs/resources/tos-privacy/)
> "Directly accessing the services powering Gemini CLI (for example, the Gemini Code Assist service) using third-party software, tools, or services (for example, using OpenClaw with Gemini CLI OAuth) is a violation of applicable terms and policies. Such actions may be grounds for suspension or termination of your account."
Supported methods: Google account login in Gemini CLI itself, Gemini Developer API key, Vertex AI key. Gemini API keys fall under the Gemini API Terms (paid vs unpaid; free tier data "Used to improve our products" = Yes on several models, per the pricing page).
Android Studio individual Gemini: a free-tier user's data is used for AI training; an API key is not (https://developer.android.com/studio/gemini/feature-comparison).

## Agent Client Protocol (ACP) adoption

Source: https://agentclientprotocol.com/overview/agents and /get-started/clients.md (accessed 2026-12-02). Protocol versions listed: v1 (latest) and v2 (draft).

- Agents (54 listed): Claude Agent (via Zed's SDK adapter), Codex CLI (via ACP's adapter), Gemini CLI, GitHub Copilot (public preview), Cursor, Junie by JetBrains, Cline, Goose, OpenCode, OpenHands, Kimi CLI, Kiro CLI, Mistral Vibe, Qwen Code, Augment Code, Factory Droid, Docker cagent, Hermes Agent, Poolside, and others.
- Clients/editors: Zed, JetBrains IDEs (ACP registry from 2025.3.2), neovim (CodeCompanion, avante, agentic.nvim), Emacs agent-shell, VS Code via third-party extensions (ACP Client, ACP Pro, Multicoder), Qt Creator, Sublime Text, Unity, Obsidian plugins, Visual Studio via Poolside; desktop clients include Capsule (macOS, "local-first macOS desktop workspace for ACP coding agents ... Claude Code, Codex, Grok"), Volt (macOS, Windows, Linux), Braide, Bellows, ACP UI.
- Not found: Xcode and Android Studio in the clients list: [UNVERIFIED] (not exhaustively searched; Android Studio recommends Antigravity per its page).
- [INFERENCE] ACP lets a macOS app host Codex, Gemini CLI, Claude Agent and Copilot CLI without handling their login tokens. Each agent keeps its own auth, which is the cleanest answer to T2 and T10. But the Claude Agent adapter is built on the Agent SDK, which T4a restricts to API-key auth for third-party products.

## Decision-relevant summary [INFERENCE]

1. Default product path: BYOK API keys (Anthropic, OpenAI, Gemini, Vertex). Permitted by T3 and Gemini/OpenAI docs.
2. ChatGPT-plan login: viable for a locally hosted app after obtaining an OpenAI client ID (T5, T6). Apply early; paid closed-source distribution may require partner approval.
3. Claude subscription login: not available to us as a login option (T2). Offer "use your installed Claude Code" only after written confirmation.
4. Do not build a managed provider pool (T7, T8) without partner approval.
5. Gemini: do not reuse Gemini CLI OAuth tokens (T10).
