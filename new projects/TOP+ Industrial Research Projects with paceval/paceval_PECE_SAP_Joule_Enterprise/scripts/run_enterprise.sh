#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH="${PWD}/src"
: "${PACEVAL_LIB:?Set an authorized Linux x86-64 library path}"
OUT="${1:-results/enterprise_reproduction}"
mkdir -p "$OUT"
export OPENBLAS_NUM_THREADS=1
python -m unittest discover -s validation -v 2>&1 | tee "$OUT/unit_tests.log"
python -m examples.text_policy_experiment --rows 16384 --lib "$PACEVAL_LIB" --out "$OUT" | tee "$OUT/run.log"
python -m examples.text_policy_cache --lib "$PACEVAL_LIB" --out "$OUT" | tee "$OUT/cache.log"
python -m examples.verify_text_policy "$OUT/audit_bundle.json" --demo | tee "$OUT/replay.log"
python -m examples.text_policy_repair --lib "$PACEVAL_LIB" --out "$OUT" | tee "$OUT/repair.log"
python -m examples.joint_review_demo --lib "$PACEVAL_LIB" --out "$OUT" | tee "$OUT/joint_review.log"
