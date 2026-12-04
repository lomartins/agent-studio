#!/usr/bin/env python3
"""Screenshots plus the in-page audit for a list of (lang, theme, viewport) configs, in one headless Chrome.

Usage: shots.py OUTDIR [--url URL] [--prefs JSON] CONFIG...
CONFIG is lang:theme:WxH[:EMU], e.g. pt-BR:studio-dark:1440x900 or en:auto:1440x900:dark+rt. EMU joins with "+":
dark|light (prefers-color-scheme), rt (reduced transparency), hc (contrast more), fc (forced colours),
rm (reduced motion), inactive (the inactive window). Prefs are written to localStorage
(kmpstudio.prefs.v4) before a reload, so every shot starts from a clean, known state.
Default URL: the assembled mockup (apps/macos/mockup/index.html) next to this research folder.
Prints one line per config and writes OUTDIR/audit.json.
"""
import json, os, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent / "agent-studio"  # tombolo-hig/tools -> ~/research/agent-studio
args = sys.argv[1:]
url = (REPO / "apps/macos/mockup/index.html").as_uri()
extra = {}
if "--url" in args:
    i = args.index("--url"); url = args[i + 1]; del args[i:i + 2]
if "--prefs" in args:
    i = args.index("--prefs"); extra = json.loads(args[i + 1]); del args[i:i + 2]
out, cfgs = pathlib.Path(args[0]), args[1:]
audit = (HERE / "audit.js").read_text()
steps = [{"viewport": [1440, 900]}, {"goto": url}, {"wait": 300}]
names = []
MEDIA = {"prefers-color-scheme": [("dark", "dark"), ("light", "light")], "prefers-reduced-transparency": [("rt", "reduce")],
         "prefers-contrast": [("hc", "more")], "forced-colors": [("fc", "active")], "prefers-reduced-motion": [("rm", "reduce")]}
for c in cfgs:
    lang, theme, wh, *emu = c.split(":")
    w, h = map(int, wh.split("x"))
    emu = emu[0].split("+") if emu else []
    name = f"{lang}-{theme}-{w}" + "".join("-" + e for e in emu)
    media = [[k, dict(MEDIA[k]).get(e, "")] for k in ("prefers-color-scheme", "prefers-reduced-transparency", "prefers-contrast", "forced-colors", "prefers-reduced-motion")
             for e in [next((x for x in emu if x in dict(MEDIA[k])), "")]]
    names.append(name)
    prefs = dict(extra, lang=lang, theme=theme)
    steps += [{"viewport": [w, h]}, {"media": media},
              {"eval": f"localStorage.clear(); localStorage.setItem('kmpstudio.prefs.v4', {json.dumps(json.dumps(prefs))}); 1"},
              {"reload": True}, {"wait": 900}] + ([{"eval": "S.inactive = true; applyInactive(); 1"}, {"wait": 150}] if "inactive" in emu else []) + [
              {"eval": audit, "as": name},
              {"shot": str(out / f"{name}.png")}]
r = subprocess.run([sys.executable, str(HERE / "cdp.py"), "-"], input=json.dumps(steps), capture_output=True, text=True, timeout=600)
if r.returncode:
    print(r.stderr[-2000:]); sys.exit(1)
res = json.loads(r.stdout)
out.mkdir(parents=True, exist_ok=True)
(out / "audit.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
bad = 0
for n in names:
    a = res["results"].get(n) or {}
    sp = a.get("spacing", {})
    line = (f"{n}: hOverflow={a.get('hOverflow')} over={len(a.get('over', []))} small={a.get('smallN')} miss={len(a.get('miss', []))}"
            f" offScale={sp.get('n', '-')} rows<32={len(a.get('rows', []))} lh<1.4={len(a.get('lh', []))} adj<8={len(a.get('adj', []))} pad<16={len(a.get('pad', []))} sec<24={len(a.get('sec', []))}")
    print(line)
    bad += bool(a.get("hOverflow") or a.get("over") or a.get("smallN") or a.get("miss") or sp.get("n") or a.get("rows") or a.get("lh") or a.get("adj") or a.get("pad") or a.get("sec"))
print("console:", len(res["console"]), json.dumps(res["console"][:8], ensure_ascii=False))
sys.exit(1 if bad or res["console"] else 0)
