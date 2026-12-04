import SwiftUI

struct CallView: View {
    let persona: Persona
    @Environment(\.dismiss) private var dismiss
    @StateObject private var session: CallSessionModel

    init(persona: Persona) {
        self.persona = persona
        _session = StateObject(wrappedValue: CallSessionModel(personaId: persona.id))
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            Text(session.statusLabel)
                .font(.headline)
            Text(String(describing: session.transportState))
                .font(.caption)
                .foregroundStyle(.secondary)

            captionBlock(title: "你", text: session.userTranscript.isEmpty ? "…" : session.userTranscript)

            VStack(alignment: .leading, spacing: 4) {
                Text(persona.name)
                    .font(.caption)
                    .foregroundStyle(.secondary)
                HStack(spacing: 0) {
                    Text(session.botBefore)
                    Text(session.botCurrentWord)
                        .background(Color.yellow.opacity(0.5))
                    Text(session.botUnspoken)
                        .foregroundStyle(.secondary)
                }
                .font(.body)
            }
            .padding()
            .frame(maxWidth: .infinity, alignment: .leading)
            .background(Color.orange.opacity(0.12))
            .clipShape(RoundedRectangle(cornerRadius: 12))

            if let error = session.lastError {
                Text(error)
                    .foregroundStyle(.red)
                    .font(.footnote)
            }

            if session.micDenied {
                Text("麦克风权限被拒绝。请到系统设置 → Persona Studio 打开麦克风。")
                    .foregroundStyle(.red)
                if let settings = URL(string: UIApplication.openSettingsURLString) {
                    Link("打开系统设置", destination: settings)
                }
            }

            HStack {
                Button(session.muted ? "取消静音" : "静音") {
                    session.toggleMute()
                }
                .disabled(session.transportState != .ready)
                Button("挂断", role: .destructive) {
                    session.hangUp()
                    dismiss()
                }
                if session.canReconnect {
                    Button("重新连接") {
                        Task { await session.reconnect() }
                    }
                }
            }

            Button(session.showDebug ? "收起调试" : "调试") {
                session.showDebug.toggle()
            }
            if session.showDebug {
                VStack(alignment: .leading, spacing: 8) {
                    Text("连接状态：\(session.statusLabel) \(String(describing: session.transportState))")
                    Text("最近错误：\(session.lastError ?? "无")")
                    ScrollView {
                        LazyVStack(alignment: .leading, spacing: 4) {
                            ForEach(session.debugEvents, id: \.self) { line in
                                Text(line)
                                    .font(.system(.caption, design: .monospaced))
                            }
                        }
                    }
                    .frame(maxHeight: 160)
                }
                .padding(8)
                .background(Color.black.opacity(0.06))
                .clipShape(RoundedRectangle(cornerRadius: 8))
            }

            Spacer()
        }
        .padding()
        .navigationTitle("通话")
        .navigationBarBackButtonHidden(true)
        .task {
            await session.start()
        }
        .onDisappear {
            session.hangUp()
        }
    }

    private func captionBlock(title: String, text: String) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(title)
                .font(.caption)
                .foregroundStyle(.secondary)
            Text(text)
        }
        .padding()
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(Color.gray.opacity(0.12))
        .clipShape(RoundedRectangle(cornerRadius: 12))
    }
}
