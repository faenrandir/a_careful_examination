#!/usr/bin/env bash
# Reproduce the name base-rate analysis from the repository root (§V.49).
set -euo pipefail
cd "$(dirname "$0")/../.."
uv run --project analysis/coincidence_base_rates python analysis/coincidence_base_rates/fetch.py
uv run --project analysis/coincidence_base_rates python analysis/coincidence_base_rates/analyze.py
python3 scripts/analysis_standard.py fill-tables coincidence_base_rates
