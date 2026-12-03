#!/usr/bin/env bash
# Measure the Android "Run on device" loop for a real KMP app (JetBrains/kotlinconf-app @146e891)
# on the headless AVD: cold build, install, launch, then an incremental change in shared code.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
APP="$HERE/kotlinconf-app"
ADB="$HOME/Android/Sdk/platform-tools/adb -s emulator-5580"
OUT="$HERE/run-loop.txt"
: > "$OUT"
cd "$APP"
echo "sdk.dir=$HOME/Android/Sdk" > local.properties
now() { date +%s.%N; }
el() { python3 -c "print(round($2-$1,1))"; }
log() { echo "$*" | tee -a "$OUT"; }

log "date: $(date '+%F %T %z')  commit: $(git log -1 --format=%h)  host: $(nproc) cores"
# Memory: the user gradle.properties asks -Xmx8g and the project asks kotlin daemon -Xmx4G; a 4 GiB cgroup
# OOM-killed earlier runs silently. Cap both heaps and run this script under systemd-run -p MemoryMax=10G.
GF=(-Dorg.gradle.java.home="$JAVA_HOME" "-Dorg.gradle.jvmargs=-Xmx4g -XX:MaxMetaspaceSize=1g -Dfile.encoding=UTF-8" -Pkotlin.daemon.jvmargs=-Xmx3g --console=plain)
./gradlew "${GF[@]}" clean > "$HERE/gradle-clean.log" 2>&1
log "mode: clean build with --no-build-cache, warm dependency cache; gradle -Xmx4g, kotlin daemon -Xmx3g"
t0=$(now)
./gradlew "${GF[@]}" --no-build-cache :app:androidApp:assembleDebug > "$HERE/gradle-cold.log" 2>&1; rc=$?
t1=$(now); log "cold_build_s: $(el $t0 $t1) rc=$rc"
APK=$(ls -t app/androidApp/build/outputs/apk/debug/*.apk 2>/dev/null | head -1)
log "apk: ${APK#$APP/} size_mb: $(python3 -c "import os;print(round(os.path.getsize('$APK')/1e6,1))" 2>/dev/null)"
[ -z "$APK" ] && exit 1
t0=$(now); $ADB install -r "$APK" >/dev/null 2>&1; t1=$(now); log "install_s: $(el $t0 $t1)"
ACT=$($ADB shell cmd package resolve-activity --brief com.jetbrains.kotlinconf | tail -1 | tr -d '\r')
log "launcher: $ACT"
$ADB shell am force-stop com.jetbrains.kotlinconf
log "$($ADB shell am start -W -n "$ACT" | grep -E 'TotalTime|WaitTime' | tr -d '\r' | tr '\n' ' ')"
sleep 6
"$HERE/venv/bin/python" - <<'EOF'
import sys; sys.path.insert(0, "grpcgen")
EOF
# incremental: touch a shared (commonMain) Kotlin file with a harmless change
F=$(grep -rl --include=*.kt "fun " app/shared/src/commonMain | head -1)
log "incremental_change_file: $F"
echo "// v2 measurement $(date +%s)" >> "$F"
t0=$(now)
./gradlew "${GF[@]}" :app:androidApp:assembleDebug > "$HERE/gradle-incr.log" 2>&1; rc=$?
t1=$(now); log "incremental_build_s (comment in commonMain): $(el $t0 $t1) rc=$rc"
t0=$(now); $ADB install -r "$APK" >/dev/null 2>&1; t1=$(now); log "install_s (incremental): $(el $t0 $t1)"
$ADB shell am force-stop com.jetbrains.kotlinconf
log "$($ADB shell am start -W -n "$ACT" | grep -E 'TotalTime|WaitTime' | tr -d '\r' | tr '\n' ' ')"
t0=$(now)
./gradlew "${GF[@]}" :app:androidApp:assembleDebug > "$HERE/gradle-noop.log" 2>&1
t1=$(now); log "no_change_build_s: $(el $t0 $t1)"
git checkout -- "$F"
log "gradle_tasks_cold: $(grep -cE '^> Task' "$HERE/gradle-cold.log")  up_to_date_noop: $(grep -cE 'UP-TO-DATE' "$HERE/gradle-noop.log")"
log "done"
