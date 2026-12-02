# DeviceKit

`DeviceController` protocol plus Android (adb/emulator) and iOS Simulator (simctl/idb) adapters. Process execution is injected (`ProcessRunner`) so tests assert exact argv. See ADR 0005, 0006 and FINAL-REPORT section 6.

Week-1 scope: list, boot, shutdown, polled screenshot, input, openUrl, logs, install, launch. Live streaming (emulator gRPC, scrcpy, ScreenCaptureKit) is M4/M5 and is NOT in this package.

Fixtures in `Tests/DeviceKitTests/Fixtures/` are synthetic (modeled on documented output). Replace with captured output on a machine with a booted device/simulator (specs M4 step 9, M5 step 9).

Test:
```
docker run --rm --user $(id -u):$(id -g) -e HOME=/tmp -v "$PWD/../..":/w -w /w/packages/devices swift:latest swift test 2>&1 | tail -40
```
