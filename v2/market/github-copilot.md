# GitHub Copilot (JetBrains / Android Studio and Xcode)
Accessed 2026-12-02. Tags: [INFERENCE] = reasoned, not sourced; [UNVERIFIED] = not confirmed on a live primary page.

- **Vendor:** GitHub / Microsoft.
- **Version:** Copilot in Xcode coding assistant: public preview from Xcode 27.3 beta, announced 2026-11-04 (https://github.blog/changelog/2026-11-04-github-copilot-is-now-available-in-xcodes-coding-assistant/); separate Copilot for Xcode extension remains (https://github.com/github/CopilotForXcode). JetBrains plugin version: [UNVERIFIED].
- **Platforms:** Xcode (27.3 beta needs macOS Tahoe 26.6+), JetBrains IDEs incl. Android Studio, VS Code, others.
- **Pricing (https://docs.github.com/en/copilot/get-started/plans):** Free $0; Pro $10/mo (1,500 AI credits incl. 500 flex); Pro+ $39 (7,000); Max $100 (20,000); Business $19/seat (1,900); Enterprise $39/seat (3,900). All plans supported in Xcode.
- **KMP-relevant:** Xcode side = chat/agent mode in both extension and native assistant; Android Studio side = Copilot plugin agent mode. No device/emulator loop documented [UNVERIFIED]. KMP awareness: none documented.
- **Agent model:** agent mode with tool calls; history missing in Android Studio agent at time of issue (https://github.com/microsoft/copilot-intellij-feedback/issues/219).
- **Privacy/BYOK/local:** [UNVERIFIED].
- **Strengths:** (1) only vendor present in both Xcode and Android Studio; (2) cheap entry ($10); (3) one account across IDEs.
- **Complaints:** (1) no History in JetBrains Agent Mode: https://github.com/microsoft/copilot-intellij-feedback/issues/219 ; (2) premium credits metering (credit model with "flex" credits) [INFERENCE from plans page]; (3) Xcode integration still preview/beta [from changelog]. Third-party complaint links beyond #1: not found.
- **TABLE STAKES:** conversation history, agent mode, multi-IDE sync of account, model choice.
- **WEAKNESS = OPENING:** two disjoint integrations with no shared project memory or cross-platform build/run view; no mobile device loop.
