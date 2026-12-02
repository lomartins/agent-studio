// swift-tools-version:5.9
import PackageDescription

let package = Package(
    name: "GenUIKit",
    platforms: [.macOS(.v14)],
    products: [.library(name: "GenUIKit", targets: ["GenUIKit"])],
    targets: [
        .target(name: "GenUIKit"),
        .testTarget(name: "GenUIKitTests", dependencies: ["GenUIKit"], resources: [.copy("Fixtures")]),
    ]
)
