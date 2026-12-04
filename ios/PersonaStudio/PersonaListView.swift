import SwiftUI

struct PersonaListView: View {
    @StateObject private var model = PersonaListModel()

    var body: some View {
        Group {
            if model.loading && model.personas.isEmpty {
                ProgressView("正在加载角色…")
            } else if let error = model.errorMessage, model.personas.isEmpty {
                VStack(alignment: .leading, spacing: 12) {
                    Text(error)
                        .foregroundStyle(.red)
                    Button("重试") {
                        Task { await model.load() }
                    }
                    .buttonStyle(.borderedProminent)
                }
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding()
            } else {
                List(model.personas) { persona in
                    NavigationLink(value: persona) {
                        PersonaRow(persona: persona)
                    }
                }
                .refreshable {
                    await model.load()
                }
            }
        }
        .navigationTitle("角色")
        .toolbar {
            NavigationLink("设置") {
                SettingsView()
            }
        }
        .navigationDestination(for: Persona.self) { persona in
            CallView(persona: persona)
        }
        .task {
            await model.load()
        }
    }
}

struct PersonaRow: View {
    let persona: Persona

    var body: some View {
        HStack(alignment: .top, spacing: 12) {
            AsyncImage(url: persona.avatarURL) { image in
                image.resizable().scaledToFill()
            } placeholder: {
                Color.gray.opacity(0.2)
            }
            .frame(width: 48, height: 48)
            .clipShape(Circle())
            VStack(alignment: .leading, spacing: 4) {
                Text(persona.name)
                    .font(.headline)
                Text(persona.bio)
                    .font(.subheadline)
                    .foregroundStyle(.secondary)
                    .lineLimit(3)
            }
        }
        .padding(.vertical, 4)
    }
}
