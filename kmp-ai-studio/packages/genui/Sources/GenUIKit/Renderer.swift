import Foundation

#if canImport(SwiftUI)
import SwiftUI

/// Native catalog renderer (stub). One SwiftUI view per catalog component; all text goes through `Text`
/// (no HTML, no Markdown links). M6 step 7 fills in each case.
@available(macOS 14.0, *)
public struct GenUIView: View {
    public let message: GenUIMessage
    public let context: HostContext
    public let onEvent: (BridgeEvent) -> Void
    public init(message: GenUIMessage, context: HostContext, onEvent: @escaping (BridgeEvent) -> Void) {
        self.message = message; self.context = context; self.onEvent = onEvent
    }
    public var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text(message.component).font(.caption).foregroundStyle(.secondary)
            // TODO(M6): switch message.component { case "confirm": ConfirmView(...) ... }
        }
        .accessibilityLabel(message.a11yLabel)
    }
}
#endif
