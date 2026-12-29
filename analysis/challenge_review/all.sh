#!/usr/bin/env bash
# Recompute the blind review's results from its recorded replies, from the repository root (§V.49).
# The referee runs themselves (run_review.py) call language models and are not repeated here; their
# replies are recorded inputs, listed with their prompts' hashes in each round's folder.
set -euo pipefail
cd "$(dirname "$0")/../.."
for round in phase1 phase3 recheck1 recheck2 recheck3 recheck4 recheck5 recheck6 recheck7 recheck8; do
  uv run --project analysis/challenge_review python analysis/challenge_review/aggregate.py "$round" > /dev/null
done
uv run --project analysis/challenge_review python analysis/challenge_review/summarize.py
python3 scripts/analysis_standard.py fill-tables challenge_review
