#!/usr/bin/env python3
"""Minimal headless-Chrome driver over CDP (websockets only).

Usage: cdp.py STEPS.json            (or "-" for stdin)
STEPS is a list of objects, run in order:
  {"viewport": [w, h]}               device metrics (mobile when w < 720)
  {"goto": "url"}                    navigate and wait for load
  {"reload": true}
  {"eval": "js expr", "as": "name"}  result stored under name (awaitPromise on)
  {"wait": ms}
  {"shot": "out.png"}                viewport screenshot
  {"media": [["prefers-reduced-motion", "reduce"]]}
  {"frame": true}                    later evals run inside the first iframe (docs/mockup.html)
Prints JSON: {"results": {...}, "console": [...errors and exceptions...]}.
Chrome is started on a free port with a throwaway profile and stopped at the end.
"""
import asyncio, base64, json, os, shutil, socket, subprocess, sys, tempfile, time, urllib.request
import websockets


def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); p = s.getsockname()[1]; s.close(); return p


class Tab:
    def __init__(self, ws):
        self.ws, self.n, self.pending, self.events, self.console = ws, 0, {}, [], []
        self.ctx = None

    async def reader(self):
        async for raw in self.ws:
            m = json.loads(raw)
            if "id" in m and m["id"] in self.pending:
                self.pending.pop(m["id"]).set_result(m)
            else:
                meth = m.get("method")
                if meth == "Runtime.exceptionThrown":
                    d = m["params"]["exceptionDetails"]
                    self.console.append("exception: " + (d.get("exception", {}).get("description") or d.get("text", ""))[:400])
                elif meth == "Runtime.consoleAPICalled" and m["params"]["type"] in ("error", "assert"):
                    self.console.append("console.error: " + " ".join(str(a.get("value", a.get("description", ""))) for a in m["params"]["args"])[:400])
                elif meth == "Log.entryAdded" and m["params"]["entry"]["level"] == "error":
                    self.console.append("log: " + m["params"]["entry"]["text"][:400])
                elif meth == "Runtime.executionContextCreated":
                    c = m["params"]["context"]
                    aux = c.get("auxData", {})
                    if aux.get("isDefault") and self.top and aux.get("frameId") != self.top:
                        self.frames.append(c["id"])
                self.events.append(meth)

    async def call(self, method, **params):
        self.n += 1
        f = asyncio.get_event_loop().create_future()
        self.pending[self.n] = f
        await self.ws.send(json.dumps({"id": self.n, "method": method, "params": params}))
        r = await asyncio.wait_for(f, 60)
        if "error" in r:
            raise RuntimeError(f"{method}: {r['error']}")
        return r.get("result", {})

    async def load(self, fn):
        self.events.clear()
        await fn()
        t0 = time.time()
        while "Page.loadEventFired" not in self.events and time.time() - t0 < 30:
            await asyncio.sleep(0.05)
        await asyncio.sleep(0.3)


async def run(steps):
    port, prof = free_port(), tempfile.mkdtemp(prefix="cdp-", dir=os.environ.get("TMPDIR"))
    chrome = subprocess.Popen(["google-chrome-stable", "--headless=new", f"--remote-debugging-port={port}", f"--user-data-dir={prof}",
                               "--no-first-run", "--no-default-browser-check", "--disable-gpu", "--hide-scrollbars", "--force-color-profile=srgb",
                               "--font-render-hinting=none", "--allow-file-access-from-files", "about:blank"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    out = {"results": {}, "console": []}
    try:
        for _ in range(100):
            try:
                tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json")); break
            except Exception:
                await asyncio.sleep(0.1)
        url = next(t["webSocketDebuggerUrl"] for t in tabs if t["type"] == "page")
        async with websockets.connect(url, max_size=None) as ws:
            tab = Tab(ws); tab.frames = []; tab.top = None
            rd = asyncio.ensure_future(tab.reader())
            for d in ("Page", "Runtime", "Log"):
                await tab.call(d + ".enable")
            tab.top = (await tab.call("Page.getFrameTree"))["frameTree"]["frame"]["id"]
            in_frame = False
            for st in steps:
                if "viewport" in st:
                    w, h = st["viewport"]
                    await tab.call("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=st.get("scale", 1), mobile=w < 720)
                elif "media" in st:
                    await tab.call("Emulation.setEmulatedMedia", features=[{"name": a, "value": b} for a, b in st["media"]])
                elif "goto" in st:
                    tab.frames = []
                    await tab.load(lambda: tab.call("Page.navigate", url=st["goto"]))
                elif "reload" in st:
                    tab.frames = []
                    await tab.load(lambda: tab.call("Page.reload"))
                elif "frame" in st:
                    in_frame = bool(st["frame"])
                elif "wait" in st:
                    await asyncio.sleep(st["wait"] / 1000)
                elif "eval" in st:
                    kw = dict(expression=st["eval"], returnByValue=True, awaitPromise=True)
                    if in_frame and tab.frames:
                        kw["contextId"] = tab.frames[-1]
                    r = await tab.call("Runtime.evaluate", **kw)
                    if "exceptionDetails" in r:
                        out["console"].append("eval: " + r["exceptionDetails"].get("exception", {}).get("description", r["exceptionDetails"].get("text", ""))[:400])
                    if st.get("as"):
                        out["results"][st["as"]] = r.get("result", {}).get("value")
                elif "shot" in st:
                    r = await tab.call("Page.captureScreenshot", format="png")
                    pathlib_write(st["shot"], base64.b64decode(r["data"]))
                    out["results"].setdefault("shots", []).append(st["shot"])
            out["console"] += tab.console
            rd.cancel()
    finally:
        chrome.terminate()
        try:
            chrome.wait(5)
        except Exception:
            chrome.kill()
        shutil.rmtree(prof, ignore_errors=True)
    return out


def pathlib_write(p, data):
    os.makedirs(os.path.dirname(os.path.abspath(p)), exist_ok=True)
    with open(p, "wb") as f:
        f.write(data)


if __name__ == "__main__":
    src = sys.stdin.read() if sys.argv[1] == "-" else open(sys.argv[1]).read()
    print(json.dumps(asyncio.run(run(json.loads(src))), ensure_ascii=False, indent=1))
