#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
LIB="${PACEVAL_LIB:-${1:-}}"
if [[ -z "$LIB" || ! -f "$LIB" ]]; then echo 'Provide original SDK shared library via PACEVAL_LIB=/absolute/path/libpaceval_linux_sharedLIB.so' >&2; exit 2; fi
mkdir -p "$ROOT/results/baseline" "$ROOT/results/watchdog_required" "$ROOT/.build"
g++ -std=c++17 -O2 -Wall -Wextra -Wpedantic "$ROOT/src/cryptoshield.cpp" -o "$ROOT/.build/cryptoshield" -ldl
"$ROOT/.build/cryptoshield" "$LIB" "$ROOT/data/baseline.policy" "$ROOT/results/baseline"
"$ROOT/.build/cryptoshield" "$LIB" "$ROOT/data/watchdog_required.policy" "$ROOT/results/watchdog_required"
python3 "$ROOT/validation/independent_audit.py" "$ROOT"

"$ROOT/.build/cryptoshield" "$LIB" "$ROOT/data/watchdog_required.policy" "$ROOT/results/watchdog_required" --ratio-sweep
"$ROOT/.build/cryptoshield" "$LIB" "$ROOT/data/watchdog_required.policy" "$ROOT/results/watchdog_required" --ratio-sweep-signed
"$ROOT/.build/cryptoshield" "$LIB" "$ROOT/data/watchdog_required.policy" "$ROOT/results/watchdog_required" --certificate-selftest
python3 "$ROOT/validation/policy_cutsets.py"
python3 -m unittest discover -s "$ROOT/validation" -p "test_*.py" -v
python3 "$ROOT/validation/ratio_sweep_audit.py"
python3 "$ROOT/validation/generate_certification_summary.py"
python3 "$ROOT/scripts/regtest_probe.py" || { rc=$?; if [[ "$rc" != 77 ]]; then exit "$rc"; fi; }
