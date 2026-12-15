#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH="${PWD}/src"
: "${PACEVAL_LIB:?Set PACEVAL_LIB to the absolute path of an authorized Linux x86-64 SDK library}"
OUT="${1:-results/reproduction}"
mkdir -p "$OUT" build
export OPENBLAS_NUM_THREADS=1
python -m unittest discover -s validation -v 2>&1 | tee "$OUT/test_log.txt"
python -m examples.run_demo --lib "$PACEVAL_LIB" --out "$OUT/demo" | tee "$OUT/demo_log.txt"
python -m examples.verify_bundle "$OUT/demo/audit_bundle.json" | tee -a "$OUT/demo_log.txt"
python -m examples.experiment --lib "$PACEVAL_LIB" --out "$OUT" | tee "$OUT/experiment_log.txt"
python -m examples.active_experiment --lib "$PACEVAL_LIB" --out "$OUT/active_utility.csv" | tee "$OUT/active_log.txt"
python -m examples.cross_domain --lib "$PACEVAL_LIB" --out "$OUT/cross_domain.json" | tee "$OUT/cross_domain_log.txt"
python -m examples.adapter_demo --lib "$PACEVAL_LIB" --out "$OUT/adapter.json" | tee "$OUT/adapter_log.txt"
python -m examples.score_llm src/examples/llm_fixture.jsonl --out "$OUT/llm_fixture_metrics.json" | tee "$OUT/llm_fixture_log.txt"
g++ -O2 -std=c++17 src/cpp/pece_demo.cpp -ldl -o build/pece_demo
build/pece_demo "$PACEVAL_LIB" | tee "$OUT/cpp_demo.txt"
g++ -O3 -std=c++17 src/cpp/benchmark.cpp -ldl -o build/benchmark
build/benchmark "$PACEVAL_LIB" | tee "$OUT/cpp_performance.csv"
python data/legacy/demo.py --library "$PACEVAL_LIB" --out "$OUT/legacy_rerun" --seed-offset 0 | tee "$OUT/legacy_rerun_log.txt"
