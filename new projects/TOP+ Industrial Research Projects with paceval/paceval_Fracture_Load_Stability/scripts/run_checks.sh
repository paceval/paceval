#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
python3 scripts/prepare_assets.py
python3 validation/verify_archive.py
python3 -m unittest discover -s validation -p 'test_*.py' -v
if [ -n "${PACEVAL_LIB:-}" ]; then
  python3 scripts/smoke_test.py
  python3 scripts/multiaxial_audit_v07.py --require-paceval
  python3 scripts/tinc_validation_v08.py
  python3 scripts/fe_native_bridge_v08.py
else
  echo "Native SDK checks skipped: set PACEVAL_LIB to a separately authorized original shared library."
fi
