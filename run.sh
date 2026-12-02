#!/usr/bin/env bash
# agent-studio: one command runs everything (./run.sh).
# Orchestrator Opus 5.5 xhigh; workers Sonnet/Haiku via Anthropic provider,
# DeepSeek via opencode-go. Per-run flags, global config untouched.
# Brief and worker outputs in English; final product UI localized (pt-BR default + en, es).
# Resumable: reruns continue where they stopped via files on disk
# (REPORT.md, findings.json, progress.md, shared/). Every attempt is a fresh
# session with the full brief; the agent rereads the files and goes on.
# Hermes rejects model/provider overrides on --continue, so session resume
# is intentionally not used. FORCE=1 redoes a track.
set -euo pipefail
CDIR="$(cd "$(dirname "$0")" && pwd)"
PROMPT="$CDIR/research-brief.md"
LOGDIR="$CDIR/logs"
mkdir -p "$LOGDIR"

SUBS="anthropic"
OCGO="opencode-go"

MAX_TURNS_W="500"
BUDGET_W="14400"
MAX_TURNS_S="500"
BUDGET_S="21600"
MAX_ATTEMPTS="${MAX_ATTEMPTS:-50}"
RETRY_BASE="${RETRY_BASE:-180}"
RETRY_MAX="${RETRY_MAX:-900}"
FORCE="${FORCE:-0}"

[ -f "$PROMPT" ] || { echo "Falta $PROMPT"; exit 1; }

# Saida com codigo 0 mas com sinal FORTE de cota: exige termo de cota E termo
# de erro na mesma linha, para nao confundir prosa do worker (ex.: texto
# sobre "rateLimits") com erro real do provider.
eh_cota_forte() {
  grep -iE "429|rate.?limit|RESOURCE_EXHAUSTED|quota|overloaded|capacity|try again later" "$1" 2>/dev/null \
    | grep -qiE "error|exceed|exhaust|denied|insufficient|too many|temporar|unavailable|try again"
}

# Falha real (codigo != 0): rede, timeout ou 5xx entram em backoff.
eh_retentavel() {
  grep -qiE "timeout|timed out|connection|econn|socket|dns|eai_again|fetch failed|network|offline|50[234]|bad gateway|service unavailable|gateway timeout" "$1" 2>/dev/null
}

espera_backoff() {
  local n="$1"
  local espera=$(( RETRY_BASE * n ))
  [ "$espera" -gt "$RETRY_MAX" ] && espera="$RETRY_MAX"
  echo "[espera] dorme ${espera}s e continua sozinho"
  sleep "$espera"
}

run_pinned() {
  # track provider model reasoning max_turns budget foco
  local track="$1" prov="$2" model="$3" reas="$4" mt="$5" budget="$6" foco="$7"
  local dir="$CDIR/$track"
  mkdir -p "$dir" "$LOGDIR"
  if [ "$FORCE" = "0" ] && [ -s "$dir/REPORT.md" ] && [ -s "$dir/findings.json" ]; then
    echo "[pula] $track já pronto, FORCE=1 para refazer"
    return 0
  fi
  local tmp="$LOGDIR/.prompt-$track.md"
  local log="$LOGDIR/$track.log" att="$LOGDIR/.att-$track.log"
  {
    cat "$PROMPT"
    printf '\n\n## WORKER FOCUS (%s)\n%s\n\nRules: write only inside %s/ as REPORT.md, sources.md and findings.json, all in English. Cite real files and commits. Mark inference as [INFERENCE] and say how to validate. Log rounds, tokens and cost.\n' "$track" "$foco" "$track"
    printf '\n## SHARED MEMORY (blackboard)\nBefore anything else, read every shared/from-*.md file. Keep your own shared/from-%s.md updated with key findings, decisions, defined terms and open questions for other tracks. Before finalizing REPORT.md, reread all shared files and resolve or flag conflicts. Never edit another track file.\n' "$track"
    printf '\n## CHECKPOINT AND RESUME (mandatory)\nThis run may be a retry after reboot, network drop or quota wait. Before starting, read everything already in %s/ (progress.md, partial REPORT.md, findings.json, sources.md) and continue where it stopped, never redo done work. Summarize the recovered state in 5 lines and go on. After each finished step, write %s/progress.md with: done so far, what is missing, next steps, decisions made.\n' "$track" "$track"
  } > "$tmp"
  : > "$log"
  local n=1
  while [ "$n" -le "$MAX_ATTEMPTS" ]; do
    echo "=== [run] $track tentativa $n ($prov/$model $reas) ===" >> "$log"
    if hermes chat --query-file "$tmp" \
        --provider "$prov" -m "$model" \
        --reasoning "$reas" --max-turns "$mt" --run-budget "$budget" -Q \
        > "$att" 2>&1; then
      cat "$att" >> "$log"
      if eh_cota_forte "$att"; then
        echo "[limite] $track cota esgotada no meio do run, aguardando e retomando..." | tee -a "$log"
      else
        echo "[ok] $track" | tee -a "$log"; return 0
      fi
    else
      cat "$att" >> "$log"
      if eh_retentavel "$att"; then
        echo "[limite] $track erro de cota ou rede, aguardando e retomando..." | tee -a "$log"
      else
        echo "[erro] $track falhou sem ser cota ou rede, ver $log"; return 1
      fi
    fi
    espera_backoff "$n"
    n=$(( n + 1 ))
  done
  echo "[desiste] $track apos $MAX_ATTEMPTS tentativas, ver $log"
  return 1
}

onda1() {
  run_pinned "track-chat-a" "$SUBS" "claude-sonnet-5-5" "high" "$MAX_TURNS_W" "$BUDGET_W" \
    "W1 Paperclip plus OpenBot. Reverse engineer chat, system design and agents." &
  echo $! > "$LOGDIR/.pid-track-chat-a"
  run_pinned "track-chat-b" "$SUBS" "claude-sonnet-5-5" "high" "500" "$BUDGET_W" \
    "W2 Claude Desktop, Codex, Coucou. Same template as W1." &
  echo $! > "$LOGDIR/.pid-track-chat-b"
  run_pinned "track-business" "$SUBS" "claude-haiku-5-5" "medium" "$MAX_TURNS_W" "$BUDGET_W" \
    "W3 Claude, OpenAI, Copilot plans. Propose 3 Business plans with seats, BYOK, billing and compliance." &
  echo $! > "$LOGDIR/.pid-track-business"
  wait
}

onda2() {
  run_pinned "track-ide" "$SUBS" "claude-sonnet-5-5" "high" "500" "$BUDGET_W" \
    "W4 VSCode in depth (layout, Extensions API, LSP, DAP, webviews) plus Android Studio and Xcode with KMP lens. What to simplify for KMP devs." &
  echo $! > "$LOGDIR/.pid-track-ide"
  run_pinned "track-devices" "$OCGO" "deepseek-v4-pro" "medium" "$MAX_TURNS_W" "$BUDGET_W" \
    "W5 Embed Android emulator via ADB and scrcpy and iOS via simctl. Commands, latency, Apple limits." &
  echo $! > "$LOGDIR/.pid-track-devices"
  run_pinned "track-cost" "$OCGO" "deepseek-v4-pro" "medium" "$MAX_TURNS_W" "$BUDGET_W" \
    "W6 Cost and performance. Routing, cache, quotas, metering and economical defaults." &
  echo $! > "$LOGDIR/.pid-track-cost"
  wait
}

onda3() {
  run_pinned "track-design" "$SUBS" "claude-sonnet-5-5" "high" "$MAX_TURNS_W" "$BUDGET_W" \
    "W7 Design, stone and jewel palette, 1440px macOS layout, self-contained mockup in apps/macos/mockup/index.html with inline CSS and JS, SVG mascot in 3 moods." &
  echo $! > "$LOGDIR/.pid-track-design"
  wait
}

run_sintese() {
  local tmp="$LOGDIR/.prompt-sintese.md"
  local log="$LOGDIR/sintese.log" att="$LOGDIR/.att-sintese.log"
  mkdir -p "$CDIR/synth"
  if [ "$FORCE" = "0" ] && [ -s "$CDIR/synth/FINAL-REPORT.md" ]; then
    echo "[pula] sintese já pronta, FORCE=1 para refazer"
    return 0
  fi
  for t in track-chat-a track-chat-b track-business track-ide track-devices track-cost track-design; do
    [ -f "$CDIR/$t/REPORT.md" ] || echo "[aviso] faltando $t/REPORT.md"
  done
  {
    cat "$PROMPT"
    printf '\n\n## SYNTHESIS W8 (Opus orchestrator)\nMerge the 7 tracks into synth/FINAL-REPORT.md, all in English. Read all shared/from-*.md as common memory. Resolve conflicts by cited source code, mark the loser as [SUPERSEDED]. Generate docs/adr/ with 11 ADRs, specs per milestone M0 to M9 and an MVP plan for 1000 developers.\n'
    printf '\n## CHECKPOINT AND RESUME (mandatory)\nThis run may be a retry. Read synth/progress.md and the 7 tracks before starting and continue where it stopped. After each finished section, update synth/progress.md.\n'
  } > "$tmp"
  : > "$log"
  local n=1
  while [ "$n" -le "$MAX_ATTEMPTS" ]; do
    echo "=== [run] sintese tentativa $n (opus xhigh) ===" >> "$log"
    if hermes chat --query-file "$tmp" \
        --provider "$SUBS" -m "claude-opus-5-5" \
        --reasoning "xhigh" --max-turns "$MAX_TURNS_S" --run-budget "$BUDGET_S" -Q \
        > "$att" 2>&1; then
      cat "$att" >> "$log"
      if eh_cota_forte "$att"; then
        echo "[limite] sintese aguardando e retomando..." | tee -a "$log"
      else
        echo "[ok] sintese" | tee -a "$log"; return 0
      fi
    else
      cat "$att" >> "$log"
      if eh_retentavel "$att"; then
        echo "[limite] sintese aguardando e retomando..." | tee -a "$log"
      else
        echo "[erro] sintese falhou sem ser cota ou rede, ver $log"; return 1
      fi
    fi
    espera_backoff "$n"
    n=$(( n + 1 ))
  done
  echo "[desiste] sintese apos $MAX_ATTEMPTS tentativas"
  return 1
}

sintese() { run_sintese; }

case "${1:-all}" in
  --onda1) onda1 ;;
  --onda2) onda2 ;;
  --onda3) onda3 ;;
  --sintese) sintese ;;
  all|"") onda1; onda2; onda3; sintese ;;
  *) echo "Uso: $0 [--onda1|--onda2|--onda3|--sintese]"; exit 1 ;;
esac
