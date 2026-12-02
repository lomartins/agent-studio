import Foundation

/// adb / emulator argv builders. Every string is a pure function so tests assert exact argv.
public enum AndroidCommands {
    public static func devices() -> [String] { ["adb", "devices", "-l"] }
    public static func screencap(_ serial: String) -> [String] { ["adb", "-s", serial, "exec-out", "screencap", "-p"] }
    public static func tap(_ serial: String, x: Int, y: Int) -> [String] { ["adb", "-s", serial, "shell", "input", "tap", String(x), String(y)] }
    public static func swipe(_ serial: String, x1: Int, y1: Int, x2: Int, y2: Int, durationMs: Int?) -> [String] {
        var a = ["adb", "-s", serial, "shell", "input", "swipe", String(x1), String(y1), String(x2), String(y2)]
        if let d = durationMs { a.append(String(d)) }
        return a
    }
    /// `input text` treats %s as space and needs shell escaping; the whole text is one argv element and the device shell re-parses it.
    public static func text(_ serial: String, _ s: String) -> [String] { ["adb", "-s", serial, "shell", "input", "text", escapeInputText(s)] }
    public static func key(_ serial: String, _ k: String) -> [String] { ["adb", "-s", serial, "shell", "input", "keyevent", k] }
    public static func openUrl(_ serial: String, _ url: String) -> [String] {
        ["adb", "-s", serial, "shell", "am", "start", "-a", "android.intent.action.VIEW", "-d", url]
    }
    public static func logcat(_ serial: String) -> [String] { ["adb", "-s", serial, "logcat", "-v", "threadtime"] }
    public static func install(_ serial: String, apk: String) -> [String] { ["adb", "-s", serial, "install", "-r", apk] }
    public static func launch(_ serial: String, package: String) -> [String] {
        ["adb", "-s", serial, "shell", "monkey", "-p", package, "-c", "android.intent.category.LAUNCHER", "1"]
    }
    public static func emuKill(_ serial: String) -> [String] { ["adb", "-s", serial, "emu", "kill"] }
    public static func bootCompleted(_ serial: String) -> [String] { ["adb", "-s", serial, "shell", "getprop", "sys.boot_completed"] }
    public static func emulator(avd: String, grpcPort: Int) -> [String] {
        ["emulator", "-avd", avd, "-no-window", "-no-audio", "-no-boot-anim", "-grpc", String(grpcPort)]
    }
    public static func escapeInputText(_ s: String) -> String {
        var out = ""
        for ch in s {
            switch ch {
            case " ": out += "%s"
            case "%": out += "\\%"
            case "\\", "\"", "'", "(", ")", "&", "|", ";", "<", ">", "$", "`", "*", "?", "#", "~": out += "\\\(ch)"
            default: out.append(ch)
            }
        }
        return out
    }
}

public enum AndroidParsing {
    /// Parses `adb devices -l`. Header and daemon-start lines ("* daemon ...") are skipped.
    public static func parseDevices(_ text: String) -> [Device] {
        var result: [Device] = []
        for raw in text.split(whereSeparator: \.isNewline) {
            let line = String(raw).trimmingCharacters(in: .whitespaces)
            if line.isEmpty || line.hasPrefix("List of devices") || line.hasPrefix("*") { continue }
            let parts = line.split(whereSeparator: { $0 == " " || $0 == "\t" }).map(String.init)
            guard parts.count >= 2 else { continue }
            let serial = parts[0], state = parts[1]
            var kv: [String: String] = [:]
            for p in parts.dropFirst(2) { if let i = p.firstIndex(of: ":") { kv[String(p[..<i])] = String(p[p.index(after: i)...]) } }
            let name = kv["model"] ?? kv["device"] ?? serial
            result.append(Device(id: serial, platform: .android, name: name.replacingOccurrences(of: "_", with: " "),
                                 rawState: state, isEmulator: serial.hasPrefix("emulator-"), isBooted: state == "device"))
        }
        return result
    }
}

public final class AndroidController: DeviceController {
    public let platform = DevicePlatform.android
    private let runner: ProcessRunner
    public let grpcPort: Int
    /// serial -> AVD name for devices booted by this controller (AVD names come from `emulator -list-avds`).
    public init(runner: ProcessRunner, grpcPort: Int = 8554) { self.runner = runner; self.grpcPort = grpcPort }

    public func list() async throws -> [Device] {
        AndroidParsing.parseDevices(try await runner.runChecked(AndroidCommands.devices()).stdoutString)
    }
    /// `id` is an AVD name. Spawns the emulator headless (fire and forget); poll `list()` + `bootCompleted` afterwards.
    public func boot(_ id: String) async throws {
        _ = try runner.stream(AndroidCommands.emulator(avd: id, grpcPort: grpcPort), onLine: { _ in })
    }
    public func shutdown(_ id: String) async throws { try await runner.runChecked(AndroidCommands.emuKill(id)) }
    public func screenshot(_ id: String) async throws -> Data { try await runner.runChecked(AndroidCommands.screencap(id)).stdout }
    public func inject(_ id: String, _ event: InputEvent) async throws {
        switch event {
        case .tap(let x, let y): try await runner.runChecked(AndroidCommands.tap(id, x: x, y: y))
        case .swipe(let x1, let y1, let x2, let y2, let d): try await runner.runChecked(AndroidCommands.swipe(id, x1: x1, y1: y1, x2: x2, y2: y2, durationMs: d))
        case .text(let s): try await runner.runChecked(AndroidCommands.text(id, s))
        case .key(let k): try await runner.runChecked(AndroidCommands.key(id, k))
        }
    }
    public func openUrl(_ id: String, _ url: String) async throws { try await runner.runChecked(AndroidCommands.openUrl(id, url)) }
    public func startLogStream(_ id: String, onLine: @escaping @Sendable (String) -> Void) throws -> LogStreamHandle {
        let h = try runner.stream(AndroidCommands.logcat(id), onLine: onLine)
        return LogStreamHandle { h.cancel() }
    }
    public func install(_ id: String, path: String) async throws { try await runner.runChecked(AndroidCommands.install(id, apk: path)) }
    public func launch(_ id: String, appId: String) async throws { try await runner.runChecked(AndroidCommands.launch(id, package: appId)) }
}
