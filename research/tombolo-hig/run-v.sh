#!/usr/bin/env bash
# Tombolo redesign from Luisa's FEEDBACK-2 (~/research/agent-studio-v2/ui-v3/FEEDBACK-2.md):
# V build (Opus max; continues from PROGRESS-V.md across weekly quota resets) -> VC review (Sonnet high) -> VD fix (Opus max).
# Up to 3 reviews. Resumable: stages with logs/<stage>.done are skipped; just run this again.
# Stops cleanly when the week reaches TOMBOLO_WEEK_LIMIT (default 97) % used; a timer relaunches it after the reset.
# Launch: systemd-run --user --unit=tombolo-v --collect --setenv=PATH="$PATH" bash ~/research/tombolo-hig/run-v.sh
set -u
T="$HOME/research/tombolo-hig"; REPO="$HOME/research/agent-studio"; LIMIT="${TOMBOLO_WEEK_LIMIT:-97}"
mkdir -p "$T/logs" "$T/review" "$T/V"
exec 9>"$T/logs/run.lock"; flock -n 9 || { echo "another run holds $T/logs/run.lock"; exit 1; }
say() { echo "$(date -Is) $*" | tee -a "$T/logs/pipeline.log"; }
notify() { notify-send -a Hermes "Tombolo redesign" "$1" 2>/dev/null || true; }
week() { hermes usage --provider anthropic 2>&1 | grep -iE 'week' | head -1 | sed -nE 's/.*\(([0-9]+)% used\).*/\1/p'; }
quota() { local w; w=$(week); if [ -n "$w" ] && [ "$w" -ge "$LIMIT" ]; then say "week $w% used >= $LIMIT%; pausing until the reset"; notify "pausado pela cota ($w%)"; exit 0; fi; }
run() {  # stage model prompt-file max-turns [reasoning]
  [ -f "$T/logs/$1.done" ] && { say "skip $1 (done)"; return 0; }
  local eff=(); [ -n "${5:-}" ] && eff=(--reasoning "$5")
  local q="$3" sid="" res=()
  if [ -s "$T/logs/$1.resume" ]; then
    read -r sid q < "$T/logs/$1.resume"; res=(--resume "$sid"); mv "$T/logs/$1.resume" "$T/logs/$1.resumed"
  fi
  [ -f "$T/logs/$1.log" ] && mv "$T/logs/$1.log" "$T/logs/$1.$(date +%H%M).log"
  say "start $1 ($2${5:+, reasoning $5}${sid:+, resumed with $q}; week $(week)% used)"
  (cd "$REPO" && hermes chat "${res[@]}" --query-file "$T/stages/$q" -Q --yolo --provider anthropic -m "$2" "${eff[@]}" --max-turns "$4") \
    > "$T/logs/$1.log" 2>&1
  local rc=$?; say "end $1 rc=$rc"
  # A long session that ends non-zero usually hit --max-turns: count it as done so the next session picks up the work
  # (V resumes from PROGRESS-V.md; the next VC re-checks a cut VD). A fast failure (small log) still stops the run.
  if [ $rc -ne 0 ] && [ "$(stat -c %s "$T/logs/$1.log" 2>/dev/null || echo 0)" -gt 20000 ]; then say "$1 ended early (turn limit or similar); continuing"; rc=0; fi
  [ $rc -eq 0 ] && touch "$T/logs/$1.done"; return $rc
}
need() { [ -s "$T/$1" ] || { say "missing $1; stopping"; notify "parou: faltou $1"; exit 1; }; }
[ "$(git -C "$REPO" branch --show-current)" = hig-macos ] || { say "repo not on hig-macos; stopping"; notify "parou: branch errada"; exit 1; }

for n in 1 2 3 4; do
  [ -s "$T/HANDOFF-V.md" ] && break
  quota
  run "V$n" claude-opus-5-5 V-apply.md 400 max || { notify "falhou no redesign (V$n)"; exit 1; }
done
need HANDOFF-V.md
for i in 1 2 3; do
  if [ ! -f "$T/logs/VC$i.done" ]; then quota; rm -f "$T/review/V-verdict.txt"; fi
  run "VC$i" claude-sonnet-5-5 V-review.md 250 high || { notify "falhou na revisão $i do redesign"; exit 1; }
  [ -f "$T/review/V-verdict-$i.txt" ] || cp "$T/review/V-verdict.txt" "$T/review/V-verdict-$i.txt" 2>/dev/null
  [ -f "$T/review/REVIEW-V-$i.md" ] || cp "$T/review/REVIEW-V.md" "$T/review/REVIEW-V-$i.md" 2>/dev/null
  need "review/V-verdict-$i.txt"
  if grep -qiE '^\s*PASS\s*$' "$T/review/V-verdict-$i.txt"; then say "redesign PASS on review $i"; notify "pronto: revisão $i aprovou o redesign"; exit 0; fi
  [ "$i" -eq 3 ] && break
  quota
  run "VD$i" claude-opus-5-5 V-fix.md 300 max || { notify "falhou na correção $i do redesign"; exit 1; }
done
say "redesign stopped with CHANGES after 3 reviews"; notify "redesign terminou com pendências (review/REVIEW-V.md)"
