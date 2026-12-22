"""Checks on the name base-rate analysis (spec/invariants/name_rates.md)."""

from __future__ import annotations

import hashlib
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "static" / "documents" / "coincidence_base_rates"
INPUTS = ["bom_names.csv", "bom_stem_verses.csv", "bom_windows.csv", "egyptian_names.csv",
          "geonames_tokens.tsv", "oahspe_names.csv", "strongs_roots.csv", "bom_verse_stems.csv",
          "bom_lands.csv", "kjv_names.csv"]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_extracts_match_sources():
    """§V.41: every extract is listed in sources.toml and matches its recorded hash."""
    files = tomllib.loads((DATA / "sources.toml").read_text())["file"]
    listed = {f["name"]: f for f in files}
    assert set(INPUTS) <= set(listed), set(INPUTS) - set(listed)
    for name, f in listed.items():
        assert (DATA / name).exists(), name
        assert sha(DATA / name) == f["sha256"], f"{name} changed since fetch.py recorded it"


def test_figures_carry_current_input_hash():
    """§V.42: the figure manifest and SVG stamps match the current extracts and outputs."""
    h = hashlib.sha256()
    for name in INPUTS:
        h.update(name.encode() + b"\0" + (DATA / name).read_bytes() + b"\0")
    digest = h.hexdigest()
    lines = (DATA / "figures.sha256").read_text().splitlines()
    assert lines[0] == f"input {digest}", "redraw with analyze.py"
    outputs = []
    for line in lines[1:]:
        value, name = line.split("  ", 1)
        outputs.append(name)
        assert sha(DATA / name) == value, f"{name} differs from the manifest"
    svgs = [o for o in outputs if o.endswith(".svg")]
    assert len(svgs) == 3
    for name in svgs:
        stamp = re.search(r"<!-- input-sha256: ([0-9a-f]{64}) -->", (DATA / name).read_text())
        assert stamp and stamp.group(1) == digest, name
