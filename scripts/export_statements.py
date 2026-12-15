#!/usr/bin/env python3
"""Validate the statement registry and write its CSV and JSON exports (§I.9, §D.8).

The registry `statements.toml` is edited by hand and is the source of truth for the page
/how-those-who-leave-are-viewed/. This script checks it against the vocabularies below (§V.20)
and writes `statements.csv` and `statements.json` beside it (§V.21). It exits 1 and names each
problem if validation fails.

Usage: python3 scripts/export_statements.py
"""

import csv
import io
import json
import re
import sys
import tomllib
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "static" / "documents" / "about_apostates" / "leaving_statements"
REGISTRY = DATA_DIR / "statements.toml"

GROUPS = ("scripture", "positive", "negative", "implied")
SOURCE_TYPES = ("scripture", "conference", "curriculum", "handbook", "magazine", "devotional",
                "broadcast", "newsroom", "discourse", "other-church", "press", "non-church")
AUDIENCES = ("general", "adults", "youth", "children", "teachers", "leaders")
STATUSES = ("current", "still-published", "removed", "unpublished", "n/a")
DIRECTNESS = ("explicit", "implied")
CODES = {
    "cause": ("sin", "pride", "offense", "satan", "deception", "fault-finding", "weak-conversion",
              "neglect", "doubt", "worldliness", "demands", "trivial", "misunderstanding",
              "association", "complex", "sincere-search"),
    "portrayal": ("sinful", "wicked", "servant-of-satan", "enemy", "traitor", "fool", "dishonest",
                  "deceived", "darkened", "lost", "weak", "threat", "unreliable"),
    "fate": ("unhappiness", "darkness", "condemnation", "hardening", "consequences",
             "harm-to-family", "physical-harm", "return-possible"),
    "treatment": ("love", "respect", "pray", "invite", "avoid", "limit-support", "shun", "expel",
                  "violence"),
}
DATE = re.compile(r"\d{4}(-\d{2}(-\d{2})?)?(/\d{4})?")
STATEMENT_ID = re.compile(r"s\d{3}")

CSV_COLUMNS = (
    "statement_id", "claim_id", "group", "summary", "speaker", "said", "said_note", "quote", "note",
    "directness", "cause", "portrayal", "fate", "treatment", "locator", "statement_url",
    "source_id", "source_title", "container", "author", "source_type", "audience", "published",
    "url", "archive_url", "status", "status_note", "link_note",
)


def load(path: Path = REGISTRY) -> dict:
    """Read the registry."""
    with path.open("rb") as f:
        return tomllib.load(f)


def validate(data: dict) -> list[str]:
    """Return one message per problem (§V.20); an empty list means the registry is valid."""
    errors: list[str] = []

    def unique(kind: str) -> dict[str, dict]:
        seen: dict[str, dict] = {}
        for rec in data.get(kind, []):
            rid = rec.get("id", "")
            if not rid:
                errors.append(f"{kind}: a record has no id")
            elif rid in seen:
                errors.append(f"{kind} {rid}: id used twice")
            seen[rid] = rec
        return seen

    groups = unique("group")
    sources = unique("source")
    claims = unique("claim")
    statements = unique("statement")

    if tuple(groups) != GROUPS:
        errors.append(f"groups must be {GROUPS} in that order, found {tuple(groups)}")
    for g in groups.values():
        if not g.get("anchor") or not g.get("title"):
            errors.append(f"group {g['id']}: needs anchor and title")

    for sid, s in sources.items():
        if not s.get("title"):
            errors.append(f"source {sid}: no title")
        for field, allowed in (("source_type", SOURCE_TYPES), ("audience", AUDIENCES),
                               ("status", STATUSES)):
            if s.get(field) not in allowed:
                errors.append(f"source {sid}: {field} {s.get(field)!r} not in {allowed}")
        published = s.get("published", "")
        if published and not DATE.fullmatch(published):
            errors.append(f"source {sid}: published {published!r} is not YYYY[-MM[-DD]]")
        if not published and s.get("status") not in ("unpublished", "removed"):
            errors.append(f"source {sid}: no published date")
        if not (s.get("url") or s.get("archive_url") or s.get("link_note")):
            errors.append(f"source {sid}: no url, archive_url, or link_note")
        if s.get("status") == "removed" and not (s.get("archive_url") or s.get("link_note")
                                                  or s.get("status_note")):
            errors.append(f"source {sid}: removed, but no archive_url or note says where it went")

    used_claims = {st.get("claim") for st in statements.values()}
    for cid, c in claims.items():
        if c.get("group") not in GROUPS:
            errors.append(f"claim {cid}: group {c.get('group')!r} not in {GROUPS}")
        if not c.get("summary"):
            errors.append(f"claim {cid}: no summary")
        if cid not in used_claims:
            errors.append(f"claim {cid}: no statement")

    for sid, st in statements.items():
        if not STATEMENT_ID.fullmatch(sid):
            errors.append(f"statement {sid}: id is not sNNN")
        if st.get("claim") not in claims:
            errors.append(f"statement {sid}: claim {st.get('claim')!r} does not exist")
        if st.get("source") not in sources:
            errors.append(f"statement {sid}: source {st.get('source')!r} does not exist")
        if not st.get("quote", "").strip():
            errors.append(f"statement {sid}: no quote")
        said = st.get("said", "")
        if said and not DATE.fullmatch(said):
            errors.append(f"statement {sid}: said {said!r} is not YYYY[-MM[-DD]] or YYYY/YYYY")
        if not said and not st.get("said_note"):
            errors.append(f"statement {sid}: no said date and no said_note explaining why")
        if st.get("directness") not in DIRECTNESS:
            errors.append(f"statement {sid}: directness {st.get('directness')!r} not in {DIRECTNESS}")
        for field, allowed in CODES.items():
            values = st.get(field, [])
            if not isinstance(values, list):
                errors.append(f"statement {sid}: {field} must be a list")
                continue
            bad = [v for v in values if v not in allowed]
            if bad:
                errors.append(f"statement {sid}: {field} {bad} not in the vocabulary")
    return errors


def rows(data: dict) -> list[dict[str, str]]:
    """One flat row per statement, joined with its claim and source."""
    claims = {c["id"]: c for c in data["claim"]}
    sources = {s["id"]: s for s in data["source"]}
    out = []
    for st in data["statement"]:
        c, s = claims[st["claim"]], sources[st["source"]]
        row = {
            "statement_id": st["id"], "claim_id": c["id"], "group": c["group"],
            "summary": c["summary"], "speaker": st.get("speaker", ""), "said": st.get("said", ""),
            "said_note": st.get("said_note", ""), "quote": st["quote"], "note": st.get("note", ""),
            "directness": st["directness"], "locator": st.get("locator", ""),
            "statement_url": st.get("url", ""), "source_id": s["id"], "source_title": s["title"],
        }
        for field in CODES:
            row[field] = ";".join(st.get(field, []))
        for field in ("container", "author", "source_type", "audience", "published", "url",
                      "archive_url", "status", "status_note", "link_note"):
            row[field] = s.get(field, "")
        out.append({k: row[k] for k in CSV_COLUMNS})
    return out


def outputs(data: dict) -> dict[str, str]:
    """The exported files, by name, as text (§V.21)."""
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=CSV_COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows(data))
    doc = {"generated_from": "statements.toml", **{k: data.get(k, []) for k in
                                                     ("group", "source", "claim", "statement")}}
    return {
        "statements.csv": buf.getvalue(),
        "statements.json": json.dumps(doc, ensure_ascii=False, indent=1) + "\n",
    }


def main() -> int:
    data = load()
    errors = validate(data)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    for name, text in outputs(data).items():
        (DATA_DIR / name).write_text(text, encoding="utf-8")
        print(f"wrote {(DATA_DIR / name).relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
