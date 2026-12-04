#!/usr/bin/env bash
# One automatic resume of stage B. Waits for the tombolo-hig unit to stop; if HANDOFF-HIG.md is still missing,
# resumes B's own session with stages/B-continue.md (no creation flags: the gateway keeps the session's launch
# policy and refuses differing ones, hermes_cli/gateway_chat.py), then runs run.sh, which skips R and B and goes
# on to review (C) and fixes (D). Runs once; never pushes.
# Launch: systemd-run --user --unit=tombolo-hig-resume --collect --setenv=PATH="$PATH" bash ~/research/tombolo-hig/resume-B.sh
set -u
T="$HOME/research/tombolo-hig"; REPO="$HOME/research/agent-studio"
SID=local-7a7a9342b29d6c71a3bca4c176603d2a11c7f9d729fb54cb1aec6c0aab59449f
say() { echo "$(date -Is) $*" | tee -a "$T/logs/pipeline.log"; }
notify() { notify-send -a Hermes "Tombolo HIG" "$1" 2>/dev/null || true; }
while systemctl --user is-active -q tombolo-hig; do sleep 60; done
sleep 10
[ -s "$T/HANDOFF-HIG.md" ] && { say "autoresume: HANDOFF-HIG.md exists, nothing to resume"; exit 0; }
grep -q 'end B (resumed) rc=0' "$T/logs/pipeline.log" && { say "autoresume: already used once"; notify "B parou de novo; preciso de você"; exit 1; }
pgrep -f 'hermes.*stages/B-(apply|continue)\.md' >/dev/null && { say "autoresume: a B process is still alive"; notify "B ainda vivo; não retomei"; exit 1; }
[ "$(git -C "$REPO" branch --show-current)" = hig-macos ] || { say "autoresume: repo not on hig-macos"; notify "parou: branch errada"; exit 1; }
exec 9>"$T/logs/run.lock"; flock -w 300 9 || { say "autoresume: run.lock busy"; exit 1; }
rm -f "$T/logs/B.done"; [ -f "$T/logs/B.log" ] && [ ! -f "$T/logs/B.first.log" ] && mv "$T/logs/B.log" "$T/logs/B.first.log"
say "autoresume B (session ${SID:0:14}, B-continue.md; $(hermes usage --provider anthropic 2>&1 | grep -iE week | head -1 | sed -E 's/.*\(([0-9]+% used)\).*/week \1/'))"
(cd "$REPO" && hermes chat --resume "$SID" --query-file "$T/stages/B-continue.md" -Q) >> "$T/logs/B.log" 2>&1
rc=$?; say "end B (resumed) rc=$rc"
[ $rc -eq 0 ] || { notify "a retomada do B falhou (rc=$rc)"; exit 1; }
[ -s "$T/HANDOFF-HIG.md" ] || { say "B resumed but HANDOFF-HIG.md is still missing; stopping"; notify "B parou de novo sem terminar"; exit 1; }
touch "$T/logs/B.done"; exec 9>&-
exec bash "$T/run.sh"
