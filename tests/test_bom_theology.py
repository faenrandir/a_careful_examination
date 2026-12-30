"""Tests for the theology catalogue (spec/invariants/theology.md, §V.58-§V.64)."""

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


def test_surprise_companion_and_slides_follow_the_data():
    """§V.64: surprise labels from the ratings, the companion page's tables, and the slides' quotations."""
    cat = {d["id"]: d for d in catalogue()}
    rated = {r["id"]: r for r in csv.DictReader(open(DATA / "review" / "surprise.csv", encoding="utf-8"))}
    assert set(rated) == set(cat)
    for r in rated.values():
        assert r["f_median"] and int(r["runs"]) >= 4, r["id"]
        assert r["l_majority"] in ("yes", "partly", "no"), r["id"]
    for r in csv.DictReader(open(DATA / "catalogue.csv", encoding="utf-8")):
        assert r["surprise"] in ("high", "moderate", "low", "none"), r["id"]
        assert (r["surprise"] == "none") == (r["grade"] in ("D", "N")), r["id"]
        if r["surprise"] == "high":
            assert r["grade"] in ("A", "B"), r["id"]
    companion = (ROOT / "content" / "documents" / "book_of_mormon" / "theology_catalogue.md").read_text(encoding="utf-8")
    page = (ROOT / "content" / "documents" / "book_of_mormon" / "theology_and_its_milieu.md").read_text(encoding="utf-8")
    for name in ("catalogue", "challenge"):
        block = re.search(rf"<!-- BEGIN table:{name} -->(.*?)<!-- END table:{name} -->", companion, re.S).group(1)
        assert block.strip() == (DATA / "tables" / f"{name}.md").read_text(encoding="utf-8").strip()
    assert "](/book-of-mormon-theology-and-its-milieu/" in companion
    assert "](/book-of-mormon-theology-catalogue/" in page and "](/documents/bom_theology/deck/)" in page
    assert "table:catalogue" not in page
    deck = tomllib.loads((DATA / "deck.toml").read_text(encoding="utf-8"))
    html = (DATA / "deck" / "index.html").read_text(encoding="utf-8")
    pairs = [s for s in deck["slide"] if s["kind"] == "pair"]
    assert pairs and html.count('class="slide ') == len(deck["slide"])
    for s in pairs:
        d = cat[s["doctrine"]]
        for q in s.get("par", []):
            assert 1 <= q["n"] <= len(d.get("parallel", [])), (s["doctrine"], q["n"])
        assert s.get("par") or s.get("right"), s["doctrine"]
        assert all(q["ref"] for q in s["bom"]), s["doctrine"]
