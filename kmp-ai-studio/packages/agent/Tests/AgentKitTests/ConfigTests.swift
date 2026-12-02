import XCTest
@testable import AgentKit

final class ConfigTests: XCTestCase {
    func testBuiltInDefaults() {
        let r = ConfigResolver()
        XCTAssertEqual(r.resolve(mode: .read).maxRounds, 25)
        XCTAssertEqual(r.resolve(mode: .read).maxRoundsSource, .builtIn)
        XCTAssertEqual(r.resolve(mode: .write).maxRounds, 80)
        XCTAssertEqual(r.resolve(mode: .read).timeoutSeconds, 1200)
        XCTAssertEqual(r.resolve(mode: .write).timeoutSeconds, 3600)
    }
    func testPrecedenceSessionProjectUser() {
        var r = ConfigResolver(user: .init(maxRounds: 40), adminCeiling: nil)
        XCTAssertEqual(r.resolve(mode: .read).maxRounds, 40)
        XCTAssertEqual(r.resolve(mode: .read).maxRoundsSource, .user)
        r.project = .init(maxRounds: 60)
        XCTAssertEqual(r.resolve(mode: .read).maxRounds, 60)
        XCTAssertEqual(r.resolve(mode: .read).maxRoundsSource, .project)
        r.session = AgentConfigLayer().applying(SessionCommand.parse("/rounds 50")!)
        XCTAssertEqual(r.resolve(mode: .read).maxRounds, 50)
        XCTAssertEqual(r.resolve(mode: .write).maxRounds, 50)
        XCTAssertEqual(r.resolve(mode: .read).maxRoundsSource, .session)
    }
    func testParseRoundsCommand() {
        XCTAssertEqual(SessionCommand.parse("/rounds 50"), .rounds(50))
        XCTAssertEqual(SessionCommand.parse("  /rounds   7 "), .rounds(7))
        XCTAssertNil(SessionCommand.parse("/rounds"))
        XCTAssertNil(SessionCommand.parse("/rounds abc"))
        XCTAssertNil(SessionCommand.parse("rounds 5"))
    }
    func testParseBudgetCommand() {
        XCTAssertEqual(SessionCommand.parse("/budget 5"), .budget(MicroUSD(micros: 5_000_000)!))
        XCTAssertEqual(SessionCommand.parse("/budget $0.25"), .budget(MicroUSD(micros: 250_000)!))
        XCTAssertNil(SessionCommand.parse("/budget -1"))
        XCTAssertNil(SessionCommand.parse("/budget 1.1234567"))
    }
    func testClampLowHighAndAdminCeiling() {
        let low = ConfigResolver(session: AgentConfigLayer().applying(.rounds(0)))
        XCTAssertEqual(low.resolve(mode: .read).maxRounds, 1)
        let high = ConfigResolver(session: AgentConfigLayer().applying(.rounds(999)))
        XCTAssertEqual(high.resolve(mode: .read).maxRounds, 200)
        let admin = ConfigResolver(session: AgentConfigLayer().applying(.rounds(150)), adminCeiling: 100)
        XCTAssertEqual(admin.resolve(mode: .read).maxRounds, 100)
        XCTAssertEqual(ConfigResolver(adminCeiling: 10).resolve(mode: .write).maxRounds, 10)
    }
    func testParseConfigJSON() throws {
        let json = #"{"agent":{"maxRounds":30,"maxRoundsWrite":90,"maxBudgetUsd":2.5,"timeoutSecondsRead":600}}"#
        let l = try AgentConfigLayer.fromConfigJSON(Data(json.utf8))
        XCTAssertEqual(l.maxRounds, 30)
        XCTAssertEqual(l.maxRoundsWrite, 90)
        XCTAssertEqual(l.maxBudget?.micros, 2_500_000)
        XCTAssertEqual(l.timeoutSecondsRead, 600)
    }
}
