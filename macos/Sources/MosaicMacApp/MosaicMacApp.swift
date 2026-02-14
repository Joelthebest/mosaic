import SwiftUI

@main
struct MosaicMacApp: App {
    @StateObject private var appState = AppState()

    var body: some Scene {
        WindowGroup("Mosaic Mac Client") {
            ContentView()
                .environmentObject(appState)
                .frame(minWidth: 1180, minHeight: 760)
        }
    }
}
