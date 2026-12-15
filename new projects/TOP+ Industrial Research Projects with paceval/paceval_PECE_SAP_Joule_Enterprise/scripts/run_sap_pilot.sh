#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH="${PWD}/src"
: "${PACEVAL_LIB:?Set an authorized Linux x86-64 library path}"
OUT="${1:-results/sap_pilot_reproduction}"
mkdir -p "$OUT"
cp results/enterprise/report.json "$OUT/report.json"
python -m unittest discover -s validation -v 2>&1 | tee "$OUT/unit_tests.log"
python -m examples.joint_review_demo --lib "$PACEVAL_LIB" --out "$OUT" | tee "$OUT/joint_review.log"
python -m examples.sap_pilot_dossier "$OUT/joint_review_bundle.json" --demo --out "$OUT/review_dossier.json" | tee "$OUT/dossier.log"
