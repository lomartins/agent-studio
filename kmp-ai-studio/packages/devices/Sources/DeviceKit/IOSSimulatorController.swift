import Foundation

public enum IOSCommands {
    public static func list() -> [String] { ["xcrun", "simctl", "list", "devices", "available", "-j"] }
    public static func boot(_ udid: String) -> [String] { ["xcrun", "simctl", "boot", udid] }
    public static func shutdown(_ udid: String) -> [String] { ["xcrun", "simctl", "shutdown", udid] }
    public static func screenshot(_ udid: String, path: String) -> [String] { ["xcrun", "simctl", "io", udid, "screenshot", path] }
    public static func openUrl(_ udid: String, _ url: String) -> [String] { ["xcrun", "simctl", "openurl", udid, url] }
    public static func logStream(_ udid: String) -> [String] { ["xcrun", "simctl", "spawn", udid, "log", "stream"] }
    public static func install(_ udid: String, app: String) -> [String] { ["xcrun", "simctl", "install", udid, app] }
    public static func launch(_ udid: String, bundleId: String) -> [String] { ["xcrun", "simctl", "launch", udid, bundleId] }
    // idb (track-devices REPORT section 5, fbidb.io/idb/commands). `--udid` selects the target.
    public static func idbTap(_ udid: String, x: Int, y: Int) -> [String] { ["idb", "ui", "tap", "--udid", udid, String(x), String(y)] }
    public static func idbSwipe(_ udid: String, x1: Int, y1: Int, x2: Int, y2: Int) -> [String] {
        ["idb", "ui", "swipe", "--udid", udid, String(x1), String(y1), String(x2), String(y2)]
    }
    public static func idbText(_ udid: String, _ s: String) -> [String] { ["idb", "ui", "text", "--udid", udid, s] }
    public static func idbButton(_ udid: String, _ name: String) -> [String] { ["idb", "ui", "button", "--udid", udid, name] }
}

public enum IOSParsing {
    private struct SimList: Decodable { let devices: [String: [Sim]] }
    private struct Sim: Decodable { let udid: String; let name: String; let state: String; let isAvailable: Bool? }

    /// Parses `xcrun simctl list devices available -j`. Runtime key `com.apple.CoreSimulator.SimRuntime.iOS-17-5` -> "iOS 17.5".
    public static func parseDevices(_ data: Data) throws -> [Device] {
        let list: SimList
        do { list = try JSONDecoder().decode(SimList.self, from: data) } catch { throw DeviceError.parse("simctl json: \(error)") }
        var out: [Device] = []
        for (runtime, sims) in list.devices.sorted(by: { $0.key < $1.key }) {
            let rt = runtimeName(runtime)
            for s in sims where s.isAvailable ?? true {
                out.append(Device(id: s.udid, platform: .ios, name: "\(s.name) (\(rt))", rawState: s.state, isEmulator: true, isBooted: s.state == "Booted"))
            }
        }
        return out
    }
    static func runtimeName(_ key: String) -> String {
        guard let last = key.split(separator: ".").last else { return key }
        let parts = last.split(separator: "-").map(String.init)
        guard parts.count >= 2 else { return String(last) }
        return parts[0] + " " + parts.dropFirst().joined(separator: ".")
    }
}

public final class IOSSimulatorController: DeviceController {
    public let platform = DevicePlatform.ios
    private let runner: ProcessRunner
    private let scratchDirectory: String
    public init(runner: ProcessRunner, scratchDirectory: String = NSTemporaryDirectory()) { self.runner = runner; self.scratchDirectory = scratchDirectory }

    public func list() async throws -> [Device] { try IOSParsing.parseDevices(try await runner.runChecked(IOSCommands.list()).stdout) }
    public func boot(_ id: String) async throws { try await runner.runChecked(IOSCommands.boot(id)) }
    public func shutdown(_ id: String) async throws { try await runner.runChecked(IOSCommands.shutdown(id)) }
    public func screenshot(_ id: String) async throws -> Data {
        let path = (scratchDirectory as NSString).appendingPathComponent("kmpstudio-\(id).png")
        try await runner.runChecked(IOSCommands.screenshot(id, path: path))
        defer { try? FileManager.default.removeItem(atPath: path) }
        return try Data(contentsOf: URL(fileURLWithPath: path))
    }
    public func inject(_ id: String, _ event: InputEvent) async throws {
        switch event {
        case .tap(let x, let y): try await runner.runChecked(IOSCommands.idbTap(id, x: x, y: y))
        case .swipe(let x1, let y1, let x2, let y2, _): try await runner.runChecked(IOSCommands.idbSwipe(id, x1: x1, y1: y1, x2: x2, y2: y2))
        case .text(let s): try await runner.runChecked(IOSCommands.idbText(id, s))
        case .key(let k): try await runner.runChecked(IOSCommands.idbButton(id, k))
        }
    }
    public func openUrl(_ id: String, _ url: String) async throws { try await runner.runChecked(IOSCommands.openUrl(id, url)) }
    public func startLogStream(_ id: String, onLine: @escaping @Sendable (String) -> Void) throws -> LogStreamHandle {
        let h = try runner.stream(IOSCommands.logStream(id), onLine: onLine)
        return LogStreamHandle { h.cancel() }
    }
    public func install(_ id: String, path: String) async throws { try await runner.runChecked(IOSCommands.install(id, app: path)) }
    public func launch(_ id: String, appId: String) async throws { try await runner.runChecked(IOSCommands.launch(id, bundleId: appId)) }
}
