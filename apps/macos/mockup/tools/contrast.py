#!/usr/bin/env python3
"""Contrast gate for the mockup themes (v3.1, F1): every colour role against every ground it is drawn on.

Usage: python3 contrast.py [--json OUT]   (reads ../src/themes.css; exit 1 on any failure)
Thresholds (F1): primary text 7:1, secondary text 5:1, tertiary and placeholder text 4.5:1,
non-text (icons, control borders, focus ring, accent and status marks) 3:1.
Panel separation (review 1 and review 2, defect 1): the layout fills of adjacent regions differ by 1.3:1 in
luminance (frame `chrome` = title bar, rail, status bar; `side` = chat list and inspector; `bg` = chat canvas;
`surface` = the chat header and composer on the canvas); the panel edge `div` is 3:1 against every fill it borders
(bg, surface, side, chrome), the F1 floor for borders; inner hairlines (`line`) stay at 1.2:1.
Text roles are checked on every ground they are drawn on, the frame and the panels included. The frame (chrome,
chrome-hi) carries ink, ink-2 and on-side text only; its icons (Run, git chip, active phone tab) use accent-ink at the
3:1 non-text floor. Tertiary roles (ink-3, on-side-2) and accent text are not drawn on it (styles.css: rail icons and
status-bar meta use ink-2, the active phone tab label uses ink), so they are checked on the canvas and the panels.
Importable: themes(), ratio(), PAIRS.
"""
import json, re, sys
from pathlib import Path

CSS = Path(__file__).resolve().parent.parent / "src" / "themes.css"
SURF = ["bg", "surface", "surface-2", "sunken"]
PANELS = ["side", "chrome"]
SOFT = ["accent-soft", "ok-soft", "warn-soft", "err-soft"]
ROWS = ["hover", "sel", "chrome-hi"]
SYN = ("c-kw", "c-str", "c-num", "c-type", "c-fn", "c-ann")
# stage V (F17, F21): the window has no separate chrome band any more (chrome = side), so the panel
# pairs are the fills that really sit side by side, at the F1 floor of 1.2:1 (was 1.3 for the band).
FILLS = (("side", "bg"), ("side", "surface"))
ON_SIDE = ("side", "side-hi", "chrome", "chrome-hi")
PAIRS = (
    # primary text 7:1
    [("ink", s, 7, "primary") for s in SURF + PANELS + ROWS + SOFT + ["side-hi"]]
    + [("on-side", s, 7, "primary") for s in ON_SIDE]
    + [("on-accent", "accent", 7, "primary"), ("tip-ink", "tip-bg", 7, "primary")]
    + [("code-ink", s, 7, "primary") for s in ("code-bg", "diff-add", "diff-del")]
    # secondary text 5:1
    + [("ink-2", s, 5, "secondary") for s in SURF + PANELS + ROWS + SOFT + ["side-hi"]]
    + [("on-side-2", s, 5, "secondary") for s in ("side", "side-hi")]
    + [("accent-ink", s, 5, "secondary") for s in SURF + ["side", "accent-soft", "hover"]]
    + [(f"{k}-ink", s, 5, "secondary") for k in ("ok", "warn", "err") for s in (f"{k}-soft", "surface", "bg", "side")]
    + [(c, "code-bg", 5, "secondary") for c in SYN]
    + [(c, s, 5, "secondary") for c in ("c-kw", "c-str", "c-type", "c-fn") for s in ("diff-add", "diff-del")]
    + [("code-ink", "accent-soft", 7, "primary"), ("accent-ink", "code-bg", 5, "secondary")]  # F31: a selected diff line and its number
    # tertiary and placeholder text 4.5:1
    + [("ink-3", s, 4.5, "tertiary") for s in SURF + ["side", "hover", "sel", "side-hi"]]
    + [(c, "code-bg", 4.5, "tertiary") for c in ("c-com", "gutter")]
    # non-text 3:1
    + [("ok-ink", "diff-add", 3, "non-text"), ("err-ink", "diff-del", 3, "non-text")]  # F31: the + and - markers
    + [("focus", s, 3, "non-text") for s in SURF + PANELS + ["side-hi"]]
    + [("ctl", s, 3, "non-text") for s in SURF + PANELS + ["side-hi", "hover"]]
    + [("accent", s, 3, "non-text") for s in ["bg", "surface", "surface-2"] + PANELS + ["chrome-hi"]]
    + [("accent-ink", s, 3, "non-text") for s in ("chrome", "chrome-hi")]
    + [(k, s, 3, "non-text") for k in ("ok", "warn", "err") for s in ["surface", "bg"] + PANELS]
    # panel separation: adjacent layout fills, then the panel edge, then inner hairlines
    + [(a, b, 1.2, "panel") for a, b in FILLS]
    # interactive states stay visible on the grounds they appear on
    + [("hover", s, 1.07, "state") for s in ("bg", "surface", "side")]
    + [("side-hi", "side", 1.15, "state"), ("chrome-hi", "chrome", 1.1, "state")]
    + [("div", s, 3, "divider") for s in ["bg", "surface"] + PANELS]
    + [("line", s, 1.2, "hairline") for s in ("bg", "surface", "side")]
    # stage V (F24): the user bubble
    + [("ink", "bubble", 7, "primary"), ("ink-2", "bubble", 5, "secondary"), ("ink-3", "bubble", 4.5, "tertiary"),
       ("focus", "bubble", 3, "non-text"), ("line", "bubble", 1.2, "hairline")]
)


def lum(h):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b)


def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def themes(text=None):
    text = text if text is not None else CSS.read_text()
    return {m.group(1): dict(re.findall(r"--([\w-]+):(#[0-9A-Fa-f]{6})", m.group(2)))
            for m in re.finditer(r"\[data-theme=([\w-]+)\]\{([^}]*)\}", text) if "--ink:" in m.group(2)}


# System chrome (HIG round): [data-appearance=light|dark] blocks. Text roles are checked on the glass composited over a
# black and a white wallpaper and on the opaque tint, each plain, with the hover overlay and with the unemphasized
# selection overlay; hairlines only on the plain grounds. Opaque fields, the accent fill, tooltips and soft fills too.
SYS_ON_GLASS = [("sys-ink", 7, "primary"), ("sys-ink-2", 5, "secondary"), ("sys-accent-ink", 5, "secondary"),
                ("sys-ok-ink", 5, "secondary"), ("sys-warn-ink", 5, "secondary"), ("sys-err-ink", 5, "secondary"),
                ("sys-ink-3", 4.5, "tertiary"), ("sys-ctl", 3, "non-text"), ("sys-focus", 3, "non-text"),
                ("sys-accent", 3, "non-text"), ("sys-ok", 3, "non-text"), ("sys-warn", 3, "non-text"), ("sys-err", 3, "non-text")]
SYS_OPAQUE = ([(fg, bg, need, role) for bg in ("sys-field", "sys-surface", "sys-surface-2", "sys-sunken")
               for fg, need, role in SYS_ON_GLASS[:7] + [("sys-ctl", 3, "non-text"), ("sys-focus", 3, "non-text")]]
              + [("sys-on-accent", "sys-accent", 7, "primary"), ("sys-tip-ink", "sys-tip-bg", 7, "primary"),
                 ("sys-accent-ink", "sys-accent-soft", 5, "secondary")]
              + [(f"sys-{k}-ink", f"sys-{k}-soft", 5, "secondary") for k in ("ok", "warn", "err")])


def system(text=None):
    text = text if text is not None else CSS.read_text()
    out = {}
    for m in re.finditer(r"\[data-appearance=([\w-]+)\]\{([^}]*)\}", text):
        v = dict(re.findall(r"--([\w-]+):(#[0-9A-Fa-f]{6})", m.group(2)))
        v.update({k: (tuple(int(x) for x in (r, g, b)), float(a)) for k, r, g, b, a in
                  re.findall(r"--([\w-]+):rgba\((\d+),(\d+),(\d+),([\d.]+)\)", m.group(2))})
        out[m.group(1)] = v
    return out


def _rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _over(fg, a, bg):
    return "#%02X%02X%02X" % tuple(round(f * a + b * (1 - a)) for f, b in zip(fg, bg))


def sys_grounds(v):
    """Plain grounds (glass over black and white wallpapers, opaque tint), then each with hover and selection overlays."""
    rgb, a = v["sys-glass"]
    plain = {"glass/black": _over(rgb, a, (0, 0, 0)), "glass/white": _over(rgb, a, (255, 255, 255)), "mat": v["sys-mat"]}
    if "#%02X%02X%02X" % rgb != v["sys-mat"].upper():
        raise SystemExit(f"sys-glass {rgb} is not sys-mat {v['sys-mat']}")
    allg = dict(plain)
    for g, h in plain.items():
        for o in ("sys-hover", "sys-selq"):
            allg[f"{g}+{o[4:]}"] = _over(*v[o], _rgb(h))
    return plain, allg


def check_system(rows):
    fails, n = 0, 0
    for name, v in system().items():
        plain, allg = sys_grounds(v)
        pairs = [(fg, g, h, need, role) for fg, need, role in SYS_ON_GLASS for g, h in allg.items()]
        pairs += [("sys-sep", g, h, 1.2, "hairline") for g, h in plain.items()]
        pairs += [(fg, bg, v.get(bg), need, role) for fg, bg, need, role in SYS_OPAQUE]
        for fg, gname, ground, need, role in pairs:
            n += 1
            if fg not in v or not ground:
                fails += 1
                print(f"FAIL system {name}: missing token {fg if fg not in v else gname}")
                continue
            r = ratio(v[fg], ground)
            ok = r >= need
            fails += not ok
            rows.append({"theme": "system-" + name, "fg": fg, "bg": gname, "role": role, "ratio": round(r, 2), "need": need, "pass": ok})
            if not ok:
                print(f"FAIL system {name}: {fg} {v[fg]} on {gname} {ground} = {r:.2f} (< {need}, {role})")
    return n, fails, len(system())


def main():
    th = themes()
    rows, fails = [], 0
    for name, v in th.items():
        for fg, bg, need, role in PAIRS:
            if fg not in v or bg not in v:
                fails += 1
                print(f"FAIL {name}: missing token {fg if fg not in v else bg}")
                continue
            r = ratio(v[fg], v[bg])
            ok = r >= need
            fails += not ok
            rows.append({"theme": name, "fg": fg, "bg": bg, "role": role, "ratio": round(r, 2), "need": need, "pass": ok})
            if not ok:
                print(f"FAIL {name}: {fg} {v[fg]} on {bg} {v[bg]} = {r:.2f} (< {need}, {role})")
    tn = len(rows)
    sn, sf, an = check_system(rows)
    fails += sf
    print(f"{len(th)} themes, {tn} pairs; {an} system appearances, {sn} pairs; {fails} fails")
    if "--json" in sys.argv:
        Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(rows, indent=1))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
