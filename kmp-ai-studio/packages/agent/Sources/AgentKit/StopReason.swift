import Foundation

/// Why a turn ended. Raw values are the wire/UI strings (ADR 0003).
public enum StopReason: String, Codable, Sendable, CaseIterable {
    case completed
    case maxRounds = "max_rounds"
    case maxBudget = "max_budget"
    case timeout
    case userCancel = "user_cancel"
    case error
}
