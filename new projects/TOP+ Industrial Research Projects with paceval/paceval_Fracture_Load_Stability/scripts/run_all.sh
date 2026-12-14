#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
python3 scripts/prepare_assets.py
export PYTHONPATH="$PWD/src:$PWD${PYTHONPATH:+:$PYTHONPATH}"
# This reproduces the historical synthetic FE pipeline and modifies results/ and graph files.
# Run only in a COPY of the repository, with the original authorized SDK.
python3 src/benchmark.py
python3 src/geometry_sensitivity.py
python3 src/additional.py
python3 validation/verify_archive.py
