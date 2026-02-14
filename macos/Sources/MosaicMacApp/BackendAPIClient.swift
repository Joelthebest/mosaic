import Foundation

enum APIError: Error, LocalizedError {
    case invalidURL
    case unexpectedStatus(Int)

    var errorDescription: String? {
        switch self {
        case .invalidURL:
            return "Invalid URL configuration."
        case .unexpectedStatus(let code):
            return "Unexpected HTTP status: \(code)"
        }
    }
}

struct BackendAPIClient {
    private let decoder = JSONDecoder()

    func fetchHealth(from healthURL: URL?) async throws -> HealthResponse {
        guard let healthURL else { throw APIError.invalidURL }
        let (data, response) = try await URLSession.shared.data(from: healthURL)
        try validate(response: response)
        return try decoder.decode(HealthResponse.self, from: data)
    }

    func fetchInventory(from inventoryURL: URL?) async throws -> [InventoryItem] {
        guard let inventoryURL else { throw APIError.invalidURL }
        let (data, response) = try await URLSession.shared.data(from: inventoryURL)
        try validate(response: response)
        return try decoder.decode([InventoryItem].self, from: data)
    }

    private func validate(response: URLResponse) throws {
        guard let httpResponse = response as? HTTPURLResponse else {
            throw APIError.unexpectedStatus(-1)
        }
        guard (200...299).contains(httpResponse.statusCode) else {
            throw APIError.unexpectedStatus(httpResponse.statusCode)
        }
    }
}
