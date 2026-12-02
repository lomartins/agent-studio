# ADR 0001: Native SwiftUI vs Tauri vs Electron

## Status
Accepted (W8 synthesis, 2026-12-02).

## Context
- Target: a lightweight, stable, macOS-native app for KMP developers that spawns local tools (adb, emulator, `xcrun simctl`, idb_companion, Gradle, the user's `claude`/`codex` CLIs) and shows chat, devices and GenUI.
- Evidence from the surveyed products:
  - Claude Desktop is Electron + Vite: `resources/app.asar` holds `.vite/build/index.pre.js` (main) and a 5.2 MB shared chunk `index.chunk-BOXWZA6T.js` (track-chat-b REPORT section 1.2, static read of `@ant/desktop` 1.24012.9). Measured on this host: the Linux repackage `/opt/claude-desktop` is 214 MB on disk (`du -sh`, 2026-12-02). macOS bundle size not measured [UNVERIFIED; validate with `du -sh /Applications/Claude.app` on a Mac].
  - Coucou is native Swift 6 SwiftUI + AppKit with XcodeGen (`NotchBuddy/project.yml`), and uses Tauri 2 only for Windows/Linux (`windows/`) (track-chat-b REPORT section 3, coucou f374e781). Its release path is XcodeGen -> Release build -> notarytool -> staple (`scripts/release.sh` L93-131).
  - Paperclip and OpenBot are web stacks (React UI + Node server; OpenBot uses `node:sqlite`, `src/backend/agent-data/agent-database-host.ts:4,113`) (track-chat-a).
- macOS-only features we need: ScreenCaptureKit for Simulator capture (ADR 0006), Keychain, TCC prompts, Sparkle updates, a menu-bar-quality feel.

## Decision
1. Native SwiftUI app, macOS 14+, Swift 6, AppKit where SwiftUI lacks an API. No Node, Electron or web runtime in the shipped app.
2. Logic lives in Swift packages (AgentKit, GenUIKit, DeviceKit, L10nKit) that are Foundation-only so they build and test on Linux in Docker as well as on macOS.
3. Web content only in two sandboxed places: the WKWebView escape hatch for MCP Apps `ui://` (ADR 0004) and nowhere else. The HTML mockup is a design reference, not shipped code.
4. Distribution: Developer ID signed, hardened runtime, notarized, outside the Mac App Store, no App Sandbox (we spawn developer tools). Updates via Sparkle 2 (EdDSA-signed appcasts).

## Considered alternatives
- Electron (Claude Desktop's choice): one codebase for three OSes and the richest web ecosystem; rejected for footprint (214 MB measured for the Linux repackage, plus a bundled Chromium per app) and because ScreenCaptureKit, Keychain and TCC would need native modules anyway.
- Tauri 2 (Coucou's choice for Windows/Linux): smaller than Electron because it uses the system WebView, Rust backend; rejected for macOS because the UI would still be web, the agent/devices logic would be Rust or a sidecar, and we would maintain a JS/Rust/Swift triangle for macOS-only features. Kept as the documented path if Windows/Linux become a goal.
- Kotlin Multiplatform + Compose Multiplatform desktop (dogfooding KMP): considered; rejected for MVP because Compose Desktop on macOS runs on the JVM (startup and memory cost) and lacks first-class ScreenCaptureKit/Keychain access without JNI/JNA bridges [INFERENCE; validate by measuring cold start and RSS of a Compose Desktop hello-world packaged with `./gradlew packageDmg`].
- Coucou-style TypeScript sidecar ("brain/") for the agent loop: rejected for footprint and for a second runtime to sign and update (decisions.md B2).

## Consequences
- macOS only at launch. Windows/Linux would need a new shell (Tauri path) reusing only specs and JSON contracts.
- The team needs Swift/SwiftUI skills; juniors follow the specs and the package tests.
- All UI strings and tokens are shared with the mockup through JSON/CSS files, not code (ADR 0010, 0011).
- Footprint targets (cold start, idle RAM) are set in `docs/architecture.md` and measured in M7; they are targets, not measurements, until the app exists.

## Links to code and sources
- agent-studio `track-chat-b/REPORT.md` sections 1.2 (Claude Desktop Electron evidence), 3 and 10.3 (Coucou SwiftUI + XcodeGen + release path)
- agent-studio `track-chat-a/REPORT.md` sections 2.2, 7.1 (Paperclip, OpenBot stacks)
- `packages/*/Package.swift` (Foundation-only packages; tests pass on Linux Docker swift:latest 6.4.3, 2026-12-02)
- Sparkle: https://github.com/sparkle-project/Sparkle README "Updates are verified using EdDSA signatures and Apple Code Signing" (accessed 2026-12-02)
- XcodeGen (MIT per GitHub license API): https://github.com/yonaskolb/XcodeGen (accessed 2026-12-02)
- Apple notarization: https://developer.apple.com/documentation/security/notarizing-macos-software-before-distribution (cited by track-devices S-41)
