"""Download the comparison texts of the threading comparison (§T.34) into cache/ (not committed).

    uv run --project analysis/threading_comparison python analysis/threading_comparison/fetch_texts.py

Project Gutenberg plain texts are used where Gutenberg has the work; otherwise the Internet
Archive's OCR text (_djvu.txt) of a scan of an early edition. The Book of Mormon and the King James
Bible come from the cache of analysis/coincidence_base_rates/fetch.py. Requests carry a generic
User-Agent and wait between calls. Standard library only.
"""

from __future__ import annotations

import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
CACHE = HERE / "cache"
UA = "a-careful-examination/1.0 (research script)"
GUTENBERG = "https://www.gutenberg.org/cache/epub/{n}/pg{n}.txt"
ARCHIVE = "https://archive.org/download/{id}/{id}_djvu.txt"

# cache name -> URL
SOURCES = {
    "ivanhoe.txt": GUTENBERG.format(n=82),
    "midlothian.txt": GUTENBERG.format(n=6944),
    "mohicans.txt": GUTENBERG.format(n=940),
    "emma.txt": GUTENBERG.format(n=158),
    "pickwick.txt": GUTENBERG.format(n=580),
    "waverley.txt": GUTENBERG.format(n=2034),
    "pioneers.txt": GUTENBERG.format(n=2275),
    "knickerbocker.txt": GUTENBERG.format(n=13042),
    "josephus_wars.txt": GUTENBERG.format(n=2850),
    "late_war.txt": ARCHIVE.format(id="latewarbetweenun00hunt"),
    "napoleon.txt": ARCHIVE.format(id="firstbooknapole00gruagoog"),
    "eri1.txt": ARCHIVE.format(id="chronicleserior01ocogoog"),
    "eri2.txt": ARCHIVE.format(id="chroniclesoferib02oconuoft"),
    "spalding.txt": ARCHIVE.format(id="themanuscriptsto00spauuoft"),
    "davis.txt": ARCHIVE.format(id="principlesofnatu00davi"),
}


def cached(name: str) -> bytes:
    path = CACHE / name
    if not path.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        req = urllib.request.Request(SOURCES[name], headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=180) as r:
            path.write_bytes(r.read())
        time.sleep(4)
    return path.read_bytes()


def main() -> int:
    for name in SOURCES:
        print(name, len(cached(name)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
