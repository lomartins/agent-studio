#!/usr/bin/env bash
# usage: mutate.sh pkg file 'sed-expr' label ; runs in copy only
set -u
cd "$(dirname "$0")/kmp-ai-studio-copy/packages"
pkg=$1; f=$2; expr=$3; label=$4
B="$(mktemp)"; cp "$pkg/$f" "$B"
sed -i -E "$expr" "$pkg/$f"
if cmp -s "$pkg/$f" "$B"; then echo "MUTATION $label: NO CHANGE"; exit 1; fi
out=$(docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp -v "$PWD/..":/w -w "/w/packages/$pkg" swift:latest swift test 2>&1)
cp "$B" "$pkg/$f"
echo "MUTATION $label:"; echo "$out" | grep -E "error:|failed|Executed [0-9]+ tests" | sort -u | head -8
