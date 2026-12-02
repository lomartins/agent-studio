# Milestones M0-M9

Order is the implementation order. Effort is junior-days for one developer, from each spec. "Package ready" means the Swift package and its tests already exist in this repo; the remaining work is app wiring.

| # | Milestone | Spec | Depends on | Effort | Owner role | State at generation |
|---|---|---|---|---|---|---|
| M0 | Repo and ADRs | `specs/M0-repo-and-adrs.md` | none | 1 | any | ADRs 0001-0012 written; `scripts/test-all.sh` passes |
| M1 | Chat | `specs/M1-chat.md` | M0 | 6 | macOS dev | not started (app shell) |
| M2 | Agents with configurable rounds | `specs/M2-agents-configurable-rounds.md` | M1 | 2 | macOS dev | AgentKit package ready, 30 tests |
| M3 | Unified billing | `specs/M3-unified-billing.md` | M1, M2, M7 estimator | 5-7 (+3-5 provider billing) | backend + macOS | price table, usage events ready |
| M4 | Android devices | `specs/M4-android-devices.md` | M1 | 5 (week-1 MVP 2) | macOS dev | DeviceKit Android adapter ready |
| M5 | iOS devices | `specs/M5-ios-devices.md` | M1, M4 protocol | 5 (week-1 MVP 3) | macOS dev with a Mac + Xcode | DeviceKit iOS adapter ready |
| M6 | GenUI | `specs/M6-genui.md` | M1, M2 | 5 | macOS dev | GenUIKit package ready, 22 tests |
| M7 | Cost and performance | `specs/M7-cost-and-performance.md` | M2, M3 | 4 | macOS dev | estimator + price table ready |
| M8 | Design, mockup, mascot | `specs/M8-design-mockup-mascot.md` | M1 | 4 | macOS dev + designer review | HTML mockup done; app port pending |
| M9 | UI i18n | `specs/M9-ui-i18n.md` | M1, M8 | 3 | macOS dev + native reviewers | L10nKit ready, 17 tests; pt-BR/en/es dictionaries done |

Total: about 40-47 junior-days for M0-M9 (sum of the efforts above, upper bound includes M3 provider billing).

Critical path to the closed beta (`docs/mvp-1000-devs.md`): M0 -> M1 -> M2 -> M4 -> M5 -> M8 -> M9. M3 and M6 can run in parallel with M4/M5 by a second developer.

Each spec has: Goal, Prerequisites, numbered Steps with commands, Expected result, Troubleshooting, Definition of Done. A milestone is done only when every DoD box is checked and `./scripts/test-all.sh` passes.
