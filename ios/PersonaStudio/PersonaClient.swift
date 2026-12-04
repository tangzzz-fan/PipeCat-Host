import Foundation

enum PersonaClient {
    static func fetchAll() async throws -> [Persona] {
        let url = try BackendSettings.personasURL()
        do {
            let (data, response) = try await URLSession.shared.data(from: url)
            guard let http = response as? HTTPURLResponse, (200 ..< 300).contains(http.statusCode) else {
                throw PersonaClientError.unreachable
            }
            return try PersonaCodec.decoder().decode([Persona].self, from: data)
        } catch {
            throw PersonaClientError.unreachable
        }
    }
}

enum PersonaClientError: LocalizedError {
    case unreachable

    var errorDescription: String? {
        "无法连接到后端。请检查设置里的地址，确认后端已启动。"
    }
}
