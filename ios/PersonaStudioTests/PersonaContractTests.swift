import XCTest
@testable import PersonaStudio

final class PersonaContractTests: XCTestCase {
    func testSeedXiaochengDecodesIntoPersona() throws {
        let url = try XCTUnwrap(
            Bundle(for: PersonaContractTests.self).url(forResource: "xiaocheng", withExtension: "json")
        )
        let data = try Data(contentsOf: url)
        let persona = try PersonaCodec.decoder().decode(Persona.self, from: data)
        XCTAssertEqual(persona.id, "xiaocheng")
        XCTAssertEqual(persona.name, "小澄")
        XCTAssertEqual(persona.bio, "一个友善的中文语音助手，适合在试聊页和手机上演示实时对话。")
        XCTAssertEqual(persona.avatar, "/static/avatars/xiaocheng.png")
        XCTAssertEqual(persona.language, "zh-CN")
        XCTAssertEqual(persona.systemPrompt, "你是小澄，一个友善的中文语音助手。用自然、简短的中文回答。")
        XCTAssertEqual(persona.greeting, "你好，我是小澄。今天想聊点什么？")
    }
}
