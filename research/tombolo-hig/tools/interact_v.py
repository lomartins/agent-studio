"""Stage V interaction and style checks (FEEDBACK-2, F14 to F40). Imported by interact.py.

Each F that involves an interaction or a measurable style rule gets its own check, named "V Fnn ...".
"""
import asyncio
import json
import re

# visible elements, skipping the emulated device screens and phone shots, which keep their own look
VIS = r"""window.__vis = el => { if (!el || el.closest('.dev,.frame,.shot,.sr')) return false;
  const r = el.getBoundingClientRect(); if (r.width < 2 || r.height < 2 || r.bottom < 0 || r.top > innerHeight) return false;
  for (let e = el; e; e = e.parentElement) { const c = getComputedStyle(e); if (c.display === 'none' || c.visibility === 'hidden' || +c.opacity === 0) return false; }
  return true; }; 1"""
FLOAT = ".menu,.pop,.pal,.qd,.toast,#tip,.swin,dialog,.btw-pane"


DEF = {"rightOff": True}  # the real defaults (interact.py opens the inspector for the older checks)


async def s1(p):
    await p.fresh(prefs=DEF)
    await p.ev(VIS)
    # F14 typeface: chosen faces, self-hosted, loaded; replies in the reading face
    st = await p.ev("""(async () => { await document.fonts.ready;
      const fam = s => (getComputedStyle(document.querySelector(s) || document.body).fontFamily.split(',')[0] || '').replace(/"/g, '');
      return [[...document.fonts].filter(f => f.status === 'loaded').map(f => f.family).sort().join('|'),
              fam('body'), fam('.turn.a>p'), fam('code')]; })()""")
    p.check("V F14 Instrument Sans, Literata and JetBrains Mono are embedded and loaded; UI sans, replies serif, code mono",
            st == ["Instrument Sans|JetBrains Mono|Literata", "Instrument Sans", "Literata", "JetBrains Mono"], st)
    # F15 radii: nothing above 10 px except real pills and round dots
    st = await p.ev("""[...document.querySelectorAll('body *')].filter(__vis).filter(e => {
        const c = getComputedStyle(e), r = parseFloat(c.borderTopLeftRadius) || 0, h = e.getBoundingClientRect().height;
        return r > 10 && r < h / 2 - 0.5; }).map(e => e.className.toString().slice(0, 30) + ':' + getComputedStyle(e).borderTopLeftRadius).slice(0, 12)""")
    p.check("V F15 no visible container or control has a radius above 10 px (pills and dots excepted)", st == [], st)
    # F16 shadows: only floating layers cast one
    st = await p.ev(f"""[...document.querySelectorAll('body *')].filter(__vis).filter(e => {{
        const bs = getComputedStyle(e).boxShadow; if (!bs || bs === 'none' || e.closest('{FLOAT}')) return false;
        return bs.split(/,(?![^()]*\\))/).some(s => {{ if (/inset/.test(s)) return false; const n = s.replace(/rgba?\\([^)]*\\)/, '').trim().split(/\\s+/).map(parseFloat); return (n[2] || 0) > 0; }}); }})
        .map(e => e.className.toString().slice(0, 30)).slice(0, 12)""")
    p.check("V F16 no container casts a blurred shadow; only menus, popovers, dialogs and tooltips float", st == [], st)
    # F17 deep dark grounds (relative luminance) in the default dark theme and a third-party one
    for th in ("studio-dark", "tokyo-night"):
        await p.fresh(prefs={**DEF, "theme": th})
        st = await p.ev("""(() => { const cs = getComputedStyle(document.documentElement), L = k => { const h = cs.getPropertyValue(k).trim().slice(1);
            const m = [0, 2, 4].map(i => parseInt(h.slice(i, i + 2), 16) / 255).map(c => c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4);
            return +(0.2126 * m[0] + 0.7152 * m[1] + 0.0722 * m[2]).toFixed(4); };
            return [L('--side'), L('--bg'), getComputedStyle(document.querySelector('#side')).backgroundColor]; })()""")
        p.check(f"V F17 {th}: deep grounds (sidebar luminance under 0.01, canvas under 0.02)", st and st[0] < 0.01 and st[1] < 0.02, st)
    await p.fresh(prefs=DEF)
    await p.ev(VIS)
    # F18 inner padding: key badges sit inside their field with room on every side
    st = await p.ev("""[...document.querySelectorAll('.kbd, kbd')].filter(__vis).map(k => { const f = k.parentElement.closest('.cmdk,.search,.ffind,.btn,.pal-o,.chip') ; if (!f) return null;
        const a = k.getBoundingClientRect(), b = f.getBoundingClientRect(), c = getComputedStyle(k);
        return Math.min(a.top - b.top, b.bottom - a.bottom, b.right - a.right) >= 4 && parseFloat(c.paddingLeft) >= 4 && a.height >= 18 ? 'ok' : (f.className + ' ' + [a.top - b.top, b.bottom - a.bottom, b.right - a.right].map(Math.round)); }).filter(x => x && x !== 'ok')""")
    p.check("V F18 every key badge has 4 px of padding and sits at least 4 px inside its field", st == [], st)
    # F36 cursor: pointer on what is clickable, text in fields, default elsewhere
    st = await p.ev("""(() => { const bad = []; const clk = 'button,a[href],summary,select,[role=button],[role=tab],[role=menuitem],[role=menuitemradio],[role=switch],[role=option],[data-act],label[for]';
        for (const e of document.querySelectorAll(clk)) { if (!__vis(e)) continue; const want = (e.disabled || e.getAttribute('aria-disabled') === 'true') ? 'default' : 'pointer';
          const c = getComputedStyle(e).cursor; if (c !== want) bad.push((e.id || e.className.toString().slice(0, 24) || e.tagName) + ':' + c); }
        for (const e of document.querySelectorAll('input[type=text],input[type=search],input:not([type]),textarea')) if (__vis(e) && getComputedStyle(e).cursor !== 'text') bad.push('field ' + (e.id || e.className) + ':' + getComputedStyle(e).cursor);
        for (const s of ['body', '#main', '#side']) { const c = getComputedStyle(document.querySelector(s)).cursor; if (c !== 'auto' && c !== 'default') bad.push(s + ':' + c); }
        return bad.slice(0, 12); })()""")
    p.check("V F36 the pointer cursor is on every visible clickable, the text cursor in fields, the arrow elsewhere", st == [], st)


async def s2(p):
    await p.fresh(prefs={"rightOff": True})
    await p.ev(VIS)
    # F21 one window top row; the chat title beside the traffic lights; no header row below
    st = await p.ev("""(() => { const top = document.querySelector('#top'), r = top.getBoundingClientRect(), l = top.querySelector('.lights').getBoundingClientRect(), a = top.querySelector('.ttl-a').getBoundingClientRect();
        return [Math.round(r.height), top.querySelector('.ttl-a').textContent === title(thread(S.cur)), Math.abs(Math.round(a.left - document.querySelector('#main').getBoundingClientRect().left)) <= 16,
                !!document.querySelector('#main .conv-h'), [...top.querySelectorAll('button')].filter(__vis).length]; })()""")
    p.check("V F21 one 40 px window top: the chat title at the head of the chat column (Claude desktop), no header row below, at most 6 buttons",
            st[0] == 40 and st[1] and st[2] and not st[3] and st[4] <= 6, st)
    await p.click_el("document.querySelector('#sideToggle')")
    st = await p.ev("Math.round(document.querySelector('#top .ttl-a').getBoundingClientRect().left - document.querySelector('#top .lights').getBoundingClientRect().right)")
    p.check("V F21 with the sidebar hidden the title sits beside the traffic lights", 0 < st <= 64, st)
    await p.click_el("document.querySelector('#sideToggle')")
    ok = await p.click_el("document.querySelector('#top .ttl-a')")
    st = await p.ev("[document.querySelector('#top .ttl-a').getAttribute('aria-expanded'), __vis(document.querySelector('#menu[role=menu]'))]")
    p.check("V F21 the title opens the chat menu", bool(ok) and st == ["true", True], st)
    await p.key("Escape")
    st = await p.ev("[__vis(document.querySelector('#top #runBtn')), document.querySelector('#runBtn').getAttribute('aria-keyshortcuts')]")
    p.check("V F21 Run stays in the window top, one click away and on Cmd+R", st == [True, "Meta+R"], st)
    # F22 the chat takes the free space: narrow sidebar, inspector resting as a rail, centred column
    st = await p.ev("""[Math.round(document.querySelector('#side').getBoundingClientRect().width), Math.round(document.querySelector('#right').getBoundingClientRect().width),
        [...document.querySelectorAll('#right .rrail [data-act=rtab]')].filter(__vis).length, Math.round(document.querySelector('#tx .tx-in').getBoundingClientRect().width),
        Math.round(document.querySelector('#main').getBoundingClientRect().width)]""")
    p.check("V F22 at 1440: sidebar 248, inspector a 32 px rail of 5 labels, chat column at most 760 in a main area of 1150 or more",
            st[0] == 248 and st[1] == 32 and st[2] == 5 and st[3] <= 760 and st[4] >= 1150, st)
    await p.click_el("document.querySelector('#right .rrail [data-v=tasks]')")
    st = await p.ev("[inspOpen(), S.rtab, Math.round(document.querySelector('#right').getBoundingClientRect().width), document.activeElement.id]")
    p.check("V F22 a rail label opens the inspector on its tab, at 400 px, with focus on the tab (the file tree opens at 320, F34)", st == [True, "tasks", 400, "rt-tasks"], st)
    # F26 cost without budget clutter
    await p.fresh(prefs={"rightOff": True})
    await p.ev(VIS)
    st = await p.ev("""[!!document.querySelector('#main [data-sec=budget], #main .sbtn[data-act=settings]'), document.querySelector('#costBtn')?.innerText || '',
        usd(threadSpend(thread(S.cur))), usd(P.dayLimit, 0), __vis(document.querySelector('#status #costBtn'))]""")
    p.check("V F26 no Budget control in the composer or transcript; the status line shows this chat and today against the limit",
            not st[0] and st[2] in st[1] and st[3] in st[1] and st[4], st)
    await p.click_el("document.querySelector('#costBtn')")
    st = await p.ev("""[__vis(document.querySelector('#costpop')), document.querySelector('#costBtn').getAttribute('aria-expanded'),
        [...document.querySelectorAll('#costpop dt.sub')].length, !!document.querySelector('#costpop [data-sec=budget]'), (document.querySelector('#costpop').innerText.match(/\\d+%/) || [''])[0]]""")
    p.check("V F26 the cost opens a popover: per-model split, rounds, the limit in percent and a way to change it",
            st[0] is True and st[1] == "true" and st[2] >= 1 and st[3] and st[4] != "", st)
    today = await p.ev("S.threads.reduce((a, x) => a + (threadSpend(x) || 0), 0)")
    await p.fresh(prefs={"rightOff": True, "dayLimit": round(today / 0.85, 2)})
    st = await p.ev("[document.querySelector('#costBtn').classList.contains('warn'), !!document.querySelector('#costBtn svg'), document.querySelector('#costBtn .warn-t')?.textContent || '']")
    p.check("V F26 at 80 percent of the daily limit a quiet warning (icon and text) joins the cost", st[0] and st[1] and "%" in st[2], st)
    # F19 plausible numbers: context shown as used over a real window
    st = await p.ev("[document.querySelector('#status .ctxm').innerText.replace(/\\s+/g, ' '), MODELS.filter(m => m.g === 'api').map(m => ctxMax(m.id))]")
    p.check("V F19 context reads used over a real window (1M or 500k) and every API model has one",
            bool(re.search(r"\d+(\.\d+)?k / (1M|500k)", st[0])) and all(x in (1000, 500) for x in st[1]), st)


TOK = r"""window.__tok = n => { const i = document.createElement('i'); i.style.color = 'var(' + n + ')'; document.querySelector('#main').appendChild(i);
  const c = getComputedStyle(i).color; i.remove(); return c; }; 1"""


async def s3(p):
    await p.fresh(prefs=DEF)
    await p.ev(VIS); await p.ev(TOK)
    # F24 the user bubble
    st = await p.ev("""(() => { const col = document.querySelector('#tx .tx-in').getBoundingClientRect(), u = [...document.querySelectorAll('#tx .turn.u .ub')];
        const b = u.find(x => x.innerText.length < 80) || u[0], r = b.getBoundingClientRect(), cs = getComputedStyle(b), ut = getComputedStyle(b.querySelector('.ut'));
        return [u.length, Math.round(col.right - r.right), Math.round(r.left - col.left), cs.backgroundColor === __tok('--bubble'), cs.borderTopWidth,
                parseFloat(cs.borderTopLeftRadius), ['left', 'start'].includes(ut.textAlign), !!document.querySelector('#tx .turn.u .pm, #tx .turn.u img, #tx .turn.u .av')]; })()""")
    p.check("V F24 user turns are bubbles at the right of the chat column, sized to the text, text left-aligned, bubble colour, no border, prompt mark or avatar",
            st[0] >= 1 and abs(st[1]) <= 1 and st[2] >= 48 and st[3] and st[4] == "0px" and st[5] <= 10 and st[6] and not st[7], st)
    # F23 quiet activity
    st = await p.ev("""(() => { const s = [...document.querySelectorAll('#tx .acts .act > summary')];
        return [s.length, s.every(x => !x.parentElement.open), s.every(x => x.getBoundingClientRect().height <= 36), s.every(x => getComputedStyle(x).color === __tok('--ink-2')),
                s.map(x => x.innerText.trim()).filter(x => !['actRead', 'actSearch', 'actEdit', 'actRun'].some(k => x === t(k + '1') || x.startsWith(t(k + 'N', {n: '~'}).split('~')[0]))), [...document.querySelectorAll('#tx .tool')].filter(x => !x.closest('.act')).length]; })()""")
    p.check("V F23 activity is one muted line per group (Read, Searched, Edited, Ran), collapsed, and no loose tool row remains",
            st[0] >= 1 and st[1] and st[2] and st[3] and not st[4] and st[5] == 0, st)
    ok = await p.click_el("document.querySelector('#tx .acts .act > summary')")
    st = await p.ev("[...document.querySelectorAll('#tx .acts .act[open] .tool')].filter(__vis).length")
    p.check("V F23 a click opens a group to its calls", bool(ok) and st >= 1, st)
    await p.fresh(prefs={**DEF, "reasoning": "collapsed"})
    tid = await p.ev("(S.threads.find(th => th.turns.some(x => x.reason)) || {}).id")
    await p.click_el(f"document.querySelector('#chatlist [data-act=thread][data-id={tid}]')")
    st = await p.ev("[...document.querySelectorAll('#tx details.reason > summary')].map(x => [x.innerText.trim(), x.parentElement.open, Math.round(x.getBoundingClientRect().height)])")
    pre = await p.ev("t('reasonSum', {s: '~', tok: '~'}).split('~')[0]")
    p.check("V F23 reasoning, when shown, is one collapsed line: Thought for N s", bool(st) and all(x[0].startswith(pre) and not x[1] and x[2] <= 36 for x in st), st)
    # F25 few containers
    await p.fresh(prefs=DEF)
    await p.ev(VIS); await p.ev(TOK)
    st = await p.ev("""(() => { const bg = __tok('--bg');
        return [...document.querySelectorAll('#tx *')].filter(e => { const r = e.getBoundingClientRect(), c = getComputedStyle(e).backgroundColor;
          return r.width >= 120 && r.height >= 40 && e.checkVisibility() && c !== 'rgba(0, 0, 0, 0)' && c !== bg && !e.closest('.ub, .shotc, .card.chg, .card.ap, .card.runcard:not(.runcard-b), pre, code, .dev, .shot'); })
          .map(e => e.tagName + '.' + e.className).slice(0, 8); })()""")
    p.check("V F25 the default transcript has no tinted container besides the bubble, file and screenshot cards, code and a running build", st == [], st)
    st = await p.ev("[document.querySelectorAll('#tx .runl').length, document.querySelectorAll('#tx .runl .act[open]').length, document.querySelectorAll('#tx .runl .shotc').length, document.querySelectorAll('#tx section.runcard').length]")
    p.check("V F25 a finished run is one quiet line plus its screenshot cards, with no run container", st[0] >= 1 and st[1] == 0 and st[2] >= 1 and st[3] == 0, st)
    ok = await p.click_el("[...document.querySelectorAll('#tx .runl .shotc')].pop()")
    st = await p.ev("[inspOpen(), S.rtab, Math.round(document.querySelector('#right').getBoundingClientRect().width)]")
    p.check("V F25 a screenshot card opens the Device tab", bool(ok) and st[:2] == [True, "device"] and st[2] >= 320, st)
    # F20 the essentials only
    await p.fresh(prefs=DEF)
    await p.ev(VIS)
    st = await p.ev("""[!!document.querySelector('#envelope'), !!document.querySelector('.composer .hint'), [...document.querySelectorAll('.composer .lbl')].length,
        document.querySelectorAll('#chatlist .chat .when, #chatlist .chat .mdl, #chatlist .chat .cst').length,
        [...document.querySelectorAll('#chatlist .chat .sub .badge')].map(b => b.classList[1]).filter(s => !ATTN.includes(s)),
        [...document.querySelectorAll('#chatlist .chat')].every(b => (b.dataset.tip || '').includes(' · '))]""")
    p.check("V F20 no estimate box, labels or key hints in the composer; chat rows show the title and a status only when it needs you, the rest in the tooltip",
            st == [False, False, 0, 0, [], True], st)
    foot = "[...document.querySelectorAll('#tx .turn.a .tfoot .foot')].pop()"
    o0 = await p.ev(f"getComputedStyle({foot}).opacity")
    xy = await p.xy(foot)
    await p.move(*xy); await asyncio.sleep(0.4)
    o1 = await p.ev(f"getComputedStyle({foot}).opacity")
    p.check("V F20 a turn's model, time and cost show on hover, not by default", o0 == "0" and o1 == "1", [o0, o1])
    await p.move(4, 400)


async def s4(p):
    await p.fresh(prefs=DEF)
    await p.ev(VIS)
    snap = "[document.querySelector('#side').innerText.slice(0, 300), document.querySelector('#main').innerText.slice(0, 300), document.querySelector('#right').checkVisibility(), !!document.querySelector('#inspToggle')]"
    a = await p.ev(snap)
    await p.click_el("document.querySelector('#side [data-act=view][data-v=agent]')")
    b = await p.ev(snap)
    await p.click_el("document.querySelector('#side [data-act=view][data-v=bots]')")
    c = await p.ev(snap)
    p.check("V F32 Chats, Agent and Bots each change the sidebar and the center; the project inspector leaves Agent and Bots",
            len({a[0], b[0], c[0]}) == 3 and len({a[1], b[1], c[1]}) == 3 and a[2] and a[3] and not b[2] and not b[3] and not c[2] and not c[3], [x[2:] for x in (a, b, c)])
    await p.click_el("document.querySelector('#side [data-act=view][data-v=agent]')")
    st = []
    for v in ["skills", "mcp"]:
        await p.click_el(f"document.querySelector('#side [data-act=atab][data-v={v}]')")
        st.append(await p.ev(f"[document.querySelector('#main h1').textContent === t('at_{v}'), document.querySelector('#side [data-act=atab][aria-current=true]').dataset.v]"))
    p.check("V F32 the Agent sidebar lists its sections and the center shows the chosen one", st == [[True, "skills"], [True, "mcp"]], st)
    # F33 faces, own chats, soul.md, scheduled jobs
    await p.click_el("document.querySelector('#side [data-act=view][data-v=bots]')")
    st = await p.ev("(f => [f.length, new Set(f.map(x => getComputedStyle(x).backgroundColor)).size, f.every(x => x.querySelector('use[href=\"#brand-mascot\"]'))])([...document.querySelectorAll('#side [data-ui=bot] .face')])")
    p.check("V F33 every bot has a face: the brand mark on its own colour", st[0] >= 4 and st[1] == st[0] and st[2], st)
    ids = await p.ev("[...document.querySelectorAll('#bpane [data-act=thread]')].map(x => x.dataset.id)")
    await p.click_el("document.querySelector('#side [data-act=view][data-v=chat]')")
    inchats = await p.ev(f"{json.dumps(ids)}.filter(id => document.querySelector('#chatlist [data-id=\"' + id + '\"]'))")
    p.check("V F33 a bot has its own chats, kept out of the Chats list", len(ids) >= 1 and inchats == [], [ids, inchats])
    await p.click_el("document.querySelector('#side [data-act=view][data-v=bots]')")
    await p.click_el("document.querySelector('#bpane [data-act=thread]')")
    st = await p.ev("[S.view, !!document.querySelector('#side [data-ui=bot][aria-current=true]'), document.querySelectorAll('#tx .turn').length]")
    p.check("V F33 a bot chat opens in the center while the sidebar keeps the bots", st[0] == "bots" and st[1] and st[2] >= 2, st)
    await p.click_el("document.querySelector('#side [data-ui=bot][aria-current=true]')")
    await p.click_el("document.querySelector('#main [data-ui=btab][data-v=soul]')")
    st0 = await p.ev("[document.querySelectorAll('#bpane .soul h3').length === 2, document.querySelectorAll('#bpane .soul li').length]")
    await p.click_el("document.querySelector('#bpane [data-ui=souledit]')")
    ok = await p.ev("(ta => { if (!ta) return false; ta.value += '\\n- Answer in two sentences at most.'; return document.activeElement === ta; })(document.querySelector('#soulTa'))")
    await p.click_el("document.querySelector('#bpane [data-ui=soulsave]')")
    st1 = await p.ev("[!!document.querySelector('#soulTa'), [...document.querySelectorAll('#bpane .soul li')].some(li => li.textContent === 'Answer in two sentences at most.')]")
    p.check("V F33 soul.md: view, edit and save", st0[0] and st0[1] >= 3 and ok and st1 == [False, True], [st0, ok, st1])
    await p.click_el("document.querySelector('#main [data-ui=btab][data-v=jobs]')")
    n0 = await p.ev("[document.querySelectorAll('#bpane .job').length, [...document.querySelectorAll('#bpane .job .next')].every(x => x.textContent.startsWith(t('jobNext', {w: ''}).trim()))]")
    await p.click_el("document.querySelector('#bpane [data-ui=jobnew]')")
    await p.click_el("document.querySelector('#jobForm [type=submit]')")
    err = await p.ev("[!document.querySelector('#jobErr').hidden, document.activeElement.id]")
    await p.ev("(document.querySelector('#jobWhat').value = 'Run the UI tests on both devices', document.querySelector('#jobFreq').value = 'weekdays', 1)")
    await p.click_el("document.querySelector('#jobForm [type=submit]')")
    n1 = await p.ev("(r => [document.querySelectorAll('#bpane .job').length, r.includes(t('jobNext', {w: ''}).trim()), r.includes(t('freq_weekdays'))])([...document.querySelectorAll('#bpane .job')].pop().innerText)")
    p.check("V F33 scheduled jobs: a list with the next run, and New job checks its input and adds a row",
            n0[0] >= 1 and n0[1] and err == [True, "jobWhat"] and n1 == [n0[0] + 1, True, True], [n0, err, n1])
    await p.shot("v-bots.png")
    # F34 the tree
    await p.click_el("document.querySelector('#side [data-act=view][data-v=chat]')")
    await p.click_el("document.querySelector('#right [data-act=rtab][data-v=files]')")
    await asyncio.sleep(0.3)
    st0 = await p.ev("""(d => [d.length, d.every(x => x.querySelector('svg.fold')), !document.querySelector('#rpane .tree svg.chev'),
        Math.max(...[...document.querySelectorAll('#rpane .tree button')].map(x => Math.round(x.getBoundingClientRect().height))), Math.round(document.querySelector('#right').getBoundingClientRect().width)])([...document.querySelectorAll('#rpane .tree .tdir')])""")
    if not await p.ev("!!document.querySelector('#rpane .tree .tdir[aria-expanded=true]')"):
        await p.click_el("document.querySelector('#rpane .tree .tdir')")
    st1 = await p.ev("""(d => [!!d.querySelector('svg.fold.open'), Math.round(d.nextElementSibling.querySelector('button').getBoundingClientRect().left - d.getBoundingClientRect().left)])(document.querySelector('#rpane .tree .tdir[aria-expanded=true]'))""")
    p.check("V F34 the file tree shows closed and open folders instead of chevrons, 28 px rows, 12 px per level, at the inspector's narrow width",
            st0[0] >= 1 and st0[1] and st0[2] and st0[3] <= 28 and st0[4] <= 320 and st1[0] and 8 <= st1[1] <= 16, [st0, st1])

    # REVIEW-1 D7 and the preview notes (b), (c)
    await p.fresh(prefs=DEF)
    d7 = await p.ev("""(() => { const tx = document.querySelector('#tx'), R = tx.getBoundingClientRect(), kids = [...tx.querySelectorAll('.tx-in > *')];
      const cut = kids.filter(k => { const r = k.getBoundingClientRect(); return r.top < R.top - 1 && r.bottom > R.top + 1; }).length, cs = getComputedStyle(tx);
      const last = kids.filter(k => k.classList.contains('turn')).pop();
      return [cut, Math.round(last.getBoundingClientRect().top - R.top), tx.classList.contains('scrolled'), /gradient/.test(cs.maskImage || cs.webkitMaskImage || '')]; })()""")
    p.check("V D7 a chat opens with its last turn at the top, no block cut by the top edge, and the transcript fades into the composer",
            d7[0] == 0 and 16 <= d7[1] <= 32 and not d7[2] and d7[3], d7)
    gap = await p.ev("""(() => { const a = [...document.querySelectorAll('#tx .tx-in > .turn')], u = a.find(x => x.classList.contains('u') && x.querySelector('.ckpt'));
      const g1 = u ? Math.round(u.querySelector('.ckpt').getBoundingClientRect().top - u.querySelector('.ub').getBoundingClientRect().bottom) : null;
      return [g1, [...new Set(a.slice(1).map((x, i) => Math.round(x.getBoundingClientRect().top - a[i].getBoundingClientRect().bottom)))]]; })()""")
    p.check("V F23 even rhythm: the hover footer adds no space; bubble to checkpoint at most 12 px, turn to turn 24 px",
            (gap[0] is None or gap[0] <= 12) and gap[1] == [24], gap)


async def s5(p):
    """F31: Changes as a pull request review; line, range and marked-text comments go into the composer."""
    await p.fresh(prefs=DEF)
    await p.click_el("document.querySelector('#tx [data-act=review]')")
    a = await p.ev("[document.querySelector('#app').classList.contains('rev'), Math.round(document.querySelector('#right').getBoundingClientRect().width), document.querySelectorAll('#rpane .rfile').length,"
                   " document.querySelectorAll('#rpane .rev-list li').length, document.querySelectorAll('#rpane .rdiff .rl .rg span').length > 1, document.querySelectorAll('#rpane .rgap').length, Math.round(document.querySelector('#main').getBoundingClientRect().width), Math.round(document.querySelector('#rpane .rdiff .rl').getBoundingClientRect().height)]")
    p.check("V F31 Review the changes opens a pull request style review beside the chat: the file list, then each diff with old and new line numbers, unchanged runs folded",
            a[0] and a[1] >= 560 and a[2] >= 1 and a[2] == a[3] and a[4] and a[5] >= 1 and a[6] >= 480 and a[7] >= 16, a)
    w = "[document.querySelector('#app').classList.contains('rev'), Math.round(document.querySelector('#right').getBoundingClientRect().width), document.activeElement.dataset.rv]"
    await p.click_el("document.querySelector('#rpane [data-rv=wide]')")
    w1 = await p.ev(w)
    await p.click_el("document.querySelector('#rpane [data-rv=wide]')")
    w2 = await p.ev(w)
    p.check("V F31 the review can go back to the inspector width and widen again", not w1[0] and w1[1] <= 420 and w1[2] == "wide" and w2[0] and w2[1] >= 560, [w1, w2])
    g = "[...document.querySelectorAll('#rpane .rdiff .rl.a .rg')][0]"
    i0 = int(await p.ev(g + ".dataset.i"))
    await p.click_el(g)
    xy = await p.xy(f"document.querySelector('#rpane .rl.on').closest('.rdiff').querySelector('.rg[data-i=\"{i0 + 2}\"]')")
    await p.move(*xy)
    for t in ("mousePressed", "mouseReleased"):
        await p.t.call("Input.dispatchMouseEvent", type=t, x=xy[0], y=xy[1], button="left", buttons=1 if t == "mousePressed" else 0, clickCount=1, modifiers=8)
    await asyncio.sleep(0.25)
    b = await p.ev("[document.querySelectorAll('#rpane .rl.on').length, document.activeElement.id, (document.querySelector('#rpane .rcom label') || {}).textContent]")
    await p.type("Why this change?")
    await p.click_el("document.querySelector('#rpane [data-rv=add]')")
    c = await p.ev("[S.quotes.length, document.querySelectorAll('.composer .quote').length, (document.querySelector('.composer .quote .qf') || {}).textContent, document.activeElement.id, !document.querySelector('#revTa')]")
    p.check("V F31 a click on a line number takes that line and Shift-click a range; the comment goes into the composer as a quoted reference",
            b[0] == 3 and b[1] == "revTa" and len([w for w in (b[2] or "").replace(",", " ").split() if w.isdigit()]) >= 2 and c[0] == 1 and c[1] == 1 and c[3] == "input" and c[4], [b, c])
    await p.click_el("document.querySelector('#sendBtn')")
    await asyncio.sleep(2.5)
    d = await p.ev("(() => { const u = [...document.querySelectorAll('#tx .turn.u')].pop(), a = [...document.querySelectorAll('#tx .turn.a')].pop(), f = u.querySelector('.uq figcaption b');"
                   " return [!!f, f ? a.innerText.includes(f.textContent) : false, !!u.querySelector('.uq pre'), S.quotes.length]; })()")
    p.check("V F31 the quoted lines ride with the message, and the agent answers about them", d[0] and d[1] and d[2] and d[3] == 0, d)
    await p.drag("[...document.querySelectorAll('#rpane .rdiff .rc')].find(x => x.textContent.trim().length > 16)", 120)
    await asyncio.sleep(0.15)
    n0 = await p.ev("S.quotes.length")
    e1 = await p.ev("!!document.querySelector('#revq')")
    await p.click_el("document.querySelector('#revq')")
    e = await p.ev("[S.quotes.length, document.querySelectorAll('.composer .quote').length]")
    p.check("V F31 text marked in a diff can be quoted in the chat", e1 and e[0] == n0 + 1 and e[1] == e[0], [n0, e1, e])
    await p.click_el("document.querySelector('#rpane [data-rv=mode][data-v=split]')")
    f1 = await p.ev("[document.querySelectorAll('#rpane .rdiff.rd-split').length, document.querySelector('#rpane .rdiff.rd-split .rl2 .h .rg').getBoundingClientRect().height >= 16, P.diffSplit]")
    await p.click_el("document.querySelector('#rpane .rview input')")
    f2 = await p.ev("[document.querySelectorAll('#rpane .rfile.viewed').length, !document.querySelector('#rpane .rfile.viewed .rdiff'), document.querySelector('#revCount').textContent, document.querySelectorAll('#rpane .rev-list .seen').length]")
    await p.click_el("document.querySelector('#rpane [data-rv=mode][data-v=uni]')")
    p.check("V F31 unified or split diff; Viewed folds a file and counts it", f1[0] >= 1 and f1[1] and f1[2] and f2[0] == 1 and f2[1] and f2[2].startswith("1") and f2[3] == 1, [f1, f2])
    await p.ev("document.querySelector('#rpane .rdiff .rg[tabindex=\"0\"]').focus(); 1")
    k0 = await p.ev("document.activeElement.dataset.i")
    await p.key("ArrowDown")
    k1 = await p.ev("document.activeElement.dataset.i")
    await p.key("Enter")
    k2 = await p.ev("[document.activeElement.id, document.querySelectorAll('#rpane .rl.on').length]")
    await p.key("Escape")
    k3 = await p.ev("[!document.querySelector('#revTa'), document.querySelector('#app').classList.contains('rev')]")
    await p.ev("document.activeElement.blur(); 1")
    await p.key("Escape")
    k4 = await p.ev("[document.querySelector('#app').classList.contains('rev'), document.activeElement.dataset.rv || document.activeElement.id]")
    p.check("V F31 keyboard: arrows walk the line numbers, Enter opens the comment, Escape closes it, then gives the window back",
            k1 != k0 and k2[0] == "revTa" and k2[1] >= 1 and k3[0] and k3[1] and not k4[0] and k4[1] == "wide", [k0, k1, k2, k3, k4])


async def s6(p):
    """F27: plan items with states and live progress. F28: a run keeps going in the background while the chat goes on."""
    await p.fresh(prefs=DEF)
    await p.ev("openThread('t12'); 1")
    await asyncio.sleep(0.3)
    a = await p.ev("(() => { const l = [...document.querySelectorAll('#tx .plan .steps li')]; return [l.map(x => x.className).join(','), (document.querySelector('#tx .plan .steps li.fail .r') || {}).textContent,"
                   " getComputedStyle(document.querySelector('#tx .plan .steps')).borderTopWidth, (document.querySelector('#tx .plan-h') || {}).textContent, Math.round(l[0].getBoundingClientRect().height),"
                   " getComputedStyle(l[0].querySelector('.sr')).position]; })()")
    p.check("V F27 a plan is a plain to-do list: each item shows its state (done, failed, pending), the head counts what is done, no box",
            a[0] == "ok,fail,q" and bool(a[1]) and a[2] == "0px" and "1" in (a[3] or "") and "3" in (a[3] or "") and a[4] >= 32 and a[5] == "absolute", a)
    await p.ev("newChat(); renderAll(); 1")
    await p.click_el("document.querySelector('#input')")
    await p.type("Rename the venue query helper")
    await p.click_el("document.querySelector('#sendBtn')")
    pl = "[...document.querySelectorAll('#tx .plan .steps li')].map(x => x.className).join(',')"
    await asyncio.sleep(1.2)
    b1 = await p.ev(f"[!!document.querySelector('#tx [data-plan=live]'), {pl}, !!document.querySelector('#tx .plan .go .spin')]")
    await asyncio.sleep(1.8)
    b2 = await p.ev(pl)
    await asyncio.sleep(1.8)
    b3 = await p.ev(f"[!!document.querySelector('#tx [data-plan=live]'), {pl}, (document.querySelector('#tx .plan-h') || {{}}).textContent, !!document.querySelector('#tx .plan .fn'), thread(S.cur).st]")
    p.check("V F27 the agent's plan moves live: an item runs, is done, and the next one starts, without opening a log",
            b1[0] and b1[1] == "go,q,q" and b1[2] and b2 == "ok,go,q" and not b3[0] and b3[1] == "ok,ok,q" and "2" in b3[2] and b3[3] and b3[4] == "input", [b1, b2, b3])
    await p.fresh(prefs=DEF)
    await p.click_el("document.querySelector('#runBtn')")
    await asyncio.sleep(0.6)
    c = await p.ev("[!!S.live, !!document.querySelector('#tx section.runcard[data-run=live]'), !!document.querySelector('#status button.slanes'), (document.querySelector('#status .spct') || {}).textContent,"
                   " (document.querySelector('#tx [data-run=live] .pct') || {}).textContent, document.querySelectorAll('#tx [data-run=live] li.go').length]")
    p.check("V F28 a run shows as a card in the chat with its steps and percent, and the statusline shows the same progress",
            c[0] and c[1] and c[2] and (c[3] or "").endswith("%") and (c[4] or "").endswith("%") and c[5] >= 1, c)
    n0 = await p.ev("document.querySelectorAll('#tx .turn.u').length")
    await p.click_el("document.querySelector('#input')")
    await p.type("What does venueQuery return?")
    await p.click_el("document.querySelector('#sendBtn')")
    await asyncio.sleep(1.4)
    d = await p.ev("(() => { const th = thread(S.cur), last = th.turns[th.turns.length - 1]; return [!!S.live, !last.typing && !!(last.html || last.a), document.querySelectorAll('#tx .turn.u').length, !!document.querySelector('#tx [data-run=live]'), S.queue.length]; })()")
    p.check("V F28 a message sent during a run is answered at once while the run keeps going", d[0] and d[1] and d[2] == n0 + 1 and d[3] and d[4] == 0, [n0, d])
    await p.ev("const x = document.querySelector('#tx'); x.scrollTop = x.scrollHeight; 1")
    await asyncio.sleep(0.2)
    await p.click_el("document.querySelector('#status button.slanes')")
    await asyncio.sleep(0.9)
    e = await p.ev("(() => { const c = document.querySelector('#tx [data-run=live]'); if (!c) return ['gone']; const r = c.getBoundingClientRect(), v = document.querySelector('#tx').getBoundingClientRect(); return [r.top >= v.top - 1 && r.top < v.bottom - 40, Math.round(r.top), Math.round(v.top), Math.round(v.bottom)]; })()")
    f = None
    for _ in range(80):
        f = await p.ev("[!S.live, !document.querySelector('#status .slanes'), [...document.querySelectorAll('.toast')].filter(x => !x.hidden).map(x => x.textContent).join('|')]")
        if f[0]:
            break
        await asyncio.sleep(0.3)
    p.check("V F28 the statusline progress takes you to the run card, and a note says when the background run ends",
            e[0] is True and f[0] and f[1] and len(f[2]) > 0, [e, f])


async def s7(p):
    """F29: /btw opens a side chat on the right with the same context; the main chat does not change."""
    await p.fresh(prefs=DEF)
    n0 = await p.ev("[thread(S.cur).turns.length, title(thread(S.cur))]")
    await p.click_el("document.querySelector('#input')")
    await p.type("/btw what is the geo: link on each platform?")
    await p.click_el("document.querySelector('#sendBtn')")
    await asyncio.sleep(1.4)
    a = await p.ev("(() => { const r = document.querySelector('#right'), b = document.querySelector('#right .pane.btw'); return [!!b, Math.round(r.getBoundingClientRect().width), document.querySelectorAll('#btwTx .turn.u').length,"
                   " (document.querySelector('#btwTx .turn.a') || {}).textContent || '', thread(S.cur).turns.length, document.querySelector('#input').value, (document.querySelector('.btw-ctx') || {}).textContent || '']; })()")
    p.check("V F29 /btw in the composer opens a side chat on the right with the same context; the main chat does not change",
            a[0] and a[1] >= 320 and a[2] == 1 and "geo:" in a[3] and a[4] == n0[0] and a[5] == "" and n0[1][:12] in a[6], [n0, a])
    await p.click_el("document.querySelector('#btwIn')")
    await p.type("and expect or actual?")
    await p.key("Enter")
    await asyncio.sleep(1.4)
    b = await p.ev("[document.querySelectorAll('#btwTx .turn').length, ((document.querySelectorAll('#btwTx .turn.a')[1] || {}).textContent || '').includes('expect'), document.activeElement.id, thread(S.cur).turns.length]")
    await p.key("Escape")
    await asyncio.sleep(0.3)
    c = await p.ev("[!document.querySelector('#right .pane.btw'), Math.round(document.querySelector('#right').getBoundingClientRect().width), document.activeElement.id, P.rightOff, S.btw]")
    p.check("V F29 the side chat goes on by itself; Escape closes it, restores the inspector rail and gives the main box back",
            b[0] == 4 and b[1] and b[2] == "btwIn" and b[3] == n0[0] and c[0] and c[1] <= 40 and c[2] == "input" and c[3] is True and c[4] is None, [b, c])
    await p.click_el("document.querySelector('#input')")
    await p.type("/btw")
    await p.click_el("document.querySelector('#sendBtn')")
    await asyncio.sleep(0.3)
    d = await p.ev("[!!document.querySelector('#right .pane.btw'), document.activeElement.id, document.querySelectorAll('#right .btw-ctx').length, document.querySelectorAll('#btwTx .turn').length]")
    await p.click_el("document.querySelector('#right [data-act=btwclose]')")
    await asyncio.sleep(0.3)
    e = await p.ev("[!document.querySelector('#right .pane.btw'), document.activeElement.id]")
    p.check("V F29 /btw alone opens an empty side chat with the focus in its box; its close button closes it",
            d[0] and d[1] == "btwIn" and d[2] == 2 and d[3] == 0 and e[0] and e[1] == "input", [d, e])


async def s8(p):
    """F37: one drawn icon set with an SF Symbols mapping. F38: the mascot in empty states, the working indicator, bots and onboarding."""
    await p.fresh(prefs=DEF)
    a = await p.ev("""(() => { const ns = 'http://www.w3.org/2000/svg', s = document.createElementNS(ns, 'svg'); s.setAttribute('viewBox', '0 0 16 16'); s.setAttribute('class', 'i');
      s.style.cssText = 'position:absolute;left:-99px;top:0;width:16px;height:16px'; document.body.appendChild(s);
      const bad = [], noSf = [], seen = {}, dup = [];
      for (const k of Object.keys(IC)) { s.innerHTML = IC[k]; const b = s.getBBox();
        if (b.x < .4 || b.y < .4 || b.x + b.width > 15.6 || b.y + b.height > 15.6 || b.width < 3) bad.push(k);
        if (!SF[k]) noSf.push(k);
        const m = IC[k]; if (seen[m] && ALIAS[k] !== seen[m] && ALIAS[seen[m]] !== k && ALIAS[k] !== ALIAS[seen[m]]) dup.push(k + '=' + seen[m]); seen[m] = seen[m] || k; }
      s.remove(); const i = document.querySelector('svg.i'), cs = getComputedStyle(i);
      return [Object.keys(IC).length, bad, noSf, dup, i.getAttribute('viewBox'), cs.strokeWidth, cs.strokeLinecap, document.querySelectorAll('svg.i[viewBox="0 0 24 24"]').length]; })()""")
    p.check("V F37 one icon set on a 16 px grid with a 1.5 px round stroke; every glyph fits the grid, is drawn once and maps to an SF Symbol",
            a[0] >= 70 and a[1] == [] and a[2] == [] and a[3] == [] and a[4] == "0 0 16 16" and a[5] == "1.5px" and a[6] == "round" and a[7] == 0, a)
    await p.ev("newChat(); renderAll(); 1")
    await asyncio.sleep(0.2)
    e = await p.ev("!!document.querySelector('#main .empty-c .mascot')")
    await p.click_el("document.querySelector('#input')")
    await p.type("Explain venueQuery")
    await p.click_el("document.querySelector('#sendBtn')")
    await asyncio.sleep(0.3)
    w = await p.ev("(() => { const m = document.querySelector('#tx .typing .mascot'); return [!!m, m ? getComputedStyle(m).animationName === (matchMedia('(prefers-reduced-motion: reduce)').matches ? 'none' : 'mblink') : false, m ? Math.round(m.getBoundingClientRect().width) : 0, document.querySelectorAll('#tx .typing > i').length,"
                   " [...document.styleSheets].some(ss => [...ss.cssRules].some(r => r.selectorText === '.typing .mascot' && r.style.animationName === 'mblink'))]; })()")
    await asyncio.sleep(1.2)
    await p.ev("S.page = 'setup'; renderAll(); 1")
    await asyncio.sleep(0.2)
    s = await p.ev("[!!document.querySelector('.setup-h .mascot'), document.querySelectorAll('.setup-h svg').length]")
    await p.ev("S.page = null; renderAll(); 1")
    await p.click_el("document.querySelector('[data-act=view][data-v=bots]')")
    await asyncio.sleep(0.3)
    b = await p.ev("document.querySelectorAll('#side [data-ui=bot] use, #main [data-ui=bot] use').length")
    p.check("V F38 the mascot is in the empty chat, is the working indicator while the agent thinks, greets on setup and is every bot's face",
            e and w[0] and w[2] == 16 and w[3] == 0 and w[4] is True and s[0] and b >= 3, [e, w, s, b])


async def chord(p, key, code, vk, mods):
    base = dict(key=key, code=code, windowsVirtualKeyCode=vk, nativeVirtualKeyCode=vk, modifiers=mods)
    await p.t.call("Input.dispatchKeyEvent", type="rawKeyDown", **base)
    await p.t.call("Input.dispatchKeyEvent", type="keyUp", **base)
    await asyncio.sleep(0.2)


async def drag_to(p, el, to):
    """press on el, move in steps to the centre of to, note whether a drop zone lit up on the way, release"""
    a, b = await p.xy(el), await p.ev(f"(() => {{ const r = ({to}).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }})()")
    await p.move(*a)
    await p.t.call("Input.dispatchMouseEvent", type="mousePressed", x=a[0], y=a[1], button="left", buttons=1, clickCount=1)
    for k in range(1, 13):
        await p.t.call("Input.dispatchMouseEvent", type="mouseMoved", x=a[0] + (b[0] - a[0]) * k / 12, y=a[1] + (b[1] - a[1]) * k / 12, button="left", buttons=1)
        await asyncio.sleep(0.02)
    lit = await p.ev("[!!document.querySelector('.lay-zone.over'), document.querySelector('#layMap').classList.contains('drag')]")
    await p.t.call("Input.dispatchMouseEvent", type="mouseReleased", x=b[0], y=b[1], button="left", buttons=0, clickCount=1)
    await asyncio.sleep(0.3)
    return lit


GEO = """(() => { const w = s => { const e = document.querySelector(s); if (!e || getComputedStyle(e).display === 'none') return [0, 0]; const r = e.getBoundingClientRect(); return [Math.round(r.left), Math.round(r.width)]; };
  return {side: w('#side'), main: w('#main'), right: w('#right'), status: getComputedStyle(document.querySelector('.status')).display, insp: !!document.querySelector('#inspToggle'),
    cls: document.querySelector('#app').className, swap: P.swap, lmode: P.lmode, rtab: S.rtab, live: (document.querySelector('#layLive') || {}).textContent || '',
    tpl: [...document.querySelectorAll('#swin [data-lay=tpl][aria-checked=true]')].map(e => e.dataset.lid),
    zone: Object.fromEntries([...document.querySelectorAll('#swin .lay-chip')].map(c => [c.dataset.p, c.closest('.lay-zone').dataset.zone])),
    focus: document.activeElement && document.activeElement.id}; })()"""


async def s9(p):
    """F35: Layouts. Simple and Advanced, templates, panels that move between areas by drag or keys, saved arrangements."""
    await p.fresh(prefs=DEF)
    await chord(p, "l", "KeyL", 76, 6)  # ⌃⌘L
    a = await p.ev("[S.win, document.querySelectorAll('#swin [role=radiogroup] [data-lay=mode][role=radio]').length, document.querySelectorAll('#swin [data-lay=tpl][role=radio]').length,"
                   " document.querySelectorAll('#swin .lay-chip').length, !!document.querySelector('#layName'), document.querySelector('#swin').contains(document.activeElement)]")
    await p.ev("closeWin(); 1")
    await p.click_el("document.querySelector('#mb-view')")
    await asyncio.sleep(0.2)
    m = await p.ev("(() => { const ms = [...document.querySelectorAll('.menu [role^=menuitem]')]; const L = ms.find(x => x.textContent.includes(t('mi_layouts'))); const ck = ms.filter(x => x.getAttribute('aria-checked') === 'true').map(x => x.textContent.trim());"
                   " if (L) L.click(); return [!!L, ck.includes(t('lay_default'))]; })()")
    await asyncio.sleep(0.25)
    m.append(await p.ev("S.win"))
    pal = await p.ev("paletteItems().filter(x => x.label === t('lay_use', {n: t('lay_focus')}) || x.label === t('cmd_layouts')).length")
    p.check("V F35 View > Layouts… and ⌃⌘L open the Layouts window: two interface modes and five templates as radio groups, the two panels to move and a name field to save; the View menu ticks the current template and the palette lists them",
            a[0] == "layouts" and a[1] == 2 and a[2] == 5 and a[3] == 2 and a[4] and a[5] and m == [True, True, "layouts"] and pal == 2, [a, m, pal])
    await p.click_el("document.querySelector('#lay-tpl-focus')")
    f = await p.ev(GEO)
    await p.click_el("document.querySelector('#lay-tpl-ide')")
    i = await p.ev(GEO)
    await p.click_el("document.querySelector('#lay-tpl-default')")
    d = await p.ev(GEO)
    p.check("V F35 a template sets every panel at once: Focus leaves only the chat, IDE puts the files at the left and the chats at the right, Default brings back the sidebar and the rail",
            f["side"][1] == 0 and f["right"][1] == 0 and f["main"][1] >= 1400 and f["tpl"] == ["focus"]
            and i["right"][0] < i["main"][0] < i["side"][0] and i["swap"] and i["rtab"] == "files" and i["tpl"] == ["ide"] and i["zone"] == {"side": "right", "insp": "left"}
            and d["side"][0] == 0 and d["side"][1] >= 200 and "right-off" in d["cls"] and not d["swap"] and d["tpl"] == ["default"] and d["focus"] == "lay-tpl-default", [f, i, d])
    await p.click_el("document.querySelector('#lay-mode-simple')")
    s = await p.ev(GEO)
    st = await p.ev("JSON.parse(localStorage.getItem('kmpstudio.prefs.v4')).lmode")
    await p.click_el("document.querySelector('#lay-mode-advanced')")
    v = await p.ev(GEO)
    p.check("V F35 Simple shows the sidebar and the chat only (no inspector, no status line) and is saved; Advanced brings the inspector rail and the status line back",
            s["status"] == "none" and not s["insp"] and s["right"][1] == 0 and s["side"][1] >= 200 and st == "simple" and s["lmode"] == "simple"
            and v["status"] != "none" and v["insp"] and "right-off" in v["cls"] and v["lmode"] == "advanced", [s, st, v])
    await p.ev("document.querySelector('#lay-chip-side').focus(); 1")
    await p.key("ArrowRight")
    k1 = await p.ev(GEO)
    await p.key("ArrowDown")
    k2 = await p.ev(GEO)
    await p.key("ArrowUp")
    k3 = await p.ev(GEO)
    await p.key("ArrowLeft")
    k4 = await p.ev(GEO)
    p.check("V F35 a panel moves by keys: Right on the sidebar takes it to the right and the inspector to the left, Down hides it, Up brings it back to its side, Left returns it; focus stays on the panel and each move is announced",
            k1["swap"] and k1["side"][0] > k1["main"][0] and k1["zone"] == {"side": "right", "insp": "left"} and k1["focus"] == "lay-chip-side" and t_has(k1["live"])
            and k2["side"][1] == 0 and k2["zone"]["side"] == "hidden" and k3["zone"]["side"] == "right" and k3["side"][1] >= 200
            and not k4["swap"] and k4["zone"] == {"side": "left", "insp": "right"} and k4["side"][0] == 0 and k4["focus"] == "lay-chip-side", [k1, k2, k3, k4])
    l1 = await drag_to(p, "document.querySelector('#lay-chip-insp')", "document.querySelector('.lay-zone.z-hidden')")
    g1 = await p.ev(GEO)
    l2 = await drag_to(p, "document.querySelector('#lay-chip-insp')", "document.querySelector('.lay-zone.z-left')")
    g2 = await p.ev(GEO)
    p.check("V F35 a panel drags to another area: the zones light up during the drag; the inspector dropped on Hidden goes away, dropped on Left opens at the left and the sidebar swaps to the right",
            l1 == [True, True] and g1["zone"]["insp"] == "hidden" and "right-off" not in g1["cls"] and g1["right"][1] == 0
            and l2 == [True, True] and g2["zone"] == {"side": "right", "insp": "left"} and g2["right"][0] == 0 and g2["right"][1] >= 300 and g2["side"][0] > g2["main"][0], [l1, g1, l2, g2])
    await p.click_el("document.querySelector('#lay-tpl-focus')")
    await p.click_el("document.querySelector('#layName')")
    await p.type("Writing")
    await p.key("Enter")
    sv = await p.ev("[P.layouts.length, (document.querySelector('#lay-sv-0') || {}).textContent, (document.querySelector('#lay-sv-0') || {getAttribute: () => null}).getAttribute('aria-checked'), document.activeElement.id, document.querySelector('#layName').value]")
    await p.click_el("document.querySelector('#lay-tpl-default')")
    await p.fresh(keep=True)
    await p.ev("openWin('layouts'); 1")
    await asyncio.sleep(0.2)
    await p.click_el("document.querySelector('#lay-sv-0')")
    rl = await p.ev(GEO)
    await p.ev("document.querySelector('#lay-sv-0').focus(); 1")
    await p.key("Tab")
    await p.key("Enter")
    dl = await p.ev("[P.layouts.length, !!document.querySelector('.toast.undo:not([hidden])')]")
    await p.click_el("document.querySelector('.toast.undo button')")
    un = await p.ev("[P.layouts.length, (document.querySelector('#lay-sv-0') || {}).textContent]")
    p.check("V F35 the current arrangement saves under a name, survives a reload, applies from its tile, and deletes with Undo",
            sv == [1, "Writing", "true", "layName", ""] and rl["side"][1] == 0 and rl["right"][1] == 0 and dl == [0, True] and un == [1, "Writing"], [sv, rl, dl, un])
    await p.shot("v-s9-layouts.png")


def t_has(s):
    return isinstance(s, str) and len(s) > 3


LOOPS = "document.getAnimations().filter(a => a.effect && a.effect.getComputedTiming().iterations === Infinity).map(a => a.animationName || a.transitionProperty)"


async def s10(p):
    """F30: short transitions for panels, messages, disclosures and windows; nothing loops while idle; Reduce Motion drops every duration."""
    await p.fresh(prefs=DEF)
    await p.ev("document.querySelector('#notrans').remove(); 1")  # the harness stills every transition; this check needs them
    await p.t.call("Emulation.setEmulatedMedia", features=[{"name": "prefers-reduced-motion", "value": "no-preference"}])
    await asyncio.sleep(0.3)
    idle = await p.ev(LOOPS)
    g = "Math.round(parseFloat(getComputedStyle(document.querySelector('#app')).gridTemplateColumns))"
    a = await p.ev(g)
    ks = dict(key="s", code="KeyS", windowsVirtualKeyCode=83, nativeVirtualKeyCode=83, modifiers=6)  # ⌃⌘S hides the sidebar; raw, as p.key waits past the transition
    await p.t.call("Input.dispatchKeyEvent", type="rawKeyDown", **ks)
    await p.t.call("Input.dispatchKeyEvent", type="keyUp", **ks)
    b = await p.ev(f"new Promise(r => setTimeout(() => r({g}), 60))")
    await asyncio.sleep(0.35)
    c = await p.ev(g)
    await p.key("s", 6)
    await asyncio.sleep(0.4)
    p.check("V F30 a panel slides its width in about a quarter second (sidebar 248 px to 0 through a middle value) and nothing loops while the window is idle",
            idle == [] and a == 248 and 0 < b < 248 and c == 0, [idle, a, b, c])
    d = await p.ev("(async () => { const d = document.querySelector('#tx details:not([open])'); if (!d) return null; d.scrollIntoView({block: 'center'}); const h = () => Math.round(d.getBoundingClientRect().height);"
                   " const a = h(); d.querySelector('summary').click(); await new Promise(r => setTimeout(r, 70)); const b = h(); await new Promise(r => setTimeout(r, 320)); return [a, b, h()]; })()")
    await p.click_el("document.querySelector('#input')")
    await p.type("Which rooms have talks after six?")
    await p.click_el("document.querySelector('#sendBtn')")
    await asyncio.sleep(0.05)
    m = await p.ev("(() => { const ts = [...document.querySelectorAll('#tx .tx-in > .turn')], u = ts.filter(x => x.classList.contains('u')).pop();"
                   " const an = u ? u.getAnimations().map(x => [x.animationName, x.effect.getComputedTiming().duration]) : []; return [!!u && u.classList.contains('in'), an, document.querySelectorAll('#tx .turn.in').length <= 2]; })()")
    await asyncio.sleep(0.3)
    await p.ev("openWin('layouts'); 1")
    await asyncio.sleep(0.03)
    w = await p.ev("document.querySelector('#swin').getAnimations().map(a => a.transitionProperty).sort()")
    await p.ev("closeWin(); 1")
    p.check("V F30 a disclosure opens its height, a new message rises in over 180 ms (older ones stay still) and a window fades in",
            d and d[0] < d[1] < d[2] and m[0] and m[1] == [["turnIn", 180]] and m[2] and "opacity" in w, [d, m, w])
    await p.t.call("Emulation.setEmulatedMedia", features=[{"name": "prefers-reduced-motion", "value": "reduce"}])
    await asyncio.sleep(0.2)
    await p.click_el("document.querySelector('#input')")
    await p.type("And before ten?")
    await p.click_el("document.querySelector('#sendBtn')")
    await asyncio.sleep(0.3)
    r = await p.ev(f"[['--dur-1', '--dur-2', '--dur-3'].map(k => getComputedStyle(document.documentElement).getPropertyValue(k).trim()), getComputedStyle(document.querySelector('#app')).transitionDuration,"
                   f" !!document.querySelector('#tx .typing'), {LOOPS}, document.querySelectorAll('#tx .turn.in').length ? getComputedStyle(document.querySelector('#tx .turn.in')).animationName : 'none']")
    p.check("V F30 with Reduce Motion every duration is 0.01 ms, panels and messages do not move and nothing loops even while the agent works",
            r[0] == [".01ms"] * 3 and r[1] == "0s" and r[3] == [] and r[4] == "none", r)
    await p.t.call("Emulation.setEmulatedMedia", features=[{"name": "prefers-reduced-motion", "value": ""}])


async def v_checks(p):
    await s1(p)
    await s2(p)
    await s3(p)
    await s4(p)
    await s5(p)
    await s6(p)
    await s7(p)
    await s8(p)
    await s9(p)
    await s10(p)
