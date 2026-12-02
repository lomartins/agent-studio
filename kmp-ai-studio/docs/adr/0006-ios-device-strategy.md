# ADR 0006: iOS Simulator strategy

## Status
Accepted (W8 synthesis, 2026-12-02).

## Context
There is no public Apple API to host the Simulator view in a third-party window (track-devices section 1). Options: `simctl io screenshot` polling (1-3 fps), `idb video-stream` (idb `50f9342`), ScreenCaptureKit window capture (SimStream `e42485c`: SCStream to VTCompressionSession; needs Screen Recording and Accessibility TCC permissions). `simctl` and `idb` were NOT run on the research host (Linux); all iOS commands are [UNVERIFIED] until M5 step 9 on macOS. Physical iOS mirroring has no sanctioned third-party API.

## Decision
1. Week 1 (M5): `xcrun simctl list devices available -j`, `boot`, `shutdown`, `io <udid> screenshot <path>` polling, `openurl`, `spawn <udid> log stream`, `install`, `launch`; input through `idb ui tap|swipe|text|button --udid <udid>`.
2. Live view (M5 stretch): ScreenCaptureKit capture of the Simulator window to an `AVSampleBufferDisplayLayer`; touch forwarded to idb. Fallback: poll.
3. Require Xcode and an installed runtime; never ship runtimes.
4. App is Developer ID signed, notarized, no App Sandbox (ADR 0001), so simctl/idb can spawn.
5. First-run onboarding explains the two TCC prompts; the app works without them (poll mode).
6. Mirrored Simulator window is the day-0 escape hatch (zero code).

## Considered alternatives
- `idb video-stream`: needs companion + Python tooling; kept as an option, not the default.
- Physical iPhone mirroring: rejected (no API).
- Embedding Simulator via private frameworks: rejected (unsupported, breaks per Xcode release) [INFERENCE].

## Consequences
- Poll mode is 1-3 fps (source value `simctl-poll`).
- iOS input depends on idb (Homebrew + pip); `idb` absence must surface a clear error, `DeviceError.commandFailed`.
- Apple Silicon: runtimes must match host arch [INFERENCE].

## Links to code and sources
- `packages/devices/Sources/DeviceKit/IOSSimulatorController.swift`, spec `M5-ios-devices.md`
- track-devices sections 2.3, 4, 6, 7.1; sources S-40, S-41
