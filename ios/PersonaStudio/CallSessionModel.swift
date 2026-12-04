import AVFoundation
import Foundation
import PipecatClientIOS
import PipecatClientIOSSmallWebrtc

@MainActor
final class CallSessionModel: ObservableObject {
    let personaId: String

    @Published var transportState: TransportState = .disconnected
    @Published var userTranscript = ""
    @Published var botBefore = ""
    @Published var botCurrentWord = ""
    @Published var botUnspoken = ""
    @Published var muted = false
    @Published var lastError: String?
    @Published var micDenied = false
    @Published var debugEvents: [String] = []
    @Published var showDebug = false

    private var client: PipecatClient?
    private var previousSpoken = ""
    private var userHangup = false

    init(personaId: String) {
        self.personaId = personaId
    }

    var statusLabel: String {
        switch transportState {
        case .ready:
            return "角色已就绪"
        case .connected:
            return "已连接"
        case .disconnected, .disconnecting, .error:
            return "已断开"
        default:
            return "连接中"
        }
    }

    var canReconnect: Bool {
        switch transportState {
        case .disconnected, .error:
            return true
        default:
            return false
        }
    }

    func start() async {
        lastError = nil
        micDenied = false
        userHangup = false
        appendDebug("start")
        do {
            try configureAudioSession()
            try await requestMicrophone()
            try connectClient()
        } catch {
            lastError = error.localizedDescription
            appendDebug("error \(error.localizedDescription)")
        }
    }

    func hangUp() {
        userHangup = true
        appendDebug("hangUp")
        muted = false
        client?.disconnect(completion: nil)
        client?.release()
        client = nil
        transportState = .disconnected
    }

    func reconnect() async {
        hangUp()
        await start()
    }

    func toggleMute() {
        muted.toggle()
        let enable = !muted
        Task {
            try? await client?.enableMic(enable: enable)
        }
        appendDebug(muted ? "muted" : "unmuted")
    }

    private func connectClient() throws {
        let offerURL = try BackendSettings.offerURL()
        let ice = IceConfig(iceServers: [IceServer(urls: ["stun:stun.l.google.com:19302"])])
        let options = PipecatClientOptions(
            transport: SmallWebRTCTransport(iceConfig: ice),
            enableMic: true,
            enableCam: false
        )
        let nextClient = PipecatClient(options: options)
        nextClient.delegate = self
        client = nextClient

        let params = SmallWebRTCTransportConnectionParams(
            webrtcRequestParams: APIRequest(
                endpoint: offerURL,
                requestData: .object(["persona_id": .string(personaId)])
            ),
            iceConfig: ice
        )
        nextClient.connect(transportParams: params) { [weak self] result in
            Task { @MainActor in
                if case .failure(let error) = result {
                    self?.lastError = error.localizedDescription
                    self?.appendDebug("connect failed \(error.localizedDescription)")
                }
            }
        }
        appendDebug("connect \(offerURL.absoluteString)")
    }

    private func configureAudioSession() throws {
        let session = AVAudioSession.sharedInstance()
        try session.setCategory(
            .playAndRecord,
            mode: .voiceChat,
            options: [.defaultToSpeaker, .allowBluetoothHFP]
        )
        try session.setActive(true)
        if session.isInputGainSettable {
            try session.setInputGain(1.0)
        }
        appendDebug("audio session voiceChat")
    }

    private func requestMicrophone() async throws {
        let granted = await withCheckedContinuation { continuation in
            AVAudioApplication.requestRecordPermission { allowed in
                continuation.resume(returning: allowed)
            }
        }
        if !granted {
            micDenied = true
            throw CallSessionError.microphoneDenied
        }
    }

    private func appendDebug(_ line: String) {
        let stamp = ISO8601DateFormatter().string(from: Date())
        debugEvents.append("\(stamp) \(line)")
        if debugEvents.count > 80 {
            debugEvents.removeFirst(debugEvents.count - 80)
        }
    }

    private func applyBotOutput(spoken: String, unspoken: String) {
        botUnspoken = unspoken
        if spoken.isEmpty {
            previousSpoken = ""
            botBefore = ""
            botCurrentWord = ""
            return
        }
        if spoken == previousSpoken {
            return
        }
        if spoken.hasPrefix(previousSpoken) {
            botBefore = previousSpoken
            botCurrentWord = String(spoken.dropFirst(previousSpoken.count))
        } else {
            botBefore = ""
            botCurrentWord = spoken
        }
        previousSpoken = spoken
    }
}

extension CallSessionModel: PipecatClientDelegate {
    nonisolated func onTransportStateChanged(state: TransportState) {
        Task { @MainActor in
            self.transportState = state
            self.appendDebug("rtvi transport-state \(String(describing: state))")
            if state == .ready {
                try? self.configureAudioSession()
            }
            if (state == .disconnected || state == .error) && !self.userHangup {
                self.lastError = self.lastError ?? "连接已断开"
            }
        }
    }

    nonisolated func onBotReady(botReadyData: BotReadyData) {
        Task { @MainActor in
            self.appendDebug("rtvi bot-ready")
        }
    }

    nonisolated func onBotInterrupted() {
        Task { @MainActor in
            self.appendDebug("rtvi bot-interrupted")
        }
    }

    nonisolated func onUserStartedSpeaking() {
        Task { @MainActor in
            self.appendDebug("rtvi user-started-speaking")
        }
    }

    nonisolated func onUserStoppedSpeaking() {
        Task { @MainActor in
            self.appendDebug("rtvi user-stopped-speaking")
        }
    }

    nonisolated func onUserInput(data: UserInputData) {
        Task { @MainActor in
            guard data.inputType == .transcription else { return }
            self.userTranscript = data.text
            self.appendDebug("rtvi user-input \(data.text)")
        }
    }

    nonisolated func onBotOutput(data: BotOutputData) {
        Task { @MainActor in
            let spoken = data.spokenProgress?.accumulatedText ?? data.text
            let unspoken = data.spokenProgress?.remainingText ?? ""
            self.applyBotOutput(spoken: spoken, unspoken: unspoken)
            self.appendDebug("rtvi bot-output \(spoken)")
        }
    }

    nonisolated func onError(message: RTVIMessageInbound) {
        Task { @MainActor in
            let text = message.data ?? "未知错误"
            self.lastError = text
            self.appendDebug("rtvi error \(text)")
        }
    }
}

enum CallSessionError: LocalizedError {
    case microphoneDenied

    var errorDescription: String? {
        switch self {
        case .microphoneDenied:
            return "麦克风权限被拒绝。请到系统设置里为 Persona Studio 打开麦克风。"
        }
    }
}
