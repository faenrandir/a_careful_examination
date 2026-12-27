"""Checks on the proposed geographies catalogue (spec/invariants/geographies.md)."""

from __future__ import annotations

import csv
import importlib.util
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "static" / "documents" / "bom_geographies"
PAGE = ROOT / "content" / "documents" / "book_of_mormon" / "proposed_geographies.md"


def fetch_module():
    spec = importlib.util.spec_from_file_location("geo_fetch", ROOT / "analysis" / "bom_geographies" / "fetch.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def models() -> list[dict]:
    with open(DATA / "models.csv", newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_page_and_stats_match_extract():
    """§V.47: the page's model table and stats.json are what fetch.py derives from models.csv."""
    mod = fetch_module()
    rows = models()
    page = PAGE.read_text(encoding="utf-8")
    table = page.split("<!-- BEGIN table:models -->", 1)[1].split("<!-- END table:models -->", 1)[0]
    assert table.strip() == mod.render(rows).strip(), "rerun analysis/bom_geographies/fetch.py"
    assert json.loads((DATA / "stats.json").read_text()) == json.loads(json.dumps(mod.summarize(rows)))


def test_page_counts_come_from_stats():
    """§V.48: every count in the page's brief and results appears in stats.json."""
    stats = json.loads((DATA / "stats.json").read_text())
    allowed = {stats["models"], stats["internal_only"], stats["real_world"],
               stats["real_world_hemispheric"], stats["real_world_limited"]}
    allowed |= set(stats["narrow_neck"].values()) | set(stats["cumorah"].values())
    allowed |= {int(y) for y in stats["years"]}
    allowed |= {len(stats["outside_western_hemisphere"])}
    page = PAGE.read_text(encoding="utf-8")
    body = page.split("<!-- BEGIN table:models -->", 1)[0]
    brief = body.split("**In brief.**", 1)[1].split("## 1.", 1)[0]
    results = body.split("## 3. Results", 1)[1]
    for section in (brief, results):
        section = re.sub(r"\(\[[^]]*\]\([^)]*\)[^)]*\)|\(\d{4}\)|\d{4}s?|\*Source Book\*, \d+", "", section)
        for n in re.findall(r"(?<![\w.])(\d+)(?![\w.])", section):
            assert int(n) in allowed, f"{n} is not a count in stats.json"
