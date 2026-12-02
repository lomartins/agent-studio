# xcode-factsheet.md
Produced by helper subagent (Sonnet) on 2026-12-02; web pages opened by the helper; claims NOT re-fetched by track-ide unless marked in REPORT.

Fact sheet: Xcode and KMP integration (all pages opened 2026-12-02)

**1. Version, macOS, date**
- The Xcode support page lists Xcode 27.3 beta 2, then 27.2, then 27.1. All require "macOS Tahoe 26.6 or later". [https://developer.apple.com/support/xcode/ | 2026-12-02]
- The release notes list 27.3 as "Beta 2", so the latest non-beta is 27.2 (my inference). It ships Swift 6.4 and the 27.2 SDKs. [https://developer.apple.com/documentation/xcode-release-notes/xcode-27_2-release-notes | 2026-12-02]
- The 27.2 notes say on-device debugging works with iOS 17+. [same URL | 2026-12-02]
- The Xcode 27 release notes say Xcode 27 requires macOS Tahoe 26.6 or later. [https://developer.apple.com/documentation/xcode-release-notes/xcode-27-release-notes | 2026-12-02]
- The Xcode landing page headlines "What's new in Xcode 27": coding agents and Device Hub. [https://developer.apple.com/xcode/ | 2026-12-02]
- [UNVERIFIED] Release dates for 27.0 and 27.2. None of the pages I opened shows one.

**2. Schemes, configurations, destinations**
- "A scheme is a collection of project details and settings that tell Xcode how to build and run a product." You pick the scheme in the toolbar, then a run destination. [https://developer.apple.com/documentation/xcode/running-your-app-on-simulated-or-physical-devices | 2026-12-02]
- The destination list is filtered by the scheme. A watchOS-only scheme shows only watchOS devices. A macOS scheme uses "My Mac". [same URL | 2026-12-02]
- If platform support isn't installed, the run destination menu shows `Any [Platform] Device` with a Get button. [same URL | 2026-12-02]
- `xcodebuild` is documented as `man xcodebuild`. `xcodebuild -showBuildSettings` lists evaluated build settings. [https://developer.apple.com/documentation/xcode/xcode-command-line-tool-reference | 2026-12-02]
- [UNVERIFIED] `xcodebuild -destination` syntax. Not on the Apple pages I opened.
- [UNVERIFIED] Build configuration details. Kotlin docs only say to set a user-defined `KOTLIN_FRAMEWORK_BUILD_TYPE` (Debug or Release) when you use a custom configuration. [https://kotlinlang.org/docs/multiplatform/multiplatform-direct-integration.html | 2026-12-02]

**3. Simulator management**
- In Xcode 27, simulators are managed in Device Hub, not "Window > Devices and Simulators". Open it via "Manage Devices…" in the run destination menu or Xcode > Open Developer Tool > Device Hub. [https://developer.apple.com/documentation/xcode/managing-your-simulated-and-physical-devices-in-device-hub | 2026-12-02]
- You can add simulators for platform and OS combinations not shown in the destination menu. [same URL | 2026-12-02]
- Apple says simulators "don't replicate the performance or features of a physical device." [running-your-app page above | 2026-12-02]
- `simctl` ships only with Xcode, and Apple's doc points to `xcrun simctl help`. Device Hub can also start simulators. [https://developer.apple.com/documentation/xcode/interacting-with-devices-using-the-command-line | 2026-12-02]
- That same page documents `devicectl` for physical devices, with `--device <uuid|ecid|udid|name>` and `--json-output`. [same URL | 2026-12-02]
- [UNVERIFIED] Apple-primary documentation of `simctl list/boot/install/launch/io screenshot/io recordVideo` and their flags. The only sources were third-party blogs, which I did not open. Apple's page defers to `xcrun simctl help`, which I can't run on Linux.
- Xcode 27.2 notes add Device Hub features: simulated shake, fall and memory pressure; slow-motion animation; a screenshot context menu. [https://developer.apple.com/documentation/xcode-release-notes/xcode-27_2-release-notes | 2026-12-02]

**4. Logging**
- "The unified log system stores log messages in a binary compressed format." Readers are the Console app, the `log` command-line tool, Xcode's debug console and the OSLog framework. [https://developer.apple.com/documentation/os/viewing-log-messages | 2026-12-02]
- Xcode shows logged messages automatically when the debugger is attached. [same URL | 2026-12-02]
- [UNVERIFIED] The `xcrun simctl spawn booted log stream --predicate '...'` syntax. It is not on any Apple page I opened. A third-party search snippet shows it, but I did not open that page.

**5. Instruments**
- Apple's profiling page maps problems to templates: hangs to Time Profiler, memory to Allocations and Leaks, network to Network, I/O to File Activity, power to Energy Log. [https://developer.apple.com/documentation/xcode/improving-your-app-s-performance | 2026-12-02]
- `xctrace` will "Record, import, export and symbolicate Instruments .trace files." Details are in `man xctrace`. [https://developer.apple.com/documentation/xcode/xcode-command-line-tool-reference | 2026-12-02]
- Xcode 27 adds a Swift Concurrency instrument. [https://developer.apple.com/xcode/whats-new/ | 2026-12-02]
- [UNVERIFIED] `xctrace` flags.

**6. SwiftUI Previews**
- You add a `#Preview` macro to SwiftUI, UIKit or AppKit files. The canvas appears via Show Canvas. Live and select modes exist. [https://developer.apple.com/documentation/xcode/adding-previews-to-your-interface-files | 2026-12-02] (This page came back in the batch I fetched but not by the URL I requested; the quotes are from the page I fetched.)
- [UNVERIFIED] Any limit on previews when a Kotlin framework is a dependency. No page I opened discusses it. A preview needs the target, including the Gradle build phase, to build. That is my inference only.

**7. SwiftPM, direct integration, Swift export**
- In Xcode, use File > Add Package Dependency and enter a repository URL. [https://developer.apple.com/documentation/xcode/adding-package-dependencies-to-your-app | 2026-12-02]
- Direct integration adds a Run Script build phase that calls `./gradlew :<module>:embedAndSignAppleFrameworkForXcode`. [https://kotlinlang.org/docs/multiplatform/multiplatform-direct-integration.html | 2026-12-02]
- That task copies the compiled framework into place, signs the embedded framework, and keeps Xcode in sync with Kotlin code changes. It only registers if `binaries.framework` is declared. [same URL | 2026-12-02]
- Setup steps from that page:
  - Turn off "Based on dependency analysis".
  - Move the phase before Compile Sources.
  - Disable User Script Sandboxing, and run `./gradlew --stop` if you built with sandboxing on.
  - Respect the env var `OVERRIDE_KOTLIN_BUILD_IDE_SUPPORTED=YES`. The IDE sets it so Xcode doesn't build the framework twice.
- The KMP Gradle plugin's SwiftPM import (`swiftPMDependencies {}` in Gradle) is Alpha and needs Kotlin Gradle plugin 2.5.0-RC2. [https://kotlinlang.org/docs/multiplatform/multiplatform-spm-import.html | 2026-12-02]
- That page also says exporting a KMP module that uses SwiftPM import as a Swift package is not yet supported. [same URL | 2026-12-02]
- Swift export is Beta (page last modified 2 December 2026). It needs Kotlin 2.5.0+, Xcode 16+, and iOS/tvOS 18, macOS 15 or watchOS 11 deployment targets. [https://kotlinlang.org/docs/native-swift-export.html | 2026-12-02]
- For Swift export, Xcode integration replaces the Run Script task with `embedSwiftExportForXcode`. [https://kotlinlang.org/docs/native-swift-export-setup.html | 2026-12-02]
- Alternatively, set `swiftPackageIntegration` to generate a Swift package with no Gradle build phase. [same URL | 2026-12-02]
- Without Swift export, KMP uses an Objective-C framework. For remote use, an XCFramework ZIP plus a `Package.swift` is the documented route. [https://kotlinlang.org/docs/multiplatform/multiplatform-spm-export.html | 2026-12-02]

**8. Signing and cost**
- On a physical device, sign in to Xcode > Settings > Apple Accounts. With "Automatically manage signing", Xcode registers the device and creates the development provisioning profile. [running-your-app page | 2026-12-02]
- Setup takes a team and a bundle ID in the Signing & Capabilities pane. [same URL | 2026-12-02]
- Apple's wording on cost: a free account gives beta Xcode and OSes. The paid program is "$99 annual membership" and includes TestFlight and distribution. The Enterprise Program is $299/year. [https://developer.apple.com/programs/ | 2026-12-02]
- Xcode Cloud membership includes 25 compute hours a month. [https://developer.apple.com/programs/whats-included/ | 2026-12-02]
- That programs page also has an "Enable a personal team in Xcode" section for testing on your own device. [https://developer.apple.com/programs/ | 2026-12-02]
- [UNVERIFIED] Team ID, development versus distribution certificates, and a Simulator-needs-no-signing statement. Apple's run-destination page only makes the signing requirement explicit for physical devices.

**9. Legal**
- The Xcode and Apple SDKs Agreement (EA2002, dated 06/08/2026) says: "AUTHORIZED ONLY FOR EXECUTION ON AN APPLE-BRANDED PRODUCT RUNNING MACOS." [https://www.apple.com/legal/sla/docs/xcode.pdf | 2026-12-02]
- Section 2.7 forbids installing, using or running the software "on any non-Apple-branded computer or device." Section 2.5 forbids attempting "to run any part of the Apple Software on non-Apple-branded hardware." [same URL | 2026-12-02]
- The grant covers installation on "Apple-branded computers that are owned or controlled by You." [same URL | 2026-12-02]
- The agreement text I fetched has no mention of virtual machines. The Xcode 27 release notes mention macOS virtual machine installation, but only in a bug entry. [Xcode 27 notes | 2026-12-02]
- [UNVERIFIED] macOS-in-VM wording. That is in the macOS SLA and the Apple Developer Program License Agreement, which I did not open.

**10. What a KMP developer needs from Xcode** (my synthesis from facts above, not Apple or Kotlin wording)
- Required:
  - The Run Script build phase for Gradle.
  - A scheme and destination to run the app.
  - Signing for devices.
  - Device Hub for simulators.
  - Organizer > Archives > Distribute App for TestFlight and App Store upload.
- On the Organizer step, Apple's doc says: "upload the archive to App Store Connect to distribute it through TestFlight or the App Store." [https://developer.apple.com/documentation/xcode/distributing-your-app-for-beta-testing-and-releases | 2026-12-02]
- Instruments and Previews are optional.
- [UNVERIFIED] Apple pages for entitlements, Info.plist and asset catalogs. I did not open them.

Files created: none in the repo. The research cache is in `~/.hermes/cache/scratch`.