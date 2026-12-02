# Product

<!-- impeccable:product-schema 1 -->

> Inferred from the written brief (logs/.prompt-redesign.md) and the research synthesis
> (synth/FINAL-REPORT.md); no interactive init round was possible in this run. Every fact
> below is marked [brief] or [research]; confirm or correct before the next surface.

## Platform

ios-adjacent desktop: a macOS-native app (SwiftUI per ADR 0001) [research]. The current
deliverable is a self-contained HTML mockup at apps/macos/mockup/index.html [brief].

## Users

Mobile developers working in Kotlin Multiplatform (Android + iOS from shared Kotlin code),
at their desk on a Mac, with the project open in Android Studio / Xcode next to this app [brief].

## Product Purpose

KMP AI Studio is an AI assistant for KMP projects. It is CHAT + AGENT + RULES, nothing else
[brief]. Success: the developer delegates a scoped change, the agent finishes it from pinned
files and project rules, and the developer reviews the result only when they choose to.

## Positioning

The agent works from pinned files and project rules without reading code by default; viewing
code is an explicit, on-demand review step [brief]. It is not an IDE: no embedded editor
(ADR 0012) [research]; the code view is a read-only review surface.

## Operating Context

- Projects are real Gradle KMP repos (example: JetBrains/kotlinconf-app: app/, backend/,
  core/, gradle/, build.gradle.kts) [brief].
- Agent rounds are counted; defaults 25 read/chat and 80 write, `/rounds N` overrides for a
  session (ADR 0003) [research].
- BYOK; default model Haiku 5.5, escalation by rule; cost shown in micro-USD precision
  (ADR 0007, 0009) [research].

## Capabilities and Constraints

- Ships chat, agent runs, rules. No GenUI playground menu, no code-playground menu [brief].
- UI ships pt-BR (default), en, es (ADR 0011) [research].
- Kotlin syntax highlighting and KDoc quick-doc on hover in the review viewer [brief].

## Brand Commitments

- Mascot: Berilo (pt-BR, es) / Beryl (en), original, with at least three moods: idle,
  thinking, success [research + brief].
- Stone/jewel palette continuity is allowed, not binding [brief].
