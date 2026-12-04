#!/usr/bin/env python3
"""Gera relatorio-hig.html (autocontido) a partir de RELATORIO-HIG.md."""
import base64, html, re, pathlib, markdown

D = pathlib.Path(__file__).resolve().parent
md = (D / "RELATORIO-HIG.md").read_text(encoding="utf-8")
md = re.sub(r"<!-- nocite -->", "", md)

# Fontes: "[n] texto, URL (accessed ...)" -> lista com âncoras
body, _, fontes = md.partition("\n## Fontes\n")
items = []
for line in fontes.strip().splitlines():
    m = re.match(r"\[(\d+)\] (.*)", line.strip())
    if not m:
        continue
    n, rest = m.groups()
    rest = html.escape(rest)
    rest = re.sub(r"(https?://[^\s,]+?)(?= \(accessed|,|\s|$)", r'<a href="\1">\1</a>', rest)
    items.append(f'<li id="f{n}" value="{n}">{rest}</li>')

def img(m):
    alt, src = m.group(1), m.group(2)
    data = base64.b64encode((D / src).read_bytes()).decode()
    return f'<figure><img alt="{html.escape(alt)}" src="data:image/png;base64,{data}"><figcaption>{html.escape(alt)}</figcaption></figure>'

body = re.sub(r"!\[([^\]]*)\]\(([^)]+\.png)\)", img, body)
h = markdown.markdown(body, extensions=["tables"])
h = re.sub(r"\[(\d+)\]", r'<a class="c" href="#f\1">[\1]</a>', h)
h = re.sub(r"\[(inferência|não verificado)\]", r'<span class="mk">\1</span>', h)
def lab(m):
    tb = m.group(0)
    heads = [re.sub(r"<[^>]+>", "", x) for x in re.findall(r"<th[^>]*>(.*?)</th>", tb, re.S)]
    def row(rm):
        k = [0]
        def cell(cm):
            i = k[0]; k[0] += 1
            return f'<td data-label="{html.escape(heads[i]) if i < len(heads) else ""}"'
        return re.sub(r"<td", cell, rm.group(0))
    return re.sub(r"<tr>.*?</tr>", row, tb, flags=re.S)
h = re.sub(r"<table>.*?</table>", lab, h, flags=re.S)
h = re.sub(r"<table>", '<div class="t"><table>', h).replace("</table>", "</table></div>")
fontes_html = '<h2 id="fontes">Fontes</h2><ol class="src">' + "".join(items) + "</ol>"

css = """
:root{color-scheme:light dark;--bg:#fff;--fg:#1d1d1f;--mut:#424245;--ln:#d2d2d7;--acc:#0a5fb0;--th:#f2f2f5}
@media (prefers-color-scheme:dark){:root{--bg:#1c1c1e;--fg:#f5f5f7;--mut:#c7c7cc;--ln:#48484a;--acc:#6cb4ff;--th:#2c2c2e}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 -apple-system,BlinkMacSystemFont,system-ui,"SF Pro Text","Segoe UI",Roboto,sans-serif}
main{max-width:980px;margin:0 auto;padding:24px 16px 64px}
h1{font-size:28px;line-height:1.2;margin:8px 0 16px}
h2{font-size:22px;margin:40px 0 12px;padding-top:8px;border-top:1px solid var(--ln)}
h3{font-size:18px;margin:28px 0 8px}h4{font-size:16px;margin:20px 0 8px}
p,li{max-width:72ch;overflow-wrap:break-word}
a{color:var(--acc)}a.c{font-size:.8em;text-decoration:none;vertical-align:super;line-height:0;margin-left:1px;padding:0 1px}
.mk{font-size:.75em;font-weight:600;border:1px solid var(--mut);color:var(--mut);border-radius:4px;padding:0 4px;margin-left:4px;white-space:nowrap}
hr{display:none}
a:focus-visible{outline:3px solid var(--acc);outline-offset:2px;border-radius:2px}
code{font:14px ui-monospace,SFMono-Regular,Menlo,monospace;overflow-wrap:anywhere;background:var(--th);padding:1px 4px;border-radius:4px}
.t{overflow-x:auto;margin:12px 0;border:1px solid var(--ln);border-radius:8px}
table{border-collapse:collapse;font-size:14px;min-width:640px;width:100%}
th,td{border-bottom:1px solid var(--ln);padding:8px;text-align:left;vertical-align:top}
th{background:var(--th);position:sticky;top:0}
figure{margin:16px 0}img{max-width:100%;height:auto;border:1px solid var(--ln);border-radius:8px}
figcaption{font-size:14px;color:var(--mut)}
ol.src{font-size:14px;color:var(--mut);padding-left:3.2em;word-break:break-word}
@media (max-width:600px){.t{border:0;overflow:visible}table,tbody,tr,td{display:block;min-width:0;width:auto}thead{display:none}
tr{border:1px solid var(--ln);border-radius:8px;margin:0 0 12px;padding:4px 8px}td{border:0;padding:4px 0}td:empty{display:none}
td::before{content:attr(data-label);display:block;font-size:12px;font-weight:600;color:var(--mut)}}
@media (max-width:480px){body{font-size:15px}h1{font-size:24px}h2{font-size:20px}main{padding:16px 12px 48px}}
@media (prefers-reduced-motion:reduce){*{scroll-behavior:auto}}
@media (forced-colors:active){.t,img{border-color:CanvasText}}
"""
out = f"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tombolo e a Apple HIG: relatório</title>
<style>{css}</style></head>
<body><main>{h}{fontes_html}</main></body></html>
"""
(D / "relatorio-hig.html").write_text(out, encoding="utf-8")
print(len(out), "bytes")
