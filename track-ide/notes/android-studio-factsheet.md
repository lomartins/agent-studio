# android-studio-factsheet.md
Produced by helper subagent (Sonnet) on 2026-12-02; web pages opened by the helper; claims NOT re-fetched by track-ide unless marked in REPORT.

Fact sheet — Android Studio for KMP (all accessed 2026-12-02). I opened every URL cited below.

**1. Current stable release**
- The releases page lists the latest as "Android Studio Rabbit 2 | 2026.2.2" with Patch 3 and AGP 9.5.3 (November 2026). Patches 1 and 2 (AGP 9.5.1 and 9.5.2) are also dated November 2026. [https://developer.android.com/studio/releases | 2026-12-02]
- Patch 3 is a security fix for the bundled JetBrains Runtime plus bug fixes. [same URL]
- I found no exact day for the release. [UNVERIFIED]
- Rabbit 2 headline feature is "Bring Your Own Agent", connecting Claude Agent, Codex or Antigravity via the Agent Client Protocol. [same URL]
- Panda 1 support is deprecated for cloud services. [same URL]
- The KMP plugin build for Android Studio is "262.10968.206-AS — 30 Nov 2026". [https://plugins.jetbrains.com/plugin/14936-kotlin-multiplatform | 2026-12-02]

**2. New Project wizard and KMP**
- Android Studio's own New Project page (File > New > New Project) lists no KMP option. It covers form-factor templates, with Empty Activity recommended for Compose. [https://developer.android.com/studio/projects/create-project | 2026-12-02]
- The KMP option comes from the JetBrains KMP plugin: "Choose Kotlin Multiplatform in the default Phone and Tablet template category." [https://kotlinlang.org/docs/multiplatform/quickstart.html | 2026-12-02]
  - Platforms offered: Android, iOS, Desktop, Web, Server. There is a "Share UI" option for Compose Multiplatform. Build language stays Kotlin DSL.
  - Generated modules: androidApp, desktopApp, iosApp (an Xcode project), shared, webApp. Server and core modules appear only for the server target.
- Separate from that, a Google module template adds KMP to an existing project. Use File > New > New Module > "Kotlin Multiplatform Shared Module", available from Meerkat and AGP 8.8.0. It targets Android and iOS minimally. [https://developer.android.com/kotlin/multiplatform/migrate | 2026-12-02]
- The plugin page says it "enables you to develop Kotlin Multiplatform applications targeting Android, iOS, desktop, web, and server." [https://plugins.jetbrains.com/plugin/14936-kotlin-multiplatform | 2026-12-02]

**3. Run/Debug configurations**
- A new project gets an initial configuration based on the "Android App" template. Configurations are stored per project and can be shared through version control (templates can't). [https://developer.android.com/studio/run/rundebugconfig | 2026-12-02]
- The same page documents the Android Instrumented Tests and JUnit templates, plus the Wear OS templates. Android App options include a Symbol Directories field and LLDB startup commands.
- The KMP plugin adds auto-generated, tailored run configurations with a device selector. Examples are `androidApp` and an `iosApp` entry with a simulator list. [https://kotlinlang.org/docs/multiplatform/build-and-run-kmp.html | 2026-12-02]
  - Their claim: "only trigger builds for the corresponding targets", whereas the default Gradle build task builds debug and release for all targets.
  - Running on a real iOS device needs a Team ID set in Xcode. It can then be changed in the iosApp run configuration under Options > Development team.
  - The iOS simulator runs from the "Device Hub" and requires macOS with Xcode.
- Plugin 0.9 (May 2025) introduced the integrated wizard, preflight checks (Java, Android, Xcode, Gradle), and auto-generated run configurations. [https://kotlinlang.org/docs/multiplatform/multiplatform-plugin-releases.html | 2026-12-02]
- A plain Gradle run configuration: [UNVERIFIED]. I didn't open the Gradle template docs.

**4. Device Manager**
- Open it from the Welcome screen (More Actions > Virtual Device Manager) or View > Tool Windows > Device Manager, then + > Create Virtual Device. Use "Launch" on the Virtual tab to start an emulator. [https://developer.android.com/studio/run/managing-avds | 2026-12-02]
- AVDs cover phone, tablet, Wear OS, TV, ChromeOS and Automotive. Gradle Managed Devices are suggested for scalable automated instrumented tests. [same URL]
- Physical devices need USB debugging. Android 11+ supports Wi-Fi debugging via "Pair Devices Using Wi-Fi" in the run configurations menu, using a QR code or pairing code. [https://developer.android.com/studio/run/device | 2026-12-02]
  - The page says Android 17 with adb 37.0.0 brings "adb Wi-Fi 2.0", which auto-connects on trusted wireless-debugging networks.
- Device mirroring appears in the "Running Devices" window. It can be started from there or from Device Manager, and configured under Settings > Tools > Device Mirroring. [same URL]
  - Known issue: some devices can't encode at a high enough bitrate.
- Android Device Streaming, powered by Firebase, gives remote physical devices (Pixel 9 and others) in Google data centers and partner labs. Enable it via the Firebase button in Device Manager. [https://developer.android.com/studio/run/android-device-streaming | 2026-12-02]
  - It is "available to you to try at no cost" with Firebase Spark-plan projects, with usage beyond the monthly free minutes possibly billed.
- Firebase Test Lab is a separate product, mentioned only in a note on the device page. I didn't open its own docs.

**5. Logcat**
- Each entry shows date, timestamp, PID/TID, tag, package, priority and message. Priorities run FATAL to VERBOSE. [https://developer.android.com/studio/debug/logcat | 2026-12-02]
- It auto-scrolls to the end until you scroll up. The toolbar offers clear, pause and restart, soft-wrap, and Compact or Standard views. It supports tabs and split panels, each with its own device and query.
- Query keys: `tag`, `package`, `process`, `message`, `level`, `age`, `line`, `is:crash`, `is:stacktrace`, `name`.
  - `package:mine` matches packages in the open project.
  - `level:` means the given level or higher.
  - `age:5m` accepts s/m/h/d units and compares against the host clock, not the device clock.
  - Negation is `-tag:X`. Regex is `tag~:My.*Tag`. Operators are `&`, `|` and parentheses.
  - Repeated non-negated terms with the same key are ORed; everything else is ANDed.
- Query history can be favorited with a star. Ctrl+Space shows suggestions.
- Crash and restart tracking prints `PROCESS ENDED` and `PROCESS STARTED` and keeps the session config.
- The buffer size and default filter are set under Settings > Tools > Logcat. No numeric limit is stated. [UNVERIFIED]
- Logcat is Android-only. I did not verify any iOS log equivalent in the IDE. [UNVERIFIED]

**6. Debugger**
- Breakpoint kinds are line, method, field and exception. Conditional and logging breakpoints are also supported. A method breakpoint on a composable lists its parameters and state. [https://developer.android.com/studio/debug | 2026-12-02]
- "Attach debugger to Android process" opens a Choose Process dialog.
  - "Show all processes" lists everything on an emulator or rooted device, but only debuggable processes on an un-rooted one.
  - Debug types: Detect Automatically, Java Only, Native Only (LLDB), Dual.
- Apply Changes (incremental deploy without restarting) is linked from the Run page. [https://developer.android.com/studio/run | 2026-12-02]
  - Live Edit is called "an experimental feature" for updating composables in real time on emulators and devices.
  - I did not read the Apply Changes section text itself, so its detailed behavior is [UNVERIFIED].

**7. Layout Inspector, Compose Preview, Hot Reload**
- Layout Inspector inspects a running app on an emulator or device. It can also show how often composables recompose or skip. [https://developer.android.com/studio/debug/layout-inspector | 2026-12-02]
  - Whether it works for Compose Multiplatform targets other than Android: [UNVERIFIED].
- Compose Multiplatform previews work in common code. The page says the AndroidX `@Preview` annotation "is now fully multiplatform" from Compose Multiplatform 1.10.0. [https://kotlinlang.org/docs/multiplatform/compose-previews.html | 2026-12-02]
  - Setup: add the annotation dependency to `commonMain`, plus a tooling dependency (`debugImplementation`, or `androidRuntimeClasspath` for `com.android.kotlin.multiplatform.library`).
  - The wizard pre-configures this.
  - Supported `@Preview` parameters include name, group, widthDp, heightDp, locale, showBackground and backgroundColor. The page text I read was cut off after that.
  - Previews need no emulator.
- Compose Hot Reload applies code changes to the running desktop JVM app. [https://kotlinlang.org/docs/multiplatform/compose-hot-reload.html | 2026-12-02]
  - Requirements: Kotlin 2.1.20+ and a JVM target compatible with Java 21 or earlier.
  - It is bundled and on by default for projects with a desktop target from Compose Multiplatform 1.10.0.
  - The doc says only desktop for now: "While we explore adding support for other targets…".

**8. Gradle sync and JDK**
- Studio calls Gradle for builds as the command line does. Sync runs when you open a project or ask for it, analyzing build files "to determine the project structure and index dependencies". [https://developer.android.com/build/building-studio | 2026-12-02]
- The Build window's Sync tab shows tasks, errors and a download-impact summary. [https://developer.android.com/studio/run | 2026-12-02]
- No documented sync time costs were found. [UNVERIFIED]
- The Gradle JDK is set in Settings > Build, Execution, Deployment > Build Tools > Gradle and stored as `gradleJvm` in `.idea/gradle.xml`. [https://developer.android.com/build/jdks | 2026-12-02]
  - Options: `JAVA_HOME`, `GRADLE_LOCAL_JAVA_HOME` (defaults to the JetBrains Runtime), a JDK-table entry like `jbr-17`, a JDK download, or a locally detected JDK.
  - Terminal Gradle uses `JAVA_HOME` or the `java` on PATH. Google recommends keeping those two the same.
  - Google recommends always specifying a Java toolchain in `build.gradle(.kts)`.
- Plugin 2026.2.1 added "Kotlin Toolchain support". [https://plugins.jetbrains.com/plugin/14936-kotlin-multiplatform | 2026-12-02] This is a separate Kotlin Toolchain product, which I did not verify further.

**9. KMP-specific editing**
- Expect/actual: "Select the gutter icon to view actual declarations", plus Go to Implementation shortcuts. [https://kotlinlang.org/docs/multiplatform/multiplatform-expect-actual.html | 2026-12-02]
  - The IDE also reports mismatched signatures and declarations in different packages.
- Compose resources support, including string highlighting, comes from the plugin (KMT-1105). [plugin page URL above]
- Source-set views: [UNVERIFIED]. I didn't open a doc on this.

**10. What Android Studio doesn't do for iOS**
- Swift IDE support is discontinued as of Android Studio Rabbit 2 | 2026.2.2 and IntelliJ IDEA 2026.3. That covers "editing, syntax highlighting, and navigation within Swift files and between Swift and Kotlin". [https://blog.jetbrains.com/kotlin/2026/10/discontinuing-swift-language-ide-support-in-the-kotlin-multiplatform-plugin/ | 2026-12-02]
  - Still supported: running iOS apps and debugging Kotlin code on iOS. Swift Export and Swift package import are unaffected.
  - JetBrains says "We do not currently plan to replace these features."
  - Older IDE and plugin versions keep the Swift features but get no updates.
- Plugin 2026.2.2 adds an "Open in Xcode" action for `.xcodeproj`, `.xcworkspace`, `.xcframework` and Swift files. It also adds Xcode 27.2 support. [plugin page URL above]
- iOS builds need macOS with Xcode: "Your IDE runs Xcode under the hood to build iOS frameworks." [quickstart URL above]
  - The iosApp is an Xcode project.
  - Signing and Team ID setup happens in Xcode.
- Simulators are Xcode-provided. The IDE only lists and launches them. [build-and-run URL above]

**Not opened or failed:** the developer.android.com Compose previews page hit a rate limit, and `/studio/debug/debugger` and the JetBrains Help run-apps URL returned 404. I did not check Android Studio Compose preview behavior on Android-only modules.