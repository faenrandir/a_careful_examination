#!/usr/bin/env bash
# Reproduce the internal-repeat and forward-reference measurements from the repository root (§V.49).
# measure.py downloads the two Project Gutenberg texts into analysis/coincidence_base_rates/cache/
# on first use, through that analysis's fetch.cached().
set -euo pipefail
cd "$(dirname "$0")/../.."
uv run --project analysis/challenge_measurements python analysis/challenge_measurements/measure.py
uv run --project analysis/challenge_measurements python analysis/challenge_measurements/chiasm.py
python3 scripts/analysis_standard.py fill-tables challenge_measurements
