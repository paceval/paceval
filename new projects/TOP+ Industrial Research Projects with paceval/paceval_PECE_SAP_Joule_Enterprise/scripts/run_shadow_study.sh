#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
: "${PACEVAL_LIB:?Export PACEVAL_LIB with your licensed original Linux paceval library}"
export PYTHONPATH="$PWD/src"
export OPENBLAS_NUM_THREADS=1
OUT="${1:-results/sap_shadow_v13}"
mkdir -p "$OUT"
python -m unittest discover -s validation -v 2>&1 | tee "$OUT/native_tests.log"
python -m examples.supplier_shadow_v13 --lib "$PACEVAL_LIB" --out "$OUT" 2>&1 | tee "$OUT/shadow_study.log"
python -m examples.sap_pilot_dossier results/sap_pilot/joint_review_bundle.json --demo --out "$OUT/replayed_original_dossier.json"
