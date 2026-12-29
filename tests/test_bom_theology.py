"""Tests for the theology catalogue (spec/invariants/theology.md, §V.58-§V.62)."""

from __future__ import annotations

import collections
import csv
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "static" / "documents" / "bom_theology"
CATEGORIES = {"revelation-scripture", "god", "christ", "holy-ghost", "creation-fall", "humanity-agency",
              "sin", "atonement-salvation", "grace-works", "faith-repentance", "baptism-ordinances",
              "priesthood-authority", "church", "israel-covenant", "americas-gentiles",
              "prophecy-last-days", "death-afterlife", "resurrection-judgment", "satan-spirits",
              "ethics-society"}
GRADES = {"A", "B", "C", "D", "N", "not yet searched"}
REF = re.compile(r"^(?:[1-4] )?[A-Z][a-z]+(?: of Mormon)? \d+:\d+(?:[-–]\d+)?$")


def catalogue() -> list[dict]:
    return tomllib.loads((DATA / "catalogue.toml").read_text(encoding="utf-8"))["doctrine"]


def test_every_doctrine_is_placed_and_graded():
    """§V.58."""
    cat = catalogue()
    ids = [d["id"] for d in cat]
    assert len(ids) == len(set(ids))
    for d in cat:
        assert d["category"] in CATEGORIES, d["id"]
        assert d["grade"] in GRADES, d["id"]
        assert d["refs"] and all(REF.match(r) for r in d["refs"]), d["id"]


def test_graded_doctrines_rest_on_verified_sources():
    """§V.59."""
    verified = collections.defaultdict(set)
    for r in csv.DictReader(open(DATA / "verify.csv", encoding="utf-8")):
        if r["quote"].startswith(("found", "near")) and r["before_1830"] == "True":
            verified[r["doctrine"]].add(int(r["n"]))
    for d in catalogue():
        pars = d.get("parallel", [])
        if d["grade"] in "ABCD":
            assert pars, d["id"]
        for i, p in enumerate(pars, 1):
            assert int(p["year"]) < 1830, (d["id"], i)
            assert i in verified[d["id"]], (d["id"], i)


def test_grade_n_records_its_searches():
    """§V.60."""
    n = collections.Counter(r["doctrine"] for r in csv.DictReader(open(DATA / "searches.csv", encoding="utf-8")))
    for d in catalogue():
        if d["grade"] == "N":
            assert n[d["id"]] >= 4, d["id"]


def test_every_claim_has_a_verdict():
    """§V.61."""
    ids = {d["id"] for d in catalogue()}
    for c in tomllib.loads((DATA / "claims.toml").read_text(encoding="utf-8"))["claim"]:
        assert c["verdict"], c["id"]
        assert set(c["doctrines"]) <= ids, c["id"]
        # a claim names no doctrine only when it is general or claims a teaching the book lacks
        assert c["doctrines"] or c["verdict"].startswith(("no specific", "not taught")), c["id"]


def test_inventories_map_to_the_catalogue():
    """§V.62."""
    ids = {d["id"] for d in catalogue()}
    named = set()
    for reader in "AB":
        for r in csv.DictReader(open(DATA / f"inventory_{reader}.tsv", encoding="utf-8"), delimiter="\t"):
            assert r["doctrine"] in ids | {"quotation", "none"}, r["ref"]
            named.add(r["doctrine"])
    from_claims = {d["id"] for d in catalogue() if d.get("found_by") in ("claims check", "completeness challenge")}
    assert ids - from_claims <= named


def test_quotations_and_references_link_to_their_place():
    """§V.63: page links for Internet Archive parallels, verse links for the KJV and the Book of Mormon."""
    cat = catalogue()
    links = {(r["doctrine"], int(r["n"])): r for r in csv.DictReader(open(DATA / "links.csv", encoding="utf-8"))}
    for d in cat:
        for n, p in enumerate(d.get("parallel", []), 1):
            r = links[(d["id"], n)]
            if "archive.org/details/" in p["url"]:
                assert "/page/" in r["link"] and r["check"].startswith(("found", "near")), (d["id"], n, r["check"])
            elif p["author"] == "(King James Version)":
                assert "churchofjesuschrist.org/study/scriptures/" in r["link"], (d["id"], n)
                assert r["check"].startswith(("found", "near")), (d["id"], n, r["check"])
            else:
                assert r["check"] == "whole source", (d["id"], n)
    bom = {r["ref"]: r for r in csv.DictReader(open(DATA / "bom_links.csv", encoding="utf-8"))}
    for d in cat:
        for ref in d["refs"]:
            assert bom[ref]["check"] == "ok", ref
