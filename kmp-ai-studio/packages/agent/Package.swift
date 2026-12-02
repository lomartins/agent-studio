// swift-tools-version:5.9
import PackageDescription

let package = Package(
    name: "AgentKit",
    platforms: [.macOS(.v14)],
    products: [.library(name: "AgentKit", targets: ["AgentKit"])],
    targets: [
        .target(name: "AgentKit", resources: [.process("Resources")]),
        .testTarget(name: "AgentKitTests", dependencies: ["AgentKit"]),
    ]
)
