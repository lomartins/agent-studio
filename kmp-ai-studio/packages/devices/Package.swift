// swift-tools-version:5.9
import PackageDescription

let package = Package(
    name: "DeviceKit",
    platforms: [.macOS(.v14)],
    products: [.library(name: "DeviceKit", targets: ["DeviceKit"])],
    targets: [
        .target(name: "DeviceKit"),
        .testTarget(name: "DeviceKitTests", dependencies: ["DeviceKit"], resources: [.copy("Fixtures")]),
    ]
)
