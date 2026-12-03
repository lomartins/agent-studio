#!/usr/bin/env python3
"""Measure the Android device pipeline options for KMP AI Studio on a headless AVD.

Paths measured: adb screencap polling, adb input, am start -W, logcat stream,
adb screenrecord H.264, scrcpy recording, emulator gRPC getScreenshot / streamScreenshot.
Writes runtime/android-measurements.json. Run with the venv python (needs grpcio).
"""
import json, os, statistics, subprocess, sys, threading, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SERIAL = "emulator-5580"
ADB = str(Path.home() / "Android/Sdk/platform-tools/adb")
OUT = HERE / "android-measurements.json"
R = {"date": time.strftime("%Y-%m-%d %H:%M:%S %z"), "serial": SERIAL}


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, **kw)


def adb(*args, **kw):
    return sh([ADB, "-s", SERIAL, *args], **kw)


def pct(xs, p):
    xs = sorted(xs)
    k = max(0, min(len(xs) - 1, round(p / 100 * (len(xs) - 1))))
    return xs[k]


def summary(ms):
    return {"n": len(ms), "p50_ms": round(statistics.median(ms), 1), "p95_ms": round(pct(ms, 95), 1),
            "min_ms": round(min(ms), 1), "max_ms": round(max(ms), 1)}


def save():
    OUT.write_text(json.dumps(R, indent=2))


def proc_stats(pid):
    try:
        out = sh(["ps", "-o", "%cpu=,rss=", "-p", str(pid)], text=True).stdout.split()
        return {"cpu_pct": float(out[0]), "rss_mb": round(int(out[1]) / 1024)}
    except Exception as e:  # noqa
        return {"error": str(e)}


# 1. boot
t0 = float((HERE / "boot_t0").read_text())
sh([ADB, "-s", SERIAL, "wait-for-device"], timeout=600)
while adb("shell", "getprop", "sys.boot_completed", text=True).stdout.strip() != "1":
    time.sleep(1)
R["boot_cold_s"] = round(time.time() - t0, 1)
R["android"] = adb("shell", "getprop", "ro.build.version.release", text=True).stdout.strip()
R["api"] = adb("shell", "getprop", "ro.build.version.sdk", text=True).stdout.strip()
R["screen"] = adb("shell", "wm", "size", text=True).stdout.strip()
EMU_PID = int((HERE / "emulator.pid").read_text()) if (HERE / "emulator.pid").exists() else None
time.sleep(20)  # let post-boot work settle
if EMU_PID:
    R["emulator_idle"] = proc_stats(EMU_PID)
save()

# 2. adb screencap polling (PNG and raw)
for mode, args in (("png", ["exec-out", "screencap", "-p"]), ("raw", ["exec-out", "screencap"])):
    ms, sizes = [], []
    for _ in range(20):
        t = time.perf_counter(); p = adb(*args); ms.append((time.perf_counter() - t) * 1000); sizes.append(len(p.stdout))
    R[f"adb_screencap_{mode}"] = {**summary(ms), "bytes_p50": int(statistics.median(sizes))}
save()

# 3. adb input tap round trip (process spawn included)
ms = []
for _ in range(15):
    t = time.perf_counter(); adb("shell", "input", "tap", "540", "1200"); ms.append((time.perf_counter() - t) * 1000)
R["adb_input_tap"] = summary(ms)

# 4. activity launch (Settings) via am start -W, cold-ish
lt = []
for _ in range(3):
    adb("shell", "am", "force-stop", "com.android.settings"); time.sleep(1)
    o = adb("shell", "am", "start", "-W", "-n", "com.android.settings/.Settings", text=True).stdout
    for line in o.splitlines():
        if line.startswith("TotalTime"):
            lt.append(int(line.split(":")[1]))
R["am_start_settings_totaltime_ms"] = lt
save()

# 5. logcat stream for 5 s
p = subprocess.Popen([ADB, "-s", SERIAL, "logcat", "-v", "threadtime", "-T", "1"], stdout=subprocess.PIPE)
n = 0; t_end = time.time() + 5
os.set_blocking(p.stdout.fileno(), False)
while time.time() < t_end:
    adb("shell", "input", "swipe", "540", "1800", "540", "600", "150")
    chunk = p.stdout.read() or b""
    n += chunk.count(b"\n")
p.kill(); R["logcat_lines_5s_with_swipes"] = n
save()

# 6. adb screenrecord H.264 to stdout, 5 s, with screen activity
stop = threading.Event()
def churn():
    while not stop.is_set():
        adb("shell", "input", "swipe", "540", "1800", "540", "600", "200")
th = threading.Thread(target=churn, daemon=True); th.start()
t = time.perf_counter()
p = subprocess.Popen([ADB, "-s", SERIAL, "exec-out", "screenrecord", "--output-format=h264", "--time-limit", "5", "-"],
                     stdout=subprocess.PIPE)
first = p.stdout.read(1); ttfb = (time.perf_counter() - t) * 1000
rest = p.stdout.read(); p.wait(); total = len(first) + len(rest)
R["adb_screenrecord_h264"] = {"ttfb_ms": round(ttfb, 1), "bytes_5s": total, "kbit_s": round(total * 8 / 5 / 1000)}
stop.set(); th.join()
save()

# 7. scrcpy 5 recording without playback
mp4 = HERE / "scrcpy-5s.mp4"
if mp4.exists():
    mp4.unlink()
stop = threading.Event(); th = threading.Thread(target=churn, daemon=True); th.start()
t = time.perf_counter()
s = sh(["scrcpy", "-s", SERIAL, "--no-playback", "--no-audio", "--no-control", f"--record={mp4}", "--time-limit=5"],
       text=True, timeout=60)
stop.set(); th.join()
R["scrcpy_record_5s"] = {"wall_s": round(time.perf_counter() - t, 2), "rc": s.returncode,
                         "bytes": mp4.stat().st_size if mp4.exists() else 0,
                         "stderr_tail": s.stderr.strip().splitlines()[-3:]}
try:
    fp = sh(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
             "stream=nb_read_frames,width,height,codec_name", "-of", "json", str(mp4)], text=True)
    R["scrcpy_record_5s"]["ffprobe"] = json.loads(fp.stdout)["streams"][0]
except Exception as e:  # noqa
    R["scrcpy_record_5s"]["ffprobe_error"] = str(e)
save()

# 8. emulator gRPC: getScreenshot and streamScreenshot
sys.path.insert(0, str(HERE / "grpcgen"))
try:
    import grpc
    import emulator_controller_pb2 as pb
    import emulator_controller_pb2_grpc as pbg
    ch = grpc.insecure_channel("localhost:8554", options=[("grpc.max_receive_message_length", 64 << 20)])
    stub = pbg.EmulatorControllerStub(ch)
    st = stub.getStatus(pb.google_dot_protobuf_dot_empty__pb2.Empty() if hasattr(pb, "google_dot_protobuf_dot_empty__pb2") else __import__("google.protobuf.empty_pb2", fromlist=["Empty"]).Empty(), timeout=10)
    R["grpc_status_booted"] = st.booted
    for name, fmt in (("png_full", pb.ImageFormat(format=pb.ImageFormat.PNG)),
                      ("rgb888_w540", pb.ImageFormat(format=pb.ImageFormat.RGB888, width=540))):
        ms, sizes = [], []
        for _ in range(20):
            t = time.perf_counter(); img = stub.getScreenshot(fmt, timeout=10)
            ms.append((time.perf_counter() - t) * 1000); sizes.append(len(img.image))
        R[f"grpc_getScreenshot_{name}"] = {**summary(ms), "bytes_p50": int(statistics.median(sizes))}
    save()
    # streamScreenshot: frame cadence under screen churn + input-to-frame latency
    fmt = pb.ImageFormat(format=pb.ImageFormat.RGB888, width=540)
    stream = stub.streamScreenshot(fmt)
    arrivals = []
    stop = threading.Event()
    def reader():
        for img in stream:
            arrivals.append(time.perf_counter())
            if stop.is_set():
                break
    rt = threading.Thread(target=reader, daemon=True); rt.start()
    th = threading.Thread(target=churn, daemon=True); th.start()
    time.sleep(6); stop.set(); th.join()
    gaps = [(b - a) * 1000 for a, b in zip(arrivals, arrivals[1:])]
    R["grpc_streamScreenshot_rgb888_w540_6s"] = {"frames": len(arrivals),
        "fps_avg": round(len(arrivals) / 6, 1), "gap_p50_ms": round(statistics.median(gaps), 1) if gaps else None,
        "gap_p95_ms": round(pct(gaps, 95), 1) if gaps else None}
    save()
    # input-to-frame: gRPC sendTouch press/release then wait for next streamed frame
    lat = []
    for i in range(12):
        time.sleep(0.6)
        n0 = len(arrivals); t = time.perf_counter()
        y = 1400 if i % 2 else 1000
        stub.sendMouse(pb.MouseEvent(x=540, y=y, buttons=1), timeout=5)
        stub.sendMouse(pb.MouseEvent(x=540, y=y - 300, buttons=1), timeout=5)
        stub.sendMouse(pb.MouseEvent(x=540, y=y - 300, buttons=0), timeout=5)
        deadline = time.perf_counter() + 2
        while len(arrivals) == n0 and time.perf_counter() < deadline:
            time.sleep(0.002)
        if len(arrivals) > n0:
            lat.append((arrivals[n0] - t) * 1000)
    R["grpc_input_to_next_frame"] = summary(lat) if lat else {"n": 0}
    stream.cancel()
except Exception as e:  # noqa
    R["grpc_error"] = repr(e)[:400]
if EMU_PID:
    R["emulator_after_streaming"] = proc_stats(EMU_PID)
save()
print(json.dumps(R, indent=2))
