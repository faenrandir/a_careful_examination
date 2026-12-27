"""Draw the Mesoamerican eruption figures from the committed extracts (§V.38).

    bash analysis/mesoamerican_eruptions/all.sh      # fetch.py, then this script

Reads static/documents/mesoamerican_eruptions/ (written by fetch.py, plus the hand-curated
candidates.csv) and writes, in the same folder:

fig1_timeline.svg      eruptions 400 BC - AD 500 by date and VEI, with dating uncertainty and the
                       dates proposed for the eruptions offered as matches for 3 Nephi 8.
fig2_distribution.svg  how often a year in 3000 BC - AD 421 lies within the dating range of an
                       eruption as large as the largest whose range includes AD 34, and eruptions
                       per century.
fig3_sulfur.svg        eVolv2k ice-core sulfur injections, 500 BC - AD 500.
fig4_map.svg           every eruption 400 BC - AD 500 on a map, sized and colored by VEI.
fig5_map.webp          the same map animated through time.
stats.json             the numbers the page quotes.
figures.sha256         the SHA-256 of the inputs and of every output; the tests check it.

Rules (the page states them): only GVP records of type "Confirmed Eruption" count; East Pacific
Rise seafloor vents are excluded; a date with no stated uncertainty, or one smaller than 50 years,
is given +/- 50 years; BC years are negative and year 0 is ignored, which moves nothing at this
resolution. The tests never import this file.
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import logging
import math
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Polygon as MplPolygon  # noqa: E402
from PIL import Image  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "static" / "documents" / "mesoamerican_eruptions"
INPUTS = ["candidates.csv", "evolv2k_v4.tab", "gvp_eruptions.csv", "gvp_volcanoes.csv",
          "ne_countries.geojson"]

TARGET = 34                      # 3 Nephi 8:5, "the thirty and fourth year"
SPAN = (-3000, 421)              # Jaredite and Nephite periods (decision D-window-a)
WINDOW = (-400, 500)             # the animated window (decision D-window-a)
MIN_UNC = 50
LABEL_YEARS = 60                 # eruptions dated this close to TARGET are named on the maps
QUIET_HALF = 20                  # half-width, in years, of the sulfur windows compared with AD 34
EXTENT = (-106.0, -82.5, 8.0, 23.0)

# Sorenson's correlation, drawn approximately for this analysis (decision D-region-a): the land
# northward around the Tuxtla Mountains, the narrow neck at the Isthmus of Tehuantepec, Zarahemla
# in the Grijalva depression of Chiapas, and the land of Nephi in highland Guatemala, extended to
# central El Salvador. Longitude, latitude.
MODEL_AREA = [(-96.8, 19.2), (-91.6, 18.8), (-90.4, 17.8), (-88.8, 16.0), (-88.8, 13.0),
              (-92.5, 13.8), (-95.0, 15.6), (-96.8, 15.6)]

PAPER = "#fdfcfa"
INK = "#191919"
MUTED = "#666666"
RULE = "#e3e0da"
LAND = "#eeebe5"
BORDER = "#c9c3b8"
# VEI: one-hue ordinal ramp, validated with the dataviz validator (--ordinal, light, on PAPER).
VEI_RAMP = {2: "#f29a6a", 3: "#ea6f33", 4: "#cf4f1c", 5: "#a83812", 6: "#72240b"}
UNKNOWN = "#9c9c9c"
# Hemisphere attribution in eVolv2k: categorical slots 1-3 of the reference palette.
HEMI = {"tropical": "#257de0", "north": "#f47230", "south": "#00b894"}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": BORDER,
    "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK,
    "svg.hashsalt": "mesoamerican-eruptions", "svg.fonttype": "none",
    "figure.facecolor": PAPER, "axes.facecolor": PAPER, "savefig.facecolor": PAPER,
})


# ---------------------------------------------------------------- data

def input_digest() -> str:
    h = hashlib.sha256()
    for name in INPUTS:
        h.update(name.encode() + b"\0" + (DATA / name).read_bytes() + b"\0")
    return h.hexdigest()


def display_name(gvp: str) -> str:
    fixed = {"Chichon, El": "El Chichón", "Orizaba, Pico de": "Pico de Orizaba",
             "Popocatepetl": "Popocatépetl", "San Martin": "San Martín Tuxtla",
             "Tacana": "Tacaná", "Poas": "Poás", "Irazu": "Irazú", "Baru": "Barú",
             "Rincon de la Vieja": "Rincón de la Vieja", "Ceboruco": "Ceboruco"}
    if gvp in fixed:
        return fixed[gvp]
    if ", " in gvp:
        a, b = gvp.split(", ", 1)
        return f"{b} {a}"
    return gvp


def inside(lon: float, lat: float, poly=MODEL_AREA) -> bool:
    hit = False
    for i, (x1, y1) in enumerate(poly):
        x2, y2 = poly[i - 1]
        if (y1 > lat) != (y2 > lat) and lon < x1 + (x2 - x1) * (lat - y1) / (y2 - y1):
            hit = not hit
    return hit


def eruptions() -> list[dict]:
    vols = {r["Volcano_Number"]: r for r in csv.DictReader(open(DATA / "gvp_volcanoes.csv"))}
    out = []
    for r in csv.DictReader(open(DATA / "gvp_eruptions.csv")):
        if r["Activity_Type"] != "Confirmed Eruption" or not r["StartDateYear"]:
            continue
        v = vols.get(r["Volcano_Number"])
        if v is None or "East Pacific Rise" in v["Subregion"]:
            continue
        unc = int(r["StartDateYearUncertainty"]) if r["StartDateYearUncertainty"] else 0
        lon, lat = float(v["Longitude"]), float(v["Latitude"])
        out.append({
            "volcano": display_name(r["Volcano_Name"]), "country": v["Country"],
            "year": int(r["StartDateYear"]), "unc": unc, "half": max(unc, MIN_UNC),
            "vei": int(r["ExplosivityIndexMax"]) if r["ExplosivityIndexMax"] else None,
            "method": r["StartEvidenceMethod"], "lon": lon, "lat": lat,
            "model": inside(lon, lat), "id": r["Eruption_Number"],
        })
    return out


def candidates() -> list[dict]:
    rows = list(csv.DictReader(open(DATA / "candidates.csv")))
    for r in rows:
        r["year_from"], r["year_to"] = int(r["year_from"]), int(r["year_to"])
        r["vei"] = int(r["vei"]) if r["vei"] else None
    return rows


def evolv2k() -> list[dict]:
    text = (DATA / "evolv2k_v4.tab").read_text()
    body = text.split("*/", 1)[1].strip().splitlines()
    out = []
    for line in body[1:]:
        f = line.split("\t")
        lat = float(f[4])
        kind = "tropical" if lat == 0.0 else ("north" if lat > 0 else "south")
        out.append({"year": int(f[0]), "lat": lat, "vssi": float(f[7]), "kind": kind,
                    "location": f[10].replace("?", "ō") if f[10].startswith("Taup") else f[10]})
    return out


def years_before_target(y: int) -> int:
    """Years from y to TARGET. Years count historically (-50 is 50 BC) and there is no year zero."""
    return TARGET - y - (1 if y < 0 < TARGET else 0)


def year_label(y: float) -> str:
    y = int(round(y))
    return f"{-y} BC" if y < 0 else f"AD {y}"


def vei_color(v):
    return UNKNOWN if v is None else VEI_RAMP[max(2, v)]


# ---------------------------------------------------------------- statistics

def coverage(rows: list[dict], lo: int, hi: int) -> dict[int, int]:
    """For each year, the largest known VEI among eruptions whose range covers it (-1: none)."""
    best = {y: -1 for y in range(lo, hi + 1)}
    for e in rows:
        if e["vei"] is None:
            continue
        for y in range(max(lo, e["year"] - e["half"]), min(hi, e["year"] + e["half"]) + 1):
            best[y] = max(best[y], e["vei"])
    return best


def stats(rows: list[dict], cands: list[dict], sulfur: list[dict]) -> dict:
    out = {"rules": {"min_uncertainty_years": MIN_UNC, "span": SPAN, "window": WINDOW,
                     "target": TARGET, "label_within_years": LABEL_YEARS}}
    for region, sel in (("mesoamerica", rows), ("model_area", [e for e in rows if e["model"]])):
        span = [e for e in sel if SPAN[0] <= e["year"] <= SPAN[1]]
        cov = coverage(sel, *SPAN)
        t = cov[TARGET]
        years = len(cov)
        covering = sorted(
            (e for e in sel if abs(e["year"] - TARGET) <= e["half"]),
            key=lambda e: e["year"])
        vei_counts = {}
        for e in span:
            k = "unknown" if e["vei"] is None else str(e["vei"])
            vei_counts[k] = vei_counts.get(k, 0) + 1
        out[region] = {
            "eruptions_in_span": len(span),
            "vei_counts_in_span": dict(sorted(vei_counts.items())),
            "covering_target": [
                {"volcano": e["volcano"], "year": e["year"], "unc": e["unc"], "vei": e["vei"],
                 "country": e["country"]} for e in covering],
            "covering_target_count": len(covering),
            "largest_vei_covering_target": t,
            "largest_covering_years_before_target": years_before_target(max(
                (e for e in covering if e["vei"] is not None), key=lambda e: e["vei"])["year"]),
            "share_of_years_with_at_least_that_vei": round(
                sum(1 for v in cov.values() if v >= t) / years, 3),
            "share_of_years_by_largest_vei": {
                str(k): round(sum(1 for v in cov.values() if v == k) / years, 3)
                for k in range(-1, 7)},
            "nearest": [
                {"volcano": e["volcano"], "year": e["year"], "unc": e["unc"], "vei": e["vei"]}
                for e in sorted(sel, key=lambda e: abs(e["year"] - TARGET))[:6]],
            "vei5plus_in_span": [
                {"volcano": e["volcano"], "year": e["year"], "unc": e["unc"], "vei": e["vei"]}
                for e in sorted(span, key=lambda e: e["year"]) if (e["vei"] or 0) >= 5],
        }
    # With Plunket and Uruñuela's date and VEI for Popocatépetl added to the Mesoamerican record.
    pu = next(c for c in cands if c["id"] == "popo_pu")
    extra = {"year": (pu["year_from"] + pu["year_to"]) // 2,
             "half": max((pu["year_to"] - pu["year_from"]) // 2, MIN_UNC), "vei": pu["vei"]}
    cov = coverage(rows + [extra], *SPAN)
    out["mesoamerica_with_plunket_uruñuela"] = {
        "largest_vei_covering_target": cov[TARGET],
        "share_of_years_with_at_least_that_vei": round(
            sum(1 for v in cov.values() if v >= cov[TARGET]) / len(cov), 3),
    }
    smt = [c for c in cands if c["volcano"] == "San Martín Tuxtla"]
    geo = next(c for c in cands if c["id"] == "popo_geo")
    out["candidates"] = {
        "volcanoes": len({c["volcano"] for c in cands}),
        "san_martin_eruptions_covering_target": sum(c["year_from"] <= TARGET <= c["year_to"] for c in smt),
        "popocatepetl_geologists_latest_years_before_target": years_before_target(geo["year_to"]),
    }
    def century(y: int) -> int:
        return (y - 1) // 100 if y > 0 else y // 100
    span_rows = [e for e in rows if SPAN[0] <= e["year"] <= SPAN[1]]
    per = {}
    for e in span_rows:
        c = per.setdefault(century(e["year"]), [0, 0])
        c[0] += 1
        c[1] += (e["vei"] or 0) >= 4
    first = per.get(0, [0, 0])
    out["centuries"] = {
        "first_century_ad": {"eruptions": first[0], "vei4plus": first[1]},
        "other_centuries_with_at_least_as_many": sum(v[0] >= first[0] for k, v in per.items() if k != 0),
        "other_centuries_with_at_least_as_many_vei4plus": sum(v[1] >= first[1] for k, v in per.items() if k != 0),
    }
    near = [s for s in sulfur if -100 <= s["year"] <= 170]
    out["evolv2k"] = {
        "events_ad25_45": [s for s in sulfur if 25 <= s["year"] <= 45],
        "tropical_events_between": [
            year_label(max(s["year"] for s in sulfur if s["kind"] == "tropical" and s["year"] < TARGET)),
            year_label(min(s["year"] for s in sulfur if s["kind"] == "tropical" and s["year"] > TARGET)),
        ],
        "largest_100bc_ad170": max(near, key=lambda s: s["vssi"]),
        "greenland_events_between": [
            year_label(max(s["year"] for s in sulfur if s["kind"] != "south" and s["year"] < TARGET)),
            year_label(min(s["year"] for s in sulfur if s["kind"] != "south" and s["year"] > TARGET)),
        ],
        "largest_500bc_ad500": sorted(
            (s for s in sulfur if -500 <= s["year"] <= 500), key=lambda s: -s["vssi"])[:2],
    }
    first_year, last_year = min(s["year"] for s in sulfur), max(s["year"] for s in sulfur)
    def load(y: int) -> float:
        return sum(s["vssi"] for s in sulfur if abs(s["year"] - y) <= QUIET_HALF)
    centers = range(first_year + QUIET_HALF, last_year - QUIET_HALF + 1)
    here = load(TARGET)
    out["evolv2k"]["quiet"] = {
        "window_years": 2 * QUIET_HALF + 1, "record": [year_label(first_year), year_label(last_year)],
        "sulfur_in_window_around_target": round(here, 2),
        "percent_of_windows_with_more_sulfur": round(100 * sum(load(y) > here for y in centers) / len(centers), 1),
    }
    return out


# ---------------------------------------------------------------- figures

def stamp_svg(path: Path, digest: str) -> None:
    text = path.read_text()
    text = re.sub(r"<!-- input-sha256: [0-9a-f]+ -->\n", "", text)
    text = text.replace(
        "<svg ", f"<!-- input-sha256: {digest} -->\n<svg ", 1)
    path.write_text(text)


def save_svg(fig, name: str, digest: str) -> None:
    path = DATA / name
    fig.savefig(path, format="svg", metadata={"Date": None, "Creator": None})
    plt.close(fig)
    stamp_svg(path, digest)


def tidy(ax) -> None:
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(length=3)


TIMELINE_OFFSETS = {
    ("Popocatépetl", -200): (5, -9), ("Turrialba", 40): (6, -8), ("Tacaná", 70): (5, 5),
    ("Pico de Orizaba", 40): (6, -8), ("Pico de Orizaba", 90): (-7, 6),
}
MAP_OFFSETS = {
    "Popocatépetl": (-10, 6), "Apoyeque": (-12, 6),
    "Masaya": (10, -10), "San Martín Tuxtla": (8, -14), "Pico de Orizaba": (6, 8),
    "Ilopango": (14, -4),
}


def fig_timeline(rows, cands, digest):
    sel = [e for e in rows if WINDOW[0] <= e["year"] <= WINDOW[1]]
    fig, ax = plt.subplots(figsize=(9.6, 5.4))
    rowy = lambda v: 1 if v is None else v  # noqa: E731
    # Deterministic spread of eruptions that share a VEI row.
    order = {}
    for e in sorted(sel, key=lambda e: (rowy(e["vei"]), e["year"], e["volcano"])):
        k = rowy(e["vei"])
        order[k] = order.get(k, -1) + 1
        e["_y"] = k + (order[k] % 3 - 1) * 0.22
    ax.axvspan(TARGET - 1, TARGET + 1, color=INK, lw=0)
    ax.text(TARGET + 8, 7.95, "AD 34 (3 Nephi 8)", fontsize=8.5, va="center")
    for e in sel:
        ax.plot([e["year"] - e["unc"], e["year"] + e["unc"]], [e["_y"]] * 2,
                color=vei_color(e["vei"]), lw=1.6, alpha=0.55, solid_capstyle="round")
        ax.plot(e["year"], e["_y"], marker="o" if e["model"] else "D",
                ms=7 if e["model"] else 6, color=vei_color(e["vei"]),
                mec=PAPER, mew=1.2, ls="none", zorder=3)
        if (e["vei"] or 0) >= 5 or abs(e["year"] - TARGET) <= LABEL_YEARS:
            dx, dy = TIMELINE_OFFSETS.get((e["volcano"], e["year"]), (5, 5))
            ax.annotate(e["volcano"], (e["year"], e["_y"]), xytext=(dx, dy),
                        textcoords="offset points", fontsize=7.5, color=INK,
                        ha="left" if dx >= 0 else "right", va="center" if dy < 0 else "bottom")
    # Proposed matches, in their own lane above.
    lane = {"popo_pu": 7.35, "popo_geo": 7.35, "smt_a": 6.85, "smt_b": 6.85}
    label = {"popo_pu": "Plunket & Uruñuela (AD 1–50)",
             "popo_geo": "geologists (cal 350–50 BC)",
             "smt_a": "GVP: 150 BC ± 300 and AD 120 ± 200", "smt_b": None}
    for c in cands:
        y = lane[c["id"]]
        ax.plot([c["year_from"], c["year_to"]], [y, y], color=MUTED, lw=4,
                solid_capstyle="butt", alpha=0.75 if c["id"] != "popo_pu" else 1)
        if label[c["id"]]:
            x = {"popo_pu": c["year_to"] + 8, "smt_a": 330}.get(c["id"], c["year_from"])
            ax.text(x, y + (0.13 if c["id"] == "popo_geo" else 0), label[c["id"]], fontsize=7.5,
                    color=MUTED, va="bottom" if c["id"] == "popo_geo" else "center")
    ax.axhline(6.55, color=RULE, lw=0.8)
    ax.set_xlim(*WINDOW)
    ax.set_ylim(0.4, 8.2)
    ax.set_yticks([1, 2, 3, 4, 5, 6, 6.85, 7.35])
    ax.set_yticklabels(["VEI unknown", "VEI ≤2", "3", "4", "5", "6",
                        "San Martín Tuxtla", "Popocatépetl"], fontsize=8)
    ax.text(WINDOW[0] - 8, 7.85, "proposed matches", fontsize=8, color=MUTED, ha="right")
    ticks = list(range(-400, 501, 100))
    ax.set_xticks(ticks)
    ax.set_xticklabels([year_label(t) for t in ticks])
    ax.grid(axis="x", color=RULE, lw=0.6)
    ax.set_axisbelow(True)
    tidy(ax)
    ax.legend(handles=[
        Line2D([], [], marker="o", ls="none", color=MUTED, ms=7, label="in Sorenson's model area"),
        Line2D([], [], marker="D", ls="none", color=MUTED, ms=6, label="elsewhere in Mesoamerica"),
        Line2D([], [], color=MUTED, lw=1.6, alpha=0.55, label="stated dating uncertainty"),
    ], loc="upper left", bbox_to_anchor=(0, -0.08), ncol=3, frameon=False, fontsize=8)
    fig.tight_layout()
    save_svg(fig, "fig1_timeline.svg", digest)


def fig_distribution(rows, st, digest):
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.6, 4.0), gridspec_kw={"width_ratios": [1, 1.5]})
    cats = ["-1", "2", "3", "4", "5", "6"]
    names = ["none\nknown", "≤2", "3", "4", "5", "6"]
    w = 0.38
    for i, (region, color, lab) in enumerate((
            ("mesoamerica", HEMI["north"], "all Mesoamerica"),
            ("model_area", HEMI["tropical"], "Sorenson's model area"))):
        share = st[region]["share_of_years_by_largest_vei"]
        vals = [share["0"] + share["1"] + share["2"] if c == "2" else share[c] for c in cats]
        xs = [k + (i - 0.5) * (w + 0.04) for k in range(len(cats))]
        a.bar(xs, [v * 100 for v in vals], width=w, color=color, label=lab, edgecolor=PAPER, lw=1)
        t = st[region]["largest_vei_covering_target"]
        k = cats.index(str(max(t, 2)) if t >= 0 else "-1")
        a.annotate("AD 34", (xs[k], vals[k] * 100), xytext=(0, 14), textcoords="offset points",
                   ha="center", fontsize=7.5, arrowprops={"arrowstyle": "-", "color": INK, "lw": 0.8})
    a.set_xticks(range(len(cats)))
    a.set_xticklabels(names)
    a.set_xlabel("largest known VEI among eruptions whose\ndating range includes the year")
    a.set_ylabel("share of years, 3000 BC – AD 421 (%)")
    a.legend(frameon=False, fontsize=8, loc="upper right")
    a.grid(axis="y", color=RULE, lw=0.6)
    a.set_axisbelow(True)
    tidy(a)
    # Eruptions per century.
    span = [e for e in rows if SPAN[0] <= e["year"] <= SPAN[1]]
    cent = list(range(-3000, 500, 100))
    big = [sum(1 for e in span if c <= e["year"] < c + 100 and (e["vei"] or 0) >= 4) for c in cent]
    rest = [sum(1 for e in span if c <= e["year"] < c + 100) - g for c, g in zip(cent, big)]
    xs = [c + 50 for c in cent]
    b.bar(xs, big, width=88, color="#a83812", label="VEI 4 or more", edgecolor=PAPER, lw=0.8)
    b.bar(xs, rest, width=88, bottom=big, color="#f29a6a", label="smaller or VEI unknown",
          edgecolor=PAPER, lw=0.8)
    b.axvline(TARGET, color=INK, lw=1)
    b.text(TARGET - 30, 5.75, "AD 34", ha="right", fontsize=7.5)
    b.set_ylim(0, 6.3)
    b.set_xlim(SPAN[0], SPAN[1] + 80)
    ticks = list(range(-3000, 401, 500))
    b.set_xticks(ticks)
    b.set_xticklabels([year_label(t) for t in ticks])
    b.set_ylabel("confirmed eruptions per century")
    b.legend(frameon=False, fontsize=8, loc="upper left", ncol=2)
    b.grid(axis="y", color=RULE, lw=0.6)
    b.set_axisbelow(True)
    tidy(b)
    fig.tight_layout()
    save_svg(fig, "fig2_distribution.svg", digest)


def fig_sulfur(sulfur, digest):
    sel = [s for s in sulfur if -500 <= s["year"] <= 500]
    fig, ax = plt.subplots(figsize=(9.6, 3.6))
    ax.axvspan(-40, 160, color=RULE, alpha=0.7, lw=0)
    ax.text(100, 30, "“Roman Quiet Period”\n(Sigl and Toohey 2024)", ha="center", fontsize=7.5,
            color=MUTED, va="top")
    top = next(s for s in sel if s["year"] < -400 and s["vssi"] > 55)
    ax.annotate(f"{year_label(top['year'])}: {top['vssi']:.0f} Tg (off scale)", (top["year"], 55),
                xytext=(6, -10), textcoords="offset points", fontsize=7.5)
    for s in sel:
        c = HEMI[s["kind"]]
        ax.plot([s["year"]] * 2, [0, s["vssi"]], color=c, lw=2, solid_capstyle="round")
        ax.plot(s["year"], s["vssi"], marker="o", ms=3.5, color=c)
        if s["location"] not in ("N/A", "") and s["vssi"] >= 5:
            name = s["location"].split(" (")[0].replace("Unidentifed", "unidentified")
            right = s["year"] > 400
            ax.annotate(f"{name} {year_label(s['year'])}", (s["year"], s["vssi"]),
                        xytext=(-4 if right else 4, 3), textcoords="offset points",
                        fontsize=7.5, ha="right" if right else "left")
    ax.axvline(TARGET, color=INK, lw=1)
    ax.text(TARGET + 6, 40, "AD 34", fontsize=7.5)
    ax.set_xlim(-500, 500)
    ax.set_ylim(0, 55)
    ticks = list(range(-500, 501, 100))
    ax.set_xticks(ticks)
    ax.set_xticklabels([year_label(t) for t in ticks])
    ax.set_ylabel("stratospheric sulfur (Tg S)")
    ax.grid(axis="y", color=RULE, lw=0.6)
    ax.set_axisbelow(True)
    tidy(ax)
    ax.legend(handles=[Line2D([], [], color=HEMI[k], lw=2, label=lab) for k, lab in (
        ("tropical", "both poles (tropical source)"), ("north", "Greenland only (northern)"),
        ("south", "Antarctica only (southern)"))], frameon=False, fontsize=8, loc="upper right")
    fig.tight_layout()
    save_svg(fig, "fig3_sulfur.svg", digest)


def basemap(ax):
    geo = json.loads((DATA / "ne_countries.geojson").read_text())
    for f in geo["features"]:
        for poly in f["geometry"]["coordinates"]:
            ax.add_patch(MplPolygon(poly[0], closed=True, fc=LAND, ec=BORDER, lw=0.5, zorder=1))
    ax.add_patch(MplPolygon(MODEL_AREA, closed=True, fill=False, ec=MUTED, lw=1, ls=(0, (4, 3)),
                            zorder=2))
    ax.text(-94.2, 14.6, "Sorenson's model area\n(approximate)", fontsize=7.5, color=MUTED,
            ha="center", va="top")
    ax.set_xlim(EXTENT[0], EXTENT[1])
    ax.set_ylim(EXTENT[2], EXTENT[3])
    ax.set_aspect(1 / math.cos(math.radians(15)))
    ax.set_xticks([])
    ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_facecolor("#f7f9fb")


def radius(v):
    return {None: 5, 0: 4, 1: 4, 2: 5, 3: 7, 4: 10, 5: 14, 6: 19}[v]


def fig_map(rows, digest):
    sel = sorted((e for e in rows if WINDOW[0] <= e["year"] <= WINDOW[1]),
                 key=lambda e: -(e["vei"] if e["vei"] is not None else -1))
    fig, ax = plt.subplots(figsize=(9.6, 6.4))
    basemap(ax)
    for e in sel:
        ax.plot(e["lon"], e["lat"], marker="o", ms=radius(e["vei"]) * 1.3,
                color=vei_color(e["vei"]), alpha=0.8, mec=PAPER, mew=1, zorder=3)
    named = {}
    for e in sel:
        if ((e["vei"] or 0) >= 5 or abs(e["year"] - TARGET) <= LABEL_YEARS
                or e["volcano"] == "San Martín Tuxtla"):
            named.setdefault(e["volcano"], []).append(e["year"])
    for e in sel:
        if e["volcano"] in named:
            dx, dy = MAP_OFFSETS.get(e["volcano"], (8, -4))
            ax.annotate(f"{e['volcano']}\n" + ", ".join(
                year_label(y) for y in sorted(named.pop(e["volcano"]))),
                (e["lon"], e["lat"]), xytext=(dx, dy), textcoords="offset points",
                fontsize=7, zorder=4, ha="left" if dx >= 0 else "right")
    ax.legend(handles=[Line2D([], [], marker="o", ls="none", ms=radius(v) * 1.3,
                              color=vei_color(v), mec=PAPER, label=lab)
                       for v, lab in ((None, "VEI unknown"), (2, "VEI ≤2"), (3, "VEI 3"),
                                      (4, "VEI 4"), (5, "VEI 5"), (6, "VEI 6"))],
              loc="lower left", frameon=False, fontsize=8, labelspacing=1.1, borderpad=1)
    ax.set_title("Confirmed eruptions, 400 BC – AD 500 (Smithsonian GVP)", fontsize=10, loc="left")
    fig.tight_layout()
    save_svg(fig, "fig4_map.svg", digest)


def animation(rows):
    sel = [e for e in rows if WINDOW[0] - 50 <= e["year"] <= WINDOW[1]]
    step, fade = 5, 40
    years = sorted(set(range(WINDOW[0], WINDOW[1] + 1, step)) - {TARGET + 1} | {TARGET})
    fig = plt.figure(figsize=(8.0, 6.2), dpi=90)
    ax = fig.add_axes([0.01, 0.17, 0.98, 0.8])
    tl = fig.add_axes([0.06, 0.06, 0.88, 0.07])
    frames = []
    for y in years:
        ax.cla()
        tl.cla()
        basemap(ax)
        for e in sel:
            age = y - e["year"]
            if age < 0 or age > 100:
                continue
            c = vei_color(e["vei"])
            r = radius(e["vei"])
            if age <= fade:
                k = age / fade
                ax.plot(e["lon"], e["lat"], marker="o", ms=r * (1.2 + 2.4 * k), color=c,
                        alpha=0.85 * (1 - k), mec="none", zorder=3)
            ax.plot(e["lon"], e["lat"], marker="o", ms=3.5, color=c, alpha=0.9, zorder=4)
        near = abs(y - TARGET) <= 10
        ax.legend(handles=[Line2D([], [], marker="o", ls="none", ms=radius(v), color=vei_color(v),
                                  label=lab)
                           for v, lab in ((None, "VEI ?"), (2, "≤2"), (3, "3"), (4, "4"),
                                          (5, "5"), (6, "6"))],
                  loc="lower center", bbox_to_anchor=(0.56, 0.0), ncol=6, frameon=False,
                  fontsize=7.5, handletextpad=0.7, columnspacing=1.2)
        ax.set_title("Confirmed eruptions (Smithsonian GVP): each flashes when it begins,"
                     " sized and colored by VEI", fontsize=8.5, loc="left", color=MUTED)
        ax.text(-105.2, 9.0, year_label(y), fontsize=22, color=INK if not near else "#a83812",
                fontweight="bold")
        # Timeline along the bottom.
        for e in sel:
            if WINDOW[0] <= e["year"] <= WINDOW[1]:
                tl.plot([e["year"]] * 2, [0, 0.3 + 0.1 * (e["vei"] or 1)], color=vei_color(e["vei"]),
                        lw=1.5)
        tl.axvline(TARGET, color=INK, lw=1.2)
        tl.text(TARGET, 1.05, "AD 34", fontsize=7, ha="center", va="bottom")
        tl.axvspan(WINDOW[0], y, color=RULE, alpha=0.8, lw=0)
        tl.plot(y, 0, marker="^", ms=8, color=INK, clip_on=False)
        tl.set_xlim(*WINDOW)
        tl.set_ylim(0, 1.0)
        tl.set_yticks([])
        tl.set_xticks(list(range(-400, 501, 100)))
        tl.set_xticklabels([year_label(t) for t in range(-400, 501, 100)], fontsize=7)
        for s in ("top", "right", "left"):
            tl.spines[s].set_visible(False)
        fig.canvas.draw()
        img = Image.frombuffer("RGBA", fig.canvas.get_width_height(),
                               fig.canvas.buffer_rgba()).convert("RGB")
        frames.append((img, 1800 if y == TARGET else (150 if near else 90)))
    plt.close(fig)
    out = io.BytesIO()
    frames[0][0].save(out, format="WEBP", save_all=True, append_images=[f for f, _ in frames[1:]],
                      duration=[d for _, d in frames], loop=0, quality=70, method=6)
    (DATA / "fig5_map.webp").write_bytes(out.getvalue())


def main() -> int:
    digest = input_digest()
    rows = eruptions()
    cands = candidates()
    sulfur = evolv2k()
    st = stats(rows, cands, sulfur)
    (DATA / "stats.json").write_text(json.dumps(st, indent=1, ensure_ascii=False) + "\n")
    fig_timeline(rows, cands, digest)
    fig_distribution(rows, st, digest)
    fig_sulfur(sulfur, digest)
    fig_map(rows, digest)
    if "--no-animation" in sys.argv:
        return 0
    animation(rows)
    outs = ["stats.json", "fig1_timeline.svg", "fig2_distribution.svg", "fig3_sulfur.svg",
            "fig4_map.svg", "fig5_map.webp"]
    lines = [f"input {digest}"] + [
        f"{hashlib.sha256((DATA / o).read_bytes()).hexdigest()}  {o}" for o in outs]
    (DATA / "figures.sha256").write_text("\n".join(lines) + "\n")
    print(f"wrote {len(outs)} outputs; input-sha256 {digest[:12]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
