#!/usr/bin/env bash
# Reproduce the threading comparison from the repository root (§V.49).
set -euo pipefail
cd "$(dirname "$0")/../.."
uv run --project analysis/threading_comparison python analysis/threading_comparison/fetch_texts.py > /dev/null
uv run --project analysis/threading_comparison python analysis/threading_comparison/compare.py > /dev/null
uv run --project analysis/threading_comparison python analysis/threading_comparison/figures.py
python3 scripts/analysis_standard.py fill-tables threading_comparison
