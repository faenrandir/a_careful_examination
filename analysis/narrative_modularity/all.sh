#!/usr/bin/env bash
# Reproduce the narrative-threads analysis from the repository root (§V.49).
set -euo pipefail
cd "$(dirname "$0")/../.."
uv run --project analysis/narrative_modularity python analysis/narrative_modularity/modularity.py > /dev/null
uv run --project analysis/narrative_modularity python analysis/narrative_modularity/figures.py
python3 scripts/analysis_standard.py fill-tables narrative_modularity
