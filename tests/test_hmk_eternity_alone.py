"""The eternity-alone analysis's data are complete, and its outputs come from that data.

Standard library and pytest only (§C.6): the stdlib module `weights.py` is imported here, and the
matplotlib figure script never is. Its figures are checked through the input hash they carry.
"""

import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "analysis" / "hmk_eternity_alone"))

import weights  # noqa: E402


def test_evidence_rows_are_complete_and_quote_the_letter():
    """§V.16: every row uses the codebook, every letter quote occurs once, clusters bound their rows."""
    errors = weights.validate(weights.load())
    assert not errors, "\n".join(errors)


def test_validation_catches_a_misquoted_letter_row():
    """§V.16: a letter quote that is not in the transcript fails validation."""
    data = weights.load()
    data["evidence.csv"] = [dict(r) for r in data["evidence.csv"]]
    row = next(r for r in data["evidence.csv"] if r["id"] == "L14")
    row["quote"] = "The step I now am taking is for eternity alone"
    assert any("L14 quote" in e for e in weights.validate(data))


def test_validation_catches_a_cluster_heavier_than_its_rows():
    """§V.16: a cluster weight above the product of its rows fails validation."""
    data = weights.load()
    data["clusters.csv"] = [dict(c) for c in data["clusters.csv"]]
    belief = next(c for c in data["clusters.csv"] if c["cluster"] == "belief")
    belief["weight"] = belief["high"] = "9.0"
    assert any("belief weight must lie between" in e for e in weights.validate(data))


def test_results_regenerate_from_inputs():
    """§V.17: weights.py reproduces results.csv, summary.csv and table.csv byte for byte."""
    for name, text in weights.outputs(weights.load()).items():
        checked_in = (weights.DATA_DIR / name).read_text(encoding="utf-8")
        assert checked_in == text, f"{name} is stale; run python3 analysis/hmk_eternity_alone/weights.py"


def test_figures_carry_current_input_hash():
    """§V.18: every figure of the analysis was drawn from the checked-in inputs."""
    figures = sorted(weights.DATA_DIR.glob("fig*.svg"))
    assert len(figures) >= 3, "missing figures; run uv run analysis/hmk_eternity_alone/figures.py"
    current = weights.input_hash()
    for fig in figures:
        found = re.search(r"input-sha256: ([0-9a-f]{64})", fig.read_text(encoding="utf-8"))
        assert found, f"{fig.name} carries no input hash"
        assert found.group(1) == current, (
            f"{fig.name} was drawn from other data; run uv run analysis/hmk_eternity_alone/figures.py"
        )
