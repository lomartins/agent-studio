## 2. What v2 did, and its limits

v1 (harness and brief set up with the Muse Spark agent; seven tracks plus a synthesis, 665 API calls) produced a long report built mostly from documentation and source code.
The owner's critique: no screenshot analysis of the products studied, an executive summary without a product argument,
and a mockup that missed several requirements (files panel, settings, themes, device preview, more chats, install flow;
rebuilt in parallel by a separate agent). v2 was run with Claude Opus 5.5 as reviewer and
Claude Sonnet 5.5 subagents, on 2026-12-02:

| Step | Output (under `v2/`) | Notes |
|---|---|---|
| Critical audit of every v1 track and the synthesis, 4 parallel auditors | `audit/chat.md`, `audit/business-cost.md`, `audit/ide-devices.md`, `audit/design-genui-synthesis.md` | Re-ran the 78 Swift tests in a copy (all pass) plus mutation tests (2 of 4 mutations survive, section 13 E6, E21) |
| Live re-check of v1 claims, prices and terms | `verify/claims.md`, `verify/pricing-landscape.md`, `verify/terms.md` | Every row has a URL and access date |
| Market and pains scan | `market/*.md`, `market/pains.md` (22 pages read, 38 URLs cited), `market/kmp-market.md` | Pain frequencies are a small sample, directional only |
| Official screenshots, vision teardown | `shots/web/` (51 images, reduced; sources in `shots/raw/index-b1.json`, `index-b2.json`), `teardown/notes-b1.md`, `notes-b2.md`, `shots/annotated/` | Marketing images, not runs of the products |
| Runtime measurements on a real KMP app | `runtime/android-measurements.md`, `runtime/run-loop.txt`, scripts | Linux host with KVM; Android only |
| iOS and macOS validation script | `runtime/mac-validate.sh` | Not run: no Mac was reachable from the study host |

Limits that matter for decisions:
- No product was run except the Android emulator path and the Gradle build of `JetBrains/kotlinconf-app` @146e891.
  Competitor UX conclusions come from vendor screenshots and docs, so they show the best case of each product.
- Every iOS number in this report is still unmeasured. The iOS frame source (ADR 0006) is a spike, not a decision.
- The Android emulator ran with SwiftShader software rendering on Linux. CPU numbers do not transfer to Apple Silicon;
  latencies and frame rates are an upper bound for the gRPC path, not a promise [INFERENCE].
- Pain frequencies come from 22 pages read, not a survey. Willingness to pay is untested.
