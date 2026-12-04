import Foundation

@MainActor
final class PersonaListModel: ObservableObject {
    @Published var personas: [Persona] = []
    @Published var errorMessage: String?
    @Published var loading = false

    func load() async {
        loading = true
        errorMessage = nil
        defer { loading = false }
        do {
            personas = try await PersonaClient.fetchAll()
        } catch {
            personas = []
            errorMessage = error.localizedDescription
        }
    }
}
