#!/bin/zsh
# mac-validate.sh: closes the iOS/macOS validation gaps of the agent-studio study (v2, 2026-12-02).
# Run on a Mac with Xcode installed:  zsh mac-validate.sh [--with-idb] [--kotlinconf <path-to-clone>]
# Read-only except: boots/shuts down one simulator, writes results to ~/kmp-mac-validate, and
# (only with --with-idb) installs idb-companion via Homebrew and fb-idb via pip.
# Send back ~/kmp-mac-validate/summary.json and the *.txt files. No personal data is collected.
set -u
OUT=~/kmp-mac-validate; mkdir -p $OUT; : > $OUT/steps.tsv
WITH_IDB=0; KC=""
while [[ $# -gt 0 ]]; do case $1 in --with-idb) WITH_IDB=1;; --kotlinconf) KC=$2; shift;; esac; shift; done
ms() { python3 -c 'import time;print(int(time.time()*1000))'; }
step() {  # step <name> <command...>: records rc and wall time
  local name=$1; shift; local t0=$(ms)
  eval "$@" > $OUT/$name.txt 2>&1; local rc=$?
  local t1=$(ms); printf "%s\t%s\t%s\n" $name $rc $((t1-t0)) | tee -a $OUT/steps.tsv
}
step os 'sw_vers; uname -m; xcodebuild -version; xcode-select -p'
step xcode_apps 'ls "$(xcode-select -p)/Applications/"'          # Simulator.app still shipped? Device Hub?
step device_hub 'mdfind "kMDItemCFBundleIdentifier == *DeviceHub*" ; ls /Applications | grep -i -E "device|simulator"'
step simctl_help 'xcrun simctl help'
step devicectl_help 'xcrun devicectl list devices --help'
step mcpbridge 'xcrun --find mcpbridge && xcrun mcpbridge --help'
step simctl_list 'xcrun simctl list devices available -j'
UDID=$(python3 - <<EOF
import json
d=json.load(open("$OUT/simctl_list.txt"))["devices"]
c=[s for k,v in d.items() if "iOS" in k for s in v if "iPhone" in s["name"]]
print(c[-1]["udid"] if c else "")
EOF
)
echo "udid=$UDID" | tee $OUT/udid.txt
[[ -z $UDID ]] && { echo "no iPhone simulator available"; exit 1; }
step boot "xcrun simctl boot $UDID; xcrun simctl bootstatus $UDID -b"
# per-frame screenshot cost (10 samples) -> polled preview fps ceiling
step screenshot_x10 "for i in {1..10}; do xcrun simctl io $UDID screenshot --type=png $OUT/s\$i.png; done"
step screenshot_size "ls -l $OUT/s1.png; sips -g pixelWidth -g pixelHeight $OUT/s1.png"
# does recordVideo write a playable stream while running, or only on exit?
step record_video "xcrun simctl io $UDID recordVideo --codec h264 --force $OUT/r.mov & p=\$!; sleep 6; ls -l $OUT/r.mov; kill -INT \$p; wait \$p; ls -l $OUT/r.mov"
step io_enumerate "xcrun simctl io $UDID enumerate"
step openurl "xcrun simctl openurl $UDID https://kotlinlang.org"
step log_stream "xcrun simctl spawn $UDID log stream --style compact & p=\$!; sleep 3; kill \$p"
step ui_appearance "xcrun simctl ui $UDID appearance dark; xcrun simctl ui $UDID appearance"
if [[ $WITH_IDB == 1 ]]; then
  step idb_install 'brew tap facebook/fb && brew install idb-companion && pip3 install --user fb-idb'
fi
if command -v idb >/dev/null; then
  step idb_version 'idb --version; idb list-targets'
  step idb_ui_tree "idb ui describe-all --udid $UDID"
  step idb_tap "idb ui tap --udid $UDID 200 400"
  step idb_video "idb video-stream --udid $UDID --format h264 --fps 30 $OUT/idb.h264 & p=\$!; sleep 8; kill \$p; ls -l $OUT/idb.h264"
  command -v ffprobe >/dev/null && step idb_ffprobe "ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=nb_read_frames,width,height -of json $OUT/idb.h264"
fi
# windows on screen (Screen Recording capture target) and Accessibility state
step windows 'osascript -e "tell application \"System Events\" to get name of every process whose background only is false"'
step tcc_note 'echo "Record by hand: did any Screen Recording or Accessibility prompt appear during this run? (yes/no + text)"'
# KMP Run flow on JetBrains/kotlinconf-app (optional): cold iOS build through xcodebuild (triggers Gradle embedAndSign)
if [[ -n $KC && -d $KC ]]; then
  PROJ=$(ls -d $KC/app/iosApp/*.xcodeproj $KC/iosApp/*.xcodeproj 2>/dev/null | head -1)
  step xcode_schemes "xcodebuild -list -project '$PROJ'"
  SCHEME=$(xcodebuild -list -project "$PROJ" 2>/dev/null | awk '/Schemes:/{f=1;next} f&&NF{print $1; exit}')
  step ios_build_cold "xcodebuild -project '$PROJ' -scheme '$SCHEME' -destination 'platform=iOS Simulator,id=$UDID' -derivedDataPath $OUT/dd build"
  APP=$(ls -d $OUT/dd/Build/Products/*-iphonesimulator/*.app 2>/dev/null | head -1)
  BID=$(/usr/libexec/PlistBuddy -c 'Print CFBundleIdentifier' "$APP/Info.plist" 2>/dev/null)
  step ios_install "xcrun simctl install $UDID '$APP'"
  step ios_launch "xcrun simctl launch $UDID $BID"
  step ios_build_noop "xcodebuild -project '$PROJ' -scheme '$SCHEME' -destination 'platform=iOS Simulator,id=$UDID' -derivedDataPath $OUT/dd build"
  sleep 5; step ios_shot_after_launch "xcrun simctl io $UDID screenshot $OUT/kotlinconf-ios.png"
fi
step resources "top -l 1 -stats pid,command,cpu,mem | grep -E 'Simulator|CoreSim|launchd_sim' | head -8"
step shutdown "xcrun simctl shutdown $UDID"
python3 - <<EOF
import json,csv
rows=[dict(name=r[0],rc=int(r[1]),ms=int(r[2])) for r in csv.reader(open("$OUT/steps.tsv"),delimiter="\t")]
json.dump({"steps":rows},open("$OUT/summary.json","w"),indent=1)
print("wrote $OUT/summary.json")
EOF
