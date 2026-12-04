import Foundation

struct Persona: Codable, Equatable, Hashable, Identifiable {
    let id: String
    let name: String
    let bio: String
    let avatar: String
    let language: String
    let systemPrompt: String
    let greeting: String

    var avatarURL: URL? {
        BackendSettings.resourceURL(avatar)
    }
}

enum PersonaCodec {
    static func decoder() -> JSONDecoder {
        let decoder = JSONDecoder()
        decoder.keyDecodingStrategy = .convertFromSnakeCase
        return decoder
    }
}
