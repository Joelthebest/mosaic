import Foundation

@MainActor
final class DashboardViewModel: ObservableObject {
    @Published var backendStatusLabel = "Unknown"
    @Published var inventoryItems: [InventoryItem] = []
    @Published var lastSyncLabel = "Not synced"
    @Published var errorMessage: String?
    @Published var isLoading = false

    private let apiClient = BackendAPIClient()

    func refresh(healthURL: URL?, inventoryURL: URL?) async {
        isLoading = true
        errorMessage = nil
        do {
            async let healthResponse = apiClient.fetchHealth(from: healthURL)
            async let inventoryResponse = apiClient.fetchInventory(from: inventoryURL)
            let (health, inventory) = try await (healthResponse, inventoryResponse)
            backendStatusLabel = health.status.uppercased()
            inventoryItems = inventory
            lastSyncLabel = Self.timestampFormatter.string(from: Date())
        } catch {
            backendStatusLabel = "ERROR"
            inventoryItems = []
            errorMessage = error.localizedDescription
        }
        isLoading = false
    }

    private static let timestampFormatter: DateFormatter = {
        let formatter = DateFormatter()
        formatter.dateStyle = .medium
        formatter.timeStyle = .medium
        return formatter
    }()
}
