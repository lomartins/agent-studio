import XCTest
@testable import AgentKit

final class RoundPolicyTests: XCTestCase {
    func testDefaultMaxRoundsIs25() {
        XCTAssertEqual(RoundPolicy.defaultMaxRounds, 25)
        XCTAssertEqual(RoundPolicy().maxRounds, 25)
    }
    func testConstants() {
        XCTAssertEqual(RoundPolicy.defaultMaxRoundsWrite, 80)
        XCTAssertEqual(RoundPolicy.hardCap, 200)
        XCTAssertEqual(RoundPolicy.wrapUpRounds, 3)
        XCTAssertEqual(RoundPolicy.continueMultiplier, 1.5)
    }
    func testClamp() {
        XCTAssertEqual(RoundPolicy.clamp(0), 1)
        XCTAssertEqual(RoundPolicy.clamp(-7), 1)
        XCTAssertEqual(RoundPolicy.clamp(500), 200)
        XCTAssertEqual(RoundPolicy.clamp(500, adminCeiling: 60), 60)
        XCTAssertEqual(RoundPolicy.clamp(50, adminCeiling: 60), 50)
    }
    func testContinuedMultipliesBy1_5AndCaps() {
        XCTAssertEqual(RoundPolicy(maxRounds: 25).continued().maxRounds, 38) // ceil(37.5)
        XCTAssertEqual(RoundPolicy(maxRounds: 3).continued().maxRounds, 5)   // mockup: 3 -> 5
        XCTAssertEqual(RoundPolicy(maxRounds: 150).continued().maxRounds, 200)
        XCTAssertEqual(RoundPolicy(maxRounds: 1).continued().maxRounds, 2)
        let capped = RoundPolicy(maxRounds: 50, adminCeiling: 60).continued()
        XCTAssertEqual(capped.maxRounds, 60)
        XCTAssertFalse(capped.canContinue)
    }
    func testCounter() {
        var c = RoundCounter(policy: RoundPolicy(maxRounds: 2))
        XCTAssertFalse(c.isExhausted)
        c.increment(); c.increment()
        XCTAssertTrue(c.isExhausted)
        XCTAssertEqual(c.fraction, 1.0)
    }
    func testStopReasonRawValues() {
        XCTAssertEqual(StopReason.allCases.map { $0.rawValue }, ["completed", "max_rounds", "max_budget", "timeout", "user_cancel", "error"])
    }
}
