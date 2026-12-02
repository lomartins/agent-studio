#!/usr/bin/env python3
"""Inline template.html + styles + tokens + mascot + app.js + locales into one self-contained index.html."""
import json, re, sys
from pathlib import Path

SRC = Path(__file__).resolve().parent                      # apps/macos/mockup/src
OUT = SRC.parent / "index.html"                            # apps/macos/mockup/index.html
LOCALE_DIR = SRC.parents[3] / "locales"                    # repo-root locales/ = single source of truth
# One JSON file per locale: adding a language = adding locales/<code>.json (no code change).
LOCALES = sorted(p.stem for p in LOCALE_DIR.glob("*.json"))
SVG_NS = 'xmlns="http://www.w3.org/2000/svg"'


def read(name):
    return (SRC / name).read_text(encoding="utf-8")


def locale_json(code):
    data = json.loads((LOCALE_DIR / f"{code}.json").read_text(encoding="utf-8"))
    # Minify and make it safe inside <script type="application/json">.
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def main():
    html = read("template.html")
    parts = {
        "/*@@TOKENS@@*/": read("tokens.palette.css"),
        "/*@@CSS@@*/": read("styles.css"),
        "<!--@@MASCOT@@-->": read("mascot.svg.html"),
        "/*@@JS@@*/": read("app.js").replace("</script", "<\\/script"),
    }
    parts["<!--@@LOCALES@@-->"] = "\n".join(
        f'<script type="application/json" id="locale-{code}">{locale_json(code)}</script>' for code in LOCALES)
    for marker, value in parts.items():
        if marker not in html:
            sys.exit(f"FAIL: placeholder {marker} not found in template.html")
        html = html.replace(marker, value)
    leftovers = re.findall(r"@@[A-Za-z_\-]+@@", html)
    if leftovers:
        sys.exit(f"FAIL: unreplaced placeholders: {leftovers}")
    # External-URL guard: only the SVG xmlns declaration may contain a URL.
    scrubbed = html.replace(SVG_NS, "")
    urls = re.findall(r"https?://[^\s\"'<>)]+", scrubbed)
    if urls:
        sys.exit(f"FAIL: external URLs found: {sorted(set(urls))}")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(html, encoding="utf-8")
    size = OUT.stat().st_size
    if size > 150 * 1024:
        sys.exit(f"FAIL: output is {size} bytes (limit 153600)")
    print(f"OK: wrote {OUT} ({size} bytes); no external URLs")


if __name__ == "__main__":
    main()
