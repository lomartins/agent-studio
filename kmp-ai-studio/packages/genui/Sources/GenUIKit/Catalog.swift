import Foundation

public enum URLPolicy: Sendable, Equatable {
    /// open-link / reportUrl: https only.
    case httpsLink
    /// Device deep link (myapp://route): any scheme except javascript, data, file, vbscript, blob, about.
    case deepLink
}

public indirect enum PropType: Sendable {
    case string(max: Int)
    case enumeration([String])
    case integer(Int, Int)
    case number(Double, Double)
    case boolean
    case scalar                       // string (<=500) | number | bool
    case url(URLPolicy)
    case array(PropType, max: Int)
    case object([String: PropField])
}

public struct PropField: Sendable {
    public let type: PropType
    public let required: Bool
    public init(_ type: PropType, required: Bool) { self.type = type; self.required = required }
}

public struct ComponentSpec: Sendable {
    public let name: String
    public let summary: String
    public let props: [String: PropField]
}

/// MVP catalog (11 components). Mirrors schema/components/*.schema.json (generated from the same table).
public struct Catalog: Sendable {
    public let components: [String: ComponentSpec]
    public init(components: [String: ComponentSpec]) { self.components = components }
    public subscript(name: String) -> ComponentSpec? { components[name] }
    public var names: [String] { components.keys.sorted() }

    public static let mvp = Catalog(components: [
        "confirm": ComponentSpec(name: "confirm", summary: "Yes/no confirmation card.", props: ["title": PropField(.string(max: 120), required: true), "body": PropField(.string(max: 1000), required: false), "confirmLabel": PropField(.string(max: 40), required: false), "cancelLabel": PropField(.string(max: 40), required: false), "destructive": PropField(.boolean, required: false)]),
        "quick_replies": ComponentSpec(name: "quick_replies", summary: "Up to 6 one-tap reply chips.", props: ["options": PropField(.array(.object(["id": PropField(.string(max: 40), required: true), "label": PropField(.string(max: 60), required: true)]), max: 6), required: true)]),
        "choice": ComponentSpec(name: "choice", summary: "Single choice from a list.", props: ["label": PropField(.string(max: 200), required: true), "options": PropField(.array(.object(["value": PropField(.string(max: 100), required: true), "label": PropField(.string(max: 100), required: true)]), max: 12), required: true), "selected": PropField(.string(max: 100), required: false)]),
        "form": ComponentSpec(name: "form", summary: "Small form (<=12 fields).", props: ["title": PropField(.string(max: 120), required: false), "submitLabel": PropField(.string(max: 40), required: false), "fields": PropField(.array(.object(["name": PropField(.string(max: 40), required: true), "label": PropField(.string(max: 100), required: true), "kind": PropField(.enumeration(["text", "textarea", "select", "segmented", "date", "number", "switch"]), required: true), "options": PropField(.array(.object(["value": PropField(.string(max: 100), required: true), "label": PropField(.string(max: 100), required: true)]), max: 12), required: false), "value": PropField(.scalar, required: false), "min": PropField(.number(-1000000000.0, 1000000000.0), required: false), "max": PropField(.number(-1000000000.0, 1000000000.0), required: false), "secret": PropField(.boolean, required: false), "required": PropField(.boolean, required: false)]), max: 12), required: true)]),
        "metric_row": ComponentSpec(name: "metric_row", summary: "Row of up to 6 metrics.", props: ["metrics": PropField(.array(.object(["label": PropField(.string(max: 60), required: true), "value": PropField(.string(max: 60), required: true), "delta": PropField(.string(max: 30), required: false), "tone": PropField(.enumeration(["good", "bad", "neutral"]), required: false)]), max: 6), required: true)]),
        "table": ComponentSpec(name: "table", summary: "Static table, plain-text cells.", props: ["columns": PropField(.array(.string(max: 80), max: 12), required: true), "rows": PropField(.array(.array(.string(max: 200), max: 12), max: 200), required: true)]),
        "progress": ComponentSpec(name: "progress", summary: "Progress bar 0..100.", props: ["label": PropField(.string(max: 120), required: false), "value": PropField(.number(0.0, 100.0), required: true)]),
        "build_result": ComponentSpec(name: "build_result", summary: "Gradle/Xcode build outcome.", props: ["target": PropField(.string(max: 100), required: true), "variant": PropField(.enumeration(["debug", "release"]), required: false), "status": PropField(.enumeration(["running", "success", "failed"]), required: true), "durationMs": PropField(.integer(0, 86400000), required: false), "warningCount": PropField(.integer(0, 100000), required: false), "errors": PropField(.array(.object(["file": PropField(.string(max: 300), required: false), "line": PropField(.integer(1, 10000000), required: false), "message": PropField(.string(max: 500), required: true)]), max: 20), required: false), "reportUrl": PropField(.url(.httpsLink), required: false)]),
        "device_action": ComponentSpec(name: "device_action", summary: "Button that asks the host to run a device action.", props: ["platform": PropField(.enumeration(["android", "ios"]), required: true), "deviceId": PropField(.string(max: 100), required: true), "action": PropField(.enumeration(["boot", "shutdown", "install", "launch", "open_url", "screenshot"]), required: true), "label": PropField(.string(max: 100), required: true), "url": PropField(.url(.deepLink), required: false), "bundleOrPackage": PropField(.string(max: 200), required: false)]),
        "logs_excerpt": ComponentSpec(name: "logs_excerpt", summary: "Up to 200 log lines, rendered as plain text.", props: ["source": PropField(.enumeration(["logcat", "simctl-log", "gradle", "app"]), required: true), "lines": PropField(.array(.object(["level": PropField(.enumeration(["V", "D", "I", "W", "E"]), required: false), "text": PropField(.string(max: 2000), required: true), "ts": PropField(.string(max: 40), required: false)]), max: 200), required: true), "truncated": PropField(.boolean, required: false)]),
        "diff_summary": ComponentSpec(name: "diff_summary", summary: "File-level diff stats (no hunks).", props: ["files": PropField(.array(.object(["path": PropField(.string(max: 300), required: true), "status": PropField(.enumeration(["added", "modified", "deleted", "renamed"]), required: false), "added": PropField(.integer(0, 1000000), required: false), "deleted": PropField(.integer(0, 1000000), required: false)]), max: 100), required: true), "totalAdded": PropField(.integer(0, 10000000), required: false), "totalDeleted": PropField(.integer(0, 10000000), required: false)])
    ])
}
