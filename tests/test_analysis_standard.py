"""Checks that every analysis under the standard passes its gates (spec/invariants/analyses.md).

§V.49 structure, §V.50 page, §V.51 front_matter, §V.52 numbers, §V.53 tables, §V.54 figures,
§V.55 sizes, §V.56 manifests. Each case runs one gate of scripts/analysis_standard.py over every
analysis directory that holds a pyproject.toml.
"""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("analysis_standard", ROOT / "scripts" / "analysis_standard.py")
std = importlib.util.module_from_spec(spec)
sys.modules["analysis_standard"] = std
spec.loader.exec_module(std)

GATES = {"structure": std.check_structure, "page": std.check_page, "front_matter": std.check_front_matter,
         "numbers": std.check_numbers, "tables": std.check_tables, "figures": std.check_figures,
         "sizes": std.check_sizes, "manifests": std.check_manifests}


@pytest.mark.parametrize("gate", list(GATES))
def test_standard(gate):
    """§V.49-§V.56: every analysis passes the named gate."""
    found = std.analyses()
    assert found, "no analysis holds a pyproject.toml"
    errors = [e for a in found for e in GATES[gate](a)]
    assert not errors, "\n".join(errors)
