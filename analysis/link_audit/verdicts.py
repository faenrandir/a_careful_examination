"""Join the automatic link checks with the hand checks into one verdict per link (§T.30).

    python3 analysis/link_audit/verdicts.py

Reads, from static/documents/link_audit/: links.csv (extract.py), fetch.csv and quotes.csv
(check.py), and hand.csv, the record of links read by a person. Also reads the archive list,
static/documents/new_bom_challenge/links.csv. Writes verdicts.csv, one row per link occurrence,
and summary.json with the counts. Standard library only.

Verdict columns:

live     ok: the URL returned 200. refused: the server refused a script (401, 403, 429), served
         a bot check, or (Open Library, after many requests) refused the connection, which says
         nothing about whether the page is there. pending merge: a link to this repository's
         main branch whose path exists on the working branch. broken: 404, 410, a server error,
         or no answer. A hand check overrides an automatic one.
quote    found: every quotation the link is the source for occurs in the fetched text. near: each
         occurs at least nearly (check.py). missing: at least one does not. none: the link is the
         source for no quotation of four words or more.
claim    the hand verdict (supported, partial, unsupported) where a person read the source, and
         otherwise "not read".
archived yes when the archive list has a Wayback snapshot of the URL; exempt for the hosts
         scripts/archive_links.py exempts (Internet Archive and Open Library items, DOIs,
         Facebook) and for Wayback links themselves; no otherwise.
"""
from __future__ import annotations

import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
from scope import OUT, SCOPE, linked_essays  # noqa: E402  (LINK_AUDIT_SCOPE)
ARCHIVE_LIST = ROOT / "static" / "documents" / "new_bom_challenge" / "links.csv"
EXEMPT = ("https://archive.org/", "https://openlibrary.org/", "https://web.archive.org/", "https://doi.org/",
          "https://www.facebook.com/")
OWN_MAIN = "https://github.com/faenrandir/a_careful_examination/"


def read(name: str) -> list[dict]:
    path = OUT / name
    return list(csv.DictReader(open(path, encoding="utf-8"))) if path.exists() else []


def live_of(row: dict) -> str:
    url, status = row["url"], int(row["status"])
    if url.startswith(OWN_MAIN) and status == 404:
        path = ROOT / url[len(OWN_MAIN):].split("/", 2)[2]
        return "pending merge" if path.exists() else "broken"
    if url.startswith("https://openlibrary.org/") and status in (0, 200):
        if status == 0 or "Human Verification" in row["title"]:
            return "refused"
    if status == 200:
        return "refused" if "Human Verification" in row["title"] or "Just a moment" in row["title"] else "ok"
    return "refused" if status in (401, 403, 429) else "broken"


def main() -> int:
    links = read("links.csv")
    fetched = {r["url"]: r for r in read("fetch.csv")}
    quotes: dict[tuple, list[str]] = {}
    for q in read("quotes.csv"):
        quotes.setdefault((q["page"], q["line"], q["url"]), []).append(q["found"])
    hand = {(h["page"], h["line"], h["url"]): h for h in read("hand.csv")}
    hand_url = {h["url"]: h for h in read("hand.csv") if h.get("live")}
    archived = {r["url"] for r in csv.DictReader(open(ARCHIVE_LIST, encoding="utf-8")) if r.get("archive_url")}
    rows = []
    for r in links:
        key = (r["page"], r["line"], r["url"])
        h = hand.get(key, {})
        live = (h.get("live") or hand_url.get(r["url"], {}).get("live")
                or (live_of(fetched[r["url"]]) if r["url"] in fetched else "not fetched"))
        found = quotes.get(key)
        rows.append({
            "page": r["page"], "line": r["line"], "url": r["url"], "live": live,
            "quote": ("none" if not found else "found" if all(f == "found" for f in found)
                      else "near" if all(f in ("found", "near") for f in found)
                      else "found by hand" if h.get("claim") == "supported" else "missing"),
            "claim": h.get("claim") or "not read",
            "archived": "exempt" if r["url"].startswith(EXEMPT) else "yes" if r["url"] in archived else "no",
            "note": h.get("note", ""),
        })
    with open(OUT / "verdicts.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    summary = {
        "links": len(rows),
        "urls": len({r["url"] for r in rows}),
        "pages": len({r["page"] for r in rows}),
        "live": dict(Counter(r["live"] for r in rows)),
        "quote": dict(Counter(r["quote"] for r in rows)),
        "claim": dict(Counter(r["claim"] for r in rows)),
        "archived": dict(Counter(r["archived"] for r in rows)),
    }
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(summary))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
