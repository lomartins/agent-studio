import XCTest
@testable import AgentKit

final class CostTests: XCTestCase {
    func table() throws -> PriceTable { try PriceTable.bundled() }

    func testBundledTableVersionAndRows() throws {
        let t = try table()
        XCTAssertEqual(t.version, "2026-12-02")
        XCTAssertEqual(t.row(for: "sonnet-5.5")?.cacheReadPermille, 50)
        XCTAssertEqual(t.row(for: "opus-5.5")?.cacheReadPermille, 50)
        XCTAssertEqual(t.row(for: "fable-5.2")?.cacheReadPermille, 25)
        XCTAssertEqual(t.row(for: "haiku-5.5")?.cacheReadPermille, 100)
        XCTAssertNil(t.row(for: "haiku-5.5")?.apiModelId) // [UNVERIFIED] id string
    }

    /// 0.6M cache-write at 1.25x + 1.4M cache read at 0.05x + 0.4M output on Sonnet 5.5 = $5.64.
    func testSonnet55Example() throws {
        let u = TokenUsage(uncachedInput: 0, cachedInput: 1_400_000, cacheCreation: 600_000, output: 400_000)
        let c = try XCTUnwrap(table().cost(model: "sonnet-5.5", usage: u))
        XCTAssertEqual(c.micros, 5_640_000)
        XCTAssertEqual(c.usdString, "5.64")
    }

    func testOneHourWriteIsDouble() throws {
        let u = TokenUsage(cacheCreation: 1_000_000)
        XCTAssertEqual(try table().cost(model: "sonnet-5.5", usage: u, cacheTTL: .fiveMinutes)?.micros, 2_500_000)
        XCTAssertEqual(try table().cost(model: "sonnet-5.5", usage: u, cacheTTL: .oneHour)?.micros, 4_000_000)
    }

    func testUnknownModelIsNil() throws {
        XCTAssertNil(try table().cost(model: "nope", usage: TokenUsage(output: 5)))
    }

    func testMoney() {
        XCTAssertNil(MicroUSD(micros: -1))
        XCTAssertEqual(MicroUSD(usd: "0.0016")?.micros, 1600)
        XCTAssertEqual(MicroUSD(micros: 1600)?.usdString, "0.0016")
        XCTAssertEqual(MicroUSD(micros: 5_000_000)?.usdString, "5.00")
        XCTAssertNil(MicroUSD(usd: "abc"))
        XCTAssertThrowsError(try JSONDecoder().decode(MicroUSD.self, from: Data("-5".utf8)))
    }

    func testEstimator() throws {
        let est = CostEstimator(table: try table())
        // code, 10_000 input tokens cold 5m on Sonnet: write 10k*2*1.25=0.025 + out 20k*10 = 0.2 -> $0.225
        XCTAssertEqual(est.estimate(model: "sonnet-5.5", inputTokens: 10_000, kind: .code)?.micros, 225_000)
        // chat expects half the prompt as output: 10k*10/1M*0.5... = 5000 out -> 0.05 + 0.025
        XCTAssertEqual(est.estimate(model: "sonnet-5.5", inputTokens: 10_000, kind: .chat)?.micros, 75_000)
        XCTAssertEqual(est.estimateRun(model: "sonnet-5.5", rounds: 25, avgInputTokens: 10_000, avgOutputTokens: 1_000)?.micros, 25 * 30_000)
    }

    func testReportedCostTrustRule() {
        let d = MicroUSD(clamping: 100), r = MicroUSD(clamping: 999)
        XCTAssertEqual(UsageEvent.resolveCost(reported: r, basis: .known, derived: d), r)
        XCTAssertEqual(UsageEvent.resolveCost(reported: r, basis: .managed, derived: d), d)
        XCTAssertEqual(UsageEvent.resolveCost(reported: r, basis: .unknown, derived: d), d)
    }

    func testUsageEventJSONKeys() throws {
        let e = UsageEvent(id: "u1", threadId: "t", turnId: "r", model: "sonnet-5.5", usage: .zero, costMicro: .zero,
                           priceTableVersion: "2026-12-02", usageKind: .fastResponse, fallback: true)
        let s = String(data: try JSONEncoder().encode(e), encoding: .utf8)!
        XCTAssertTrue(s.contains("\"price_table_version\":\"2026-12-02\""))
        XCTAssertTrue(s.contains("\"usage_kind\":\"fast_response\""))
        XCTAssertTrue(s.contains("\"fallback\":true"))
    }

    func testEventCodableRoundTrip() throws {
        let ev = AgentEvent.turnCompleted(turnId: "r", stopReason: .maxRounds, usage: TokenUsage(output: 3), rounds: 25)
        let data = try JSONEncoder().encode(ev)
        XCTAssertEqual(try JSONDecoder().decode(AgentEvent.self, from: data), ev)
        XCTAssertEqual(ev.method, "turn/completed")
    }
}
