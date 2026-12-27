"""Checks on the proposed geographies catalogue (spec/invariants/geographies.md)."""

from __future__ import annotations

import csv
import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "static" / "documents" / "bom_geographies"


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def test_stats_and_tables_match_extract():
    """§V.47: stats.json and the tables are what summarize.py derives from models.csv."""
    mod = load(ROOT / "analysis" / "bom_geographies" / "summarize.py", "geo_summarize")
    with open(DATA / "models.csv", newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    stats = mod.summarize(rows)
    assert json.loads((DATA / "stats.json").read_text()) == json.loads(json.dumps(stats))
    assert (DATA / "tables" / "models.md").read_text().strip() == mod.render_models(rows).strip()
    assert (DATA / "tables" / "narrow_neck.md").read_text().strip() == mod.render_counts("Narrow neck", stats["narrow_neck"]).strip()


def test_page_meets_standard():
    """§V.48: the geographies analysis passes every gate of the analysis standard."""
    std = load(ROOT / "scripts" / "analysis_standard.py", "analysis_standard")
    (a,) = std.analyses(["bom_geographies"])
    errors = [e for check in std.CHECKS for e in check(a)]
    assert not errors, "\n".join(errors)
