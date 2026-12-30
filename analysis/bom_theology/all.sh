#!/usr/bin/env bash
# Reproduce the theology catalogue's outputs from the repository root (§V.49, §T.37, §T.38, §T.39).
set -euo pipefail
# The surprise ratings (surprise.py) are model runs, saved under review/surprise/ and not rerun here.
cd "$(dirname "$0")/../.."
uv run --project analysis/bom_theology python analysis/bom_theology/fetch.py
uv run --project analysis/bom_theology python analysis/bom_theology/verify.py
uv run --project analysis/bom_theology python analysis/bom_theology/links.py
uv run --project analysis/bom_theology python analysis/bom_theology/build.py > /dev/null
python3 scripts/analysis_standard.py fill-tables bom_theology
uv run --project analysis/bom_theology python analysis/bom_theology/figures.py
uv run --project analysis/bom_theology python analysis/bom_theology/deck.py
