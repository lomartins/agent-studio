import XCTest
@testable import DeviceKit

/// Records argv and returns scripted results. Fixtures under Fixtures/ are SYNTHETIC (modeled on the documented output format;
/// only the line `emulator-5554 offline` was observed on the research host, track-devices sources.md S-L6).
final class FakeProcessRunner: ProcessRunner, @unchecked Sendable {
    private let lock = NSLock()
    private var _runs: [[String]] = []
    private var _streams: [[String]] = []
    var responses: [[String]: ProcessResult] = [:]
    var cancelled = 0
    var runs: [[String]] { lock.lock(); defer { lock.unlock() }; return _runs }
    var streams: [[String]] { lock.lock(); defer { lock.unlock() }; return _streams }
    func run(_ argv: [String]) async throws -> ProcessResult {
        lock.lock(); _runs.append(argv); let r = responses[argv]; lock.unlock()
        return r ?? ProcessResult(exitCode: 0)
    }
    final class H: ProcessHandle, @unchecked Sendable { let f: () -> Void; init(_ f: @escaping () -> Void) { self.f = f }; func cancel() { f() } }
    func stream(_ argv: [String], onLine: @escaping @Sendable (String) -> Void) throws -> ProcessHandle {
        lock.lock(); _streams.append(argv); lock.unlock()
        onLine("line-1")
        return H { [unowned self] in self.lock.lock(); self.cancelled += 1; self.lock.unlock() }
    }
}

final class DeviceKitTests: XCTestCase {
    func fixture(_ name: String, _ ext: String) throws -> Data {
        let url = try XCTUnwrap(Bundle.module.url(forResource: name, withExtension: ext, subdirectory: "Fixtures"))
        return try Data(contentsOf: url)
    }

    func testParseAdbDevices() throws {
        let ds = AndroidParsing.parseDevices(String(decoding: try fixture("adb-devices-l", "txt"), as: UTF8.self))
        XCTAssertEqual(ds.count, 3)
        XCTAssertEqual(ds[0].id, "emulator-5554"); XCTAssertEqual(ds[0].rawState, "offline")
        XCTAssertTrue(ds[0].isEmulator); XCTAssertFalse(ds[0].isBooted)
        XCTAssertEqual(ds[1].name, "Pixel 6"); XCTAssertTrue(ds[1].isBooted); XCTAssertFalse(ds[1].isEmulator)
        XCTAssertEqual(ds[2].rawState, "unauthorized")
        XCTAssertEqual(AndroidParsing.parseDevices("* daemon not running; starting now at tcp:5037\n* daemon started successfully\nList of devices attached\n\n"), [])
    }

    func testAndroidArgv() async throws {
        let r = FakeProcessRunner()
        r.responses[["adb", "devices", "-l"]] = ProcessResult(exitCode: 0, stdout: try fixture("adb-devices-l", "txt"))
        r.responses[["adb", "-s", "emu-1", "exec-out", "screencap", "-p"]] = ProcessResult(exitCode: 0, stdout: Data([0x89, 0x50, 0x4E, 0x47]))
        let c = AndroidController(runner: r)
        let listed = try await c.list(); XCTAssertEqual(listed.count, 3)
        let shot = try await c.screenshot("emu-1"); XCTAssertEqual(shot, Data([0x89, 0x50, 0x4E, 0x47]))
        try await c.inject("s1", .tap(x: 10, y: 20))
        try await c.inject("s1", .swipe(x1: 1, y1: 2, x2: 3, y2: 4, durationMs: 300))
        try await c.inject("s1", .swipe(x1: 1, y1: 2, x2: 3, y2: 4, durationMs: nil))
        try await c.inject("s1", .text("a b"))
        try await c.inject("s1", .key("KEYCODE_BACK"))
        try await c.openUrl("s1", "myapp://home")
        try await c.install("s1", path: "build/app.apk")
        try await c.launch("s1", appId: "com.example.app")
        try await c.shutdown("emulator-5554")
        XCTAssertEqual(r.runs, [
            ["adb", "devices", "-l"],
            ["adb", "-s", "emu-1", "exec-out", "screencap", "-p"],
            ["adb", "-s", "s1", "shell", "input", "tap", "10", "20"],
            ["adb", "-s", "s1", "shell", "input", "swipe", "1", "2", "3", "4", "300"],
            ["adb", "-s", "s1", "shell", "input", "swipe", "1", "2", "3", "4"],
            ["adb", "-s", "s1", "shell", "input", "text", "a%sb"],
            ["adb", "-s", "s1", "shell", "input", "keyevent", "KEYCODE_BACK"],
            ["adb", "-s", "s1", "shell", "am", "start", "-a", "android.intent.action.VIEW", "-d", "myapp://home"],
            ["adb", "-s", "s1", "install", "-r", "build/app.apk"],
            ["adb", "-s", "s1", "shell", "monkey", "-p", "com.example.app", "-c", "android.intent.category.LAUNCHER", "1"],
            ["adb", "-s", "emulator-5554", "emu", "kill"],
        ])
    }

    func testEmulatorHeadlessArgvAndLogcat() async throws {
        let r = FakeProcessRunner()
        let c = AndroidController(runner: r)
        try await c.boot("owo_dev")
        XCTAssertEqual(r.streams[0], ["emulator", "-avd", "owo_dev", "-no-window", "-no-audio", "-no-boot-anim", "-grpc", "8554"])
        let lines = LinesBox()
        let h = try c.startLogStream("s1", onLine: { lines.add($0) })
        XCTAssertEqual(r.streams[1], ["adb", "-s", "s1", "logcat", "-v", "threadtime"])
        XCTAssertEqual(lines.all, ["line-1"])
        h.cancel()
        XCTAssertEqual(r.cancelled, 1)
    }

    func testAndroidFailureThrowsWithArgv() async {
        let r = FakeProcessRunner()
        r.responses[["adb", "-s", "x", "shell", "input", "tap", "1", "1"]] = ProcessResult(exitCode: 1, stderr: "error: device 'x' not found")
        do { try await AndroidController(runner: r).inject("x", .tap(x: 1, y: 1)); XCTFail("expected throw") }
        catch let e as DeviceError { XCTAssertEqual(e, .commandFailed(argv: ["adb", "-s", "x", "shell", "input", "tap", "1", "1"], exitCode: 1, stderr: "error: device 'x' not found")) }
        catch { XCTFail("\(error)") }
    }

    func testEscapeInputText() {
        XCTAssertEqual(AndroidCommands.escapeInputText("hello world"), "hello%sworld")
        XCTAssertEqual(AndroidCommands.escapeInputText("a&b;c"), "a\\&b\\;c")
        XCTAssertEqual(AndroidCommands.escapeInputText("100%"), "100\\%")
    }

    func testParseSimctlJSON() throws {
        let ds = try IOSParsing.parseDevices(try fixture("simctl-list-devices", "json"))
        XCTAssertEqual(ds.count, 3) // unavailable iPhone SE dropped
        XCTAssertEqual(ds[0].name, "iPhone 15 (iOS 17.5)"); XCTAssertTrue(ds[0].isBooted)
        XCTAssertEqual(ds[1].name, "iPhone 15 Pro (iOS 17.5)"); XCTAssertFalse(ds[1].isBooted)
        XCTAssertEqual(ds[2].name, "iPad Air (iOS 18.0)")
        XCTAssertThrowsError(try IOSParsing.parseDevices(Data("nope".utf8)))
    }

    func testIOSArgv() async throws {
        let r = FakeProcessRunner()
        let tmp = NSTemporaryDirectory()
        let png = (tmp as NSString).appendingPathComponent("kmpstudio-U1.png")
        r.responses[["xcrun", "simctl", "list", "devices", "available", "-j"]] = ProcessResult(exitCode: 0, stdout: try fixture("simctl-list-devices", "json"))
        let c = IOSSimulatorController(runner: r, scratchDirectory: tmp)
        let listed = try await c.list(); XCTAssertEqual(listed.count, 3)
        try await c.boot("U1")
        try await c.shutdown("U1")
        try await c.openUrl("U1", "myapp://x")
        try await c.inject("U1", .tap(x: 5, y: 6))
        try await c.inject("U1", .swipe(x1: 1, y1: 2, x2: 3, y2: 4, durationMs: nil))
        try await c.inject("U1", .text("hi"))
        try await c.inject("U1", .key("HOME"))
        try await c.install("U1", path: "build/A.app")
        try await c.launch("U1", appId: "com.example.ios")
        try Data([1, 2, 3]).write(to: URL(fileURLWithPath: png))
        let shot = try await c.screenshot("U1"); XCTAssertEqual(shot, Data([1, 2, 3]))
        XCTAssertFalse(FileManager.default.fileExists(atPath: png))
        _ = try c.startLogStream("U1", onLine: { _ in })
        XCTAssertEqual(r.streams, [["xcrun", "simctl", "spawn", "U1", "log", "stream"]])
        XCTAssertEqual(Array(r.runs.dropFirst()), [
            ["xcrun", "simctl", "boot", "U1"],
            ["xcrun", "simctl", "shutdown", "U1"],
            ["xcrun", "simctl", "openurl", "U1", "myapp://x"],
            ["idb", "ui", "tap", "--udid", "U1", "5", "6"],
            ["idb", "ui", "swipe", "--udid", "U1", "1", "2", "3", "4"],
            ["idb", "ui", "text", "--udid", "U1", "hi"],
            ["idb", "ui", "button", "--udid", "U1", "HOME"],
            ["xcrun", "simctl", "install", "U1", "build/A.app"],
            ["xcrun", "simctl", "launch", "U1", "com.example.ios"],
            ["xcrun", "simctl", "io", "U1", "screenshot", png],
        ])
    }

    func testDeviceStateContractJSON() throws {
        let s = DeviceState(deviceId: "emulator-5554", platform: .android, state: .streaming, frame: FrameInfo(source: .simctlPoll, fps: 2))
        let json = String(decoding: try JSONEncoder().encode(s), as: UTF8.self)
        XCTAssertTrue(json.contains("\"state\":\"streaming\"") && json.contains("\"source\":\"simctl-poll\""))
        XCTAssertEqual(try JSONDecoder().decode(DeviceState.self, from: Data(json.utf8)), s)
        XCTAssertEqual(DeviceRunState.allCases.map { $0.rawValue }, ["idle", "booting", "streaming", "error"])
        XCTAssertEqual(FrameSource.screenCaptureKit.rawValue, "screencapturekit")
        XCTAssertEqual(FrameSource.grpc.rawValue, "grpc"); XCTAssertEqual(FrameSource.scrcpy.rawValue, "scrcpy")
    }

    func testSystemRunnerRunsRealProcess() async throws {
        let r = SystemProcessRunner()
        let res = try await r.run(["echo", "hello"])
        XCTAssertEqual(res.exitCode, 0)
        XCTAssertEqual(res.stdoutString.trimmingCharacters(in: .whitespacesAndNewlines), "hello")
    }
}

final class LinesBox: @unchecked Sendable {
    private let l = NSLock(); private var a: [String] = []
    func add(_ s: String) { l.lock(); a.append(s); l.unlock() }
    var all: [String] { l.lock(); defer { l.unlock() }; return a }
}
