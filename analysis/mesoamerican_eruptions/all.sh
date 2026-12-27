#!/usr/bin/env bash
# Reproduce the Mesoamerican eruption analysis from the repository root (§V.49).
set -euo pipefail
cd "$(dirname "$0")/../.."
uv run --project analysis/mesoamerican_eruptions python analysis/mesoamerican_eruptions/fetch.py
uv run --project analysis/mesoamerican_eruptions python analysis/mesoamerican_eruptions/figures.py
