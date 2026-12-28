"""Fetch the local corpus of texts published before 1830 (§T.37).

Reads analysis/bom_theology/corpus.csv (one row per work: its author, title, year of first
publication, the edition used, and its Internet Archive or Project Gutenberg address) and saves
each text to analysis/bom_theology/cache/corpus/<name>.txt (not committed), using the Internet
Archive's OCR text (_djvu.txt) or Gutenberg's plain text. A `keep` value trims a volume that binds
other works: `lines:A-B` keeps lines A to B, `until:REGEX` keeps everything before the first match of REGEX. Writes
static/documents/bom_theology/corpus.csv: the list with each text's word count and SHA-256, so a
later run shows whether a source changed. Standard library only.

    python3 analysis/bom_theology/fetch.py
"""

from __future__ import annotations

import csv
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / "analysis" / "bom_theology"
CORPUS = HERE / "cache" / "corpus"
OUT = ROOT / "static" / "documents" / "bom_theology" / "corpus.csv"
UA = "a-careful-examination/1.0 (research script)"


def get(url: str) -> bytes:
    for attempt in range(5):
        time.sleep(2 + 10 * attempt)
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return r.read()
        except (urllib.error.URLError, TimeoutError) as e:
            print(f"  attempt {attempt + 1} for {url}: {e}", file=sys.stderr)
    raise RuntimeError(f"could not fetch {url}")


def download(source: str) -> str:
    m = re.search(r"archive\.org/details/([^/?#]+)", source)
    if m:
        meta = json.loads(get(f"https://archive.org/metadata/{m.group(1)}"))
        name = [f["name"] for f in meta["files"] if f["name"].endswith("_djvu.txt")][0]
        return get(f"https://archive.org/download/{m.group(1)}/{urllib.parse.quote(name)}").decode("utf-8", "replace")
    m = re.search(r"gutenberg\.org/ebooks/(\d+)", source)
    if m:
        return get(f"https://www.gutenberg.org/cache/epub/{m.group(1)}/pg{m.group(1)}.txt").decode("utf-8", "replace")
    raise ValueError(f"unsupported source {source}")


def trim(text: str, keep: str) -> str:
    if keep.startswith("lines:"):
        a, b = (int(x) for x in keep[6:].split("-"))
        return "\n".join(text.split("\n")[a - 1:b])
    if keep.startswith("until:"):
        return text[: re.search(keep[6:], text).start()]
    return text


def main() -> int:
    rows = list(csv.DictReader(open(HERE / "corpus.csv", encoding="utf-8")))
    CORPUS.mkdir(parents=True, exist_ok=True)
    for r in rows:
        path = CORPUS / f"{r['name']}.txt"
        if not path.exists():
            path.write_text(trim(download(r["source"]), r["keep"]), encoding="utf-8")
            print("fetched", r["name"], file=sys.stderr)
        text = path.read_text(encoding="utf-8")
        r["words"] = len(text.split())
        r["sha256"] = hashlib.sha256(text.encode()).hexdigest()
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} texts, {sum(r['words'] for r in rows)} words")
    return 0


if __name__ == "__main__":
    sys.exit(main())
