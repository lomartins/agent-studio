import Foundation

public struct ProcessResult: Equatable, Sendable {
    public var exitCode: Int32
    public var stdout: Data
    public var stderr: String
    public init(exitCode: Int32, stdout: Data = Data(), stderr: String = "") { self.exitCode = exitCode; self.stdout = stdout; self.stderr = stderr }
    public var stdoutString: String { String(decoding: stdout, as: UTF8.self) }
}

public enum DeviceError: Error, Equatable, Sendable {
    case commandFailed(argv: [String], exitCode: Int32, stderr: String)
    case parse(String)
    case unsupported(String)
    case toolNotFound(String)
}

/// Handle for a long-running process (log stream). `cancel()` terminates it.
public protocol ProcessHandle: Sendable { func cancel() }

/// All external commands go through this protocol so tests assert exact argv. Never use a shell string.
public protocol ProcessRunner: Sendable {
    func run(_ argv: [String]) async throws -> ProcessResult
    /// Streams stdout line by line. `onLine` is called on an arbitrary queue.
    func stream(_ argv: [String], onLine: @escaping @Sendable (String) -> Void) throws -> ProcessHandle
}

/// Foundation `Process` implementation. argv[0] is resolved through `toolPaths` (e.g. ["adb": "/.../platform-tools/adb"]) then PATH via /usr/bin/env.
public final class SystemProcessRunner: ProcessRunner, @unchecked Sendable {
    public var toolPaths: [String: String]
    public init(toolPaths: [String: String] = [:]) { self.toolPaths = toolPaths }

    private func makeProcess(_ argv: [String]) throws -> Process {
        guard let first = argv.first else { throw DeviceError.toolNotFound("") }
        let p = Process()
        if let abs = toolPaths[first] {
            p.executableURL = URL(fileURLWithPath: abs); p.arguments = Array(argv.dropFirst())
        } else {
            p.executableURL = URL(fileURLWithPath: "/usr/bin/env"); p.arguments = argv
        }
        return p
    }

    public func run(_ argv: [String]) async throws -> ProcessResult {
        let p = try makeProcess(argv)
        let out = Pipe(), err = Pipe()
        p.standardOutput = out; p.standardError = err
        try p.run()
        // Read before waitUntilExit to avoid pipe-buffer deadlock on large screenshots.
        let data = out.fileHandleForReading.readDataToEndOfFile()
        let e = err.fileHandleForReading.readDataToEndOfFile()
        p.waitUntilExit()
        return ProcessResult(exitCode: p.terminationStatus, stdout: data, stderr: String(decoding: e, as: UTF8.self))
    }

    private final class Handle: ProcessHandle, @unchecked Sendable {
        let process: Process
        init(_ p: Process) { process = p }
        func cancel() { if process.isRunning { process.terminate() } }
    }

    public func stream(_ argv: [String], onLine: @escaping @Sendable (String) -> Void) throws -> ProcessHandle {
        let p = try makeProcess(argv)
        let out = Pipe()
        p.standardOutput = out; p.standardError = FileHandle.nullDevice
        let buffer = LineBuffer()
        out.fileHandleForReading.readabilityHandler = { h in
            let d = h.availableData
            if d.isEmpty { h.readabilityHandler = nil; return }
            buffer.feed(d).forEach(onLine)
        }
        try p.run()
        return Handle(p)
    }
}

final class LineBuffer: @unchecked Sendable {
    private let lock = NSLock()
    private var pending = Data()
    func feed(_ d: Data) -> [String] {
        lock.lock(); defer { lock.unlock() }
        pending.append(d)
        var lines: [String] = []
        while let i = pending.firstIndex(of: 0x0A) {
            lines.append(String(decoding: pending[pending.startIndex..<i], as: UTF8.self))
            pending = Data(pending[pending.index(after: i)...])
        }
        return lines
    }
}
