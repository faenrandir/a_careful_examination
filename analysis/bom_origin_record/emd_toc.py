"""List every document in Dan Vogel's *Early Mormon Documents* by the year it was made.

    python3 analysis/bom_origin_record/emd_toc.py

*Early Mormon Documents* (Signature Books, 1996-2003; five volumes) collects the sources on the
Smith family and the origin of the Book of Mormon in Vermont, New Hampshire, and New York and
Pennsylvania, at whatever date they were written. The Internet Archive hosts the volumes with OCR
text (CC BY-NC-ND 4.0). This script downloads that text to a git-ignored cache (the text is not
redistributed), parses each volume's table of contents, and writes one row per document to
static/documents/bom_origin_record/emd_documents.csv: volume, part, collection, number, title,
start page, the years named in the title, and the earliest of them (the year the document was
made, or for an interview the year it took place). The text's SHA-256 is recorded in
emd_sources.toml so a later run on a changed OCR can be detected. Standard library only.
"""

from __future__ import annotations

import csv
import datetime as dt
import hashlib
import re
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "analysis" / "bom_origin_record" / "cache"
OUT = ROOT / "static" / "documents" / "bom_origin_record"
ITEMS = {1: "volume-1_202010", 2: "volume-2_202011", 3: "volume-3_202011",
         4: "volume-4_202011", 5: "volume-5_202011"}


def url(vol: int) -> str:
    return f"https://archive.org/download/{ITEMS[vol]}/Volume%20{vol}_djvu.txt"


def fetch(vol: int) -> Path:
    path = CACHE / f"emd_v{vol}.txt"
    if not path.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(url(vol), headers={"User-Agent": "a-careful-examination/1.0"})
        with urllib.request.urlopen(req, timeout=300) as r:
            path.write_bytes(r.read())
    return path


ENTRY = re.compile(r"^(\d{1,3})\.\s+(.*)$")
COLLECTION = re.compile(r"^([A-L])\.\s+([A-Z][A-Z ,.'’\-]+)$")
PART = re.compile(r"^Part\s+(\S+)")
# A table-of-contents line ends with leader dots and a page number; OCR turns some digits into
# letters (Ill for 111, 50C for 500, 43/ for 437), so accept those. A few lines lose the
# leader dots, leaving a bare page number of at most three digits after the date.
PAGE_END = re.compile(r"(?:[ .]*\.\s*([0-9IlO]{1,3}[0-9CIlO/]?)|\s(\d{1,3}))\s*$")
YEAR = re.compile(r"\b(1[6-9])\s?(\d{2})\b")


def page_number(s: str) -> int:
    table = str.maketrans({"I": "1", "l": "1", "O": "0", "C": "0", "/": "7"})
    return int(s.translate(table))


def parse(vol: int, text: str) -> list[dict]:
    start = text.index("\nCONTENTS")
    end = text.index("\nBIBLIOGRAPHY", start)
    lines = [ln.strip() for ln in text[start:end].splitlines()]
    rows, part, coll, pending = [], "", "", None
    for ln in lines:
        ln = re.sub(r"\s+", " ", ln)
        if not ln or ln == "CONTENTS" or re.fullmatch(r"[ivxlcV]+", ln):
            continue
        if m := PART.match(ln):
            part = m.group(1).strip(".").upper().replace("HI", "III")
            continue
        if pending is None and (m := COLLECTION.match(ln)):
            coll = m.group(2).strip()
            continue
        if pending is None:
            m = ENTRY.match(ln)
            if not m:
                continue
            pending = [m.group(1), m.group(2)]
        else:
            pending[1] += " " + ln
        if m := PAGE_END.search(pending[1]):
            title = pending[1][: m.start()].strip(" .")
            title = re.sub(r"\b1 ([6-9]\d{2})\b", r"1\1", title)
            years = sorted({int(a + b) for a, b in YEAR.findall(title)})
            rows.append({
                "volume": vol, "part": part, "collection": coll, "number": int(pending[0]),
                "title": title, "page": page_number(m.group(1) or m.group(2)),
                "years": " ".join(map(str, years)), "year": years[0] if years else "",
            })
            pending = None
    return rows


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    rows, sources = [], []
    for vol in ITEMS:
        path = fetch(vol)
        data = path.read_bytes()
        sources.append((vol, hashlib.sha256(data).hexdigest()))
        rows += parse(vol, data.decode("utf-8", "replace"))
    fields = ["volume", "part", "collection", "number", "title", "page", "years", "year"]
    with open(OUT / "emd_documents.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    lines = ["# Early Mormon Documents OCR text, read by emd_toc.py (not redistributed).", ""]
    for vol, sha in sources:
        lines += ["[[source]]", f'volume = {vol}', f'url = "{url(vol)}"',
                  f'retrieved = "{dt.date.today().isoformat()}"', f'sha256 = "{sha}"', ""]
    (OUT / "emd_sources.toml").write_text("\n".join(lines), encoding="utf-8")
    print(f"{len(rows)} documents", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
