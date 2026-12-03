import Foundation

struct BackendSettings {
    static let defaultURLString = "http://localhost:7860"
    private static let storageKey = "persona.studio.backendURL"

    static var urlString: String {
        get {
            let stored = UserDefaults.standard.string(forKey: storageKey)?.trimmingCharacters(in: .whitespacesAndNewlines)
            if let stored, !stored.isEmpty {
                return stored
            }
            return defaultURLString
        }
        set {
            UserDefaults.standard.set(newValue.trimmingCharacters(in: .whitespacesAndNewlines), forKey: storageKey)
        }
    }

    static func healthURL() throws -> URL {
        try endpoint("health")
    }

    static func offerURL() throws -> URL {
        try endpoint("api/offer")
    }

    private static func endpoint(_ path: String) throws -> URL {
        guard var components = URLComponents(string: urlString) else {
            throw BackendSettingsError.invalidURL
        }
        let trimmed = path.trimmingCharacters(in: CharacterSet(charactersIn: "/"))
        components.path = "/" + trimmed
        guard let url = components.url else {
            throw BackendSettingsError.invalidURL
        }
        return url
    }
}

enum BackendSettingsError: LocalizedError {
    case invalidURL

    var errorDescription: String? {
        "后端地址无效。请填写类似 http://192.168.1.10:7860 的地址。"
    }
}
