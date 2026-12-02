import Foundation

/// Context delivered to every GenUI surface (native or MCP Apps iframe). Shape follows track-design REPORT section 8
/// and the MCP Apps host context names seen in VS Code mcpToolCallUI.ts:313-345. Values are ours.
public struct HostContext: Codable, Equatable, Sendable {
    public enum Theme: String, Codable, Sendable { case light, dark }
    public enum DisplayMode: String, Codable, Sendable { case inline, fullscreen, pip }
    public struct Styles: Codable, Equatable, Sendable { public var variables: [String: String]; public init(variables: [String: String]) { self.variables = variables } }

    public var theme: Theme
    public var locale: String
    public var displayMode: DisplayMode
    public var platform: String
    public var styles: Styles
    public var tokens: [String: String]

    public init(theme: Theme, locale: String, displayMode: DisplayMode = .inline, platform: String = "desktop", tokens: [String: String]) {
        self.theme = theme; self.locale = locale; self.displayMode = displayMode; self.platform = platform; self.tokens = tokens
        func t(_ k: String) -> String { tokens[k] ?? "" }
        // Alias map [INFERENCE]: our --c-* tokens -> MCP Apps --color-* names (same mapping as mockup app.js buildHost).
        self.styles = Styles(variables: [
            "--color-background-primary": t("surface"), "--color-background-secondary": t("bg"),
            "--color-background-tertiary": t("surface-2"), "--color-background-inverse": t("text"),
            "--color-background-ghost": "transparent", "--color-background-info": t("info"),
            "--color-background-danger": t("error"), "--color-background-success": t("success"),
            "--color-background-warning": t("warning"), "--color-text-primary": t("text"),
            "--color-text-secondary": t("text-muted"),
        ])
    }
}
