#!/usr/bin/env bash
# Reproduce the documentary-record analysis from the repository root (§V.49).
set -euo pipefail
cd "$(dirname "$0")/../.."
uv run --project analysis/bom_origin_record python analysis/bom_origin_record/emd_toc.py
uv run --project analysis/bom_origin_record python analysis/bom_origin_record/summarize.py
python3 scripts/analysis_standard.py fill-tables bom_origin_record
