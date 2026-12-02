# ADR 0008: Telemetry and privacy

## Status
Accepted (W8 synthesis, 2026-12-02).

## Context
- Users paste proprietary code, logs and device screenshots. Keys may be BYOK (ADR 0007). Coucou's stated rules: no telemetry, secrets in Keychain, never overwrite `~/.claude/settings.json` without a dated backup, merge, diff and confirmation (track-chat-b REPORT section 3, coucou f374e781).
- We still need cost metering (ADR 0009), admin audit for Team/Enterprise (ADR 0007, M3) and crash diagnostics for a 1000-developer beta (`docs/mvp-1000-devs.md`).
- Provider data handling differs per provider and plan (track-business REPORT section 7, including the Anthropic Fable prompt retention note). Our app must not add a second copy of user content on our servers.

## Decision
1. Local-first. Usage ledger (`usage_events`) and audit log (`audit_events`) live in the local store (ADR 0002). Starter never sends them anywhere.
2. Product telemetry is opt-in, off by default (`config.json` `telemetry.enabled: false`, `config/config.schema.json`). When on, it sends counters only: app version, OS version, feature-used counters, error codes, durations, round counts, stop reasons. Never prompt text, model output, code, file paths, repo names, device screenshots, keys or emails.
3. Team/Enterprise: the workspace server receives metadata-only usage events (timestamp, user id, workspace id, model key, token counts, micro-USD, stop reason, price table version). No content.
4. Crash reports: opt-in, symbolicated stack traces only; breadcrumbs exclude user content. Provider choice deferred to M0/M1 [INFERENCE; validate the vendor's data retention page before choosing].
5. Keys: macOS Keychain only (`kSecClassGenericPassword`, service `KMPAIStudio`, account = provider id). Never in `config.json`, logs or the store.
6. Logs: OSLog with `privacy: .private` for any user-derived value; device logs (logcat, simctl log) stay in memory and on screen unless the user exports them.
7. A "What we collect" screen in Settings lists every field, generated from the telemetry event schema so it cannot drift.

## Considered alternatives
- Always-on anonymous analytics (common in Electron apps): rejected; trust is the product for code tools and the brief demands privacy.
- No telemetry at all (Coucou): simplest, but leaves the 1000-dev beta without crash or funnel data; opt-in counters are the compromise.
- Server-side conversation storage for sync: rejected for MVP; adds a content copy, data residency scope and breach risk.

## Consequences
- Beta metrics depend on opt-in rate; the beta form asks testers to opt in and explains the fields.
- Enterprise data residency questions are limited to metadata on our side; content residency is the provider's (documented per provider in `docs/business-plans.md`).
- Every new telemetry field needs a schema change and appears in the Settings list automatically.

## Links to code and sources
- `config/config.schema.json` (telemetry block), `packages/agent/Sources/AgentKit/UsageEvent.swift`
- agent-studio `track-chat-b/REPORT.md` section 3 (Coucou privacy rules, Keychain BYOK `ClaudeService.swift` L6)
- agent-studio `track-business/REPORT.md` sections 6-7 (audit, retention, provider terms)
- Apple Keychain Services: https://developer.apple.com/documentation/security/keychain_services ; OSLog privacy: https://developer.apple.com/documentation/os/logging
- Related: ADR 0002, ADR 0007, ADR 0009
