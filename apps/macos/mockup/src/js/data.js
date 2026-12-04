"use strict";
/* data: language-neutral demo fixtures. Every visible string is an i18n key; every number names its source. */
const PKG = "org/jetbrains/kotlinconf";
const PATHS = {
  map: `app/shared/src/commonMain/kotlin/${PKG}/MapHandler.kt`,
  talk: `app/ui-components/src/commonMain/kotlin/${PKG}/ui/components/TalkCard.kt`,
  svm: `app/shared/src/commonMain/kotlin/${PKG}/screens/ScheduleViewModel.kt`,
  props: "gradle.properties", libs: "gradle/libs.versions.toml", sharedBuild: "app/shared/build.gradle.kts",
  svc: `app/shared/src/commonMain/kotlin/${PKG}/ConferenceService.kt`};
const setOf = p => (p.match(/\/src\/([^/]+)\//) || [, "build"])[1];
const short = p => p.split("/").pop();

/* rules (.kmpstudio/rules.md at 146e891 of the demo project); text is i18n "rule_<id>" */
const RULES = [
  {id: 30, scope: "app/shared/**/screens/*ViewModel.kt", on: true},
  {id: 32, scope: "app/**", on: true},
  {id: 34, scope: "gradle.properties, **/build.gradle.kts", on: true},
  {id: 36, scope: "app/**/*.kt", on: true},
  {id: 38, scope: "**/commonMain/**/*.kt", on: true},
  {id: 40, scope: "app/shared/**", on: true},
  {id: 42, scope: "backend/**", on: true}];
const fileText = p => typeof KC.files[p] === "string" ? KC.files[p] : null;

/* devices (frames only; screen sizes in points/dp) */
const DEVICES = {
  ios: [{id: "ip15p", name: "iPhone 15 Pro", w: 393, h: 852}, {id: "ip15pm", name: "iPhone 15 Pro Max", w: 430, h: 932}, {id: "ipse", name: "iPhone SE", w: 375, h: 667, home: true}],
  android: [{id: "px8", name: "Pixel 8", w: 412, h: 915, avd: "pixel_8", serial: "emulator-5554"}, {id: "px8p", name: "Pixel 8 Pro", w: 448, h: 998, avd: "pixel_8_pro", serial: "emulator-5556"}, {id: "s24", name: "Galaxy S24", w: 360, h: 780, avd: "s24", serial: "emulator-5558"}]};
const devOf = (plat, id) => DEVICES[plat].find(d => d.id === id) || DEVICES[plat][0];

/* KotlinConf schedule drawn on the device screens (illustrative demo content, in the app's own English) */
const SCHED = [
  {chip: "Wed 21", slots: [["09:00", [["Opening keynote", "Hall A", true]]], ["10:15", [["Compose Multiplatform on iOS in production", "Room 1", true], ["Kotlin/Wasm: where we are", "Room 2", false]]], ["11:30", [["Coroutines: cancellation without surprises", "Room 3", false]]]]},
  {chip: "Thu 22", slots: [["09:00", [["Faster Gradle with the configuration cache", "Room 1", false]]], ["10:15", [["Testing commonMain in practice", "Room 2", false]]]]},
  {chip: "Fri 23", slots: [["10:15", [["KMP for Android teams", "Room 3", true]]]]}];

/* Run plan. Android: draft/09-measurements.md (one Linux host, Pixel 7 emulator profile). iOS: illustrative, no Mac (est). */
const PHASES = ["resolve", "build", "install", "launch", "capture"];
const RUNSPEC = {
  android: {dev: "px8", d: [null, 10.7, 0.5, 1.0, null], src: ["srcUnmeasured", "srcBuild", "srcInstall", "srcLaunch", "srcUnmeasured"],
    cmd: ["adb devices", "./gradlew :app:androidApp:assembleDebug", "adb -s emulator-5554 install -r app-debug.apk", "adb shell am start -W -n com.jetbrains.kotlinconf/org.jetbrains.kotlinconf.android.MainActivity", "adb exec-out screencap -p"]},
  ios: {dev: "ip15p", d: [0.6, 27.4, 2.1, 1.6, 0.4], est: true,
    cmd: ["xcrun simctl list devices booted", "xcodebuild -scheme KotlinConfAppScheme -sdk iphonesimulator", "xcrun simctl install booted KotlinConf.app", "xcrun simctl launch booted com.kotlinconf.iosapp", "xcrun simctl io booted screenshot"]}};
const OOM = {after: 1, at: 6.8, file: PATHS.props, line: 2,
  log: ["org.gradle.jvmargs=-Xmx4096M", "Gradle build daemon disappeared unexpectedly (it may have been killed or may have crashed)", "kernel: Memory cgroup out of memory: Killed process (java) CONSTRAINT_MEMCG"]};

/* seeded change sets: real files at the pinned sha, edited by tools/embed-kotlinconf.py */
function changeSet(tid) {
  const ch = KC.changes[tid] || {};
  return Object.keys(ch).map(p => ({p, set: setOf(p), rows: ch[p], add: ch[p].filter(r => r[0] === "a").length, del: ch[p].filter(r => r[0] === "d").length,
    build: /build\.gradle\.kts$|libs\.versions\.toml$/.test(p), isNew: !ch[p].some(r => r[0] !== "a")}));
}
const SET_ORDER = ["commonMain", "androidMain", "iosMain", "jvmMain", "webMain", "commonTest", "build"];

/* Swift-visible API delta for t16 (Kotlin/Native export names of the new declarations) */
const SWIFT16 = ["protocol MapHandler {", "    func openNavigation(address: String)", "+   func openRoom(room: String)", "}", "+ MapHandlerKt.venueQuery(room: String) -> String"];

/* threads; tokens are [input, cache read, output] for the cost footer; time in s (demo data).
   reason: the model's reasoning summary {s, tok, k} (demo text, i18n key). tools: [verb, target, status, seconds or null
   when not measured, output lines]; a target "@tid" is that chat's change set. */
const TH = [
  {id: "t17", st: "approval", model: "Codex", when: "15:02", rounds: null, turns: [
    {u: "t17_u1"},
    {a: "t17_a1", grounded: true, applied: [40], skills: [], ap: "ap17",
      tools: [["read", "app/androidApp/build.gradle.kts", "ok", 0.1], ["run", "./gradlew :app:androidApp:connectedDebugAndroidTest", "wait", null]]}]},
  {id: "t16", st: "done", model: "Sonnet 5.5", when: "14:44", rounds: [14, 80], turns: [
    {u: "t16_u1", ckpt: true},
    {a: "t16_a1", reason: {s: 12, tok: 1800, k: "t16_rs1"}, grounded: true, applied: [38, 40, 42], skills: ["kmp-expect-actual"],
      tools: [["search", "MapHandler", "ok", 0.3], ["read", PATHS.map, "ok", 0.1], ["read", PATHS.talk, "ok", 0.1]], plan: ["t16_p1", "t16_p2", "t16_p3", "t16_p4", "t16_p5"]},
    {a: "t16_a2", ap: "ap16", skills: ["kmp-expect-actual"], tools: [["edit", "@t16", "ok", 1.4], ["run", "./gradlew :app:shared:jvmTest", "ok", null]],
      tests: ["VenueQueryTest.roomComesAfterTheVenue", "VenueQueryTest.roomIsTrimmed"], chg: "t16"},
    {a: "t16_a3", reason: {s: 4, tok: 600, k: "t16_rs3"}, skills: ["run-both"], run: "run16", checks: ["t16_c1", "t16_c2", "-t16_c3"], review: true, foot: {s: 96, files: 9, tok: [61000, 412000, 14800]}}]},
  {id: "t15", st: "input", model: "Sonnet 5.5", when: "13:20", rounds: [4, 25], turns: [
    {u: "t15_u1"},
    {a: "t15_a1", reason: {s: 6, tok: 900, k: "t15_rs1"}, grounded: true, applied: [38, 42], skills: ["code-review"], tools: [["read", PATHS.svm, "ok", 0.1]],
      findings: [["okk", "t15_f1", "t15_f1s"], ["mid", "t15_f2", "t15_f2s"], ["okk", "t15_f3", "t15_f3s"]], ask: "t15_q", foot: {s: 21, files: 0, tok: [9200, 31000, 1900]}}]},
  {id: "t14", st: "done", model: "Sonnet 5.5", when: "12:05", rounds: [10, 80], turns: [
    {u: "t14_u1", ckpt: true},
    {a: "t14_a1", reason: {s: 9, tok: 1400, k: "t14_rs1"}, grounded: true, applied: [30, 38, 40], skills: [], tools: [["read", PATHS.svm, "ok", 0.1], ["edit", "@t14", "ok", 0.4]],
      chg: "t14", foot: {s: 74, files: 1, tok: [24000, 198000, 6100]}}]},
  {id: "t13", st: "answered", model: "Haiku 5.5", when: "11:41", rounds: [3, 25], turns: [
    {u: "t13_u1"},
    {a: "t13_a1", grounded: true, applied: [], skills: ["kdoc-lookup"], tools: [["search", "visibleTalks", "ok", 0.2]], kdoc: "visibleTalks", foot: {s: 4, files: 0, tok: [3100, 14000, 420]}},
    {u: "t13_u2"},
    {a: "t13_a2", grounded: true, applied: [], skills: ["kdoc-lookup"], tools: [["search", "pinTalk", "empty", 0.2]], notidx: "pinTalk", foot: {s: 2, files: 0, tok: [1200, 15000, 180]}}]},
  {id: "t12", st: "done", model: "Sonnet 5.5", when: "10:30", rounds: [12, 80], turns: [
    {u: "t12_u1"},
    {a: "t12_a1", reason: {s: 15, tok: 2300, k: "t12_rs1"}, skills: ["gradle-doctor", "run-both"], tools: [["run", "./gradlew :app:androidApp:assembleDebug", "fail", null, OOM.log]],
      plan: ["t12_p1", "t12_p2", "t12_p3"], planSt: ["ok", "fail", "q"], run: "run12a", fail: "oom", foot: {s: 41, files: 0, tok: [8000, 52000, 1500]}},
    {u: "t12_u2"},
    {a: "t12_a2", skills: ["run-both"], tools: [["run", "./gradlew :app:androidApp:assembleDebug", "ok", null]], run: "run12b", foot: {s: 44, files: 0, tok: [5400, 61000, 1100]}}]},
  {id: "t11", st: "answered", model: "Haiku 5.5", when: "09:58", rounds: [2, 25], turns: [
    {u: "t11_u1"},
    {a: "t11_a1", help: true, foot: {s: 2, files: 0, tok: [1500, 8000, 260]}}]},
  {id: "t10", st: "stopped", model: "Opus 5.5", when: "09:12", rounds: [41, 80], turns: [
    {u: "t10_u1", ckpt: true},
    {a: "t10_a1", reason: {s: 41, tok: 6200, k: "t10_rs1"}, grounded: true, applied: [32, 34], skills: ["gradle-doctor"], tools: [["read", PATHS.libs, "ok", 0.1], ["edit", PATHS.libs, "ok", 0.2]],
      steps10: true, stop: "budget", foot: {s: 412, files: 2, tok: [90000, 4100000, 40000]}}]}];

/* run fixtures: phase states per platform. "ok" | "fail" | "skip" */
const RUNS = {
  run16: {android: "ok", ios: "ok", room: true, at: "14:43"},
  run12a: {android: "fail", ios: "ok", room: false, at: "10:29"},
  run12b: {android: "ok", ios: "ok", room: false, at: "10:31"}};
/* approvals */
const APS = {
  ap16: {cmd: "./gradlew :app:shared:jvmTest", cwd: "kotlinconf-app", touches: ["ap16_t1", "ap16_t2"], state: "rule", rule: "./gradlew :app:shared:*"},
  ap17: {cmd: "./gradlew :app:androidApp:connectedDebugAndroidTest", cwd: "kotlinconf-app", touches: ["ap17_t1", "ap17_t2"], state: "pending", pattern: "./gradlew :app:androidApp:connected*", agent: "Codex"}};

/* branches: main is the clone at KC.sha; agent/* branches are demo data */
const BRANCHES = [{n: "main"}, {n: "agent/t16-room-link", demo: true, k: "br_t16"}, {n: "agent/t14-favorites", demo: true, k: "br_t14"}];

/* Agent area (F8). Instructions are RULES above; skills, plugins and MCP servers are demo data (text: sk_<id>, pl_<id>, mcp_<id>). */
const SKILLS = [
  {id: "kmp-expect-actual", on: true, src: "plugin", pl: "kmp-toolkit"},
  {id: "kdoc-lookup", on: true, src: "builtin"},
  {id: "gradle-doctor", on: true, src: "plugin", pl: "gradle-doctor"},
  {id: "run-both", on: true, src: "plugin", pl: "device-lab"},
  {id: "code-review", on: true, src: "project"},
  {id: "swift-export-check", on: false, src: "plugin", pl: "kmp-toolkit"}];
const PLUGINS = [
  {id: "kmp-toolkit", on: true, skills: ["kmp-expect-actual", "swift-export-check"], cmds: ["/expect", "/swift-api"], mcp: [], hooks: []},
  {id: "gradle-doctor", on: true, skills: ["gradle-doctor"], cmds: ["/gradle-doctor"], mcp: ["gradle"], hooks: ["buildFailed"]},
  {id: "device-lab", on: true, skills: ["run-both"], cmds: ["/run", "/screenshot"], mcp: ["adb", "simctl"], hooks: ["afterRun"]}];
const MCPS = [
  {id: "gradle", tr: "stdio", on: true, tools: ["tasks", "build", "test"]},
  {id: "adb", tr: "stdio", on: true, tools: ["devices", "install", "screencap", "logcat"]},
  {id: "simctl", tr: "stdio", on: true, tools: ["boot", "install", "launch", "screenshot"]},
  {id: "kdoc-index", tr: "builtin", on: true, tools: ["search", "symbol"]},
  {id: "github", tr: "http", on: false, auth: true, tools: ["pulls", "issues", "checks"]}];

/* Bots (F9): persistent agents with routines, triggers and channels. Demo data; times are demo clock times.
   state drives the mascot slot: idle | thinking | working | waiting | blocked | done */
const BOTS = [
  {id: "build-medic", model: "Sonnet 5.5", budget: 1, per: "run", skills: ["gradle-doctor", "run-both"], routines: ["daily_0700"], triggers: ["ci_failed"], channels: ["slack"], last: {at: "10:29", r: "fail", chat: "t12"}, state: "working"},
  {id: "pr-reviewer", model: "Haiku 5.5", budget: 0.5, per: "run", skills: ["code-review", "kdoc-lookup"], routines: [], triggers: ["pr_opened"], channels: ["slack", "email"], last: {at: "13:20", r: "ok", chat: "t15"}, state: "thinking"},
  {id: "deps-keeper", model: "Sonnet 5.5", budget: 2, per: "week", skills: ["gradle-doctor"], routines: ["mon_0900"], triggers: [], channels: ["email"], last: {at: "09:00", d: "mon", r: "wait"}, state: "waiting"},
  {id: "device-check", model: "Sonnet 5.5", budget: 1, per: "run", skills: ["run-both"], routines: [], triggers: ["pr_merged"], channels: ["telegram"], last: {at: "14:43", r: "blocked"}, state: "blocked"},
  {id: "release-notes", model: "Haiku 5.5", budget: 0.2, per: "run", skills: [], routines: [], triggers: ["tag_pushed"], channels: ["telegram"], last: {at: "12:10", r: "ok"}, state: "done"},
  {id: "issue-triage", model: "Haiku 5.5", budget: 0.1, per: "run", skills: [], routines: [], triggers: ["issue_opened"], channels: ["slack"], last: null, state: "idle"}];

/* Tasks (F7): Gradle modules from settings.gradle.kts at KC.sha; task names come from each module's plugins.
   Only :app:androidApp:assembleDebug has a measured time (one-line change, incremental); the rest show "-". */
const TASKS = [
  {m: ":app:androidApp", k: ["assembleDebug", "installDebug", "connectedDebugAndroidTest", "lintDebug"]},
  {m: ":app:shared", k: ["jvmTest", "allTests", "iosSimulatorArm64Test", "compileKotlinWasmJs"]},
  {m: ":app:ui-components", k: ["jvmTest", "allTests"]},
  {m: ":app:desktopApp", k: ["run"]},
  {m: ":app:webApp", k: ["wasmJsBrowserDevelopmentRun", "jsBrowserDevelopmentRun"]},
  {m: ":app:adminApp", k: ["jsBrowserDevelopmentRun"]},
  {m: ":core", k: ["jvmTest", "allTests"]},
  {m: ":backend", k: ["run", "test", "buildFatJar"]}];
const TASK_TIME = {":app:androidApp:assembleDebug": [10.7, "srcBuild"]};

/* stage V (F33): each bot keeps its own chats (out of the Chats list) and its scheduled jobs */
TH.push(
  {id: "bm1", bot: "build-medic", st: "done", model: "Sonnet 5.5", when: "07:12", turns: [{u: "bm1_u1"}, {a: "bm1_a1"}]},
  {id: "bm2", bot: "build-medic", st: "done", model: "Sonnet 5.5", when: "09:04", turns: [{u: "bm2_u1"}, {a: "bm2_a1"}]},
  {id: "pr1", bot: "pr-reviewer", st: "done", model: "Haiku 5.5", when: "13:24", turns: [{u: "pr1_u1"}, {a: "pr1_a1"}]},
  {id: "dk1", bot: "deps-keeper", st: "done", model: "Sonnet 5.5", when: "09:00", turns: [{u: "dk1_u1"}, {a: "dk1_a1"}]},
  {id: "dc1", bot: "device-check", st: "done", model: "Sonnet 5.5", when: "14:47", turns: [{u: "dc1_u1"}, {a: "dc1_a1"}]});
BOTS.forEach(b => { b.jobs = b.routines.map((r, i) => ({id: b.id + "-j" + i, what: "jobW_" + b.id, sched: "rtn_" + r, next: r === "mon_0900" ? ["day_mon", "09:00"] : ["day_tom", "07:00"], on: true})); });
