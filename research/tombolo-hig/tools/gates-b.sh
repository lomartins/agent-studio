#!/usr/bin/env bash
# Stage B gate run (COMMON gates 1 to 7 plus privacy). Writes logs/gates-b.log; exit 0 only if every gate is green.
set -u
T=~/research/tombolo-hig; R=~/research/agent-studio; M=$R/apps/macos/mockup
L=$T/logs/gates-b.log; : > "$L"; fail=0
say() { echo "$*" | tee -a "$L"; }
run() { local name=$1; shift; if "$@" >> "$L" 2>&1; then say "PASS $name"; else say "FAIL $name"; fail=1; fi; }
# shots.py prints one audit line per config (over= small= miss= ... sec<24=) and a console count; any non-zero is a failure
shots() { local name=$1; shift; local o; o=$(python3 tools/shots.py "$@" 2>&1); local rc=$?; echo "$o" >> "$L"
  local bad; bad=$(echo "$o" | grep -E "over=" | grep -cE "=[1-9]"); local con; con=$(echo "$o" | grep -E "^console:" | grep -cvE "^console: 0 ")
  local n; n=$(echo "$o" | grep -cE "over=")
  if [ $rc = 0 ] && [ "$bad" = 0 ] && [ "$con" = 0 ] && [ "$n" -gt 0 ]; then say "PASS $name ($n audit lines, 0 failures, 0 console errors)"; else say "FAIL $name (rc=$rc bad=$bad console=$con lines=$n)"; fail=1; fi; }

cd "$M" || exit 2
run "1 build" python3 tools/build-mockup.py
cp index.html "$TMPDIR/gate-index-1.html"
run "1 build again" python3 tools/build-mockup.py
run "1 build zero diff" cmp index.html "$TMPDIR/gate-index-1.html"
c=$(python3 tools/contrast.py 2>&1 | tail -1); say "contrast: $c"
case "$c" in *" 0 fails"*) say "PASS 2 contrast";; *) say "FAIL 2 contrast"; fail=1;; esac
lint=$(bash "$T/tools/lint-mockup.sh" 2>&1); [ -z "$lint" ] && say "PASS 3 lint (no output)" || { say "FAIL 3 lint"; echo "$lint" >> "$L"; fail=1; }

cd "$T" || exit 2
rm -rf shots/after/*.png shots/after/audit.json shots/after/emu
shots "4 shots (16 configs incl. dark system appearance)" shots/after \
  en:studio-light:1440x900 en:studio-dark:1440x900 pt-BR:studio-light:1440x900 en:tokyo-night:1440x900 en:nord:1440x900 \
  en:github-light:1440x900 en:studio-dark:1180x800 en:studio-light:390x844 \
  en:studio-dark:1440x900:dark en:tokyo-night:1440x900:dark en:nord:1440x900:dark en:studio-dark:1180x800:dark \
  en:auto:1440x900:dark pt-BR:studio-dark:390x844:dark pt-BR:studio-light:1180x800 en:github-light:1440x900:light
shots "6 emulation shots (9 configs)" shots/after/emu \
  en:studio-light:1440x900:rt en:studio-light:1440x900:hc en:studio-light:1440x900:fc en:studio-light:1440x900:rm \
  en:studio-light:1440x900:inactive en:studio-dark:1440x900:dark+inactive en:studio-dark:1440x900:dark+rt \
  en:studio-dark:1440x900:dark+hc en:studio-dark:1440x900:dark+fc
run "5 interact en studio-light" python3 tools/interact.py shots/after/interact --lang en --theme studio-light
run "5 interact pt-BR studio-dark" python3 tools/interact.py shots/after/interact-ptbr --lang pt-BR --theme studio-dark

cd "$R" || exit 2
run "7 docs" python3 scripts/build-docs.py
for f in docs/index.html docs/mockup.html; do cp "$f" "$TMPDIR/gate-$(basename "$f")"; done
run "7 docs again" python3 scripts/build-docs.py
run "7 docs zero diff" sh -c "cmp docs/index.html $TMPDIR/gate-index.html && cmp docs/mockup.html $TMPDIR/gate-mockup.html"
p1=$(git grep -nE "/home/|/tmp/[a-z]" -- . | grep -v /data/local/tmp/ | wc -l)
p2=$(git grep --untracked -nE "/home/|/tmp/[a-z]" -- . | grep -v /data/local/tmp/ | wc -l)
[ "$p1$p2" = "00" ] && say "PASS privacy (0 and 0)" || { say "FAIL privacy ($p1 tracked, $p2 untracked)"; fail=1; }
grep -E "checks pass|^FAIL [A-Z]" "$L" | tail -8
say "RESULT $([ $fail = 0 ] && echo GREEN || echo RED)"
exit $fail
