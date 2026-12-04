#!/usr/bin/env python3
"""F20 count: visible text elements and interactive elements in the default view.

Usage: count-f20.py [lang] [theme] [WxH] [scheme]   (defaults: en studio-dark 1440x900 dark)
A text element is an element that owns a non-empty text node and has a visible box inside the viewport.
An interactive element is a visible, enabled control (button, link, input, select, textarea, summary,
a widget role or tabindex >= 0). Prints JSON with both counts and the first 400 text strings.
F20_URL=file:///... counts another build (for the before count). Texts inside [role=img] are skipped: they draw a screenshot.
"""
import json, os, pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
REPO = HERE.parent.parent / "agent-studio"
a = [x for x in sys.argv[1:] if x != "-v"]
lang, theme, wh, scheme = (a + ["en", "studio-dark", "1440x900", "dark"][len(a):])[:4]
w, h = map(int, wh.split("x"))
JS = r"""(() => {
  const W = innerWidth, H = innerHeight;
  const vis = el => {
    // closed <details> content and content-visibility: the browser's own test
    if (el.checkVisibility && !el.checkVisibility({contentVisibilityAuto: true, opacityProperty: true, visibilityProperty: true})) return false;
    for (let e = el; e && e !== document.documentElement; e = e.parentElement) {
      const cs = getComputedStyle(e);
      if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity === 0) return false;
      if (e.hidden || e.getAttribute('aria-hidden') === 'true' && e !== el && false) return false;
    }
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return false;
    if (r.right <= 0 || r.bottom <= 0 || r.left >= W || r.top >= H) return false;
    // clipped by a scrolling ancestor
    for (let p = el.parentElement; p; p = p.parentElement) {
      const cs = getComputedStyle(p);
      if (/(auto|scroll|hidden|clip)/.test(cs.overflow + cs.overflowY + cs.overflowX)) {
        const q = p.getBoundingClientRect();
        if (r.bottom <= q.top + 1 || r.top >= q.bottom - 1 || r.right <= q.left + 1 || r.left >= q.right - 1) return false;
      }
    }
    return true;
  };
  const texts = [];
  for (const el of document.body.querySelectorAll('*')) {
    if (['SCRIPT', 'STYLE', 'svg', 'SVG', 'path', 'TEMPLATE'].includes(el.tagName)) continue;
    const own = [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent.trim()).join(' ').trim();
    if (!own) continue;
    if (el.closest('svg')) continue;
    if (el.closest('[role=img]')) continue;  // device screens drawn in HTML stand for screenshots (pictures)
    if (vis(el)) texts.push(own.slice(0, 60));
  }
  const sel = 'button, a[href], input, select, textarea, summary, [role=button], [role=tab], [role=menuitem], [role=link], [role=checkbox], [role=switch], [role=option], [role=slider], [role=separator][tabindex], [tabindex]:not([tabindex="-1"])';
  const ctl = [...new Set(document.querySelectorAll(sel))].filter(e => !e.disabled && vis(e));
  return {texts: texts.length, controls: ctl.length, sample: texts.slice(0, 400),
          controlLabels: ctl.map(e => (e.getAttribute('aria-label') || e.textContent || e.placeholder || e.tagName).trim().replace(/\s+/g, ' ').slice(0, 40))};
})()"""
prefs = {"lang": lang, "theme": theme}
steps = [{"viewport": [w, h]}, {"media": [["prefers-color-scheme", scheme]]}, {"goto": os.environ.get("F20_URL") or (REPO / "apps/macos/mockup/index.html").as_uri()}, {"wait": 300},
         {"eval": f"localStorage.clear(); localStorage.setItem('kmpstudio.prefs.v4', {json.dumps(json.dumps(prefs))}); 1"},
         {"reload": True}, {"wait": 1200}, {"eval": JS, "as": "count"}]
r = subprocess.run([sys.executable, str(HERE / "cdp.py"), "-"], input=json.dumps(steps), capture_output=True, text=True, timeout=300)
if r.returncode:
    print(r.stderr[-2000:]); sys.exit(1)
res = json.loads(r.stdout)["results"]["count"]
print(json.dumps(res, ensure_ascii=False, indent=1) if "-v" in sys.argv else json.dumps({"texts": res["texts"], "controls": res["controls"]}))
