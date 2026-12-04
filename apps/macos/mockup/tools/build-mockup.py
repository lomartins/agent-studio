#!/usr/bin/env python3
"""Assemble apps/macos/mockup/index.html from src/ (one self-contained file, no network).

Inputs: src/shell.html, src/themes.css, src/styles.css, src/js/{core,icons,data,cards,ui,chat,areas,review,hig,layouts,views}.js,
src/brand/{logo,mascot}.svg (the one logo and the one mascot: favicon and <symbol>s; F11 swaps these two files),
src/i18n/{pt-BR,en,es,zh-CN}.json, src/kc-data.json (written by tools/embed-kotlinconf.py).
Prints key coverage per language; exits 1 if pt-BR, en or es miss a key that en defines.
"""
import base64, json, pathlib, re, sys, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
LANGS = ["pt-BR", "en", "es", "zh-CN"]
JS = ["core", "icons", "data", "cards", "ui", "chat", "areas", "review", "hig", "layouts", "views"]


def inline_json(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def brand():
    """One <svg> per brand file -> favicon text and hidden <symbol id="brand-logo|brand-mascot"> markup."""
    syms, fav = [], ""
    for name in ["logo", "mascot"]:
        raw = (SRC / "brand" / f"{name}.svg").read_text()
        raw = re.sub(r"<!--.*?-->", "", raw, flags=re.S).strip()
        if name == "logo":
            fav = raw
        m = re.match(r"<svg([^>]*)>(.*)</svg>$", raw, re.S)
        attrs = re.sub(r'\s(xmlns|width|height)="[^"]*"', "", m.group(1))
        syms.append(f'<symbol id="brand-{name}"{attrs}>{m.group(2).strip()}</symbol>')
    return fav, '<svg class="sr" aria-hidden="true" focusable="false">' + "".join(syms) + "</svg>"


FONTS = [  # (family, file, weight range); OFL 1.1, Fontsource latin subsets (see THIRD_PARTY_NOTICES.md)
    ("Instrument Sans", "instrument-sans", "400 700"),
    ("Literata", "literata", "200 900"),
    ("JetBrains Mono", "jetbrains-mono", "100 800"),
]
LATIN = ("U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,"
         "U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD")


def fonts():
    """Self-hosted faces (F14): one @font-face per family, the woff2 inlined as base64 so the file stays single."""
    out = []
    for fam, f, w in FONTS:
        b64 = base64.b64encode((SRC / "fonts" / f"{f}.woff2").read_bytes()).decode()
        out.append(f'@font-face{{font-family:"{fam}";font-style:normal;font-weight:{w};font-display:swap;'
                   f'src:url(data:font/woff2;base64,{b64}) format("woff2");unicode-range:{LATIN}}}')
    return "\n".join(out)


def main():
    i18n = {}
    for lang in LANGS:
        p = SRC / "i18n" / f"{lang}.json"
        i18n[lang] = json.loads(p.read_text()) if p.exists() else {}
    base = set(i18n["en"])
    bad = False
    for lang in LANGS:
        miss = sorted(base - set(i18n[lang]))
        extra = sorted(set(i18n[lang]) - base)
        print(f"i18n {lang}: {len(i18n[lang])} keys, missing {len(miss)}, extra {len(extra)}")
        if miss and lang != "zh-CN":
            bad = True
            print("  missing:", ", ".join(miss[:20]))
        if extra:
            print("  extra:", ", ".join(extra[:20]))
    kc = json.loads((SRC / "kc-data.json").read_text())
    js = "\n".join((SRC / "js" / f"{n}.js").read_text() for n in JS)
    fav, symbols = brand()
    html = (SRC / "shell.html").read_text()
    for key, val in {
        "{{FAVICON}}": urllib.parse.quote(fav, safe=" =:/\"'#,.-"),
        "{{BRAND}}": symbols,
        "{{FONTS}}": fonts(),
        "{{THEMES}}": (SRC / "themes.css").read_text(),
        "{{STYLES}}": (SRC / "styles.css").read_text(),
        "{{KC}}": inline_json(kc),
        "{{I18N}}": inline_json(i18n),
        "{{JS}}": js.replace("</script", "<\\/script"),
    }.items():
        html = html.replace(key, val)
    out = ROOT / "index.html"
    out.write_text(html)
    print(f"wrote {out.relative_to(ROOT.parent.parent.parent)} {len(html.encode())} bytes")
    if bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
