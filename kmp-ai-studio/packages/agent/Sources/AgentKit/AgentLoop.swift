import Foundation

public struct ChatMessage: Equatable, Sendable {
    public var role: String   // "user" | "assistant" | "tool"
    public var content: String
    public init(role: String, content: String) { self.role = role; self.content = content }
}
public struct ToolCall: Equatable, Sendable {
    public var id: String, name: String, argumentsJSON: String
    public init(id: String, name: String, argumentsJSON: String = "{}") { self.id = id; self.name = name; self.argumentsJSON = argumentsJSON }
}
public struct ToolResult: Equatable, Sendable {
    public var callId: String, output: String, isError: Bool
    public init(callId: String, output: String, isError: Bool = false) { self.callId = callId; self.output = output; self.isError = isError }
}
public struct ModelRequest: Sendable {
    public var model: String
    public var messages: [ChatMessage]
    /// false during wrap-up: the provider must not offer tools.
    public var toolsEnabled: Bool
}
public struct ModelResponse: Sendable {
    public var text: String
    public var toolCalls: [ToolCall]
    public var usage: TokenUsage
    public var reportedCost: MicroUSD?
    public var costBasis: CostBasis
    public init(text: String, toolCalls: [ToolCall] = [], usage: TokenUsage = .zero, reportedCost: MicroUSD? = nil, costBasis: CostBasis = .unknown) {
        self.text = text; self.toolCalls = toolCalls; self.usage = usage; self.reportedCost = reportedCost; self.costBasis = costBasis
    }
}

/// Provider adapters (Anthropic Messages, OpenAI Responses, `claude -p` stream-json, Codex app-server) implement this.
public protocol ModelProvider: Sendable {
    func complete(_ request: ModelRequest) async throws -> ModelResponse
}
public protocol ToolExecutor: Sendable {
    func execute(_ call: ToolCall) async throws -> ToolResult
    /// Non-nil means the call needs user approval before running.
    func approvalRequest(for call: ToolCall) -> ApprovalRequest?
}
public extension ToolExecutor {
    func approvalRequest(for call: ToolCall) -> ApprovalRequest? { nil }
}

public struct TurnResult: Sendable {
    public var stopReason: StopReason
    public var roundsUsed: Int
    public var wrapUpRoundsUsed: Int
    public var usage: TokenUsage
    public var cost: MicroUSD
    public var finalText: String
    public var usageEvents: [UsageEvent]
}

/// Provider-agnostic agent loop. The ONLY round counter (provider `--max-turns` is a second guard).
public actor AgentLoop {
    public struct Limits: Sendable {
        public var policy: RoundPolicy
        public var maxBudget: MicroUSD?
        public var timeoutSeconds: TimeInterval?
        public var approvalTimeoutSeconds: TimeInterval
        public init(policy: RoundPolicy = RoundPolicy(), maxBudget: MicroUSD? = nil, timeoutSeconds: TimeInterval? = nil, approvalTimeoutSeconds: TimeInterval = 115) {
            self.policy = policy; self.maxBudget = maxBudget; self.timeoutSeconds = timeoutSeconds; self.approvalTimeoutSeconds = approvalTimeoutSeconds
        }
    }

    public static let wrapUpPrompt = "Round limit reached. Do not call tools. Summarize what was done, what is left, and the next step."

    private let provider: ModelProvider
    private let tools: ToolExecutor
    private let priceTable: PriceTable
    private let limits: Limits
    private let approvalHandler: (@Sendable (ApprovalRequest) async -> ApprovalDecision)?
    private let now: @Sendable () -> Date

    public init(provider: ModelProvider, tools: ToolExecutor, priceTable: PriceTable, limits: Limits,
                approvalHandler: (@Sendable (ApprovalRequest) async -> ApprovalDecision)? = nil,
                now: @escaping @Sendable () -> Date = { Date() }) {
        self.provider = provider; self.tools = tools; self.priceTable = priceTable; self.limits = limits
        self.approvalHandler = approvalHandler; self.now = now
    }

    /// Cancel by cancelling the Task that awaits `run` -> stopReason `user_cancel`.
    public func run(threadId: String, turnId: String, prompt: String, model: String, newThread: Bool = true,
                    onEvent: @escaping @Sendable (AgentEvent) -> Void = { _ in }) async -> TurnResult {
        var messages = [ChatMessage(role: "user", content: prompt)]
        var rounds = 0, wrap = 0, seq = 0
        var total = TokenUsage.zero
        var cost = MicroUSD.zero
        var ledger: [UsageEvent] = []
        var finalText = ""
        let start = now()

        func finish(_ reason: StopReason) -> TurnResult {
            onEvent(.turnCompleted(turnId: turnId, stopReason: reason, usage: total, rounds: rounds))
            return TurnResult(stopReason: reason, roundsUsed: rounds, wrapUpRoundsUsed: wrap, usage: total, cost: cost, finalText: finalText, usageEvents: ledger)
        }
        func account(_ resp: ModelResponse, kind: UsageKind) {
            let derived = priceTable.cost(model: model, usage: resp.usage)
            let c = UsageEvent.resolveCost(reported: resp.reportedCost, basis: resp.costBasis, derived: derived ?? .zero)
            total = total + resp.usage
            cost = cost + c
            seq += 1
            ledger.append(UsageEvent(id: "\(turnId)-u\(seq)", threadId: threadId, turnId: turnId, model: model, usage: resp.usage,
                                     costMicro: c, priceTableVersion: priceTable.version, usageKind: kind,
                                     priceKnown: derived != nil, occurredAtMs: Int64(now().timeIntervalSince1970 * 1000)))
        }
        func hardStop() -> StopReason? {
            if Task.isCancelled { return .userCancel }
            if let t = limits.timeoutSeconds, now().timeIntervalSince(start) >= t { return .timeout }
            if let b = limits.maxBudget, cost >= b { return .maxBudget }
            return nil
        }

        if newThread { onEvent(.threadStarted(threadId: threadId)) }
        onEvent(.turnStarted(threadId: threadId, turnId: turnId))

        // Normal rounds: counter incremented after the model call AND its tool calls.
        while true {
            if let r = hardStop() { return finish(r) }
            if rounds >= limits.policy.maxRounds { break }
            let resp: ModelResponse
            do {
                resp = try await provider.complete(ModelRequest(model: model, messages: messages, toolsEnabled: true))
            } catch {
                return finish(Task.isCancelled || error is CancellationError ? .userCancel : .error)
            }
            account(resp, kind: .main)
            messages.append(ChatMessage(role: "assistant", content: resp.text))
            if !resp.text.isEmpty {
                let item = ItemSummary(id: "\(turnId)-m\(rounds + 1)", kind: "agent_message", text: resp.text)
                onEvent(.itemStarted(turnId: turnId, item: ItemSummary(id: item.id, kind: item.kind)))
                onEvent(.itemDelta(turnId: turnId, itemId: item.id, text: resp.text))
                onEvent(.itemCompleted(turnId: turnId, item: item))
            }
            if resp.toolCalls.isEmpty {
                rounds += 1
                finalText = resp.text
                return finish(.completed)
            }
            for call in resp.toolCalls {
                if Task.isCancelled { return finish(.userCancel) }
                onEvent(.itemStarted(turnId: turnId, item: ItemSummary(id: call.id, kind: "tool_call", name: call.name)))
                var result: ToolResult
                if let req = tools.approvalRequest(for: call), await decide(req, turnId: turnId, onEvent: onEvent) == .deny {
                    result = ToolResult(callId: call.id, output: "Denied (user or approval timeout). Tell the user and continue without this action.", isError: true)
                } else {
                    do { result = try await tools.execute(call) }
                    catch {
                        if Task.isCancelled || error is CancellationError { return finish(.userCancel) }
                        result = ToolResult(callId: call.id, output: "tool error: \(error)", isError: true)
                    }
                }
                messages.append(ChatMessage(role: "tool", content: result.output))
                onEvent(.itemCompleted(turnId: turnId, item: ItemSummary(id: call.id, kind: "tool_result", name: call.name, text: result.output)))
            }
            rounds += 1
        }

        // Wrap-up: up to wrapUpRounds model calls with tools disabled; any tool call they return is ignored.
        messages.append(ChatMessage(role: "user", content: AgentLoop.wrapUpPrompt))
        while wrap < RoundPolicy.wrapUpRounds {
            if let r = hardStop() { return finish(r) }
            let resp: ModelResponse
            do {
                resp = try await provider.complete(ModelRequest(model: model, messages: messages, toolsEnabled: false))
            } catch {
                return finish(Task.isCancelled || error is CancellationError ? .userCancel : .error)
            }
            wrap += 1
            account(resp, kind: .wrapUp)
            if resp.toolCalls.isEmpty && !resp.text.isEmpty {
                finalText = resp.text
                let item = ItemSummary(id: "\(turnId)-wrap\(wrap)", kind: "agent_message", text: resp.text)
                onEvent(.itemStarted(turnId: turnId, item: ItemSummary(id: item.id, kind: item.kind)))
                onEvent(.itemDelta(turnId: turnId, itemId: item.id, text: resp.text))
                onEvent(.itemCompleted(turnId: turnId, item: item))
                break
            }
            messages.append(ChatMessage(role: "assistant", content: resp.text))
            messages.append(ChatMessage(role: "user", content: "No tools are available. Reply with plain text only."))
        }
        return finish(.maxRounds)
    }

    /// Fails closed: no handler or timeout -> deny (decisions.md B6; timeout default 115 s).
    private func decide(_ req: ApprovalRequest, turnId: String, onEvent: @Sendable (AgentEvent) -> Void) async -> ApprovalDecision {
        onEvent(.approvalRequested(turnId: turnId, request: req))
        guard let handler = approvalHandler else { return .deny }
        let timeout = limits.approvalTimeoutSeconds
        return await withTaskGroup(of: ApprovalDecision.self) { group in
            group.addTask { await handler(req) }
            group.addTask {
                try? await Task.sleep(nanoseconds: UInt64(timeout * 1_000_000_000))
                return .deny
            }
            let first = await group.next() ?? .deny
            group.cancelAll()
            return first
        }
    }
}
