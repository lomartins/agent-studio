import Foundation

/// Constants for the MCP Apps `ui://` escape hatch (ADR 0004). Values copied from OpenBot
/// packages/contracts/src/chat-preview.ts:16 and ChatVisual.tsx; not Foundation-dependent, so tested on Linux.
public enum SandboxPolicy {
    public static let htmlCharLimit = 512_000
    public static let minHeight = 80
    public static let maxHeight = 2000
    /// Injected as <meta http-equiv="Content-Security-Policy"> at the top of <head>.
    public static let csp = "default-src 'none'; style-src 'unsafe-inline'; img-src data:; font-src data:; media-src data:; form-action 'none'; base-uri 'none'"
    public static let messageHandlerName = "genui"

    /// Returns nil when the document is over the cap. Prepends the CSP meta (so it is parsed first).
    public static func prepare(html: String) -> String? {
        guard html.count <= htmlCharLimit else { return nil }
        let meta = "<meta http-equiv=\"Content-Security-Policy\" content=\"\(csp)\">"
        return "<!doctype html><html><head>\(meta)</head><body>" + html + "</body></html>"
    }
}

#if canImport(WebKit)
import WebKit

public enum WebViewFactory {
    /// Non-persistent data store, JS on, one script message handler, no navigation (decide in WKNavigationDelegate:
    /// allow only the initial about:blank load, cancel everything else).
    @MainActor
    public static func makeConfiguration(handler: WKScriptMessageHandler) -> WKWebViewConfiguration {
        let c = WKWebViewConfiguration()
        c.websiteDataStore = .nonPersistent()
        c.defaultWebpagePreferences.allowsContentJavaScript = true
        c.userContentController.add(handler, name: SandboxPolicy.messageHandlerName)
        return c
    }
}
#endif
