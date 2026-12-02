import Foundation

/// Placeholder contract from track-design REPORT section 9: state idle|booting|streaming|error,
/// frame.source grpc|scrcpy|simctl-poll|screencapturekit.
public enum DeviceRunState: String, Codable, Sendable, CaseIterable { case idle, booting, streaming, error }
public enum FrameSource: String, Codable, Sendable {
    case grpc, scrcpy
    case simctlPoll = "simctl-poll"
    case screenCaptureKit = "screencapturekit"
}

public struct FrameInfo: Codable, Equatable, Sendable {
    public var source: FrameSource
    public var width: Int?
    public var height: Int?
    public var fps: Double?
    public init(source: FrameSource, width: Int? = nil, height: Int? = nil, fps: Double? = nil) {
        self.source = source; self.width = width; self.height = height; self.fps = fps
    }
}

public struct DeviceState: Codable, Equatable, Sendable {
    public var deviceId: String
    public var platform: DevicePlatform
    public var state: DeviceRunState
    public var frame: FrameInfo?
    public var error: String?
    public init(deviceId: String, platform: DevicePlatform, state: DeviceRunState, frame: FrameInfo? = nil, error: String? = nil) {
        self.deviceId = deviceId; self.platform = platform; self.state = state; self.frame = frame; self.error = error
    }
}
