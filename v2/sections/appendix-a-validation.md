## Appendix A. Open validation items

Every item below is unverified today and changes a decision or a number in this report. v1's own list (`synth/FINAL-REPORT.md`,
Appendix A) still applies; its iOS and macOS items (V1-V6, V8-V11) are folded into M1-M4 here.

| ID | Item | How to check | Blocks |
|---|---|---|---|
| M1 | iOS live frames on Xcode 27: frame rate and input latency of `idb video-stream`, ScreenCaptureKit on a Device Hub window, cost of `simctl io screenshot` | `runtime/mac-validate.sh --with-idb` on a Mac with Xcode 27 | ADR 0006, spike S0(a) |
| M2 | iOS Run plan timings on kotlinconf-app: shared framework build, app build, `simctl install`, launch | `runtime/mac-validate.sh --kotlinconf <clone>` | ADR 0014, section 9.3 |
| M3 | Android numbers with GPU rendering on Apple Silicon (gRPC stream fps, touch to frame, emulator RSS) | Re-run `runtime/measure_android.py` and `measure_android_2.py` on the Mac | Section 9.1 |
| M4 | Memory with both platforms running (Gradle, emulator, simulator, Xcode build) on a 16 GB Mac | Activity Monitor or `vm_stat` during one full Run on both platforms | Risk "machine load", memory budget view |
| L1 | Running the user's installed Claude Code from a third-party app | Written confirmation from Anthropic (`verify/terms.md` T3, T11) | Claim "hosts your Claude Code" |
| L2 | Sign in with ChatGPT for a local, then a paid app | Apply for the client ID; partner form for paid use (`verify/terms.md` T4-T6) | Codex sign-in path |
| L3 | GitHub Copilot CLI through an ACP host in a third-party app | Ask GitHub; read the Generative AI Services Terms (`verify/terms.md` T9) | Copilot in the agent picker |
| L4 | kotlin-lsp licence terms for redistribution or bundling | Read the licence and EULA of the release asset | Optional LSP hover mode (ADR 0012) |
| L5 | Product name and mascot (Berilo, Beryl) trademark conflicts | USPTO, EUIPO and INPI searches | Launch |
| K1 | Cursor prices (the pricing page served Grok Build content) | Open `cursor.com/pricing` in a real browser | Section 3 and 8 comparisons |
| K2 | Devin Desktop official prices (third-party summary used) | Official pricing page | Section 3 |
| K3 | Number of KMP developers (not published) | JetBrains Developer Ecosystem 2025 raw tables | Market size in section 8 |
| K4 | Gemini in Android Studio tiers and limits | `developer.android.com/studio/gemini` pricing and quota pages | Section 3 |
| K5 | Apple primary source for Simulator.app retirement in Xcode 27 | Xcode 27 release notes | ADR 0006 premise |
| P1 | The thesis: does the loop beat incumbents on device-verified correctness or time | Benchmark of 10 KMP tasks (section 11.1, steps 2 and 3) | Build gate |
| P2 | Grounding uplift on compile-pass rate | Spike S0(b) | ADR 0015 |
| P3 | Do developers want pinned context over whole-project reading | Ask the pilot users; compare task success | ADR 0002, pain 6 |
| P4 | Willingness to pay for Pro and Team | 14-day pilot with 5 to 10 KMP teams (section 8.4) | Billing, ADR 0007 |
| E1 | Approvals fail open when no handler is set (mutation survived) | Add a release-blocking test; re-run `runtime/mutate.sh` | ADR 0017 |
| E2 | GenUI href forbidden-key check removable without a failing test (mutation survived) | Add the missing test; re-run `runtime/mutate.sh` | ADR 0004 |
| E3 | Streaming markdown with code blocks at agent output rates in SwiftUI | One-day spike on a Mac | ADR 0001 |
