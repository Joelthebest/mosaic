import Foundation

@MainActor
final class AppState: ObservableObject {
    @Published var frontendURLString: String
    @Published var backendURLString: String
    @Published var tenantID: String

    init() {
        let environment = ProcessInfo.processInfo.environment
        self.frontendURLString = environment["MOSAIC_FRONTEND_URL"] ?? "http://localhost:3000"
        self.backendURLString = environment["MOSAIC_BACKEND_URL"] ?? "http://127.0.0.1:8000"
        self.tenantID = environment["MOSAIC_TENANT_ID"] ?? ""
    }

    var frontendURL: URL? {
        URL(string: frontendURLString)
    }

    var backendHealthURL: URL? {
        URL(string: "\(backendURLString)/healthz")
    }

    var backendInventoryURL: URL? {
        guard !tenantID.isEmpty else { return nil }
        return URL(string: "\(backendURLString)/v1/inventory/items?tenant_id=\(tenantID)")
    }
}
