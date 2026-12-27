"""Find a link for each work the challenge answers list without one (§T.30).

    python3 analysis/link_audit/works.py

Reads the "Scholarship" lines of the challenge answers, splits them into works, and, for each
book (an italic title with no quoted article title), asks the Open Library search API for the
work's catalogue record by title and author surname. For a book published before 1929, it also
asks the Internet Archive for a public text. Writes static/documents/link_audit/works.csv with
one row per distinct work: the citation, its kind, the candidate URL, where it came from, and the
title and author the service returned, so that every match can be checked before it is used.
Articles are left for a person to find. Standard library only.
"""
from __future__ import annotations

import csv
import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "static" / "documents" / "link_audit"
UA = "a-careful-examination/1.0 (research script)"


def get_json(url: str) -> dict:
    time.sleep(1.0)
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=45) as r:
        return json.loads(r.read())


def split_items(line: str) -> list[str]:
    items, cur, depth = [], "", 0
    for ch in line:
        depth += ch == "(" or ch == "["
        depth -= ch == ")" or ch == "]"
        if ch == ";" and depth == 0:
            items.append(cur.strip())
            cur = ""
        else:
            cur += ch
    items.append(cur.strip())
    return [i.rstrip(".").strip() for i in items if i.strip()]


def parse(item: str) -> dict:
    italic = re.findall(r"\*([^*]+)\*", item)
    quoted = re.findall(r"[\"“]([^\"”]+)[\"”]", item)
    year = re.search(r"\((?:[^()]*?)(\d{4})", item)
    author = re.match(r"^([A-Z][\w.'\- ]+?),\s", item)
    kind = "article" if quoted else "book" if italic else "other"
    return {"citation": item, "kind": kind, "title": (quoted or italic or [""])[0],
            "container": italic[0] if quoted and italic else "",
            "author": author.group(1) if author else "", "year": year.group(1) if year else ""}


def openlibrary(title: str, author: str) -> dict:
    surname = author.split()[-1] if author else ""
    q = {"title": title, "limit": "3"}
    if surname:
        q["author"] = surname
    data = get_json("https://openlibrary.org/search.json?" + urllib.parse.urlencode(q))
    for d in data.get("docs", []):
        return {"url": f"https://openlibrary.org{d['key']}", "found_title": d.get("title", ""),
                "found_author": "; ".join(d.get("author_name", [])[:2]),
                "found_year": str(d.get("first_publish_year", ""))}
    return {}


def archive_text(title: str, author: str) -> dict:
    surname = author.split()[-1] if author else ""
    q = f'title:("{title}") AND mediatype:texts' + (f" AND creator:({surname})" if surname else "")
    data = get_json("https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(
        {"q": q, "fl[]": ["identifier", "title", "creator", "year"], "rows": "3", "output": "json"}, doseq=True))
    for d in data.get("response", {}).get("docs", []):
        c = d.get("creator", "")
        return {"url": f"https://archive.org/details/{d['identifier']}", "found_title": d.get("title", ""),
                "found_author": c if isinstance(c, str) else "; ".join(c), "found_year": str(d.get("year", ""))}
    return {}


def main() -> int:
    works: dict[str, dict] = {}
    for p in sorted((ROOT / "content" / "bom_challenge_questions").glob("*.md")):
        for line in p.read_text(encoding="utf-8").splitlines():
            if not line.startswith("* **Scholarship:**"):
                continue
            for item in split_items(line[len("* **Scholarship:**"):].strip()):
                if "http" in item:
                    continue
                w = parse(item)
                key = re.sub(r"\W+", " ", w["title"].lower()).strip() or item
                w.setdefault("pages", "")
                works.setdefault(key, {**w, "pages": []})["pages"].append(p.stem)
    rows = []
    for key, w in sorted(works.items()):
        found, source = {}, ""
        if w["kind"] == "book" and w["title"]:
            try:
                if w["year"] and int(w["year"]) < 1929:
                    found, source = archive_text(w["title"], w["author"]), "archive.org"
                if not found:
                    found, source = openlibrary(w["title"], w["author"]), "openlibrary"
            except Exception as e:  # noqa: BLE001
                found, source = {}, f"error: {e}"[:80]
        rows.append({"key": key, "kind": w["kind"], "citation": w["citation"], "pages": " ".join(sorted(set(w["pages"]))),
                     "url": found.get("url", ""), "source": source if found else "",
                     "found_title": found.get("found_title", ""), "found_author": found.get("found_author", ""),
                     "found_year": found.get("found_year", "")})
    with open(OUT / "works.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} works; {sum(1 for r in rows if r['url'])} with a candidate link")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
