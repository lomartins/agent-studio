# M1: Chat

**Depends on:** M0; ADR 0001, 0002, 0003, 0008; packages AgentKit and L10nKit

**Files touched:**
- `apps/macos/project.yml`
- `apps/macos/KMPAIStudio/App/KMPAIStudioApp.swift` (new)
- `apps/macos/KMPAIStudio/Chat/ChatView.swift`, `ChatViewModel.swift`, `ComposerView.swift`, `ModelSwitcher.swift` (new)
- `apps/macos/KMPAIStudio/Store/Store.swift`, `Migrations.swift` (new)
- `apps/macos/KMPAIStudio/Providers/AnthropicProvider.swift` (new, BYOK HTTP), `KeychainStore.swift` (new)

**Estimated effort:** 6 junior-days

## Goal
A SwiftUI window with sidebar (threads) and chat: the user types a prompt, picks a model, sees the answer stream token by token, can press Stop at any time, and the conversation is saved and searchable after restart. All strings come from `locales/*.json`.

## Prerequisites
- macOS 14+, Xcode 16+, XcodeGen (`brew install xcodegen`).
- An Anthropic API key for manual testing (stored through the app's Settings into Keychain; never in files).
- Read ADR 0002 (store), ADR 0003 (rounds), `packages/agent/README.md`.

## Steps
1. Generate and open the project:
   ```
   cd apps/macos
   xcodegen generate
   open KMPAIStudio.xcodeproj
   ```
   Build once (`Cmd+B`). Expected: empty window builds. [UNVERIFIED on Linux; this step needs a Mac.]
2. Add GRDB: in `project.yml` add the package `GRDB: { url: https://github.com/groue/GRDB.swift, from: "7.0.0" }` and the dependency `- package: GRDB` to the app target; re-run `xcodegen generate`. [UNVERIFIED version: check the latest tag at https://github.com/groue/GRDB.swift/tags and use it.]
3. `Store.swift`: open `DatabasePool` at `~/Library/Application Support/KMPAIStudio/store.sqlite` (create the folder). `Migrations.swift`: migration `v1` creates `threads(id TEXT PK, title, created_at, updated_at)`, `turns(id PK, thread_id FK, started_at, completed_at, stop_reason, rounds)`, `items(id PK, turn_id FK, kind, role, text, json, created_at)`, `usage_events`, `audit_events`, `settings(key PK, value)`, and `CREATE VIRTUAL TABLE items_fts USING fts5(text, content='items', content_rowid='rowid')` plus insert/delete triggers.
4. `KeychainStore.swift`: `save(provider:key:)`, `load(provider:)`, `delete(provider:)` with `SecItemAdd/SecItemCopyMatching/SecItemDelete`, service `KMPAIStudio`.
5. `AnthropicProvider.swift`: implement AgentKit `ModelProvider.complete(_:)` with `URLSession` streaming to the Anthropic Messages API (`POST https://api.anthropic.com/v1/messages`, headers `x-api-key`, `anthropic-version`, body with `stream: true`). Parse SSE lines; return text, tool calls and usage. Model IDs come from `price-table.json` `apiModelId` (currently `null` = [UNVERIFIED]; fill from https://docs.anthropic.com/en/docs/about-claude/models before testing).
6. `ChatViewModel.swift` (`@Observable @MainActor`): owns an `AgentLoop` (`packages/agent/Sources/AgentKit/AgentLoop.swift`) and a `Task` for the current turn. Map events:
   - `turnStarted` -> insert turn row, show "thinking" mascot.
   - `itemStarted` / `itemDelta` -> append text to an in-memory item (not saved yet).
   - `itemCompleted` -> write the item row.
   - `turnCompleted(stopReason, usage, rounds)` -> update the turn row, insert a `usage_events` row, show the stop reason text from L10nKit (`rounds.*` keys).
7. Stop button: `Send` becomes `Stop` while a turn runs; Stop and `Esc` call `currentTask.cancel()`. AgentLoop maps cancellation to `user_cancel` (ADR 0003). The partial item is saved with an "interrupted" flag.
8. `ModelSwitcher.swift`: `Picker` over `PriceTable` rows (display name + price per MTok formatted with L10nKit); default Haiku 5.5 (economy, ADR 0009). Persist per thread.
9. Sidebar: threads ordered by `updated_at`, grouped Today / Yesterday / Earlier (strings from L10nKit), search field querying `items_fts`.
10. Localize: every `Text` uses `l10n.t("key")` with keys already in `locales/*.json` (see `apps/macos/mockup/src/template.html` `data-i18n` for names).
11. Tests: add an app test target `KMPAIStudioTests` with (a) a migration test on an in-memory `DatabaseQueue`, (b) a view-model test using a fake `ModelProvider` that streams 3 deltas and completes, asserting one item row and one usage row, (c) a cancel test asserting `stopReason == .userCancel`.

## Expected result
- Type "hello", press Enter: tokens appear progressively, the turn ends with a usage line (tokens, cost in the active locale's currency format).
- Stop during streaming ends the turn within 1 s with the cancel message; the partial answer stays visible and is marked interrupted.
- Quit and relaunch: thread and messages are there; search finds a word from the answer.

## Troubleshooting
- `401` from the API: key missing or wrong in Keychain; re-enter in Settings. Never print the key in logs.
- No streaming (whole answer at once): the request lacks `stream: true` or the SSE parser waits for the end; parse line by line with `URLSession.bytes(for:)`.
- `SQLITE_BUSY`: use `DatabasePool` (WAL), not `DatabaseQueue`, in the app.
- UI freezes during streaming: append deltas on the main actor in batches (every 30-50 ms), not per byte.
- Strings show keys like `chat.empty.title`: the `locales` folder is not bundled; see `specs/M9-ui-i18n.md` step 2.

## Definition of Done
- [ ] Streaming chat works with BYOK Anthropic; key only in Keychain.
- [ ] Stop/Esc cancels within 1 s; turn saved with `user_cancel`.
- [ ] Threads, items and usage rows persist across restarts; FTS search works.
- [ ] Model switcher defaults to Haiku 5.5 and shows prices from `price-table.json`.
- [ ] 3 app tests pass (`xcodebuild test -scheme KMPAIStudio`), and `./scripts/test-all.sh` still passes.
- [ ] No hardcoded user-facing strings (`rg -n 'Text\("[A-Za-z]' apps/macos/KMPAIStudio` returns nothing).
