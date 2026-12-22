"""Checks on the documentary record of the Book of Mormon's origin (spec/invariants/origin_record.md)."""

from __future__ import annotations

import csv
import hashlib
import re
import tomllib
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "static" / "documents" / "bom_origin_record"
INPUTS = ["claims.csv", "early_documents.csv", "emd_documents.csv", "topics.toml"]


def rows(name: str) -> list[dict]:
    with open(DATA / name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def test_claims_resolve():
    """§V.39: every claim cites a catalogued document and codes defined for its topic."""
    emd = rows("emd_documents.csv")
    starts = {(r["volume"], r["page"]) for r in emd}
    early = {r["ref"] for r in rows("early_documents.csv")}
    topics = {t["id"]: t for t in tomllib.loads((DATA / "topics.toml").read_text())["topic"]}
    for c in rows("claims.csv"):
        ref = c["ref"]
        if ref.startswith("EMD "):
            assert tuple(ref[4:].split(":")) in starts, ref
        else:
            assert ref in early, ref
        assert c["claim"] in topics[c["topic"]]["claims"], (c["topic"], c["claim"])
        assert c["speaker_stance"] in {"believer", "critic", "outsider"}, c
        assert c["access"] in {"first-hand", "reported"}, c
    for t in topics.values():
        for k in t["conflicts"]:
            assert k["a"] in t["claims"] and k["b"] in t["claims"], (t["id"], k)
    numbers = defaultdict(list)
    for r in emd:
        numbers[(r["volume"], r["part"], r["collection"])].append(int(r["number"]))
    for key, ns in numbers.items():
        assert sorted(ns) == list(range(min(ns), min(ns) + len(ns))), key


def test_figures_carry_current_input_hash():
    """§V.40: the figure manifest and SVG stamps match the current data and outputs."""
    h = hashlib.sha256()
    for name in INPUTS:
        h.update(name.encode() + b"\0" + (DATA / name).read_bytes() + b"\0")
    digest = h.hexdigest()
    lines = (DATA / "figures.sha256").read_text().splitlines()
    assert lines[0] == f"input {digest}", "redraw with summarize.py"
    outputs = []
    for line in lines[1:]:
        value, name = line.split("  ", 1)
        outputs.append(name)
        assert sha(DATA / name) == value, f"{name} differs from the manifest"
    svgs = [o for o in outputs if o.endswith(".svg")]
    assert len(svgs) == 2
    for name in svgs:
        stamp = re.search(r"<!-- input-sha256: ([0-9a-f]{64}) -->", (DATA / name).read_text())
        assert stamp and stamp.group(1) == digest, name
