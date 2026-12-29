"""Derive a page or verse link for every parallel and every Book of Mormon reference (§V.63).

catalogue.toml records each parallel's source as a whole book (an Internet Archive item, or
Project Gutenberg's King James Bible). This script finds where each quotation stands and writes
links a reader can follow to it:

* an Internet Archive parallel links to the page that holds its quotation. The item's
  page-by-page OCR text (_djvu.xml, one element per page of the archive's reader) locates the
  quotation by its three-word runs, the same unit verify.py uses, and _page_numbers.json gives
  the printed page number, so the link reads .../page/<printed page>/mode/2up, or
  .../page/n<index>/mode/2up where the page has no printed number or the number repeats;
* a King James Version parallel links to its verse in the Church's online edition of the KJV
  (the 1769 text), and the quotation is checked against that verse;
* each Book of Mormon reference links to its verse in the Church's online edition, after a
  check that the verses exist.

Fetched files are cached under analysis/bom_theology/cache/ (not committed). Writes, under
static/documents/bom_theology/:

links.csv       one row per parallel: doctrine, n, source, where (page or verse), link, check
bom_links.csv   one row per distinct Book of Mormon reference: ref, link, check

Standard library only.

    python3 analysis/bom_theology/links.py
"""

from __future__ import annotations

import csv
import gzip
import html
import json
import re
import sys
import time
import tomllib
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from verify import NEAR, get, norm, quote_status  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "static" / "documents" / "bom_theology"
CACHE = ROOT / "analysis" / "bom_theology" / "cache"
CJ = "https://www.churchofjesuschrist.org/study/scriptures"

BIBLE = {  # book name -> (volume, slug) on churchofjesuschrist.org
    "Genesis": "gen", "Exodus": "ex", "Leviticus": "lev", "Numbers": "num", "Deuteronomy": "deut",
    "Joshua": "josh", "Judges": "judg", "Ruth": "ruth", "1 Samuel": "1-sam", "2 Samuel": "2-sam",
    "1 Kings": "1-kgs", "2 Kings": "2-kgs", "1 Chronicles": "1-chr", "2 Chronicles": "2-chr",
    "Ezra": "ezra", "Nehemiah": "neh", "Esther": "esth", "Job": "job", "Psalm": "ps", "Psalms": "ps",
    "Proverbs": "prov", "Ecclesiastes": "eccl", "Song of Solomon": "song", "Isaiah": "isa",
    "Jeremiah": "jer", "Lamentations": "lam", "Ezekiel": "ezek", "Daniel": "dan", "Hosea": "hosea",
    "Joel": "joel", "Amos": "amos", "Obadiah": "obad", "Jonah": "jonah", "Micah": "micah",
    "Nahum": "nahum", "Habakkuk": "hab", "Zephaniah": "zeph", "Haggai": "hag", "Zechariah": "zech",
    "Malachi": "mal",
    "Matthew": "matt", "Mark": "mark", "Luke": "luke", "John": "john", "Acts": "acts",
    "Romans": "rom", "1 Corinthians": "1-cor", "2 Corinthians": "2-cor", "Galatians": "gal",
    "Ephesians": "eph", "Philippians": "philip", "Colossians": "col", "1 Thessalonians": "1-thes",
    "2 Thessalonians": "2-thes", "1 Timothy": "1-tim", "2 Timothy": "2-tim", "Titus": "titus",
    "Philemon": "philem", "Hebrews": "heb", "James": "james", "1 Peter": "1-pet", "2 Peter": "2-pet",
    "1 John": "1-jn", "2 John": "2-jn", "3 John": "3-jn", "Jude": "jude", "Revelation": "rev",
}
NT_FROM = list(BIBLE).index("Matthew")
BOM = {"1 Nephi": "1-ne", "2 Nephi": "2-ne", "Jacob": "jacob", "Enos": "enos", "Jarom": "jarom",
       "Omni": "omni", "Words of Mormon": "w-of-m", "Mosiah": "mosiah", "Alma": "alma",
       "Helaman": "hel", "3 Nephi": "3-ne", "4 Nephi": "4-ne", "Mormon": "morm", "Ether": "ether",
       "Moroni": "moro"}
REF = re.compile(r"^(.+?) (\d+):(\d+(?:[-–]\d+)?(?:, ?\d+(?:[-–]\d+)?)*)$")


def cached(name: str, url: str) -> bytes:
    """The body at url, fetched once and kept under cache/<name>."""
    f = CACHE / name
    if f.exists():
        return f.read_bytes()
    for attempt in range(4):  # the Internet Archive answers 500 now and then
        status, body = get(url)
        if status == 200 and body or status == 404:
            break
        time.sleep(10 * (attempt + 1))
    if status != 200 or not body:
        raise RuntimeError(f"HTTP {status} for {url}")
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_bytes(body)
    return body


def verse_spans(spec: str) -> list[tuple[int, int]]:
    """'41, 46-48' -> [(41, 41), (46, 48)]."""
    out = []
    for part in spec.split(","):
        a, _, b = part.strip().replace("–", "-").partition("-")
        out.append((int(a), int(b or a)))
    return out


def scripture_link(volume: str, slug: str, chapter: int, spans: list[tuple[int, int]]) -> str:
    ids = ",".join(f"p{a}" if a == b else f"p{a}-p{b}" for a, b in spans)
    return f"{CJ}/{volume}/{slug}/{chapter}?lang=eng&id={ids}#p{spans[0][0]}"


def chapter_verses(volume: str, slug: str, chapter: int) -> dict[int, str]:
    """Verse number -> text of one chapter of the Church's online scriptures."""
    body = cached(f"scripture/{volume}_{slug}_{chapter}.html", f"{CJ}/{volume}/{slug}/{chapter}?lang=eng")
    s = body.decode("utf-8", "replace")
    out = {}
    marks = [(int(m.group(1)), m.start()) for m in re.finditer(r'id="p(\d+)"', s)]
    for i, (n, start) in enumerate(marks):
        end = s.rfind("<", 0, marks[i + 1][1]) if i + 1 < len(marks) else len(s)
        chunk = re.sub(r"<sup[^>]*>.*?</sup>", "", s[start:end], flags=re.S)
        text = html.unescape(re.sub(r"<[^>]+>", " ", chunk.split(">", 1)[1]))
        out[n] = re.sub(r"^\s*\d+\s*", "", re.sub(r"\s+", " ", text)).strip()
    return out


# --- Internet Archive pages -------------------------------------------------------------

def dehyphen(s: str) -> str:
    """Join words the OCR text breaks at a line end ('ex- ample')."""
    return re.sub(r"(\w)[-\u00ac\u00ad]\s+(\w)", r"\1\2", s)


def ia_item(ident: str) -> list[dict]:
    """The item's OCR documents: for each, its page texts and the label to link each page by.

    The _djvu.xml file holds the OCR text page by page, one OBJECT element for each page the
    Internet Archive's reader shows, in the reader's order, so the n-th OBJECT is the reader's
    page n (0-based). _page_numbers.json lists the same pages with their printed page numbers."""
    meta = json.loads(cached(f"ia/{ident}_files.json", f"https://archive.org/metadata/{ident}/files"))
    docs = []
    for name in (f["name"] for f in meta.get("result", []) if f["name"].endswith("_djvu.xml")):
        stem = name[: -len("_djvu.xml")]
        xml = cached(f"ia/{stem}_djvu.xml", f"https://archive.org/download/{ident}/{name}").decode("utf-8", "replace")
        pages = [" ".join(html.unescape(w) for w in re.findall(r"<WORD[^>]*>([^<]*)</WORD>", obj))
                 for obj in re.findall(r"<OBJECT\b.*?</OBJECT>", xml, flags=re.S)]
        try:
            numbered = json.loads(cached(f"ia/{stem}_page_numbers.json",
                                         f"https://archive.org/download/{ident}/{stem}_page_numbers.json")).get("pages", [])
        except RuntimeError:
            numbered = []
        numbers = [p.get("pageNumber", "") for p in numbered] if len(numbered) == len(pages) else [""] * len(pages)
        seen = Counter(n for n in numbers if n)
        normed = [norm(dehyphen(x)) for x in pages]
        docs.append({"stem": stem, "norm": normed, "norm_s": [x.replace("f", "s") for x in normed],
                     "labels": [n if n and seen[n] == 1 else f"n{i}" for i, n in enumerate(numbers)],
                     "printed": numbers, "index_equal": len(numbered) == len(pages)})
    return docs


def locate(quote: str, doc: dict) -> tuple[int, str] | None:
    """The index of the page where the quotation begins, and the match quality, or None."""
    words = norm(quote, True).split()
    best = None
    for variant in ("", "long s"):
        w = [x.replace("f", "s") for x in words] if variant else words
        grams = [" ".join(w[i:i + 3]) for i in range(len(w) - 2)]
        if not grams:
            return None
        # Score each page, and each page joined to the next (a quotation that crosses a page break).
        texts = doc["norm_s"] if variant else doc["norm"]
        for i, t in enumerate(texts):
            here = sum(g in t for g in grams)
            if here == 0:
                continue
            # A run counts when it is on this page or the next: a running head or a page number
            # between the two pages would break runs in the two pages' text joined together.
            nxt = texts[i + 1] if i + 1 < len(texts) else ""
            share = sum(g in t or g in nxt for g in grams) / len(grams)
            first = next((k for k, g in enumerate(grams) if g in t or g in nxt), len(grams))
            # The quotation begins on this page when its earliest matched run is here.
            starts_here = any(g in t for g in grams[: first + 3])
            key = (share, starts_here, here)
            if best is None or key > best[0]:
                best = (key, i, variant)
    if best is None or best[0][0] < NEAR:
        return None
    (share, _, _), i, variant = best
    return i, ("found" if share == 1 else "near") + (" (long s)" if variant else "")


def main() -> int:
    cat = tomllib.loads((DATA / "catalogue.toml").read_text(encoding="utf-8"))["doctrine"]
    items: dict[str, list[dict]] = {}
    rows, problems = [], []
    for d in cat:
        for n, p in enumerate(d.get("parallel", []), 1):
            url, where, link, check = p["url"], "", p["url"], ""
            m_ia = re.search(r"archive\.org/details/([^/?#]+)", url)
            title = p["title"].split("Apocrypha)")[-1].replace("The Holy Bible, ", "").strip(" ,")
            m_ref = REF.match(title) if p["author"] == "(King James Version)" else None
            if m_ref and m_ref.group(1) in BIBLE:
                book, ch, spec = m_ref.group(1), int(m_ref.group(2)), m_ref.group(3)
                vol = "nt" if list(BIBLE).index(book) >= NT_FROM else "ot"
                spans = verse_spans(spec)
                verses = chapter_verses(vol, BIBLE[book], ch)
                text = " ".join(verses.get(v, "") for a, b in spans for v in range(a, b + 1))
                where, link = title, scripture_link(vol, BIBLE[book], ch, spans)
                check = quote_status(p["quote"], text) if text else "verse missing"
            elif m_ia:
                ident = m_ia.group(1)
                if ident not in items:
                    items[ident] = ia_item(ident)
                found = None
                for doc in items[ident]:
                    hit = locate(p["quote"], doc)
                    if hit and (found is None or hit[1] < found[1][1]):
                        found = (doc, hit)
                    if hit and hit[1] == "found":
                        break
                if found:
                    doc, (i, check) = found
                    sub = "" if doc["stem"] == ident else f"/{doc['stem']}"
                    label = doc["labels"][i]
                    where = f"p. {doc['printed'][i]}" if not label.startswith("n") else f"image {i + 1}"
                    link = f"https://archive.org/details/{ident}{sub}/page/{label}/mode/2up"
                else:
                    check = "page not found"
            else:
                check = "whole source"
            rows.append({"doctrine": d["id"], "n": n, "author": p["author"], "source": url,
                         "where": where, "link": link, "check": check})
            if not check.startswith(("found", "near", "whole")):
                problems.append(f"{d['id']} #{n}: {check} ({p['author']}, {title})")
    with open(DATA / "links.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

    refs = sorted({r for d in cat for r in d["refs"]})
    brows = []
    for r in refs:
        m = REF.match(r)
        book, ch, spans = m.group(1), int(m.group(2)), verse_spans(m.group(3))
        verses = chapter_verses("bofm", BOM[book], ch)
        missing = [v for a, b in spans for v in range(a, b + 1) if v not in verses]
        check = "ok" if not missing else f"no verse {missing[0]}"
        brows.append({"ref": r, "link": scripture_link("bofm", BOM[book], ch, spans), "check": check})
        if missing:
            problems.append(f"Book of Mormon {r}: {check}")
    with open(DATA / "bom_links.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["ref", "link", "check"], lineterminator="\n")
        w.writeheader()
        w.writerows(brows)
    tally = Counter(r["check"] for r in rows)
    print(f"{len(rows)} parallels: {dict(tally)}; {len(brows)} Book of Mormon references, "
          f"{sum(b['check'] == 'ok' for b in brows)} ok")
    for p in problems:
        print("  " + p, file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
