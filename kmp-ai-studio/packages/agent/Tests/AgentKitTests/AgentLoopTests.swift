import XCTest
@testable import AgentKit

/// Scripted provider: `script(callIndex, request)` decides the response.
final class FakeProvider: ModelProvider, @unchecked Sendable {
    private let lock = NSLock()
    private var _calls: [ModelRequest] = []
    let script: @Sendable (Int, ModelRequest) async throws -> ModelResponse
    init(script: @escaping @Sendable (Int, ModelRequest) async throws -> ModelResponse) { self.script = script }
    var calls: [ModelRequest] { lock.lock(); defer { lock.unlock() }; return _calls }
    func complete(_ request: ModelRequest) async throws -> ModelResponse {
        lock.lock(); _calls.append(request); let n = _calls.count; lock.unlock()
        return try await script(n, request)
    }
}

final class FakeTools: ToolExecutor, @unchecked Sendable {
    private let lock = NSLock()
    private var _executed: [String] = []
    var needsApproval = false
    var executed: [String] { lock.lock(); defer { lock.unlock() }; return _executed }
    func execute(_ call: ToolCall) async throws -> ToolResult {
        lock.lock(); _executed.append(call.id); lock.unlock()
        return ToolResult(callId: call.id, output: "ok")
    }
    func approvalRequest(for call: ToolCall) -> ApprovalRequest? {
        needsApproval ? ApprovalRequest(id: "a-\(call.id)", toolName: call.name, summary: "run") : nil
    }
}

final class EventSink: @unchecked Sendable {
    private let lock = NSLock()
    private var _events: [AgentEvent] = []
    func add(_ e: AgentEvent) { lock.lock(); _events.append(e); lock.unlock() }
    var events: [AgentEvent] { lock.lock(); defer { lock.unlock() }; return _events }
}

final class AgentLoopTests: XCTestCase {
    func makeLoop(_ p: FakeProvider, _ tools: FakeTools = FakeTools(), limits: AgentLoop.Limits,
                  approval: (@Sendable (ApprovalRequest) async -> ApprovalDecision)? = nil) throws -> AgentLoop {
        AgentLoop(provider: p, tools: tools, priceTable: try PriceTable.bundled(), limits: limits, approvalHandler: approval)
    }
    let toolReply = ModelResponse(text: "working", toolCalls: [ToolCall(id: "c", name: "shell")], usage: TokenUsage(uncachedInput: 1000, output: 100))

    func testCompletesAfterTwoRounds() async throws {
        let p = FakeProvider { n, _ in
            n == 1 ? ModelResponse(text: "calling", toolCalls: [ToolCall(id: "c1", name: "shell")], usage: TokenUsage(uncachedInput: 1000, output: 100))
                   : ModelResponse(text: "done", usage: TokenUsage(uncachedInput: 1200, output: 50))
        }
        let sink = EventSink()
        let tools = FakeTools()
        let loop = try makeLoop(p, tools, limits: .init())
        let r = await loop.run(threadId: "t", turnId: "r", prompt: "hi", model: "sonnet-5.5", onEvent: { sink.add($0) })
        XCTAssertEqual(r.stopReason, .completed)
        XCTAssertEqual(r.roundsUsed, 2)
        XCTAssertEqual(r.finalText, "done")
        XCTAssertEqual(tools.executed, ["c1"])
        XCTAssertEqual(r.usageEvents.count, 2)
        XCTAssertEqual(r.usageEvents[0].priceTableVersion, "2026-12-02")
        let methods = sink.events.map { $0.method }
        XCTAssertEqual(methods.first, "thread/started")
        XCTAssertEqual(methods[1], "turn/started")
        XCTAssertEqual(methods.last, "turn/completed")
        XCTAssertTrue(methods.contains("item/started") && methods.contains("item/delta") && methods.contains("item/completed"))
    }

    func testStopsAtMaxRoundsThenWrapsUp() async throws {
        let reply = toolReply
        let p = FakeProvider { _, req in
            req.toolsEnabled ? reply : ModelResponse(text: "summary", usage: TokenUsage(output: 10))
        }
        let tools = FakeTools()
        let loop = try makeLoop(p, tools, limits: .init(policy: RoundPolicy(maxRounds: 3)))
        let r = await loop.run(threadId: "t", turnId: "r", prompt: "go", model: "sonnet-5.5")
        XCTAssertEqual(r.stopReason, .maxRounds)
        XCTAssertEqual(r.roundsUsed, 3)
        XCTAssertEqual(r.wrapUpRoundsUsed, 1)
        XCTAssertEqual(r.finalText, "summary")
        XCTAssertEqual(tools.executed.count, 3)
        let calls = p.calls
        XCTAssertEqual(calls.count, 4)
        XCTAssertEqual(calls.filter { !$0.toolsEnabled }.count, 1)
        XCTAssertEqual(r.usageEvents.last?.usageKind, .wrapUp)
    }

    func testWrapUpIsCappedAtThreeRoundsAndIgnoresTools() async throws {
        let reply = toolReply
        let p = FakeProvider { _, _ in reply } // misbehaving: keeps asking for tools even when disabled
        let tools = FakeTools()
        let loop = try makeLoop(p, tools, limits: .init(policy: RoundPolicy(maxRounds: 2)))
        let r = await loop.run(threadId: "t", turnId: "r", prompt: "go", model: "sonnet-5.5")
        XCTAssertEqual(r.stopReason, .maxRounds)
        XCTAssertEqual(r.roundsUsed, 2)
        XCTAssertEqual(r.wrapUpRoundsUsed, 3)
        XCTAssertEqual(tools.executed.count, 2) // wrap-up tool calls never executed
        XCTAssertEqual(p.calls.count, 5)
    }

    func testUserCancel() async throws {
        let reply = toolReply
        let p = FakeProvider { n, _ in
            if n == 1 { return reply }
            try await Task.sleep(nanoseconds: 30_000_000_000) // throws CancellationError when cancelled
            return reply
        }
        let loop = try makeLoop(p, limits: .init())
        let task = Task { await loop.run(threadId: "t", turnId: "r", prompt: "go", model: "sonnet-5.5") }
        for _ in 0..<500 where p.calls.count < 2 { try await Task.sleep(nanoseconds: 10_000_000) }
        XCTAssertGreaterThanOrEqual(p.calls.count, 2)
        task.cancel()
        let r = await task.value
        XCTAssertEqual(r.stopReason, .userCancel)
        XCTAssertEqual(r.roundsUsed, 1)
    }

    func testBudgetStop() async throws {
        // Sonnet 5.5: 100k uncached input = $0.20 per call, budget $0.50 -> stops after the 3rd call.
        let big = ModelResponse(text: "x", toolCalls: [ToolCall(id: "c", name: "shell")], usage: TokenUsage(uncachedInput: 100_000))
        let p = FakeProvider { _, _ in big }
        let budget = MicroUSD(usd: "0.50")
        let loop = try makeLoop(p, limits: .init(policy: RoundPolicy(maxRounds: 50), maxBudget: budget))
        let r = await loop.run(threadId: "t", turnId: "r", prompt: "go", model: "sonnet-5.5")
        XCTAssertEqual(r.stopReason, .maxBudget)
        XCTAssertEqual(r.roundsUsed, 3)
        XCTAssertEqual(r.cost.micros, 600_000)
        XCTAssertEqual(r.wrapUpRoundsUsed, 0)
    }

    func testTimeoutStop() async throws {
        let reply = toolReply
        let p = FakeProvider { _, _ in reply }
        // Clock jumps 100 s per read: the second hard-stop check sees elapsed >= 60 s.
        let clock = Clock100()
        let loop = AgentLoop(provider: p, tools: FakeTools(), priceTable: try PriceTable.bundled(),
                             limits: .init(timeoutSeconds: 60), now: { clock.next() })
        let r = await loop.run(threadId: "t", turnId: "r", prompt: "go", model: "sonnet-5.5")
        XCTAssertEqual(r.stopReason, .timeout)
    }

    func testProviderErrorStopsWithError() async throws {
        struct Boom: Error {}
        let p = FakeProvider { _, _ in throw Boom() }
        let loop = try makeLoop(p, limits: .init())
        let r = await loop.run(threadId: "t", turnId: "r", prompt: "go", model: "sonnet-5.5")
        XCTAssertEqual(r.stopReason, .error)
    }

    func testApprovalDeniedOnTimeoutFailsClosed() async throws {
        var calls = 0
        let reply = toolReply
        _ = calls; calls += 1
        let p = FakeProvider { n, _ in n == 1 ? reply : ModelResponse(text: "done") }
        let tools = FakeTools(); tools.needsApproval = true
        let sink = EventSink()
        let loop = try makeLoop(p, tools, limits: .init(approvalTimeoutSeconds: 0.05),
                                approval: { _ in try? await Task.sleep(nanoseconds: 10_000_000_000); return .allow })
        let r = await loop.run(threadId: "t", turnId: "r", prompt: "go", model: "sonnet-5.5", onEvent: { sink.add($0) })
        XCTAssertEqual(r.stopReason, .completed)
        XCTAssertTrue(tools.executed.isEmpty)
        XCTAssertTrue(sink.events.contains { $0.method == "approval/requested" })
    }

    func testApprovalAllowedRunsTool() async throws {
        let reply = toolReply
        let p = FakeProvider { n, _ in n == 1 ? reply : ModelResponse(text: "done") }
        let tools = FakeTools(); tools.needsApproval = true
        let loop = try makeLoop(p, tools, limits: .init(), approval: { _ in .allow })
        _ = await loop.run(threadId: "t", turnId: "r", prompt: "go", model: "sonnet-5.5")
        XCTAssertEqual(tools.executed, ["c"])
    }
}

final class Clock100: @unchecked Sendable {
    private let lock = NSLock()
    private var t = 0.0
    func next() -> Date { lock.lock(); defer { lock.unlock() }; t += 100; return Date(timeIntervalSince1970: t) }
}
