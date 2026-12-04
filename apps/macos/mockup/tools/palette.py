#!/usr/bin/env python3
"""Stage V palette (F17): deep neutral dark grounds and a flat frame (no separate chrome band).

Rewrites the ground and state tokens of every theme in src/themes.css from three anchors per theme
(side, bg, surface); inks, accents, status and syntax colours keep each theme's identity. Each derived
token is solved against the contrast.py floors, so `python3 tools/contrast.py` stays at 0 fails.
Run from anywhere: python3 apps/macos/mockup/tools/palette.py
"""
import pathlib, re

from contrast import ratio, lum

CSS = pathlib.Path(__file__).resolve().parent.parent / "src" / "themes.css"

# side (sidebar, status line, window top over the sidebar), bg (canvas), surface (bubble, composer, cards)
ANCHORS = {
    "studio-light": ("#E9EDED", "#FFFFFF", "#FFFFFF"),
    "github-light": ("#E9EDF1", "#FFFFFF", "#FFFFFF"),
    "studio-dark": ("#08090A", "#1B1E20", "#26292C"),
    "github-dark": ("#010409", "#0D1117", "#161B22"),
    "dracula": ("#121318", "#21222C", "#2B2D3A"),
    "nord": ("#1B1F26", "#2B303B", "#353B48"),
    "one-dark": ("#121418", "#21252B", "#2B3038"),
    "solarized-dark": ("#00141A", "#002730", "#06343F"),
    "tokyo-night": ("#0C0C12", "#1A1B26", "#24263A"),
    "catppuccin-mocha": ("#0B0B12", "#181825", "#24243A"),
}
SHADOW = {  # floating layers only (F16); containers get none
    "dark": "0 8px 24px rgba(0,0,0,.48),0 1px 2px rgba(0,0,0,.32)",
    "light": "0 8px 24px rgba(16,24,40,.12),0 1px 2px rgba(16,24,40,.08)",
}


def hx(c):
    c = c.lstrip("#")
    return [int(c[i:i + 2], 16) for i in (0, 2, 4)]


def mix(a, b, t):
    return "#" + "".join(f"{round(x + (y - x) * t):02X}" for x, y in zip(hx(a), hx(b)))


def push(base, toward, ok, step=0.004):
    """Smallest move from base toward `toward` that satisfies ok(colour)."""
    t = 0.0
    while t <= 1:
        c = mix(base, toward, t)
        if ok(c):
            return c
        t += step
    raise SystemExit(f"no solution from {base} toward {toward}")


def most(base, toward, tmax, ok):
    """Largest mix up to tmax that still satisfies ok(colour)."""
    for i in range(round(tmax * 1000), -1, -4):
        c = mix(base, toward, i / 1000)
        if ok(c):
            return c
    return base


def best_between(a, b, refs):
    """Point between a and b with the largest smallest ratio against refs."""
    return max((mix(a, b, i / 100) for i in range(101)), key=lambda c: min(ratio(c, r) for r in refs))


def derive(name, v):
    side, bg, surface = ANCHORS[name]
    dark = lum(v["ink"]) > lum(bg)
    ink = v["ink"]
    # grounds: canvas at least 1.21:1 from the sidebar, surface at least 1.14:1 from the canvas
    if dark:
        bg = push(bg, ink, lambda c: ratio(c, side) >= 1.21)
        surface = push(surface, ink, lambda c: ratio(c, bg) >= 1.14 and ratio(c, side) >= 1.21)
    else:
        side = push(side, ink, lambda c: ratio(c, bg) >= 1.21 and ratio(c, surface) >= 1.21)
    o = {"side": side, "bg": bg, "surface": surface, "chrome": side}
    o["bubble"] = surface if dark else push(mix(bg, side, .4), ink, lambda c: ratio(c, bg) >= 1.08)
    o["surface-2"] = mix(surface, ink, .05 if dark else .03)
    o["sunken"] = mix(side, bg, .55) if dark else mix(bg, side, .35)
    o["code-bg"] = mix(side, bg, .45) if dark else mix(bg, side, .22)
    o["side-hi"] = push(side, ink, lambda c: ratio(c, side) >= 1.18)
    o["chrome-hi"] = o["side-hi"]
    o["hover"] = best_between(bg, surface, [bg, surface]) if dark else best_between(bg, side, [bg, side])
    if min(ratio(o["hover"], r) for r in (bg, surface, side)) < 1.07:
        o["hover"] = push(surface if dark else side, ink, lambda c: all(ratio(c, r) >= 1.07 for r in (bg, surface, side)))
    reads = lambda c: ratio(v["ink"], c) >= 7.05 and ratio(v["ink-2"], c) >= 5.05 and ratio(v["ink-3"], c) >= 4.55
    o["sel"] = most(bg, v["accent"], .2 if dark else .16, reads)
    o["line"] = push(surface, ink, lambda c: all(ratio(c, r) >= 1.21 for r in (bg, surface, side, o["bubble"])))
    o["div"] = push(surface, ink, lambda c: all(ratio(c, r) >= 3.05 for r in (bg, surface, side)))
    o["line-2"] = mix(o["line"], o["div"], .35)
    o["accent-soft"] = mix(bg, v["accent"], .16 if dark else .12)
    for k in ("ok", "warn", "err"):
        o[f"{k}-soft"] = mix(bg, v[k], .14 if dark else .12)
    code = lambda c: ratio(v["code-ink"], c) >= 7.05 and all(ratio(v[k], c) >= 5.05 for k in ("c-kw", "c-str", "c-type", "c-fn"))
    o["diff-add"] = most(o["code-bg"], v["ok"], .16 if dark else .14, code)
    o["diff-del"] = most(o["code-bg"], v["err"], .16 if dark else .12, code)
    o["shadow-1"] = "none"
    o["shadow-2"] = SHADOW["dark" if dark else "light"]
    return o


def main():
    text = CSS.read_text()

    def repl(m):
        name, body = m.group(1), m.group(2)
        if name not in ANCHORS or "--ink:" not in body:
            return m.group(0)
        v = dict(re.findall(r"--([\w-]+):(#[0-9A-Fa-f]{6})", body))
        for k, val in derive(name, v).items():
            if re.search(rf"--{k}:", body):
                body = re.sub(rf"--{k}:[^;}}]*", f"--{k}:{val}", body, count=1)
            else:
                body += f";--{k}:{val}"
        return f"[data-theme={name}]{{{body}}}"

    CSS.write_text(re.sub(r"\[data-theme=([\w-]+)\]\{([^}]*)\}", repl, text))
    print("rewrote", CSS)


if __name__ == "__main__":
    main()
