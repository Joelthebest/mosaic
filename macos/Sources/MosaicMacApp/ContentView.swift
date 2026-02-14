import AppKit
import SwiftUI

struct ContentView: View {
    @EnvironmentObject private var appState: AppState
    @StateObject private var dashboardViewModel = DashboardViewModel()
    @State private var webViewReloadID = UUID()

    var body: some View {
        VStack(spacing: 0) {
            headerControls
            Divider()
            TabView {
                frontendTab
                    .tabItem {
                        Label("Frontend", systemImage: "safari")
                    }

                backendTab
                    .tabItem {
                        Label("Backend", systemImage: "server.rack")
                    }
            }
        }
        .task {
            await refreshBackendData()
        }
    }

    private var headerControls: some View {
        VStack(alignment: .leading, spacing: 12) {
            Text("Mosaic Mac Client")
                .font(.title2)
                .fontWeight(.semibold)

            HStack(spacing: 12) {
                VStack(alignment: .leading) {
                    Text("Frontend URL")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                    TextField("http://localhost:3000", text: $appState.frontendURLString)
                        .textFieldStyle(.roundedBorder)
                }

                VStack(alignment: .leading) {
                    Text("Backend URL")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                    TextField("http://127.0.0.1:8000", text: $appState.backendURLString)
                        .textFieldStyle(.roundedBorder)
                }

                VStack(alignment: .leading) {
                    Text("Tenant ID")
                        .font(.caption)
                        .foregroundStyle(.secondary)
                    TextField("required for inventory", text: $appState.tenantID)
                        .textFieldStyle(.roundedBorder)
                }
            }

            HStack(spacing: 10) {
                Button("Reload Frontend") {
                    webViewReloadID = UUID()
                }

                Button("Refresh Backend") {
                    Task {
                        await refreshBackendData()
                    }
                }
                .keyboardShortcut("r", modifiers: [.command])

                if let frontendURL = appState.frontendURL {
                    Button("Open Frontend in Browser") {
                        NSWorkspace.shared.open(frontendURL)
                    }
                }

                Spacer()
            }
        }
        .padding(16)
    }

    private var frontendTab: some View {
        Group {
            if let frontendURL = appState.frontendURL {
                FrontendWebView(url: frontendURL)
                    .id(webViewReloadID)
            } else {
                VStack(spacing: 8) {
                    Image(systemName: "xmark.circle")
                        .font(.title2)
                    Text("Invalid Frontend URL")
                        .font(.headline)
                    Text("Set a valid URL in the header controls.")
                        .foregroundStyle(.secondary)
                }
            }
        }
    }

    private var backendTab: some View {
        VStack(alignment: .leading, spacing: 12) {
            HStack(spacing: 18) {
                statusBadge(title: "Backend Health", value: dashboardViewModel.backendStatusLabel)
                statusBadge(title: "Inventory Items", value: "\(dashboardViewModel.inventoryItems.count)")
                statusBadge(title: "Last Sync", value: dashboardViewModel.lastSyncLabel)
                Spacer()
                if dashboardViewModel.isLoading {
                    ProgressView()
                }
            }
            .padding(.horizontal, 16)
            .padding(.top, 12)

            if let errorMessage = dashboardViewModel.errorMessage {
                Text("Error: \(errorMessage)")
                    .foregroundStyle(.red)
                    .padding(.horizontal, 16)
            }

            List(dashboardViewModel.inventoryItems) { item in
                HStack {
                    VStack(alignment: .leading) {
                        Text(item.sku)
                            .fontWeight(.semibold)
                        Text(item.description)
                            .font(.caption)
                            .foregroundStyle(.secondary)
                    }
                    Spacer()
                    Text("On hand: \(item.onHand)")
                    Text("Reorder: \(item.reorderPoint)")
                    Text("Lead: \(item.leadTimeDays)d")
                }
                .padding(.vertical, 2)
            }
            .listStyle(.inset)
        }
    }

    @ViewBuilder
    private func statusBadge(title: String, value: String) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(title)
                .font(.caption)
                .foregroundStyle(.secondary)
            Text(value)
                .font(.headline)
        }
        .padding(.horizontal, 10)
        .padding(.vertical, 8)
        .background(Color.gray.opacity(0.12), in: RoundedRectangle(cornerRadius: 8, style: .continuous))
    }

    private func refreshBackendData() async {
        await dashboardViewModel.refresh(healthURL: appState.backendHealthURL, inventoryURL: appState.backendInventoryURL)
    }
}
