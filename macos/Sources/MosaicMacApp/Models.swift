import Foundation

struct HealthResponse: Decodable {
    let status: String
}

struct InventoryItem: Decodable, Identifiable {
    let sku: String
    let description: String
    let onHand: Int
    let reorderPoint: Int
    let leadTimeDays: Int

    enum CodingKeys: String, CodingKey {
        case sku
        case description
        case onHand = "on_hand"
        case reorderPoint = "reorder_point"
        case leadTimeDays = "lead_time_days"
    }

    var id: String {
        sku
    }
}
