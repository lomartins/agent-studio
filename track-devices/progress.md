# track-devices — progress (W5)

## Recovered state at start (checkpoint)
- track-devices/ was empty on entry; no prior REPORT.md/findings.json/sources.md/progress.md to resume.
- Read all 4 shared files (orchestrator note, business, chat-a, chat-b). No device-track conflicts.
- Fresh run; proceeded end to end.

## Done so far
- Captured local tool versions (adb 37.0.0, scrcpy 5.0.1, emulator 36.5.11.0, Java 17) and emulator/scrcpy flag references.
- Cloned scrcpy @ c939183a and reverse-engineered: server push/launch, MediaCodec surface encode, InputManager injection, adb reverse/forward tunnel, latency 35-70ms, codec/audio matrix.
- Verified emulator gRPC/WebRTC flags locally; cited emulator_controller.proto RPCs (getScreenshot/streamScreenshot/streamAudio/streamLogcat/streamNotification/sendKey/sendTouch/sendMouse).
- Researched iOS: simctl io screenshot/recordVideo (codec h264, mask, display), openurl/privacy/push/status_bar/keychain; IDB video-stream + ui automation + companion/gRPC; ScreenCaptureKit + VideoToolbox live path (SimStream reference); notarization.
- Wrote findings.json (26 findings + open questions + contradictions + terms), sources.md, shared/from-track-devices.md, REPORT.md.

## What is missing
- Nothing for this track. REPORT.md covers PART D fully: Android headless+scrcpy+gRPC, iOS simctl+IDB+ScreenCaptureKit, alternatives, cross-cutting table, difficulty matrix, Apple legal blockers, junior week-1 MVP with interface + commands + troubleshooting + DoD.

## Next steps (for synthesis W8)
- Pick up the packages/devices DeviceController interface and the week-1 MVP plan from REPORT.md §8.
- ADR 5 (Android strategy) and ADR 6 (iOS strategy) should cite REPORT.md §3/§4 and findings A7-A10 / I1-I8.
- track-design: devices panel placeholder must render Android H.264 (canvas/VideoDecoder) and iOS polled screenshot (<img>); see shared/from-track-devices.md open questions.

## Decisions made
- Android embedded path = emulator gRPC (single RPC surface); scrcpy for physical devices; `adb exec-out screenrecord` as fallback.
- iOS week-1 = polled screenshots (simctl io screenshot) + idb ui input; live streaming deferred to M5 (ScreenCaptureKit or idb video-stream).
- One DeviceController abstraction over both platforms; UI never branches on backend.
- Notarization + Screen Recording/Accessibility TCC documented as hard requirements, not optional.

## Round / token / cost log
- Round limit (configured by run.sh): MAX_TURNS_W=500, run budget 14400s. This worker used a small fraction (research + 4 files written).
- Rounds (agent turns) consumed this run: 9 (tool-call turns).
- Token/cost: not emitted by the opencode-go/deepseek provider into this CLI session, so an exact token count is unavailable. Cost estimate [INFERENCE]: bounded, single-digit millions of input tokens dominated by one web_extract of the IDB command page (~40k chars) and the emulator_controller.proto (~82k chars); treat as a small fixed cost, not a recurring one.
