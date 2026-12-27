#!/usr/bin/env bash
# Reproduce the classification survey from the repository root (§V.49). verify_quotes.py, which
# re-fetches the quotations from the web and writes nothing, is run separately (§I.7).
set -euo pipefail
cd "$(dirname "$0")/../.."
uv run --project analysis/mormonism_classification python analysis/mormonism_classification/survey.py
uv run --project analysis/mormonism_classification python analysis/mormonism_classification/figures.py
python3 scripts/analysis_standard.py fill-tables mormonism_classification
