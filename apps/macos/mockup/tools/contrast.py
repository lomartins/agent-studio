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
FILLS = (("chrome", "side"), ("chrome", "bg"), ("chrome", "surface"), ("side", "bg"), ("side", "surface"))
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
    # tertiary and placeholder text 4.5:1
    + [("ink-3", s, 4.5, "tertiary") for s in SURF + ["side", "hover", "sel", "side-hi"]]
    + [(c, "code-bg", 4.5, "tertiary") for c in ("c-com", "gutter")]
    # non-text 3:1
    + [("focus", s, 3, "non-text") for s in SURF + PANELS + ["side-hi"]]
    + [("ctl", s, 3, "non-text") for s in SURF + PANELS + ["side-hi", "hover"]]
    + [("accent", s, 3, "non-text") for s in ["bg", "surface", "surface-2"] + PANELS + ["chrome-hi"]]
    + [("accent-ink", s, 3, "non-text") for s in ("chrome", "chrome-hi")]
    + [(k, s, 3, "non-text") for k in ("ok", "warn", "err") for s in ["surface", "bg"] + PANELS]
    # panel separation: adjacent layout fills, then the panel edge, then inner hairlines
    + [(a, b, 1.3, "panel") for a, b in FILLS]
    # interactive states stay visible on the grounds they appear on
    + [("hover", s, 1.07, "state") for s in ("bg", "surface", "side")]
    + [("side-hi", "side", 1.15, "state"), ("chrome-hi", "chrome", 1.1, "state")]
    + [("div", s, 3, "divider") for s in ["bg", "surface"] + PANELS]
    + [("line", s, 1.2, "hairline") for s in ("bg", "surface", "side")]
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
    print(f"{len(th)} themes, {len(rows)} pairs, {fails} fails")
    if "--json" in sys.argv:
        Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(rows, indent=1))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
