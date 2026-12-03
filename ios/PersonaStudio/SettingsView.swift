import SwiftUI

struct SettingsView: View {
    @State private var backendURL = BackendSettings.urlString
    @State private var statusMessage = ""
    @State private var isChecking = false

    var body: some View {
        Form {
            Section("后端") {
                TextField("http://192.168.x.x:7860", text: $backendURL)
                    .textInputAutocapitalization(.never)
                    .keyboardType(.URL)
                    .autocorrectionDisabled()
                Button("保存") {
                    BackendSettings.urlString = backendURL
                    statusMessage = "已保存"
                }
                Button(isChecking ? "测试中…" : "测试连通性") {
                    Task { await testHealth() }
                }
                .disabled(isChecking)
            }
            if !statusMessage.isEmpty {
                Section {
                    Text(statusMessage)
                }
            }
        }
        .navigationTitle("设置")
        .onAppear {
            backendURL = BackendSettings.urlString
        }
    }

    private func testHealth() async {
        BackendSettings.urlString = backendURL
        isChecking = true
        defer { isChecking = false }
        do {
            let url = try BackendSettings.healthURL()
            let (data, response) = try await URLSession.shared.data(from: url)
            let code = (response as? HTTPURLResponse)?.statusCode ?? 0
            if code == 200, let body = String(data: data, encoding: .utf8), body.contains("ok") {
                statusMessage = "连通正常"
            } else {
                statusMessage = "健康检查失败（HTTP \(code)）"
            }
        } catch {
            statusMessage = error.localizedDescription
        }
    }
}
