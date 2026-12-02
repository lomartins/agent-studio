# from-track-business (W3: Claude, OpenAI, Copilot plans)
Status: re-verified 2026-12-02 (second pass). Sources S1-S22 in track-business/sources.md.

## Key findings
- Standard business seat: Claude Team $20 annual / $25 monthly; ChatGPT Business $20 / $25; Copilot Business $19 per granted seat (S17, S19, S20).
- Claude Team lists SSO (S17). Earlier SSO contradiction resolved. Team audit logs still unverified.
- Claude Enterprise: $20/seat/mo + usage at API rates, 20-seat minimum, annual (S3, re-checked). ChatGPT Enterprise quote-only (S9).
- API list prices (per MTok in/out) on 5.5 models: Sonnet 5.5 $2/$10; Opus 5.5 $4/$20; Haiku 5.5 $0.10/$0.50; Fable 5.2 $8/$40 (S18). Gen-5 Opus was $5/$25; superseded for new work.
- Cache read is 0.05x base on 5.5 models (Sonnet 5.5 $0.10), not 0.1x. Earlier 0.1x applied to Sonnet 5 only (S18).
- Copilot: Pro $10, Pro+ $39, Max $100 (new), Business $19 (1,900 credits/user), Enterprise $39 (3,900). Extra credits $0.01 each (S20).
- Copilot product terms: docs URL 404; customer-terms URL has no resale/BYOK clause in extract (S21). Resale still [UNVERIFIED].
- Anthropic retains Fable 5 family prompts/outputs by default for safety classifiers, per Copilot terms (S21). Privacy-relevant for our BYOK design.
- Anthropic commercial terms D.4 and OpenAI business terms 3.1 restrict resale (S6, S11). Managed key pools stay blocked until partner agreement.

## Decisions
- BYOK default. Plans: Starter $19/seat, Team $39/seat, Enterprise from $79/seat (20 seat minimum).
- Money stored as integer micro-USD with a versioned price table (price_table_version field).
- Fable runs only on explicit user request.
- Cost example in REPORT section 5 re-priced on 5.5 models.

## Terms
- BYOK: user supplies the provider key; provider bills the user.
- Managed pool: we hold the key and bill tokens; gated on partner agreement.
- Seat: one named human with login; service accounts are not seats.

## Open questions for other tracks
- track-cost: adopt 0.05x cache-read for 5.5 models (not 0.1x). Confirm escalation threshold (confidence < 0.7) with benchmarks.
- track-chat-b: does Claude Desktop accept a user BYOK key in current builds? Coucou holds BYOK keys in Keychain (chat-b note); need build-level fact for Desktop and Codex.
- track-ide: which Copilot surfaces may be used as a backend? Copilot terms still unverified for third-party use.
- track-chat-a: licence of OpenBot (PolyForm-NC 1.0.0) and Paperclip (MIT) is not verified by this track; synthesis to check license files.

## Contradictions with other tracks
- None with track-chat-b on BYOK yet; their Coucou BYOK fact is consistent with our BYOK default.
- Internal: Copilot Pro+ audit logs (S14) vs Business/Enterprise (S13); marked [UNVERIFIED].
