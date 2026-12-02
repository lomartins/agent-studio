#!/usr/bin/env python3
"""Build the GitHub Pages site into docs/ from the research sources.

Usage: python3 scripts/build-docs.py   (needs: pip install markdown)
Reads:  synth/FINAL-REPORT.md, track-*/REPORT.md, apps/macos/mockup/index.html
Writes: docs/index.html, docs/report.html, docs/mockup.html, docs/tracks/*.html, docs/.nojekyll
Images in docs/assets/ are committed by hand and are not touched.
"""
import html
import pathlib
import shutil

import markdown

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

TRACKS = [
    ("track-chat-a", "W1 chat-a", "Paperclip and OpenBot"),
    ("track-chat-b", "W2 chat-b", "Claude Desktop, Codex, Coucou"),
    ("track-business", "W3 business", "Plans, BYOK, provider terms"),
    ("track-ide", "W4 ide", "VS Code, Kotlin LSP, Android Studio, Xcode"),
    ("track-devices", "W5 devices", "Android and iOS device embedding"),
    ("track-cost", "W6 cost", "Routing, cache, quotas, metering"),
    ("track-design", "W7 design", "Tokens, layout, mockup, mascot, i18n"),
]

CSS = """
:root{color-scheme:dark;--bg:#0d1117;--card:#161b22;--line:#30363d;--fg:#e6edf3;--mut:#8b949e;--acc:#2dd4a7;--link:#58a6ff}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font-family:system-ui,-apple-system,Segoe UI,sans-serif;line-height:1.6}
nav{position:sticky;top:0;z-index:5;background:#010409;border-bottom:1px solid var(--line);padding:10px 24px;display:flex;gap:20px;flex-wrap:wrap;align-items:center}
nav b{color:var(--acc)}nav a{color:var(--fg);text-decoration:none}nav a:hover{color:var(--acc)}
main{max-width:980px;margin:0 auto;padding:24px}
a{color:var(--link)}
pre{background:var(--card);padding:12px;overflow:auto;border-radius:6px}
code{background:var(--card);padding:2px 5px;border-radius:4px}
table{border-collapse:collapse;display:block;overflow-x:auto}
th,td{border:1px solid var(--line);padding:6px 10px;vertical-align:top}
img{max-width:100%;height:auto;border-radius:8px;border:1px solid var(--line)}
.hero h1{font-size:2.2rem;margin:.2em 0}.hero p{color:var(--mut);font-size:1.1rem}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:14px}
a.card{display:block;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px;color:inherit;text-decoration:none}
a.card:hover{border-color:var(--acc)}a.card span{color:var(--mut);font-size:.92rem}
"""

NAV = """<nav><b>agent-studio</b><a href="{p}index.html">Home</a><a href="{p}report.html">Final report</a>
<a href="{p}mockup.html">Mockup</a><a href="{p}index.html#tracks">Tracks</a></nav>"""


def page(title: str, body: str, prefix: str = "") -> str:
    return (
        f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
        f'<meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<link rel="icon" type="image/svg+xml" href="{prefix}assets/favicon.svg">'
        f"<title>{html.escape(title)}</title><style>{CSS}</style></head><body>"
        f"{NAV.format(p=prefix)}<main>{body}</main></body></html>"
    )


def md_to_html(path: pathlib.Path) -> str:
    return markdown.markdown(
        path.read_text(encoding="utf-8"),
        extensions=["toc", "tables", "fenced_code"],
    )


def main() -> None:
    (DOCS / "tracks").mkdir(parents=True, exist_ok=True)
    (DOCS / ".nojekyll").write_text("")

    shutil.copyfile(ROOT / "apps/macos/mockup/index.html", DOCS / "mockup.html")
    _m = (DOCS / "mockup.html").read_text(encoding="utf-8")
    if "<head>" in _m and "favicon" not in _m:
        _m = _m.replace("<head>", '<head><link rel="icon" type="image/svg+xml" href="assets/favicon.svg">', 1)
        (DOCS / "mockup.html").write_text(_m, encoding="utf-8")

    (DOCS / "report.html").write_text(
        page("FINAL-REPORT: agent-studio research", md_to_html(ROOT / "synth/FINAL-REPORT.md")),
        encoding="utf-8",
    )

    cards = []
    for d, label, desc in TRACKS:
        out = DOCS / "tracks" / f"{d}.html"
        body = f'<p><a href="../index.html#tracks">&larr; all tracks</a></p>' + md_to_html(ROOT / d / "REPORT.md")
        out.write_text(page(f"{label} report", body, prefix="../"), encoding="utf-8")
        cards.append(f'<a class="card" href="tracks/{d}.html"><b>{label}</b><br><span>{html.escape(desc)}</span></a>')

    index = f"""
<div class="hero"><h1>agent-studio</h1>
<p>One brief, seven parallel research agents, one synthesis. Resumable from disk, with a shared blackboard.
The first study: an AI coding studio for Kotlin Multiplatform developers on macOS.</p></div>
<div class="grid">
<a class="card" href="report.html"><b>Final report</b><br><span>234 KB synthesis, 13 sections, 12 ADRs</span></a>
<a class="card" href="mockup.html"><b>Interactive mockup</b><br><span>Self-contained macOS UI prototype (pt-BR, en, es; dark and light)</span></a>
</div>
<h2>Screens</h2>
<p><a href="mockup.html"><img src="assets/mockup-dark-pt.png" alt="Mockup, dark theme, pt-BR"></a></p>
<p><a href="mockup.html"><img src="assets/mockup-light-en.png" alt="Mockup, light theme, English"></a></p>
<h2>How it was made</h2>
<p><img src="assets/method-pipeline.svg" alt="Method pipeline"></p>
<h2>What the research recommends building</h2>
<p><img src="assets/architecture-overview.svg" alt="Architecture overview"></p>
<h2 id="tracks">Track reports</h2>
<div class="grid">{''.join(cards)}</div>
"""
    (DOCS / "index.html").write_text(page("agent-studio", index), encoding="utf-8")
    print("docs built:", sorted(p.name for p in DOCS.iterdir()))


if __name__ == "__main__":
    main()
