#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
LIB="${PACEVAL_LIB:-${1:-}}"
if [[ -z "$LIB" || ! -f "$LIB" ]]; then echo "Supply actual paceval .so as PACEVAL_LIB=/absolute/path/libpaceval_linux_sharedLIB.so" >&2; exit 2; fi
export PACEVAL_LIB="$LIB"
"$ROOT/scripts/run_native.sh" "$LIB" | tee "$ROOT/results/latest_full_check.log"
