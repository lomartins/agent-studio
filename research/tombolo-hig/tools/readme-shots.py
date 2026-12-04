#!/usr/bin/env python3
"""README prints (M3): clean default state, chat at the top, inspector on the device pane with the
Android live view card whole (not under the status bar). Writes docs/assets/mockup-light-en.png and
mockup-dark-pt.png and prints the card box against the status bar for each.
1440x900; the inspector scrolls only as far as the card needs. Usage: python3 readme-shots.py [OUTDIR]  (default: the repo's docs/assets)"""
import json, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = pathlib.Path.home() / "research/agent-studio"
out = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / "docs/assets"
url = (REPO / "apps/macos/mockup/index.html").as_uri()
PREP = """(() => { S.rtab = 'device'; renderAll();
  const tx = document.querySelector('#tx'); if (tx) tx.scrollTop = 0;
  const cap = [...document.querySelectorAll('#rpane .cap')].find(e => e.textContent.includes(t('andStream')));
  if (!cap) return 'no live view card';
  let card = cap; while (card.parentElement && card.parentElement.id !== 'rpane') card = card.parentElement;
  let sc = card.parentElement; while (sc && !(sc.scrollHeight > sc.clientHeight && /auto|scroll/.test(getComputedStyle(sc).overflowY))) sc = sc.parentElement;
  if (!sc) return 'no scroller'; sc.scrollTop = 0;
  const d = card.getBoundingClientRect().bottom - (document.querySelector('.status').getBoundingClientRect().top - 12);
  if (d > 0) sc.scrollTop = Math.ceil(d);  /* the least scroll that shows the live view card whole */
  return 'inspector scrolled ' + sc.scrollTop + ' px'; })()"""
MEASURE = """(() => { const cap = [...document.querySelectorAll('#rpane .cap')].find(e => e.textContent.includes(t('andStream')));
  let card = cap; while (card.parentElement && card.parentElement.id !== 'rpane') card = card.parentElement;
  const r = card.getBoundingClientRect(), sb = document.querySelector('.status').getBoundingClientRect(),
        hd = document.querySelector('#rpane').getBoundingClientRect(), tx = document.querySelector('#tx');
  return {cardTop: Math.round(r.top), cardBottom: Math.round(r.bottom), paneTop: Math.round(hd.top), statusTop: Math.round(sb.top),
          txScroll: tx ? tx.scrollTop : null, appearance: document.documentElement.dataset.appearance,
          whole: r.top >= hd.top && r.bottom <= sb.top - 8 && [r.top + 4, (r.top + r.bottom) / 2, r.bottom - 4].every(y => card.contains(document.elementFromPoint((r.left + r.right) / 2, y)))}; })()"""
shots = [("mockup-light-en", "en", "studio-light", "light"), ("mockup-dark-pt", "pt-BR", "studio-dark", "dark")]
steps = [{"viewport": [1440, 900]}, {"goto": url}, {"wait": 300}]
for name, lang, theme, scheme in shots:
    prefs = {"lang": lang, "theme": theme}
    steps += [{"media": [["prefers-color-scheme", scheme]]},
              {"eval": f"localStorage.clear(); localStorage.setItem('kmpstudio.prefs.v4', {json.dumps(json.dumps(prefs))}); 1"},
              {"reload": True}, {"wait": 900}, {"eval": PREP, "as": name + "-prep"}, {"wait": 300},
              {"eval": MEASURE, "as": name}, {"shot": str(out / f"{name}.png")}]
r = subprocess.run([sys.executable, str(HERE / "cdp.py"), "-"], input=json.dumps(steps), capture_output=True, text=True, timeout=300)
if r.returncode:
    print(r.stderr[-2000:]); sys.exit(1)
res = json.loads(r.stdout)
ok = True
for name, *_ in shots:
    m = res["results"].get(name) or {}
    print(name, res["results"].get(name + "-prep"), json.dumps(m))
    ok &= bool(m.get("whole")) and m.get("txScroll") == 0
print("console:", len(res["console"]), json.dumps(res["console"][:5], ensure_ascii=False))
sys.exit(0 if ok and not res["console"] else 1)
