#!/bin/sh
# Concatenate the mockup JS in build order and run eslint (no-undef, no-redeclare, ...). Prints file:line per finding.
M=~/research/agent-studio/apps/macos/mockup; cd "$(dirname "$0")"
ORDER=$(python3 -c "import re;s=open('$M/tools/build-mockup.py').read();print(' '.join(eval(re.search(r'JS = (\[.*?\])',s).group(1))))")
mkdir -p .lint; : > .lint/all.js; : > .lint/map.txt; n=0
for f in $ORDER; do p=$M/src/js/$f.js; [ -f "$p" ] || { echo "missing $f.js"; continue; }
  c=$(wc -l < "$p"); echo "$f $((n+1)) $((n+c))" >> .lint/map.txt; cat "$p" >> .lint/all.js; n=$((n+c)); done
~/.hermes/hermes-agent/node_modules/.bin/eslint -c eslint.config.mjs -f json .lint/all.js 2>/dev/null | python3 -c "
import sys, json
m=[l.split() for l in open('.lint/map.txt')]
for r in json.load(sys.stdin):
    for e in r['messages']:
        n=e.get('line',0); f=[x for x in m if int(x[1])<=n<=int(x[2])]
        print(f'{f[0][0] if f else \"?\"}.js:{n-int(f[0][1])+1 if f else n}: {e.get(\"ruleId\")}: {e[\"message\"]}')
"
