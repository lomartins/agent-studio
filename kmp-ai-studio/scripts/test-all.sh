#!/usr/bin/env bash
# Runs every check in the repo: Swift package tests, mockup i18n test, palette contrast.
# macOS: uses the local `swift`. Linux: uses Docker image swift:latest.
# Usage: scripts/test-all.sh [--keep-build]
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
KEEP_BUILD=0
[[ "${1:-}" == "--keep-build" ]] && KEEP_BUILD=1

PACKAGES=(agent genui devices i18n)
declare -a ROWS=()
FAILED=0

run_swift_test() {
  local pkg="$1"
  if command -v swift >/dev/null 2>&1; then
    (cd "$ROOT/packages/$pkg" && swift test 2>&1)
  else
    docker run --rm --user "$(id -u):$(id -g)" -e HOME=/tmp \
      -v "$ROOT":/w -w "/w/packages/$pkg" swift:latest swift test 2>&1
  fi
}

for pkg in "${PACKAGES[@]}"; do
  if [[ ! -f "$ROOT/packages/$pkg/Package.swift" ]]; then
    ROWS+=("$(printf '%-12s %-5s %s' "$pkg" WARN 'no Package.swift, skipped')")
    continue
  fi
  echo ">>> swift test: packages/$pkg"
  log="$(mktemp)"
  if run_swift_test "$pkg" >"$log"; then status=PASS; else status=FAIL; FAILED=1; fi
  # XCTest summary line; the last one is the aggregate for all suites.
  summary="$(grep -E 'Executed [0-9]+ tests?, with [0-9]+ failures?' "$log" | tail -1 | sed -E 's/.*(Executed [0-9]+ tests?, with [0-9]+ failures?).*/\1/' || true)"
  if [[ -z "$summary" ]]; then
    summary="no XCTest summary found (see log below)"
    status=FAIL; FAILED=1
  elif [[ "$summary" =~ Executed\ 0\ tests ]]; then
    status=FAIL; FAILED=1; summary="$summary (zero tests discovered)"
  fi
  if [[ "$status" == FAIL ]]; then tail -30 "$log"; fi
  rm -f "$log"
  ROWS+=("$(printf '%-12s %-5s %s' "$pkg" "$status" "$summary")")
done

MOCKUP="$ROOT/apps/macos/mockup"
echo ">>> mockup i18n test"
if out="$(python3 "$MOCKUP/src/test_i18n.py" 2>&1)"; then status=PASS; else status=FAIL; FAILED=1; echo "$out"; fi
ROWS+=("$(printf '%-12s %-5s %s' mockup-i18n "$status" "$(echo "$out" | tail -1)")")

echo ">>> palette contrast"
if out="$(python3 "$MOCKUP/tools/contrast.py" 2>&1)"; then status=PASS; else status=FAIL; FAILED=1; echo "$out"; fi
ROWS+=("$(printf '%-12s %-5s %s' contrast "$status" "$(echo "$out" | tail -1)")")

if [[ "$KEEP_BUILD" -eq 0 ]]; then
  for pkg in "${PACKAGES[@]}"; do rm -rf "$ROOT/packages/$pkg/.build"; done
fi

echo
echo "=== summary ==="
printf '%s\n' "${ROWS[@]}"
exit "$FAILED"
