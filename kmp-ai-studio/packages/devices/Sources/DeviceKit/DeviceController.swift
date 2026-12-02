import Foundation

public enum InputEvent: Equatable, Sendable {
    case tap(x: Int, y: Int)
    case swipe(x1: Int, y1: Int, x2: Int, y2: Int, durationMs: Int?)
    case text(String)
    /// Android keycode name or number ("KEYCODE_BACK", "4"); iOS: idb button name ("HOME") or keycode.
    case key(String)
}

public struct LogStreamHandle: Sendable {
    private let onCancel: @Sendable () -> Void
    public init(onCancel: @escaping @Sendable () -> Void) { self.onCancel = onCancel }
    public func cancel() { onCancel() }
}

/// One protocol for both platforms (ADR 0005/0006). The UI never branches on platform.
public protocol DeviceController: Sendable {
    var platform: DevicePlatform { get }
    func list() async throws -> [Device]
    func boot(_ id: String) async throws
    func shutdown(_ id: String) async throws
    /// PNG bytes.
    func screenshot(_ id: String) async throws -> Data
    func inject(_ id: String, _ event: InputEvent) async throws
    func openUrl(_ id: String, _ url: String) async throws
    func startLogStream(_ id: String, onLine: @escaping @Sendable (String) -> Void) throws -> LogStreamHandle
    /// Android: path to .apk. iOS: path to .app bundle.
    func install(_ id: String, path: String) async throws
    /// Android: package name (monkey launcher intent). iOS: bundle id.
    func launch(_ id: String, appId: String) async throws
}

extension ProcessRunner {
    /// Runs and throws `commandFailed` on non-zero exit.
    @discardableResult
    func runChecked(_ argv: [String]) async throws -> ProcessResult {
        let r = try await run(argv)
        if r.exitCode != 0 { throw DeviceError.commandFailed(argv: argv, exitCode: r.exitCode, stderr: r.stderr) }
        return r
    }
}
