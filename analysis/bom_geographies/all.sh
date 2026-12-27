#!/usr/bin/env bash
# Reproduce the proposed-geographies analysis from the repository root (§V.49).
set -euo pipefail
cd "$(dirname "$0")/../.."
uv run --project analysis/bom_geographies python analysis/bom_geographies/fetch.py
uv run --project analysis/bom_geographies python analysis/bom_geographies/summarize.py
python3 scripts/analysis_standard.py fill-tables bom_geographies
