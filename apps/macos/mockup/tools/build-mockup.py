#!/usr/bin/env python3
"""Assemble apps/macos/mockup/index.html from src/ (one self-contained file, no network).

Inputs: src/shell.html, src/themes.css, src/styles.css, src/js/{core,data,cards,ui,chat,areas,views}.js,
src/brand/{logo,mascot}.svg (the one logo and the one mascot: favicon and <symbol>s; F11 swaps these two files),
src/i18n/{pt-BR,en,es,zh-CN}.json, src/kc-data.json (written by tools/embed-kotlinconf.py).
Prints key coverage per language; exits 1 if pt-BR, en or es miss a key that en defines.
"""
import json, pathlib, re, sys, urllib.parse

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
LANGS = ["pt-BR", "en", "es", "zh-CN"]
JS = ["core", "data", "cards", "ui", "chat", "areas", "hig", "views"]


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
