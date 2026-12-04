#!/usr/bin/env python3
"""Interaction checks F3-F10 for the assembled mockup (stage E step 7), with real input over CDP.

Usage: interact.py OUTDIR [--url URL] [--lang en] [--theme studio-dark]
Mouse and keys go through Input.dispatchMouseEvent / Input.dispatchKeyEvent; hover states are
checked with CSS.forcePseudoState (transitions off, so computed styles settle at once).
Prints one PASS/FAIL line per check, writes OUTDIR/interact.json and evidence PNGs (i-*.png).
Exit 1 when a check fails or the page logs an error.
"""
import asyncio
import re, base64, json, os, pathlib, shutil, subprocess, sys, tempfile, urllib.request
import websockets

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cdp import Tab, free_port  # noqa: E402

REPO = HERE.parent.parent / "agent-studio"  # tombolo-hig/tools -> ~/research/agent-studio
args = sys.argv[1:]
opt = {"--url": (REPO / "apps/macos/mockup/index.html").as_uri(), "--lang": "en", "--theme": "studio-dark"}
for k in list(opt):
    if k in args:
        i = args.index(k); opt[k] = args[i + 1]; del args[i:i + 2]
OUT = pathlib.Path(args[0]); OUT.mkdir(parents=True, exist_ok=True)
CODES = {"Enter": ("Enter", 13, "\r"), "Escape": ("Escape", 27, ""), " ": ("Space", 32, " "), "ArrowDown": ("ArrowDown", 40, ""),
         "ArrowUp": ("ArrowUp", 38, ""), "ArrowLeft": ("ArrowLeft", 37, ""), "ArrowRight": ("ArrowRight", 39, ""),
         "k": ("KeyK", 75, "k"), "Tab": ("Tab", 9, "")}
SHIFT, CTRL, META = 8, 2, 4
HOVER_SEL = ("button, a[href], summary, select, input:not([type=hidden]), textarea, [role=tab], [role=menuitem], "
             "[role=menuitemradio], [role=menuitemcheckbox], [role=option], [role=separator][tabindex]")
HELPERS = r"""
window.__vis = e => { if (!e) return false; const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
  return r.width > 0 && r.height > 0 && r.bottom > 0 && r.right > 0 && r.top < innerHeight && r.left < innerWidth
    && cs.visibility !== 'hidden' && !e.closest('[hidden],[inert]'); };
window.__desc = e => !e || !e.getAttribute ? String(e) : e.id ? '#' + e.id : [e.dataset.menu || e.dataset.act || e.dataset.ui || e.tagName,
  e.dataset.v || e.dataset.id || '', (e.getAttribute('aria-label') || e.textContent).trim().replace(/\s+/g, ' ').slice(0, 40)].join('|');
window.__trigs = () => [...document.querySelectorAll('[aria-haspopup="menu"]')].filter(__vis);
window.__find = d => __trigs().find(e => __desc(e) === d) || [...document.querySelectorAll('[aria-haspopup="menu"]')].find(e => __desc(e) === d);
window.__menuOpen = () => { const m = document.querySelector('[role=menu]'); return !!m && __vis(m); };
document.head.insertAdjacentHTML('beforeend', '<style id="notrans">*,*::before,*::after{transition:none!important;animation:none!important;scroll-behavior:auto!important}</style>');
1"""
SNAP = r"""(i => { const e = __H[i], props = ['backgroundColor', 'color', 'borderTopColor', 'borderBottomColor', 'borderLeftColor', 'borderRightColor',
  'boxShadow', 'outlineColor', 'textDecorationColor', 'transform', 'outlineStyle', 'textDecorationLine', 'opacity', 'filter', 'backgroundImage', 'fill', 'stroke'];
  const one = (n, ps) => { const c = getComputedStyle(n, ps); return props.map(k => c[k]).join('|'); };
  const up = [e.parentElement, e.parentElement && e.parentElement.parentElement].filter(Boolean).map(n => one(n));
  return [one(e), one(e, '::before'), one(e, '::after'), ...[...e.querySelectorAll('*')].slice(0, 8).map(n => one(n)), ...up].join('#'); })"""


class Pg:
    def __init__(s, tab):
        s.t, s.res = tab, []

    async def ev(s, expr):
        r = await s.t.call("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=True)
        if "exceptionDetails" in r:
            d = r["exceptionDetails"]
            raise RuntimeError("eval: " + (d.get("exception", {}).get("description") or d.get("text", ""))[:300] + " in " + expr[:120])
        return r.get("result", {}).get("value")

    async def key(s, k, mods=0):
        code, vk, text = CODES[k]
        base = dict(key=k, code=code, windowsVirtualKeyCode=vk, nativeVirtualKeyCode=vk, modifiers=mods)
        if text and not mods & (CTRL | META):
            await s.t.call("Input.dispatchKeyEvent", type="keyDown", text=text, unmodifiedText=text, **base)
        else:
            await s.t.call("Input.dispatchKeyEvent", type="rawKeyDown", **base)
        await s.t.call("Input.dispatchKeyEvent", type="keyUp", **base)
        await asyncio.sleep(0.12)

    async def move(s, x, y):
        await s.t.call("Input.dispatchMouseEvent", type="mouseMoved", x=x, y=y)
        await asyncio.sleep(0.05)

    async def click(s, x, y, count=1):
        await s.move(x, y)
        for c in range(1, count + 1):
            await s.t.call("Input.dispatchMouseEvent", type="mousePressed", x=x, y=y, button="left", buttons=1, clickCount=c)
            await s.t.call("Input.dispatchMouseEvent", type="mouseReleased", x=x, y=y, button="left", buttons=0, clickCount=c)
        await asyncio.sleep(0.2)

    async def xy(s, el):
        return await s.ev(f"(() => {{ const e = {el}; if (!e) return null; e.scrollIntoView({{block: 'center', inline: 'nearest'}});"
                          " const r = e.getBoundingClientRect(), x = r.left + Math.min(r.width / 2, 24), y = r.top + r.height / 2;"
                          " const h = document.elementFromPoint(x, y); window.__hitOk = !!h && (h === e || e.contains(h)); window.__hit = __desc(h);"
                          " return [x, y]; })()")

    async def click_el(s, el, count=1):
        p = await s.xy(el)
        if p:
            await s.move(*p)  # hover first: hover-revealed actions take pointer events only under the pointer
            await s.ev(f"(() => {{ const e = {el}, h = document.elementFromPoint({p[0]}, {p[1]}); window.__hitOk = !!h && (h === e || e.contains(h)); window.__hit = __desc(h); }})()")
            if not await s.ev("window.__hitOk"):
                s.check("pointer reaches " + el[:70], False, {"covered by": await s.ev("window.__hit")})
            await s.click(*p, count=count)
        return bool(p)

    async def drag(s, el, dx):
        x, y = await s.xy(el)
        await s.move(x, y)
        await s.t.call("Input.dispatchMouseEvent", type="mousePressed", x=x, y=y, button="left", buttons=1, clickCount=1)
        for k in range(1, 11):
            await s.t.call("Input.dispatchMouseEvent", type="mouseMoved", x=x + dx * k / 10, y=y, button="left", buttons=1)
            await asyncio.sleep(0.02)
        await s.t.call("Input.dispatchMouseEvent", type="mouseReleased", x=x + dx, y=y, button="left", buttons=0, clickCount=1)
        await asyncio.sleep(0.25)

    async def type(s, txt):
        await s.t.call("Input.insertText", text=txt)
        await asyncio.sleep(0.25)

    async def shot(s, name):
        r = await s.t.call("Page.captureScreenshot", format="png")
        (OUT / name).write_bytes(base64.b64decode(r["data"]))

    def check(s, name, ok, detail=""):
        s.res.append({"check": name, "ok": bool(ok), "detail": detail})
        print(("PASS " if ok else "FAIL ") + name + (": " + json.dumps(detail, ensure_ascii=False)[:400] if detail not in ("", None) else ""))

    async def fresh(s, w=1440, h=900, prefs=None, keep=False):
        await s.t.call("Emulation.setDeviceMetricsOverride", width=w, height=h, deviceScaleFactor=1, mobile=w < 720)
        if not keep:
            # stage V (F22) rests the inspector as a rail; the older checks exercise its content, so they open it
            pr = dict(lang=opt["--lang"], theme=opt["--theme"], rightOff=False); pr.update(prefs or {})
            await s.ev(f"localStorage.clear(); localStorage.setItem('kmpstudio.prefs.v4', {json.dumps(json.dumps(pr))}); 1")
        await s.t.load(lambda: s.t.call("Page.reload"))
        await asyncio.sleep(0.8)
        await s.ev(HELPERS)
        await s.move(2, 2)


async def menu_cycle(p, d, how):
    el = f"__find({json.dumps(d)})"
    if how == "mouse":
        await p.click_el(el)
    else:
        await p.ev(f"{el}.focus(); 1"); await p.key(how)
    r = {"opened": await p.ev("__menuOpen()"), "expanded": await p.ev(f"(e => e && e.getAttribute('aria-expanded'))({el})"),
         "focusIn": await p.ev("!!document.activeElement.closest('[role=menu]')")}
    if r["opened"]:
        n = await p.ev("document.querySelectorAll('[role=menu] [role^=menuitem]').length")
        a = await p.ev("__desc(document.activeElement)")
        await p.key("ArrowDown")
        r["moved"] = n < 2 or a != await p.ev("__desc(document.activeElement)")
    await p.key("Escape")
    r["closed"] = not await p.ev("__menuOpen()")
    r["focusBack"] = await p.ev(f"__desc(document.activeElement) === {json.dumps(d)}")
    return r


async def hover_audit(p, where):
    await p.move(2, 2)                 # the pointer must not rest on a control, or its 'before' is already hovered
    await p.ev(f"window.__H = [...document.querySelectorAll({json.dumps(HOVER_SEL)})]; 1")
    root = (await p.t.call("DOM.getDocument", depth=0))["root"]["nodeId"]
    ids = (await p.t.call("DOM.querySelectorAll", nodeId=root, selector=HOVER_SEL))["nodeIds"]
    idx = await p.ev("__H.map((e, i) => [i, __vis(e) && !e.disabled && e.getAttribute('aria-disabled') !== 'true'"
                     " && !(e === document.activeElement && e.matches('input,textarea'))]).filter(x => x[1]).map(x => x[0])")
    if len(ids) != await p.ev("__H.length"):
        p.check(f"F3 hover map {where}", False, "DOM and JS lists differ"); return
    same = []
    for i in idx:
        chain = [ids[i]]
        for k in (1, 2):                 # a real pointer hovers the ancestors too (.search:hover, .cbox:hover)
            o = await p.t.call("Runtime.evaluate", expression=f"__H[{i}]" + ".parentElement" * k)
            if o.get("result", {}).get("objectId"):
                chain.append((await p.t.call("DOM.requestNode", objectId=o["result"]["objectId"]))["nodeId"])
        a = await p.ev(f"{SNAP}({i})")
        for n_ in chain:
            await p.t.call("CSS.forcePseudoState", nodeId=n_, forcedPseudoClasses=["hover"])
        b = await p.ev(f"{SNAP}({i})")
        for n_ in chain:
            await p.t.call("CSS.forcePseudoState", nodeId=n_, forcedPseudoClasses=[])
        if a == b:
            same.append(await p.ev(f"__desc(__H[{i}])"))
    p.check(f"F3 hover changes every interactive element ({where}, {len(idx)} checked)", not same, same[:25] if same else "")


async def checks(p):
    await p.fresh()
    # ---------- F3 menus, by mouse and keyboard ----------
    trig = await p.ev("__trigs().map(__desc)")
    seen, todo = set(), []
    for d in trig:                     # one row menu and one message menu are enough; every other trigger is tested
        kind = d.split("|")[0]
        if kind in ("chat", "msg") and kind in seen:
            continue
        seen.add(kind); todo.append(d)
    p.check("F3 menu triggers in the chat view", len(todo) >= 6, todo)
    first = True
    for d in todo:
        for how in ("mouse", "Enter", " ", "ArrowDown"):
            r = await menu_cycle(p, d, how)
            ok = r["opened"] and r["expanded"] == "true" and r["closed"] and r["focusBack"] and (how == "mouse" or (r["focusIn"] and r.get("moved")))
            if first and how == "mouse" and r["opened"]:
                pass
            p.check(f"F3 menu {d} via {how!r}", ok, "" if ok else r)
        first = False
    await p.click_el(f"__find({json.dumps(todo[0])})"); await p.shot("i-menu-open.png"); await p.key("Escape")
    # rows and messages reveal their actions on hover
    rev = await p.ev("""(() => { const row = [...document.querySelectorAll('#side button.chat')].find(__vis); const box = row && row.parentElement;
      const act = box && box.querySelector('[data-menu="chat"]'); return act ? [getComputedStyle(act).opacity, __desc(row)] : null; })()""")
    if rev:
        await p.click_el("[...document.querySelectorAll('#side button.chat')].find(__vis)", count=0)
        after = await p.ev("(() => { const row = [...document.querySelectorAll('#side button.chat')].find(__vis); return getComputedStyle(row.parentElement.querySelector('[data-menu=\"chat\"]')).opacity; })()")
        p.check("F3 hovering a chat row reveals its menu", float(rev[0]) < float(after) or float(after) == 1, {"before": rev[0], "after": after})
    mrev = await p.ev("(() => { const tu = [...document.querySelectorAll('#tx .turn.a')].find(__vis); const m = tu && tu.querySelector('.mact'); return m ? getComputedStyle(m).opacity : null; })()")
    if mrev is not None:
        await p.click_el("[...document.querySelectorAll('#tx .turn.a')].find(__vis)", count=0)
        after = await p.ev("getComputedStyle([...document.querySelectorAll('#tx .turn.a')].find(__vis).querySelector('.mact')).opacity")
        p.check("F3 hovering a message reveals copy, retry and edit", float(mrev) < float(after), {"before": mrev, "after": after})
    else:
        p.check("F3 message actions present", False, "no .mact in the first visible assistant turn")
    # tooltip after about 400 ms, on hover and on keyboard focus
    tipd = await p.ev("__desc([...document.querySelectorAll('#main [data-tip], #side [data-tip]')].find(__vis))")
    await p.move(2, 2); await asyncio.sleep(0.6)
    tx, ty = await p.xy(f"[...document.querySelectorAll('[data-tip]')].find(e => __desc(e) === {json.dumps(tipd)})")
    await p.t.call("Input.dispatchMouseEvent", type="mouseMoved", x=tx, y=ty)
    await asyncio.sleep(0.15); early = await p.ev("__vis(document.querySelector('#tip'))")
    await asyncio.sleep(0.5); late = await p.ev("__vis(document.querySelector('#tip')) && document.querySelector('#tip').textContent")
    p.check("F3 tooltip waits about 400 ms on hover", not early and bool(late), {"el": tipd, "at150ms": early, "at650ms": late})
    await p.move(2, 2); await p.key("Escape")
    await p.ev("document.querySelector('#q').focus(); 1")
    got = None
    for _ in range(14):
        await p.key("Tab")
        if await p.ev("document.activeElement.hasAttribute('data-tip')"):
            await asyncio.sleep(0.6); got = await p.ev("[__desc(document.activeElement), __vis(document.querySelector('#tip'))]"); break
    p.check("F3 tooltip on keyboard focus", bool(got and got[1]), got)
    await p.key("Escape")
    # focus-visible ring on a keyboard-focused control
    ring = await p.ev("(e => { const c = getComputedStyle(e); return [__desc(e), c.outlineStyle, c.outlineWidth, c.boxShadow.slice(0, 60)]; })(document.activeElement)")
    p.check("F3 focus-visible ring", ring[1] != "none" or ring[3] != "none", ring)
    # forced :hover changes every interactive element
    await p.t.call("DOM.enable"); await p.t.call("CSS.enable")
    await hover_audit(p, "chat view")
    await p.click_el(f"__find({json.dumps(todo[0])})"); await hover_audit(p, "open menu"); await p.key("Escape")

    # ---------- F4 reasoning ----------
    tid = await p.ev("(() => { const x = S.threads.find(th => JSON.stringify(th).includes('\"reason\"')); return x && x.id; })()")
    await p.ev(f"openThread({json.dumps(tid)}); 1"); await asyncio.sleep(0.3)
    n0 = await p.ev("document.querySelectorAll('#tx details.reason').length")
    p.check("F4 reasoning hidden by default", n0 == 0 and await p.ev("P.reasoning") == "hidden", {"thread": tid, "disclosures": n0})
    await p.ev("openSettings('chat'); 1"); await asyncio.sleep(0.3)  # HIG round: Settings is a window of panes; Cmd+, has its own check
    ok = await p.click_el("document.querySelector('[data-act=\"pref\"][data-k=\"reasoning\"][data-v=\"collapsed\"]')")
    p.check("F4 setting in Settings (hidden, collapsed, expanded)", ok and await p.ev("document.querySelectorAll('[data-act=\"pref\"][data-k=\"reasoning\"]').length") == 3)
    await p.fresh(keep=True)
    await p.ev(f"openThread({json.dumps(tid)}); 1"); await asyncio.sleep(0.3)
    st = await p.ev("[P.reasoning, JSON.parse(localStorage.getItem('kmpstudio.prefs.v4')).reasoning, document.querySelectorAll('#tx details.reason').length, document.querySelectorAll('#tx details.reason[open]').length]")
    p.check("F4 collapsed persists after reload", st[0] == st[1] == "collapsed" and st[2] > 0 and st[3] == 0, st)
    await p.click_el("document.querySelector('#tx details.reason summary')")
    op = await p.ev("(d => [d.open, d.querySelector('.reason-b').getBoundingClientRect().height, d.querySelector('summary').textContent.trim()])(document.querySelector('#tx details.reason'))")
    p.check("F4 disclosure toggles open", op[0] and op[1] > 20, op)
    await p.shot("i-reasoning.png")

    # ---------- F5 clean transcript ----------
    f5 = await p.ev("""(() => { const tx = document.querySelector('#tx'), all = [...tx.querySelectorAll('*')];
      const cls = e => typeof e.className === 'string' ? e.className : e.getAttribute('class');
      const circ = all.filter(e => { const r = e.getBoundingClientRect(), c = getComputedStyle(e);
        if (r.width < 12 || Math.abs(r.width - r.height) > 2) return false;
        return parseFloat(c.borderTopLeftRadius) >= r.width / 2 - 1 && (c.backgroundColor !== 'rgba(0, 0, 0, 0)' || c.borderTopWidth !== '0px' || c.backgroundImage !== 'none'); }).map(cls);
      const names = BOTS.map(b => b.name).filter(Boolean).filter(n => tx.innerText.includes(n));
      return {img: tx.querySelectorAll('img, picture, .av, .avatar').length, circles: circ, botNames: names,
        userBlock: tx.querySelectorAll('.turn.u .ub').length, prompt: tx.querySelectorAll('.turn.u .pm').length, toolRows: tx.querySelectorAll('.tool').length}; })()""")
    p.check("F5 V-F24 no avatar image or circle in the transcript; user turns are bubbles without a prompt mark", not f5["img"] and not f5["circles"] and not f5["botNames"] and f5["userBlock"] > 0 and f5["prompt"] == 0, f5)
    grp = await p.click_el("[...document.querySelectorAll('#tx .acts .act > summary')].find(__vis)")
    tool = grp and await p.click_el("[...document.querySelectorAll('#tx .acts .act[open] .tool > summary')].find(__vis)")
    p.check("F5 V-F23 an activity line opens to its calls, and a call opens to its output", bool(tool) and await p.ev("[...document.querySelectorAll('#tx .tool[open] .tool-o')].some(__vis)"))

    # ---------- F6 splitters ----------
    await p.fresh()
    W = "(s => Math.round(document.querySelector(s).getBoundingClientRect().width))"
    w0, r0 = await p.ev(f"{W}('#side')"), await p.ev(f"{W}('#right')")
    await p.drag("document.querySelector('#splitSide')", 80); await p.drag("document.querySelector('#splitRight')", -80)
    w1, r1 = await p.ev(f"{W}('#side')"), await p.ev(f"{W}('#right')")
    p.check("F6 drag widens both side columns", abs(w1 - w0 - 80) <= 2 and abs(r1 - r0 - 80) <= 2, [w0, w1, r0, r1])
    await p.shot("i-drag.png")
    await p.fresh(keep=True)
    w2, r2 = await p.ev(f"{W}('#side')"), await p.ev(f"{W}('#right')")
    p.check("F6 widths survive reload", (w2, r2) == (w1, r1), [w2, r2])
    await p.click_el("document.querySelector('#splitSide')", count=2); await p.click_el("document.querySelector('#splitRight')", count=2)
    w3, r3 = await p.ev(f"{W}('#side')"), await p.ev(f"{W}('#right')")
    p.check("F6 V-F22 double-click resets to 248 and 400", (w3, r3) == (248, 400), [w3, r3])
    await p.ev("document.querySelector('#splitSide').focus(); 1"); await p.key("ArrowRight"); a = await p.ev(f"{W}('#side')")
    await p.key("ArrowRight", SHIFT); b = await p.ev(f"{W}('#side')")
    p.check("F6 keyboard on a focused handle (arrow, Shift 32 px)", a > 248 and b - a == 32, [248, a, b])
    await p.click_el("document.querySelector('#splitSide')", count=2)
    await p.drag("document.querySelector('#splitSide')", -(248 - 200 + 70))
    col = await p.ev(f"[{W}('#side'), P.sideOff, __vis(document.querySelector('#side'))]")
    p.check("F6 dragging past the minimum collapses the sidebar", col[1] is True and (col[0] == 0 or not col[2]), col)
    await p.fresh()
    await p.fresh(390, 844)
    hs = await p.ev("[__vis(document.querySelector('#splitSide')), __vis(document.querySelector('#splitRight'))]")
    p.check("F6 no handles at 390 px", hs == [False, False], hs)

    # ---------- F7 inspector tabs ----------
    await p.fresh()
    tabs = await p.ev("[...document.querySelectorAll('[data-act=rtab]')].map(e => e.dataset.v)")
    p.check("F7 inspector tabs", tabs == ["changes", "files", "tasks", "browser", "device"], tabs)
    for v in tabs:
        await p.click_el(f"document.querySelector('[data-act=rtab][data-v=\"{v}\"]')")
        st = await p.ev(f"[document.querySelector('[data-act=rtab][data-v=\"{v}\"]').getAttribute('aria-selected'), document.querySelector('#rpane').innerText.trim().length]")
        p.check(f"F7 tab {v} renders", st[0] == "true" and st[1] > 20, st)
        await p.shot(f"i-rt-{v}.png")
        if v == "changes":
            txt = await p.ev("document.querySelector('#rpane').innerText")
            opened = await p.click_el("[...document.querySelectorAll('#rpane [data-act=open]')].find(__vis)")
            p.check("F7 changes list +/- and opens the diff", opened and "+" in txt and await p.ev("__vis(document.querySelector('#codev'))"))
            await p.key("Escape")
            if await p.ev("__vis(document.querySelector('#codev'))"):
                await p.click_el("[...document.querySelectorAll('#codev button')].find(e => /close|fechar|cerrar|关闭/i.test(e.getAttribute('aria-label') || ''))")
        if v == "files":
            n1 = await p.ev("document.querySelectorAll('#flist li').length")
            await p.ev("document.querySelector('#ffilter').focus(); 1"); await p.type("MapHandler")
            n2 = await p.ev("[document.querySelectorAll('#flist li').length, document.querySelector('#flist').innerText.includes('MapHandler')]")
            p.check("F7 files filter", n2[0] < n1 and n2[1], [n1, n2])
        if v == "tasks":
            ran = await p.click_el("[...document.querySelectorAll('#rpane [data-ui=task]')].find(__vis)")
            await asyncio.sleep(1.2)
            p.check("F7 task runs with an output log", ran and await p.ev("/\\S/.test((document.querySelector('#rpane pre, #rpane .log, #rpane [role=log]') || {}).textContent || '')"))
        if v == "browser":
            nav = await p.ev("[...document.querySelectorAll('#rpane [data-ui=wgo]')].length")
            before = await p.ev("document.querySelector('#bview').innerText")
            await p.ev("const u = document.querySelector('#wurl'); u.focus(); u.select(); 1"); await p.type("localhost:8080/agenda"); await p.key("Enter")
            after = await p.ev("document.querySelector('#bview').innerText")
            p.check("F7 browser URL bar navigates offline", nav >= 3 and before != after, {"navButtons": nav})
    ctx = await p.ev("document.querySelector('#status').innerText.includes(t('sbCtx'))")
    p.check("F7 context meter in the status bar", ctx)

    # ---------- F8 Agent area, F9 Bots ----------
    await p.click_el("document.querySelector('[data-act=view][data-v=agent]')")
    at = await p.ev("[...document.querySelectorAll('[data-act=atab]')].map(e => e.dataset.v)")
    p.check("F8 Agent tabs", at == ["instructions", "skills", "plugins", "mcp"], at)
    for v in at:
        await p.click_el(f"document.querySelector('[data-act=atab][data-v=\"{v}\"]')")
        st = await p.ev(f"[document.querySelector('#main').innerText.includes(t('atWhen_{v}').replace(/\\*\\*|`/g, '')), document.querySelector('#main').innerText.length]")
        p.check(f"F8 tab {v} says when it loads", st[0] and st[1] > 200, st)
        await p.shot(f"i-agent-{v}.png")
    await hover_audit(p, "agent view")
    await p.click_el("document.querySelector('[data-act=view][data-v=bots]')")
    bots = await p.ev("[...document.querySelectorAll('[data-ui=bot]')].map(__desc)")
    p.check("F9 bots roster", len(bots) >= 2, bots)
    for i in range(len(bots)):
        await p.click_el(f"document.querySelectorAll('[data-ui=bot]')[{i}]")
        st = await p.ev(f"[document.querySelectorAll('#main [role=tab]').length, !!document.querySelector('#main .bot-h use[href=\"#brand-mascot\"]'), document.querySelector('#main h1').textContent === document.querySelectorAll('[data-ui=bot]')[{i}].dataset.id]")
        p.check(f"F9 V-F33 bot {i} page: face, name and four tabs (chats, jobs, soul.md, settings)", st == [4, True, True], st)
    await p.shot("i-bots.png")
    await hover_audit(p, "bots view")
    await p.ev("openSettings(); 1"); await asyncio.sleep(0.3)  # HIG round: the desktop toolbar has no Settings button; Cmd+, has its own check
    await hover_audit(p, "settings")

    # ---------- F10 search and palette ----------
    await p.fresh()
    n1 = await p.ev("[...document.querySelectorAll('#side button.chat')].filter(__vis).length")
    await p.click_el("document.querySelector('#q')"); await p.type("map")
    n2 = await p.ev("[[...document.querySelectorAll('#side button.chat')].filter(__vis).length, document.querySelectorAll('#side mark').length]")
    p.check("F10 sidebar search filters and highlights", 0 < n2[0] < n1 and n2[1] > 0, [n1, n2])
    await p.ev("const q = document.querySelector('#q'); q.select(); 1"); await p.type("zzqxv")
    p.check("F10 empty state", await p.ev("__vis(document.querySelector('#side .empty'))"))
    await p.shot("i-search-empty.png")
    await p.ev("document.querySelector('#q').blur(); 1")
    for mods, name in ((CTRL, "Ctrl+K"), (META, "Cmd+K")):
        await p.key("k", mods)
        st = await p.ev("[__vis(document.querySelector('.pal')), document.activeElement.id]")
        p.check(f"F10 {name} opens the palette", st == [True, "palq"], st)
        if name == "Ctrl+K":
            a = await p.ev("document.querySelector('#palq').getAttribute('aria-activedescendant')")
            await p.key("ArrowDown"); b = await p.ev("document.querySelector('#palq').getAttribute('aria-activedescendant')")
            p.check("F10 palette arrow keys", a != b, [a, b])
            await hover_audit(p, "palette")
            await p.type("bots"); await p.shot("i-palette.png"); await p.key("Enter")
            st = await p.ev("[S.view, __vis(document.querySelector('.pal'))]")
            p.check("F10 palette runs a command", st == ["bots", False], st)
        else:
            await p.key("Escape")
            p.check("F10 Esc closes the palette", not await p.ev("__vis(document.querySelector('.pal'))"))



# ---------- HIG round (DESIGN-HIG.md C01 to C41): each check names its change id ----------
ALT = 1
CODES.update({",": ("Comma", 188, ","), "s": ("KeyS", 83, "s"), "i": ("KeyI", 73, "i"), "b": ("KeyB", 66, "b"), "z": ("KeyZ", 90, "z"),
              "1": ("Digit1", 49, "1"), "2": ("Digit2", 50, "2"), "3": ("Digit3", 51, "3"), "/": ("Slash", 191, "/"), "F10": ("F10", 121, "")})
SMALL = {"a", "an", "and", "as", "at", "but", "by", "for", "in", "of", "on", "or", "the", "to", "with", "from", "into", "via", "vs"}
LABELS = ("[...document.querySelectorAll('[role=menu] [role^=menuitem]')].map(e => { const c = e.cloneNode(true); "
          "c.querySelectorAll('kbd,.kbd,small,.tag,.mono,.sub,svg').forEach(x => x.remove()); return c.textContent.trim().replace(/\\s+/g, ' '); })")
BF = "getComputedStyle(document.querySelector('#top')).backdropFilter"


async def rclick(p, el):
    xy = await p.xy(el)
    if not xy:
        return False
    await p.move(*xy)
    for ty in ("mousePressed", "mouseReleased"):
        await p.t.call("Input.dispatchMouseEvent", type=ty, x=xy[0], y=xy[1], button="right", buttons=2 if ty == "mousePressed" else 0, clickCount=1)
    await asyncio.sleep(0.2)
    return True


async def hig_checks(p):
    await p.fresh()
    st = await p.ev("[!!document.querySelector('#rail'), document.querySelectorAll('#side .areas [data-act=view]').length, (document.querySelector('#side .areas [aria-current=page]') || {}).dataset?.v]")
    p.check("C03 the rail is gone; the sidebar carries the area switcher", st == [False, 3, "chat"], st)
    st = await p.ev("[document.querySelector('#top .ttl-a')?.textContent === title(thread(S.cur)), !document.querySelector('#top .ttl-s, #top .proj, #top .brn, #main .conv-h'), "
                    "!document.querySelector('#top [data-menu=theme], #top [data-menu=lang]')]")
    p.check("C04 C05 V-F21 window top: the chat title, no area title, pickers or header row, no theme or language menu", st == [True, True, True], st)
    st = await p.ev("[...document.querySelectorAll('#top .ib')].filter(__vis).map(b => { const c = getComputedStyle(b); return __desc(b) + ' ' + c.borderTopWidth; }).filter(x => !x.endsWith(' 0px'))")
    p.check("C04 toolbar symbol buttons are borderless", st == [], st)
    st = await p.ev("[...document.querySelectorAll('#top button, #side button, #menubar button, #right button')].filter(__vis).filter(b => !b.disabled && getComputedStyle(b).cursor !== 'pointer').map(__desc).slice(0, 8)")
    p.check("C10 V-F36 controls use the pointer cursor (FEEDBACK-2 reverses the HIG arrow)", st == [], st)
    st = await p.ev("(() => { const run = getComputedStyle(document.querySelector('#runBtn')).backgroundColor; "
                    "return [run, [...document.querySelectorAll('#top button')].filter(__vis).filter(b => !b.closest('.runsplit') && getComputedStyle(b).backgroundColor === run).map(__desc)]; })()")
    p.check("C13 Run is the only accent-filled toolbar control", st[0] not in ("rgba(0, 0, 0, 0)", "transparent") and st[1] == [], st)

    # C06 menu bar
    n = await p.ev("document.querySelectorAll('#menubar [role=menubar] > .mbt').length")
    p.check("C06 menu bar: Tombolo, File, Edit, View, Chat, Run, Demo, Window, Help", n == 9, n)
    await p.click_el("document.querySelector('#mb-file')")
    a = await p.ev("[__menuOpen(), document.querySelector('#mb-file').getAttribute('aria-expanded')]")
    await p.key("ArrowRight")
    b = await p.ev(f"[__menuOpen(), document.querySelector('#mb-edit').getAttribute('aria-expanded'), {LABELS}]")
    await p.shot("i-hig-menubar.png")
    p.check("C06 a click opens File; ArrowRight moves to Edit", a == [True, "true"] and b[0] is True and b[1] == "true", [a, b[:2]])
    ed = " | ".join(b[2] or [])
    want = await p.ev("['mi_undo', 'mi_redo', 'mi_cut', 'mi_copy', 'mi_paste', 'mi_selectAll'].map(k => t(k))")
    p.check("C33 Edit has Undo, Redo, Cut, Copy, Paste, Select All", all(w in (b[2] or []) for w in want), [want, ed[:300]])
    await p.key("Escape")
    st = await p.ev("[__menuOpen(), document.activeElement.id]")
    p.check("C06 Esc closes the menu and focus returns to its title", st == [False, "mb-edit"], st)
    labels = []
    for m in ("app", "file", "edit", "view", "chat", "run", "demo", "window", "help"):
        await p.click_el(f"document.querySelector('#mb-{m}')")
        got = await p.ev(LABELS) or []
        labels += got
        if m == "help":
            want = await p.ev("[t('mi_help'), t('mi_shortcuts')]")
            p.check("C32 Help menu has Tombolo Help and Keyboard Shortcuts", all(w in got for w in want), got)
        if m == "demo":
            p.check("C05 F3 Demo has the quick language menu", len([x for x in got if any(n in x for n in ("Português", "English", "Español", "中文"))]) >= 4, got[:8])
        if m == "view":
            want = await p.ev("[t('mi_hideInsp'), t('mi_showInsp')]")
            p.check("C05 C16 View has the inspector and the editor themes", any(w in got for w in want) and "Studio Light" in got, got)
        await p.key("Escape")
    if await p.ev("P.lang") == "en":
        bad = sorted({x for x in labels if " · " not in x for w in x.split() if re.fullmatch(r"[a-z][a-z']+", w) and w not in SMALL})
        p.check(f"C41 English menu items use Title Case ({len(labels)} items)", not bad, bad[:12])
    await p.key("/", META | SHIFT)
    st = await p.ev("[S.win, __vis(document.querySelector('#swin'))]")
    p.check("C32 Cmd+? opens the Keyboard Shortcuts window", st == ["keys", True], st)
    await p.key("Escape")

    # C07 C08 shortcuts and the Settings window
    await p.ev("document.querySelector('#chatlist [data-act=thread]').focus(); 1")
    ret = await p.ev("__desc(document.activeElement)")
    await p.key(",", META)
    st = await p.ev("[S.win, __vis(document.querySelector('#swin')), document.querySelector('#swin-t')?.textContent === t('sec_budget'), "
                    "document.documentElement.classList.contains('inactive'), document.activeElement.getAttribute('role')]")
    p.check("C07 C08 Cmd+, opens Settings on Budget with focus in its toolbar; the main window turns inactive", st == ["settings", True, True, True, "tab"], st)
    await p.key("ArrowRight")
    st = await p.ev("[S.spane, document.querySelector('#swin-t')?.textContent === t('sec_models'), document.activeElement.dataset.v]")
    p.check("C08 arrow keys switch panes and the title names the pane", st == ["models", True, "models"], st)
    await p.shot("i-hig-settings.png")
    await p.key("Escape")
    st = await p.ev("[S.win, __desc(document.activeElement), document.documentElement.classList.contains('inactive')]")
    p.check("C08 Esc closes Settings and returns focus", st == [None, ret, False], [st, ret])
    a = await p.ev("!!P.sideOff"); await p.key("s", CTRL | META)
    b = await p.ev("!!P.sideOff"); await p.key("s", CTRL | META)
    c = await p.ev("!!P.sideOff")
    p.check("C07 Ctrl+Cmd+S hides and shows the sidebar", [a, b, c] == [False, True, False], [a, b, c])
    await p.key("b", META)
    p.check("C07 Cmd+B no longer toggles the sidebar", await p.ev("!!P.sideOff") is False)
    a = await p.ev("inspOpen()"); await p.key("i", ALT | META)
    b = await p.ev("inspOpen()"); await p.key("i", ALT | META)
    c = await p.ev("inspOpen()")
    p.check("C07 C16 Opt+Cmd+I hides and shows the inspector", [a, b, c] == [True, False, True], [a, b, c])
    for k, v, ttl in (("2", "agent", "v_agent"), ("3", "bots", "v_bots"), ("1", "chat", "chats")):
        await p.key(k, META)
        want = "title(thread(S.cur))" if v == "chat" else f"t('{ttl}')"
        st = await p.ev(f"[S.view, document.querySelector('#top .ttl-a')?.textContent === {want}]")
        p.check(f"C07 C04 Cmd+{k} opens {v} and the title follows", st == [v, True], st)
    await p.click_el("document.querySelector('#top [data-ui=palette]')")
    st = await p.ev("[__vis(document.querySelector('.pal')), document.activeElement.id]")
    p.check("C14 the toolbar search button opens the palette", st == [True, "palq"], st)
    await p.key("Escape")

    # C09 context menus
    ok = await rclick(p, "document.querySelector('#chatlist [data-act=thread]')")
    st = await p.ev(f"[__menuOpen(), {LABELS}.join(' | ').toLowerCase()]")
    await p.shot("i-hig-ctx.png")
    want = (await p.ev("t('rename')")).lower()
    p.check("C09 right-click on a chat opens Rename, Pin, Archive, Delete", ok and st[0] is True and want in st[1] and st[1].count(" | ") >= 3, st)
    await p.key("Escape")
    p.check("C09 Esc closes the context menu", await p.ev("__menuOpen()") is False)
    await p.ev("document.querySelector('#chatlist [data-act=thread]').focus(); 1")
    await p.key("F10", SHIFT)
    p.check("C09 Shift+F10 opens the menu of the focused chat", await p.ev("__menuOpen()") is True)
    await p.key("Escape")
    for what, sel in (("a message", "[...document.querySelectorAll('#tx .turn')].find(__vis)"), ("a changed file", "[...document.querySelectorAll('[data-act=open][data-path]')].find(__vis)")):
        ok = await rclick(p, sel)
        p.check(f"C09 right-click on {what} opens its menu", ok and await p.ev("__menuOpen()") is True, ok)
        await p.key("Escape")

    # C11 selection and the inactive window
    sel = "document.querySelector('#chatlist [data-act=thread][data-id=\"' + S.cur + '\"]')"
    await p.ev(f"{sel}.focus(); 1")
    a = await p.ev(f"getComputedStyle({sel}).backgroundColor")
    await p.ev("document.activeElement.blur(); 1")
    b = await p.ev(f"[getComputedStyle({sel}).backgroundColor, {sel}.getAttribute('aria-current')]")
    p.check("C11 the selected chat is accent-tinted while the list has focus, neutral otherwise", a != b[0], [a, b])
    await p.ev("window.dispatchEvent(new Event('blur')); 1"); await asyncio.sleep(0.1)
    a = await p.ev(f"[document.documentElement.classList.contains('inactive'), {BF}]")
    await p.shot("i-hig-inactive.png")
    await p.ev("window.dispatchEvent(new Event('focus')); 1"); await asyncio.sleep(0.1)
    b = await p.ev("document.documentElement.classList.contains('inactive')")
    p.check("C11 blur makes the window inactive with opaque chrome; focus restores it", a == [True, "none"] and b is False, [a, b])

    # C12 undo
    st = await p.ev("(() => { const th = S.threads.find(x => !x.archived); const was = !!th.pinned; chatAction(th.id, 'pin'); return [th.id, was, !!th.pinned]; })()")
    await p.ev("document.activeElement && document.activeElement.blur(); 1"); await p.key("z", META)
    b = await p.ev(f"!!S.threads.find(x => x.id === {json.dumps(st[0])}).pinned")
    p.check("C12 Cmd+Z undoes Pin", st[1] != st[2] and b == st[1], [st, b])
    st = await p.ev("(() => { const f = document.querySelector('[data-act=open][data-path][data-t]'); if (!f) return null; const tid = f.dataset.t, pth = f.dataset.path; "
                    "mark(tid, [pth], 'reverted'); return [tid, pth, fileState(tid, pth), !!document.querySelector('.toast button')]; })()")
    await p.ev("document.activeElement && document.activeElement.blur(); 1"); await p.key("z", META)
    b = await p.ev(f"fileState({json.dumps(st[0]) if st else 'null'}, {json.dumps(st[1]) if st else 'null'})") if st else None
    p.check("C12 Revert shows an Undo toast and Cmd+Z restores the file", bool(st) and st[2] == "reverted" and st[3] and b != "reverted", [st, b])

    # C01 C02 C18 appearance, material, frame
    await p.t.call("Emulation.setEmulatedMedia", features=[{"name": "prefers-color-scheme", "value": "dark"}])
    await p.fresh(prefs={"theme": "auto", "appearance": "system", "frame": "system"})
    st = await p.ev(f"[document.documentElement.dataset.appearance, document.documentElement.dataset.theme, {BF} !== 'none']")
    await p.shot("i-hig-system-dark.png")
    p.check("C01 C18 system dark: dark chrome, the auto theme follows, the chrome is translucent", st == ["dark", "studio-dark", True], st)
    await p.t.call("Emulation.setEmulatedMedia", features=[{"name": "prefers-color-scheme", "value": "light"}])
    await asyncio.sleep(0.3)
    st = await p.ev("[document.documentElement.dataset.appearance, document.documentElement.dataset.theme]")
    p.check("C01 the appearance follows a live system change", st == ["light", "studio-light"], st)
    for feat, val, name in (("prefers-reduced-transparency", "reduce", "Reduce Transparency"), ("prefers-contrast", "more", "Increase Contrast")):
        try:
            await p.t.call("Emulation.setEmulatedMedia", features=[{"name": feat, "value": val}])
            await p.fresh(prefs={"frame": "system"})
            p.check(f"C02 {name} makes the chrome opaque", await p.ev(BF) == "none", await p.ev(BF))
        except Exception as e:
            p.check(f"C02 {name} emulation", False, repr(e)[:200])
    await p.t.call("Emulation.setEmulatedMedia", features=[{"name": "prefers-color-scheme", "value": ""}, {"name": "prefers-reduced-transparency", "value": ""}, {"name": "prefers-contrast", "value": ""}])
    await p.fresh(prefs={"material": "opaque", "frame": "system"})
    p.check("C02 Settings > Material > Opaque removes the blur", await p.ev(BF) == "none", await p.ev(BF))
    await p.fresh()
    st = await p.ev(f"[document.documentElement.dataset.frame, {BF}]")
    p.check("C01 V-F17 the default window frame is 'Theme colours' (deep, flat, no blur); System material is a setting", st == ["theme", "none"], st)
    await p.fresh()


async def main():
    port, prof = free_port(), tempfile.mkdtemp(prefix="cdp-", dir=os.environ.get("TMPDIR"))
    chrome = subprocess.Popen(["google-chrome-stable", "--headless=new", f"--remote-debugging-port={port}", f"--user-data-dir={prof}",
                               "--no-first-run", "--no-default-browser-check", "--disable-gpu", "--hide-scrollbars", "--force-color-profile=srgb",
                               "--font-render-hinting=none", "--allow-file-access-from-files", "about:blank"],
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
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
            await tab.call("Emulation.setDeviceMetricsOverride", width=1440, height=900, deviceScaleFactor=1, mobile=False)
            await tab.load(lambda: tab.call("Page.navigate", url=opt["--url"]))
            p = Pg(tab)
            try:
                await checks(p)
                await hig_checks(p)
                await v_checks(p)
            except Exception as e:  # a broken step is a failed check, not a crash without a report
                p.check("run completed", False, repr(e)[:400])
            p.check("no console errors", not tab.console, tab.console[:10])
            rd.cancel()
    finally:
        chrome.terminate()
        try:
            chrome.wait(5)
        except Exception:
            chrome.kill()
        shutil.rmtree(prof, ignore_errors=True)
    (OUT / "interact.json").write_text(json.dumps(p.res, ensure_ascii=False, indent=1))
    bad = [r["check"] for r in p.res if not r["ok"]]
    print(f"{len(p.res) - len(bad)}/{len(p.res)} checks pass")
    sys.exit(1 if bad else 0)


from interact_v import v_checks  # noqa: E402  (stage V checks)

asyncio.run(main())
