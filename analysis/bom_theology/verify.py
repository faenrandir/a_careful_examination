"""Confirm every parallel in the theology catalogue against its source.

For each parallel in static/documents/bom_theology/catalogue.toml this reads its source: the
corpus file fetch.py downloaded from the parallel's address, when the parallel names one, and
otherwise the linked page itself (the Internet Archive's OCR text for an archive.org item,
Project Gutenberg's plain text for a Gutenberg book, the page text otherwise). It checks that

* the quotation is present: exactly, after normalizing case, punctuation and spacing
  ("found"), or, for OCR text, with at least 60% of its three-word runs present ("near"); a
  quotation found only when f and s are treated as one letter, as the OCR of books printed with
  the long s requires, is marked "(long s)";
* the year of first publication is before 1830.

Fetched texts are cached under analysis/bom_theology/cache/ (not committed). The result is
written to static/documents/bom_theology/verify.csv with the SHA-256 of each source text,
so a later run can show whether a source changed. Standard library only.

    python3 analysis/bom_theology/verify.py
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import html
import json
import re
import sys
import time
import tomllib
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "static" / "documents" / "bom_theology"
CACHE = ROOT / "analysis" / "bom_theology" / "cache"
CORPUS = CACHE / "corpus"
UA = "a-careful-examination/1.0 (research script)"
NEAR = 0.6
CUTOFF = 1830
_last: dict[str, float] = {}


def get(url: str) -> tuple[int, bytes]:
    host = urllib.parse.urlparse(url).netloc
    wait = 3.0 - (time.time() - _last.get(host, 0))
    if wait > 0:
        time.sleep(wait)
    _last[host] = time.time()
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "gzip"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            body = r.read()
            if r.headers.get("Content-Encoding") == "gzip":
                body = gzip.decompress(body)
            return r.status, body
    except urllib.error.HTTPError as e:
        return e.code, b""
    except Exception:  # noqa: BLE001 - every network failure is recorded as status 0
        return 0, b""


def page_text(body: bytes) -> str:
    s = body.decode("utf-8", errors="replace")
    s = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", s, flags=re.S | re.I)
    return html.unescape(re.sub(r"<[^>]+>", " ", s))


def source_text(url: str) -> tuple[int, str]:
    """The status and full text behind url, fetched once and cached."""
    key = hashlib.sha256(url.encode()).hexdigest()[:20]
    meta, txt = CACHE / f"{key}.json", CACHE / f"{key}.txt"
    if meta.exists():
        return json.loads(meta.read_text())["status"], txt.read_text(encoding="utf-8")
    m_ia = re.search(r"archive\.org/(?:details|stream)/([^/?#]+)", url)
    m_pg = re.search(r"gutenberg\.org/(?:ebooks|files|cache/epub)/(\d+)", url)
    if m_ia:
        status, body = get(f"https://archive.org/metadata/{m_ia.group(1)}")
        text = ""
        if status == 200:
            names = [f["name"] for f in json.loads(body).get("files", []) if f["name"].endswith("_djvu.txt")]
            if names:
                status, body = get(f"https://archive.org/download/{m_ia.group(1)}/{urllib.parse.quote(names[0])}")
                text = body.decode("utf-8", errors="replace")
            else:
                status = 404
    elif m_pg:
        status, body = get(f"https://www.gutenberg.org/cache/epub/{m_pg.group(1)}/pg{m_pg.group(1)}.txt")
        text = body.decode("utf-8", errors="replace")
    else:
        status, body = get(url)
        text = page_text(body)
    if status == 200 and text:
        CACHE.mkdir(parents=True, exist_ok=True)
        txt.write_text(text, encoding="utf-8")
        meta.write_text(json.dumps({"url": url, "status": status}), encoding="utf-8")
    return status, text


def norm(s: str, quote: bool = False) -> str:
    s = s.lower().replace("ſ", "s").replace("’", "'").replace("‘", "'")
    if quote:  # editorial brackets in a quotation; in OCR text a stray bracket would hide pages
        s = re.sub(r"\[[^\]]{0,60}\]", " ", s)
    s = re.sub(r"-\s*\n\s*", "", s)
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s)).strip()


def quote_status(quote: str, text: str) -> str:
    t = norm(text)
    parts = [norm(p, True) for p in re.split(r"\s*(?:\.\s?\.\s?\.|…)\s*", quote)]
    parts = [p for p in parts if len(p.split()) >= 2]
    if parts and all(p in t for p in parts):
        return "found"
    words = norm(quote, True).split()
    grams = [" ".join(words[i:i + 3]) for i in range(len(words) - 2)]
    if grams and sum(g in t for g in grams) / len(grams) >= NEAR:
        return "near"
    # OCR of books printed with the long s often reads it as f: compare with f and s as one letter.
    tf, gf = t.replace("f", "s"), [g.replace("f", "s") for g in grams]
    if parts and all(p.replace("f", "s") in tf for p in parts):
        return "found (long s)"
    if gf and sum(g in tf for g in gf) / len(gf) >= NEAR:
        return "near (long s)"
    return "missing"


def main() -> int:
    cat = tomllib.loads((DATA / "catalogue.toml").read_text(encoding="utf-8"))
    rows, bad = [], 0
    for d in cat["doctrine"]:
        for i, p in enumerate(d.get("parallel", []), 1):
            local = CORPUS / p.get("file", "")
            if p.get("file", "").endswith(".txt") and local.exists():
                status, text = 200, local.read_text(encoding="utf-8")
            else:
                status, text = source_text(p["url"])
            q = quote_status(p["quote"], text) if text else "unfetched"
            year_ok = 0 < int(p["year"]) < CUTOFF
            ok = q.startswith(("found", "near")) and year_ok
            bad += not ok
            rows.append({"doctrine": d["id"], "n": i, "author": p["author"], "year": p["year"],
                         "url": p["url"], "http": status, "quote": q, "before_1830": year_ok,
                         "text_sha256": hashlib.sha256(text.encode()).hexdigest()[:16] if text else ""})
    with open(DATA / "verify.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} parallels: {len(rows) - bad} verified, {bad} not")
    for r in rows:
        if not r["quote"].startswith(("found", "near")) or not r["before_1830"]:
            print(f"  {r['doctrine']} #{r['n']}: {r['quote']}, year {r['year']}, {r['url']}", file=sys.stderr)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
