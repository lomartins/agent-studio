import XCTest
@testable import GenUIKit

final class GenUIKitTests: XCTestCase {
    func fixture(_ name: String) throws -> Data {
        guard let url = Bundle.module.url(forResource: name, withExtension: "json", subdirectory: "Fixtures") else {
            throw NSError(domain: "fixture", code: 1, userInfo: [NSLocalizedDescriptionKey: "missing \(name)"])
        }
        return try Data(contentsOf: url)
    }
    let v = Validator()

    func testCatalogHasAtLeast8Components() { XCTAssertGreaterThanOrEqual(Catalog.mvp.names.count, 8); XCTAssertEqual(Catalog.mvp.names.count, 11) }

    func testValidFixturePerComponent() throws {
        for name in Catalog.mvp.names {
            let r = v.validate(data: try fixture("valid-\(name)"))
            if case .failure(let e) = r { XCTFail("\(name): \(e)") }
        }
    }

    func testUnknownComponentRejected() throws {
        XCTAssertEqual(v.validate(data: try fixture("invalid-unknown-component")), .failure(.unknownComponent("iframe_embed")))
    }

    func testOversizeRejectedBeforeParsing() {
        let big = Data(repeating: 0x20, count: 64 * 1024 + 1)
        XCTAssertEqual(v.validate(data: big), .failure(.payloadTooLarge(bytes: 64 * 1024 + 1, max: 64 * 1024)))
    }

    func testOverlongStringAndArrayRejected() {
        var m = GenUIMessage(id: "a", component: "confirm", props: ["title": .string(String(repeating: "x", count: 121))], state: .complete, a11yLabel: "c")
        XCTAssertEqual(v.validate(m), .tooLong(path: "props.title", max: 120))
        let opts: [JSONValue] = (0..<7).map { .object(["id": .string("i\($0)"), "label": .string("l")]) }
        m = GenUIMessage(id: "b", component: "quick_replies", props: ["options": .array(opts)], state: .complete, a11yLabel: "q")
        XCTAssertEqual(v.validate(m), .tooLong(path: "props.options", max: 6))
    }

    func testJavascriptURLRejected() throws {
        guard case .failure(.badURL(let p, _)) = v.validate(data: try fixture("invalid-javascript-url")) else { return XCTFail("expected badURL") }
        XCTAssertEqual(p, "props.url")
        XCTAssertNotNil(v.checkURL("JaVaScRiPt:alert(1)", policy: .deepLink, path: "u"))
        XCTAssertNotNil(v.checkURL("data:text/html,x", policy: .deepLink, path: "u"))
        XCTAssertNil(v.checkURL("myapp://route/home", policy: .deepLink, path: "u"))
    }

    func testHttpLinkRejectedHttpsAccepted() throws {
        guard case .failure(.badURL) = v.validate(data: try fixture("invalid-report-url-http")) else { return XCTFail("expected badURL") }
        XCTAssertNil(v.checkURL("https://example.com", policy: .httpsLink, path: "u"))
    }

    func testForbiddenKeyAndMissingRequired() throws {
        XCTAssertEqual(v.validate(data: try fixture("invalid-forbidden-key")), .failure(.forbiddenProp(path: "props.onClick")))
        XCTAssertEqual(v.validate(data: try fixture("invalid-missing-required")), .failure(.missingRequired(path: "props.title")))
    }

    func testRawHTMLRejected() {
        let m = GenUIMessage(id: "h", component: "confirm", props: ["title": .string("<script>alert(1)</script>")], state: .complete, a11yLabel: "c")
        XCTAssertEqual(v.validate(m), .rawHTML(path: "props.title"))
    }

    func testBadIds() {
        for bad in ["_x", "", "a b", String(repeating: "a", count: 65)] {
            let m = GenUIMessage(id: bad, component: "progress", props: ["value": .int(1)], state: .complete, a11yLabel: "p")
            XCTAssertEqual(v.validate(m), .badId(bad))
        }
    }

    func testDepthCap() {
        var tight = Validator.Limits(); tight.maxDepth = 1
        let m = GenUIMessage(id: "d", component: "table", props: ["columns": .array([.string("a")]), "rows": .array([.array([.string("x")])])], state: .complete, a11yLabel: "t")
        XCTAssertEqual(Validator(limits: tight).validate(m), .tooDeep(max: 1))
    }

    // MARK: bridge
    func bridge() -> EventBridge { EventBridge(expectedSource: "frame-1", knownMessageIds: ["m1"]) }

    func testWrongSourceRejected() {
        var b = bridge()
        let e = BridgeEvent(type: .action, messageId: "m1", payload: ["id": .string("yes")])
        XCTAssertEqual(b.accept(e, source: "frame-2", hasUserGesture: true), .failure(.wrongSource))
        XCTAssertEqual(b.accept(e, source: "frame-1", hasUserGesture: false), .success(.toolResult(messageId: "m1", json: "{\"id\":\"yes\"}")))
    }

    func testOpenLinkWithoutGestureRejected() {
        var b = bridge()
        let e = BridgeEvent(type: .openLink, messageId: "m1", payload: ["url": .string("https://example.com/a")])
        XCTAssertEqual(b.accept(e, source: "frame-1", hasUserGesture: false), .failure(.gestureRequired))
        XCTAssertEqual(b.accept(e, source: "frame-1", hasUserGesture: true), .success(.openLink(URL(string: "https://example.com/a")!)))
        let bad = BridgeEvent(type: .openLink, messageId: "m1", payload: ["url": .string("javascript:alert(1)")])
        XCTAssertEqual(b.accept(bad, source: "frame-1", hasUserGesture: true), .failure(.badURL("javascript:alert(1)")))
    }

    func testOpenFileGestureAndTraversal() {
        var b = bridge()
        let ok = BridgeEvent(type: .openFile, messageId: "m1", payload: ["path": .string("shared/App.kt")])
        XCTAssertEqual(b.accept(ok, source: "frame-1", hasUserGesture: false), .failure(.gestureRequired))
        XCTAssertEqual(b.accept(ok, source: "frame-1", hasUserGesture: true), .success(.openFile(path: "shared/App.kt")))
        let trav = BridgeEvent(type: .openFile, messageId: "m1", payload: ["path": .string("../etc/passwd")])
        XCTAssertEqual(b.accept(trav, source: "frame-1", hasUserGesture: true), .failure(.badEvent))
    }

    func testRateLimitAndUnknownMessageAndResize() {
        var b = bridge()
        b.maxEventsPerWindow = 3
        let t0 = Date(timeIntervalSince1970: 1000)
        let size = BridgeEvent(type: .sizeChanged, messageId: "m1", payload: ["height": .int(5000)])
        XCTAssertEqual(b.accept(size, source: "frame-1", hasUserGesture: false, now: t0), .success(.resize(height: 2000)))
        XCTAssertEqual(b.accept(BridgeEvent(type: .sizeChanged, messageId: "m1", payload: ["height": .int(1)]), source: "frame-1", hasUserGesture: false, now: t0), .success(.resize(height: 80)))
        _ = b.accept(size, source: "frame-1", hasUserGesture: false, now: t0)
        XCTAssertEqual(b.accept(size, source: "frame-1", hasUserGesture: false, now: t0), .failure(.rateLimited))
        XCTAssertEqual(b.accept(size, source: "frame-1", hasUserGesture: false, now: t0.addingTimeInterval(11)), .success(.resize(height: 2000)))
        XCTAssertEqual(b.accept(BridgeEvent(type: .action, messageId: "zzz"), source: "frame-1", hasUserGesture: true), .failure(.unknownMessage))
    }

    func testMessageEventBecomesUserTurn() {
        var b = bridge()
        let e = BridgeEvent(type: .message, messageId: "m1", payload: ["text": .string("run release build")])
        XCTAssertEqual(b.accept(e, source: "frame-1", hasUserGesture: false), .success(.newUserTurn(text: "run release build")))
    }

    // MARK: streaming
    func testStreamingPartialToComplete() throws {
        var a = StreamingAssembler()
        let dec = JSONDecoder()
        let p1 = try dec.decode(GenUIMessage.self, from: fixture("stream-1-partial"))
        let p2 = try dec.decode(GenUIMessage.self, from: fixture("stream-2-partial"))
        let c = try dec.decode(GenUIMessage.self, from: fixture("stream-3-complete"))
        guard case .success(let m1) = a.ingest(p1) else { return XCTFail() }
        XCTAssertEqual(m1.state, .partial)
        guard case .success(let m2) = a.ingest(p2) else { return XCTFail() }
        XCTAssertEqual(m2.props["target"], .string(":composeApp"))
        XCTAssertEqual(m2.props["status"], .string("running"))
        guard case .success(let m3) = a.ingest(c) else { return XCTFail() }
        XCTAssertEqual(m3.state, .complete)
        XCTAssertEqual(m3.props["target"], .string(":composeApp")) // required prop survives from earlier partial
        XCTAssertEqual(m3.props["status"], .string("success"))
        XCTAssertEqual(a.ingest(p1), .failure(.alreadyComplete(id: "stream-1")))
        XCTAssertEqual(a.order, ["stream-1"])
    }

    func testStreamingCompleteMissingRequiredFails() {
        var a = StreamingAssembler()
        let c = GenUIMessage(id: "x", component: "build_result", props: ["status": .string("success")], state: .complete, a11yLabel: "b")
        XCTAssertEqual(a.ingest(c), .failure(.invalid(.missingRequired(path: "props.target"))))
    }

    func testPartialStillTypeChecked() {
        var a = StreamingAssembler()
        let p = GenUIMessage(id: "x", component: "progress", props: ["value": .int(500)], state: .partial, a11yLabel: "p")
        XCTAssertEqual(a.ingest(p), .failure(.invalid(.outOfRange(path: "props.value"))))
    }

    // MARK: host context / sandbox / schema
    func testHostContextAliases() throws {
        let ctx = HostContext(theme: .dark, locale: "pt-BR", tokens: ["surface": "#151C1A", "bg": "#0E1312", "text": "#E8EFED"])
        XCTAssertEqual(ctx.styles.variables["--color-background-primary"], "#151C1A")
        XCTAssertEqual(ctx.styles.variables["--color-text-primary"], "#E8EFED")
        let json = String(data: try JSONEncoder().encode(ctx), encoding: .utf8)!
        XCTAssertTrue(json.contains("\"locale\":\"pt-BR\"") && json.contains("\"displayMode\":\"inline\""))
    }

    func testSandboxPolicy() {
        XCTAssertEqual(SandboxPolicy.htmlCharLimit, 512_000)
        XCTAssertTrue(SandboxPolicy.csp.hasPrefix("default-src 'none'"))
        let doc = SandboxPolicy.prepare(html: "<p>hi</p>")!
        XCTAssertTrue(doc.contains("Content-Security-Policy"))
        XCTAssertLessThan(doc.range(of: "Content-Security-Policy")!.lowerBound, doc.range(of: "<p>hi</p>")!.lowerBound)
        XCTAssertNil(SandboxPolicy.prepare(html: String(repeating: "a", count: 512_001)))
    }

    func testSchemaFilesMatchCatalog() throws {
        // schema files are not bundled as resources; locate relative to this source file.
        let dir = URL(fileURLWithPath: #filePath).deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent().appendingPathComponent("schema/components")
        let files = try FileManager.default.contentsOfDirectory(atPath: dir.path).filter { $0.hasSuffix(".schema.json") }.map { String($0.dropLast(".schema.json".count)) }.sorted()
        XCTAssertEqual(files, Catalog.mvp.names)
    }
}
