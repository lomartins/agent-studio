#!/usr/bin/env bash
# Tombolo x Apple HIG: R report (Opus high) -> B spec+build (Opus max) -> C review (Sonnet high) -> D fix (Opus max) -> C ...
# Up to 3 reviews / 2 fix rounds. Resumable: a stage with logs/<stage>.done is skipped; just run this again.
# Resume a stage that died mid-run: echo "<session-id> <prompt-file>" > logs/<stage>.resume, then relaunch.
# Launch: systemd-run --user --unit=tombolo-hig --collect --setenv=PATH="$PATH" bash ~/research/tombolo-hig/run.sh
set -u
T="$HOME/research/tombolo-hig"; REPO="$HOME/research/agent-studio"
mkdir -p "$T/logs" "$T/review" "$T/report"
exec 9>"$T/logs/run.lock"; flock -n 9 || { echo "another run holds $T/logs/run.lock"; exit 1; }
say() { echo "$(date -Is) $*" | tee -a "$T/logs/pipeline.log"; }
notify() { notify-send -a Hermes "Tombolo HIG" "$1" 2>/dev/null || true; }
run() {  # stage model prompt-file max-turns [reasoning]
  [ -f "$T/logs/$1.done" ] && { say "skip $1 (done)"; return 0; }
  local eff=(); [ -n "${5:-}" ] && eff=(--reasoning "$5")
  local q="$3" sid="" res=()
  if [ -s "$T/logs/$1.resume" ]; then
    read -r sid q < "$T/logs/$1.resume"; res=(--resume "$sid"); mv "$T/logs/$1.resume" "$T/logs/$1.resumed"
    [ -f "$T/logs/$1.log" ] && mv "$T/logs/$1.log" "$T/logs/$1.$(date +%H%M).log"
  fi
  say "start $1 ($2${5:+, reasoning $5}${sid:+, resumed with $q}; $(hermes usage --provider anthropic 2>&1 | grep -iE 'week' | head -1 | sed -E 's/.*\(([0-9]+% used)\).*/week \1/'))"
  (cd "$REPO" && hermes chat "${res[@]}" --query-file "$T/stages/$q" -Q --yolo --provider anthropic -m "$2" "${eff[@]}" --max-turns "$4") \
    > "$T/logs/$1.log" 2>&1
  local rc=$?; say "end $1 rc=$rc"; [ $rc -eq 0 ] && touch "$T/logs/$1.done"; return $rc
}
need() { [ -s "$T/$1" ] || { say "missing $1; stopping"; notify "parou: faltou $1"; exit 1; }; }
[ "$(git -C "$REPO" branch --show-current)" = hig-macos ] || { say "repo not on hig-macos; stopping"; notify "parou: branch errada"; exit 1; }

run R claude-opus-5-5 R-report.md 300 high || { notify "falhou no relatório (R)"; exit 1; }; need report/RELATORIO-HIG.md
run B claude-opus-5-5 B-apply.md 600 max || { notify "falhou na aplicação (B)"; exit 1; }; need HANDOFF-HIG.md
for i in 1 2 3; do
  [ -f "$T/logs/C$i.done" ] || rm -f "$T/review/verdict.txt"
  run "C$i" claude-sonnet-5-5 C-review.md 250 high || { notify "falhou na revisão $i"; exit 1; }
  [ -f "$T/review/verdict-$i.txt" ] || cp "$T/review/verdict.txt" "$T/review/verdict-$i.txt" 2>/dev/null
  [ -f "$T/review/REVIEW-$i.md" ] || cp "$T/review/REVIEW.md" "$T/review/REVIEW-$i.md" 2>/dev/null
  need "review/verdict-$i.txt"
  if grep -qiE '^\s*PASS\s*$' "$T/review/verdict-$i.txt"; then say "PASS on review $i"; notify "pronto: revisão $i aprovou"; exit 0; fi
  [ "$i" -eq 3 ] && break
  run "D$i" claude-opus-5-5 D-fix.md 300 max || { notify "falhou na correção $i"; exit 1; }
done
say "stopped with CHANGES after 3 reviews"; notify "terminou com pendências (review/REVIEW.md)"
