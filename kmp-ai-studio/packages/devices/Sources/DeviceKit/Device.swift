import Foundation

public enum DevicePlatform: String, Codable, Sendable { case android, ios }

public struct Device: Codable, Equatable, Hashable, Sendable {
    public var id: String              // adb serial or simulator UDID
    public var platform: DevicePlatform
    public var name: String
    /// Raw platform state: adb "device" | "offline" | "unauthorized"; simctl "Booted" | "Shutdown".
    public var rawState: String
    public var isEmulator: Bool
    public var isBooted: Bool
    public init(id: String, platform: DevicePlatform, name: String, rawState: String, isEmulator: Bool, isBooted: Bool) {
        self.id = id; self.platform = platform; self.name = name; self.rawState = rawState; self.isEmulator = isEmulator; self.isBooted = isBooted
    }
}
