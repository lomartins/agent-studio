#!/usr/bin/env bash
# Painel de progresso do agent-studio. Uso: ./status.sh [--watch]
CDIR="$(cd "$(dirname "$0")" && pwd)"
LOGDIR="$CDIR/logs"

G="\033[32m"; Y="\033[33m"; C="\033[36m"; D="\033[90m"; B="\033[1m"; R="\033[0m"

TRACKS="track-chat-a:W1 chat-a:sonnet
track-chat-b:W2 chat-b:sonnet
track-business:W3 business:haiku
track-ide:W4 ide:sonnet
track-devices:W5 devices:deepseek
track-cost:W6 cost:deepseek
track-design:W7 design:sonnet"

idade() {
  [ -f "$1" ] || { echo "-"; return; }
  local agora; agora=$(date +%s)
  local mt; mt=$(stat -c %Y "$1" 2>/dev/null || stat -f %m "$1" 2>/dev/null)
  local s=$(( agora - mt ))
  if [ "$s" -lt 60 ]; then echo "${s}s"; elif [ "$s" -lt 3600 ]; then echo "$(( s / 60 ))m"; else echo "$(( s / 3600 ))h"; fi
}

ultima() {
  local f="$1"
  [ -f "$f" ] || { echo "sem log"; return; }
  grep -v "^\s*$" "$f" 2>/dev/null | tail -1 | cut -c1-90
}

render() {
  local feitos=0 total=8
  echo -e "${B}agent-studio :: progresso da pesquisa${R}  $(date '+%d/%m %H:%M:%S')"
  echo "------------------------------------------------------------"
  while IFS=: read -r track label modelo; do
    [ -z "$track" ] && continue
    local rel="$CDIR/$track/REPORT.md" log="$LOGDIR/$track.log" pidf="$LOGDIR/.pid-$track"
    local st cor detalhe
    local pid=""; [ -f "$pidf" ] && pid=$(cat "$pidf" 2>/dev/null)
    local vivo=0
    if [ -n "$pid" ] && kill -0 "$pid" 2>/dev/null && tr '\0' ' ' < "/proc/$pid/cmdline" 2>/dev/null | grep -q "run.sh"; then
      vivo=1
    fi
    if [ "$vivo" = "1" ]; then
      st="RODANDO"; cor="$C"; detalhe="$(ultima "$log")"
      [ -s "$rel" ] && detalhe="aprofundando REPORT.md (em escrita)"
      [ -f "$CDIR/$track/progress.md" ] && detalhe="$detalhe [checkpoint ok]"
    elif [ -s "$rel" ] && { [ ! -f "$log" ] || [ "$rel" -nt "$log" ] || grep -q "\[ok\] $track" "$log" 2>/dev/null; }; then
      st="PRONTO"; cor="$G"; feitos=$(( feitos + 1 )); detalhe="REPORT.md ok"
    elif [ -f "$log" ] && grep -q "\[erro\]" "$log" 2>/dev/null; then
      st="FALHOU"; cor="$Y"; detalhe="$(ultima "$log")"
    elif [ -f "$log" ] && grep -qiE "aguardando reset|\[limite\]|\[espera\]" "$log" 2>/dev/null; then
      st="AGUARDANDO LIMITE"; cor="$Y"; detalhe="$(ultima "$log")"
    elif [ -f "$log" ]; then
      st="RODANDO"; cor="$C"; detalhe="$(ultima "$log")"
      [ -f "$CDIR/$track/progress.md" ] && detalhe="$detalhe [checkpoint ok]"
      if [[ "$detalhe" == "=== [run]"* ]] && ! pgrep -f "run\.sh" >/dev/null 2>&1; then
        st="PARADO"; cor="$Y"; detalhe="$detalhe sem processo vivo, rode a onda de novo"
      fi
    else
      st="PENDENTE"; cor="$D"; detalhe="ainda nao iniciou"
    fi
    local tent; tent=$(grep -c "tentativa" "$log" 2>/dev/null); tent=${tent:-0}; tent=$(echo "$tent" | head -1)
    printf "%-16s ${cor}%-17s${R} %-14s tent:%-3s há:%-4s\n  └ %s\n" \
      "$label" "$st" "($modelo)" "$tent" "$(idade "$log")" "$detalhe"
  done <<EOF
$TRACKS
EOF
  local srel="$CDIR/synth/FINAL-REPORT.md" slog="$LOGDIR/sintese.log" sst scor sdet
  if [ -s "$srel" ]; then
    sst="PRONTO"; scor="$G"; feitos=$(( feitos + 1 )); sdet="FINAL-REPORT.md ok"
  elif [ -f "$slog" ]; then
    sst="RODANDO"; scor="$C"; sdet="$(ultima "$slog")"
  else
    sst="PENDENTE"; scor="$D"; sdet="aguarda os 7 workers"
  fi
  printf "%-16s ${scor}%-17s${R} %-14s há:%-4s\n  └ %s\n" \
    "W8 sintese" "$sst" "(opus xhigh)" "$(idade "$slog")" "$sdet"
  local pct=$(( feitos * 100 / total )) barra=""
  for _ in $(seq 1 $(( feitos * 20 / total ))); do barra="${barra}#"; done
  printf "\n${B}[%-20s] %d%%  %d/%d entregas${R}\n" "$barra" "$pct" "$feitos" "$total"
  echo -e "${D}logs em $LOGDIR | detalhe: tail -f $LOGDIR/<track>.log${R}"
  local shn; shn=$(ls "$CDIR"/shared/from-*.md 2>/dev/null | wc -l)
  echo -e "${D}memória compartilhada: $shn/7 notas em shared/${R}"
}

if [ "${1:-}" = "--watch" ]; then
  while true; do clear; render; sleep 10; done
else
  render
fi
