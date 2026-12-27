"""Extract the proposed Book of Mormon geographies catalogued by FAIR (§V.47).

    bash analysis/bom_geographies/all.sh      # this script, then summarize.py

FAIR, a believing apologetics organization, keeps a wiki page for each proposed geography and a
table of all of them by name. This script downloads the table page and every page whose title
begins "Book of Mormon geography:Models:", caches them in the git-ignored
analysis/bom_geographies/cache/, and writes to static/documents/bom_geographies/:

models.csv     one row per model: FAIR's name for it, the year proposed, scope (HGT, a
               hemispheric geography; LGT, a limited one), narrow neck, land northward, land
               southward, Cumorah, river Sidon, Nephi's landing, the proponent's religion, the
               type of model (external, a real-world placement; internal, a map of the text
               alone), and the FAIR page it came from. A field FAIR marks "needs work" is left
               empty. Where a model has its own page and a row in the table, the page is used.

summarize.py, beside this script, computes the page's counts and tables from models.csv.

Standard library only.
"""

from __future__ import annotations

import csv
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CACHE = Path(__file__).resolve().parent / "cache"
OUT = ROOT / "static" / "documents" / "bom_geographies"
BASE = "https://www.fairlatterdaysaints.org/answers/"
TABLE_PAGE = "Book_of_Mormon/Geography/All_models_by_name_table"
API = BASE + "api.php?action=query&list=allpages&apprefix=Book_of_Mormon_geography:Models:&aplimit=500&format=json"
FIELDS = ["model", "year", "scope", "narrow_neck", "land_north", "land_south", "cumorah", "sidon",
          "landing", "religion", "type", "source"]
HEADERS = ["model name", "date proposed", "scope", "narrow neck", "land north", "land south",
           "cumorah", "river sidon", "nephi's landing", "religion", "type of model"]


def get(url: str, name: str) -> str:
    """Return the text at url, from the cache when present."""
    CACHE.mkdir(exist_ok=True)
    path = CACHE / name
    if not path.exists():
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (research script)"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            path.write_bytes(resp.read())
        time.sleep(1)
    return path.read_text(encoding="utf-8", errors="replace")


def text(cell: str) -> str:
    cell = re.sub(r"<sup>.*?</sup>", "", cell, flags=re.S)
    cell = html.unescape(re.sub(r"<[^>]+>", "", cell))
    cell = re.sub(r"\s+", " ", cell).strip()
    return "" if cell.lower() in {"needs work", "[needs work]"} else cell


LABELS = {"date proposed": "year", "scope": "scope", "narrow neck": "narrow_neck",
          "land north": "land_north", "land south": "land_south", "cumorah": "cumorah",
          "sidon": "sidon", "landing": "landing", "religion": "religion", "type": "type"}


def tables(page: str) -> list[list[str]]:
    """Every model on a page, as the eleven field texts in HEADERS order. FAIR lays a model out
    in one of two ways: a table under the eleven headers, or a heading "Model name: X" followed
    by a paragraph of bold labels and values."""
    rows = []
    for table in re.findall(r"<table[^>]*>(.*?)</table>", page, flags=re.S):
        heads = [text(h).lower() for h in re.findall(r"<th[^>]*>(.*?)</th>", table, flags=re.S)]
        if heads[:11] != HEADERS:
            continue
        for row in re.findall(r"<tr>(.*?)</tr>", table, flags=re.S):
            cells = [text(c) for c in re.findall(r"<td[^>]*>(.*?)</td>", row, flags=re.S)]
            if len(cells) >= 11:
                rows.append(cells[:11])
    for name, para in re.findall(r'<span class="mw-headline"[^>]*>Model name: ([^<]+)</span></h3>\s*<p>(.*?)</p>',
                                 page, flags=re.S):
        d = {}
        for label, value in re.findall(r"<b>([^<:]+):</b>(.*?)<br", para, flags=re.S):
            if label.strip().lower() in LABELS:
                d[LABELS[label.strip().lower()]] = text(value)
        rows.append([text(name)] + [d.get(f, "") for f in FIELDS[1:11]])
    return rows


def key(name: str) -> str:
    """FAIR spells some names two ways (Com./Maes, Com.-Maes); compare them without punctuation."""
    return re.sub(r"[^a-z0-9?]", "", name.lower().replace(" and ", ""))


def collect() -> list[dict]:
    models: dict[str, dict] = {}
    table = get(BASE + TABLE_PAGE, "table.html")
    for cells in tables(table):
        models.setdefault(key(cells[0]), dict(zip(FIELDS, cells + [BASE + TABLE_PAGE])))
    titles = [p["title"] for p in json.loads(get(API, "pages.json"))["query"]["allpages"]]
    for title in titles:
        slug = title.replace(" ", "_")
        page = get(BASE + urllib.parse.quote(slug, safe=":/"), key(title.split(":")[-1]) + ".html")
        canon = re.findall(r'<link rel="canonical" href="([^"]+)"', page)
        found = tables(page)
        if not found:
            print(f"no model table on {title}", file=sys.stderr)
            continue
        cells = found[0]
        # A title such as "Laytons 1940?" keeps its "?" in the canonical link; encode it so that it is
        # part of the path and not the start of a query string.
        url = (canon[0] if canon else BASE + slug).replace("?", "%3F")
        models[key(cells[0])] = dict(zip(FIELDS, cells + [url]))
    return sorted(models.values(), key=lambda m: (m["year"][:4], m["model"]))


def main() -> None:
    models = collect()
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "models.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(models)
    print(f"{len(models)} models written to {(OUT / 'models.csv').relative_to(ROOT)}")


if __name__ == "__main__":
    main()
