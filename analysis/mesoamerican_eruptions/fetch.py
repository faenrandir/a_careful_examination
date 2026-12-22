"""Download the public data behind the Mesoamerican eruption analysis (§V.37).

    python3 analysis/mesoamerican_eruptions/fetch.py

Writes these extracts to static/documents/mesoamerican_eruptions/:

gvp_eruptions.csv      Smithsonian Global Volcanism Program, Volcanoes of the World: every Holocene
                       eruption record in the map extent, as the GVP web service returns it.
gvp_volcanoes.csv      the GVP Holocene volcano list for the same extent (name, country, type,
                       coordinates), without the long text columns.
evolv2k_v4.tab         eVolv2k version 4 (Sigl and Toohey 2024): ice-core estimates of volcanic
                       stratospheric sulfur injection, 500 BCE to 1900 CE, from PANGAEA.
ne_countries.geojson   Natural Earth 1:50m country boundaries (public domain), clipped to the
                       map extent and rounded to 0.01 degree.

and records each file's source URL, retrieval date, and SHA-256 in sources.toml, along with the
SHA-256 of the hand-curated candidates.csv. The figures (figures.py) read only these files, so
they can be redrawn after a web service changes. Standard library only (C6).
"""

from __future__ import annotations

import csv
import datetime as dt
import hashlib
import io
import json
import sys
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "static" / "documents" / "mesoamerican_eruptions"

# The map extent: central Mexico through Costa Rica (decision D-region-a).
WEST, SOUTH, EAST, NORTH = -106.0, 8.0, -82.5, 23.0

GVP = "https://webservices.volcano.si.edu/geoserver/GVP-VOTW/ows"
EVOLV2K = "https://doi.pangaea.de/10.1594/PANGAEA.971968?format=textfile"
NATURAL_EARTH = (
    "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
    "ne_50m_admin_0_countries.geojson"
)
AGENT = "a-careful-examination-research/1.0 (reproducible analysis script)"

VOLCANO_COLUMNS = [
    "Volcano_Number", "Volcano_Name", "Country", "Subregion", "Primary_Volcano_Type",
    "Latitude", "Longitude", "Elevation", "Evidence_Category",
]


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(req, timeout=180) as r:
        return r.read()


def gvp_url(layer: str) -> str:
    q = {
        "service": "WFS", "version": "1.0.0", "request": "GetFeature",
        "typeName": f"GVP-VOTW:{layer}", "outputFormat": "csv",
        "CQL_FILTER": f"BBOX(GeoLocation,{WEST},{SOUTH},{EAST},{NORTH})",
    }
    return GVP + "?" + urllib.parse.urlencode(q)


def sorted_csv(raw: bytes, key: str, columns: list[str] | None = None) -> bytes:
    """Rows sorted by a stable key, without the service's per-request feature ids."""
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))
    cols = columns or [c for c in rows[0] if c != "FID"]
    rows.sort(key=lambda r: int(r[key]))
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue().encode("utf-8")


def clip_ring(ring: list[list[float]]) -> list[list[float]]:
    """Sutherland-Hodgman clip of one polygon ring to the map extent."""
    def edge(pts, inside, cross):
        out = []
        for i, p in enumerate(pts):
            q = pts[i - 1]
            if inside(p):
                if not inside(q):
                    out.append(cross(q, p))
                out.append(p)
            elif inside(q):
                out.append(cross(q, p))
        return out

    def at_x(x):
        return lambda a, b: [x, a[1] + (b[1] - a[1]) * (x - a[0]) / (b[0] - a[0])]

    def at_y(y):
        return lambda a, b: [a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]), y]

    pts = ring[:-1] if ring and ring[0] == ring[-1] else ring
    for inside, cross in (
        (lambda p: p[0] >= WEST, at_x(WEST)), (lambda p: p[0] <= EAST, at_x(EAST)),
        (lambda p: p[1] >= SOUTH, at_y(SOUTH)), (lambda p: p[1] <= NORTH, at_y(NORTH)),
    ):
        if not pts:
            break
        pts = edge(pts, inside, cross)
    pts = [[round(x, 2), round(y, 2)] for x, y in pts]
    dedup = [p for i, p in enumerate(pts) if i == 0 or p != pts[i - 1]]
    return dedup + dedup[:1] if len(dedup) >= 3 else []


def countries(raw: bytes) -> bytes:
    feats = []
    for f in json.loads(raw)["features"]:
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        kept = []
        for poly in polys:
            outer = clip_ring(poly[0])
            if outer:
                kept.append([outer])
        if kept:
            feats.append({
                "type": "Feature",
                "properties": {"name": f["properties"]["NAME"]},
                "geometry": {"type": "MultiPolygon", "coordinates": kept},
            })
    feats.sort(key=lambda f: f["properties"]["name"])
    return (json.dumps({"type": "FeatureCollection", "features": feats}, separators=(",", ":"))
            + "\n").encode("utf-8")


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    today = dt.date.today().isoformat()
    jobs = [
        ("gvp_eruptions.csv", gvp_url("Smithsonian_VOTW_Holocene_Eruptions"),
         lambda b: sorted_csv(b, "Eruption_Number")),
        ("gvp_volcanoes.csv", gvp_url("Smithsonian_VOTW_Holocene_Volcanoes"),
         lambda b: sorted_csv(b, "Volcano_Number", VOLCANO_COLUMNS)),
        ("evolv2k_v4.tab", EVOLV2K, lambda b: b),
        ("ne_countries.geojson", NATURAL_EARTH, countries),
    ]
    lines = [
        "# Written by analysis/mesoamerican_eruptions/fetch.py (§V.37). Each extract's sha256 is",
        "# checked by tests/test_mesoamerican_eruptions.py.",
        "",
    ]
    for name, url, transform in jobs:
        data = transform(get(url))
        (OUT / name).write_bytes(data)
        digest = hashlib.sha256(data).hexdigest()
        lines += ["[[file]]", f'name = "{name}"', f'url = "{url}"', f'retrieved = "{today}"',
                  f'sha256 = "{digest}"', ""]
        print(f"wrote {name} ({len(data):,} bytes) {digest[:12]}")
    cand = OUT / "candidates.csv"
    lines += ["[[file]]", 'name = "candidates.csv"', 'url = ""', 'retrieved = ""',
              f'sha256 = "{hashlib.sha256(cand.read_bytes()).hexdigest()}"', ""]
    (OUT / "sources.toml").write_text("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main())
