// swift-tools-version:5.9
// L10nKit: JSON locale dictionaries, ICU-subset message formatting, CLDR plural rules,
// locale resolution and fallback. Foundation only, so it builds on macOS and on Linux (Docker).
import PackageDescription

let package = Package(
    name: "L10nKit",
    platforms: [.macOS(.v14)],
    products: [.library(name: "L10nKit", targets: ["L10nKit"])],
    targets: [
        .target(name: "L10nKit"),
        .testTarget(name: "L10nKitTests", dependencies: ["L10nKit"]),
    ]
)
