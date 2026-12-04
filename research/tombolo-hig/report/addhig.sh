#!/bin/bash
# addhig.sh slug "Title" "YYYY-MM-DD|" "note"  -> registra página HIG do corpus no ledger
L=~/research/tombolo-hig/report/sources.jsonl
S=~/.hermes/skills/research/thought42/scripts/ledger.py
slug=$1; title=$2; d=$3; note=$4
url=$(grep -m1 '^Source:' ~/research/tombolo-hig/corpus/md/$slug.md | sed -E 's/^Source: (\S+).*/\1/')
if [ -z "$d" ]; then d=2026-12-03; note="sem data de mudança na página; corpus de 2026-12-03. $note"; else note="mudança $d; corpus de 2026-12-03. $note"; fi
python3 $S add $L --url "$url" --title "$title" --publisher "Apple, Human Interface Guidelines" --grade A --kind docs --date "$d" --accessed 2026-12-03 --note "$note"
