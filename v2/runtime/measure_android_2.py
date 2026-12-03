#!/usr/bin/env python3
"""Second pass: real CPU sampling, gRPC input-to-frame latency, scaled frames, scrcpy diagnostics."""
import json, os, statistics, subprocess, sys, threading, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SERIAL = "emulator-5580"
ADB = str(Path.home() / "Android/Sdk/platform-tools/adb")
OUT = HERE / "android-measurements-2.json"
PID = int((HERE / "emulator.pid").read_text())
R = {"date": time.strftime("%Y-%m-%d %H:%M:%S %z")}
sys.path.insert(0, str(HERE / "grpcgen"))
import grpc  # noqa: E402
from google.protobuf import empty_pb2  # noqa: E402
import emulator_controller_pb2 as pb  # noqa: E402
import emulator_controller_pb2_grpc as pbg  # noqa: E402

TCK = os.sysconf("SC_CLK_TCK")


def cpu_ticks(pid):
    f = open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split()
    return int(f[11]) + int(f[12])  # utime + stime


def cpu_pct(pid, secs, during=None):
    a = cpu_ticks(pid); t = time.time()
    if during:
        during(secs)
    else:
        time.sleep(secs)
    b = cpu_ticks(pid)
    return round((b - a) / TCK / (time.time() - t) * 100, 1)


def rss_mb(pid):
    for line in open(f"/proc/{pid}/status"):
        if line.startswith("VmRSS"):
            return round(int(line.split()[1]) / 1024)


def pct(xs, p):
    xs = sorted(xs); return xs[max(0, min(len(xs) - 1, round(p / 100 * (len(xs) - 1))))]


def summ(ms):
    return {"n": len(ms), "p50_ms": round(statistics.median(ms), 1), "p95_ms": round(pct(ms, 95), 1),
            "min_ms": round(min(ms), 1), "max_ms": round(max(ms), 1)}


def adb(*a):
    return subprocess.run([ADB, "-s", SERIAL, *a], capture_output=True)


def save():
    OUT.write_text(json.dumps(R, indent=2))


R["emulator_cpu_idle_pct_10s"] = cpu_pct(PID, 10)
R["emulator_rss_mb_idle"] = rss_mb(PID)
save()

ch = grpc.insecure_channel("localhost:8554", options=[("grpc.max_receive_message_length", 64 << 20)])
stub = pbg.EmulatorControllerStub(ch)

# scaled frames: width+height
for name, fmt in (("rgb888_540x1200", pb.ImageFormat(format=pb.ImageFormat.RGB888, width=540, height=1200)),
                  ("png_540x1200", pb.ImageFormat(format=pb.ImageFormat.PNG, width=540, height=1200))):
    ms, sizes, dims = [], [], None
    for _ in range(20):
        t = time.perf_counter(); img = stub.getScreenshot(fmt, timeout=10)
        ms.append((time.perf_counter() - t) * 1000); sizes.append(len(img.image))
        dims = (img.format.width, img.format.height)
    R[f"grpc_getScreenshot_{name}"] = {**summ(ms), "bytes_p50": int(statistics.median(sizes)), "dims": dims}
save()

# stream + churn, CPU while streaming, input-to-next-frame
arrivals = []
reader_stop = threading.Event()
stream = stub.streamScreenshot(pb.ImageFormat(format=pb.ImageFormat.RGB888, width=540, height=1200))


def reader():
    try:
        for img in stream:
            arrivals.append((time.perf_counter(), len(img.image)))
            if reader_stop.is_set():
                break
    except grpc.RpcError:
        pass


threading.Thread(target=reader, daemon=True).start()
churn_stop = threading.Event()


def churn(secs):
    end = time.time() + secs
    while time.time() < end:
        adb("shell", "input", "swipe", "540", "1800", "540", "600", "200")


R["emulator_cpu_streaming_with_churn_pct_8s"] = cpu_pct(PID, 8, during=churn)
n = len(arrivals)
gaps = [(b[0] - a[0]) * 1000 for a, b in zip(arrivals, arrivals[1:])]
R["grpc_stream_540x1200"] = {"frames": n, "gap_p50_ms": round(statistics.median(gaps), 1) if gaps else None,
                             "gap_p95_ms": round(pct(gaps, 95), 1) if gaps else None,
                             "frame_bytes": arrivals[-1][1] if arrivals else None}
save()

lat = []
for i in range(15):
    time.sleep(0.8)
    n0 = len(arrivals); y = 1500 if i % 2 else 1100
    t = time.perf_counter()
    stub.sendTouch(pb.TouchEvent(touches=[pb.Touch(x=540, y=y, identifier=1, pressure=1)]), timeout=5)
    stub.sendTouch(pb.TouchEvent(touches=[pb.Touch(x=540, y=y - 400, identifier=1, pressure=1)]), timeout=5)
    stub.sendTouch(pb.TouchEvent(touches=[pb.Touch(x=540, y=y - 400, identifier=1, pressure=0)]), timeout=5)
    deadline = time.perf_counter() + 2
    while len(arrivals) == n0 and time.perf_counter() < deadline:
        time.sleep(0.001)
    if len(arrivals) > n0:
        lat.append((arrivals[n0][0] - t) * 1000)
R["grpc_touch_to_next_frame"] = summ(lat) if lat else {"n": 0}
reader_stop.set(); stream.cancel()
R["emulator_rss_mb_after"] = rss_mb(PID)
save()

# scrcpy diagnostics (5.0.1)
mp4 = HERE / "scrcpy-5s.mp4"
if mp4.exists():
    mp4.unlink()
th = threading.Thread(target=churn, args=(9,), daemon=True); th.start()
t = time.perf_counter()
s = subprocess.run(["scrcpy", "-s", SERIAL, "--no-window", "--no-audio", "--video-codec=h264", "--max-size=1200",
                    f"--record={mp4}", "--time-limit=6"], capture_output=True, text=True, timeout=90)
th.join()
R["scrcpy_record"] = {"wall_s": round(time.perf_counter() - t, 2), "rc": s.returncode,
                      "bytes": mp4.stat().st_size if mp4.exists() else 0, "stderr": s.stderr.strip().splitlines()[-8:]}
if mp4.exists() and mp4.stat().st_size:
    fp = subprocess.run(["ffprobe", "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                         "stream=nb_read_frames,width,height,codec_name,avg_frame_rate", "-of", "json", str(mp4)],
                        capture_output=True, text=True)
    R["scrcpy_record"]["ffprobe"] = json.loads(fp.stdout).get("streams", [{}])[0]
save()
print(json.dumps(R, indent=2))
