#!/bin/bash
# Serve da pesquisa: relatorio final + mockup. Uso: ./serve.sh (http://localhost:8765)
set -euo pipefail
CDIR="$(cd "$(dirname "$0")" && pwd)"
SITE="$CDIR/site"
PORT=8771
mkdir -p "$SITE"
cp "$CDIR/apps/macos/mockup/index.html" "$SITE/mockup.html"
cp "$CDIR/docs/assets/favicon.svg" "$SITE/favicon.svg"
sed -i 's|<head>|<head><link rel="icon" type="image/svg+xml" href="favicon.svg">|' "$SITE/mockup.html"
python3 - "$CDIR/synth/FINAL-REPORT.md" "$SITE/report.html" <<'EOF'
import markdown, sys
src, dst = sys.argv[1], sys.argv[2]
md = open(src, encoding='utf-8').read()
body = markdown.markdown(md, extensions=['toc', 'tables', 'fenced_code', 'codehilite'])
open(dst, 'w', encoding='utf-8').write(f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" type="image/svg+xml" href="favicon.svg">
<title>FINAL-REPORT — agent-studio research</title>
<style>:root{{color-scheme:dark}}body{{background:#0d1117;color:#e6edf3;font-family:system-ui,sans-serif;max-width:960px;margin:0 auto;padding:24px;line-height:1.6}}a{{color:#58a6ff}}pre{{background:#161b22;padding:12px;overflow:auto;border-radius:6px}}code{{background:#161b22;padding:2px 5px;border-radius:4px}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #30363d;padding:6px 10px}}img{{max-width:100%}}</style>
</head><body><p><a href="/">← index</a></p>{body}</body></html>""")
print("report.html ok")
EOF
cat > "$SITE/index.html" <<'EOF'
<!doctype html><html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<link rel="icon" type="image/svg+xml" href="favicon.svg">
<title>agent-studio — pesquisa</title>
<style>:root{color-scheme:dark}body{background:#0d1117;color:#e6edf3;font-family:system-ui,sans-serif;max-width:720px;margin:60px auto;padding:0 24px}h1{font-size:28px}a.card{display:block;background:#161b22;border:1px solid #30363d;border-radius:10px;padding:20px;margin:16px 0;color:inherit;text-decoration:none}a.card:hover{border-color:#58a6ff}a.card b{font-size:18px}a.card span{color:#8b949e}</style>
</head><body><h1>agent-studio — resultado da pesquisa</h1>
<a class="card" href="report.html"><b>FINAL-REPORT</b><br><span>relatório de síntese (8 workers)</span></a>
<a class="card" href="mockup.html"><b>Mockup macOS</b><br><span>protótipo do app (W7)</span></a>
</body></html>
EOF
echo "site em $SITE — servindo na porta $PORT"
cd "$SITE" && exec python3 -m http.server "$PORT"
