import SwiftUI

struct ContentView: View {
    var body: some View {
        VStack(alignment: .leading, spacing: 20) {
            Text("Persona Studio")
                .font(.largeTitle.bold())
            Text("设置后端地址后进入通话。角色会先打招呼，插话会打断，也可以静音。")
                .foregroundStyle(.secondary)
            NavigationLink("进入通话") {
                CallView()
            }
            .buttonStyle(.borderedProminent)
            NavigationLink("设置") {
                SettingsView()
            }
            Spacer()
        }
        .padding()
        .frame(maxWidth: .infinity, alignment: .leading)
    }
}
