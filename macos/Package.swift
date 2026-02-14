// swift-tools-version: 6.2

import PackageDescription

let package = Package(
    name: "MosaicMacApp",
    platforms: [
        .macOS(.v13),
    ],
    products: [
        .executable(name: "MosaicMacApp", targets: ["MosaicMacApp"]),
    ],
    targets: [
        .executableTarget(
            name: "MosaicMacApp"
        ),
    ]
)
