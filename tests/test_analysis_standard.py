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


@pytest.mark.parametrize("text, kept", [
    ("published in March 1830, and 32 of them", [32]),
    ("([EMD 2:221](https://x), [2:272](https://y)) said 18", [18]),
    ("dated cal 350–50 B.C. by 14 dates", [14]),
    ("the 41 years centred on AD 34 carry less than 99.1%", [41, 99.1]),
    ("([Panfil 1999](https://doi.org/10.1130/0016-7606(1999)111%3C0204:LHSOTT%3E2.3.CO;2)) and 7", [7]),
    ("on 11 June 1829 and September 1827, nine months", [9]),
    ("ran from 22 to 24 December 2026 in 180 runs", [180]),
    ("in the Book of Mormon 39.2 percent, and Mormon 8 says", [39.2]),
    ("### 3.2 The share rises\n\nin 11 of 15 cases (Section 3.5)", [11, 15]),
])
def test_number_scrub(text, kept):
    """§V.52: references, dates, and links are removed before numbers are matched; results are kept."""
    assert [v for v, _ in std.numbers(text)] == kept


@pytest.mark.parametrize("text, found", [
    ("alpha was {A_ALL} and {HIGH} doctrines", ["{A_ALL}", "{HIGH}"]),
    ("alpha was 0.82; `{A_ALL}` is code", []),
])
def test_placeholders(text, found):
    """§V.52, §B.16: a number's placeholder left on a page is reported."""
    assert std.placeholders(text) == found


@pytest.mark.parametrize("heads, ok", [
    (std.HEADINGS, True),
    (std.HEADINGS + ["Appendix A. Classifications", "Appendix B. Comparison groups", "References"], True),
    (std.HEADINGS + ["Contributions", "References"], True),
    (std.HEADINGS + ["Discussion"], False),
    (std.HEADINGS[:5] + ["References", "6. Reproducing"], False),
    (["References"] + std.HEADINGS, False),
])
def test_back_matter(heads, ok):
    """§V.50: only References, Contributions, and appendices may follow 6. Reproducing."""
    assert std.skeleton_ok(heads) is ok
