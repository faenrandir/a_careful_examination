"""Extract the proposed Book of Mormon geographies catalogued by FAIR (§V.47).

    python3 analysis/bom_geographies/fetch.py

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
stats.json     the counts the pages quote, each computed from models.csv by the rules in
               summarize() below.

It also rewrites the table between the markers <!-- BEGIN table:models --> and
<!-- END table:models --> in content/documents/book_of_mormon/proposed_geographies.md, so that
the page's table is always the committed extract.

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
from collections import Counter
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
        models[key(cells[0])] = dict(zip(FIELDS, cells + [canon[0] if canon else BASE + slug]))
    return sorted(models.values(), key=lambda m: (m["year"][:4], m["model"]))


def summarize(models: list[dict]) -> dict:
    """Counts for the pages. A model is placed in the real world unless FAIR types it internal
    only; a narrow neck or Cumorah left blank, 'N/A', 'Unclear', or 'Other' counts as unstated."""
    external = [m for m in models if not m["type"].lower().startswith("internal")
                or "external" in m["type"].lower()]
    internal = [m for m in models if m not in external]

    def bucket(value: str) -> str:
        v = value.lower()
        if not v or v in {"n/a", "unclear", "other"}:
            return "unstated or other"
        for name in ["tehuantepec", "panama", "niagara", "belize", "honduras", "baja", "malay",
                     "buffalo", "samalá"]:
            if name in v:
                return {"belize": "Belize–Yucatán base", "niagara": "Niagara Peninsula",
                        "buffalo": "Niagara Peninsula", "samalá": "Guatemala (Samalá River)",
                        "honduras": "Bay of Honduras", "baja": "Baja California",
                        "malay": "Malay Peninsula", "tehuantepec": "Isthmus of Tehuantepec",
                        "panama": "Panama"}[name]
        return value

    def region(value: str) -> str:
        v = value.lower()
        if not v or v in {"n/a", "unclear", "other"}:
            return "unstated or other"
        for name, label in [("new york", "New York"), ("rochester", "New York"),
                            ("veracruz", "Veracruz, Mexico"), ("tepetzintla", "Veracruz, Mexico"),
                            ("central mexico", "central Mexico"), ("guatemala", "Guatemala"),
                            ("south america", "South America"), ("el marmol", "Baja California"),
                            ("kelantan", "Malaysia")]:
            if name in v:
                return label
        return value

    return {
        "models": len(models),
        "internal_only": len(internal),
        "real_world": len(external),
        "real_world_hemispheric": sum(1 for m in external if m["scope"].upper().startswith("HGT")),
        "real_world_limited": sum(1 for m in external if m["scope"].upper().startswith("LGT")),
        "outside_western_hemisphere": [m["model"] for m in external if "non-western" in m["scope"].lower()],
        "narrow_neck": dict(Counter(bucket(m["narrow_neck"]) for m in external).most_common()),
        "cumorah": dict(Counter(region(m["cumorah"]) for m in external).most_common()),
        "years": [min(m["year"][:4] for m in models if m["year"][:4].isdigit()),
                  max(m["year"][:4] for m in models if m["year"][:4].isdigit())],
    }


PAGE = ROOT / "content" / "documents" / "book_of_mormon" / "proposed_geographies.md"


def render(models: list[dict]) -> str:
    def cell(v: str) -> str:
        return (v or "not stated").replace("|", "/")
    lines = ["| Model (FAIR's name) | Year | Scope | Narrow neck | Cumorah | Proponent's church | Type |",
             "|---|---|---|---|---|---|---|"]
    for m in models:
        lines.append(f"| [{cell(m['model'])}]({m['source']}) | {cell(m['year'])} | {cell(m['scope'])} | "
                     f"{cell(m['narrow_neck'])} | {cell(m['cumorah'])} | {cell(m['religion'])} | {cell(m['type'])} |")
    return "\n".join(lines)


def write_table(models: list[dict]) -> None:
    if not PAGE.exists():
        return
    page = PAGE.read_text(encoding="utf-8")
    begin, end = "<!-- BEGIN table:models -->", "<!-- END table:models -->"
    if begin not in page:
        return
    head, rest = page.split(begin, 1)
    _, tail = rest.split(end, 1)
    PAGE.write_text(head + begin + "\n\n" + render(models) + "\n\n" + end + tail, encoding="utf-8")


def main() -> None:
    models = collect()
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / "models.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(models)
    write_table(models)
    stats = summarize(models)
    (OUT / "stats.json").write_text(json.dumps(stats, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(stats, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
